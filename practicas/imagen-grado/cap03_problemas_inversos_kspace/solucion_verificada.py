"""Solución verificada Práctica 3 (1.º Grado en Medicina): Espacio k y Problemas Inversos."""
from __future__ import annotations

import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

SEED = 42


def crear_fantoma_cerebral(n: int = 128) -> np.ndarray:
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
    c = kspace.shape[0] // 2
    mask = np.zeros_like(kspace, dtype=bool)
    mask[c - radio : c + radio, c - radio : c + radio] = True
    return kspace * mask


def submuestrear_uniforme(kspace: np.ndarray, salto: int = 4) -> np.ndarray:
    mask = np.zeros_like(kspace, dtype=bool)
    mask[::salto, :] = True
    return kspace * mask


def reconstruir_desde_kspace(kspace_sub: np.ndarray) -> np.ndarray:
    return np.abs(np.fft.ifft2(np.fft.ifftshift(kspace_sub)))


def main() -> None:
    img = crear_fantoma_cerebral()
    kspace = np.fft.fftshift(np.fft.fft2(img))
    k_centro = submuestrear_solo_centro(kspace, radio=14)
    k_salto = submuestrear_uniforme(kspace, salto=4)
    rec_centro = reconstruir_desde_kspace(k_centro)
    rec_salto = reconstruir_desde_kspace(k_salto)

    rmse_centro = float(np.sqrt(np.mean((rec_centro - img) ** 2)))
    rmse_salto = float(np.sqrt(np.mean((rec_salto - img) ** 2)))
    frac_medida_centro = float((28 * 28) / img.size)
    frac_medida_salto = 0.25

    res = {
        "seed": SEED,
        "fraccion_kspace_centro": round(frac_medida_centro, 4),
        "fraccion_kspace_salto4x": frac_medida_salto,
        "rmse_solo_centro": round(rmse_centro, 5),
        "rmse_salto_4x": round(rmse_salto, 5),
    }

    out_dir = Path(__file__).parent
    (out_dir / "solucion_referencia.json").write_text(json.dumps(res, indent=2, ensure_ascii=False), encoding="utf-8")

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
    fig.savefig(out_dir / "resultado_verificado_cap03.png", dpi=150)
    plt.close(fig)
    print(json.dumps(res, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
