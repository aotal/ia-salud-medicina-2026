#!/usr/bin/env python3
"""Solución Verificada (Cap. 2): Discretización FBW, redundancia e ICC inter-observador."""
import importlib.util
import json
from pathlib import Path
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

SEED = 42
rng = np.random.default_rng(SEED)
base = Path(__file__).parent

# Generar cohorte sintética reproducible (40 lesiones, 3 observadores)
n = 40
true_vol = rng.uniform(4.0, 45.0, size=n)
true_entropia = rng.normal(4.2, 0.55, size=n)
true_curtosis = rng.normal(3.1, 0.45, size=n)
# Característica redundante con volumen (confounder clásico)
area_superficial = 4.8 * (true_vol ** (2.0 / 3.0)) + rng.normal(0, 1.2, size=n)

df = pd.DataFrame({
    "lesion_id": [f"SYN_{i+1:03d}" for i in range(n)],
    "volumen_cm3": np.round(true_vol, 3),
    "area_superficial_cm2": np.round(area_superficial, 3),
    "glcm_entropia_obs1": np.round(true_entropia + rng.normal(0, 0.08, n), 4),
    "glcm_entropia_obs2": np.round(true_entropia + rng.normal(0.02, 0.09, n), 4),
    "glcm_entropia_obs3": np.round(true_entropia + rng.normal(-0.01, 0.08, n), 4),
    "log_curtosis_obs1": np.round(true_curtosis + rng.normal(0, 0.48, n), 4),
    "log_curtosis_obs2": np.round(true_curtosis + rng.normal(0.25, 0.52, n), 4),
    "log_curtosis_obs3": np.round(true_curtosis + rng.normal(-0.20, 0.50, n), 4),
})
csv_path = base / "datos_estabilidad_icc_sinteticos.csv"
df.to_csv(csv_path, index=False)

spec = importlib.util.spec_from_file_location(
    "biostats_suite",
    "/home/agente/mayordomo/.agents/skills/biostats-figure-lab/scripts/biostats_suite.py",
)
bio = importlib.util.module_from_spec(spec)
spec.loader.exec_module(bio)

icc_estable = bio.compute_icc(df[["glcm_entropia_obs1", "glcm_entropia_obs2", "glcm_entropia_obs3"]].to_numpy())
icc_inestable = bio.compute_icc(df[["log_curtosis_obs1", "log_curtosis_obs2", "log_curtosis_obs3"]].to_numpy())

# Discretización FBW
voxeles_tc = np.array([-40.0, -12.0, 15.0, 42.0, 68.0, 95.0])
niveles_fbw = (np.floor((voxeles_tc - voxeles_tc.min()) / 25.0).astype(int) + 1).tolist()

# Correlaciones
r_ent_vol = round(float(df["glcm_entropia_obs1"].corr(df["volumen_cm3"])), 4)
r_area_vol = round(float(df["area_superficial_cm2"].corr(df["volumen_cm3"])), 4)

# Gráfica verificada
fig, axes = plt.subplots(1, 2, figsize=(10.5, 4.0), dpi=160)
axes[0].bar(
    ["Entropía GLCM\n(Estable)", "Curtosis LoG fina\n(Inestable)"],
    [icc_estable["icc_2_1_absolute_agreement"], icc_inestable["icc_2_1_absolute_agreement"]],
    color=["#10b981", "#ef4444"],
    edgecolor="#0f172a",
)
axes[0].axhline(0.75, color="#0f172a", linestyle="--", linewidth=1.2, label="Umbral ICC = 0,75")
axes[0].set_ylim(0, 1.08)
axes[0].set_ylabel("ICC(2,1) Acuerdo absoluto")
axes[0].set_title("Estabilidad inter-observador (3 radiólogos)", fontsize=10, fontweight="bold")
axes[0].legend(loc="upper right")

axes[1].scatter(df["volumen_cm3"], df["area_superficial_cm2"], color="#6366f1", alpha=0.8, label=f"Área vs Vol (r={r_area_vol:.2f})")
axes[1].scatter(df["volumen_cm3"], df["glcm_entropia_obs1"] * 10, color="#0ea5e9", alpha=0.8, label=f"Entropía×10 vs Vol (r={r_ent_vol:.2f})")
axes[1].set_xlabel("Volumen tumoral sintético (cm³)")
axes[1].set_ylabel("Valor del descriptor")
axes[1].set_title("Detección de redundancia con el volumen", fontsize=10, fontweight="bold")
axes[1].legend(fontsize=8.5)

fig.tight_layout()
fig_path = base / "fig_icc_estabilidad_cap02.png"
fig.savefig(fig_path, bbox_inches="tight")
plt.close(fig)

out = {
    "fbw_25HU_levels": niveles_fbw,
    "icc_glcm_entropia": icc_estable,
    "icc_log_curtosis": icc_inestable,
    "pearson_r_entropia_vs_volumen": r_ent_vol,
    "pearson_r_area_vs_volumen": r_area_vol,
    "figure": str(fig_path),
}
(base / "solucion_referencia.json").write_text(json.dumps(out, indent=2, ensure_ascii=False), encoding="utf-8")
print(json.dumps(out, indent=2, ensure_ascii=False))
