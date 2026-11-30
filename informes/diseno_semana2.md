# Diseño de la Semana 2: campos, reglas de calificación y protocolo

Estado: PROPUESTA. Las reglas se fijan antes de ver los resultados de los extractores, para no ajustarlas a favor de ninguno.

## 1. Campos a extraer (6 de cabecera)

| Campo | Qué es | Fuente en el OCDS |
|---|---|---|
| entidad | Entidad contratante | buyer.name |
| proveedor | Razón social o nombre del contratista | awards[].suppliers[].name |
| ruc_proveedor | RUC de 11 dígitos del contratista | parties[].identifier.id (esquema PE-RUC) |
| monto | Monto total del contrato | contracts[].value.amount |
| moneda | PEN, USD, EUR, GBP | contracts[].value.currency |
| fecha_firma | Fecha de firma del contrato | contracts[].dateSigned |

Campos de apoyo, no entran en la nota principal: nomenclatura del proceso (ejemplo AS-SM-11-2023-EP/UO 0790) y objeto del contrato.

## 2. Reglas de normalización y comparación

- monto: número en la moneda del contrato. Se quitan "S/", comas y espacios. Acierto si la diferencia absoluta es menor a 0.01. Además se reporta la diferencia relativa de los errores, porque no es lo mismo S/ 300 sobre 320,000 que un monto distinto por completo.
- ruc_proveedor: 11 dígitos exactos. Casos especiales:
  - Consorcio: el OCDS trae un código interno de 6 dígitos que no es un RUC. Se marca "no comparable" y sale del denominador. El extractor debe devolver la lista de RUC de los integrantes, que se evalúa aparte.
  - Persona natural sin RUC impreso en el PDF (solo DNI): "no presente en el documento", no cuenta como error.
- proveedor: mayúsculas, sin tildes ni puntuación, y sin variantes de sufijo societario (S.A.C., SAC, E.I.R.L., EIRL). Acierto si la similitud por tokens es de al menos 0.90. El umbral se confirma con una revisión manual de 10 casos antes de usarlo.
- entidad: misma normalización. Acierto si la similitud es de al menos 0.80, porque el OCDS suele traer nombres más largos (ejemplo "Gobierno Regional de Piura - Dirección Regional de Agricultura").
- fecha_firma: formato AAAA-MM-DD, coincidencia exacta del día. Si el documento no trae fecha de firma, el extractor debe devolver nulo y eso se califica como "ausente correcto", no como error. En los 12 PDFs leídos hasta ahora, la fecha de firma solo se verificó en 2.

## 3. Resultado por campo (por documento)

Cada campo cae en una de cuatro categorías:
- correcto
- incorrecto (valor distinto al de referencia)
- ausente correcto (el campo no está en el documento y el modelo dijo nulo)
- inventado (el campo no está en el documento y el modelo dio un valor)

"Inventado" es la categoría más grave para una auditoría y se reporta por separado, no mezclada con "incorrecto".

## 4. Verdad de referencia

El OCDS es la referencia principal, pero ya vimos que tiene errores (Universidad San Martín: S/ 320,000 en el OCDS y S/ 320,300 en el PDF; consorcios con código en lugar de RUC). Por eso:
- Toda discrepancia entre extractor y OCDS se revisa a mano contra el PDF.
- Cada caso queda etiquetado como "error del extractor", "error del OCDS" o "ambiguo".
- Las métricas se reportan dos veces: contra el OCDS tal cual y contra la referencia ya adjudicada. La diferencia entre ambas es un resultado del estudio.

## 5. Métricas

- Exactitud por campo con intervalo de Wilson al 95%.
- Comparación A frente a B sobre los mismos documentos con la prueba de McNemar (pareada).
- La muestra tiene 1 contrato por entidad, así que cada documento es independiente. El bootstrap por entidad es equivalente al bootstrap por documento. Se deja explícito.
- Curva riesgo-cobertura: cada extractor entrega una confianza por campo y se mide cuánto error queda al aceptar solo los campos más seguros. Pendiente decidir de dónde sale la confianza en el Extractor B (OCR).
- Taxonomía de errores: lectura mal hecha por el OCR, escaneo ilegible, campo en otra página, formato de monto, consorcio, ambigüedad del documento.

## 6. Protocolo de ejecución

1. Medir el costo con 3 contratos antes de correr los 50. Reportar costo por documento y por página.
2. Entrada: primeras 3 páginas más la última (fecha de firma). Para documentos de 3 páginas o menos, todas.
3. Salida del Extractor A: JSON con los 6 campos, la página de donde sale cada uno y una confianza de 0 a 1.
4. Extractor B: OCR abierto más reglas, mismo formato de salida.
5. Ambos corren sobre los mismos 50 documentos. Los resultados se guardan crudos para poder repetir el cálculo.

## 7. Qué falta decidir

- Qué extractor es el B (propuesta: OCR abierto más reglas).
- Tope de presupuesto de API.
- Si el OCR corre en la PC del autor (los PDFs ya están ahí).
