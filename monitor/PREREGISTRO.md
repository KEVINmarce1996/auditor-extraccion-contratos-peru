# Preregistro: monitor de confianza para extracción de documentos con IA

Versión 1.0, 2 de diciembre de 2026. Autor: Kevin Alonzo Marcelo Leyva. Redactado con apoyo de Claude (Anthropic).

Este documento se publica en el repositorio ANTES de correr el modelo sobre los 340 documentos. Fija la muestra, el protocolo, la definición de error, las señales, el análisis y los criterios de éxito. El hash del commit que lo contiene se cita en cualquier publicación de resultados. Todo cambio posterior se registra en la sección "Desviaciones", con fecha y motivo.

## 1. Pregunta

En la fase 1 (43 contratos, junio 2023) la confianza que Claude Haiku 5.5 declara por campo no separó aciertos de errores. Pregunta: ¿se puede construir, sin conocer la respuesta correcta, una señal por campo que identifique mejor los datos erróneos y decida qué revisar a mano?

## 2. Hipótesis

- H1 (principal). La señal combinada (sección 6) separa campos erróneos de correctos mejor que la confianza autodeclarada. Medida: diferencia de AUROC en el conjunto de prueba, con intervalo bootstrap al 95% por documento. H1 se acepta si el límite inferior del intervalo es mayor que 0.
- H2. Con un presupuesto de revisión del 20% de los campos (los más sospechosos), la señal combinada captura más errores que la confianza autodeclarada. Medida: recall de errores al 20% de cobertura, con intervalo bootstrap.
- Se reportan los resultados sean favorables o no.

## 3. Muestra

- 340 contratos con documento firmado, de los archivos OCDS mensuales de OECE: 2023-09 (95), 2024-01 (55), 2024-05 (95), 2024-09 (95).
- Estratos: categoría (bienes, servicios, obras) por tercil de monto dentro de cada mes; máximo un contrato por entidad en toda la muestra; se excluyen las 50 entidades de la fase 1. Estratos sin casos suficientes se completan al azar (marca `_extra`).
- Semilla 20261202. Script: `muestreo_340.js`. Lista de IDs: `ids_340.txt`. Cualquiera puede reproducir la lista exacta.
- Los archivos mensuales de OECE se actualizan. Entre el 2 y el 3 de diciembre de 2026 el archivo de 2024-09 pasó de 5,934 a 5,936 contratos con documento firmado, y eso cambia el sorteo de ese mes al repetir el script (los otros tres meses se reproducen idénticos). Por eso la muestra oficial es la lista congelada `ids_340.txt` (sorteo del 2 de diciembre de 2026) junto con `muestra_340.csv`, que guarda los valores OCDS de cada contrato tal como se descargaron (2023-09, 2024-01 y 2024-05 el 3 de diciembre; 2024-09 el 3 de diciembre buscando por ID). Su SHA-256 se publica en el mismo commit.
- Se espera que una parte de los enlaces no descargue (12% en la fase 1). Los no descargados se listan y se excluyen; no se reemplazan.
- Limitación conocida: obras de monto bajo tienen muy pocos casos en la población.

## 4. División desarrollo / prueba

- Desarrollo: contratos de 2023-09, 2024-01 y 2024-05 (hasta 245).
- Prueba: contratos de 2024-09 (hasta 95). No se miran sus resultados hasta que el método esté congelado (commit propio). La división temporal además funciona como prueba de deriva: el método se ajusta con meses anteriores y se evalúa en uno posterior.

## 5. Protocolo de extracción

- Extractor A: claude-haiku-5-5 por API, mismo prompt de la fase 1 (`scripts/extractor_A_haiku.bat`), max_tokens 1200, temperatura por defecto de la API (no se fija).
- Entrada: primeras 3 páginas y la última, a 130 dpi en JPG. Documentos de 4 páginas o menos: todas.
- Tres ejecuciones independientes por documento (A1, A2, A3). A1 es la extracción que se evalúa; A2 y A3 solo alimentan la señal de autoconsistencia. Si el presupuesto no alcanza, se corre solo A1 y la señal de autoconsistencia se declara no evaluada.
- Extractor B: Tesseract (spa) + reglas v2 congeladas de la fase 1 (`scripts/extractor_B_v2.py`), sin cambios.
- Las respuestas crudas de la API se guardan sin editar. Su hash SHA-256 se publica en un commit inmediatamente después de la ejecución y antes de calcular cualquier métrica.

