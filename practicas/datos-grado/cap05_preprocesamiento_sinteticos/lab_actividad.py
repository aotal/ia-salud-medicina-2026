#!/usr/bin/env python3
"""Mini-Lab Alumno: Limpieza de datos clínicos, normalización y AUC ROC sin data leakage.

Ejecuta: uv run --project /home/agente/mayordomo python lab_actividad.py
"""
from pathlib import Path
import numpy as np
import pandas as pd

df = pd.read_csv(Path(__file__).with_name("datos_cohorte_salud_sintetica.csv"))
print(f"Cohorte sintética cargada: {len(df)} filas")

# TODO 1: Cuenta valores faltantes en glucose_mg_dl, presiones imposibles (<40 o >260 mmHg)
#         y errores de unidades en height_raw (> 3.0 indica centímetros en vez de metros).

# TODO 2: Normaliza height_raw a metros (`height_m`) y marca systolic_bp imposible como NaN.

# TODO 3: Divide por hospital o split estratificado antes de imputar medianas/medias
#         para evitar data leakage entre train y test, y evalúa ROC AUC de `risk_score`.
