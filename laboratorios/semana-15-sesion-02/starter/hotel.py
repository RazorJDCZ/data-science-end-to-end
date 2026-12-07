"""Lo que comparten todas las etapas: donde esta el warehouse, que columnas
usa el modelo, la preparacion y lo que cuesta cada error.

    from hotel import OBJETIVO, X, costo, leer, preparacion

Las etapas lo importan en vez de copiarlo: si cambia algo aqui, cambia para
todas.
"""

import duckdb
import numpy as np
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.impute import SimpleImputer
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler

RUTA_DB = "hotel.duckdb"
OBJETIVO = "is_canceled"

NUMERICAS = [
    "lead_time", "noches", "mes", "adults", "children", "babies", "adr",
    "previous_cancellations", "previous_bookings_not_canceled", "is_repeated_guest",
    "days_in_waiting_list", "required_car_parking_spaces", "total_of_special_requests",
]
# Estado y fecha de cierre quedan para auditoría en DuckDB. No son entradas.
CATEGORICAS = [
    "hotel", "meal", "country", "market_segment", "distribution_channel",
    "reserved_room_type", "deposit_type", "customer_type", "agent",
]
NUMERICAS_LUNES = ["lead_time", "mes"]
CATEGORICAS_LUNES = ["hotel"]

# La accion: el hotel sobrevende la habitacion de cada reserva que el modelo
# marca como probable cancelacion.
COSTO_REUBICACION = 200        # la marco, el huesped llego y hay que alojarlo en otro hotel
COSTO_HABITACION_VACIA = 100   # cancelo, no la marco, y la habitacion queda sin vender
UMBRALES = [round(u, 2) for u in np.arange(0.05, 0.96, 0.05)]


def leer(periodo):
    """Las reservas de un periodo ("entrenamiento", "validacion" o
    "produccion") de la vista reservas_modelo, ordenadas por llegada."""
    with duckdb.connect(RUTA_DB, read_only=True) as con:
        return con.execute(
            "SELECT * FROM reservas_modelo WHERE periodo = ? ORDER BY arrival_date, id_reserva", [periodo]
        ).df()


def lunes_de_llegada(reservas):
    return reservas.arrival_date - pd.to_timedelta(reservas.arrival_date.dt.dayofweek, unit="D")


def cancelada_antes_del_lunes(reservas):
    """Usa la fecha del estado final solo para estimar qué filas ya no estaban activas."""
    return (reservas[OBJETIVO].eq(1) & reservas.reservation_status.eq("Canceled")
            & reservas.reservation_status_date.lt(lunes_de_llegada(reservas)))


def vigente_al_lunes(reservas):
    """Exige que la reserva ya existiera antes del lunes y siguiera activa."""
    fecha_alta = reservas.arrival_date - pd.to_timedelta(reservas.lead_time, unit="D")
    return fecha_alta.lt(lunes_de_llegada(reservas)) & ~cancelada_antes_del_lunes(reservas)


def X(reservas, categoricas=None, numericas=None):
    """Las columnas que recibe el modelo, en el orden de la preparacion."""
    numericas = NUMERICAS if numericas is None else numericas
    return reservas[numericas + (CATEGORICAS if categoricas is None else categoricas)]


def preparacion(categoricas=None, numericas=None):
    return ColumnTransformer([
        ("numericas", Pipeline([
            ("imputar", SimpleImputer(strategy="median")),
            ("escalar", StandardScaler()),
        ]), NUMERICAS if numericas is None else numericas),
        ("categoricas", Pipeline([
            ("imputar", SimpleImputer(strategy="most_frequent")),
            ("codificar", OneHotEncoder(handle_unknown="ignore", min_frequency=30, sparse_output=False)),
        ]), CATEGORICAS if categoricas is None else categoricas),
    ])


def costo(y, probabilidad, umbral):
    """Euros que cuestan los errores si se sobrevende toda reserva con
    probabilidad >= umbral."""
    y = np.asarray(y)
    marcadas = np.asarray(probabilidad) >= umbral
    reubicaciones = ((y == 0) & marcadas).sum()
    vacias = ((y == 1) & ~marcadas).sum()
    return int(reubicaciones * COSTO_REUBICACION + vacias * COSTO_HABITACION_VACIA)
