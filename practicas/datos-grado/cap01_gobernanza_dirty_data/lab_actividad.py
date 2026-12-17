"""Actividad guiada Práctica 1 (1.º Grado en Medicina): Auditoría de Dirty Data y Principios FAIR."""
from __future__ import annotations

import csv
import json
from pathlib import Path

SEED = 42
RUTA_CSV = Path(__file__).parent / "cohorte_urgencias_sucia_sintetica.csv"


def auditar_cohorte(ruta_csv: Path) -> dict:
    """Detecta duplicados, errores de unidad y valores imposibles en una cohorte sintética."""
    with ruta_csv.open(newline="", encoding="utf-8") as fh:
        filas = list(csv.DictReader(fh))

    n_filas = len(filas)
    ids_vistos: set[str] = set()
    duplicados = 0
    errores_unidad_hb = 0
    temp_imposibles = 0
    celdas_vacias = 0
    hb_normalizadas: list[float] = []

    for fila in filas:
        pid = fila["patient_id"].strip()
        # TODO 1: Si `pid` ya está en `ids_vistos`, incrementa `duplicados` en 1; si no, añádelo a `ids_vistos`.

        hb_raw = fila["hemoglobina"].strip()
        if hb_raw == "":
            celdas_vacias += 1
        else:
            hb_val = float(hb_raw)
            # TODO 2: Si `hb_val > 30` (está en g/L en vez de g/dL), incrementa `errores_unidad_hb`
            # y divide `hb_val` entre 10.0 antes de añadirlo a `hb_normalizadas`.

        t_raw = fila["temperatura_c"].strip()
        if t_raw == "":
            celdas_vacias += 1
        else:
            t_val = float(t_raw)
            # TODO 3: Si `t_val > 45.0` o `t_val < 25.0`, incrementa `temp_imposibles` en 1.

    total_celdas = n_filas * 4
    completitud_pct = round(100.0 * (total_celdas - celdas_vacias) / total_celdas, 2)
    hb_media = round(sum(hb_normalizadas) / len(hb_normalizadas), 2) if hb_normalizadas else 0.0

    return {
        "n_filas": n_filas,
        "duplicados_patient_id": duplicados,
        "errores_unidad_hb": errores_unidad_hb,
        "temperaturas_imposibles": temp_imposibles,
        "celdas_vacias": celdas_vacias,
        "completitud_pct": completitud_pct,
        "hb_media_gdL_corregida": hb_media,
    }


def main() -> None:
    resumen = auditar_cohorte(RUTA_CSV)
    print(json.dumps(resumen, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