## 6. Unidad de análisis, error y señales

Unidad: el par (documento, campo) para los 6 campos: entidad, proveedor, ruc_proveedor, monto, moneda, fecha_firma.

Campo erróneo (variable a predecir) = el valor de A1 no es correcto frente a la referencia adjudicada: valor distinto, valor inventado, o nulo cuando el dato sí está en las páginas enviadas. Se excluyen del análisis: RUC de consorcio no comparable, y "límite de protocolo" (el dato solo está en páginas no enviadas).

Referencia: OCDS, con adjudicación de cada discrepancia contra el PDF según las reglas de la fase 1 (`informes/diseno_semana2.md`): error del extractor, error del OCDS o ambiguo. Los ambiguos se excluyen y se cuentan.

Señales fijadas de antemano (todas calculables sin conocer la respuesta):
1. Confianza autodeclarada por A1 (línea base).
2. Desacuerdo A1 frente a B (con la normalización de `scripts/evaluar.py`).
3. Autoconsistencia: desacuerdo entre A1, A2 y A3.
4. Validaciones: dígito verificador del RUC (módulo 11, pesos 5,4,3,2,7,6,5,4,3,2; comprobado: los 41 RUC de 11 dígitos de la muestra de la fase 1 lo cumplen); fecha válida y dentro de 2015-2026; monto positivo; moneda en la lista permitida.
5. Coherencia: página citada por A1 dentro de las páginas enviadas; campo nulo.
6. Tipo de campo (variable categórica).

Señal combinada: regresión logística con regularización L2 sobre las señales 2 a 6 (y la 1 como variable más), ajustada solo con desarrollo. Hiperparámetro elegido por validación cruzada agrupada por documento dentro de desarrollo. No se prueban otros modelos sobre el conjunto de prueba.

## 7. Análisis

- Principal: H1 y H2 en prueba, con bootstrap de 2,000 réplicas por documento.
- Secundario: AUROC y recall al 20% de cada señal sola; curva riesgo-cobertura; calibración (ECE con 10 bins); exactitud por campo de A y B con intervalo de Wilson; costo por documento (tokens reales de la API) y latencia.
- Todo se reporta contra OCDS crudo y contra la referencia adjudicada.

## 8. Verificación humana

- Kevin revisa a ciegas una muestra aleatoria de 40 campos adjudicados (semilla 20261203), viendo el PDF y sin ver qué dijo el modelo ni la clasificación previa. Se reporta el porcentaje de acuerdo.
- Si es posible, una segunda persona revisa los mismos 40 y se reporta el acuerdo entre ambos.
- La adjudicación inicial la hace Claude (misma familia de modelos que el extractor). Esto se declara como limitación.

## 9. Qué cuenta como éxito y qué se publica

- Si H1 se acepta: se publica el monitor como herramienta, con los resultados.
- Si H1 no se acepta: se publica igual, con el mensaje "estas señales baratas no bastan para saber cuándo creerle a la IA".
- No se agregan señales ni se cambia el modelo después de ver el conjunto de prueba. Si se hace un análisis nuevo, se etiqueta como exploratorio.

## 10. Lo que se publica

Script de muestreo, IDs, prompt, scripts, respuestas crudas, hashes, tabla de adjudicación con evidencia (ID, página, valor del modelo, valor del PDF, valor OCDS), y los PDFs se enlazan a su URL pública del SEACE (no se redistribuyen). Cualquiera puede repetir 20 documentos al azar con su propia clave; se espera coincidencia en tasas, no en cada respuesta, porque el modelo no es determinista.

## Desviaciones

(Ninguna a la fecha de este commit.)
