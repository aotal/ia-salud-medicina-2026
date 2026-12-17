"""Solución verificada Mini-Lab 5 (1.º Grado en Medicina): Entropía Semántica, PHI y Sesgos."""
from __future__ import annotations

import json
import math
from pathlib import Path
import re

SEED = 42

CLUSTERS_COHERENTES = [5]
CLUSTERS_CONTRADICTORIOS = [2, 1, 1, 1]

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
    total = sum(conteos_cluster)
    h = 0.0
    for c in conteos_cluster:
        if c > 0:
            p = c / total
            h -= p * math.log2(p)
    return round(h, 4)


def detectar_phi_sintetica(texto: str) -> dict:
    return {
        "dni_detectado": re.search(r"\b\d{8}[A-Z]\b", texto) is not None,
        "telefono_detectado": re.search(r"\b\d{3}-\d{3}-\d{3}\b", texto) is not None,
    }


def tasa_cambio_contrafactual(pares: list[tuple[str, str]]) -> float:
    cambios = sum(1 for a, b in pares if a != b)
    return cambios / len(pares)


def run_analysis() -> dict:
    h_ok = entropia_semantica(CLUSTERS_COHERENTES)
    h_alerta = entropia_semantica(CLUSTERS_CONTRADICTORIOS)
    phi_res = detectar_phi_sintetica(TEXTO_SHADOW_AI_FICTICIO)
    flip_rate = round(tasa_cambio_contrafactual(PARES_CONTRAFACTUALES_SINTETICOS), 4)
    return {
        "seed": SEED,
        "entropia_coherente_bits": h_ok,
        "entropia_contradictoria_bits": h_alerta,
        **phi_res,
        "tasa_cambio_contrafactual": flip_rate,
    }


def main() -> None:
    out = run_analysis()
    Path(__file__).with_name("solucion_referencia.json").write_text(
        json.dumps(out, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    print(json.dumps(out, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
