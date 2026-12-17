"""Solución verificada Práctica 6 (1.º Grado en Medicina): CLIP, Zero-Shot y Visual Grounding."""
from __future__ import annotations

import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

SEED = 42


def generar_vectores_y_cajas():
    imagenes = {
        "rx_torax_caso_1": np.array([0.85, 0.45, 0.25, 0.10]),
        "rx_torax_caso_2": np.array([0.15, 0.20, 0.92, 0.30]),
    }
    textos = {
        "radiografia de torax normal": np.array([0.10, 0.15, 0.95, 0.25]),
        "opacidad pulmonar focal": np.array([0.88, 0.42, 0.20, 0.08]),
        "derrame pleural basal": np.array([0.35, 0.85, 0.15, 0.38]),
    }
    caja_real = (30, 40, 70, 80)
    caja_pred = (36, 44, 74, 82)
    return imagenes, textos, caja_real, caja_pred


def similitud_coseno(v: np.ndarray, t: np.ndarray) -> float:
    return float(np.dot(v, t) / (np.linalg.norm(v) * np.linalg.norm(t)))


def clasificar_zero_shot(v_img: np.ndarray, textos: dict[str, np.ndarray]) -> tuple[str, dict[str, float]]:
    puntuaciones = {frase: similitud_coseno(v_img, t_vec) for frase, t_vec in textos.items()}
    mejor = max(puntuaciones, key=puntuaciones.get)
    return mejor, puntuaciones


def calcular_iou_cajas(caja_a: tuple[int, int, int, int], caja_b: tuple[int, int, int, int]) -> float:
    ax1, ay1, ax2, ay2 = caja_a
    bx1, by1, bx2, by2 = caja_b
    ix1, iy1 = max(ax1, bx1), max(ay1, by1)
    ix2, iy2 = min(ax2, bx2), min(ay2, by2)
    inter = max(0, ix2 - ix1) * max(0, iy2 - iy1)
    area_a = (ax2 - ax1) * (ay2 - ay1)
    area_b = (bx2 - bx1) * (by2 - by1)
    return float(inter / (area_a + area_b - inter))


def main() -> None:
    imagenes, textos, caja_real, caja_pred = generar_vectores_y_cajas()
    predicciones = {}
    for nombre_img, v in imagenes.items():
        mejor, scores = clasificar_zero_shot(v, textos)
        predicciones[nombre_img] = {
            "prediccion_zero_shot": mejor,
            "similitudes": {k: round(val, 4) for k, val in scores.items()},
        }
    iou = calcular_iou_cajas(caja_real, caja_pred)
    res = {
        "seed": SEED,
        "casos": predicciones,
        "iou_visual_grounding": round(iou, 4),
    }

    out_dir = Path(__file__).parent
    (out_dir / "solucion_referencia.json").write_text(json.dumps(res, indent=2, ensure_ascii=False), encoding="utf-8")

    _, scores_1 = clasificar_zero_shot(imagenes["rx_torax_caso_1"], textos)
    fig, ax = plt.subplots(figsize=(7.5, 3.2))
    etiquetas = list(scores_1.keys())
    valores = list(scores_1.values())
    ax.barh(etiquetas, valores, color=["#888", "#1b9e77", "#1f5a8a"])
    ax.set_xlim(0, 1.05)
    ax.set_xlabel("Similitud del coseno")
    ax.set_title("Emparejamiento Zero-Shot para rx_torax_caso_1")
    fig.tight_layout()
    fig.savefig(out_dir / "resultado_verificado_cap06.png", dpi=150)
    plt.close(fig)
    print(json.dumps(res, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
