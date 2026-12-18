"""Actividad guiada Práctica 2 (1.º Grado en Medicina): Jerarquía DICOM, Señal ECG y FHIR."""
from __future__ import annotations

import json
import math
from pathlib import Path

SEED = 42


def generar_ecg_sintetico(fs_hz: float = 500.0, duracion_s: float = 10.0) -> list[float]:
    """Genera una señal periódica sintética tipo ECG (cero PHI) a frecuencia `fs_hz`."""
    n = int(fs_hz * duracion_s)
    return [round(math.sin(2 * math.pi * 1.2 * (i / fs_hz)), 4) for i in range(n)]


def analizar_practica() -> dict:
    fs_hz = 500.0
    duracion_s = 10.0
    muestras = generar_ecg_sintetico(fs_hz=fs_hz, duracion_s=duracion_s)

    # TODO 1: Calcula `delta_t_ms` (intervalo entre muestras en milisegundos = 1000.0 / fs_hz)
    # y comprueba `n_muestras = len(muestras)`.
    delta_t_ms = 0.0
    n_muestras = 0

    # Catálogo sintético de archivos DICOM (Paciente -> Estudio -> Serie -> Instancia)
    catalogo_dicom = [
        {"patient": "SINT-01", "study": "EST-A", "series": "SER-1", "instance": "IMG-01"},
        {"patient": "SINT-01", "study": "EST-A", "series": "SER-1", "instance": "IMG-02"},
        {"patient": "SINT-01", "study": "EST-A", "series": "SER-2", "instance": "IMG-03"},
        {"patient": "SINT-01", "study": "EST-B", "series": "SER-3", "instance": "IMG-04"},
    ]

    # TODO 2: Cuenta cuántos estudios únicos (`n_estudios`), series únicas (`n_series`)
    # e instancias totales (`n_instancias`) hay en `catalogo_dicom` usando conjuntos `set()`.
    n_estudios = 0
    n_series = 0
    n_instancias = 0

    # TODO 3: Construye un recurso minimal HL7 FHIR `Observation` para frecuencia cardíaca = 72 lpm
    # con `resourceType: "Observation"`, `status: "final"`, `code_loinc: "8867-4"` y `value: 72`.
    recurso_fhir = {}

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
    print(json.dumps(analizar_practica(), indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
