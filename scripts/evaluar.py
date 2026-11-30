#!/usr/bin/env python3
"""Evalúa un extractor contra el OCDS (referencia cruda).
Uso: python3 -I evaluar.py MUESTRA.csv DIR_JSON SALIDA.csv
Reglas según diseno_semana2.md. Imprime exactitud por campo con intervalo de Wilson 95%.
"""
import sys, csv, json, os, re, unicodedata, math
from difflib import SequenceMatcher


def norm(s):
    s = unicodedata.normalize("NFKD", str(s or "")).encode("ascii", "ignore").decode().upper()
    s = re.sub(r"\b(S\.?A\.?C\.?|S\.?A\.?|E\.?I\.?R\.?L\.?|S\.?R\.?L\.?|SAC|EIRL|SRL)\b", " ", s)
    s = re.sub(r"[^A-Z0-9 ]", " ", s)
    return " ".join(s.split())


def sim(a, b):
    a, b = norm(a), norm(b)
    if not a or not b:
        return 0.0
    ta, tb = set(a.split()), set(b.split())
    jac = len(ta & tb) / len(ta | tb)
    return max(jac, SequenceMatcher(None, a, b).ratio())


def wilson(k, n, z=1.96):
    if n == 0:
        return (0, 0)
    p = k / n
    d = 1 + z * z / n
    c = (p + z * z / (2 * n)) / d
    h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return (max(0, c - h), min(1, c + h))


def comparar(campo, ref, ext):
    if campo == "ruc_proveedor":
        if not re.fullmatch(r"\d{11}", str(ref or "")):
            return "no_comparable"
        return "correcto" if str(ext) == str(ref) else ("ausente" if ext is None else "incorrecto")
    if ext is None:
        return "ausente"
    if campo == "monto":
        return "correcto" if abs(float(ext) - float(ref)) < 0.01 else "incorrecto"
    if campo == "moneda":
        return "correcto" if ext == ref else "incorrecto"
    if campo == "fecha_firma":
        return "correcto" if str(ext)[:10] == str(ref)[:10] else "incorrecto"
    if campo == "proveedor":
        return "correcto" if sim(ext, ref) >= 0.90 else "incorrecto"
    if campo == "entidad":
        return "correcto" if sim(ext, ref) >= 0.80 else "incorrecto"


if __name__ == "__main__":
    muestra, carpeta, salida = sys.argv[1:4]
    filas, resumen = [], {}
    for r in csv.DictReader(open(muestra, encoding="utf-8")):
        p = os.path.join(carpeta, f"doc_{r['doc_id_contrato']}.json")
        if not os.path.exists(p):
            continue
        e = json.load(open(p, encoding="utf-8"))
        ref = {"entidad": r["entidad"], "proveedor": r["proveedor"], "ruc_proveedor": r["ruc_ocds"],
               "monto": r["monto"], "moneda": r["moneda"], "fecha_firma": r["fecha_firma"]}
        for c, v in ref.items():
            res = comparar(c, v, e.get(c))
            conf = e["campos"].get(c, {}).get("confianza", 0.0)
            filas.append({"doc_id": e["doc_id"], "campo": c, "ocds": v, "extraido": e.get(c), "resultado": res, "confianza": conf})
            resumen.setdefault(c, []).append(res)
    with open(salida, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(filas[0].keys()))
        w.writeheader(); w.writerows(filas)
    print(f"{'campo':14}{'n':>4}{'correcto':>9}{'incorr.':>8}{'ausente':>8}   exactitud [IC95% Wilson]")
    for c, lst in resumen.items():
        lst2 = [x for x in lst if x != "no_comparable"]
        n, k = len(lst2), lst2.count("correcto")
        lo, hi = wilson(k, n)
        print(f"{c:14}{n:>4}{k:>9}{lst2.count('incorrecto'):>8}{lst2.count('ausente'):>8}   {k/n:.0%} [{lo:.0%}-{hi:.0%}]" if n else c)
