#!/usr/bin/env python3
"""Solución Verificada: Bland-Altman, ICC(2,1) y ROC con biostats_suite.py."""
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

df = pd.read_csv(Path(__file__).with_name("datos_concordancia_sinteticos.csv"))
a, b = df["d90_tps_a"].to_numpy(float), df["d90_tps_b"].to_numpy(float)
res = {
    "bland_altman": bio.compute_bland_altman(a, b, fig_path=Path(__file__).with_name("fig_bland_altman_ref.png")),
    "icc": bio.compute_icc(np.column_stack([a, b])),
    "roc": bio.compute_roc(df["outcome"].to_numpy(int), df["model_prob"].to_numpy(float), n_boot=200),
}
print(json.dumps(res, indent=2))
