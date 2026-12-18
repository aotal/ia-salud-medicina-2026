"""Actividad guiada Práctica 1 (1.º Grado en Medicina): Bucle Agéntico y Niveles de Autonomía.

Completad únicamente los 3 bloques `# TODO` y ejecutad:
    python3 lab_actividad.py
"""
from __future__ import annotations

import csv
import json
import random
from pathlib import Path

SEED = 42
RUTA_CSV = Path(__file__).parent / "casos_bucle_sinteticos.csv"


def clasificar_nivel_autonomia(tarea: str, accion_reversible: str) -> int:
    """Devuelve nivel 1 (informativo), 2 (confirmación obligatoria) o 3 (rutina reversible)."""
    # TODO 1: Devolved:
    # - 1 si `tarea == "resumir_notas"`
    # - 2 si `accion_reversible == "no"`
    # - 3 si `tarea == "organizar_agenda" and accion_reversible == "si"`
    # - 2 por defecto para cualquier otro caso.
    raise NotImplementedError("Completad TODO 1: asignad el nivel de autonomía.")


def ejecutar_paso_verificacion(fila: dict) -> dict:
    """Simula Percepción -> Planificación -> Acción -> Verificación."""
    valor = fila["valor_observado"].strip()
    # TODO 2: Si `valor == ""`, devolved:
    # {"case_id": fila["case_id"], "estado": "escalar_humano", "motivo": f"falta_{fila['dato_requerido']}", "nivel": 2}
    # En caso contrario, calculad `nivel = clasificar_nivel_autonomia(fila["tarea"], fila["accion_reversible"])`
    # y devolved {"case_id": fila["case_id"], "estado": "propuesta_lista", "motivo": "verificado", "nivel": nivel}.
    raise NotImplementedError("Completad TODO 2: implementad la parada ante dato faltante.")


def resumir_cohorte(ruta_csv: Path) -> dict:
    random.seed(SEED)
    with ruta_csv.open(newline="", encoding="utf-8") as fh:
        filas = list(csv.DictReader(fh))
    resultados = [ejecutar_paso_verificacion(f) for f in filas]
    # TODO 3: Calculad `requieren_firma_nivel_2` contando los elementos `r` de `resultados`
    # con `r["estado"] == "propuesta_lista" and r["nivel"] == 2`.
    requieren_firma_nivel_2 = 0
    raise NotImplementedError("Completad TODO 3: contad las propuestas en nivel 2.")
    return {
        "seed": SEED,
        "total_casos_sinteticos": len(resultados),
        "escalados_por_dato_faltante": sum(1 for r in resultados if r["estado"] == "escalar_humano"),
        "propuestas_nivel_1": sum(1 for r in resultados if r["estado"] == "propuesta_lista" and r["nivel"] == 1),
        "requieren_firma_nivel_2": requieren_firma_nivel_2,
        "rutinas_nivel_3": sum(1 for r in resultados if r["estado"] == "propuesta_lista" and r["nivel"] == 3),
        "detalle": resultados,
    }


def main() -> None:
    print(json.dumps(resumir_cohorte(RUTA_CSV), ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
