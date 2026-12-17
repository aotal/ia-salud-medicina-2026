"""Solución verificada Práctica 2 (1.º Grado en Medicina): Espacio Latente y Difusión."""
from __future__ import annotations

import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

SEED = 42


def generar_imagenes_y_latentes(seed: int = SEED) -> tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray]:
    n = 96
    yy, xx = np.mgrid[0:n, 0:n]
    base = np.exp(-((xx - 48) ** 2 + (yy - 48) ** 2) / (2 * 24 ** 2))
    img_a = base.copy()
    nodulo = 0.8 * np.exp(-((xx - 36) ** 2 + (yy - 46) ** 2) / (2 * 6 ** 2))
    img_b = np.clip(base + nodulo, 0, 1.5)
    z_a = np.array([0.0, 0.0], dtype=float)
    z_b = np.array([1.0, 0.8], dtype=float)
    return img_a, img_b, z_a, z_b


def interpolar_latente(z_a: np.ndarray, z_b: np.ndarray, alpha: float) -> np.ndarray:
    return (1.0 - alpha) * z_a + alpha * z_b


def distancia_latente(z_a: np.ndarray, z_b: np.ndarray) -> float:
    return float(np.linalg.norm(z_b - z_a))


def anadir_ruido_difusion(img: np.ndarray, fuerza_ruido: float, rng: np.random.Generator) -> np.ndarray:
    return (1.0 - fuerza_ruido) * img + fuerza_ruido * rng.normal(0.5, 0.25, img.shape)


def main() -> None:
    rng = np.random.default_rng(SEED)
    img_a, img_b, z_a, z_b = generar_imagenes_y_latentes()
    dist = distancia_latente(z_a, z_b)
    z_medio = interpolar_latente(z_a, z_b, alpha=0.5)
    ruido_leve = anadir_ruido_difusion(img_b, 0.30, rng)
    ruido_alto = anadir_ruido_difusion(img_b, 0.85, rng)

    # Relación señal-ruido aproximada (desviación estándar señal vs ruido)
    snr_leve = float(np.std(img_b) / (np.std(ruido_leve - img_b) + 1e-8))
    snr_alto = float(np.std(img_b) / (np.std(ruido_alto - img_b) + 1e-8))

    res = {
        "seed": SEED,
        "distancia_latente_AB": round(dist, 4),
        "punto_medio_latente": [round(float(x), 4) for x in z_medio],
        "snr_difusion_t030": round(snr_leve, 4),
        "snr_difusion_t085": round(snr_alto, 4),
    }

    out_dir = Path(__file__).parent
    (out_dir / "solucion_referencia.json").write_text(json.dumps(res, indent=2, ensure_ascii=False), encoding="utf-8")

    img_medio = 0.5 * img_a + 0.5 * img_b
    fig, axes = plt.subplots(1, 4, figsize=(11, 2.8))
    for ax, im, t in zip(
        axes,
        [img_a, img_medio, ruido_leve, ruido_alto],
        ["A (sano, α=0)", "Punto medio (α=0,5)", "Difusión t=0,30", "Difusión t=0,85"],
    ):
        ax.imshow(im, cmap="gray")
        ax.set_title(t, fontsize=9)
        ax.axis("off")
    fig.tight_layout()
    fig.savefig(out_dir / "resultado_verificado_cap02.png", dpi=150)
    plt.close(fig)
    print(json.dumps(res, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
