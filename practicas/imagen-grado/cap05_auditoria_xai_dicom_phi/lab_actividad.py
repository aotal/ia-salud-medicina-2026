"""Práctica 5 (1.º Grado en Medicina): Auditoría de Privacidad DICOM (Anexo E), Texto Quemado y Cribado.

Completa los 3 bloques `# TODO` y ejecuta:
    uv run --project /home/agente/mayordomo python lab_actividad.py
"""
from __future__ import annotations

from pathlib import Path

import numpy as np
import pydicom

SEED = 42
ETIQUETAS_SENSIBLES = (
    "PatientName",
    "PatientID",
    "PatientBirthDate",
    "InstitutionName",
    "ReferringPhysicianName",
)


def ocultar_texto_quemado(imagen: np.ndarray, alto_banda: int = 16) -> np.ndarray:
    """Enmascara a 0 la banda superior donde suelen quemarse nombre/fecha en ecografías."""
    copia = imagen.copy()
    # TODO 1: Pon a 0 las primeras `alto_banda` filas de `copia` (`copia[:alto_banda, :] = 0`)
    raise NotImplementedError("Completa el TODO 1: enmascara a cero la banda superior con texto quemado.")


def limpiar_cabecera_dicom(ds: pydicom.Dataset) -> pydicom.Dataset:
    """Sustituye etiquetas identificativas por 'ANONIMIZADO' según DICOM PS 3.15 Anexo E."""
    # TODO 2: Recorre `ETIQUETAS_SENSIBLES`; si `hasattr(ds, tag)`, asigna `"ANONIMIZADO"`
    # con `setattr(ds, tag, "ANONIMIZADO")`.
    raise NotImplementedError("Completa el TODO 2: sustituye las etiquetas sensibles por 'ANONIMIZADO'.")


def precision_en_cribado(sensibilidad: float, especificidad: float, prevalencia: float) -> float:
    """Calcula el Valor Predictivo Positivo (Precisión) dada la prevalencia real."""
    # TODO 3: Calcula:
    #   vp = sensibilidad * prevalencia
    #   fp = (1.0 - especificidad) * (1.0 - prevalencia)
    # y devuelve `float(vp / (vp + fp))`
    raise NotImplementedError("Completa el TODO 3: calcula Precisión = VP / (VP + FP) según prevalencia.")


def main() -> None:
    ruta_sucio = Path(__file__).parent / "dicom_sintetico_sin_limpiar" / "estudio_docente.dcm"
    if not ruta_sucio.is_file():
        raise FileNotFoundError("Ejecuta primero `solucion_verificada.py` o revisa la carpeta dicom_sintetico_sin_limpiar.")

    ds = pydicom.dcmread(str(ruta_sucio))
    print("Etiquetas antes de limpiar:", {t: str(getattr(ds, t, "")) for t in ETIQUETAS_SENSIBLES})

    img_limpia = ocultar_texto_quemado(ds.pixel_array, alto_banda=16)
    ds_limpio = limpiar_cabecera_dicom(ds)
    print("Etiquetas tras limpiar:", {t: str(getattr(ds_limpio, t, "")) for t in ETIQUETAS_SENSIBLES})
    print(f"Máximo en banda superior tras ocultar texto quemado: {int(img_limpia[:16, :].max())}")

    for prev in (0.30, 0.01):
        ppv = precision_en_cribado(sensibilidad=0.90, especificidad=0.90, prevalencia=prev)
        print(f"Con Sens=90% y Esp=90% -> si prevalencia={prev*100:.0f}%, Precisión (VPP)={ppv*100:.2f}%")


if __name__ == "__main__":
    main()
