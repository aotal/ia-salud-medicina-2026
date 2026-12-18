"""Práctica 2 (1.º Grado en Medicina): Espacio Latente y Ruido de Difusión.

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


def generar_imagenes_y_latentes(seed: int = SEED) -> tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray]:
    """Genera dos estados sintéticos (sano A y nódulo grande B) y sus vectores latentes z."""
    n = 96
    yy, xx = np.mgrid[0:n, 0:n]
    base = np.exp(-((xx - 48) ** 2 + (yy - 48) ** 2) / (2 * 24 ** 2))
    # Imagen A: pulmón limpio (z_A = [0.0, 0.0]); Imagen B: nódulo marcado (z_B = [1.0, 0.8])
    img_a = base.copy()
    nodulo = 0.8 * np.exp(-((xx - 36) ** 2 + (yy - 46) ** 2) / (2 * 6 ** 2))
    img_b = np.clip(base + nodulo, 0, 1.5)
    z_a = np.array([0.0, 0.0], dtype=float)
    z_b = np.array([1.0, 0.8], dtype=float)
    return img_a, img_b, z_a, z_b


def interpolar_latente(z_a: np.ndarray, z_b: np.ndarray, alpha: float) -> np.ndarray:
    """Calcula un punto intermedio en el espacio latente entre z_a y z_b."""
    # TODO 1: Calcula la mezcla lineal (1 - alpha) * z_a + alpha * z_b
    raise NotImplementedError("Completa el TODO 1: devuelve (1 - alpha) * z_a + alpha * z_b.")


def distancia_latente(z_a: np.ndarray, z_b: np.ndarray) -> float:
    """Calcula la distancia euclídea entre dos códigos en el espacio latente."""
    # TODO 2: Usa `float(np.linalg.norm(z_b - z_a))`
    raise NotImplementedError("Completa el TODO 2: calcula la norma euclídea entre z_b y z_a.")


def anadir_ruido_difusion(img: np.ndarray, fuerza_ruido: float, rng: np.random.Generator) -> np.ndarray:
    """Simula un paso del proceso directo de difusión añadiendo ruido gaussiano."""
    # TODO 3: Combina la señal original y ruido: `(1 - fuerza_ruido) * img + fuerza_ruido * rng.normal(0.5, 0.25, img.shape)`
    raise NotImplementedError("Completa el TODO 3: añade ruido controlado para simular difusión.")


def main() -> None:
    rng = np.random.default_rng(SEED)
    img_a, img_b, z_a, z_b = generar_imagenes_y_latentes()

    dist = distancia_latente(z_a, z_b)
    z_medio = interpolar_latente(z_a, z_b, alpha=0.5)
    print(f"Distancia en el espacio latente entre A y B: {dist:.4f}")
    print(f"Punto medio latente (alpha=0.5): {z_medio.tolist()}")

    # Reconstrucción visual intuitiva asociada a alpha=0.5 y simulación de difusión
    img_medio = 0.5 * img_a + 0.5 * img_b
    ruido_leve = anadir_ruido_difusion(img_b, 0.30, rng)
    ruido_alto = anadir_ruido_difusion(img_b, 0.85, rng)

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
    fig.savefig(Path(__file__).with_name("resultado_alumno_cap02.png"), dpi=150)
    plt.close(fig)
    print("Gráfica guardada en resultado_alumno_cap02.png")


if __name__ == "__main__":
    main()
