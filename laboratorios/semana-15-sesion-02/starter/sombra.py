"""Captura lotes de los lunes y concilia resultados sin cambiar el inventario."""
import argparse
from contextlib import closing
from datetime import datetime, timedelta
from hashlib import sha256
import json
from pathlib import Path
import sqlite3
from zoneinfo import ZoneInfo

import numpy as np
import pandas as pd

from modelo_lunes import GRUPOS, HOTELES, UMBRAL, metricas, puntajes

LISBOA = ZoneInfo("Europe/Lisbon")
RESERVAS = ["id_reserva", "hotel", "fecha_alta", "arrival_date", "estado"]
INVENTARIO = ["hotel", "fecha", "habitaciones_libres", "capacidad_reubicacion"]
RESULTADOS = ["id_reserva", "is_canceled", "grupo"]


def instante(texto):
    fecha = datetime.fromisoformat(texto)
    if fecha.tzinfo is None:
        raise ValueError("Indica el desfase horario en la fecha y hora.")
    return fecha.astimezone(LISBOA)


def leer_csv(ruta, columnas):
    df = pd.read_csv(ruta, dtype=str, keep_default_na=False)
    if set(df) != set(columnas) or len(df.columns) != len(columnas):
        raise ValueError(f"{ruta.name}: se esperan estas columnas: {', '.join(columnas)}.")
    if df.empty or df.eq("").any().any():
        raise ValueError(f"{ruta.name}: el CSV debe tener filas y valores completos.")
    return df[columnas].copy()


def fechas(columna):
    if not columna.str.fullmatch(r"\d{4}-\d{2}-\d{2}").all():
        raise ValueError("Las fechas del CSV deben usar AAAA-MM-DD.")
    return pd.to_datetime(columna, format="%Y-%m-%d")


def captura(reservas, inventario, fecha_hora, paquete):
    lunes = fecha_hora.date()
    domingo = lunes + timedelta(days=6)
    if lunes.weekday() != 0:
        raise ValueError("La captura operativa corresponde a un lunes de Lisboa.")
    if not reservas.hotel.isin(HOTELES).all() or not inventario.hotel.isin(HOTELES).all():
        raise ValueError("Hotel fuera de los códigos definidos para el modelo.")
    if reservas.id_reserva.duplicated().any() or not reservas.estado.eq("activa").all():
        raise ValueError("La captura debe contener IDs únicos y reservas activas.")
    x = reservas.assign(fecha_alta=fechas(reservas.fecha_alta), arrival_date=fechas(reservas.arrival_date),
                        lunes=pd.Timestamp(lunes))
    if not (x.fecha_alta < x.lunes).all() or not x.arrival_date.between(str(lunes), str(domingo)).all():
        raise ValueError("Se necesitan altas previas al lunes y llegadas dentro de los siete días.")
    dias = fechas(inventario.fecha)
    claves = list(zip(inventario.hotel, dias.dt.date))
    esperadas = {(h, lunes + timedelta(days=i)) for h in inventario.hotel.unique() for i in range(7)}
    if (set(claves) != esperadas or len(claves) != len(esperadas)
            or not set(reservas.hotel).issubset(inventario.hotel)):
        raise ValueError("El inventario debe cubrir los siete días una vez por cada hotel incluido.")
    for col in INVENTARIO[2:]:
        if not inventario[col].str.fullmatch(r"[0-9]+").all():
            raise ValueError(f"{col} requiere enteros no negativos.")
    if paquete["version"] != 1 or paquete["informe"]["modo"] != "sombra" or paquete["informe"]["umbral"] != UMBRAL:
        raise ValueError("El archivo del modelo no corresponde al protocolo de sombra.")
    p = puntajes(paquete["modelo"], x)
    if not np.isfinite(p).all() or ((p < 0) | (p > 1)).any():
        raise ValueError("El modelo produjo probabilidades inválidas.")
    filas = reservas.assign(probabilidad=p, marca_sombra=p > UMBRAL).sort_values("id_reserva")
    return {"lunes": str(lunes), "capturado_en": fecha_hora.isoformat(), "umbral": UMBRAL,
            "modelo": paquete["modelo"]["nombre"], "sha256_modelo": digest(paquete),
            "accion": "sin_cambio_en_ventas",
            "inventario": inventario.sort_values(["hotel", "fecha"]).to_dict("records"),
            "reservas": filas.to_dict("records")}


def canonico(contenido):
    return json.dumps(contenido, ensure_ascii=False, sort_keys=True, allow_nan=False, separators=(",", ":"))


def digest(contenido):
    return sha256(canonico(contenido).encode("utf-8")).hexdigest()


