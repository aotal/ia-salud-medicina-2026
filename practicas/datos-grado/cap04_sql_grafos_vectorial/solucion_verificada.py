"""Solución verificada Práctica 4 (1.º Grado en Medicina): SQL ACID, Grafos y Similitud Vectorial."""
from __future__ import annotations

import json
import math
import sqlite3
from pathlib import Path

SEED = 42
BASE = Path(__file__).parent


def probar_sql_acid() -> dict:
    conn = sqlite3.connect(":memory:")
    conn.execute("PRAGMA foreign_keys = ON;")
    conn.execute("CREATE TABLE Pacientes (patient_id TEXT PRIMARY KEY, nombre_sintetico TEXT NOT NULL);")
    conn.execute(
        "CREATE TABLE Prescripciones (rx_id INTEGER PRIMARY KEY, patient_id TEXT NOT NULL, farmaco TEXT NOT NULL, "
        "FOREIGN KEY (patient_id) REFERENCES Pacientes(patient_id));"
    )
    conn.execute("INSERT INTO Pacientes VALUES ('SINT-01', 'Paciente Demo A');")
    conn.execute("INSERT INTO Prescripciones (patient_id, farmaco) VALUES ('SINT-01', 'Metformina 850 mg');")
    conn.commit()

    bloqueo_fk = False
    try:
        conn.execute("INSERT INTO Prescripciones (patient_id, farmaco) VALUES ('SINT-999', 'Fármaco Fantasma');")
        conn.commit()
    except sqlite3.IntegrityError:
        conn.rollback()
        bloqueo_fk = True

    n_rx = conn.execute("SELECT COUNT(*) FROM Prescripciones;").fetchone()[0]
    conn.close()
    return {"prescripciones_validas": n_rx, "bloqueo_clave_foranea_acid": bloqueo_fk}


def consultar_grafo_tripletas(farmaco: str) -> list[tuple[str, str, str]]:
    tripletas = [
        ("Metformina", "trata", "Diabetes tipo 2"),
        ("Metformina", "contraindicada_en", "Insuficiencia renal grave"),
        ("Furosemida", "trata", "Edema agudo de pulmón"),
        ("Ibuprofeno", "aumenta_riesgo", "Lesión renal aguda"),
    ]
    return [t for t in tripletas if t[0] == farmaco]


def similitud_coseno(a: list[float], b: list[float]) -> float:
    num = sum(x * y for x, y in zip(a, b))
    den = math.sqrt(sum(x * x for x in a)) * math.sqrt(sum(y * y for y in b))
    if den == 0.0:
        return 0.0
    return round(num / den, 4)


def main() -> None:
    sql_res = probar_sql_acid()
    grafo_res = consultar_grafo_tripletas("Metformina")
    caso_nuevo = [1.0, 1.0, 0.8, 0.1]
    caso_neumonia = [1.0, 1.0, 0.9, 0.2]
    sim_neumonia = similitud_coseno(caso_nuevo, caso_neumonia)
    res = {
        "sql_acid": sql_res,
        "tripletas_metformina": [list(t) for t in grafo_res],
        "similitud_coseno_neumonia": sim_neumonia,
    }
    (BASE / "solucion_referencia.json").write_text(
        json.dumps(res, indent=2, ensure_ascii=False), encoding="utf-8"
    )
    print(json.dumps(res, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
