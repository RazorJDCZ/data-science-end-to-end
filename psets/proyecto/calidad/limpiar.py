"""Prepara la OBT cantón-día y conserva los faltantes estructurales."""
import argparse
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
CRUDO = ROOT / "data/raw/emergencias.csv"
LIMPIO = ROOT / "data/processed/emergencias.csv"
LLAVE = ["cod_canton", "fecha"]


def limpiar(entrada, salida):
    datos = pd.read_csv(entrada, dtype={"cod_canton": "string", "cod_provincia": "string"})
    inicial = len(datos)
    datos = datos.drop_duplicates().copy()
    fechas = pd.to_datetime(datos["fecha"], format="%Y-%m-%d", errors="coerce")
    conteos = pd.to_numeric(datos["n_emergencias"], errors="coerce")
    canton_valido = datos["cod_canton"].str.fullmatch(r"\d{4}", na=False)
    if (fechas.isna() | conteos.isna() | conteos.lt(0) | conteos.mod(1).ne(0) | ~canton_valido).any():
        raise ValueError("La OBT contiene una fecha, código o conteo inválido.")
    datos["fecha"] = fechas.dt.strftime("%Y-%m-%d")
    datos["n_emergencias"] = conteos.astype("int64")
    if datos.duplicated(LLAVE).any():
        raise ValueError("Hay filas distintas con la misma clave cantón-día.")
    salida.parent.mkdir(parents=True, exist_ok=True)
    temporal = salida.with_suffix(".tmp")
    datos.sort_values(LLAVE).to_csv(temporal, index=False, lineterminator="\n")
    temporal.replace(salida)
    print(f"Entrada: {inicial} | duplicados exactos: {inicial-len(datos)} | salida: {len(datos)}")
    print("Emergencias:", int(conteos.sum()), "| objetivos t+3 aún sin etiqueta:", datos["obj_n_emergencias_t3"].isna().sum())


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--entrada", type=Path, default=CRUDO)
    parser.add_argument("--salida", type=Path, default=LIMPIO)
    args = parser.parse_args()
    limpiar(args.entrada, args.salida)
