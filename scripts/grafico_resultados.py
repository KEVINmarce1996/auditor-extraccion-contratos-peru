#!/usr/bin/env python3
"""Grafico de exactitud por campo: Claude Haiku 5.5 (A) frente a Tesseract + reglas v2 (B) en documentos de prueba."""
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
campos = ["Proveedor", "RUC", "Moneda", "Monto", "Entidad", "Fecha de firma"]
n      = [31, 26, 31, 31, 31, 31]
A = [97, 96, 90, 87, 68, 61]   # Claude Haiku 5.5, lee la imagen
B = [61, 88, 90, 65, 32, 19]   # Tesseract + reglas v2
BLUE, ORANGE, INK, MUTED = "#257de0", "#f47230", "#191919", "#666666"
fig, ax = plt.subplots(figsize=(12, 6.27), dpi=100)
fig.patch.set_facecolor("white"); ax.set_facecolor("white")
w = 0.36
xs = range(len(campos))
ba = ax.bar([x - w/2 - 0.01 for x in xs], A, w, color=BLUE, label="Claude Haiku 5.5 (lee la imagen)")
bb = ax.bar([x + w/2 + 0.01 for x in xs], B, w, color=ORANGE, label="Tesseract + reglas (OCR abierto)")
for bars in (ba, bb):
    for r in bars:
        ax.text(r.get_x() + r.get_width()/2, r.get_height() + 1.5, f"{r.get_height():.0f}%", ha="center", va="bottom", fontsize=12, color=INK)
ax.set_xticks(list(xs)); ax.set_xticklabels([f"{c}\n(n={k})" for c, k in zip(campos, n)], fontsize=11, color=INK)
ax.set_ylim(0, 112); ax.set_yticks([0, 25, 50, 75, 100]); ax.set_yticklabels([f"{v}%" for v in (0, 25, 50, 75, 100)], color=MUTED, fontsize=10)
ax.yaxis.grid(True, color="#e6e6e6", linewidth=1); ax.set_axisbelow(True)
for s in ("top", "right", "left"): ax.spines[s].set_visible(False)
ax.spines["bottom"].set_color("#cccccc"); ax.tick_params(length=0)
fig.text(0.06, 0.945, "Exactitud por campo frente a la base oficial de contrataciones (OCDS)", fontsize=17, fontweight="bold", color=INK, ha="left")
fig.text(0.06, 0.895, "Contratos escaneados del Estado peruano (junio 2023). Solo documentos no usados para afinar las reglas.", fontsize=11, color=MUTED, ha="left")
ax.legend(loc="upper right", bbox_to_anchor=(1.0, 1.0), frameon=False, fontsize=11, ncol=1)
AUTOR = "Kevin"  # editar con nombre completo
fig.text(0.06, 0.055, "Referencia: OCDS sin corregir. Algunas diferencias resultaron ser errores de la base oficial.", fontsize=9.5, color=MUTED, ha="left")
fig.text(0.06, 0.02, f"Fuente: OECE / SEACE (OCDS), contratos de junio 2023, n=43 documentos. Análisis y gráfico: {AUTOR}", fontsize=9.5, color=MUTED, ha="left")
plt.subplots_adjust(left=0.06, right=0.98, top=0.82, bottom=0.19)
fig.savefig("../assets/grafico_exactitud.png")
