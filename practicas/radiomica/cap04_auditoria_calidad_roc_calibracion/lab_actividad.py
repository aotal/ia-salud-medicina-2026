#!/usr/bin/env python3
"""Mini-Lab Alumno (Cap. 4): Auditoría ROC, valor añadido frente a volumen y efecto del data leakage (SEED=42, cero PHI).

Ejecución:
  uv run --project /home/agente/mayordomo python lab_actividad.py
"""
from pathlib import Path
import pandas as pd

base = Path(__file__).parent
df = pd.read_csv(base / "datos_auditoria_roc_sinteticos.csv")
print(f"Cohorte de validación externa cargada: {len(df)} casos, positivos={int(df['outcome'].sum())}")

# TODO 1: Calcula el AUC ROC con IC 95% bootstrap para:
#   - Modelo clínico simple (volumen tumoral): 'prob_clinico_volumen'
#   - Modelo radiómico + clínico honesto: 'prob_radiomico_honesto'
#   - Modelo con fuga de datos (data leakage): 'prob_con_leakage'

# TODO 2: Verifica la calibración en 3 terciles de riesgo predicho por 'prob_radiomico_honesto':
# compara la probabilidad media predicha frente a la proporción real de eventos ('outcome').

# TODO 3: Redacta en cuaderno_practica.qmd qué alertas rojas de CLEAR/METRICS/TRIPOD+AI se activan.
print("Completa los # TODO y contrasta tus métricas con solucion_referencia.json.")
