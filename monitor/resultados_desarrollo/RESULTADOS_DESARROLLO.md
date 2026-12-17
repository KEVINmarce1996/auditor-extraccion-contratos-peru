# Monitor de calidad: resultados de los meses de desarrollo

Estado al 15 de diciembre de 2026. Meses revisados: 2023-09, 2024-01 y 2024-05. El mes de prueba (2024-09) sigue cerrado y no se ha mirado.

## Qué se midió

Claude Haiku (claude-haiku-5-5) leyó contratos y órdenes de compra escaneados del SEACE y extrajo seis datos: entidad, proveedor, RUC del proveedor, monto, moneda y fecha de firma. El prompt es el mismo de la fase 1 (`scripts/extractor_A_haiku.bat`). Las respuestas crudas se publicaron con su hash SHA-256 antes de calcular cualquier métrica (`MANIFIESTO_SHA256.txt`).

## Resultados

| Indicador | Valor |
|---|---|
| Documentos con PDF en desarrollo | 208 |
| Respuestas cortadas (JSON incompleto por límite de 1200 tokens) | 12 (5.8%) |
| Documentos evaluados | 196 |
| Campos evaluados (sin ambiguos) | 1,171 |
| Errores de Haiku | 28 (2.4%, IC 95%: 1.7% a 3.4%) |
| Errores en fecha de firma | 25 de 195 campos (12.8%) |
| Errores en monto y moneda | 0 |

Tipos de error:
- 14 omisiones: el dato estaba en la página y Haiku devolvió null. Casi todas son fechas en el recuadro de órdenes de compra.
- 11 fechas equivocadas: Haiku tomó la fecha del contrato de consorcio o de la legalización notarial, no la de la firma con la entidad.
- 3 lecturas equivocadas: una entidad, un proveedor y un RUC (el RUC equivocado pasa el dígito verificador).

## ¿La confianza que reporta Haiku avisa de sus errores?

En parte, sí.
- AUROC de la confianza para separar errores de aciertos: 0.90 (IC 95% por bootstrap de documentos: 0.85 a 0.94).
- Si se revisa a mano el 20% de campos con menor confianza, se encuentran 23 de los 28 errores.
- Pero 10 de los 28 errores tenían confianza de 0.8 o más. Son sobre todo fechas de consorcio o notario.

Este análisis es exploratorio: se hizo sobre datos de desarrollo y debe confirmarse en el mes de prueba.

## La base oficial también falla

De los 186 desacuerdos entre Haiku y el OCDS, 28 eran error de Haiku y 21 eran datos del OCDS que no coinciden con el PDF (fechas, montos, entidades y RUC). El resto eran nombres equivalentes escritos de otra forma, o datos que no estaban en las páginas enviadas.

## Cómo se revisó y sus límites

- La comparación con el OCDS usa las reglas de `scripts/evaluar.py`. Los campos en que Haiku y el OCDS coinciden se asumieron correctos y no se revisaron a mano.
- Cada desacuerdo se juzgó con las reglas del propio prompt. Por ejemplo, la fecha de una orden de compra cuenta como fecha de firma, y la fecha notarial o del consorcio no cuenta.
- Primera revisión: Claude. Segunda revisión: Kevin, sobre 40 casos al azar (semilla 20261203), con ayuda de Claude Opus para ordenar la evidencia. La segunda revisión encontró que la primera había dado por buenas varias omisiones de Haiku; con eso se rehízo la revisión de todos los nulos.
- Los nulos que no estaban en la muestra se verificaron con OCR de las páginas enviadas y revisión visual de los casos con indicios de fecha o monto. Puede quedar algún error no detectado.
- 37 PDF de 2023-09 no se pudieron descargar y no se reemplazaron.

## Evidencia

`imagenes/` tiene una imagen por caso (los 28 errores, los 5 ambiguos y los 40 de la muestra), con la página que vio Haiku, su valor, el valor del OCDS y la clase. `indice_evidencia.csv` las lista y `adjudicacion_desarrollo_v2.csv` tiene los 186 desacuerdos.

## Desviaciones del preregistro

1. El extractor B se ejecutó en la nube con OCR de 200 dpi y reglas v2.
2. La adjudicación se rehízo (v2) después de la revisión de Kevin, aplicando las reglas del prompt.
3. Se reporta un análisis exploratorio de la confianza en desarrollo antes de congelar el método combinado.
