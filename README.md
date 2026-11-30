# Auditor de extracción con IA: contratos públicos del Perú

Auditoría reproducible de qué tan bien dos métodos leen contratos escaneados del Estado peruano, usando los datos abiertos oficiales (OCDS, OECE/SEACE) como referencia.

![Exactitud por campo](assets/grafico_exactitud.png)

## Pregunta

Si una IA extrae proveedor, RUC, monto, moneda, entidad y fecha de firma desde un PDF escaneado, ¿cuántas veces coincide con la base oficial y en qué falla?

## Qué se comparó

- **Extractor A:** Claude Haiku 5.5 por API. Recibe imágenes de las 3 primeras páginas y la última (130 dpi) y devuelve JSON con valor, página y confianza.
- **Extractor B:** Tesseract (español) + reglas con expresiones regulares. La v1 quedó congelada. La v2 se ajustó solo con 12 documentos de desarrollo (DEV) y se evaluó en el resto (TEST).
- **Referencia:** OCDS de la OECE, con adjudicación manual de los desacuerdos (ver `resultados/adjudicacion_A_haiku.csv`).

## Datos

Muestra de 50 contratos de junio de 2023 (`data/muestra_50_contratos_2023-06.csv`). Se pudieron descargar 44 PDFs (88%); 6 enlaces devolvieron archivos vacíos tras tres intentos. Uno de los 44 es un .docx. Los PDFs no se incluyen en este repositorio.

## Resultados (documentos TEST, sin usar para afinar reglas)

| Campo | Claude Haiku 5.5 | Tesseract + reglas v2 |
|---|---|---|
| Proveedor | 97% | 61% |
| RUC | 96% | 88% |
| Moneda | 90% | 90% |
| Monto | 87% | 65% |
| Entidad | 68% | 32% |
| Fecha de firma | 61% | 19% |

Hallazgos:

1. La confianza que declara el modelo no separó aciertos de errores (curva riesgo-cobertura en los informes).
2. Parte de los desacuerdos eran errores de la base oficial (por ejemplo, monto 320,300 en OCDS frente a 320,000 en el contrato).
3. Muchas fechas vacías en A no son omisiones del modelo: la fecha estaba en una página que el protocolo no le envió. Solo un caso es una omisión real.
4. Costo de A en los 43 documentos: unos USD 0.05, calculado con precios tomados de fuentes web que no verifiqué directamente.

## Limitaciones

- Muestra pequeña (43 documentos) y un solo mes.
- La adjudicación de desacuerdos la hizo el autor con apoyo de IA. No es una revisión independiente. Las 145 celdas donde A coincide con OCDS se cotejaron contra el texto OCR y, en un caso, visualmente.
- El protocolo envía solo 4 páginas por documento, lo que limita campos que aparecen en otras.
- Las diferencias entre extractores dependen de prompts, resolución y reglas concretas. No son una comparación general entre modelos.

## Reproducir

1. Descargar los PDFs desde los enlaces del OCDS (`scripts/descargar_pdfs_v2.bat`, Windows).
2. Renderizar páginas: `scripts/render_paginas.sh DIR_PDFS DIR_SALIDA` (requiere poppler).
3. Extractor A: `scripts/extractor_A_haiku.bat`. Pide la clave API en consola y no la guarda. Luego `scripts/parsear_A.py` convierte las respuestas a JSON.
4. Extractor B: `scripts/ocr_completo.sh` y `scripts/extractor_B_v2.py`.
5. Evaluar: `python3 -I scripts/evaluar.py data/muestra_50_contratos_2023-06.csv DIR_JSON salida.csv` (exactitud por campo con intervalo de Wilson 95%).

## Estructura

- `data/`: muestra OCDS.
- `resultados/`: evaluaciones, adjudicación, salidas JSON de cada extractor, uso de API.
- `informes/`: diseño, viabilidad y bitácora.
- `scripts/`: código.

## Licencia

MIT. Los datos de contratación son abiertos de la OECE.
