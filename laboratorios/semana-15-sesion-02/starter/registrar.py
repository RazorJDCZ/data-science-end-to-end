"""Etapa 3: registra el modelo de la corrida mas barata de la ultima
ejecucion de entrenar.py y le pone el alias produccion.

    python registrar.py

El umbral elegido en validacion viaja con la version, como etiqueta: quien
use el modelo no tiene que adivinarlo.
"""

import logging

import mlflow
from mlflow import MlflowClient

logging.getLogger("mlflow").setLevel(logging.ERROR)

EXPERIMENTO = "cancelaciones-hotel"
NOMBRE = "cancelaciones-hotel"
ALIAS = "produccion"

def main():
    experimento = mlflow.get_experiment_by_name(EXPERIMENTO)
    if experimento is None:
        raise SystemExit("Primero ejecuta entrenar.py.")
    corridas = mlflow.search_runs(experiment_ids=[experimento.experiment_id])
    if "params.ejecucion" not in corridas:
        raise SystemExit("No hay una ejecución de entrenamiento registrada.")

    ultima = corridas["params.ejecucion"].max()
    corridas = corridas[corridas["params.ejecucion"] == ultima]
    if (len(corridas) != 2 or not corridas["status"].eq("FINISHED").all()
            or "metrics.costo_validacion" not in corridas or corridas["metrics.costo_validacion"].isna().any()):
        raise SystemExit("La última ejecución debe tener los dos modelos completos, con sus métricas.")
    columnas_prohibidas = r"\b(?:reservation_status|reservation_status_date|assigned_room_type)\b"
    if corridas["params.columnas"].str.contains(columnas_prohibidas, na=True).any():
        raise SystemExit("La última ejecución usó datos no verificados al lunes. Revisa las columnas y vuelve a entrenar.")

    corridas = corridas.sort_values("metrics.costo_validacion", kind="stable")
    ganadora = corridas.iloc[0]
    print(f"Ejecucion {ultima}:")
    print(corridas[["tags.mlflow.runName", "metrics.costo_validacion", "params.umbral", "run_id"]].to_string(index=False))

    cliente = MlflowClient()
    version = mlflow.register_model(f"runs:/{ganadora['run_id']}/modelo", NOMBRE)
    cliente.set_model_version_tag(NOMBRE, version.version, "umbral", ganadora["params.umbral"])
    cliente.set_registered_model_alias(NOMBRE, ALIAS, version.version)

    print(f"Version {version.version} de {NOMBRE}: {ganadora['tags.mlflow.runName']}, umbral {ganadora['params.umbral']}")
    print(f"Alias de {NOMBRE}: {cliente.get_registered_model(NOMBRE).aliases}")


if __name__ == "__main__":
    main()
