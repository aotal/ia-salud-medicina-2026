#!/usr/bin/env python3
"""Solución Verificada (Cap. 5): Delta-radiómica (Radionecrosis vs Recidiva) + Kaplan-Meier Log-Rank."""
import importlib.util
import json
from pathlib import Path
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

SEED = 42
rng = np.random.default_rng(SEED)
base = Path(__file__).parent

spec_bio = importlib.util.spec_from_file_location(
    "biostats_suite",
    "/home/agente/mayordomo/.agents/skills/biostats-figure-lab/scripts/biostats_suite.py",
)
bio = importlib.util.module_from_spec(spec_bio)
spec_bio.loader.exec_module(bio)

n_per = 30
grupos = np.array(["Radionecrosis"] * n_per + ["Recidiva_Real"] * n_per)
f_t0 = rng.normal(4.5, 0.35, size=2 * n_per)
# En radionecrosis baja o se estabiliza la entropía textural; en recidiva sube por proliferación heterogénea
delta_rel = np.concatenate([
    rng.normal(-0.09, 0.07, size=n_per),
    rng.normal(0.18, 0.08, size=n_per),
])
f_t1 = f_t0 * (1.0 + delta_rel)

# Tiempos libres de progresión sintéticos
meses = np.concatenate([
    rng.exponential(22.0, size=n_per) + 4.0,
    rng.exponential(8.5, size=n_per) + 2.0,
])
meses = np.clip(np.round(meses, 1), 1.5, 36.0)
evento = np.concatenate([
    rng.binomial(1, 0.35, size=n_per),
    rng.binomial(1, 0.85, size=n_per),
])

df = pd.DataFrame({
    "caso_id": [f"DLT_{i+1:03d}" for i in range(2 * n_per)],
    "grupo_clinico": grupos,
    "entropia_t0": np.round(f_t0, 4),
    "entropia_t1": np.round(f_t1, 4),
    "delta_rel": np.round((f_t1 - f_t0) / f_t0, 4),
    "meses_supervivencia": meses,
    "evento_progresion": evento,
})
df.to_csv(base / "datos_delta_radiogenomica_sinteticos.csv", index=False)

comp = bio.compare_groups(
    df.loc[df["grupo_clinico"] == "Recidiva_Real", "delta_rel"].to_numpy(),
    df.loc[df["grupo_clinico"] == "Radionecrosis", "delta_rel"].to_numpy(),
    paired=False,
)
km = bio.compute_kaplan_meier(
    df["meses_supervivencia"].to_numpy(),
    df["evento_progresion"].to_numpy(),
    df["grupo_clinico"].to_numpy(),
    fig_path=base / "fig_kaplan_meier_cap05.png",
)

# Boxplot delta_rel
fig, ax = plt.subplots(figsize=(5.5, 4.0), dpi=160)
rn = df.loc[df["grupo_clinico"] == "Radionecrosis", "delta_rel"]
rc = df.loc[df["grupo_clinico"] == "Recidiva_Real", "delta_rel"]
bp = ax.boxplot([rn, rc], tick_labels=["Radionecrosis", "Recidiva real"], patch_artist=True)
for patch, color in zip(bp["boxes"], ["#10b981", "#ef4444"]):
    patch.set_facecolor(color)
ax.axhline(0, color="#64748b", linestyle="--", linewidth=1)
ax.set_ylabel("Cambio relativo ΔF_rel = (F(t1) - F(t0)) / F(t0)")
ax.set_title(f"Delta-radiómica (p={comp['p_value']:.2e}, d={comp['effect_size_d']:.2f})", fontsize=10, fontweight="bold")
fig.tight_layout()
fig_box = base / "fig_delta_boxplot_cap05.png"
fig.savefig(fig_box, bbox_inches="tight")
plt.close(fig)

out = {
    "compare_delta_recidiva_vs_radionecrosis": comp,
    "kaplan_meier_logrank": km,
    "figure_boxplot": str(fig_box),
}
(base / "solucion_referencia.json").write_text(json.dumps(out, indent=2, ensure_ascii=False), encoding="utf-8")
print(json.dumps(out, indent=2, ensure_ascii=False))
