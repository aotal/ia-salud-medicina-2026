"""Solución verificada Práctica 1 (1.º Grado en Medicina): Dirty Data, DRIP y Data Cards."""
from __future__ import annotations

import csv
import json
import random
from pathlib import Path

SEED = 42
BASE = Path(__file__).parent
RUTA_CSV = BASE / "cohorte_urgencias_sucia_sintetica.csv"


def generar_cohorte_sintetica(ruta_csv: Path, n_pacientes: int = 38) -> None:
    """Genera una cohorte clínica 100 % sintética con defectos típicos de Dirty Data."""
    rng = random.Random(SEED)
    filas: list[dict[str, str]] = []
    for i in range(1, n_pacientes + 1):
        pid = f"SINT-{i:03d}"
        edad = str(rng.randint(19, 88))
        hb = round(rng.uniform(10.5, 16.2), 1)
        temp = round(rng.uniform(36.0, 38.9), 1)
        # Inyectar defectos reproducibles
        if i in (5, 14, 27):
            hb_str = f"{round(hb * 10, 0):.0f}"  # g/L en vez de g/dL
        elif i in (10, 33):
            hb_str = ""  # celda vacía silenciosa
        else:
            hb_str = f"{hb:.1f}"

        if i == 19:
            temp_str = "368.0"  # olvido de coma decimal
        elif i in (8, 22, 31):
            temp_str = ""
        else:
            temp_str = f"{temp:.1f}"

        filas.append(
            {
                "patient_id": pid,
                "edad": edad,
                "hemoglobina": hb_str,
                "temperatura_c": temp_str,
            }
        )
    # 2 registros duplicados por doble alta en urgencias
    filas.append(dict(filas[2]))
    filas.append(dict(filas[11]))

    with ruta_csv.open("w", newline="", encoding="utf-8") as fh:
        writer = csv.DictWriter(fh, fieldnames=["patient_id", "edad", "hemoglobina", "temperatura_c"])
        writer.writeheader()
        writer.writerows(filas)


def auditar_cohorte(ruta_csv: Path) -> dict:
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
        if pid in ids_vistos:
            duplicados += 1
        else:
            ids_vistos.add(pid)

        hb_raw = fila["hemoglobina"].strip()
        if hb_raw == "":
            celdas_vacias += 1
        else:
            hb_val = float(hb_raw)
            if hb_val > 30.0:
                errores_unidad_hb += 1
                hb_val = hb_val / 10.0
            hb_normalizadas.append(hb_val)

        t_raw = fila["temperatura_c"].strip()
        if t_raw == "":
            celdas_vacias += 1
        else:
            t_val = float(t_raw)
            if t_val > 45.0 or t_val < 25.0:
                temp_imposibles += 1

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
    generar_cohorte_sintetica(RUTA_CSV)
    resumen = auditar_cohorte(RUTA_CSV)
    (BASE / "solucion_referencia.json").write_text(
        json.dumps(resumen, indent=2, ensure_ascii=False), encoding="utf-8"
    )
    print(json.dumps(resumen, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
