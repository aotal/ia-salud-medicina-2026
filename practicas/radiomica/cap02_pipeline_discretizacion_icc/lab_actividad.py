#!/usr/bin/env python3
"""Mini-Lab Alumno (Cap. 2): Discretización, estabilidad inter-observador (ICC) y redundancia (SEED=42, cero PHI).

Ejecución:
  uv run --project /home/agente/mayordomo python lab_actividad.py
"""
from pathlib import Path
import numpy as np
import pandas as pd

SEED = 42
base = Path(__file__).parent
df = pd.read_csv(base / "datos_estabilidad_icc_sinteticos.csv")
print(f"Datos sintéticos de segmentación múltiple cargados: {len(df)} lesiones")

# TODO 1: Calcula la discretización FBW (bin width = 25 HU) sobre un vector de vóxeles de TC
voxeles_tc = np.array([-40.0, -12.0, 15.0, 42.0, 68.0, 95.0])
bin_width = 25.0
# Pista: np.floor((voxeles_tc - voxeles_tc.min()) / bin_width).astype(int) + 1
niveles_fbw = None

# TODO 2: Calcula el coeficiente de correlación de Pearson entre 'glcm_entropia_obs1' y 'volumen_cm3'
# para comprobar si existe redundancia (> 0.85) o independencia
corr_entropia_vol = None

# TODO 3: Ejecuta biostats_suite.py icc para calcular ICC(2,1) de:
#   a) Feature estable: 'glcm_entropia_obs1', 'glcm_entropia_obs2', 'glcm_entropia_obs3'
#   b) Feature inestable: 'log_curtosis_obs1', 'log_curtosis_obs2', 'log_curtosis_obs3'
print("Completa los # TODO y contrasta qué rasgo supera el umbral ICC >= 0.75.")
