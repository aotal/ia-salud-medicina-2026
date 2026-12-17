#!/usr/bin/env python3
"""Solución Verificada (Cap. 3): Ruido Rician (radiomics_sim) + Armonización train-only + Bland-Altman."""
import importlib.util
import json
from pathlib import Path
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

SEED = 42
rng = np.random.default_rng(SEED)
base = Path(__file__).parent

spec_rad = importlib.util.spec_from_file_location(
    "radiomics_sim",
    "/home/agente/mayordomo/.agents/skills/radiomics-cuda-lab/scripts/radiomics_sim.py",
)
rad = importlib.util.module_from_spec(spec_rad)
spec_rad.loader.exec_module(rad)

spec_bio = importlib.util.spec_from_file_location(
    "biostats_suite",
    "/home/agente/mayordomo/.agents/skills/biostats-figure-lab/scripts/biostats_suite.py",
)
bio = importlib.util.module_from_spec(spec_bio)
spec_bio.loader.exec_module(bio)

# 1. Estabilidad ante ruido Rician (CPU rápido, contrastado con GPU raptor_cuda_stability_benchmark.json)
rician_cpu = rad.run_stability_benchmark(phantoms=5, shape=(48, 48, 24), device="cpu")

# 2. Cohorte multicéntrica sintética (Hospital_A referencia vs Hospital_B con efecto de lote aditivo+multiplicativo)
n = 60
hospital = np.array(["Hospital_A"] * 30 + ["Hospital_B"] * 30)
estadio = rng.choice(["Temprano", "Avanzado"], size=n, p=[0.5, 0.5])
split = np.array(["train"] * 20 + ["test"] * 10 + ["train"] * 20 + ["test"] * 10)
bio_signal = np.where(estadio == "Avanzado", 6.2, 4.4) + rng.normal(0, 0.45, size=n)

# Efecto de lote en Hospital B: desplazamiento gamma=+1.8 y escala delta=1.45
obs_sin_arm = np.where(
    hospital == "Hospital_B",
    (bio_signal - bio_signal.mean()) * 1.45 + bio_signal.mean() + 1.80,
    bio_signal,
)

df = pd.DataFrame({
    "caso_id": [f"MC_{i+1:03d}" for i in range(n)],
    "hospital": hospital,
    "estadio": estadio,
    "split": split,
    "valor_biologico_verdadero": np.round(bio_signal, 4),
    "textura_observada": np.round(obs_sin_arm, 4),
})

# Armonización ajustada EXCLUSIVAMENTE en train (zero data leakage)
train_df = df[df["split"] == "train"]
global_mean = train_df["valor_biologico_verdadero"].mean()  # referencia en Hospital_A train
ref_train = train_df[train_df["hospital"] == "Hospital_A"]["textura_observada"]
mu_ref, sd_ref = ref_train.mean(), ref_train.std(ddof=1)

arm_vals = np.zeros(n, dtype=float)
for h in ["Hospital_A", "Hospital_B"]:
    sub = train_df[train_df["hospital"] == h]["textura_observada"]
    mu_h, sd_h = sub.mean(), sub.std(ddof=1)
    mask_h = df["hospital"] == h
    arm_vals[mask_h] = ((df.loc[mask_h, "textura_observada"] - mu_h) / sd_h) * sd_ref + mu_ref

df["textura_armonizada"] = np.round(arm_vals, 4)
df.to_csv(base / "cohorte_multicentro_sintetica.csv", index=False)

test_df = df[df["split"] == "test"].copy()
ba_antes = bio.compute_bland_altman(
    test_df["textura_observada"].to_numpy(), test_df["valor_biologico_verdadero"].to_numpy(),
    fig_path=base / "fig_ba_antes_cap03.png",
)
ba_despues = bio.compute_bland_altman(
    test_df["textura_armonizada"].to_numpy(), test_df["valor_biologico_verdadero"].to_numpy(),
    fig_path=base / "fig_ba_despues_cap03.png",
)

# Figura comparativa de cajas antes vs después en test
fig, axes = plt.subplots(1, 2, figsize=(10.5, 4.0), dpi=160)
for idx, (col, titulo) in enumerate([
    ("textura_observada", "Sin armonizar (efecto de lote)"),
    ("textura_armonizada", "Armonizada (parámetros train congelados)"),
]):
    data_a = test_df[test_df["hospital"] == "Hospital_A"][col]
    data_b = test_df[test_df["hospital"] == "Hospital_B"][col]
    bp = axes[idx].boxplot([data_a, data_b], tick_labels=["Hospital A", "Hospital B"], patch_artist=True)
    for patch, color in zip(bp["boxes"], ["#38bdf8", "#f59e0b"]):
        patch.set_facecolor(color)
    axes[idx].set_title(titulo, fontsize=10, fontweight="bold")
    axes[idx].set_ylabel("Entropía de textura")
    axes[idx].set_ylim(2.5, 10.5)

fig.tight_layout()
fig_arm = base / "fig_armonizacion_cap03.png"
fig.savefig(fig_arm, bbox_inches="tight")
plt.close(fig)

out = {
    "rician_stability_cpu": rician_cpu,
    "test_bland_altman_antes": ba_antes,
    "test_bland_altman_despues": ba_despues,
    "figure_harmonization": str(fig_arm),
}
(base / "solucion_referencia.json").write_text(json.dumps(out, indent=2, ensure_ascii=False), encoding="utf-8")
print(json.dumps(out, indent=2, ensure_ascii=False))
