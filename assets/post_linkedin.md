Audité una IA contra datos oficiales del Estado peruano.

Resultado incómodo: cuando el modelo dice "estoy seguro", no es más probable que acierte.

Tomé 43 contratos escaneados del SEACE (junio 2023) y comparé dos formas de leerlos contra los datos abiertos oficiales (OCDS):

→ Claude Haiku 5.5, que lee la imagen de la página
→ Tesseract + reglas, la opción abierta y gratuita

Qué encontré (documentos que no usé para afinar las reglas):

• Proveedor: 97% vs 61%
• RUC: 96% vs 88%
• Moneda: 90% en ambos
• Monto: 87% vs 65%
• Entidad: 68% vs 32%
• Fecha de firma: 61% vs 19%

Costo real de procesar los 43 documentos con el modelo: 5 centavos de dólar.

Lo que más me sorprendió:
1. La confianza que declara el modelo no separó aciertos de errores.
2. Parte de los "errores" eran de la base oficial. Por ejemplo, un monto de 320,300 en OCDS frente a 320,000 en el contrato, o una fecha de firma distinta a la del documento.
3. Muchos vacíos en la fecha no eran fallas del modelo: la fecha estaba en una página que mi protocolo no le mostró.

Límites, para ser honesto:
• Muestra pequeña: 43 documentos, 6 PDFs más no se pudieron descargar.
• Revisé los desacuerdos yo mismo, con apoyo de IA. No fue una auditoría independiente.
• Un solo mes y un solo tipo de documento.

El método, los scripts y los resultados están abiertos para que cualquiera los repita o los refute (enlace en el primer comentario).

Si trabajas con documentos escaneados y IA: ¿cómo verificas hoy que lo que extrae es correcto?