def guardar(ruta, tipo, lunes, contenido):
    """Reintenta sin duplicar. Rechaza cualquier intento de sustituir lo registrado."""
    ruta.parent.mkdir(parents=True, exist_ok=True)
    with closing(sqlite3.connect(ruta)) as db, db:
        db.execute("CREATE TABLE IF NOT EXISTS bitacora (tipo TEXT, lunes TEXT, sha TEXT, datos TEXT,"
                   " PRIMARY KEY(tipo, lunes))")
        db.execute("BEGIN IMMEDIATE")
        firma = digest(contenido)
        db.execute("INSERT OR IGNORE INTO bitacora VALUES (?, ?, ?, ?)", (tipo, lunes, firma, canonico(contenido)))
        anterior = db.execute("SELECT sha FROM bitacora WHERE tipo=? AND lunes=?", (tipo, lunes)).fetchone()
        if anterior[0] != firma:
            raise ValueError(f"Ya existe {tipo} para {lunes} con otro contenido.")
    return firma


def leer_captura(ruta, lunes):
    if not ruta.is_file():
        raise ValueError("Guarda la captura antes de cargar resultados.")
    with closing(sqlite3.connect(ruta)) as db:
        fila = db.execute("SELECT sha, datos FROM bitacora WHERE tipo='captura' AND lunes=?", (lunes,)).fetchone()
    if fila is None or sha256(fila[1].encode("utf-8")).hexdigest() != fila[0]:
        raise ValueError("Falta la captura de esa semana o su firma no coincide.")
    return json.loads(fila[1])


def conciliar(lote, resultados, observado):
    if observado.date() < datetime.fromisoformat(lote["lunes"]).date() + timedelta(days=7):
        raise ValueError("Espera al lunes siguiente para conciliar los resultados.")
    puntuadas = pd.DataFrame(lote["reservas"])
    if (resultados.id_reserva.duplicated().any() or set(resultados.id_reserva) != set(puntuadas.id_reserva)
            or not resultados.is_canceled.isin(["0", "1"]).all() or not resultados.grupo.isin(GRUPOS).all()):
        raise ValueError("Se necesita un resultado binario y un grupo por cada ID de la captura.")
    unidas = puntuadas.merge(resultados, on="id_reserva", validate="one_to_one")
    unidas["is_canceled"] = unidas.is_canceled.astype(int)
    p = unidas.probabilidad.to_numpy()
    y = unidas.is_canceled.to_numpy()
    detalle = {}
    for nombre in GRUPOS:
        i = unidas.grupo.eq(nombre).to_numpy()
        resumen = metricas(y[i], p[i])
        detalle[nombre] = {**resumen, "muestra_suficiente": resumen["llegadas"] >= 300
                           and resumen["cancelaciones"] >= 30}
    return {"lunes": lote["lunes"], "observado_en": observado.isoformat(),
            "sha256_captura": digest(lote), "sha256_resultados": digest(resultados.sort_values("id_reserva").to_dict("records")),
            "accion": lote["accion"], "semana": metricas(y, p), "origen": detalle}


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--db", type=Path, default=Path("sombra_local/semanas.sqlite"))
    sub = cli.add_subparsers(dest="tipo", required=True)
    captura_cli = sub.add_parser("capturar")
    captura_cli.add_argument("--reservas", required=True, type=Path)
    captura_cli.add_argument("--inventario", required=True, type=Path)
    captura_cli.add_argument("--capturado-en", required=True)
    captura_cli.add_argument("--modelo", type=Path, default=Path("../evidencia/lunes/modelo_sombra.json"))
    cierre = sub.add_parser("conciliar")
    cierre.add_argument("--lunes", required=True)
    cierre.add_argument("--resultados", required=True, type=Path)
    cierre.add_argument("--observado-en", required=True)
    args = cli.parse_args()
    try:
        if args.tipo == "capturar":
            lote = captura(leer_csv(args.reservas, RESERVAS), leer_csv(args.inventario, INVENTARIO),
                           instante(args.capturado_en), json.loads(args.modelo.read_text(encoding="utf-8")))
            firma = guardar(args.db, "captura", lote["lunes"], lote)
            salida = {"lunes": lote["lunes"], "reservas": len(lote["reservas"]),
                      "sha256": firma, "accion": lote["accion"]}
        else:
            lote = leer_captura(args.db, args.lunes)
            salida = conciliar(lote, leer_csv(args.resultados, RESULTADOS), instante(args.observado_en))
            guardar(args.db, "cierre", lote["lunes"], salida)
        print(json.dumps(salida, ensure_ascii=False, indent=2))
    except (KeyError, ValueError, OSError, sqlite3.Error) as error:
        cli.exit(2, f"{error}\n")


if __name__ == "__main__":
    main()
