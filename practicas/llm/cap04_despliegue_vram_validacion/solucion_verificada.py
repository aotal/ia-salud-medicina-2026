"""Solución verificada Mini-Lab 4 (1.º Grado en Medicina): VRAM, Métricas Léxicas y MCP."""
from __future__ import annotations

import json
from pathlib import Path

SEED = 42


def vram_pesos_gb(n_parametros_billones: float, bytes_por_parametro: float) -> float:
    return round(n_parametros_billones * bytes_por_parametro, 2)


def solapamiento_palabras(frase_ref: str, frase_modelo: str) -> float:
    s1 = set(frase_ref.lower().split())
    s2 = set(frase_modelo.lower().split())
    return len(s1 & s2) / len(s1 | s2)


def herramienta_imc(peso_kg: float, talla_m: float) -> dict:
    imc = round(peso_kg / (talla_m ** 2), 2)
    return {"imc_kg_m2": imc}


def run_analysis() -> dict:
    vram_fp16 = vram_pesos_gb(32.0, 2.0)
    vram_int8 = vram_pesos_gb(32.0, 1.0)
    vram_int4 = vram_pesos_gb(32.0, 0.5)
    vram_libre_gpu = 5.25
    cabe_int4 = vram_int4 <= vram_libre_gpu

    ref = "se descarta fractura costal aguda"
    invertida = "se observa fractura costal aguda"
    sinonimo = "sin evidencia de rotura osea en costillas"

    sim_invertida = round(solapamiento_palabras(ref, invertida), 4)
    sim_sinonimo = round(solapamiento_palabras(ref, sinonimo), 4)
    imc_res = herramienta_imc(70.0, 1.75)

    return {
        "seed": SEED,
        "vram_32b_fp16_gb": vram_fp16,
        "vram_32b_int8_gb": vram_int8,
        "vram_32b_int4_gb": vram_int4,
        "cabe_32b_int4_en_vram_libre_525_gb": cabe_int4,
        "solapamiento_negacion_invertida": sim_invertida,
        "solapamiento_sinonimo_correcto": sim_sinonimo,
        **imc_res,
    }


def main() -> None:
    out = run_analysis()
    Path(__file__).with_name("solucion_referencia.json").write_text(
        json.dumps(out, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    print(json.dumps(out, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
