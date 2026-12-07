"""Etapa 4: cada lunes, puntua las reservas que llegan esa semana con la
version produccion del modelo y marca cuales sobrevender.

    python puntuar_semana.py 2017-08-07

Escribe semana_<lunes>.csv, una fila por reserva, con la version del modelo
que la puntuo.
"""

import argparse
from datetime import date, timedelta
import logging

import duckdb
import mlflow.sklearn
from mlflow import MlflowClient

from hotel import RUTA_DB, X

logging.getLogger("mlflow").setLevel(logging.ERROR)

NOMBRE = "cancelaciones-hotel"
ALIAS = "produccion"


def reservas_de_la_semana(lunes):
    """Las reservas de reservas_modelo que llegan entre el lunes y el
    domingo, los dos incluidos, ordenadas por arrival_date e id_reserva."""
    inicio = date.fromisoformat(lunes)
    if inicio.weekday() != 0:
        raise ValueError("La fecha de inicio debe ser lunes.")
    domingo = inicio + timedelta(days=6)
    with duckdb.connect(RUTA_DB, read_only=True) as con:
        return con.execute("""
            SELECT * FROM reservas_modelo
            WHERE arrival_date BETWEEN ? AND ?
            ORDER BY arrival_date, id_reserva
        """, [inicio, domingo]).df()


def puntuar(modelo, reservas, umbral, version):
    """Una fila por reserva, en el mismo orden, con id_reserva, arrival_date,
    probabilidad (redondeada a 3 decimales), sobrevender (True si la
    probabilidad es mayor o igual que el umbral) y version_modelo."""
    salida = reservas[["id_reserva", "arrival_date"]].copy()
    if salida.empty:
        # Scikit-learn requiere al menos una fila para predecir.
        return salida.assign(probabilidad=float("nan"), sobrevender=False, version_modelo=str(version))
    probabilidad = modelo.predict_proba(X(reservas))[:, 1]
    salida["probabilidad"] = probabilidad.round(3)
    salida["sobrevender"] = probabilidad >= umbral
    salida["version_modelo"] = str(version)
    return salida


def cargar_produccion(cliente):
    """Lee el umbral y el pipeline de la misma versión, aunque cambie el alias."""
    version = cliente.get_model_version_by_alias(NOMBRE, ALIAS)
    umbral = float(version.tags["umbral"])
    if not 0 <= umbral <= 1:
        raise ValueError("El umbral registrado debe estar entre cero y uno.")
    modelo = mlflow.sklearn.load_model(f"models:/{NOMBRE}/{version.version}")
    return version, umbral, modelo


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("lunes", help="Inicio de la semana en formato AAAA-MM-DD")
    lunes = parser.parse_args().lunes
    reservas = reservas_de_la_semana(lunes)
    version, umbral, modelo = cargar_produccion(MlflowClient())
    salida = puntuar(modelo, reservas, umbral, version.version)
    salida.to_csv(f"semana_{lunes}.csv", index=False)

    print(f"Version {version.version}, umbral {umbral}: {len(salida)} llegadas, "
          f"{int(salida['sobrevender'].sum())} para sobrevender")
    print(salida.head(8).to_string(index=False))
