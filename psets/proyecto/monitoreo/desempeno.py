"""Calcula el MAE semanal del servicio por version del modelo."""

import argparse
import json
import os
from pathlib import Path

import pandas as pd


RAIZ_PROYECTO = Path(__file__).resolve().parents[1]
RUTA_REGISTRO = Path(os.environ.get(
    "RUTA_REGISTRO_PREDICCIONES",
    Path(__file__).with_name("predicciones.jsonl"),
))
RUTA_VERDAD = Path(os.environ.get(
    "OBT_CSV",
    RAIZ_PROYECTO.parents[1] / "laboratorios" / "data" / "obt_emergencias_muestra_6_meses.csv",
))


def preparar_verdad(datos):
    """Deja una fila por canton y fecha con el conteo real observado."""
    verdad = datos[["cod_canton", "fecha", "n_emergencias"]].copy()
    verdad["cod_canton"] = verdad["cod_canton"].astype(str).str.zfill(4)
    verdad["fecha_objetivo"] = pd.to_datetime(verdad.pop("fecha"))
    return verdad.rename(columns={"n_emergencias": "emergencias_reales"})


def calcular_desempeno(predicciones, verdad, cantones_alta_carga=None):
    predicciones = predicciones.copy()
    predicciones["cod_canton"] = predicciones["cod_canton"].astype(str).str.zfill(4)
    predicciones["fecha_objetivo"] = pd.to_datetime(predicciones["fecha_objetivo"])
    datos = predicciones.merge(
        preparar_verdad(verdad),
        on=["cod_canton", "fecha_objetivo"],
        how="inner",
        validate="many_to_one",
    )
    datos["error_absoluto"] = (
        datos["emergencias_estimadas"] - datos["emergencias_reales"]
    ).abs()
    datos["semana"] = datos["fecha_objetivo"].dt.to_period("W").dt.start_time.dt.date
    resumen = datos.groupby(["semana", "version_modelo"]).agg(
        predicciones=("id_prediccion", "count"),
        mae=("error_absoluto", "mean"),
    )
    resumen["mae"] = resumen["mae"].round(4)
    if cantones_alta_carga is not None:
        # Un reintento de inferencia no aumenta el denominador de un grupo.
        datos = datos.sort_values("momento").drop_duplicates(
            ["cod_canton", "fecha_objetivo", "version_modelo"], keep="last",
        )
        datos["grupo"] = datos["cod_canton"].isin(cantones_alta_carga).map(
            {True: "alta_carga", False: "otros"},
        )
        datos["faltantes"] = (datos["emergencias_reales"] - datos["emergencias_estimadas"]).clip(lower=0)
        datos["costo"] = datos["error_absoluto"] + datos["faltantes"]
        return datos.groupby(["semana", "version_modelo", "grupo"]).agg(
            predicciones=("id_prediccion", "count"),
            mae=("error_absoluto", "mean"),
            faltantes_medios=("faltantes", "mean"),
            costo=("costo", "mean"),
        ).round(4)
    return resumen


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--por-carga", type=Path, metavar="REFERENCIA_JSON",
                        help="Reporta faltantes y costo por grupo para la versión de la referencia.")
    args = parser.parse_args()
    if not RUTA_REGISTRO.exists():
        raise SystemExit(f"No existe el registro de predicciones: {RUTA_REGISTRO}")
    predicciones = pd.read_json(RUTA_REGISTRO, lines=True)
    verdad = pd.read_csv(
        RUTA_VERDAD,
        usecols=["cod_canton", "fecha", "n_emergencias"],
        dtype={"cod_canton": str},
    )
    cantones_alta_carga = None
    if args.por_carga is not None:
        referencia = json.loads(args.por_carga.read_text(encoding="utf-8"))
        cantones_alta_carga = referencia["cantones_alta_carga"]
        predicciones = predicciones.loc[predicciones["version_modelo"].astype(str).eq(referencia["version_modelo"])]
    print(calcular_desempeno(predicciones, verdad, cantones_alta_carga).to_string())
