"""Actividad guiada Práctica 3 (1.º Grado en Medicina): Orquestación MCP y Multi-Agente.

Completad únicamente los 3 bloques `# TODO` y ejecutad:
    python3 lab_actividad.py
"""
from __future__ import annotations

import csv
import json
import random
from pathlib import Path

SEED = 42
RUTA_CSV = Path(__file__).parent / "solicitudes_mcp_sinteticas.csv"


def calcular_indice_renal_determinista(edad: int, peso_kg: float, creatinina: float) -> float:
    """Calculadora determinista sintética."""
    # TODO 1: Calculad `valor = ((140 - edad) * peso_kg) / (72.0 * creatinina)` y devolved `round(valor, 2)`.
    raise NotImplementedError("Completad TODO 1: calculad el índice determinista.")


def dosis_determinista_por_indice(indice: float) -> int:
    """Regla determinista sintética: 250 si < 35, 350 si < 60, si no 500."""
    # TODO 2: Implementad los tres umbrales deterministas (`35.0` y `60.0`).
    raise NotImplementedError("Completad TODO 2: aplicad los umbrales deterministas.")


def procesar_solicitud_mas(fila: dict) -> dict:
    edad = int(fila["edad"])
    peso = float(fila["peso_kg"])
    creat = float(fila["creatinina_mg_dl"])
    dosis_llm = int(fila["dosis_llm_texto"])
    indice = calcular_indice_renal_determinista(edad, peso, creat)
    dosis_exacta = dosis_determinista_por_indice(indice)
    error_llm = abs(dosis_llm - dosis_exacta) > 0
    # TODO 3: Calculad `conflicto_mas` como True cuando
    # `fila["dictamen_verificador"].strip() != "concuerda"` o `fila["propuesta_recuperador"].strip() != "FHIR_OK"`.
    conflicto_mas = False
    raise NotImplementedError("Completad TODO 3: detectad desacuerdos en el sistema multi-agente.")
    return {
        "solicitud_id": fila["solicitud_id"],
        "indice_determinista": indice,
        "dosis_exacta": dosis_exacta,
        "dosis_llm_texto": dosis_llm,
        "error_calculo_llm": error_llm,
        "requiere_revision_humana_conflicto": conflicto_mas or error_llm,
    }


def resumir_orquestacion(ruta_csv: Path) -> dict:
    random.seed(SEED)
    with ruta_csv.open(newline="", encoding="utf-8") as fh:
        filas = list(csv.DictReader(fh))
    resultados = [procesar_solicitud_mas(f) for f in filas]
    return {
        "seed": SEED,
        "total_solicitudes": len(resultados),
        "errores_calculo_llm_evitados": sum(1 for r in resultados if r["error_calculo_llm"]),
        "casos_escalados_revision_humana": sum(1 for r in resultados if r["requiere_revision_humana_conflicto"]),
        "detalle": resultados,
    }


def main() -> None:
    print(json.dumps(resumir_orquestacion(RUTA_CSV), ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
