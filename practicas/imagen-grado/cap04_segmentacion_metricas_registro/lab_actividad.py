"""Práctica 4 (1.º Grado en Medicina): Coeficiente Dice, Falacia del Accuracy y HD95.

Completa los 3 bloques `# TODO` y ejecuta:
    uv run --project /home/agente/mayordomo python lab_actividad.py
"""
from __future__ import annotations

from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from scipy.ndimage import binary_erosion, distance_transform_edt

SEED = 42


def generar_mascaras_sinteticas() -> tuple[np.ndarray, dict[str, np.ndarray]]:
    """Crea una lesión pequeña real (GT) y tres predicciones candidatas."""
    n = 128
    yy, xx = np.mgrid[0:n, 0:n]
    gt = ((xx - 64) ** 2 + (yy - 64) ** 2) <= 10 ** 2  # ~317 px (~1.9% de la imagen)

    pred_vacia = np.zeros_like(gt, dtype=bool)

    pred_con_pico = ((xx - 65) ** 2 + (yy - 64) ** 2) <= 10 ** 2
    pred_con_pico[62:66, 74:108] = True  # Pico largo erróneo en el borde

    pred_precisa = ((xx - 65) ** 2 + (yy - 64) ** 2) <= 10 ** 2

    return gt, {
        "1_modelo_trivial_todo_sano": pred_vacia,
        "2_buen_dice_con_pico_borde": pred_con_pico,
        "3_segmentacion_precisa": pred_precisa,
    }


def calcular_accuracy(pred: np.ndarray, gt: np.ndarray) -> float:
    """Porcentaje global de píxeles acertados."""
    # TODO 1: Calcula `float(np.mean(pred == gt))`
    raise NotImplementedError("Completa el TODO 1: devuelve la proporción de píxeles donde pred == gt.")


def calcular_dice(pred: np.ndarray, gt: np.ndarray) -> float:
    """Coeficiente Dice = 2 * |P ∩ G| / (|P| + |G|)."""
    # TODO 2: Calcula `interseccion = np.sum(pred & gt)` y `suma = np.sum(pred) + np.sum(gt)`.
    # Si `suma == 0`, devuelve 1.0; en caso contrario devuelve `float(2.0 * interseccion / suma)`.
    raise NotImplementedError("Completa el TODO 2: implementa la fórmula del coeficiente Dice.")


def calcular_hd95(pred: np.ndarray, gt: np.ndarray) -> float:
    """Distancia de Hausdorff al percentil 95 entre contornos (en píxeles)."""
    if not np.any(pred) or not np.any(gt):
        return float("inf")
    b_pred = pred ^ binary_erosion(pred)
    b_gt = gt ^ binary_erosion(gt)
    # TODO 3: Usa `distance_transform_edt(~b_gt)` para medir la distancia desde cada punto de `b_pred` a `b_gt`
    # y viceversa (`distance_transform_edt(~b_pred)`), junta las distancias de ambos contornos y calcula `np.percentile(..., 95)`.
    raise NotImplementedError("Completa el TODO 3: calcula el percentil 95 de las distancias entre contornos.")


def main() -> None:
    gt, preds = generar_mascaras_sinteticas()
    for nombre, p in preds.items():
        acc = calcular_accuracy(p, gt)
        dice = calcular_dice(p, gt)
        hd95 = calcular_hd95(p, gt)
        print(f"{nombre:28s} | Accuracy={acc:.4f} | Dice={dice:.4f} | HD95={hd95:.2f} px")

    fig, axes = plt.subplots(1, 3, figsize=(10.5, 3.3))
    for ax, (nombre, p) in zip(axes, preds.items()):
        canvas = np.zeros((*gt.shape, 3), dtype=float)
        canvas[gt] = [0.2, 0.5, 0.9]
        canvas[p] = [0.95, 0.5, 0.1]
        canvas[gt & p] = [0.15, 0.75, 0.35]
        ax.imshow(canvas)
        ax.set_title(nombre.replace("_", " "), fontsize=9)
        ax.axis("off")
    fig.tight_layout()
    fig.savefig(Path(__file__).with_name("resultado_alumno_cap04.png"), dpi=150)
    plt.close(fig)
    print("Gráfica guardada en resultado_alumno_cap04.png")


if __name__ == "__main__":
    main()
