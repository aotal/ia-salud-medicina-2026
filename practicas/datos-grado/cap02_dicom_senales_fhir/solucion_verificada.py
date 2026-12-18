"""Solución verificada Práctica 2 (1.º Grado en Medicina): DICOM, Señales ECG y HL7 FHIR."""
from __future__ import annotations

import json
import math
from pathlib import Path

SEED = 42
BASE = Path(__file__).parent


def generar_ecg_sintetico(fs_hz: float = 500.0, duracion_s: float = 10.0) -> list[float]:
    n = int(fs_hz * duracion_s)
    return [round(math.sin(2 * math.pi * 1.2 * (i / fs_hz)), 4) for i in range(n)]


def analizar_practica() -> dict:
    fs_hz = 500.0
    duracion_s = 10.0
    muestras = generar_ecg_sintetico(fs_hz=fs_hz, duracion_s=duracion_s)

    delta_t_ms = round(1000.0 / fs_hz, 3)
    n_muestras = len(muestras)

    catalogo_dicom = [
        {"patient": "SINT-01", "study": "EST-A", "series": "SER-1", "instance": "IMG-01"},
        {"patient": "SINT-01", "study": "EST-A", "series": "SER-1", "instance": "IMG-02"},
        {"patient": "SINT-01", "study": "EST-A", "series": "SER-2", "instance": "IMG-03"},
        {"patient": "SINT-01", "study": "EST-B", "series": "SER-3", "instance": "IMG-04"},
    ]

    n_estudios = len({x["study"] for x in catalogo_dicom})
    n_series = len({x["series"] for x in catalogo_dicom})
    n_instancias = len(catalogo_dicom)

    recurso_fhir = {
        "resourceType": "Observation",
        "status": "final",
        "code_loinc": "8867-4",
        "display": "Heart rate",
        "subject": "Patient/SINT-01",
        "value": 72,
        "unit": "/min",
    }

    return {
        "fs_hz": fs_hz,
        "delta_t_ms": delta_t_ms,
        "n_muestras": n_muestras,
        "n_estudios_dicom": n_estudios,
        "n_series_dicom": n_series,
        "n_instancias_dicom": n_instancias,
        "fhir_observation": recurso_fhir,
    }


def main() -> None:
    res = analizar_practica()
    (BASE / "solucion_referencia.json").write_text(
        json.dumps(res, indent=2, ensure_ascii=False), encoding="utf-8"
    )
    print(json.dumps(res, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
