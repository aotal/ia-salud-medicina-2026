"""Solución verificada Práctica 3 (1.º Grado en Medicina): k-Anonimato y DICOM PS 3.15 Anexo E."""
from __future__ import annotations

from collections import Counter
import json
import random
from pathlib import Path

import numpy as np
import pydicom
from pydicom.dataset import Dataset, FileDataset, FileMetaDataset
from pydicom.uid import ExplicitVRLittleEndian, SecondaryCaptureImageStorage, generate_uid

SEED = 42
BASE = Path(__file__).parent
ETIQUETAS_PHI = (
    "PatientName",
    "PatientID",
    "PatientBirthDate",
    "PatientSex",
    "InstitutionName",
    "ReferringPhysicianName",
    "AccessionNumber",
)


def crear_dicom_sintetico(ruta: Path) -> None:
    ruta.parent.mkdir(parents=True, exist_ok=True)
    file_meta = FileMetaDataset()
    file_meta.MediaStorageSOPClassUID = SecondaryCaptureImageStorage
    file_meta.MediaStorageSOPInstanceUID = generate_uid()
    file_meta.ImplementationClassUID = generate_uid()
    file_meta.TransferSyntaxUID = ExplicitVRLittleEndian

    ds = FileDataset(str(ruta), {}, file_meta=file_meta, preamble=b"\0" * 128)
    ds.SOPClassUID = SecondaryCaptureImageStorage
    ds.SOPInstanceUID = file_meta.MediaStorageSOPInstanceUID
    ds.Modality = "CT"
    ds.SeriesInstanceUID = generate_uid()
    ds.StudyInstanceUID = generate_uid()

    # Datos 100 % ficticios para docencia (cero PHI real)
    ds.PatientName = "DOCENTE^PACIENTE^SINTETICO"
    ds.PatientID = "SINTETICO-0042"
    ds.PatientBirthDate = "19850512"
    ds.PatientSex = "F"
    ds.InstitutionName = "HOSPITAL UNIVERSITARIO SIMULADO"
    ds.ReferringPhysicianName = "MEDICO^DOCENTE"
    ds.AccessionNumber = "ACC-SINT-0042"

    rng = np.random.default_rng(SEED)
    arr = rng.integers(30, 90, size=(64, 64), dtype=np.uint16)
    ds.Rows, ds.Columns = arr.shape
    ds.SamplesPerPixel = 1
    ds.PhotometricInterpretation = "MONOCHROME2"
    ds.PixelRepresentation = 0
    ds.BitsAllocated = 16
    ds.BitsStored = 16
    ds.HighBit = 15
    ds.PixelData = arr.tobytes()
    ds.save_as(str(ruta), write_like_original=False)


def calcular_k_minimo(registros: list[dict[str, str]], columnas_cuasi: tuple[str, ...]) -> int:
    conteo = Counter(tuple(r[c] for c in columnas_cuasi) for r in registros)
    return min(conteo.values())


def generalizar_registro(reg: dict[str, str]) -> dict[str, str]:
    edad = int(reg["edad"])
    tramo = "<40" if edad < 40 else ("40-59" if edad < 60 else ">=60")
    return {
        "edad": tramo,
        "sexo": reg["sexo"],
        "cp": reg["cp"][:2] + "***",
    }


def limpiar_cabecera_dicom(ds: Dataset) -> Dataset:
    for tag in ETIQUETAS_PHI:
        if hasattr(ds, tag):
            if "Date" in tag or tag == "PatientSex":
                delattr(ds, tag)
            else:
                setattr(ds, tag, "ANONIMIZADO")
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

    ruta_sucio = BASE / "dicom_sintetico_sin_limpiar" / "estudio_docente.dcm"
    ruta_limpio = BASE / "dicom_sintetico_anonimizado" / "estudio_docente_anon.dcm"
    ruta_limpio.parent.mkdir(parents=True, exist_ok=True)
    crear_dicom_sintetico(ruta_sucio)

    ds = pydicom.dcmread(str(ruta_sucio))
    ds_limpio = limpiar_cabecera_dicom(ds)
    ds_limpio.save_as(str(ruta_limpio), write_like_original=False)

    res = {
        "n_pacientes_cohorte_sintetica": len(cohorte),
        "k_minimo_bruto": k_bruto,
        "k_minimo_generalizado": k_generalizado,
        "patient_name_sin_limpiar": "DOCENTE^PACIENTE^SINTETICO",
        "patient_name_anonimizado": str(ds_limpio.PatientName),
        "archivo_dicom_sucio": str(ruta_sucio.relative_to(BASE)),
        "archivo_dicom_anonimizado": str(ruta_limpio.relative_to(BASE)),
    }
    (BASE / "solucion_referencia.json").write_text(
        json.dumps(res, indent=2, ensure_ascii=False), encoding="utf-8"
    )
    print(json.dumps(res, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
