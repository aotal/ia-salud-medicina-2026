#!/usr/bin/env python3
"""Solución Verificada (Cap. 4): ROC con Bootstrap, valor añadido vs volumen y calibración TRIPOD+AI."""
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

n = 60
y = np.array([0] * 30 + [1] * 30)
# Modelo simple solo volumen: discriminación modesta
raw_vol = np.where(y == 1, rng.normal(0.58, 0.22, n), rng.normal(0.42, 0.22, n))
prob_vol = np.clip(raw_vol, 0.02, 0.98)

# Modelo radiómico honesto en test externo: mejor discriminación y buena calibración
logit_honest = np.where(y == 1, rng.normal(1.25, 0.95, n), rng.normal(-1.25, 0.95, n))
prob_honest = 1.0 / (1.0 + np.exp(-logit_honest))

# Modelo contaminado por data leakage: inflado artificialmente
raw_leak = np.where(y == 1, rng.normal(0.86, 0.12, n), rng.normal(0.14, 0.12, n))
prob_leak = np.clip(raw_leak, 0.01, 0.99)

df = pd.DataFrame({
    "paciente_id": [f"EXT_{i+1:03d}" for i in range(n)],
    "outcome": y,
    "prob_clinico_volumen": np.round(prob_vol, 4),
    "prob_radiomico_honesto": np.round(prob_honest, 4),
    "prob_con_leakage": np.round(prob_leak, 4),
})
df.to_csv(base / "datos_auditoria_roc_sinteticos.csv", index=False)

roc_vol = bio.compute_roc(df["outcome"].to_numpy(), df["prob_clinico_volumen"].to_numpy(), fig_path=base / "fig_roc_volumen.png")
roc_honest = bio.compute_roc(df["outcome"].to_numpy(), df["prob_radiomico_honesto"].to_numpy(), fig_path=base / "fig_roc_ref.png")
roc_leak = bio.compute_roc(df["outcome"].to_numpy(), df["prob_con_leakage"].to_numpy(), fig_path=base / "fig_roc_leakage.png")

# Calibración en terciles para modelo radiómico honesto
df["tercil"] = pd.qcut(df["prob_radiomico_honesto"], q=3, labels=["Bajo", "Medio", "Alto"])
cal = df.groupby("tercil", observed=True).agg(
    n=("outcome", "count"),
    pred_media=("prob_radiomico_honesto", "mean"),
    obs_prop=("outcome", "mean"),
).reset_index()

fig, ax = plt.subplots(figsize=(5.5, 4.5), dpi=160)
ax.plot([0, 1], [0, 1], "--", color="#64748b", label="Calibración perfecta")
ax.plot(cal["pred_media"], cal["obs_prop"], "o-", color="#0284c7", linewidth=2, markersize=8, label="Modelo radiómico honesto")
ax.set_xlabel("Probabilidad predicha media")
ax.set_ylabel("Frecuencia observada real")
ax.set_title("Curva de calibración (3 terciles, cohorte externa)", fontsize=10, fontweight="bold")
ax.set_xlim(0, 1); ax.set_ylim(0, 1)
ax.legend(loc="upper left")
ax.grid(alpha=0.25)
fig.tight_layout()
fig_cal = base / "fig_calibracion_cap04.png"
fig.savefig(fig_cal, bbox_inches="tight")
plt.close(fig)

out = {
    "roc_clinico_volumen": roc_vol,
    "roc_radiomico_honesto": roc_honest,
    "roc_con_leakage_inflado": roc_leak,
    "calibracion_terciles": cal.round(4).to_dict(orient="records"),
    "figure_calibration": str(fig_cal),
}
(base / "solucion_referencia.json").write_text(json.dumps(out, indent=2, ensure_ascii=False), encoding="utf-8")
print(json.dumps(out, indent=2, ensure_ascii=False))
