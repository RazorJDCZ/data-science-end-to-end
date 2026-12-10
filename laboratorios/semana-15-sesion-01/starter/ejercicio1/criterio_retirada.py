"""Ejercicio 1: el criterio de retirada del modelo de la tarifa, en codigo.

tarifas_noviembre.csv tiene los 1156 viajes de noviembre del monitoreo de
la Semana 13: la tarifa que estimo la version 1 del modelo, la que se
cobro, la zona de origen y si el viaje tenia tarifa fija. Este script
aplica, semana por semana, un criterio escrito antes de que pasara nada:
cuando se reentrena el modelo (ajustar), cuando se apaga (retirar) y que
grupos de pasajeros hay que revisar aunque el total se vea bien.

    python criterio_retirada.py
"""

import numpy as np
import pandas as pd

MAE_PRUEBA = 1.17

# El criterio. Cada numero es una decision, y queda escrito antes de mirar
# noviembre.
UMBRAL_AJUSTE = 1.5 * MAE_PRUEBA   # MAE semanal sobre el cual se reentrena
UMBRAL_DANO = 0.25                 # fraccion de pasajeros que paga mas de 20% sobre lo estimado
SEMANAS_SEGUIDAS = 2               # semanas seguidas sobre UMBRAL_DANO para apagar el modelo
INICIO_CAMBIO = "2026-11-16"       # los grupos se revisan con las semanas anteriores
MINIMO_GRUPO = 30                  # viajes minimos para juzgar una zona
VECES_GRUPO = 2                    # una zona se revisa si su dano es mas del doble del total


def leer_viajes(ruta):
    """Los viajes con su semana, su error y si el pasajero pago mas de 20%
    sobre lo estimado. Dado."""
    viajes = pd.read_csv(ruta)
    viajes["semana"] = pd.to_datetime(viajes["fecha_hora_inicio"]).dt.to_period("W").dt.start_time.dt.strftime("%Y-%m-%d")
    viajes["error"] = (viajes["tarifa_cobrada"] - viajes["tarifa_estimada"]).abs()
    # Comparar centavos evita clasificar por redondeo un aumento exacto del 20 %.
    cobrada = (viajes["tarifa_cobrada"] * 100).round().astype(int)
    estimada = (viajes["tarifa_estimada"] * 100).round().astype(int)
    viajes["pagan_20_mas"] = 5 * cobrada > 6 * estimada
    return viajes


def resumen_semanal(viajes):
    """Por semana: "viajes", "mae" y "pagan_20_mas" (la fraccion). Dado."""
    return viajes.groupby("semana").agg(
        viajes=("error", "size"),
        mae=("error", "mean"),
        pagan_20_mas=("pagan_20_mas", "mean"),
    )


def con_ajuste(resumen):
    """Agrega a una copia la columna booleana "ajustar"."""
    resumen = resumen.copy()
    resumen["ajustar"] = resumen["mae"].gt(UMBRAL_AJUSTE)
    return resumen


def con_retiro(resumen):
    """Agrega a una copia la columna booleana "retirar"."""
    resumen = resumen.copy()
    dano = resumen["pagan_20_mas"].rolling(SEMANAS_SEGUIDAS).min()
    consecutivas = pd.to_datetime(resumen.index).to_series(index=resumen.index).diff().eq(pd.Timedelta(weeks=1))
    periodo_completo = consecutivas.rolling(SEMANAS_SEGUIDAS - 1).sum().eq(SEMANAS_SEGUIDAS - 1)
    resumen["retirar"] = dano.ge(UMBRAL_DANO) & periodo_completo
    return resumen


def zonas_a_revisar(viajes):
    """Las zonas de origen donde, antes del cambio, la fraccion de pasajeros
    que paga mas de 20% sobre lo estimado fue mas de VECES_GRUPO veces la del
    total, con al menos MINIMO_GRUPO viajes. Un DataFrame con "viajes" y
    "pagan_20_mas" por zona."""
    antes = viajes[viajes["semana"] < INICIO_CAMBIO]
    total = antes["pagan_20_mas"].mean()
    por_zona = antes.groupby("zona_origen").agg(
        viajes=("error", "size"),
        pagan_20_mas=("pagan_20_mas", "mean"),
    )
    print(f"Antes del {INICIO_CAMBIO}, pagan mas de 20% sobre lo estimado: {total:.3f} del total")
    revisar = por_zona["viajes"].ge(MINIMO_GRUPO) & por_zona["pagan_20_mas"].gt(VECES_GRUPO * total)
    return por_zona.loc[revisar]


def con_decision(resumen):
    """Agrega a una copia la columna "decision": "retirar", "ajustar" o
    "mantener"."""
    resumen = resumen.copy()
    resumen["decision"] = np.where(resumen["retirar"], "retirar",
                                   np.where(resumen["ajustar"], "ajustar", "mantener"))
    return resumen


if __name__ == "__main__":
    viajes = leer_viajes("tarifas_noviembre.csv")
    resumen = con_decision(con_retiro(con_ajuste(resumen_semanal(viajes))))
    print(resumen.round(3).to_string())
    print()
    print(zonas_a_revisar(viajes).round(3).to_string())
