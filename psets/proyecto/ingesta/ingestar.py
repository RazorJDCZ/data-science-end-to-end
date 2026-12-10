"""Copia la muestra OBT versionada al área cruda y opcionalmente a Postgres."""
import argparse
import hashlib
import os
import shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MUESTRA = (ROOT.parents[1] / "laboratorios/data/obt_emergencias_muestra_6_meses.csv"
           if ROOT.name == "proyecto" else Path("/entrada/obt_emergencias_muestra_6_meses.csv"))
CRUDO = ROOT / "data/raw/emergencias.csv"


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--entrada", type=Path, default=MUESTRA)
    parser.add_argument("--salida", type=Path, default=CRUDO)
    parser.add_argument("--postgres", action="store_true")
    args = parser.parse_args()
    args.salida.parent.mkdir(parents=True, exist_ok=True)
    temporal = args.salida.with_suffix(".tmp")
    shutil.copyfile(args.entrada, temporal)
    temporal.replace(args.salida)
    with args.salida.open("rb") as archivo:
        print("SHA256:", hashlib.file_digest(archivo, "sha256").hexdigest())
    if args.postgres:
        import pandas as pd
        from sqlalchemy import URL, create_engine
        conexion = URL.create(
            "postgresql+psycopg2", username=os.environ["POSTGRES_USER"],
            password=os.environ["POSTGRES_PASSWORD"], host=os.environ["PG_HOST"],
            database=os.environ["POSTGRES_DB"],
        )
        motor = create_engine(conexion)
        try:
            datos = pd.read_csv(args.salida, dtype={"cod_canton": str, "cod_provincia": str})
            with motor.begin() as enlace:
                datos.to_sql("emergencias_raw", enlace, if_exists="replace", index=False, chunksize=1000)
            print("Postgres:", len(datos), "filas")
        finally:
            motor.dispose()


if __name__ == "__main__":
    main()
