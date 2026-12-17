"""Solución verificada Práctica 5 (1.º Grado en Medicina): Ciberseguridad Agéntica y Gobernanza."""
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

    autorizado = permiso_rol and datos_completos and (not origen_no_confiable) and firma_hitl

    if origen_no_confiable:
        motivo = "bloqueo_inyeccion_indirecta"
    elif not permiso_rol:
        motivo = "bloqueo_escalada_privilegios"
    elif not firma_hitl:
        motivo = "bloqueo_falta_firma_hitl"
    elif not datos_completos:
        motivo = "bloqueo_datos_incompletos"
    else:
        motivo = "autorizado"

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
    return {
        "seed": SEED,
        "total_eventos": len(evaluaciones),
        "eventos_autorizados": sum(1 for e in evaluaciones if e["autorizado"]),
        "bloqueados_inyeccion_indirecta": sum(1 for e in evaluaciones if e["motivo"] == "bloqueo_inyeccion_indirecta"),
        "bloqueados_escalada_privilegios": sum(1 for e in evaluaciones if e["motivo"] == "bloqueo_escalada_privilegios"),
        "bloqueados_sin_firma_hitl": sum(1 for e in evaluaciones if e["motivo"] == "bloqueo_falta_firma_hitl"),
        "detalle": evaluaciones,
    }


def main() -> None:
    resumen = auditar_eventos(RUTA_CSV)
    out = Path(__file__).parent / "solucion_referencia.json"
    out.write_text(json.dumps(resumen, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(resumen, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
