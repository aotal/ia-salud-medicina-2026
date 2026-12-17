#!/usr/bin/env python3
"""Mini-Lab Alumno (Cap. 1): Primer orden, ceguera espacial y forma 3D (SEED=42, cero PHI).

Ejecución:
  uv run --project /home/agente/mayordomo python lab_actividad.py
"""
from pathlib import Path
import numpy as np

SEED = 42
rng = np.random.default_rng(SEED)

base = Path(__file__).parent
vol = np.load(base / "fantoma_3d_sintetico.npy")
mask = np.load(base / "mascara_roi_sintetica.npy") > 0
roi_vals = vol[mask]
print(f"Fantoma 3D sintético cargado: shape={vol.shape}, voxeles_ROI={len(roi_vals)}")

# TODO 1: Calcula media, desviación estándar, mediana y energía de roi_vals
media = None
std = None
mediana = None
energia = None

# TODO 2: Calcula la entropía de Shannon (32 bins) de roi_vals
# Pista: usa np.histogram(roi_vals, bins=32) y filtra probabilidades > 0
entropia = None

# TODO 3: Compara el contraste GLCM horizontal entre un parche organizado y uno barajado
# Pista: ambos tienen exactamente los mismos valores de gris [0, 1, 2, 3],
# pero distinto grado de salto entre píxeles vecinos (vecino derecha - píxel actual)^2.
parche_ordenado = np.repeat([0, 1, 2, 3], 64).reshape(16, 16)
parche_aleatorio = rng.permutation(parche_ordenado.flatten()).reshape(16, 16)
contraste_ordenado = None
contraste_aleatorio = None

print("Completa los bloques # TODO y compara tus resultados con solucion_referencia.json.")
