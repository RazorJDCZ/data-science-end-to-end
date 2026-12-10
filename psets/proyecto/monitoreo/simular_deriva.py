"""Reproduce la evaluación y los escenarios ECU 911 sin registrar otro modelo."""

import json
import math
from pathlib import Path

import numpy as np
import pandas as pd

from modelado.pipeline_proyecto import RUTA_DATOS, cargar_y_dividir
from monitoreo.deriva import FEATURES, RUTA_REFERENCIA, medir_psi, proporciones
from servicio.registrar_modelo import construir_modelo, costo_subestimacion

RUTA_RESULTADOS = Path(__file__).with_name("resultados_deriva.json")


def metricas(reales, estimadas):
    diferencia = reales.to_numpy() - estimadas
    return {
        "mae": float(np.abs(diferencia).mean()),
        "costo": costo_subestimacion(reales, estimadas),
        "faltantes_medios": float(diferencia.clip(min=0).mean()),
        "fraccion_subestimadas": float((diferencia > 0).mean()),
    }


def ejecutar():
    X_ent, X_prueba, y_ent, y_prueba = cargar_y_dividir()
    fechas = pd.read_csv(RUTA_DATOS, usecols=["fecha"], parse_dates=["fecha"])["fecha"]
    ultima_etiqueta_ent = fechas.loc[X_ent.index].max() + pd.Timedelta(days=3)
    modelo = construir_modelo().fit(X_ent, y_ent)
    pred = pd.Series(modelo.predict(X_prueba), index=X_prueba.index)
    mediana = float(y_ent.median())
    corte_cantones = X_ent.groupby("cod_canton")["n_emergencias"].mean().sort_index()
    alta_carga = corte_cantones.ge(corte_cantones.quantile(0.75))
    cantones_por_dia = int(fechas.loc[X_ent.index].value_counts().mode().iloc[0])
    referencia = {
        "version_modelo": "2",
        "ventana": 7 * cantones_por_dia,
        "features": {},
        "cantones_alta_carga": alta_carga.index[alta_carga].tolist(),
    }
    for nombre in FEATURES:
        valores = X_ent[nombre].dropna()
        cortes = np.unique(valores.quantile(np.arange(1, 10) / 10)).tolist()
        referencia["features"][nombre] = {
            "cortes": cortes,
            "proporciones": proporciones(valores, cortes).tolist(),
        }

    def medir(nombre, entradas, reales):
        return {
            "escenario": nombre,
            "n": len(entradas),
            "psi": medir_psi(entradas, referencia),
            **metricas(reales, pred.loc[entradas.index].to_numpy()),
        }

    # Usamos semanas enteras, posteriores a la última etiqueta de entrenamiento.
    fechas_prueba = fechas.loc[X_prueba.index]
    normales = []
    indices_semanas = []
    entradas_finales = None
    for semana, fechas_semana in fechas_prueba.groupby(fechas_prueba.dt.to_period("W")):
        if semana.start_time <= ultima_etiqueta_ent or len(fechas_semana) != referencia["ventana"]:
            continue
        entradas_finales = X_prueba.loc[fechas_semana.index]
        indices_semanas.extend(entradas_finales.index)
        normales.append(medir(str(semana.start_time.date()), entradas_finales, y_prueba.loc[entradas_finales.index]))
    if len(normales) < 4:
        raise ValueError("Se necesitan al menos cuatro semanas completas después de entrenar.")

    normales_calibracion = normales[:-2]
    max_calibracion = max(max(fila["psi"].values()) for fila in normales_calibracion)
    # Margen del 50 % y redondeo hacia arriba a la centésima.
    referencia["umbral"] = max(0.01, math.ceil(150 * max_calibracion) / 100)

    alta = entradas_finales["cod_canton"].isin(referencia["cantones_alta_carga"])
    # Cambia la mezcla de solicitudes y conserva los pares (X, y) observados.
    entradas_datos = entradas_finales.sample(
        n=len(entradas_finales), replace=True, weights=np.where(alta, 4, 1), random_state=42,
    )
    deriva_datos = medir("Composición: cantones de alta carga ×4",
                        entradas_datos, y_prueba.loc[entradas_datos.index])

    # Mismas entradas y predicciones. Una perturbación futura afecta a las etiquetas.
    reales_conceptual = y_prueba.loc[entradas_finales.index].copy()
    reales_conceptual.loc[alta] = np.rint(reales_conceptual.loc[alta] * 1.5)
    deriva_conceptual = medir("Conceptual: +50 % en conteos futuros de alta carga",
                             entradas_finales, reales_conceptual)
    for fila in [*normales, deriva_datos, deriva_conceptual]:
        fila["alerta"] = max(fila["psi"].values()) > referencia["umbral"]

    def por_grupo(entradas, reales):
        es_alta = entradas["cod_canton"].isin(referencia["cantones_alta_carga"])
        return {
            nombre: {"n": int(grupo.sum()), **metricas(reales.loc[grupo], pred.loc[grupo.index[grupo]].to_numpy())}
            for nombre, grupo in [("alta_carga", es_alta), ("otros", ~es_alta)]
        }

    def evaluar(X, y):
        estimadas = pred.loc[X.index].to_numpy()
        return {
            "n": len(y),
            "inicio_prueba": str(fechas.loc[X.index].min().date()),
            "fin_prueba": str(fechas.loc[X.index].max().date()),
            "mediana_entrenamiento": mediana,
            "bosque": metricas(y, estimadas),
            "linea_base_mediana": metricas(y, mediana),
            "regla_semana_anterior": metricas(y, X["lag_4d"].fillna(mediana).to_numpy()),
            "proporcion_dentro_de_5": float((np.abs(y.to_numpy() - estimadas) <= 5).mean()),
        }

    resultado = {
        "evaluacion_80_20": evaluar(X_prueba, y_prueba),
        "evaluacion_semanas_completas": evaluar(X_prueba.loc[indices_semanas], y_prueba.loc[indices_semanas]),
        "corte_alta_carga": float(corte_cantones.quantile(0.75)),
        "calibracion": normales_calibracion,
        "verificacion_normal": normales[-2:],
        "deriva_datos": deriva_datos,
        "deriva_conceptual": deriva_conceptual,
        "grupos_prueba": por_grupo(X_prueba.loc[indices_semanas], y_prueba.loc[indices_semanas]),
        "grupos_ultima_semana": por_grupo(entradas_finales, y_prueba.loc[entradas_finales.index]),
        "grupos_conceptual": por_grupo(entradas_finales, reales_conceptual),
    }
    for ruta, datos in [(RUTA_REFERENCIA, referencia), (RUTA_RESULTADOS, resultado)]:
        ruta.write_text(json.dumps(datos, ensure_ascii=False, indent=2, allow_nan=False) + "\n", encoding="utf-8")
    print(json.dumps(resultado, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    ejecutar()
