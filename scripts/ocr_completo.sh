#!/bin/bash
# OCR de TODAS las paginas de un documento (para verificar datos fuera de las paginas leidas por el extractor)
# Uso: ocr_completo.sh PDF SALIDA_TXT
f="$1"; n=$(pdfinfo "$f" | awk '/^Pages:/{print $2}'); : > "$2"
for p in $(seq 1 $n); do
  pdftoppm -r 150 -f $p -l $p -gray -png -singlefile "$f" /tmp/ocrp_$$ && echo "=== PAGINA $p ===" >> "$2" && tesseract /tmp/ocrp_$$.png - -l spa --psm 6 2>/dev/null >> "$2"
done; rm -f /tmp/ocrp_$$.png
