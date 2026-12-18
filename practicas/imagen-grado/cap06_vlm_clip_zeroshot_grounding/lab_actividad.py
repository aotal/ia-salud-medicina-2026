"""Práctica 6 (1.º Grado en Medicina): Similitud del Coseno (CLIP), Zero-Shot y Visual Grounding.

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


def generar_vectores_y_cajas() -> tuple[dict[str, np.ndarray], dict[str, np.ndarray], tuple[int, int, int, int], tuple[int, int, int, int]]:
    """Crea vectores latentes normalizados imagen/texto y dos cajas (x1, y1, x2, y2) de grounding."""
    imagenes = {
        "rx_torax_caso_1": np.array([0.85, 0.45, 0.25, 0.10]),
        "rx_torax_caso_2": np.array([0.15, 0.20, 0.92, 0.30]),
    }
    textos = {
        "radiografia de torax normal": np.array([0.10, 0.15, 0.95, 0.25]),
        "opacidad pulmonar focal": np.array([0.88, 0.42, 0.20, 0.08]),
        "derrame pleural basal": np.array([0.35, 0.85, 0.15, 0.38]),
    }
    caja_real = (30, 40, 70, 80)      # (x1, y1, x2, y2)
    caja_pred = (36, 44, 74, 82)
    return imagenes, textos, caja_real, caja_pred


def similitud_coseno(v: np.ndarray, t: np.ndarray) -> float:
    """Calcula sim(v, t) = (v · t) / (||v|| * ||t||)."""
    # TODO 1: Calcula `float(np.dot(v, t) / (np.linalg.norm(v) * np.linalg.norm(t)))`
    raise NotImplementedError("Completa el TODO 1: implementa la similitud del coseno.")


def clasificar_zero_shot(v_img: np.ndarray, textos: dict[str, np.ndarray]) -> tuple[str, dict[str, float]]:
    """Elige el texto con mayor similitud del coseno frente al vector de la imagen."""
    puntuaciones = {frase: similitud_coseno(v_img, t_vec) for frase, t_vec in textos.items()}
    # TODO 2: Encuentra la clave con puntuación máxima usando `max(puntuaciones, key=puntuaciones.get)`
    raise NotImplementedError("Completa el TODO 2: devuelve `(mejor_frase, puntuaciones)`.")


def calcular_iou_cajas(caja_a: tuple[int, int, int, int], caja_b: tuple[int, int, int, int]) -> float:
    """Mide cuánto coincide la caja de grounding del VLM con la caja real (IoU)."""
    ax1, ay1, ax2, ay2 = caja_a
    bx1, by1, bx2, by2 = caja_b
    ix1, iy1 = max(ax1, bx1), max(ay1, by1)
    ix2, iy2 = min(ax2, bx2), min(ay2, by2)
    inter = max(0, ix2 - ix1) * max(0, iy2 - iy1)
    area_a = (ax2 - ax1) * (ay2 - ay1)
    area_b = (bx2 - bx1) * (by2 - by1)
    # TODO 3: Devuelve `float(inter / (area_a + area_b - inter))`
    raise NotImplementedError("Completa el TODO 3: calcula Intersection over Union (IoU).")


def main() -> None:
    imagenes, textos, caja_real, caja_pred = generar_vectores_y_cajas()
    for nombre_img, v in imagenes.items():
        mejor, scores = clasificar_zero_shot(v, textos)
        print(f"{nombre_img} -> Zero-Shot: '{mejor}' | scores={ {k: round(val, 4) for k, val in scores.items()} }")

    iou = calcular_iou_cajas(caja_real, caja_pred)
    print(f"IoU de Visual Grounding entre caja real y predicha: {iou:.4f}")

    # Visualización intuitiva de las puntuaciones del caso 1
    _, scores_1 = clasificar_zero_shot(imagenes["rx_torax_caso_1"], textos)
    fig, ax = plt.subplots(figsize=(7.5, 3.2))
    etiquetas = list(scores_1.keys())
    valores = list(scores_1.values())
    ax.barh(etiquetas, valores, color=["#888", "#1b9e77", "#1f5a8a"])
    ax.set_xlim(0, 1.05)
    ax.set_xlabel("Similitud del coseno")
    ax.set_title("Emparejamiento Zero-Shot para rx_torax_caso_1")
    fig.tight_layout()
    fig.savefig(Path(__file__).with_name("resultado_alumno_cap06.png"), dpi=150)
    plt.close(fig)
    print("Gráfica guardada en resultado_alumno_cap06.png")


if __name__ == "__main__":
    main()
