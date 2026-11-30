# Bitácora Fase 1: viabilidad OCDS → PDF (OECE)

Fecha: 2026-11-29

## Estructura de carpetas
- 01_datos_crudos: archivos OCDS originales (no guardados aún; se procesan en memoria en el navegador)
- 02_datos_procesados: muestra_50_contratos_2023-06.csv
- 03_muestra_pdfs: PDFs de contratos (pendiente)
- 04_scripts: código del pipeline (pendiente)
- 05_informes: esta bitácora e informe de viabilidad

## Fuente de datos
- API pública del OECE: https://contratacionesabiertas.oece.gob.pe/api/v1/
  - /records, /releases (paginados, 20 por página)
  - /file/seace_v3/json/{año}/{mes} (ZIP mensual; junio 2023 = 11 MB comprimido, 101 MB JSON)
- El entorno en la nube no llega a dominios .gob.pe; el acceso se hace desde el navegador de la app de escritorio.

## Población junio 2023 (archivo mensual completo)
- 7,493 procesos y 6,385 contratos de 1,344 entidades
- Categoría: bienes 3,231; servicios 2,444; obras 710
- Moneda: PEN 6,241; USD 116; EUR 24; GBP 4
- Cobertura por contrato: monto 100%, fecha de firma 100%, fecha de fin 100%, URL del contrato firmado 100%, RUC del proveedor 99.5% (6,352)
- Host de los PDFs: 100% prod4.seace.gob.pe:9000
- Terciles de monto: 87,320 y 262,764

## Muestra (50 contratos)
- Estratificada por categoría x tercil de monto, con un máximo de 1 contrato por entidad y semilla fija 20231106
- Limitación: obras de monto bajo solo aportó 1 caso. La fila 50 es un relleno aleatorio.

## Hallazgos de calidad (verdad de referencia)
- Consorcios: el campo identifier.id con scheme PE-RUC trae un código de 6 dígitos (ej. 576186), no un RUC de 11. En la muestra afecta a 8 de 50 contratos. Esto hay que tratarlo en la evaluación: el RUC de un consorcio no se puede comparar directamente.
- Proveedores extranjeros: código tipo L0000004657.
- Hay contratos de procesos convocados en 2023 que se firmaron en 2024 (la segmentación es por fecha de convocatoria).

## Acceso a los PDFs (pendiente de confirmar)
- Nube: sin acceso (bloqueo de red).
- Navegador integrado de la app: navegación "denegada o fallida".
- Chrome del usuario: al abrir un enlace del contrato, la pestaña no cambia de página. Eso es típico de una descarga iniciada, pero no se pudo verificar porque chrome://downloads no es accesible para la extensión.
- No hay carpeta de la PC conectada: la solicitud automática de acceso a carpetas fue rechazada dos veces por el sistema de permisos.

## Actualización: primeros PDFs reales (2 casos, no es muestra)
Carpeta Descargas conectada (solo lectura de archivos puntuales). Llegaron 2 PDFs.

- 333481919052015101335.pdf (bucket Oracle, enlace de ocid 99999, año 2015): 1 página, imagen JPEG a 300 ppi, sin capa de texto. Contenido: orden de compra de UGEL Ventanilla por S/ 26,180.00, fecha 19-05-15, proveedor CONDORI HNOS SRL, RUC 20505705336.
  Comparado con el OCDS (contrato 930041): monto, fecha de firma, proveedor, RUC y entidad coinciden. 5 de 5 campos.
- 20240411153951431.pdf (servidor prod4, enlace 139472660 según el orden de las acciones): 5 páginas, imágenes CCITT a 200 ppi, sin texto (generado por un escáner RICOH). Contenido: contrato de la Fuerza Aérea del Perú, contratación directa 004-2024-DIGED/FAP, S/ 89,950.00, firmado en abril de 2024, con la Universidad San Ignacio de Loyola SRL.
  El OCDS para 139472660 dice otra cosa: GOBIERNO REGIONAL DE PIURA - DIRECCIÓN REGIONAL DE AGRICULTURA, S/ 84,757.53, proveedor TDM GEOSINTETICOS S.A. No coincide.
  NO ESTÁ VERIFICADO si es un fallo de enlace del OECE o un error de asociación mío: Chrome nombra el archivo con el nombre del escáner, no con el ID, y la hora de descarga no cuadra con el orden en que lancé los enlaces. Una tercera descarga de prueba (139489369) no apareció en Descargas.

## Conclusiones provisionales
- Ambos PDFs son escaneos: el extractor necesita OCR o un modelo con visión. No se puede usar extracción de texto.
- Hace falta un método de descarga que conserve el ID del documento antes de bajar los 50.

## Prueba controlada de descargas (2026-11-29, 23:27 a 23:35 Lima)
Intentos desde el Chrome del usuario, con las rutas del servidor prod4, una por una con 10 s de espera:
- 139472660, 139478764, 139482236: la navegación "terminó sin cargar página". No apareció ningún archivo nuevo en Descargas (revisado con el listado, que está truncado a 2000 entradas, así que un archivo nuevo podría no verse).
- 139515613: la pestaña cargó algo y quedó congelada (no respondió a captura de pantalla en 30 s). No se pudo ver el contenido.
- Intento anterior, 139489369: tampoco generó archivo visible.
Resultado: 0 de 4 enlaces prod4 con archivo verificado en esta ronda. Hasta ahora solo hay 1 PDF correcto y verificado (Oracle, 2015) y 1 PDF de prod4 cuya relación con su enlace no está confirmada.

