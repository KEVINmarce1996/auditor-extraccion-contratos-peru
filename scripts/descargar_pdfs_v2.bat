@echo off
title Descarga de PDFs de contratos, parte 2 (auditor-contrataciones)
echo Descargando los PDFs que faltan de la muestra de 50 contratos.
echo Se saltan los que ya estan en esta carpeta. Cada fallo se reintenta hasta 3 veces.
echo Tarda unos 3 a 6 minutos. No cierres la ventana.
echo.
powershell -NoProfile -ExecutionPolicy Bypass -Command "$t = Get-Content -LiteralPath '%~f0' -Raw; $code = ($t -split ('#'+'PS#'))[1]; $env:AUD_DIR = '%~dp0'; Invoke-Expression $code"
echo.
echo Listo. Vuelve al chat y escribe "listo".
pause
exit /b
#PS#
$ErrorActionPreference = 'Continue'
[Net.ServicePointManager]::SecurityProtocol = [Net.SecurityProtocolType]::Tls12
$dir = $env:AUD_DIR.TrimEnd('\')
$ids = @(139472660,139489369,139475033,139478764,139469145,152525402,139495094,139486042,139462784,139482236,139479561,139490023,139480172,139479490,139515613,152677822,139532050,139514431,139471113,139507140,139481478,152872606,139491466,139512445,139467927,139493630,139475524,139472406,139478854,139466969,139527313,139491775,139486834,139507310,139487115,139543942,139473547,139490872,139486525,139517806,139473853,139537580,139516956,139498839,139510740,139524223,139504868,139495464,139493249,139464546)
$log = @('codigo,estado,bytes,intentos')
foreach ($id in $ids) {
  $out = Join-Path $dir ("doc_{0}.pdf" -f $id)
  if ((Test-Path $out) -and ((Get-Item $out).Length -gt 0)) {
    $log += ("{0},YA_EXISTIA,{1},0" -f $id, (Get-Item $out).Length)
    Write-Host ("{0}: ya existia, se salta" -f $id)
    continue
  }
  $url = "https://prod4.seace.gob.pe:9000/api/con/documentos/descargar/$id"
  $estado = 'VACIO'; $len = 0; $try = 0
  for ($try = 1; $try -le 3; $try++) {
    try {
      Invoke-WebRequest -Uri $url -OutFile $out -UseBasicParsing -TimeoutSec 120
      $len = (Get-Item $out).Length
      if ($len -gt 0) { $estado = 'OK'; break }
      $estado = 'VACIO'
    } catch {
      $estado = 'ERROR ' + ($_.Exception.Message -replace '[,\r\n]', ' ')
    }
    Start-Sleep -Seconds 5
  }
  if ($try -gt 3) { $try = 3 }
  $log += ("{0},{1},{2},{3}" -f $id, $estado, $len, $try)
  Write-Host ("{0}: {1} ({2} bytes, intento {3})" -f $id, $estado, $len, $try)
  Start-Sleep -Seconds 2
}
$log | Set-Content -LiteralPath (Join-Path $dir 'resultado_v2.csv') -Encoding ASCII
