@echo off
chcp 65001 >nul
set "AUD_MODEL=claude-haiku-5-5"
echo ==========================================================
echo  Extractor A - lectura de contratos con Claude (API)
echo  La clave API se escribe aqui y NO se guarda en ningun archivo.
echo ==========================================================
powershell -NoProfile -ExecutionPolicy Bypass -Command "$t = Get-Content -LiteralPath '%~f0' -Raw; $code = ($t -split ('#'+'PS#'))[1]; $env:AUD_DIR = '%~dp0'; Invoke-Expression $code"
echo.
pause
exit /b
#PS#
$ErrorActionPreference = 'Continue'
[Net.ServicePointManager]::SecurityProtocol = [Net.SecurityProtocolType]::Tls12
$dir = $env:AUD_DIR
$pagDir = Join-Path $dir 'paginas'
New-Item -ItemType Directory -Force -Path $pagDir | Out-Null
Get-ChildItem -LiteralPath $dir -Filter 'paginas_parte*.zip' | ForEach-Object { Expand-Archive -LiteralPath $_.FullName -DestinationPath $pagDir -Force }
if (-not (Get-ChildItem -LiteralPath $pagDir -Filter '*.jpg' -ErrorAction SilentlyContinue)) { Write-Host 'No hay imagenes de paginas. Faltan los zip paginas_parte1/2.'; return }

$modelo = $env:AUD_MODEL
if ([string]::IsNullOrWhiteSpace($modelo)) { $modelo = 'claude-haiku-5-5' }
$maxDocsTxt = $null
$tope = 0.5; if ($modelo -notlike '*haiku*') { $tope = 2.0 }
$sec = Read-Host "Pega tu clave API con clic derecho y Enter (no se muestra)" -AsSecureString
$bstr = [Runtime.InteropServices.Marshal]::SecureStringToBSTR($sec)
$key = [Runtime.InteropServices.Marshal]::PtrToStringBSTR($bstr)
$key = ($key -replace '[^\x21-\x7E]','')
Write-Host ('Clave leida: ' + $key.Length + ' caracteres (una clave normal tiene mas de 80 y empieza con sk-ant-)')
if ($key.Length -lt 40 -or -not $key.StartsWith('sk-ant-')) { Write-Host 'La clave no parece completa. Copiala de nuevo desde la consola de Anthropic y pegala con clic derecho.'; return }

# precios USD por millon de tokens (entrada, salida): verificar en la consola de Anthropic
if ($modelo -like '*haiku*') { $pin = 0.10; $pout = 0.50 } else { $pin = 2.0; $pout = 10.0 }

$out = Join-Path $dir ('salida_A_' + $modelo)
New-Item -ItemType Directory -Force -Path $out | Out-Null
$logPath = Join-Path $out 'uso.csv'
if (-not (Test-Path $logPath)) { 'doc_id,estado,tokens_entrada,tokens_salida,costo_usd_est' | Out-File -Encoding ascii $logPath }

$prompt = @'
Eres un extractor de datos de contratos y ordenes de compra del Estado peruano (documentos escaneados, en espanol). Recibes las primeras paginas y la ultima pagina del documento. Devuelve SOLO un objeto JSON, sin texto adicional ni bloques de codigo, con esta forma exacta:
{"entidad": string|null, "proveedor": string|null, "ruc_proveedor": string|null, "rucs_integrantes_consorcio": [string]|null, "monto": number|null, "moneda": "PEN"|"USD"|"EUR"|"GBP"|null, "fecha_firma": "AAAA-MM-DD"|null, "campos": {"entidad": {"pagina": int|null, "confianza": number}, "proveedor": {...}, "ruc_proveedor": {...}, "monto": {...}, "moneda": {...}, "fecha_firma": {...}}}
Reglas:
- entidad: la entidad publica contratante (la que compra), no el proveedor.
- proveedor: razon social o nombre completo del contratista (si es consorcio, el nombre del consorcio).
- ruc_proveedor: 11 digitos del contratista tal como estan impresos; si es consorcio, null y pon los RUC de los integrantes en rucs_integrantes_consorcio; si no hay RUC impreso, null.
- monto: monto total del contrato u orden, solo el numero con punto decimal (ejemplo 84757.53), sin separador de miles.
- fecha_firma: fecha en que se firmo o suscribio el contrato. Si el documento no la trae claramente, devuelve null. No la deduzcas ni la completes.
- Si un dato no aparece en las paginas dadas, devuelve null. NUNCA inventes ni infieras un dato.
- campos.*.pagina: numero de pagina del PDF original donde leiste el dato (te indico el numero antes de cada imagen); campos.*.confianza: tu confianza de 0 a 1.
'@

