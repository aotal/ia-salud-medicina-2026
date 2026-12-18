#!/usr/bin/env python3
"""Solución Verificada (Cap. 1): Primer orden IBSI, ceguera espacial y forma 3D."""
import importlib.util
import json
from pathlib import Path
import numpy as np
import matplotlib.pyplot as plt

SEED = 42
rng = np.random.default_rng(SEED)
base = Path(__file__).parent

spec = importlib.util.spec_from_file_location(
    "radiomics_sim",
    "/home/agente/mayordomo/.agents/skills/radiomics-cuda-lab/scripts/radiomics_sim.py",
)
rad = importlib.util.module_from_spec(spec)
spec.loader.exec_module(rad)

vol = np.load(base / "fantoma_3d_sintetico.npy")
mask = np.load(base / "mascara_roi_sintetica.npy") > 0

first_order = rad.compute_first_order_and_gradient(vol, mask)

# Ceguera espacial: parche ordenado vs barajado (mismo histograma, distinto contraste)
parche_ordenado = np.repeat([0, 1, 2, 3], 64).reshape(16, 16)
parche_aleatorio = rng.permutation(parche_ordenado.flatten()).reshape(16, 16)

def mean_sq_diff_horiz(arr: np.ndarray) -> float:
    diff = arr[:, 1:] - arr[:, :-1]
    return float(np.mean(diff ** 2))

c_ord = round(mean_sq_diff_horiz(parche_ordenado), 5)
c_rnd = round(mean_sq_diff_horiz(parche_aleatorio), 5)

# Esfericidad aproximada 3D de la máscara (en vóxeles de 1 mm^3)
V = float(mask.sum())
# Área superficial aproximada contando caras expuestas de vóxeles frontera
faces = (
    np.sum(mask[1:, :, :] != mask[:-1, :, :])
    + np.sum(mask[:, 1:, :] != mask[:, :-1, :])
    + np.sum(mask[:, :, 1:] != mask[:, :, :-1])
)
# Corrección discreta de caras de vóxel -> área suavizada aproximada (factor 2/3 para esfera discreta)
A_faces = float(faces)
esfericidad_bruta = round(float(((36.0 * np.pi * (V ** 2)) ** (1.0 / 3.0)) / A_faces), 5)

# Figura verificada
fig, axes = plt.subplots(1, 3, figsize=(11.5, 3.8), dpi=160)
mid_z = vol.shape[2] // 2
axes[0].imshow(vol[:, :, mid_z], cmap="gray")
axes[0].contour(mask[:, :, mid_z], colors=["#ef4444"], linewidths=1.5)
axes[0].set_title(f"Corte central fantoma (z={mid_z})", fontsize=10, fontweight="bold")
axes[0].set_xticks([]); axes[0].set_yticks([])

axes[1].hist(vol[mask], bins=28, color="#0284c7", edgecolor="#0f172a", alpha=0.85)
axes[1].set_title(f"Histograma ROI (H={first_order['entropy']:.2f} bits)", fontsize=10, fontweight="bold")
axes[1].set_xlabel("Intensidad sintética")
axes[1].set_ylabel("Frecuencia (vóxeles)")

axes[2].bar(["Ordenado", "Aleatorio"], [c_ord, c_rnd], color=["#10b981", "#f59e0b"], edgecolor="#0f172a")
axes[2].set_title("Contraste local (mismo histograma)", fontsize=10, fontweight="bold")
axes[2].set_ylabel("Diferencia cuadrática media (i - j)²")
for idx, val in enumerate([c_ord, c_rnd]):
    axes[2].text(idx, val + 0.08, f"{val:.2f}", ha="center", fontsize=9, fontweight="bold")

fig.tight_layout()
fig_path = base / "resultado_verificado_cap01.png"
fig.savefig(fig_path, bbox_inches="tight")
plt.close(fig)

out = {
    "first_order_ibsi": first_order,
    "spatial_blindness": {
        "ordered_mean": float(parche_ordenado.mean()),
        "shuffled_mean": float(parche_aleatorio.mean()),
        "ordered_local_contrast": c_ord,
        "shuffled_local_contrast": c_rnd,
    },
    "morphology_approx": {
        "volume_voxels": int(V),
        "exposed_voxel_faces": int(faces),
        "raw_voxel_sphericity": esfericidad_bruta,
    },
    "figure": str(fig_path),
}
(base / "solucion_referencia.json").write_text(json.dumps(out, indent=2, ensure_ascii=False), encoding="utf-8")
print(json.dumps(out, indent=2, ensure_ascii=False))
