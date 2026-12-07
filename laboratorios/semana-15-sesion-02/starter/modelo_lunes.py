"""Compara probabilidades sobre reservas vigentes. Conserva el alias del curso."""
import argparse
from hashlib import file_digest
import json
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.optimize import brentq
from scipy.special import expit
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import average_precision_score, brier_score_loss

from hotel import COSTO_HABITACION_VACIA, COSTO_REUBICACION, OBJETIVO, costo, leer, lunes_de_llegada, vigente_al_lunes

HOTELES = ("City Hotel", "Resort Hotel")
GRUPOS = ("Portugal", "resto", "desconocido")
UMBRAL = COSTO_REUBICACION / (COSTO_REUBICACION + COSTO_HABITACION_VACIA)


def entradas(reservas, ampliado):
    plazo = (reservas.arrival_date - reservas.lunes).dt.days
    edad = (reservas.lunes - reservas.fecha_alta).dt.days
    fase = (reservas.arrival_date.dt.month - 1) * (2 * np.pi / 12)
    comunes = [np.sin(fase), np.cos(fase), reservas.hotel.eq(HOTELES[1])]
    tiempo = [np.log1p(edad), plazo, plazo.eq(0)] if ampliado else [np.log1p(edad + plazo)]
    return np.column_stack(tiempo + comunes).astype(float)


def log_odds(modelo, reservas):
    x = entradas(reservas, modelo["ampliado"])
    return ((x - modelo["media"]) / modelo["escala"]) @ modelo["coeficientes"] + modelo["intercepto"]


def puntajes(modelo, reservas):
    if "tasa" in modelo:
        return np.full(len(reservas), modelo["tasa"])
    return expit(log_odds(modelo, reservas))


def ajustar(nombre, datos, ampliado):
    x = entradas(datos, ampliado)
    media, escala = x.mean(axis=0), x.std(axis=0)
    escala[escala == 0] = 1
    modelo = LogisticRegression(C=0.2, max_iter=300).fit((x - media) / escala, datos[OBJETIVO])
    return {"nombre": nombre, "ampliado": ampliado, "media": media.tolist(), "escala": escala.tolist(),
            "coeficientes": modelo.coef_[0].tolist(), "intercepto": float(modelo.intercept_[0])}


def recalibrar(modelo, calibracion):
    tasa = calibracion[OBJETIVO].mean()
    if not 0 < tasa < 1:
        raise ValueError("La calibración necesita cancelaciones y llegadas.")
    logits = log_odds(modelo, calibracion)
    # Solo cambia el intercepto. Los puntajes conservan su orden.
    delta = brentq(lambda d: expit(logits + d).mean() - tasa, -50, 50)
    return {**modelo, "nombre": modelo["nombre"] + "_calibrada",
            "intercepto": modelo["intercepto"] + delta}


def metricas_economicas(y, marcar):
    llegadas = int((y == 0).sum())
    fp = int((marcar & (y == 0)).sum())
    return {"reservas": len(y), "cancelaciones": int(y.sum()), "llegadas": llegadas,
            "marcas": int(marcar.sum()), "reubicaciones": fp,
            "tasa_reubicacion": fp / llegadas if llegadas else None,
            "costo": costo(y, marcar, 0.5), "costo_regla": int(y.sum()) * COSTO_HABITACION_VACIA}


def metricas(y, p, umbral=UMBRAL):
    return {**metricas_economicas(y, p > umbral),
            "prevalencia": float(y.mean()) if len(y) else None,
            "probabilidad_media": float(p.mean()) if len(y) else None,
            "brier": float(brier_score_loss(y, p)) if len(y) else None,
            "pr_auc": float(average_precision_score(y, p)) if y.sum() else None}


def intervalo_por_semana(y, p, lunes):
    ahorro = np.where(p > UMBRAL, y * COSTO_HABITACION_VACIA - (1 - y) * COSTO_REUBICACION, 0)
    semanas = pd.Series(ahorro).groupby(lunes.to_numpy()).sum().to_numpy()
    if len(semanas) < 2:
        return None
    replicas = np.random.default_rng(42).choice(semanas, size=(3000, len(semanas)), replace=True).mean(axis=1)
    return np.quantile(replicas, [0.025, 0.975]).tolist()


def intervalo_brier(y, anterior, nuevo, lunes):
    mejora = (y - anterior) ** 2 - (y - nuevo) ** 2
    semanas = pd.Series(mejora).groupby(lunes.to_numpy()).agg(["sum", "size"]).to_numpy()
    if len(semanas) < 2:
        return None
    i = np.random.default_rng(42).integers(len(semanas), size=(3000, len(semanas)))
    muestras = semanas[i].sum(axis=1)
    return np.quantile(muestras[:, 0] / muestras[:, 1], [0.025, 0.975]).tolist()