$archivos = Get-ChildItem -LiteralPath $pagDir -Filter 'doc_*_p*.jpg'
$ids = $archivos | ForEach-Object { ($_.Name -split '_')[1] } | Sort-Object -Unique
if ($maxDocsTxt) { $ids = $ids | Select-Object -First ([int]$maxDocsTxt) }

$gasto = 0.0
foreach ($id in $ids) {
  $json = Join-Path $out ("doc_$id.json")
  if ((Test-Path $json) -and ((Get-Item $json).Length -gt 0)) { Write-Host "$id ya procesado"; continue }
  if ($gasto -ge $tope) { Write-Host "Tope de gasto alcanzado ($gasto USD). Fin."; break }
  $pags = $archivos | Where-Object { $_.Name -like "doc_${id}_p*.jpg" } | Sort-Object { [int](($_.BaseName -split '_p')[-1]) }
  $content = New-Object System.Collections.ArrayList
  foreach ($p in $pags) {
    $num = [int](($p.BaseName -split '_p')[-1])
    [void]$content.Add(@{ type = 'text'; text = "Pagina $num del PDF:" })
    $b64 = [Convert]::ToBase64String([IO.File]::ReadAllBytes($p.FullName))
    [void]$content.Add(@{ type = 'image'; source = @{ type = 'base64'; media_type = 'image/jpeg'; data = $b64 } })
  }
  [void]$content.Add(@{ type = 'text'; text = $prompt })
  $msg = @{ role = 'user'; content = $content.ToArray() }
  $body = @{ model = $modelo; max_tokens = 1200; messages = @($msg) }
  $bytes = [Text.Encoding]::UTF8.GetBytes((ConvertTo-Json -InputObject $body -Depth 12 -Compress))
  $hdr = @{ 'x-api-key' = $key; 'anthropic-version' = '2023-06-01' }
  $estado = 'ERROR'; $tin = 0; $tout = 0
  for ($i = 1; $i -le 3; $i++) {
    try {
      $r = Invoke-RestMethod -Uri 'https://api.anthropic.com/v1/messages' -Method Post -Headers $hdr -ContentType 'application/json' -Body $bytes -TimeoutSec 180
      ($r | ConvertTo-Json -Depth 12) | Out-File -Encoding utf8 $json
      $tin = $r.usage.input_tokens; $tout = $r.usage.output_tokens; $estado = 'OK'; break
    } catch {
      $msgErr = $_.Exception.Message
      Write-Host "  intento $i fallo: $msgErr"
      if ($msgErr -match '401|403|400') { break }
      Start-Sleep -Seconds (5 * $i)
    }
  }
  $costo = ($tin * $pin + $tout * $pout) / 1e6
  $gasto += $costo
  "$id,$estado,$tin,$tout,$([math]::Round($costo,5))" | Out-File -Append -Encoding ascii $logPath
  Write-Host ("{0} {1} entrada={2} salida={3} acumulado={4:N4} USD" -f $id, $estado, $tin, $tout, $gasto)
  if ($estado -eq 'ERROR' -and $msgErr -match '401|403|400') { Write-Host 'Error de clave o de solicitud. Revisa el mensaje de arriba.'; break }
}
$key = $null
Write-Host ''
Write-Host ("Terminado. Gasto estimado: {0:N4} USD. Resultados en {1}" -f $gasto, $out)
