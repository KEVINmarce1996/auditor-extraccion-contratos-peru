#!/usr/bin/env python3
"""Extractor B v2: reglas mejoradas sobre el texto OCR ya guardado (no repite el OCR).
Las reglas se ajustaron SOLO con los 12 documentos de desarrollo (DEV); el resto es prueba (TEST).
Uso: python3 -I extractor_B_v2.py DIR_TEXTO DIR_SALIDA"""
import sys, os, re, json, glob, importlib.util
here = os.path.dirname(os.path.abspath(__file__))
spec = importlib.util.spec_from_file_location("v1", os.path.join(here, "extractor_B_ocr_v1_congelado.py"))
v1 = importlib.util.module_from_spec(spec); spec.loader.exec_module(v1)

RUC = r"(?:10|15|16|17|20)\d{9}"
def limpia(s):
    s = re.sub(r"\s+", " ", s).strip(" .,:;\"'|")
    return s

def entidad(t):
    m = re.search(r"celebra[n]?\s+de\s+una\s+parte,?\s+(?:el\s+|la\s+|EL\s+|LA\s+)?(.{4,170}?)(?:,?\s+en\s+adelante|,?\s+con\s+R\.?\s?U\.?\s?C|,?\s+identificad|,?\s+debidamente)", t, re.I)
    if m: return limpia(m.group(1)), 1.0
    m = re.search(r"FACTURAR\s+A\s+NOMBRE\s+DE\s*:\s*(.{4,100}?)\s+RUC", t, re.I)
    if m: return limpia(m.group(1)), 0.9
    return v1.campo_entidad(t)

def proveedor(t):
    m = re.search(r"(?:de\s+(?:la\s+)?otra\s+parte|por\s+otra\s+parte),?\s+(?:y\s+de\s+otra\s+parte\s+)?(?:el\s+y\s+de\s+otra\s+parte\s+)?(?:el\s+|la\s+|los\s+|las\s+)?(?:“|\")?(CONSORCIO\s+[^,“”\"]{2,60}?)(?:”|\")?\s*(?:,|\s+integrado|\s+conformado|\s+con\s)", t, re.I)
    if m: return limpia(m.group(1)), 0.9
    m = re.search(r"(?:de\s+(?:la\s+)?otra\s+parte|por\s+otra\s+parte),?\s+(?:y\s+de\s+otra\s+parte\s+)?(?:el\s+y\s+de\s+otra\s+parte\s+)?(?:el\s+|la\s+|los\s+|las\s+)?(?:empresa\s+|se[ñn]or[a]?\s+|sra?\.?\s+|ing\.?\s+|abogado\s+|arq\.?\s+|econ\.?\s+|contador\s+)?(.{4,120}?),?\s+(?:con\s+R\.?\s?U\.?\s?C|identificad|con\s+registro|con\s+DNI)", t, re.I)
    if m: return limpia(m.group(1)), 1.0
    m = re.search(r"SE[ÑN]OR\(ES\)\s*:\s*(.{4,110}?)\s+(?:RUC|N[?°º]\s+Cuadro)", t, re.I)
    if m: return limpia(m.group(1)), 1.0
    return v1.campo_proveedor(t)

def ruc(t, prov):
    if prov and prov.upper().startswith("CONSORCIO"):
        return None, 0.8
    m = re.search(r"otra\s+parte.{0,320}?R\.?\s?U\.?\s?C\.?\s*(?:N[º°*?o%]{0,2}\.?\s*|Nro\.?\s*)?[:\-]?\s*(" + RUC + ")(?!\d)", t, re.I)
    if m: return m.group(1), 1.0
    m = re.search(r"SE[ÑN]OR\(ES\)\s*:.{0,160}?RUC\s*:?\s*(" + RUC + ")", t, re.I)
    if m: return m.group(1), 1.0
    return v1.campo_ruc(t)

def monto(t):
    for pat in (r"monto\s+(?:total\s+)?(?:del\s+(?:presente\s+)?contrato|contractual|total\s+de\s+la\s+contrataci[oó]n)[^0-9S$]{0,80}(?:S/\.?|US\$|\$)\s*([0-9][0-9.,\s]*[.,]\d{2})(?!\d)",
                r"asciende\s+a\s+(?:la\s+suma\s+de\s+)?(?:S/\.?|US\$|\$)\s*([0-9][0-9.,\s]*[.,]\d{2})(?!\d)",
                r"TOTAL\s+(?:S/\.?|US\$|\$)\s*([0-9][0-9.,\s]*[.,]\d{2})(?!\d)"):
        m = re.search(pat, t, re.I)
        if m:
            v = v1.num(m.group(1))
            if v: return v, 1.0
    return v1.campo_monto(t)

def fecha(t):
    m = re.search(r"(\d{1,2})\s*\|\s*(\d{1,2})\s*\|\s*(20\d{2})", t)
    if m and 1 <= int(m.group(2)) <= 12 and 1 <= int(m.group(1)) <= 31:
        return f"{m.group(3)}-{int(m.group(2)):02d}-{int(m.group(1)):02d}", 0.8
    for m in re.finditer(r"(?:firman|suscri|conformidad|celebra)[^.]{0,200}?(\d{1,2})\s*(?:d[ií]as?)?\s*(?:del?\s+)?(?:mes\s+de\s+)?(" + "|".join(v1.MESES) + r")\s*(?:del?\s+)?(?:a[ñn]o\s+)?(20\d{2})", t, re.I):
        return f"{m.group(3)}-{v1.MESES[m.group(2).lower()]:02d}-{int(m.group(1)):02d}", 0.9
    return None, 0.0

DEV = {"139472660","139478764","139482236","139471113","139481478","139491466","139493630","139466969","139507310","139473547","139473853","139495464"}

if __name__ == "__main__":
    carpeta, salida = sys.argv[1:3]
    os.makedirs(salida, exist_ok=True)
    for p in sorted(glob.glob(os.path.join(carpeta, "doc_*.txt"))):
        doc_id = re.search(r"doc_(\d+)", p).group(1)
        raw = open(p, encoding="utf-8").read()
        confs = [float(x) for x in re.findall(r"conf OCR ([0-9.]+)", raw)]
        cm = sum(confs) / len(confs) if confs else 0.0
        t = re.sub(r"=== PAGINA \d+.*?===", " ", raw); t = re.sub(r"\s+", " ", t)
        e, qe = entidad(t); pr, qp = proveedor(t); r, qr = ruc(t, pr); mo, qm = monto(t)
        mon, qmo = v1.campo_moneda(t); f, qf = fecha(t)
        res = {"doc_id": doc_id, "extractor": "B_v2_tesseract_reglas", "conjunto": "DEV" if doc_id in DEV else "TEST",
               "entidad": e, "proveedor": pr, "ruc_proveedor": r, "rucs_integrantes_consorcio": None,
               "monto": mo, "moneda": mon, "fecha_firma": f,
               "campos": {k: {"pagina": None, "confianza": round(q * cm, 3) if v is not None else 0.0}
                          for k, v, q in (("entidad", e, qe), ("proveedor", pr, qp), ("ruc_proveedor", r, qr),
                                          ("monto", mo, qm), ("moneda", mon, qmo), ("fecha_firma", f, qf))}}
        json.dump(res, open(os.path.join(salida, f"doc_{doc_id}.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print("listo", len(glob.glob(os.path.join(salida, "doc_*.json"))))
