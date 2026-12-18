#!/usr/bin/env python3
"""Mini-Lab Alumno (Cap. 3): Ruido Rician, efecto de lote y armonización sin data leakage (SEED=42, cero PHI).

Ejecución CPU:
  uv run --project /home/agente/mayordomo python lab_actividad.py
"""
from pathlib import Path
import numpy as np
import pandas as pd

SEED = 42
base = Path(__file__).parent
vol = np.load(base / "fantoma_3d_sintetico.npy")
mask = np.load(base / "mascara_roi_sintetica.npy") > 0
df = pd.read_csv(base / "cohorte_multicentro_sintetica.csv")
print(f"Fantoma: {vol.shape} | Cohorte multicéntrica: {len(df)} casos ({df['hospital'].value_counts().to_dict()})")

# TODO 1: Divide df en conjunto de entrenamiento (split=='train') y validación externa (split=='test')
# Regla anti-leakage: calcula la media y desviación estándar de cada hospital SOLO usando 'train'.

# TODO 2: Aplica la estandarización por centro (shift & scale tipo ComBat simplificado) sobre 'test'
# usando los parámetros congelados de 'train', conservando la diferencia biológica entre estadios.

# TODO 3: Compara el sesgo sistemático (Bland-Altman) antes y después de armonizar entre el valor
# observado y la referencia biológica verdadera ('valor_biologico_verdadero').
print("Completa los # TODO y verifica con solucion_referencia.json.")
