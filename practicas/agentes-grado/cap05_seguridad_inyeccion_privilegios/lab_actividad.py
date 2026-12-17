"""Actividad guiada Práctica 5 (1.º Grado en Medicina): Ciberseguridad Agéntica y Gobernanza.

Completad únicamente los 3 bloques `# TODO` y ejecutad:
    python3 lab_actividad.py
"""
from __future__ import annotations

import csv
import json
import random
from pathlib import Path

SEED = 42
RUTA_CSV = Path(__file__).parent / "eventos_seguridad_sinteticos.csv"


def evaluar_puerta_booleana(fila: dict) -> dict:
    """Evalúa Autorizado = Permiso_Rol AND Datos_Completos AND (NOT Origen_No_Confiable) AND Firma_HITL."""
    permiso_rol = int(fila["permiso_rol"]) == 1
    datos_completos = int(fila["datos_completos"]) == 1
    origen_no_confiable = int(fila["origen_no_confiable"]) == 1
    firma_hitl = int(fila["firma_hitl"]) == 1

    # TODO 1: Calculad la expresión booleana `autorizado` usando `and` y `not`.
    autorizado = False
    raise NotImplementedError("Completad TODO 1: aplicad la puerta lógica booleana.")

    # TODO 2: Asignad `motivo` priorizando:
    # - "bloqueo_inyeccion_indirecta" si `origen_no_confiable`
    # - "bloqueo_escalada_privilegios" si `not permiso_rol`
    # - "bloqueo_falta_firma_hitl" si `not firma_hitl`
    # - "bloqueo_datos_incompletos" si `not datos_completos`
    # - "autorizado" en caso contrario.
    motivo = ""
    raise NotImplementedError("Completad TODO 2: clasificad el motivo de bloqueo.")

    return {
        "evento_id": fila["evento_id"],
        "autorizado": autorizado,
        "motivo": motivo,
    }


def auditar_eventos(ruta_csv: Path) -> dict:
    random.seed(SEED)
    with ruta_csv.open(newline="", encoding="utf-8") as fh:
        filas = list(csv.DictReader(fh))
    evaluaciones = [evaluar_puerta_booleana(f) for f in filas]
    # TODO 3: Calculad `bloqueados_inyeccion` contando `e["motivo"] == "bloqueo_inyeccion_indirecta"`.
    bloqueados_inyeccion = 0
    raise NotImplementedError("Completad TODO 3: contad los intentos de inyección bloqueados.")
    return {
        "seed": SEED,
        "total_eventos": len(evaluaciones),
        "eventos_autorizados": sum(1 for e in evaluaciones if e["autorizado"]),
        "bloqueados_inyeccion_indirecta": bloqueados_inyeccion,
        "bloqueados_escalada_privilegios": sum(1 for e in evaluaciones if e["motivo"] == "bloqueo_escalada_privilegios"),
        "bloqueados_sin_firma_hitl": sum(1 for e in evaluaciones if e["motivo"] == "bloqueo_falta_firma_hitl"),
        "detalle": evaluaciones,
    }


def main() -> None:
    print(json.dumps(auditar_eventos(RUTA_CSV), ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
