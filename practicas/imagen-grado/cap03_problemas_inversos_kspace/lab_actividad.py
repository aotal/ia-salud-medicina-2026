"""Práctica 3 (1.º Grado en Medicina): Espacio k de RM, Submuestreo y Reconstrucción.

Completa los 3 bloques `# TODO` y ejecuta:
    uv run --project /home/agente/mayordomo python lab_actividad.py
"""
from __future__ import annotations

from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

SEED = 42


def crear_fantoma_cerebral(n: int = 128) -> np.ndarray:
    """Genera un corte axial cerebral sintético de contraste T2 (cero PHI)."""
    yy, xx = np.mgrid[0:n, 0:n]
    img = np.zeros((n, n), dtype=np.float32)
    craneo = ((xx - 64) / 46.0) ** 2 + ((yy - 64) / 52.0) ** 2 <= 1.0
    parenquima = ((xx - 64) / 40.0) ** 2 + ((yy - 64) / 46.0) ** 2 <= 1.0
    vent_izq = ((xx - 55) / 5.0) ** 2 + ((yy - 60) / 14.0) ** 2 <= 1.0
    vent_der = ((xx - 73) / 5.0) ** 2 + ((yy - 60) / 14.0) ** 2 <= 1.0
    lesion = ((xx - 84) / 4.5) ** 2 + ((yy - 50) / 4.5) ** 2 <= 1.0
    img[craneo] = 0.25
    img[parenquima] = 0.65
    img[vent_izq | vent_der] = 1.0
    img[lesion] = 0.95
    return img


def submuestrear_solo_centro(kspace: np.ndarray, radio: int = 14) -> np.ndarray:
    """Conserva únicamente las frecuencias centrales ('notas graves') del espacio k."""
    n = kspace.shape[0]
    c = n // 2
    # TODO 1: Crea una máscara booleana de ceros `mask = np.zeros_like(kspace, dtype=bool)`
    # y pon a True únicamente la banda central `mask[c - radio:c + radio, c - radio:c + radio] = True`.
    # Devuelve `kspace * mask`.
    raise NotImplementedError("Completa el TODO 1: conserva solo el cuadrado central del espacio k.")


def submuestrear_uniforme(kspace: np.ndarray, salto: int = 4) -> np.ndarray:
    """Salta filas del espacio k cada `salto` líneas para acelerar la RM."""
    # TODO 2: Crea `mask = np.zeros_like(kspace, dtype=bool)` y activa `mask[::salto, :] = True`.
    # Devuelve `kspace * mask`.
    raise NotImplementedError("Completa el TODO 2: conserva 1 de cada `salto` filas del espacio k.")


def reconstruir_desde_kspace(kspace_sub: np.ndarray) -> np.ndarray:
    """Aplica la transformada inversa de Fourier para volver del espacio k a la imagen."""
    # TODO 3: Usa `np.abs(np.fft.ifft2(np.fft.ifftshift(kspace_sub)))`
    raise NotImplementedError("Completa el TODO 3: aplica ifftshift e ifft2 para reconstruir.")


def main() -> None:
    img = crear_fantoma_cerebral()
    kspace = np.fft.fftshift(np.fft.fft2(img))

    k_centro = submuestrear_solo_centro(kspace, radio=14)
    k_salto = submuestrear_uniforme(kspace, salto=4)

    rec_centro = reconstruir_desde_kspace(k_centro)
    rec_salto = reconstruir_desde_kspace(k_salto)

    err_centro = float(np.sqrt(np.mean((rec_centro - img) ** 2)))
    err_salto = float(np.sqrt(np.mean((rec_salto - img) ** 2)))
    print(f"Error cuadrático medio (solo centro -> borrosidad): {err_centro:.4f}")
    print(f"Error cuadrático medio (salto cada 4 líneas -> aliasing): {err_salto:.4f}")

    fig, axes = plt.subplots(1, 3, figsize=(10, 3.3))
    axes[0].imshow(img, cmap="gray")
    axes[0].set_title("RM completa (referencia)")
    axes[1].imshow(rec_centro, cmap="gray")
    axes[1].set_title("Solo centro espacio k\n(pierde bordes finos)")
    axes[2].imshow(rec_salto, cmap="gray")
    axes[2].set_title("Salto uniforme 4x\n(artefactos aliasing)")
    for ax in axes:
        ax.axis("off")
    fig.tight_layout()
    fig.savefig(Path(__file__).with_name("resultado_alumno_cap03.png"), dpi=150)
    plt.close(fig)
    print("Gráfica guardada en resultado_alumno_cap03.png")


if __name__ == "__main__":
    main()
