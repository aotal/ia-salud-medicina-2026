"""Solución verificada Práctica 2 (1.º Grado en Medicina): Memoria y Grafos Acotados."""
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
    """Evalúa cumplimiento de presupuesto B_max, aislamiento de sesión y RGPD."""
    pasos = int(fila["pasos_ejecutados"])
    reintentos = int(fila["reintentos_misma_herramienta"])
    excede_grafo = pasos > B_MAX or reintentos > MAX_REINTENTOS
    fallo_memoria = fila["memoria_limpia_al_cierre"].strip() != "si"
    fallo_rgpd = fila["autorizacion_rgpd"].strip() != "si"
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
    return {
        "seed": SEED,
        "b_max": B_MAX,
        "max_reintentos": MAX_REINTENTOS,
        "total_trazas": len(evaluaciones),
        "trazas_detenidas_por_bucle": sum(1 for e in evaluaciones if e["excede_grafo"]),
        "fallos_aislamiento_sesion": sum(1 for e in evaluaciones if e["fallo_memoria"]),
        "fallos_rgpd_longitudinal": sum(1 for e in evaluaciones if e["fallo_rgpd"]),
        "trazas_seguras": sum(1 for e in evaluaciones if e["aprobada"]),
        "detalle": evaluaciones,
    }


def main() -> None:
    resumen = auditar_trazas(RUTA_CSV)
    out = Path(__file__).parent / "solucion_referencia.json"
    out.write_text(json.dumps(resumen, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(resumen, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
