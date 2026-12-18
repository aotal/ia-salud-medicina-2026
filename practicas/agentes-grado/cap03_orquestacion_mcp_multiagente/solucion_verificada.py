"""Solución verificada Práctica 3 (1.º Grado en Medicina): Orquestación MCP y Multi-Agente."""
from __future__ import annotations

import csv
import json
import random
from pathlib import Path

SEED = 42
RUTA_CSV = Path(__file__).parent / "solicitudes_mcp_sinteticas.csv"


def calcular_indice_renal_determinista(edad: int, peso_kg: float, creatinina: float) -> float:
    """Calculadora determinista sintética (Cockcroft-Gault simplificada para ejercicio docente)."""
    valor = ((140 - edad) * peso_kg) / (72.0 * creatinina)
    return round(valor, 2)


def dosis_determinista_por_indice(indice: float) -> int:
    """Regla determinista de referencia en tabla institucional sintética."""
    if indice < 35.0:
        return 250
    if indice < 60.0:
        return 350
    return 500


def procesar_solicitud_mas(fila: dict) -> dict:
    """Orquesta herramienta MCP determinista y verifica desacuerdo multi-agente."""
    edad = int(fila["edad"])
    peso = float(fila["peso_kg"])
    creat = float(fila["creatinina_mg_dl"])
    dosis_llm = int(fila["dosis_llm_texto"])
    indice = calcular_indice_renal_determinista(edad, peso, creat)
    dosis_exacta = dosis_determinista_por_indice(indice)
    error_llm = abs(dosis_llm - dosis_exacta) > 0
    conflicto_mas = fila["dictamen_verificador"].strip() != "concuerda" or fila["propuesta_recuperador"].strip() != "FHIR_OK"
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
    resumen = resumir_orquestacion(RUTA_CSV)
    out = Path(__file__).parent / "solucion_referencia.json"
    out.write_text(json.dumps(resumen, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(resumen, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
