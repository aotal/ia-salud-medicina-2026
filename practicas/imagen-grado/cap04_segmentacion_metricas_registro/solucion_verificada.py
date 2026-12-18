"""Solución verificada Práctica 4 (1.º Grado en Medicina): Dice, Accuracy y HD95."""
from __future__ import annotations

import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from scipy.ndimage import binary_erosion, distance_transform_edt

SEED = 42


def generar_mascaras_sinteticas() -> tuple[np.ndarray, dict[str, np.ndarray]]:
    n = 128
    yy, xx = np.mgrid[0:n, 0:n]
    gt = ((xx - 64) ** 2 + (yy - 64) ** 2) <= 10 ** 2
    pred_vacia = np.zeros_like(gt, dtype=bool)
    pred_con_pico = ((xx - 65) ** 2 + (yy - 64) ** 2) <= 10 ** 2
    pred_con_pico[62:66, 74:108] = True
    pred_precisa = ((xx - 65) ** 2 + (yy - 64) ** 2) <= 10 ** 2
    return gt, {
        "1_modelo_trivial_todo_sano": pred_vacia,
        "2_buen_dice_con_pico_borde": pred_con_pico,
        "3_segmentacion_precisa": pred_precisa,
    }


def calcular_accuracy(pred: np.ndarray, gt: np.ndarray) -> float:
    return float(np.mean(pred == gt))


def calcular_dice(pred: np.ndarray, gt: np.ndarray) -> float:
    interseccion = np.sum(pred & gt)
    suma = np.sum(pred) + np.sum(gt)
    if suma == 0:
        return 1.0
    return float(2.0 * interseccion / suma)


def calcular_hd95(pred: np.ndarray, gt: np.ndarray) -> float:
    if not np.any(pred) or not np.any(gt):
        return float("inf")
    b_pred = pred ^ binary_erosion(pred)
    b_gt = gt ^ binary_erosion(gt)
    d_p2g = distance_transform_edt(~b_gt)[b_pred]
    d_g2p = distance_transform_edt(~b_pred)[b_gt]
    todas = np.concatenate([d_p2g, d_g2p])
    return float(np.percentile(todas, 95))


def main() -> None:
    gt, preds = generar_mascaras_sinteticas()
    resultados = {}
    for nombre, p in preds.items():
        acc = calcular_accuracy(p, gt)
        dice = calcular_dice(p, gt)
        hd95 = calcular_hd95(p, gt)
        resultados[nombre] = {
            "accuracy": round(acc, 4),
            "dice": round(dice, 4),
            "hd95_px": None if np.isinf(hd95) else round(hd95, 2),
        }

    out_dir = Path(__file__).parent
    (out_dir / "solucion_referencia.json").write_text(
        json.dumps({"seed": SEED, "metricas": resultados}, indent=2, ensure_ascii=False),
        encoding="utf-8",
    )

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
    fig.savefig(out_dir / "resultado_verificado_cap04.png", dpi=150)
    plt.close(fig)
    print(json.dumps({"seed": SEED, "metricas": resultados}, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
