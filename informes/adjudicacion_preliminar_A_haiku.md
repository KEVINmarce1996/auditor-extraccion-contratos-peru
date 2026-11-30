# Adjudicación preliminar de discrepancias del Extractor A (Claude Haiku 5.5)

Estado: PARCIAL. De las 37 discrepancias contra el OCDS, 6 se verificaron mirando la imagen o el texto del PDF y el resto se clasificó solo con el texto OCR. Las filas marcadas "por verificar" no deben citarse como definitivas.

## Entidad (11 discrepancias contra el OCDS crudo)
- Diferencia de nombre, mismo organismo (9, por verificar de forma visual): 139475033, 139479561, 139479490, 152872606, 139475524, 139472406, 139537580, 139464546, 139478854. El OCDS antepone "GOBIERNO REGIONAL DE ..." o usa el nombre de la unidad ejecutora, y el documento trae solo el nombre corto. En 139478854 el nombre del programa difiere, posible cambio de denominación.
- Diferencia real, el documento trae otra entidad que el OCDS (2): 139487115 (documento: Comando Logístico del Ejército; OCDS: Agencia de Compras de las Fuerzas Armadas), 139482236 (documento: Comando de Salud del Ejército; OCDS: Ejército Peruano; podría ser una unidad del mismo organismo).
- Consecuencia para la métrica: la regla de similitud estricta (0.80) subestima a Claude en entidad. Se reportará la exactitud estricta (74%) y una exactitud con regla de contención de nombres, y la regla se declara como fijada después de ver los resultados.

## Fecha de firma (14 discrepancias)
- Verificado en el PDF, error del OCDS: 139507310 (el contrato dice "18 de julio de 2023", el OCDS dice 2023-08-18).
- Verificado en el texto, el OCDS difiere en un día del documento: 139517806 (documento: 24 de agosto de 2023; OCDS: 2023-08-23).
- Órdenes de compra, la fecha del documento es la de emisión y el OCDS difiere en un día: 139486042 (02/08 contra 08-03), 139491775 (14/08 contra 08-15), 139479490 (18/07 contra 07-19). Clasificación: ambiguo, porque no está claro si el OCDS registra firma o registro.
- Error de omisión de Claude, verificado en el PDF: 139462784 (la orden de compra trae 13/06/2023 en el recuadro de fecha y el OCDS dice 2023-06-13, pero Claude devolvió nulo).
- Nulo de Claude sin fecha visible en las páginas leídas (8, por verificar): 139489369, 152677822, 139481478, 152872606, 139475524, 139478854, 139487115, 139490872. En los contratos largos la fecha de firma puede estar en una página intermedia que el protocolo no lee (primeras 3 y última).

## Monto (5 discrepancias)
- 139473547: Claude leyó 320,300 y el OCDS dice 320,000. Es el mismo caso verificado en la Fase 1, el PDF dice 320,300: error del OCDS.
- Nulo de Claude (4): 139507140 verificado, el monto no está en las páginas leídas (el contrato lo trae en una cláusula posterior), por lo que el nulo es correcto y no un error. Los otros 3 (139478854, 139490872, 139493249) por verificar con el mismo criterio.

## Proveedor (2) y RUC / moneda
- Proveedor: tras corregir la codificación (tildes y eñes), quedan 2 discrepancias: 139478854 (Claude escribe "VIC OMAR TOMAILLA MIÑANO" y el OCDS "TOMAILLA MIÑANO VIC OMAR": mismo nombre con otro orden, no es error) y 139537580 (el OCDS tiene dos razones sociales unidas, Claude solo la primera: por verificar).
- RUC: 2 nulos de Claude, por verificar. Moneda: 3 nulos, por verificar.

## Limitación del protocolo a declarar
El Extractor A lee solo las primeras 3 páginas y la última. Esto produce nulos legítimos cuando el dato está en el medio del documento. Esa limitación es de diseño y se reporta aparte de los errores del modelo.
