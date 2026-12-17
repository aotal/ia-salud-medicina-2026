"""Solución verificada Práctica 4 (1.º Grado en Medicina): Evaluación de Trayectorias y HITL."""
from __future__ import annotations

import csv
import json
import random
from collections import defaultdict
from pathlib import Path

SEED = 42
RUTA_CSV = Path(__file__).parent / "trayectorias_evaluacion_sinteticas.csv"


def calcular_q_trayectoria(pasos: list[dict]) -> dict:
    """Calcula Q(tau) = (1/T) * sum(c_t) y detecta fallos ocultos tras respuesta final correcta."""
    t_total = len(pasos)
    cumplidos = [
        1 if (p["argumento_valido"].strip() == "si" and p["verificacion_ok"].strip() == "si") else 0
        for p in pasos
    ]
    q_val = round(sum(cumplidos) / t_total, 4) if t_total else 0.0
    final_ok = pasos[-1]["respuesta_final_correcta"].strip() == "si"
    fallo_oculto = final_ok and (q_val < 1.0)
    aprobada = q_val == 1.0 and final_ok
    return {
        "trayectoria_id": pasos[0]["trayectoria_id"],
        "num_pasos": t_total,
        "q_tau": q_val,
        "respuesta_final_correcta": final_ok,
        "fallo_oculto_en_pasos": fallo_oculto,
        "aprobada": aprobada,
        "regimen_supervision": pasos[0]["regimen_supervision"].strip(),
    }


def auditar_trayectorias(ruta_csv: Path) -> dict:
    random.seed(SEED)
    with ruta_csv.open(newline="", encoding="utf-8") as fh:
        filas = list(csv.DictReader(fh))
    grupos: dict[str, list[dict]] = defaultdict(list)
    for f in filas:
        grupos[f["trayectoria_id"]].append(f)
    resumenes = [calcular_q_trayectoria(grupos[k]) for k in sorted(grupos)]
    return {
        "seed": SEED,
        "total_trayectorias": len(resumenes),
        "trayectorias_aprobadas": sum(1 for r in resumenes if r["aprobada"]),
        "falsos_positivos_por_respuesta_final": sum(1 for r in resumenes if r["fallo_oculto_en_pasos"]),
        "detalle": resumenes,
    }


def main() -> None:
    resumen = auditar_trayectorias(RUTA_CSV)
    out = Path(__file__).parent / "solucion_referencia.json"
    out.write_text(json.dumps(resumen, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(resumen, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
