import os
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

DIRECTORIO = Path(__file__).resolve().parent
FIGURAS = DIRECTORIO / "figuras"
FIGURAS.mkdir(exist_ok=True)

# Muestra compartida de los seis meses completos mas recientes de la OBT.
RUTA_PREDETERMINADA = (
    DIRECTORIO.parents[1] / "data" / "obt_emergencias_muestra_6_meses.csv"
)
RUTA_DATOS = Path(os.environ.get("OBT_CSV", RUTA_PREDETERMINADA))
if not RUTA_DATOS.exists():
    raise FileNotFoundError(
        f"No se encontro {RUTA_DATOS}. Ejecuta crear_muestra_ecu911_6_meses.py."
    )

# Los codigos DPA se leen como texto para no perder el cero inicial (0101 = Cuenca).
datos = pd.read_csv(
    RUTA_DATOS,
    dtype={"cod_canton": str, "cod_provincia": str},
    parse_dates=["fecha"],
)

# El objetivo de regresión es el conteo a t+3. y_3 se explora como etiqueta de pico.
OBJETIVO = "obj_n_emergencias_t3"

# Paso 1: resumen.
print("Filas y columnas:", datos.shape)
print(datos.dtypes)
print(datos.isna().sum())
print(datos.describe().round(2))

# Paso 2: distribucion de la variable objetivo.
# dropna: los ultimos 3 dias de cada canton no tienen conteo futuro (672 nulos).
plt.figure()
plt.hist(datos[OBJETIVO].dropna(), bins=40)
plt.title(OBJETIVO)
plt.xlabel("Emergencias en t+3")
plt.ylabel("Numero de observaciones")
plt.tight_layout()
plt.savefig(FIGURAS / "distribucion_objetivo.png")
plt.close()

# Paso 3: atipicos de la variable objetivo con la regla del IQR.
q1 = datos[OBJETIVO].quantile(0.25)
q3 = datos[OBJETIVO].quantile(0.75)
iqr = q3 - q1
fuera = datos[(datos[OBJETIVO] < q1 - 1.5 * iqr) | (datos[OBJETIVO] > q3 + 1.5 * iqr)]
print(f"Atipicos de {OBJETIVO} segun IQR: {len(fuera)}")
print(fuera.head(10))

# Paso 4: relacion del objetivo con el volumen previo, dentro de un mismo canton.
# t+3 cae en otro dia de la semana que t; t-4 cae en el mismo dia que t+3.
datos = datos.sort_values(["cod_canton", "fecha"])
datos["lag_4d"] = datos.groupby("cod_canton")["n_emergencias"].shift(4)
quito = datos[datos["canton"] == "QUITO"]

fig, ejes = plt.subplots(1, 2, figsize=(10, 4), sharey=True)
ejes[0].scatter(quito["n_emergencias"], quito[OBJETIVO], s=4)
ejes[0].set_title("Quito: emergencias en t vs t+3")
ejes[0].set_xlabel("n_emergencias (t)")
ejes[0].set_ylabel(OBJETIVO)
ejes[1].scatter(quito["lag_4d"], quito[OBJETIVO], s=4)
ejes[1].set_title("Quito: emergencias en t-4 vs t+3")
ejes[1].set_xlabel("lag_4d (mismo dia de la semana que t+3)")
fig.tight_layout()
fig.savefig(FIGURAS / "quito_relacion_objetivo.png")
plt.close(fig)

# Paso 5: consultas que confirman los hallazgos.

# Hallazgo 1: los atipicos del IQR son cantones grandes completos, no errores.
print("\n--- Hallazgo 1: escala entre cantones ---")
print("Cantones distintos entre los atipicos:", fuera["canton"].nunique())
print(fuera["canton"].value_counts().head(5))
total_canton = datos.groupby("canton")["n_emergencias"].sum().sort_values(ascending=False)
quito_guayaquil = total_canton.reindex(["QUITO", "GUAYAQUIL"]).sum()
print("Proporcion de Quito + Guayaquil:", round(quito_guayaquil / total_canton.sum(), 3))
print("Cantones con mediana diaria <= 2:", (datos.groupby("canton")["n_emergencias"].median() <= 2).sum())
print("Correlacion global n_emergencias vs objetivo:",
      round(datos["n_emergencias"].corr(datos[OBJETIVO]), 3))

# Hallazgo 2: ciclo semanal; el rezago util es el del mismo dia de la semana que t+3.
print("\n--- Hallazgo 2: ciclo semanal ---")
print(datos.groupby("nombre_dia")["n_emergencias"].mean().round(1).sort_values())
for canton in ["QUITO", "GUAYAQUIL", "CUENCA"]:
    serie = datos[datos["canton"] == canton]
    print(canton, serie[["n_emergencias", "lag_7d", "lag_4d", OBJETIVO]]
          .corr()[OBJETIVO].drop(OBJETIVO).round(3).to_dict())

# Hallazgo 3: el volumen cambia entre meses, asi que el umbral debe aprenderse
# solo con el tramo de entrenamiento de la muestra.
# Etiqueta y_3 como en el PSet 1: P90 por canton y dia de la semana de t+3, solo con entrenamiento.
print("\n--- Hallazgo 3: deriva temporal y etiqueta ---")
print("Emergencias por dia y mes (todo el pais):")
print((datos.groupby("periodo")["n_emergencias"].sum()
       / datos.groupby("periodo")["fecha"].nunique()).round(0))

fechas_validas = (
    datos.loc[datos[OBJETIVO].notna(), "fecha"]
    .drop_duplicates()
    .sort_values()
    .reset_index(drop=True)
)
CORTE = fechas_validas.iloc[int(len(fechas_validas) * 0.8)]
datos["dia_semana_t3"] = (datos["dia_semana"] + 2) % 7 + 1
p90 = (datos[datos["fecha"] < CORTE]
       .groupby(["cod_canton", "dia_semana_t3"])[OBJETIVO].quantile(0.9).rename("p90"))
datos = datos.join(p90, on=["cod_canton", "dia_semana_t3"])
datos["y_3"] = np.where(datos[OBJETIVO].isna(), np.nan, (datos[OBJETIVO] > datos["p90"]).astype(float))

print("Fecha de corte:", CORTE.date())
print("Tasa de y_3 = 1 global:", round(datos["y_3"].mean(), 3))
print("Tasa de y_3 = 1 por mes:")
print(datos.groupby("periodo")["y_3"].mean().round(3))
print("Tasa de y_3 = 1 segun feriado en t+3:")
print(datos.groupby("es_feriado_t3")["y_3"].mean().round(3))
