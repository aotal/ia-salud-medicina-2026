"""Mini-Lab 1 (1.º Grado en Medicina): Tokenización, Temperatura Softmax y Datos Tabulares.

Sin experiencia previa requerida: completa únicamente los 3 bloques `# TODO`.
Ejecución en terminal:
    uv run --project /home/agente/mayordomo python lab_actividad.py
"""
from __future__ import annotations

import json
import math
import re
import numpy as np

SEED = 42

# Recetas sintéticas ficticias (cero datos reales de pacientes)
RECETAS_SINTETICAS = [
    "Warfarina 2,5 mg cada 24 horas vía oral",
    "Digoxina 0.25 mg cada 24 horas vía oral",
    "Piperacilina-tazobactam 4,5 g cada 6 horas intravenosa",
    "Ibuprofeno 400 mg cada 8 horas si dolor",
]


def tokenizar_simple(texto: str, preservar_decimales: bool = False) -> list[str]:
    """Simula un tokenizador generalista frente a uno adaptado que protege decimales."""
    if preservar_decimales:
        return re.findall(r"\d+(?:[.,]\d+)?|[A-Za-zÁÉÍÓÚáéíóúñÑ]+|[^\s\w]", texto)
    tokens: list[str] = []
    for pieza in re.findall(r"\d+|[A-Za-zÁÉÍÓÚáéíóúñÑ]+|[^\s\w]", texto):
        if pieza.isalpha() and len(pieza) > 6 and pieza.lower() not in {"horas"}:
            for i in range(0, len(pieza), 4):
                tokens.append(pieza[i : i + 4])
        else:
            tokens.append(pieza)
    return tokens


def softmax_con_temperatura(logits: np.ndarray, tau: float) -> np.ndarray:
    """Convierte puntuaciones crudas (logits) en probabilidades usando temperatura tau."""
    # TODO 1: Divide `logits` entre `tau`, resta el máximo para evitar desbordamiento numérico,
    # aplica `np.exp(...)` y divide entre la suma total.
    # Pista:
    #   escalados = logits / tau
    #   exps = np.exp(escalados - np.max(escalados))
    #   return exps / np.sum(exps)
    raise NotImplementedError("Completa el TODO 1: calcula softmax con temperatura.")


def contar_recetas_con_decimal(recetas: list[str]) -> int:
    """Cuenta cuántas recetas contienen un número decimal (ej. 2,5 o 0.25)."""
    # TODO 2: Cuenta cuántas cadenas en `recetas` tienen `re.search(r"\\d+[.,]\\d+", r)` distinto de None.
    # Pista: return sum(1 for r in recetas if re.search(r"\\d+[.,]\\d+", r) is not None)
    raise NotImplementedError("Completa el TODO 2: detecta cifras decimales vulnerables.")


def comparar_regla_tabular_vs_texto(rng: np.random.Generator, n: int = 120) -> tuple[float, float]:
    """Compara un corte numérico exacto frente a una búsqueda textual ingenua en cohorte sintética."""
    potasio = rng.normal(4.4, 0.72, size=n)
    glucosa = rng.normal(108.0, 26.0, size=n)
    etiqueta_real = ((potasio > 5.5) | (glucosa > 140.0)).astype(int)

    # TODO 3: Calcula `pred_arbol = ((potasio > 5.5) | (glucosa > 140.0)).astype(int)`
    # y la exactitud `acc_arbol = float(np.mean(pred_arbol == etiqueta_real))`.
    # Después compara con una búsqueda ingenua en texto serializado que solo busca `"K=5."`.
    # Pista:
    #   serializados = [f"K={k:.1f} | Gluc={g:.0f}" for k, g in zip(potasio, glucosa)]
    #   pred_texto = np.array([1 if "K=5." in s else 0 for s in serializados])
    #   acc_texto = float(np.mean(pred_texto == etiqueta_real))
    raise NotImplementedError("Completa el TODO 3: compara corte numérico vs búsqueda textual.")


def main() -> None:
    rng = np.random.default_rng(SEED)
    t_gen = sum(len(tokenizar_simple(r, preservar_decimales=False)) for r in RECETAS_SINTETICAS)
    t_bio = sum(len(tokenizar_simple(r, preservar_decimales=True)) for r in RECETAS_SINTETICAS)
    decimales = contar_recetas_con_decimal(RECETAS_SINTETICAS)

    logits = np.array([4.0, 2.5, 1.0], dtype=np.float64)
    p_baja = softmax_con_temperatura(logits, tau=0.2)
    p_alta = softmax_con_temperatura(logits, tau=1.5)
    acc_arbol, acc_texto = comparar_regla_tabular_vs_texto(rng, n=120)

    resumen = {
        "seed": SEED,
        "tokens_generalista": t_gen,
        "tokens_adaptado": t_bio,
        "recetas_con_decimal": decimales,
        "prob_error_200_tau_02": round(float(p_baja[2]), 4),
        "prob_error_200_tau_15": round(float(p_alta[2]), 4),
        "exactitud_arbol": round(acc_arbol, 4),
        "exactitud_texto_ingenuo": round(acc_texto, 4),
    }
    print(json.dumps(resumen, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
