"""PSI de los conteos de entrada del pronóstico diario por cantón."""

import json
from collections import OrderedDict
from pathlib import Path
from threading import Lock

import numpy as np

RUTA_REFERENCIA = Path(__file__).with_name("referencia_deriva.json")
FEATURES = ("n_emergencias", "media_prev_7d")
MINIMO = 0.0001


def proporciones(valores, cortes):
    conteos, _ = np.histogram(valores, bins=[-np.inf, *cortes, np.inf])
    return conteos / conteos.sum()


def psi(referencia, actual):
    referencia = np.maximum(referencia, MINIMO)
    actual = np.maximum(actual, MINIMO)
    return float(np.sum((actual - referencia) * np.log(actual / referencia)))


def medir_psi(datos, referencia):
    return {
        nombre: psi(ficha["proporciones"], proporciones(datos[nombre], ficha["cortes"]))
        for nombre, ficha in referencia["features"].items()
    }


class MonitorDeDeriva:
    """Ventana por proceso, con una entrada por par cantón y fecha."""

    def __init__(self, referencia):
        self.referencia = referencia
        self.ventana = referencia["ventana"]
        self.umbral = referencia["umbral"]
        self.entradas = OrderedDict()
        self.lock = Lock()

    @classmethod
    def cargar(cls, ruta, version):
        if not ruta.is_file():
            return None
        referencia = json.loads(ruta.read_text(encoding="utf-8"))
        return cls(referencia) if referencia["version_modelo"] == version else None

    def registrar(self, entrada):
        clave = (entrada["cod_canton"], entrada["fecha"])
        valores = {nombre: entrada[nombre] for nombre in self.referencia["features"]}
        with self.lock:
            self.entradas[clave] = valores
            if len(self.entradas) > self.ventana:
                self.entradas.popitem(last=False)

    def estado(self):
        with self.lock:
            entradas = list(self.entradas.values())
        psi_actual = medir_psi({
            nombre: [fila[nombre] for fila in entradas]
            for nombre in self.referencia["features"]
        }, self.referencia) if entradas else {}
        completa = len(entradas) == self.ventana
        return {
            "estado": "listo" if completa else "ventana_incompleta",
            "predicciones_en_ventana": len(entradas),
            "ventana": self.ventana,
            "umbral": self.umbral,
            "psi": {nombre: round(valor, 4) for nombre, valor in psi_actual.items()},
            "alerta": completa and max(psi_actual.values()) > self.umbral,
        }
