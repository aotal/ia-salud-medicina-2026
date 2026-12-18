"""Solución verificada Práctica 5 (1.º Grado en Medicina): DICOM PS 3.15 Anexo E y Cribado."""
from __future__ import annotations

import json
from pathlib import Path

import numpy as np
import pydicom
from pydicom.dataset import Dataset, FileDataset, FileMetaDataset
from pydicom.uid import ExplicitVRLittleEndian, SecondaryCaptureImageStorage, generate_uid

SEED = 42
ETIQUETAS_SENSIBLES = (
    "PatientName",
    "PatientID",
    "PatientBirthDate",
    "PatientSex",
    "OtherPatientIDs",
    "PatientAddress",
    "InstitutionName",
    "InstitutionAddress",
    "ReferringPhysicianName",
    "PerformingPhysicianName",
    "OperatorsName",
    "AccessionNumber",
)


def crear_dicom_sintetico(ruta: Path) -> None:
    """Crea un DICOM sintético docente con PHI ficticio y texto quemado en píxeles."""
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

    # Datos completamente ficticios para docencia (cero PHI real)
    ds.PatientName = "DOCENTE^PACIENTE^SINTETICO"
    ds.PatientID = "SINTETICO-0042"
    ds.PatientBirthDate = "19800101"
    ds.PatientSex = "O"
    ds.InstitutionName = "HOSPITAL SIMULADO DOCENTE"
    ds.ReferringPhysicianName = "MEDICO^DOCENTE"
    ds.AccessionNumber = "ACC-SINT-42"

    rng = np.random.default_rng(SEED)
    arr = rng.integers(20, 80, size=(96, 96), dtype=np.uint16)
    arr[4:12, 6:64] = 2500  # Simula texto clínico quemado en banda superior
    ds.Rows, ds.Columns = arr.shape
    ds.SamplesPerPixel = 1
    ds.PhotometricInterpretation = "MONOCHROME2"
    ds.PixelRepresentation = 0
    ds.BitsAllocated = 16
    ds.BitsStored = 16
    ds.HighBit = 15
    ds.PixelData = arr.tobytes()
    ds.save_as(str(ruta), write_like_original=False)


def ocultar_texto_quemado(imagen: np.ndarray, alto_banda: int = 16) -> np.ndarray:
    copia = imagen.copy()
    copia[:alto_banda, :] = 0
    return copia


def limpiar_cabecera_dicom(ds: Dataset) -> Dataset:
    for tag in ETIQUETAS_SENSIBLES:
        if hasattr(ds, tag):
            setattr(ds, tag, "" if tag == "PatientBirthDate" else "ANONIMIZADO")
    return ds


def precision_en_cribado(sensibilidad: float, especificidad: float, prevalencia: float) -> float:
    vp = sensibilidad * prevalencia
    fp = (1.0 - especificidad) * (1.0 - prevalencia)
    return float(vp / (vp + fp))


def main() -> None:
    base = Path(__file__).parent
    ruta_sucio = base / "dicom_sintetico_sin_limpiar" / "estudio_docente.dcm"
    ruta_anon = base / "dicom_sintetico_anonimizado" / "estudio_docente_anon.dcm"
    crear_dicom_sintetico(ruta_sucio)

    ds = pydicom.dcmread(str(ruta_sucio))
    arr_limpio = ocultar_texto_quemado(ds.pixel_array, alto_banda=16)
    ds_limpio = limpiar_cabecera_dicom(ds)
    ds_limpio.PixelData = arr_limpio.astype(np.uint16).tobytes()
    ruta_anon.parent.mkdir(parents=True, exist_ok=True)
    ds_limpio.save_as(str(ruta_anon), write_like_original=False)

    ppv_30 = precision_en_cribado(0.90, 0.90, 0.30)
    ppv_01 = precision_en_cribado(0.90, 0.90, 0.01)

    res = {
        "seed": SEED,
        "max_banda_superior_original": int(pydicom.dcmread(str(ruta_sucio)).pixel_array[:16, :].max()),
        "max_banda_superior_limpia": int(arr_limpio[:16, :].max()),
        "ppv_prevalencia_30pct": round(ppv_30, 4),
        "ppv_prevalencia_1pct": round(ppv_01, 4),
    }
    (base / "solucion_referencia.json").write_text(json.dumps(res, indent=2, ensure_ascii=False), encoding="utf-8")
    print(json.dumps(res, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