def particiones():
    datos = pd.concat([leer(p) for p in ("entrenamiento", "validacion", "produccion")], ignore_index=True)
    inicio, fin = datos.arrival_date.min(), datos.arrival_date.max()
    datos = datos.loc[vigente_al_lunes(datos)].copy()
    datos["lunes"] = lunes_de_llegada(datos)
    datos["fecha_alta"] = datos.arrival_date - pd.to_timedelta(datos.lead_time, unit="D")
    datos["grupo"] = np.select([datos.country.eq("PRT"), datos.country.eq("desconocido")],
                               ["Portugal", "desconocido"], default="resto")
    domingo = datos.lunes + pd.Timedelta(days=6)
    completa = (datos.lunes >= inicio) & (domingo <= fin)
    corte_1, corte_cal, corte_2 = map(pd.Timestamp, ("2017-01-01", "2017-03-06", "2017-05-01"))
    cerradas = datos[OBJETIVO].eq(0)
    train = datos.loc[completa & (domingo < corte_1) & (cerradas | datos.reservation_status_date.lt(corte_1))]
    cal = datos.loc[completa & (datos.lunes >= corte_1) & (domingo < corte_cal)
                    & (cerradas | datos.reservation_status_date.lt(corte_cal))]
    val = datos.loc[completa & (datos.lunes >= corte_cal) & (domingo < corte_2)
                    & (cerradas | datos.reservation_status_date.lt(corte_2))]
    test = datos.loc[completa & (datos.lunes >= corte_2)]
    return train, cal, val, test


def ranking(datos, p):
    """Marca el 5 % con mayor puntaje por hotel y semana, solo para auditoría."""
    orden = datos[["hotel", "lunes", "id_reserva"]].assign(score=p)
    orden["desempate"] = pd.util.hash_pandas_object(orden[["lunes", "id_reserva"]], index=False)
    orden = orden.sort_values(["score", "desempate"], ascending=[False, True])
    lote = orden.groupby(["hotel", "lunes"])
    arriba = lote.cumcount() < np.floor(lote["score"].transform("size") * 0.05)
    return datos.index.isin(orden.index[arriba])


def subgrupos(datos, p, arriba, sin_orden):
    y = datos[OBJETIVO].to_numpy()
    resultados = []
    for columna, valores in (("grupo", GRUPOS), ("hotel", HOTELES)):
        for valor in valores:
            i = datos[columna].eq(valor).to_numpy()
            m = metricas(y[i], p[i])
            tope = metricas_economicas(y[i], arriba[i])
            referencia = metricas_economicas(y[i], sin_orden[i])
            resultados.append({"dimension": columna, "grupo": valor, **m,
                               "muestra_suficiente": m["llegadas"] >= 300 and m["cancelaciones"] >= 30,
                               "marcas_top_5_pct": tope["marcas"],
                               "reubicaciones_top_5_pct": tope["reubicaciones"],
                               "tasa_reubicacion_top_5_pct": tope["tasa_reubicacion"],
                               "tasa_reubicacion_cupo_sin_score": referencia["tasa_reubicacion"]})
    return resultados


def evaluar(destino):
    train, cal, val, test = particiones()
    y_val, y_test = val[OBJETIVO].to_numpy(), test[OBJETIVO].to_numpy()
    log_plazo = ajustar("logistica_plazo", train, False)
    log_lunes = ajustar("logistica_al_lunes", train, True)
    modelos = [{"nombre": "tasa_historica", "tasa": float(train[OBJETIVO].mean())},
               {"nombre": "tasa_reciente", "tasa": float(cal[OBJETIVO].mean())},
               log_plazo, log_lunes, recalibrar(log_plazo, cal), recalibrar(log_lunes, cal)]
    tabla = [{"modelo": m["nombre"], **metricas(y_val, puntajes(m, val))} for m in modelos]
    elegido = modelos[min(range(len(tabla)), key=lambda i: tabla[i]["brier"])]
    p = puntajes(elegido, test)
    p_historica, p_reciente = (puntajes(modelo, test) for modelo in modelos[:2])
    con_cupo, cupo_sin_score = ranking(test, p), ranking(test, p_historica)
    resultado = metricas(y_test, p)
    intervalo = intervalo_por_semana(y_test, p, test.lunes)
    with Path("reservas_hotel.parquet").open("rb") as entrada:
        sha = file_digest(entrada, "sha256").hexdigest()
    informe = {"origen": "replay_historico", "sha256_parquet": sha, "modo": "sombra", "umbral": UMBRAL,
               "particiones": {k: {"reservas": len(df), "semanas": df.lunes.nunique(),
                                   "primera_semana": str(df.lunes.min().date()),
                                   "ultima_semana": str(df.lunes.max().date())}
                               for k, df in (("train", train), ("calibracion", cal), ("validacion", val), ("test", test))},
               "seleccion": elegido["nombre"], "ganador_en_prueba": resultado,
               "constante_en_prueba": metricas(y_test, p_historica),
               "tasa_reciente_en_prueba": metricas(y_test, p_reciente),
               "intervalo_mejora_brier_vs_tasa_reciente": intervalo_brier(y_test, p_reciente, p, test.lunes),
               "maximo_score_prueba": float(p.max()),
               "intervalo_ahorro_semanal_eur": intervalo,
               "decision": ("mantener_no_sobrevender" if intervalo is None or intervalo[0] <= 0
                            else "revisar_en_sombra"),
               "cupo_diagnostico_con_score": metricas_economicas(y_test, con_cupo),
               "cupo_diagnostico_sin_score": metricas_economicas(y_test, cupo_sin_score)}
    destino.mkdir(parents=True, exist_ok=True)
    (destino / "modelo_sombra.json").write_text(
        json.dumps({"version": 1, "modelo": elegido, "informe": informe}, indent=2) + "\n", encoding="utf-8")
    pd.DataFrame(tabla).to_csv(destino / "validacion_lunes.csv", index=False)
    pd.DataFrame(subgrupos(test, p, con_cupo, cupo_sin_score)).to_csv(destino / "subgrupos_lunes.csv", index=False)
    return informe


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--salida", type=Path, default=Path("../evidencia/lunes"))
    print(json.dumps(evaluar(cli.parse_args().salida), indent=2, ensure_ascii=False))
