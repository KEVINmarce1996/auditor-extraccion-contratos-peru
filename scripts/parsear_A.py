#!/usr/bin/env python3
"""Convierte las respuestas crudas de la API (salida_A_*) al esquema de esquema_campos.json.
Uso: python3 -I parsear_A.py DIR_CRUDO DIR_SALIDA"""
import sys, os, json, re, glob
crudo, salida = sys.argv[1:3]
os.makedirs(salida, exist_ok=True)
malos = 0
for p in sorted(glob.glob(os.path.join(crudo, "doc_*.json"))):
    doc_id = re.search(r"doc_(\d+)", p).group(1)
    r = json.load(open(p, encoding="utf-8-sig"))
    c = r["content"]; c = c if isinstance(c, list) else [c]
    texto = "".join(b.get("text", "") for b in c if b.get("type") == "text")
    m = re.search(r"\{.*\}", texto, re.S)
    try:
        d = json.loads(m.group(0))
    except Exception:
        malos += 1; print("JSON invalido:", doc_id, texto[:120]); continue
    def arreglar(x):  # PowerShell 5.1 decodifica la respuesta como latin-1: se revierte
        if isinstance(x, str) and re.search("[\u00c2\u00c3]", x):
            try: return x.encode("latin-1").decode("utf-8")
            except Exception: return x
        if isinstance(x, dict): return {k: arreglar(v) for k, v in x.items()}
        if isinstance(x, list): return [arreglar(v) for v in x]
        return x
    d = arreglar(d)
    d["doc_id"] = doc_id
    d["extractor"] = "A_" + r.get("model", "claude")
    d["tokens"] = r.get("usage", {})
    json.dump(d, open(os.path.join(salida, f"doc_{doc_id}.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("parseados:", len(glob.glob(os.path.join(salida, "doc_*.json"))), "invalidos:", malos)
