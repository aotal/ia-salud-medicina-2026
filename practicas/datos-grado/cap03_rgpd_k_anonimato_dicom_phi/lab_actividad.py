"""Actividad guiada Práctica 3 (1.º Grado en Medicina): k-Anonimato y DICOM PS 3.15 Anexo E."""
from __future__ import annotations

from collections import Counter
import json
import random
from pathlib import Path

import pydicom
from pydicom.dataset import Dataset

SEED = 42
ETIQUETAS_PHI = (
    "PatientName",
    "PatientID",
    "PatientBirthDate",
    "PatientSex",
    "InstitutionName",
    "ReferringPhysicianName",
    "AccessionNumber",
)


def calcular_k_minimo(registros: list[dict[str, str]], columnas_cuasi: tuple[str, ...]) -> int:
    """Devuelve el tamaño del grupo más pequeño (k) para los cuasi-identificadores dados."""
    # TODO 1: Usa `Counter` sobre las tuplas `tuple(r[c] for c in columnas_cuasi)` y devuelve `min(conteo.values())`.
    return 0


def generalizar_registro(reg: dict[str, str]) -> dict[str, str]:
    """Generaliza edad a 3 tramos (`<40`, `40-59`, `>=60`) y código postal a los 2 primeros dígitos."""
    edad = int(reg["edad"])
    # TODO 2: Calcula `tramo = "<40" if edad < 40 else ("40-59" if edad < 60 else ">=60")`
    # y recorta el código postal a `reg["cp"][:2] + "***"`.
    return dict(reg)


def limpiar_cabecera_dicom(ds: Dataset) -> Dataset:
    """Elimina o sustituye las etiquetas PHI de `ETIQUETAS_PHI` según DICOM PS 3.15 Anexo E."""
    # TODO 3: Recorre `ETIQUETAS_PHI`; si `hasattr(ds, tag)`, fíjalo a `""` si contiene `"Date"`, o a `"ANONIMIZADO"`.
    return ds


def main() -> None:
    rng = random.Random(SEED)
    cps = ["25001", "25003", "25004", "08001", "08002"]
    cohorte = [
        {"edad": str(rng.randint(20, 69)), "sexo": rng.choice(["F", "M"]), "cp": rng.choice(cps)}
        for _ in range(40)
    ]
    k_bruto = calcular_k_minimo(cohorte, ("edad", "sexo", "cp"))
    cohorte_gen = [generalizar_registro(r) for r in cohorte]
    k_generalizado = calcular_k_minimo(cohorte_gen, ("edad", "sexo", "cp"))

    ruta_sucio = Path(__file__).parent / "dicom_sintetico_sin_limpiar" / "estudio_docente.dcm"
    if ruta_sucio.exists():
        ds = pydicom.dcmread(str(ruta_sucio))
        ds_limpio = limpiar_cabecera_dicom(ds)
        nombre_tras_limpiar = str(getattr(ds_limpio, "PatientName", ""))
    else:
        nombre_tras_limpiar = "Ejecuta primero solucion_verificada.py"

    print(
        json.dumps(
            {
                "k_minimo_bruto": k_bruto,
                "k_minimo_generalizado": k_generalizado,
                "patient_name_limpio": nombre_tras_limpiar,
            },
            indent=2,
            ensure_ascii=False,
        )
    )


if __name__ == "__main__":
    main()
