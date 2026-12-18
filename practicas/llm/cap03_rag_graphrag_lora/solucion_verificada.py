"""Solución verificada Mini-Lab 3 (1.º Grado en Medicina): Chunking, GraphRAG y LoRA."""
from __future__ import annotations

import json
from pathlib import Path

SEED = 42

PROTOCOLO_SINTETICO = (
    "## Dosis estándar\n"
    "Administrar Anticoagulante Z 150 mg cada 12 horas por vía oral.\n"
    "## Ajuste renal\n"
    "CONTRAINDICADO si aclaramiento renal es inferior a 30 mL/min."
)

GRAFO_SINTETICO = {
    "Farmaco_A": {"metabolizado_por": "Enzima_CYP3A4"},
    "Farmaco_B": {"inhibe": "Enzima_CYP3A4"},
}


def evaluar_chunking(texto: str, tamano_fijo: int = 75) -> tuple[int, int]:
    chunks_ciegos = [texto[i : i + tamano_fijo] for i in range(0, len(texto), tamano_fijo)]
    juntos_ciego = sum(1 for c in chunks_ciegos if ("150 mg" in c and "CONTRAINDICADO" in c))
    chunks_clinicos = [s.strip() for s in texto.split("## ") if s.strip()]
    return juntos_ciego, len(chunks_clinicos)


def detectar_interaccion_dos_saltos(grafo: dict, farmaco_actual: str, nuevo_farmaco: str) -> bool:
    enzima = grafo.get(farmaco_actual, {}).get("metabolizado_por")
    enzima_inhibida = grafo.get(nuevo_farmaco, {}).get("inhibe")
    return bool(enzima and enzima == enzima_inhibida)


def calcular_ahorro_lora(d: int = 4096, k: int = 4096, r: int = 16) -> tuple[int, int, float]:
    params_w0 = d * k
    params_lora = r * (d + k)
    reduccion_pct = round((1.0 - params_lora / params_w0) * 100.0, 2)
    return params_w0, params_lora, reduccion_pct


def run_analysis() -> dict:
    ok_ciego, n_secciones = evaluar_chunking(PROTOCOLO_SINTETICO)
    interaccion = detectar_interaccion_dos_saltos(GRAFO_SINTETICO, "Farmaco_A", "Farmaco_B")
    w0, lora, red = calcular_ahorro_lora()
    return {
        "seed": SEED,
        "chunks_ciegos_con_dosis_y_contraindicacion_juntas": ok_ciego,
        "secciones_clinicas_preservadas": n_secciones,
        "interaccion_2_saltos_detectada": interaccion,
        "parametros_w0": w0,
        "parametros_lora_r16": lora,
        "reduccion_parametros_pct": red,
    }


def main() -> None:
    out = run_analysis()
    Path(__file__).with_name("solucion_referencia.json").write_text(
        json.dumps(out, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    print(json.dumps(out, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
