"""Etapa 2: entrena la linea base y el bosque aleatorio con el periodo de
entrenamiento, elige el umbral de cada uno por costo en validacion y
registra las dos corridas en MLflow.

    python entrenar.py

Cada vez que lo corres agrega dos corridas al experimento, con el mismo
parametro "ejecucion": registrar.py elige solo entre las de la ultima.
"""

import argparse
from datetime import datetime
from importlib.metadata import version
import logging

import mlflow
import mlflow.sklearn
import numpy as np
from mlflow.models import infer_signature
from sklearn.ensemble import RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import average_precision_score, brier_score_loss, precision_score, recall_score
from sklearn.pipeline import Pipeline

from hotel import (CATEGORICAS, CATEGORICAS_LUNES, NUMERICAS, NUMERICAS_LUNES, OBJETIVO, UMBRALES, X,
                   costo, leer, preparacion, vigente_al_lunes)

logging.getLogger("mlflow").setLevel(logging.ERROR)

EXPERIMENTO = "cancelaciones-hotel"
EXPERIMENTO_ACTIVAS = "cancelaciones-hotel-activas"
MODELOS = {
    "linea-base": LogisticRegression(max_iter=1000),
    "bosque": RandomForestClassifier(n_estimators=100, min_samples_leaf=5, random_state=42),
}


def mejor_umbral(y, probabilidad):
    """Elige el menor costo de validación. En empate, sobrevende menos."""
    opciones = ((umbral, costo(y, probabilidad, umbral)) for umbral in UMBRALES)
    return min(opciones, key=lambda opcion: (opcion[1], -opcion[0]))


def entrenar(diagnostico_habitacion=False, solo_activas=False):
    categoricas = [*CATEGORICAS, "assigned_room_type"] if diagnostico_habitacion else CATEGORICAS
    numericas = NUMERICAS
    experimento = f"{EXPERIMENTO}-diagnostico" if diagnostico_habitacion else EXPERIMENTO
    entrenamiento = leer("entrenamiento")
    validacion = leer("validacion")
    if solo_activas:
        experimento = EXPERIMENTO_ACTIVAS
        entrenamiento = entrenamiento.loc[vigente_al_lunes(entrenamiento)]
        validacion = validacion.loc[vigente_al_lunes(validacion)]
        numericas, categoricas = NUMERICAS_LUNES, CATEGORICAS_LUNES
    y_validacion = validacion[OBJETIVO]
    sin_modelo = costo(y_validacion, np.zeros(len(validacion)), 0.5)
    ejecucion = datetime.now().strftime("%Y-%m-%d %H:%M:%S.%f")
    x_entrenamiento = X(entrenamiento, categoricas, numericas)
    x_validacion = X(validacion, categoricas, numericas)
    dependencias = [f"{paquete}=={version(paquete)}" for paquete in
                    ("mlflow", "scikit-learn", "numpy", "pandas", "scipy", "cloudpickle")]

    mlflow.set_experiment(experimento)
    print(f"Entrenamiento: {len(entrenamiento)} reservas. Validacion: {len(validacion)} reservas.")
    for nombre, estimador in MODELOS.items():
        modelo = Pipeline([("preparar", preparacion(categoricas, numericas)), ("modelo", estimador)])
        modelo.fit(x_entrenamiento, entrenamiento[OBJETIVO])
        probabilidades = modelo.predict_proba(x_validacion)
        probabilidad = probabilidades[:, 1]
        umbral, costo_validacion = mejor_umbral(y_validacion, probabilidad)
        marcadas = probabilidad >= umbral
        metricas = {
            "costo_validacion": costo_validacion,
            "recall": float(recall_score(y_validacion, marcadas, zero_division=0)),
            "precision": float(precision_score(y_validacion, marcadas, zero_division=0)),
            "pr_auc": float(average_precision_score(y_validacion, probabilidad)),
            "brier": float(brier_score_loss(y_validacion, probabilidad)),
            "costo_sin_modelo": sin_modelo,
            "reubicaciones": int(((y_validacion == 0) & marcadas).sum()),
            "habitaciones_vacias": int(((y_validacion == 1) & ~marcadas).sum()),
        }

        with mlflow.start_run(run_name=nombre) as corrida:
            mlflow.log_params({
                "modelo": nombre,
                "umbral": umbral,
                "ejecucion": ejecucion,
                "columnas": ", ".join(numericas + categoricas),
            })
            mlflow.log_metrics(metricas)
            mlflow.sklearn.log_model(
                modelo, artifact_path="modelo", pyfunc_predict_fn="predict_proba",
                signature=infer_signature(x_validacion.head(32), probabilidades[:32]),
                pip_requirements=dependencias,
            )

        print(f"{nombre:>11}: umbral {umbral}, costo {costo_validacion} euros, "
              f"recall {metricas['recall']:.4f}, precision {metricas['precision']:.4f}, "
              f"PR-AUC {metricas['pr_auc']:.4f}, Brier {metricas['brier']:.4f}. Run: {corrida.info.run_id}")

    print(f"{'sin modelo':>11}: {sin_modelo} euros (no se sobrevende ninguna habitacion)")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    diagnosticos = parser.add_mutually_exclusive_group()
    diagnosticos.add_argument("--diagnostico-habitacion", action="store_true",
                              help="Prueba la habitación asignada en un experimento separado de producción.")
    diagnosticos.add_argument("--solo-activas", action="store_true",
                              help="Compara modelos en un experimento de reservas vigentes el lunes.")
    args = parser.parse_args()
    entrenar(args.diagnostico_habitacion, args.solo_activas)
