#!/usr/bin/env python3
"""Mini-Lab Alumno: Concordancia Bland-Altman, ICC(2,1) y curva ROC.

Ejecuta: uv run --project /home/agente/mayordomo python lab_actividad.py
"""
from pathlib import Path
import pandas as pd

df = pd.read_csv(Path(__file__).with_name("datos_concordancia_sinteticos.csv"))
print(f"Muestra pareada cargada: {len(df)} casos")

# TODO 1: Calcula sesgo medio y límites de concordancia (+/- 1.96 SD) entre d90_tps_a y d90_tps_b.
# TODO 2: Estima ICC(2,1) y ICC(3,1) usando biostats_suite.py (o scipy/numpy).
# TODO 3: Obtén AUC ROC con IC 95 % bootstrap e índice de Youden sobre outcome y model_prob.
