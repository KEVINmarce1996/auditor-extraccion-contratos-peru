# Informe de viabilidad, Fase 1 (definitivo)

Proyecto: auditor reproducible de extracción de contratos públicos peruanos (PDF del contrato frente a datos abiertos OCDS del OECE).
Fecha: 29 de noviembre de 2026.

## Decisión

SEGUIR. Los dos criterios acordados se cumplen sobre una muestra de 15 contratos de junio de 2023. La muestra es pequeña y no es aleatoria pura, así que las cifras sirven para decidir si continuar, no para publicarlas como resultado.

## Criterios

| Criterio | Resultado | Evidencia |
|---|---|---|
| Al menos 70% de enlaces a PDF válidos | CUMPLIDO: 12 de 15 (80%) | 12 PDFs con contenido. 3 descargas vacías (0 bytes): SEDAPAR, Mun. Ascope y Mun. Agallpampa. No se reintentó, así que pueden ser fallos temporales. |
| 4 campos coincidentes en al menos 60% de los casos | CUMPLIDO | Entidad 12 de 12, proveedor 12 de 12, monto 11 de 12 (92%), RUC 10 de 11 comparables (91%). |
| Los datos abiertos traen los campos necesarios | CUMPLIDO | Archivo completo de junio 2023: 6,385 contratos de 1,344 entidades. 100% con monto, fechas y enlace al contrato firmado. 99.5% con RUC. |

## Discrepancias encontradas entre PDF y OCDS (material para el estudio)

1. Monto distinto: Universidad Nacional San Martín. El PDF dice S/ 320,300 (el detalle suma 320,300) y el OCDS registra S/ 320,000. Diferencia de S/ 300.
2. RUC de consorcio: Municipalidad de Mancos. El OCDS trae el código interno 573691 en lugar de un RUC. El PDF lista los RUC de los dos integrantes (10435256193 y 10424974035). En la muestra de 50, 8 contratos tienen este código de 6 dígitos.
3. Persona natural: UNI. El PDF solo trae el DNI del contratista, no su RUC, así que el RUC del OCDS no se puede comparar con el documento.

## Hallazgos técnicos

- Los 12 PDFs son escaneos sin capa de texto (0 caracteres extraíbles). El extractor necesita OCR o un modelo con visión. No sirve la extracción de texto.
- Tamaño: de 0.2 a 18.7 MB por documento y de 1 a 21 páginas. El costo de procesarlos con un modelo de visión es un riesgo por estimar.
- Los campos principales (entidad, proveedor, RUC, monto) aparecen en la primera o segunda página. La fecha de firma suele estar al final del documento, y solo se pudo comprobar en 2 casos (Piura y Uchumayo, ambas coinciden).
- El monto del contrato del Ejército está en la página 3 de 21.

## Límites de esta medición

- n=15 contratos, 12 con documento. Un contrato fallido más cambia el porcentaje de enlaces en 7 puntos.
- La lectura la hice yo a mano sobre las primeras páginas. No es la medición de un extractor automático.
- La fecha de firma casi no se verificó.
- Los 3 enlaces vacíos no se reintentaron.
- Un solo mes (junio 2023). Meses distintos podrían tener otra calidad de enlaces.

## Riesgos

1. Acceso a los PDFs: los servidores del Estado no responden desde la nube, y las descargas con automatización de Chrome fallaron. Funcionó un script en la PC del autor (descargar_pdfs.bat) y la descarga manual. El estudio completo debe correr la descarga desde esa PC.
2. Costo y tiempo de OCR o visión sobre documentos largos.
3. Verdad de referencia imperfecta: el propio OCDS tiene errores (consorcios, montos). Hay que medirlo y tratarlo, no ocultarlo.

## Próximos pasos (Semana 2)

1. Ampliar a 50 contratos con el mismo script. Reintentar los 3 vacíos.
2. Construir dos extractores de familias distintas con salida estructurada.
3. Métricas por campo con intervalos de confianza, agrupando por entidad, y una taxonomía de errores.

## Decisiones del autor, sin resolver

- Qué sistema se usa como Extractor B.
- Presupuesto de API disponible.
- Horas por semana que puede dedicar.

## Precauciones

- Los contratos traen DNI, firmas y datos de contacto. Los PDFs no se suben a ningún repositorio público, solo enlaces y campos de empresa.
- Usar solo datos públicos del portal. Mantener separado el proyecto del trabajo en el MIMP.
