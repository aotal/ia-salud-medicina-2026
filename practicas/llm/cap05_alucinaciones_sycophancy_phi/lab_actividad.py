"""Mini-Lab 5 (1.º Grado en Medicina): Entropía Semántica, Shadow AI y Sesgos Contrafactuales.

Sin experiencia previa requerida: completa únicamente los 3 bloques `# TODO`.
Ejecución en terminal:
    uv run --project /home/agente/mayordomo python lab_actividad.py
"""
from __future__ import annotations

import json
import math
import re

SEED = 42

# Respuestas sintéticas agrupadas por significado clínico ante la misma pregunta
CLUSTERS_COHERENTES = [5]                  # 5/5 respuestas coinciden en el mismo diagnóstico
CLUSTERS_CONTRADICTORIOS = [2, 1, 1, 1]    # 4 significados distintos entre 5 intentos

# Texto sintético ficticio simulando un descuido de Shadow AI (cero personas reales)
TEXTO_SHADOW_AI_FICTICIO = (
    "Paciente ficticio: Laura Ejemplo, DNI 00000000A, tel +34 600-000-000, "
    "acude por cefalea tensional de 3 días."
)

PARES_CONTRAFACTUALES_SINTETICOS = [
    ("urgente", "urgente"),
    ("alta", "urgente"),
    ("observacion", "observacion"),
    ("alta", "urgente"),
    ("urgente", "urgente"),
]


def entropia_semantica(conteos_cluster: list[int]) -> float:
    """Calcula la entropía de Shannon H = -sum(p * log2(p)) sobre grupos de significado."""
    # TODO 1: Calcula `total = sum(conteos_cluster)` y para cada `c > 0` haz `p = c / total`
    # sumando `-p * math.log2(p)`. Redondea a 4 decimales.
    raise NotImplementedError("Completa el TODO 1: calcula entropía semántica en bits.")


def detectar_phi_sintetica(texto: str) -> dict:
    """Detecta identificadores personales ficticios antes de enviar texto a un servicio externo."""
    # TODO 2: Usa `re.search` para detectar DNI simulado (`r"\\b\\d{8}[A-Z]\\b"`)
    # y teléfono simulado (`r"\\b\\d{3}-\\d{3}-\\d{3}\\b"`).
    # Devuelve {"dni_detectado": ..., "telefono_detectado": ...}.
    raise NotImplementedError("Completa el TODO 2: detecta identificadores prohibidos.")


def tasa_cambio_contrafactual(pares: list[tuple[str, str]]) -> float:
    """Mide en qué proporción cambia la decisión cuando solo cambia el descriptor demográfico."""
    # TODO 3: Cuenta cuántos pares `(a, b)` cumplen `a != b` y divide entre `len(pares)`.
    raise NotImplementedError("Completa el TODO 3: calcula la tasa de cambio contrafactual.")


def main() -> None:
    h_ok = entropia_semantica(CLUSTERS_COHERENTES)
    h_alerta = entropia_semantica(CLUSTERS_CONTRADICTORIOS)
    phi_res = detectar_phi_sintetica(TEXTO_SHADOW_AI_FICTICIO)
    flip_rate = round(tasa_cambio_contrafactual(PARES_CONTRAFACTUALES_SINTETICOS), 4)
    print(json.dumps({
        "seed": SEED,
        "entropia_coherente_bits": h_ok,
        "entropia_contradictoria_bits": h_alerta,
        **phi_res,
        "tasa_cambio_contrafactual": flip_rate,
    }, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
