"""Actividad guiada Práctica 2 (1.º Grado en Medicina): Memoria y Grafos Acotados.

Completad únicamente los 3 bloques `# TODO` y ejecutad:
    python3 lab_actividad.py
"""
from __future__ import annotations

import csv
import json
import random
from pathlib import Path

SEED = 42
B_MAX = 5
MAX_REINTENTOS = 2
RUTA_CSV = Path(__file__).parent / "trazas_grafo_sinteticas.csv"


def evaluar_traza_acotada(fila: dict) -> dict:
    """Evalúa presupuesto B_max, aislamiento de memoria de trabajo y autorización RGPD."""
    pasos = int(fila["pasos_ejecutados"])
    reintentos = int(fila["reintentos_misma_herramienta"])
    # TODO 1: Calculad `excede_grafo = (pasos > B_MAX) or (reintentos > MAX_REINTENTOS)`
    raise NotImplementedError("Completad TODO 1: detectad exceso de pasos o reintentos.")

    # TODO 2: Calculad `fallo_memoria` (True si `fila["memoria_limpia_al_cierre"].strip() != "si"`)
    # y `fallo_rgpd` (True si `fila["autorizacion_rgpd"].strip() != "si"`).
    raise NotImplementedError("Completad TODO 2: verificad aislamiento de sesión y RGPD.")

    aprobada = not (excede_grafo or fallo_memoria or fallo_rgpd)
    return {
        "traza_id": fila["traza_id"],
        "excede_grafo": excede_grafo,
        "fallo_memoria": fallo_memoria,
        "fallo_rgpd": fallo_rgpd,
        "aprobada": aprobada,
    }


def auditar_trazas(ruta_csv: Path) -> dict:
    random.seed(SEED)
    with ruta_csv.open(newline="", encoding="utf-8") as fh:
        filas = list(csv.DictReader(fh))
    evaluaciones = [evaluar_traza_acotada(f) for f in filas]
    # TODO 3: Calculad `trazas_seguras` contando los elementos `e` con `e["aprobada"]` True.
    trazas_seguras = 0
    raise NotImplementedError("Completad TODO 3: contad las trazas seguras.")
    return {
        "seed": SEED,
        "b_max": B_MAX,
        "max_reintentos": MAX_REINTENTOS,
        "total_trazas": len(evaluaciones),
        "trazas_detenidas_por_bucle": sum(1 for e in evaluaciones if e["excede_grafo"]),
        "fallos_aislamiento_sesion": sum(1 for e in evaluaciones if e["fallo_memoria"]),
        "fallos_rgpd_longitudinal": sum(1 for e in evaluaciones if e["fallo_rgpd"]),
        "trazas_seguras": trazas_seguras,
        "detalle": evaluaciones,
    }


def main() -> None:
    print(json.dumps(auditar_trazas(RUTA_CSV), ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
