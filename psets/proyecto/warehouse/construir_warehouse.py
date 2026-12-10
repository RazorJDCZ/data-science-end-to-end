"""Carga el CSV limpio de la práctica en un warehouse de DuckDB local."""
import argparse
from pathlib import Path

import duckdb

BASE = Path(__file__).resolve().parent
LIMPIO = BASE.parent / "data/processed/emergencias.csv"
WAREHOUSE = BASE / "emergencias.duckdb"


def construir(entrada, base):
    if not entrada.is_file():
        raise FileNotFoundError(f"Primero ejecuta calidad/limpiar.py. Falta {entrada}.")
    base.parent.mkdir(parents=True, exist_ok=True)
    with duckdb.connect(str(base)) as conexion:
        conexion.execute("SET threads TO 2")
        conexion.execute("""
            CREATE OR REPLACE TABLE emergencias_raw AS
            SELECT * FROM read_csv_auto(?, header=true,
                types={'cod_canton':'VARCHAR', 'cod_provincia':'VARCHAR'})
        """, [str(entrada)])
        filas = conexion.execute("SELECT count(*) FROM emergencias_raw").fetchone()[0]
        print("Filas cargadas:", filas)
        print(conexion.sql("""
            SELECT provincia, sum(n_emergencias)::BIGINT AS emergencias
            FROM emergencias_raw GROUP BY provincia ORDER BY emergencias DESC, provincia LIMIT 5
        """))


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--entrada", type=Path, default=LIMPIO)
    parser.add_argument("--base", type=Path, default=WAREHOUSE)
    args = parser.parse_args()
    construir(args.entrada, args.base)