No se puede estimar el porcentaje de enlaces válidos por esta vía. Los PDFs no se bajaron a la carpeta de trabajo, salvo los 2 anteriores.

## Verificación con descarga manual del usuario (23:36 Lima)
Enlace 139478764 abierto a mano en el Chrome del usuario: descarga correcta. Archivo: "ORDEN DE COMPRA N° 00407-2023.pdf" (guardado como 03_muestra_pdfs/doc_139478764.pdf).
- 2 páginas, escaneo (KONICA MINOLTA bizhub C360i), sin capa de texto utilizable (2 caracteres).
- Comparación con el OCDS (fila 4 de la muestra, Municipalidad Distrital de Uchumayo):
  entidad ✓, proveedor SPARTA PERU E.I.R.L. ✓, RUC 20558152321 ✓, monto S/ 63,001.05 ✓, fecha 06-07-2023 ✓, objeto (césped, mantenimiento de parques) ✓. 6 de 6.
- Nota menor: el PDF da plazo de entrega de 5 días calendario; el OCDS registra 4 días de duración (inicio 07-07, fin 11-07). Diferencia de convención, no de dato.

## Estado de la medición (3 PDFs en total)
- Oracle 2015 (ocid 99999): correcto, 5/5 campos.
- prod4 139478764: correcto, 6/6 campos.
- prod4 139472660: archivo recibido no coincide con el registro (contrato FAP vs. Piura). Sin explicar.
- Descargas automáticas desde mi canal: 0 de 4 con archivo, confirmado con la vista del Explorador (solo 2 archivos de hoy a esa hora).
- Descarga manual: funciona.
Aún no se puede calcular el % de enlaces válidos (n=3 con 1 anomalía).

## 2026-11-30 - Descarga completa y linea base del Extractor B
- Descarga final: 44 de 50 documentos con contenido (88%, IC Wilson 95% 76%-94%). 6 siguen en 0 bytes tras 3 intentos cada uno (139515613, 139516956, 139524223, 139527313, 139532050, 139543942).
- doc_139495094 es un Word (.docx), no un PDF escaneado.
- Extractor B v1 (Tesseract spa + reglas, escrito antes de ver resultados; congelado en 04_scripts/extractor_B_ocr_v1_congelado.py) contra OCDS crudo, n=44: entidad 5%, proveedor 11%, RUC 78% (n=37 comparables), monto 68%, moneda 91%, fecha_firma 11%.
- Extractor A: script extractor_A.bat y paginas_parte1-3.zip entregados en C:\Users\KEVIN\Downloads\auditor-pdfs. Pendiente que el autor lo corra con su clave.

## 2026-11-30 - Extractor A (Claude Haiku 5.5, vision) sobre 43 documentos escaneados
- Costo real: 358,836 tokens de entrada, 34,688 de salida, 0.053 USD en total (la estimacion previa era ~0.05).
- Hallazgo tecnico: PowerShell 5.1 decodifica la respuesta de la API como latin-1; se corrige en parsear_A.py (sin esto aparecen falsos errores por tildes y eñes).
- Resultados contra OCDS crudo (sin adjudicar), n=43: ver eval_A_haiku.csv. Pendiente: adjudicacion manual de discrepancias y regla de entidad (el OCDS antepone "GOBIERNO REGIONAL DE ..." y la similitud estricta penaliza esos casos).
- ADVERTENCIA de seguridad: el autor pego una clave API en el prompt de modelo y quedo como nombre de carpeta; se le indico revocarla.

## 2026-11-30 - Extractor B v2 (reglas mejoradas, separacion DEV/TEST)
- Reglas ajustadas SOLO con 12 documentos de desarrollo (los revisados a mano en Fase 1); el resto (32 con valor comparable) es TEST.
- B v1 (congelado) contra B v2 en TEST: entidad 5%->31%, proveedor 11%->59%, RUC 78%->88%, monto 68%->62%, fecha 11%->19% (ver eval_B_v2_TEST.csv). El monto bajo en TEST: las reglas nuevas no generalizan a todo tipo de documento.
- Caveat: DEV y TEST se mezclan en la evaluacion contra el OCDS crudo; falta la referencia adjudicada.

## 2026-11-30 - Adjudicacion de discrepancias del Extractor A (Haiku), n=43
Contra OCDS crudo -> contra referencia adjudicada (celdas excluidas por ambiguo o limite de protocolo):
entidad 74% -> 100% (42/42; 1 excl.), proveedor 95% -> 100% (42/42; 1 excl.), RUC 95% -> 100% (37/37), monto 88% -> 100% (40/40; 3 excl.), moneda 93% -> 100% (40/40; 3 excl.), fecha 67% -> 97% (35/36; 7 excl.).
Cautelas: (1) la adjudicacion la hizo Claude (Sonnet 5.5) leyendo el texto OCR del PDF completo y algunas imagenes; el extractor es de la misma familia, hace falta una revision humana de una muestra. (2) Solo se adjudicaron discrepancias; las celdas donde A y OCDS coinciden no se re-verificaron. (3) En entidad se acepto equivalencia de nombre (regla fijada despues de ver los resultados). (4) Un nulo correcto cuenta como acierto (el documento no trae el dato). (5) 13 celdas son limite del protocolo (el dato estaba en paginas no leidas), no error del modelo.
Hallazgos sobre el OCDS: monto 320000 frente a 320300 en el PDF; fecha de firma 2023-08-18 frente a 18 de julio en el contrato; fecha 2023-08-04 frente a 26 de junio en 139487115; un monto del OCDS que es un tercio del total del contrato (139490872); el OCDS registra la Agencia de Compras donde el documento trae el Comando Logistico del Ejercito.
