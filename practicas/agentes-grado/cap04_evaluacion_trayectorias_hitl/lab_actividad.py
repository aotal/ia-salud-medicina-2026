"""Actividad guiada Práctica 4 (1.º Grado en Medicina): Evaluación de Trayectorias y HITL.

Completad únicamente los 3 bloques `# TODO` y ejecutad:
    python3 lab_actividad.py
"""
from __future__ import annotations

import csv
import json
import random
from collections import defaultdict
from pathlib import Path

SEED = 42
RUTA_CSV = Path(__file__).parent / "trayectorias_evaluacion_sinteticas.csv"


def calcular_q_trayectoria(pasos: list[dict]) -> dict:
    t_total = len(pasos)
    # TODO 1: Construid la lista `cumplidos` con `1` si `p["argumento_valido"].strip() == "si"`
    # y `p["verificacion_ok"].strip() == "si"`, y `0` en caso contrario.
    raise NotImplementedError("Completad TODO 1: calculad c_t por paso.")

    # TODO 2: Calculad `q_val = round(sum(cumplidos) / t_total, 4)`
    # y `fallo_oculto = final_ok and (q_val < 1.0)`.
    final_ok = pasos[-1]["respuesta_final_correcta"].strip() == "si"
    q_val = 0.0
    fallo_oculto = False
    raise NotImplementedError("Completad TODO 2: calculad Q(tau) y fallos ocultos.")

    aprobada = q_val == 1.0 and final_ok
    return {
        "trayectoria_id": pasos[0]["trayectoria_id"],
        "num_pasos": t_total,
        "q_tau": q_val,
        "respuesta_final_correcta": final_ok,
        "fallo_oculto_en_pasos": fallo_oculto,
        "aprobada": aprobada,
        "regimen_supervision": pasos[0]["regimen_supervision"].strip(),
    }


def auditar_trayectorias(ruta_csv: Path) -> dict:
    random.seed(SEED)
    with ruta_csv.open(newline="", encoding="utf-8") as fh:
        filas = list(csv.DictReader(fh))
    grupos: dict[str, list[dict]] = defaultdict(list)
    for f in filas:
        grupos[f["trayectoria_id"]].append(f)
    resumenes = [calcular_q_trayectoria(grupos[k]) for k in sorted(grupos)]
    # TODO 3: Contad `falsos_positivos` donde `r["fallo_oculto_en_pasos"]` es True.
    falsos_positivos = 0
    raise NotImplementedError("Completad TODO 3: contad falsos positivos por respuesta final.")
    return {
        "seed": SEED,
        "total_trayectorias": len(resumenes),
        "trayectorias_aprobadas": sum(1 for r in resumenes if r["aprobada"]),
        "falsos_positivos_por_respuesta_final": falsos_positivos,
        "detalle": resumenes,
    }


def main() -> None:
    print(json.dumps(auditar_trayectorias(RUTA_CSV), ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
