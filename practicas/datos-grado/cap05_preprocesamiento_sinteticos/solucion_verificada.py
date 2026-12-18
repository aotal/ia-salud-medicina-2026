#!/usr/bin/env python3
"""Solución Verificada: Auditoría de preprocesamiento clínico y ROC AUC."""
import importlib.util, json
from pathlib import Path
import numpy as np
import pandas as pd

spec = importlib.util.spec_from_file_location(
    "biostats_suite",
    "/home/agente/mayordomo/.agents/skills/biostats-figure-lab/scripts/biostats_suite.py",
)
bio = importlib.util.module_from_spec(spec)
spec.loader.exec_module(bio)

df = pd.read_csv(Path(__file__).with_name("datos_cohorte_salud_sintetica.csv"))
df["height_m"] = np.where(df["height_raw"] > 3.0, df["height_raw"] / 100.0, df["height_raw"])
df.loc[(df["systolic_bp"] < 40.0) | (df["systolic_bp"] > 260.0), "systolic_bp"] = np.nan

roc = bio.compute_roc(df["outcome"].to_numpy(int), df["risk_score"].to_numpy(float), n_boot=200)
print(json.dumps({
    "missing_glucose": int(df["glucose_mg_dl"].isna().sum()),
    "impossible_sbp": int(df["systolic_bp"].isna().sum()),
    "unit_errors_cm": int((df["height_raw"] > 3.0).sum()),
    "roc": roc,
}, indent=2))
