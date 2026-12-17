"""Mini-Lab 4 (1.º Grado en Medicina): Cuantización VRAM, Ceguera de BLEU/ROUGE y MCP.

Sin experiencia previa requerida: completa únicamente los 3 bloques `# TODO`.
Ejecución en terminal:
    uv run --project /home/agente/mayordomo python lab_actividad.py
"""
from __future__ import annotations

import json

SEED = 42


def vram_pesos_gb(n_parametros_billones: float, bytes_por_parametro: float) -> float:
    """Calcula la memoria aproximada en GB para cargar los pesos del modelo."""
    # TODO 1: Multiplica `n_parametros_billones` (en miles de millones, 10^9) por `bytes_por_parametro`.
    # Ejemplo: 32B * 2 bytes (FP16) = 64.0 GB.
    # Pista: return round(n_parametros_billones * bytes_por_parametro, 2)
    raise NotImplementedError("Completa el TODO 1: calcula la VRAM de los pesos.")


def solapamiento_palabras(frase_ref: str, frase_modelo: str) -> float:
    """Calcula la fracción de palabras compartidas (proxy simple de métricas léxicas)."""
    # TODO 2: Convierte ambas frases a conjuntos de palabras en minúsculas con `set(frase.lower().split())`
    # y devuelve `len(ref & mod) / len(ref | mod)`.
    raise NotImplementedError("Completa el TODO 2: calcula el solapamiento léxico.")


def herramienta_imc(peso_kg: float, talla_m: float) -> dict:
    """Simula una herramienta determinista invocada vía Function Calling / MCP."""
    # TODO 3: Calcula `imc = round(peso_kg / (talla_m ** 2), 2)` y devuelve {"imc_kg_m2": imc}.
    raise NotImplementedError("Completa el TODO 3: implementa el cálculo determinista del IMC.")


def main() -> None:
    vram_fp16 = vram_pesos_gb(32.0, 2.0)
    vram_int4 = vram_pesos_gb(32.0, 0.5)
    vram_libre_gpu = 5.25  # Ejemplo real de VRAM libre con vLLM residente en GPU de 48 GB
    cabe_int4_sin_parar_vllm = vram_int4 <= vram_libre_gpu

    ref = "se descarta fractura costal aguda"
    invertida = "se observa fractura costal aguda"
    sinonimo = "sin evidencia de rotura osea en costillas"

    sim_invertida = round(solapamiento_palabras(ref, invertida), 4)
    sim_sinonimo = round(solapamiento_palabras(ref, sinonimo), 4)
    imc_res = herramienta_imc(70.0, 1.75)

    print(json.dumps({
        "seed": SEED,
        "vram_32b_fp16_gb": vram_fp16,
        "vram_32b_int4_gb": vram_int4,
        "cabe_32b_int4_en_vram_libre_525_gb": cabe_int4_sin_parar_vllm,
        "solapamiento_negacion_invertida": sim_invertida,
        "solapamiento_sinonimo_correcto": sim_sinonimo,
        **imc_res,
    }, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
