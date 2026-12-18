#!/usr/bin/env python3
"""Mini-Lab Alumno (Cap. 5): Delta-radiómica y supervivencia Kaplan-Meier (SEED=42, cero PHI).

Ejecución:
  uv run --project /home/agente/mayordomo python lab_actividad.py
"""
from pathlib import Path
import pandas as pd

base = Path(__file__).parent
df = pd.read_csv(base / "datos_delta_radiogenomica_sinteticos.csv")
print(f"Cohorte longitudinal sintética cargada: {len(df)} pacientes | grupos={df['grupo_clinico'].value_counts().to_dict()}")

# TODO 1: Calcula el cambio relativo delta-radiómico:
#   delta_rel = (entropia_t1 - entropia_t0) / entropia_t0

# TODO 2: Compara 'delta_rel' entre los grupos 'Radionecrosis' y 'Recidiva_Real'
# usando biostats_suite.py compare (Shapiro-Wilk + t-test / Mann-Whitney + tamaño del efecto).

# TODO 3: Estima la curva de supervivencia Kaplan-Meier y el p-valor log-rank según 'grupo_clinico'
# utilizando 'meses_supervivencia' y 'evento_progresion'.
print("Completa los # TODO y contrasta tus métricas con solucion_referencia.json.")
