"""Pruebas sintéticas del contrato. Los datos del fixture no son resultados del hotel."""
from copy import deepcopy
from datetime import date, timedelta
import json
import sys

import numpy as np
import pandas as pd
import pytest

from modelo_lunes import UMBRAL, entradas, metricas
from sombra import captura, conciliar, guardar, instante, leer_captura, leer_csv, main


@pytest.fixture
def solicitud():
    reservas = pd.DataFrame([
        {"id_reserva": "A", "hotel": "City Hotel", "fecha_alta": "2017-07-21",
         "arrival_date": "2017-08-07", "estado": "activa"},
        {"id_reserva": "B", "hotel": "City Hotel", "fecha_alta": "2017-07-21",
         "arrival_date": "2017-08-12", "estado": "activa"},
    ])
    inventario = pd.DataFrame([
        {"hotel": "City Hotel", "fecha": (date(2017, 8, 7) + timedelta(days=d)).isoformat(),
         "habitaciones_libres": "10", "capacidad_reubicacion": "0"} for d in range(7)
    ])
    paquete = {"version": 1, "modelo": {"nombre": "tasa_historica", "tasa": 0.8},
               "informe": {"modo": "sombra", "umbral": UMBRAL}}
    return reservas, inventario, instante("2017-08-07T08:00:00+01:00"), paquete


def test_persistencia_idempotente_y_captura_sin_orden_de_venta(solicitud, tmp_path):
    reservas, inventario, registrado, paquete = solicitud
    lote = captura(reservas, inventario, registrado, paquete)
    base = tmp_path / "prueba.sqlite"
    firma = guardar(base, "captura", lote["lunes"], lote)
    invertido = captura(reservas.iloc[::-1], inventario.iloc[::-1], registrado, paquete)
    assert guardar(base, "captura", lote["lunes"], invertido) == firma
    assert leer_captura(base, lote["lunes"]) == lote
    assert lote["accion"] == "sin_cambio_en_ventas"
    assert all(r["marca_sombra"] for r in lote["reservas"])
    conflictivo = deepcopy(lote)
    conflictivo["inventario"][0]["habitaciones_libres"] = "11"
    with pytest.raises(ValueError, match="Ya existe"):
        guardar(base, "captura", lote["lunes"], conflictivo)
    assert leer_captura(base, lote["lunes"]) == lote


def test_rechaza_altas_posteriores_y_cobertura_parcial(solicitud):
    reservas, inventario, registrado, paquete = solicitud
    with pytest.raises(ValueError, match="siete días"):
        captura(reservas, inventario.iloc[:-1], registrado, paquete)
    reservas.loc[0, "fecha_alta"] = "2017-08-07"
    with pytest.raises(ValueError, match="altas previas"):
        captura(reservas, inventario, registrado, paquete)


def test_csv_rechaza_columnas_de_resultado_en_la_captura(tmp_path):
    ruta = tmp_path / "datos.csv"
    ruta.write_text("id_reserva,is_canceled\nA,1\n", encoding="utf-8")
    with pytest.raises(ValueError, match="columnas"):
        leer_csv(ruta, ["id_reserva"])


def test_el_cierre_exige_madurez_y_la_cohorte_completa(solicitud):
    lote = captura(*solicitud)
    resultados = pd.DataFrame({"id_reserva": ["B", "A"], "is_canceled": ["0", "1"],
                              "grupo": ["Portugal", "desconocido"]})
    with pytest.raises(ValueError, match="lunes siguiente"):
        conciliar(lote, resultados, instante("2017-08-13T23:59:00+01:00"))
    observado = instante("2017-08-14T08:00:00+01:00")
    with pytest.raises(ValueError, match="por cada ID"):
        conciliar(lote, resultados.iloc[:1], observado)
    salida = conciliar(lote, resultados, observado)
    assert salida["semana"]["costo"] == 200
    assert salida["semana"]["costo_regla"] == 100
    assert not salida["origen"]["Portugal"]["muestra_suficiente"]
    assert salida["origen"]["resto"]["tasa_reubicacion"] is None


def test_el_origen_no_cambia_las_entradas_y_empate_prefiere_la_regla(solicitud):
    reservas, _, registrado, _ = solicitud
    datos = reservas.assign(fecha_alta=pd.to_datetime(reservas.fecha_alta),
                            arrival_date=pd.to_datetime(reservas.arrival_date), lunes=pd.Timestamp(registrado.date()))
    np.testing.assert_array_equal(entradas(datos.assign(grupo="Portugal"), True),
                                  entradas(datos.assign(grupo="resto"), True))
    assert metricas(np.array([1, 0]), np.full(2, UMBRAL))["marcas"] == 0


def test_cli_captura_y_cierra_la_misma_semana(solicitud, tmp_path, monkeypatch, capsys):
    reservas, inventario, registrado, modelo = solicitud
    base = tmp_path / "sombra.sqlite"
    captura_csv, inventario_csv, modelo_json, final_csv = [
        tmp_path / nombre for nombre in ("captura.csv", "inventario.csv", "modelo.json", "final.csv")]
    reservas.to_csv(captura_csv, index=False)
    inventario.to_csv(inventario_csv, index=False)
    modelo_json.write_text(json.dumps(modelo), encoding="utf-8")
    pd.DataFrame({"id_reserva": ["A", "B"], "is_canceled": [0, 1],
                  "grupo": ["resto", "Portugal"]}).to_csv(final_csv, index=False)
    prefijo = ["sombra.py", "--db", str(base)]
    monkeypatch.setattr(sys, "argv", prefijo + [
        "capturar", "--reservas", str(captura_csv), "--inventario", str(inventario_csv),
        "--modelo", str(modelo_json), "--capturado-en", registrado.isoformat()])
    main()
    primera = json.loads(capsys.readouterr().out)
    monkeypatch.setattr(sys, "argv", prefijo + [
        "conciliar", "--lunes", primera["lunes"], "--resultados", str(final_csv),
        "--observado-en", "2017-08-14T09:00:00+01:00"])
    main()
    segunda = json.loads(capsys.readouterr().out)
    assert segunda["sha256_captura"] == primera["sha256"]
    assert segunda["semana"]["reservas"] == primera["reservas"]
