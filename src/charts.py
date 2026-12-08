"""EP-style chart. Usage: python src/charts.py results figures [en|es]"""
import json
import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402

OUT, FIG = Path(sys.argv[1]), Path(sys.argv[2])
LANG = sys.argv[3] if len(sys.argv) > 3 else "en"
FIG.mkdir(parents=True, exist_ok=True)
NAVY, GOLD, MUTED, GRID = "#0B1B33", "#B8862A", "#6B7280", "#E5E1D6"
plt.rcParams.update({"font.family": ["DejaVu Sans"], "axes.edgecolor": MUTED, "text.color": NAVY,
                     "xtick.color": NAVY, "ytick.color": NAVY, "axes.labelcolor": NAVY, "font.size": 12.5})
S = json.loads((OUT / "summary.json").read_text(encoding="utf-8"))
rb = S["risk_by_drop"]
# merge the two smallest-drop bins into the pre-registered alert group (≤ -1.5 mph)
n0, n1 = rb[0]["outings"], rb[1]["outings"]
merged = {"bin": "≤ -1.5", "outings": n0 + n1,
          "risk_3_30": (rb[0]["risk_3_30"] * n0 + rb[1]["risk_3_30"] * n1) / (n0 + n1),
          "risk_0_2": (rb[0]["risk_0_2"] * n0 + rb[1]["risk_0_2"] * n1) / (n0 + n1)}
rows = [merged] + rb[2:]
T = {"en": {"labels": ["≤ −1.5\n(alert)", "−1.5 to −1.0", "−1.0 to −0.5", "−0.5 to +0.5", "> +0.5"],
            "s1": "IL 3–30 days later (warning)", "s2": "IL 0–2 days later (already hurt)",
            "x": "Fastball velocity vs. his previous outings this season (mph)", "y": "Outings followed by an IL placement",
            "title": "Bigger velocity drops came with more IL trips, but the early-warning signal was weaker than the rule required",
            "note": f"MLB 2024-2026, {S['outings']:,} outings of 50+ pitches by {S['pitchers']} pitchers. Rule: relative risk ≥ 2.0; observed {S['early_warning_3_30_days']['relative_risk']} (NOT CONFIRMED)."},
     "es": {"labels": ["≤ −1.5\n(alerta)", "−1.5 a −1.0", "−1.0 a −0.5", "−0.5 a +0.5", "> +0.5"],
            "s1": "Lista 3–30 días después (aviso)", "s2": "Lista 0–2 días después (ya lesionado)",
            "x": "Velocidad de la recta vs. sus salidas anteriores de la temporada (mph)", "y": "Salidas seguidas de la lista de lesionados",
            "title": "Caídas de velocidad más grandes vinieron con más lesiones, pero el aviso anticipado fue más débil que la regla",
            "note": f"MLB 2024-2026, {S['outings']:,} salidas de 50+ lanzamientos de {S['pitchers']} pitchers. Regla: riesgo relativo ≥ 2.0; observado {S['early_warning_3_30_days']['relative_risk']} (NOT CONFIRMED)."}}[LANG]
x = np.arange(len(rows))
w = 0.38
fig, ax = plt.subplots(figsize=(11.5, 5.6))
for k, (key, c, lab) in enumerate([("risk_3_30", NAVY, T["s1"]), ("risk_0_2", GOLD, T["s2"])]):
    vals = [r[key] * 100 for r in rows]
    xs = x + (k - 0.5) * w
    ax.bar(xs, vals, w * 0.92, color=c, label=lab)
    for xi, v in zip(xs, vals):
        ax.text(xi, v + 0.4, f"{v:.0f}%", ha="center", fontsize=11, color=NAVY)
ax.set_xticks(x, [f"{l}\nn={r['outings']:,}" for l, r in zip(T["labels"], rows)])
ax.set_xlabel(T["x"])
ax.set_ylabel(T["y"])
ax.set_ylim(0, 27)
ax.yaxis.set_major_formatter(matplotlib.ticker.PercentFormatter(decimals=0))
ax.set_title(T["title"], loc="left", fontweight="bold", fontsize=12)
ax.legend(frameon=False, loc="upper right", fontsize=11)
for s in ("top", "right"):
    ax.spines[s].set_visible(False)
ax.grid(axis="y", color=GRID, lw=0.8)
ax.set_axisbelow(True)
fig.text(0.01, -0.03, T["note"], fontsize=9.5, color=MUTED)
fig.tight_layout()
fig.savefig(FIG / f"velo_vs_il{'' if LANG == 'en' else '_es'}.png", dpi=200, bbox_inches="tight")
plt.close(fig)
