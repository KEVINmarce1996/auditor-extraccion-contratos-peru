#!/usr/bin/env python3
"""Extractor B: OCR abierto (Tesseract, español) + reglas. Sin modelos de lenguaje.

Uso: python3 -I extractor_B_ocr.py DIR_PDFS DIR_SALIDA [doc_id ...]
Entrada: primeras 3 páginas + última (según diseno_semana2.md).
Salida: DIR_SALIDA/doc_ID.json con el esquema de esquema_campos.json y texto OCR crudo en DIR_SALIDA/texto/.
La confianza de cada campo = confianza media de Tesseract en la página × calidad de la regla (0.6 a 1.0).
"""
import sys, os, re, json, subprocess, tempfile, glob
import pytesseract
from PIL import Image

MESES = {m: i + 1 for i, m in enumerate(
    ["enero", "febrero", "marzo", "abril", "mayo", "junio", "julio", "agosto",
     "setiembre", "octubre", "noviembre", "diciembre"])}
MESES["septiembre"] = 9


def paginas(pdf):
    try:
        out = subprocess.run(["pdfinfo", pdf], capture_output=True, text=True, timeout=60).stdout
        return int(re.search(r"Pages:\s+(\d+)", out).group(1))
    except Exception:
        return 0


def ocr_pagina(pdf, n, tmp):
    base = os.path.join(tmp, f"p{n}")
    subprocess.run(["pdftoppm", "-r", "200", "-f", str(n), "-l", str(n), "-gray", "-png", pdf, base],
                   check=True, timeout=180)
    img = glob.glob(base + "*.png")[0]
    d = pytesseract.image_to_data(Image.open(img), lang="spa", config="--psm 6",
                                  output_type=pytesseract.Output.DICT)
    lineas, confs, cur, key = [], [], [], None
    for t, c, b, p, l in zip(d["text"], d["conf"], d["block_num"], d["par_num"], d["line_num"]):
        if not t.strip():
            continue
        k = (b, p, l)
        if key is not None and k != key:
            lineas.append(" ".join(cur)); cur = []
        key = k; cur.append(t)
        if float(c) >= 0:
            confs.append(float(c))
    if cur:
        lineas.append(" ".join(cur))
    os.remove(img)
    return "\n".join(lineas), (sum(confs) / len(confs) / 100 if confs else 0.0)


def num(s):
    s = s.replace(" ", "")
    if re.search(r",\d{2}$", s) and "." in s:       # 1.234,56
        s = s.replace(".", "").replace(",", ".")
    else:
        s = s.replace(",", "")
    try:
        return float(s)
    except ValueError:
        return None


def ctx(texto, pos, n=90):
    return texto[max(0, pos - n):pos].lower()


def campo_ruc(texto):
    cand = []
    for m in re.finditer(r"(?<!\d)((?:10|15|16|17|20)\d{9})(?!\d)", texto):
        c = ctx(texto, m.start(), 220)
        s = 0
        s += 2 * any(k in c for k in ("proveedor", "contratista", "señor", "adjudicatari", "empresa", "consorcio"))
        s -= 2 * any(k in c for k in ("entidad", "unidad ejecutora", "municipalidad", "ministerio", "gobierno"))
        cand.append((s, -m.start(), m.group(1)))
    if not cand:
        return None, 0.0
    cand.sort(reverse=True)
    return cand[0][2], (1.0 if cand[0][0] > 0 else 0.7)


def campo_monto(texto):
    cand = []
    for m in re.finditer(r"(?:S/\.?|S\/|US\$|\$|USD)\s*([0-9][0-9.,\s]{2,18}[.,]\d{2})(?!\d)", texto):
        v = num(m.group(1))
        if v is None or v <= 0:
            continue
        c = ctx(texto, m.start(), 90)
        s = sum(2 for k in ("monto total", "monto del contrato", "monto contractual", "asciende", "precio total", "total")
                if k in c)
        cand.append((s, v))
    for m in re.finditer(r"(?:^|\s)([0-9]{1,3}(?:[.,][0-9]{3})*[.,]\d{2})(?!\d)", texto):   # total de órdenes de compra
        v = num(m.group(1))
        if v and v > 0:
            c = ctx(texto, m.start(), 40)
            cand.append((3 if "total" in c else 0, v))
    if not cand:
        return None, 0.0
    best = max(cand, key=lambda x: (x[0], cand.count(x)))
    return best[1], (1.0 if best[0] >= 2 else 0.6)


def campo_moneda(texto):
    t = texto.lower()
    if re.search(r"us\$|dólares|dolares|usd", t):
        return "USD", 0.9
    if re.search(r"s/|soles|nuevos soles", t):
        return "PEN", 0.9
    return None, 0.0


def campo_fecha(texto):
    cand = []
    for m in re.finditer(r"(\d{1,2})\s*(?:de|del)?\s*(?:mes de\s*)?(" + "|".join(MESES) + r")\s*(?:de|del)?\s*(20\d{2})", texto, re.I):
        c = ctx(texto, m.start(), 120) + texto[m.end():m.end() + 60].lower()
        s = 2 * any(k in c for k in ("firma", "suscri", "lima", "en señal", "conformidad", "celebr"))
        cand.append((s, m.start(), f"{m.group(3)}-{MESES[m.group(2).lower()]:02d}-{int(m.group(1)):02d}"))
    if not cand:
        return None, 0.0
    cand.sort(key=lambda x: (x[0], x[1]), reverse=True)
    return cand[0][2], (0.9 if cand[0][0] > 0 else 0.5)


