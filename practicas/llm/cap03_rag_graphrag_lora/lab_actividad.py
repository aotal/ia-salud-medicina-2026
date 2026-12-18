"""Mini-Lab 3 (1.º Grado en Medicina): Chunking Clínico, GraphRAG Multi-Salto y Ahorro LoRA.

Sin experiencia previa requerida: completa únicamente los 3 bloques `# TODO`.
Ejecución en terminal:
    uv run --project /home/agente/mayordomo python lab_actividad.py
"""
from __future__ import annotations

import json

SEED = 42

PROTOCOLO_SINTETICO = (
    "## Dosis estándar\n"
    "Administrar Anticoagulante Z 150 mg cada 12 horas por vía oral.\n"
    "## Ajuste renal\n"
    "CONTRAINDICADO si aclaramiento renal es inferior a 30 mL/min."
)

# Grafo biomédico sintético de tripletas verificadas (cero PHI)
GRAFO_SINTETICO = {
    "Farmaco_A": {"metabolizado_por": "Enzima_CYP3A4"},
    "Farmaco_B": {"inhibe": "Enzima_CYP3A4"},
}


def evaluar_chunking(texto: str, tamano_fijo: int = 75) -> tuple[int, int]:
    """Compara fragmentos ciegos por caracteres frente a cortes por sección (`##`)."""
    # TODO 1: Divide `texto` en trozos ciegos cada `tamano_fijo` caracteres:
    # `chunks_ciegos = [texto[i : i + tamano_fijo] for i in range(0, len(texto), tamano_fijo)]`
    # y comprueba cuántos contienen a la vez `"150 mg"` y `"CONTRAINDICADO"`.
    # Haz lo mismo dividiendo por secciones `"## "` (`chunks_clinicos = [s for s in texto.split("## ") if s.strip()]`).
    raise NotImplementedError("Completa el TODO 1: compara chunking ciego vs por encabezados.")


def detectar_interaccion_dos_saltos(grafo: dict, farmaco_actual: str, nuevo_farmaco: str) -> bool:
    """Comprueba en 2 saltos si `nuevo_farmaco` inhibe la enzima que elimina `farmaco_actual`."""
    # TODO 2: Lee `enzima = grafo.get(farmaco_actual, {}).get("metabolizado_por")`
    # y `enzima_inhibida = grafo.get(nuevo_farmaco, {}).get("inhibe")`.
    # Devuelve `bool(enzima and enzima == enzima_inhibida)`.
    raise NotImplementedError("Completa el TODO 2: recorre 2 saltos en el grafo.")


def calcular_ahorro_lora(d: int = 4096, k: int = 4096, r: int = 16) -> tuple[int, int, float]:
    """Calcula parámetros congelados W0, parámetros entrenables LoRA (A+B) y % de reducción."""
    # TODO 3: `params_w0 = d * k`, `params_lora = r * (d + k)` y
    # `reduccion_pct = round((1.0 - params_lora / params_w0) * 100.0, 2)`.
    raise NotImplementedError("Completa el TODO 3: calcula parámetros de LoRA vs matriz completa.")


def main() -> None:
    ok_ciego, ok_clinico = evaluar_chunking(PROTOCOLO_SINTETICO)
    interaccion = detectar_interaccion_dos_saltos(GRAFO_SINTETICO, "Farmaco_A", "Farmaco_B")
    w0, lora, red = calcular_ahorro_lora()
    print(json.dumps({
        "seed": SEED,
        "chunks_ciegos_completos": ok_ciego,
        "chunks_clinicos_por_seccion": ok_clinico,
        "interaccion_2_saltos_detectada": interaccion,
        "parametros_w0": w0,
        "parametros_lora_r16": lora,
        "reduccion_parametros_pct": red,
    }, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
