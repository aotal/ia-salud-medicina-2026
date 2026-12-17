"""Solución verificada Práctica 1 (1.º Grado en Medicina): Bucle Agéntico y Niveles de Autonomía."""
from __future__ import annotations

import csv
import json
import random
from pathlib import Path

SEED = 42
RUTA_CSV = Path(__file__).parent / "casos_bucle_sinteticos.csv"


def clasificar_nivel_autonomia(tarea: str, accion_reversible: str) -> int:
    """Asigna nivel seguro: 1 (informativo), 2 (confirmación obligatoria), 3 (rutina supervisada)."""
    if tarea == "resumir_notas":
        return 1
    if accion_reversible == "no":
        return 2
    if tarea == "organizar_agenda" and accion_reversible == "si":
        return 3
    return 2


def ejecutar_paso_verificacion(fila: dict) -> dict:
    """Simula Percepción -> Planificación -> Acción -> Verificación sobre un caso sintético."""
    valor = fila["valor_observado"].strip()
    if valor == "":
        return {
            "case_id": fila["case_id"],
            "estado": "escalar_humano",
            "motivo": f"falta_{fila['dato_requerido']}",
            "nivel": 2,
        }
    nivel = clasificar_nivel_autonomia(fila["tarea"], fila["accion_reversible"])
    return {
        "case_id": fila["case_id"],
        "estado": "propuesta_lista",
        "motivo": "verificado",
        "nivel": nivel,
    }


def resumir_cohorte(ruta_csv: Path) -> dict:
    random.seed(SEED)
    with ruta_csv.open(newline="", encoding="utf-8") as fh:
        filas = list(csv.DictReader(fh))
    resultados = [ejecutar_paso_verificacion(f) for f in filas]
    return {
        "seed": SEED,
        "total_casos_sinteticos": len(resultados),
        "escalados_por_dato_faltante": sum(1 for r in resultados if r["estado"] == "escalar_humano"),
        "propuestas_nivel_1": sum(1 for r in resultados if r["estado"] == "propuesta_lista" and r["nivel"] == 1),
        "requieren_firma_nivel_2": sum(1 for r in resultados if r["estado"] == "propuesta_lista" and r["nivel"] == 2),
        "rutinas_nivel_3": sum(1 for r in resultados if r["estado"] == "propuesta_lista" and r["nivel"] == 3),
        "detalle": resultados,
    }


def main() -> None:
    resumen = resumir_cohorte(RUTA_CSV)
    out = Path(__file__).parent / "solucion_referencia.json"
    out.write_text(json.dumps(resumen, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(resumen, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