def campo_proveedor(texto):
    pats = [r"Se[ñn]or\(es\)\s*:\s*([^\n]{4,100}?)(?:\s+N[?°º]|\n|$)",
            r"\by\s+(?:la\s+empresa\s+|el\s+se[ñn]or\s+|la\s+se[ñn]ora\s+|el\s+|la\s+)?([A-ZÁÉÍÓÚÑ0-9][A-ZÁÉÍÓÚÑ0-9 .,&'\-]{4,90}?)[,\s]+(?:con\s+RUC|identificad[oa]|con\s+DNI|domiciliad)",
            r"(?:CONTRATISTA|PROVEEDOR)\s*:\s*([^\n]{4,100})"]
    for i, p in enumerate(pats):
        m = re.search(p, texto)
        if m:
            return m.group(1).strip(" .,:;"), (1.0 if i == 0 else 0.8)
    return None, 0.0


def campo_entidad(texto):
    pats = [r"UNIDAD\s+EJECUTORA\s*:\s*(?:\d+\s+)?([^\n]{4,110}?)(?:\s+(?:Fecha|\d{1,2}\s*\|)|\n)",
            r"de\s+una\s+parte,?\s+(?:el\s+|la\s+)?([A-ZÁÉÍÓÚÑ][A-ZÁÉÍÓÚÑa-záéíóúñ0-9 .,&'\-]{5,110}?)[,\s]+(?:con\s+RUC|identificad[oa]|representad[oa]|debidamente)",
            r"\bENTIDAD\s*:\s*([^\n]{4,110})"]
    for i, p in enumerate(pats):
        m = re.search(p, texto)
        if m:
            return m.group(1).strip(" .,:;"), (1.0 if i == 0 else 0.8)
    return None, 0.0


def extraer(pdf, salida):
    doc_id = re.search(r"doc_(\d+)", os.path.basename(pdf)).group(1)
    n = paginas(pdf)
    sel = list(range(1, n + 1)) if n <= 4 else [1, 2, 3, n]
    textos, confs, nombres = [], {}, {}
    with tempfile.TemporaryDirectory() as tmp:
        for p in sel:
            try:
                t, c = ocr_pagina(pdf, p, tmp)
            except Exception as e:
                t, c = "", 0.0
            textos.append((p, t, c))
    os.makedirs(os.path.join(salida, "texto"), exist_ok=True)
    with open(os.path.join(salida, "texto", f"doc_{doc_id}.txt"), "w", encoding="utf-8") as f:
        for p, t, c in textos:
            f.write(f"\n=== PAGINA {p} (conf OCR {c:.2f}) ===\n{t}\n")
    todo = "\n".join(t for _, t, _ in textos)
    conf_medio = (sum(c for _, _, c in textos) / len(textos)) if textos else 0.0
    res = {"doc_id": doc_id, "paginas_total": n, "paginas_leidas": sel, "extractor": "B_tesseract_reglas"}
    campos = {}
    for nombre, fn, fuente in (("entidad", campo_entidad, todo), ("proveedor", campo_proveedor, todo),
                               ("ruc_proveedor", campo_ruc, todo), ("monto", campo_monto, todo),
                               ("moneda", campo_moneda, todo)):
        v, q = fn(fuente)
        res[nombre] = v
        pag = next((p for p, t, _ in textos if v is not None and str(v)[:12].upper() in t.upper()), None)
        campos[nombre] = {"pagina": pag, "confianza": round(q * conf_medio, 3) if v is not None else 0.0}
    ult = textos[-1][1] if textos else ""
    v, q = campo_fecha(ult) if campo_fecha(ult)[0] else campo_fecha(todo)
    res["fecha_firma"] = v
    campos["fecha_firma"] = {"pagina": None, "confianza": round(q * conf_medio, 3) if v else 0.0}
    res["rucs_integrantes_consorcio"] = None
    res["campos"] = campos
    with open(os.path.join(salida, f"doc_{doc_id}.json"), "w", encoding="utf-8") as f:
        json.dump(res, f, ensure_ascii=False, indent=1)
    return res


if __name__ == "__main__":
    carpeta, salida = sys.argv[1], sys.argv[2]
    ids = sys.argv[3:]
    pdfs = [os.path.join(carpeta, f"doc_{i}.pdf") for i in ids] if ids else sorted(glob.glob(os.path.join(carpeta, "doc_*.pdf")))
    os.makedirs(salida, exist_ok=True)
    for pdf in pdfs:
        if os.path.getsize(pdf) == 0:
            continue
        try:
            r = extraer(pdf, salida)
            print(r["doc_id"], r["paginas_total"], r["ruc_proveedor"], r["monto"], r["proveedor"], flush=True)
        except Exception as e:
            print("ERROR", pdf, e, flush=True)
