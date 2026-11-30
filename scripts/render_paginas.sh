#!/bin/bash
# Renderiza primeras 3 páginas + última a JPEG (130 dpi, lado largo ~1500 px) para el Extractor A.
# Uso: render_paginas.sh DIR_PDFS DIR_SALIDA
for f in "$1"/doc_*.pdf; do
  [ -s "$f" ] || continue
  id=$(basename "$f" .pdf | sed 's/doc_//')
  n=$(pdfinfo "$f" 2>/dev/null | awk '/^Pages:/{print $2}')
  [ -z "$n" ] && continue
  if [ "$n" -le 4 ]; then pags=$(seq 1 $n); else pags="1 2 3 $n"; fi
  for p in $pags; do
    out="$2/doc_${id}_p${p}"
    [ -f "$out.jpg" ] || pdftoppm -r 130 -f $p -l $p -jpeg -jpegopt quality=80 -singlefile "$f" "$out"
  done
done
