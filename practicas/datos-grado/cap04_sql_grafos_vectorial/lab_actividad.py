"""Actividad guiada Práctica 4 (1.º Grado en Medicina): SQL ACID, Grafos y Similitud Vectorial."""
from __future__ import annotations

import json
import math
import sqlite3

SEED = 42


def probar_sql_acid() -> dict:
    """Demuestra atomicidad e integridad referencial (clave foránea) en SQLite en memoria."""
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

    # TODO 1: Intenta insertar una prescripción para un paciente inexistente `'SINT-999'` dentro de un bloque
    # `try ... except sqlite3.IntegrityError:` haciendo `conn.rollback()` y registra `bloqueo_fk = True`.
    bloqueo_fk = False

    n_rx = conn.execute("SELECT COUNT(*) FROM Prescripciones;").fetchone()[0]
    conn.close()
    return {"prescripciones_validas": n_rx, "bloqueo_clave_foranea_acid": bloqueo_fk}


def consultar_grafo_tripletas(farmaco: str) -> list[tuple[str, str, str]]:
    """Filtra las tripletas de un mini grafo biomédico donde el sujeto coincide con `farmaco`."""
    tripletas = [
        ("Metformina", "trata", "Diabetes tipo 2"),
        ("Metformina", "contraindicada_en", "Insuficiencia renal grave"),
        ("Furosemida", "trata", "Edema agudo de pulmón"),
        ("Ibuprofeno", "aumenta_riesgo", "Lesión renal aguda"),
    ]
    # TODO 2: Devuelve la lista de tripletas `(s, r, o)` cuyo sujeto `s` sea igual a `farmaco`.
    return []


def similitud_coseno(a: list[float], b: list[float]) -> float:
    """Calcula la similitud del coseno entre dos vectores clínicos."""
    # TODO 3: Implementa `sum(x*y) / (sqrt(sum(x^2)) * sqrt(sum(y^2)))` redondeado a 4 decimales.
    return 0.0


def main() -> None:
    sql_res = probar_sql_acid()
    grafo_res = consultar_grafo_tripletas("Metformina")
    # Vectores de síntomas [fiebre, tos, disnea, dolor_toracico]
    caso_nuevo = [1.0, 1.0, 0.8, 0.1]
    caso_neumonia = [1.0, 1.0, 0.9, 0.2]
    caso_esguince = [0.0, 0.0, 0.0, 0.0]
    sim_neumonia = similitud_coseno(caso_nuevo, caso_neumonia)
    print(
        json.dumps(
            {
                "sql_acid": sql_res,
                "tripletas_metformina": grafo_res,
                "similitud_coseno_neumonia": sim_neumonia,
            },
            indent=2,
            ensure_ascii=False,
        )
    )


if __name__ == "__main__":
    main()
