"""El monitor de deriva de datos del servicio.

Guarda los ultimos `ventana` viajes que recibio el servicio y compara la
distribucion de distancia_km y de zona_origen con la de entrenamiento
(referencia_deriva.json), con el PSI del notebook del Ejercicio 1.

Despues de resolver, corre python comprobar.py hasta que los cinco pasos
digan OK, y despues python simular_semanas.py.
"""

from collections import Counter

import numpy as np

MINIMO = 0.0001


def proporciones_numericas(valores, cortes):
    """Proporcion de los valores en cada casilla. `cortes` son los limites
    interiores: con 9 cortes hay 10 casillas, la primera hasta el primer
    corte y la ultima desde el ultimo, abiertas. Los None no cuentan."""
    conocidos = [valor for valor in valores if valor is not None]
    conteos, _ = np.histogram(conocidos, bins=[-np.inf, *cortes, np.inf])
    return conteos / len(conocidos) if conocidos else np.zeros(len(conteos))


def proporciones_categoricas(valores, categorias):
    """Proporcion de los valores en cada categoria, en el orden de
    `categorias`. Un valor que no esta en `categorias` no cuenta en ninguna
    casilla, pero si en el total."""
    conteos = Counter(valores)
    return (np.array([conteos[categoria] for categoria in categorias]) / len(valores)
            if len(valores) else np.zeros(len(categorias)))


def psi(referencia, actual):
    """El PSI entre dos listas de proporciones, con MINIMO en las casillas
    vacias, como en el notebook."""
    referencia = np.maximum(referencia, MINIMO)
    actual = np.maximum(actual, MINIMO)
    return float(np.sum((actual - referencia) * np.log(actual / referencia)))


class MonitorDeDeriva:
    def __init__(self, referencia, ventana=300, umbral=0.15):
        self.referencia = referencia
        self.ventana = ventana
        self.umbral = umbral
        self.distancias = []
        self.zonas = []

    def registrar(self, viaje):
        """Agrega un viaje (un diccionario con distancia_km y zona_origen) y
        deja solo los ultimos `ventana`."""
        self.distancias.append(viaje["distancia_km"])
        self.zonas.append(viaje["zona_origen"])
        if len(self.zonas) > self.ventana:
            self.distancias.pop(0)
            self.zonas.pop(0)

    def estado(self):
        """Un diccionario con "viajes_en_ventana", "psi" (un diccionario con
        el PSI de distancia_km y de zona_origen, redondeado a 4 decimales) y
        "alerta": True solo si la ventana esta llena y alguno de los dos PSI
        es mayor que el umbral. Con la ventana vacia, "psi" es un diccionario
        vacio."""
        cantidad = len(self.zonas)
        if not cantidad:
            return {"viajes_en_ventana": 0, "psi": {}, "alerta": False}

        distancia = self.referencia["distancia_km"]
        zona = self.referencia["zona_origen"]
        valores = {
            "distancia_km": psi(distancia["proporciones"], proporciones_numericas(self.distancias, distancia["cortes"])),
            "zona_origen": psi(zona["proporciones"], proporciones_categoricas(self.zonas, zona["categorias"])),
        }
        return {
            "viajes_en_ventana": cantidad,
            "psi": {nombre: round(valor, 4) for nombre, valor in valores.items()},
            "alerta": cantidad == self.ventana and max(valores.values()) > self.umbral,
        }
