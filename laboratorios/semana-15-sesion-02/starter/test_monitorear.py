"""Regresiones de costo y cobertura del monitoreo, sin warehouse ni MLflow."""
import pandas as pd
import pytest

from hotel import vigente_al_lunes
from monitorear import resumen_mensual, reubicados_por_grupo


def test_costo_usa_la_decision_emitida_aunque_se_redondee_el_score():
    puntuadas = pd.DataFrame({
        "mes": ["2017-07", "2017-07"],
        "lead_time": [12, 12],
        "is_canceled": [0, 1],
        "probabilidad": [0.7, 0.7],
        "sobrevender": [False, True],
    })
    resumen = resumen_mensual(puntuadas, 0.7, [], [1.0]).iloc[0]
    assert resumen["costo_modelo"] == 0
    assert resumen["costo_sin_modelo"] == 100
    assert resumen["recall"] == 1.0


def test_mes_sin_llegadas_para_un_grupo_conserva_denominadores():
    puntuadas = pd.DataFrame({
        "mes": ["2017-07", "2017-07", "2017-08"],
        "grupo": ["Portugal", "resto", "resto"],
        "is_canceled": [0, 1, 1],
        "sobrevender": [True, True, True],
    })
    julio, agosto = reubicados_por_grupo(puntuadas).to_dict("records")
    assert julio["reservas_Portugal"] == 1 and julio["tasa_Portugal"] == pytest.approx(1)
    assert julio["reservas_resto"] == 0 and pd.isna(julio["tasa_resto"])
    assert agosto["reservas_Portugal"] == agosto["reservas_resto"] == 0
    assert not julio["revisar"] and not agosto["revisar"]


def test_cohorte_del_lunes_excluye_altas_y_cancelaciones_ya_conocidas():
    reservas = pd.DataFrame({
        "arrival_date": pd.to_datetime(["2017-08-09"] * 4),
        "lead_time": [7, 7, 1, 2],
        "is_canceled": [1, 1, 0, 0],
        "reservation_status": ["Canceled", "Canceled", "Check-Out", "Check-Out"],
        "reservation_status_date": pd.to_datetime(["2017-08-06", "2017-08-08", "2017-08-10", "2017-08-10"]),
    })
    assert vigente_al_lunes(reservas).tolist() == [False, True, False, False]
