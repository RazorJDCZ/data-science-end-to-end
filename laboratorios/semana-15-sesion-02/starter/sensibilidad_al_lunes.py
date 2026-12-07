"""Diagnóstico retrospectivo de reservas vigentes al inicio de la semana."""
import mlflow.sklearn
from mlflow import MlflowClient
import numpy as np

from entrenar import EXPERIMENTO_ACTIVAS
from hotel import (CATEGORICAS_LUNES, NUMERICAS_LUNES, OBJETIVO, X, cancelada_antes_del_lunes, costo, leer,
                   vigente_al_lunes)
from puntuar_semana import cargar_produccion, puntuar


def comparar(titulo, datos, marcadas):
    print(titulo)
    print("Mes        reservas   costo_modelo   costo_regla   ahorro")
    modelo = regla = 0
    for mes, grupo in datos.groupby(datos.arrival_date.dt.strftime("%Y-%m")):
        y = grupo[OBJETIVO]
        con_modelo = costo(y, marcadas.loc[grupo.index], 0.5)
        sin_modelo = costo(y, np.zeros(len(y)), 0.5)
        print(f"{mes}  {len(y):10d}  {con_modelo:13d}  {sin_modelo:12d}  {sin_modelo-con_modelo:7d}")
        modelo += con_modelo
        regla += sin_modelo
    print(f"Total: {modelo} frente a {regla} euros, diferencia a favor {regla-modelo}.")


def main():
    cliente = MlflowClient()
    prod = leer("produccion")
    antes_del_lunes = cancelada_antes_del_lunes(prod)
    version, umbral, original = cargar_produccion(cliente)
    marcadas = puntuar(original, prod, umbral, version.version)["sobrevender"]

    semana = prod.arrival_date.between("2017-08-07", "2017-08-13")
    print(f"Semana de ejemplo: {int((semana & antes_del_lunes).sum())} cancelaciones anteriores al lunes; "
          f"{int((semana & antes_del_lunes & marcadas).sum())} de las {int((semana & marcadas).sum())} marcadas.")
    comparar(f"Versión {version.version} del laboratorio, tras excluir solo las cancelaciones previas.",
             prod.loc[~antes_del_lunes], marcadas)
    activas = prod.loc[vigente_al_lunes(prod)]
    comparar("Misma versión, solo reservas ingresadas antes del lunes y aún vigentes.",
             activas, marcadas)

    experimento = cliente.get_experiment_by_name(EXPERIMENTO_ACTIVAS)
    if experimento is None:
        raise SystemExit("Ejecuta antes entrenar.py --solo-activas para repetir la comparación alternativa.")
    corridas = cliente.search_runs([experimento.experiment_id], max_results=20)
    ultima = max(r.data.params["ejecucion"] for r in corridas)
    candidatas = [r for r in corridas if r.data.params["ejecucion"] == ultima]
    if len(candidatas) != 2 or any(r.info.status != "FINISHED" for r in candidatas):
        raise SystemExit("La última ejecución sobre reservas vigentes no está completa.")
    ganadora = min(candidatas, key=lambda r: (r.data.metrics["costo_validacion"], -r.data.metrics["pr_auc"]))
    umbral = float(ganadora.data.params["umbral"])
    modelo = mlflow.sklearn.load_model(f"runs:/{ganadora.info.run_id}/modelo")
    print(f"Validación de reservas vigentes: {ganadora.data.params['modelo']}, umbral {umbral}, "
          f"costo {ganadora.data.metrics['costo_validacion']:.0f} vs "
          f"{ganadora.data.metrics['costo_sin_modelo']:.0f} euros. Run: {ganadora.info.run_id}")
    score = modelo.predict_proba(X(activas, CATEGORICAS_LUNES, NUMERICAS_LUNES))[:, 1]
    activas = activas.assign(sobrevender=score >= umbral)
    comparar("Modelo entrenado y validado solo con reservas vigentes. Evaluación diagnóstica.",
             activas, activas["sobrevender"])


if __name__ == "__main__":
    main()
