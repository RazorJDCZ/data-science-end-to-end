"""Ejercicio 1: los resultados de noviembre, para dos audiencias.

tarifas_noviembre.csv tiene los 1156 viajes de noviembre del monitoreo de
la Semana 13: la tarifa que estimo la version 1 del modelo, la que se
cobro, y si el viaje tenia tarifa fija. Este script calcula el resumen por
semana y dibuja dos graficos con los mismos datos: uno para el equipo de
datos (grafico_tecnico.png) y otro para la gerencia (grafico_ejecutivo.png).

    python graficos_tarifa.py
"""

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd
from matplotlib.ticker import PercentFormatter

MAE_PRUEBA = 1.17

viajes = pd.read_csv("tarifas_noviembre.csv")
viajes["semana"] = pd.to_datetime(viajes["fecha_hora_inicio"]).dt.to_period("W").dt.start_time
viajes["error"] = (viajes["tarifa_cobrada"] - viajes["tarifa_estimada"]).abs()
viajes["diferencia"] = viajes["tarifa_cobrada"] - viajes["tarifa_estimada"]

# Comparamos centavos enteros: un incremento exacto del 20 % queda fuera.
cobrada = (viajes["tarifa_cobrada"] * 100).round().astype(int)
estimada = (viajes["tarifa_estimada"] * 100).round().astype(int)
viajes["pagan_20_mas"] = 5 * cobrada > 6 * estimada
resumen = viajes.groupby("semana").agg(
    viajes=("error", "size"),
    mae=("error", "mean"),
    pagan_20_mas=("pagan_20_mas", "mean"),
    diferencia=("diferencia", "mean"),
)
print(resumen.round(3).to_string())

# El grafico tecnico: el MAE por semana, separado por tipo de tarifa, con
# el MAE de prueba como referencia.
por_tipo = viajes.groupby(["semana", "es_tarifa_fija"])["error"].mean().unstack()
por_tipo = por_tipo.rename(columns={0: "Taxímetro", 1: "Tarifa fija"})
por_tipo.index = por_tipo.index.strftime("%d/%m")
figura, eje = plt.subplots(figsize=(7, 4))
por_tipo.plot(kind="bar", ax=eje, color=["#1D6083", "#A7C7D5"], rot=0)
eje.axhline(MAE_PRUEBA, linestyle="--", color="#8A3B24", label="MAE global en prueba (US$ 1,17)")
eje.set(title="La tarifa por taxímetro concentra el aumento del error",
        xlabel="Semana que comienza en noviembre", ylabel="Error absoluto medio (US$ por viaje)")
eje.legend(title=None, frameon=False)
eje.grid(axis="y", alpha=0.22)
eje.set_axisbelow(True)
figura.tight_layout()
figura.savefig("grafico_tecnico.png", dpi=150)
plt.close(figura)

# El grafico ejecutivo: una sola serie, con el mensaje en el titulo.
figura, eje = plt.subplots(figsize=(7, 4))
porcentaje = resumen["pagan_20_mas"] * 100
colores = ["#BC5A30" if fecha >= pd.Timestamp("2026-11-16") else "#8DAAB9" for fecha in porcentaje.index]
barras = eje.bar(porcentaje.index.strftime("%d/%m"), porcentaje, color=colores)
eje.bar_label(barras, labels=[f"{valor:.1f}%".replace(".", ",") for valor in porcentaje], padding=4)
eje.set(title="Casi la mitad pagó mucho más de lo estimado\nen las dos últimas semanas",
        xlabel="Semana que comienza en noviembre", ylabel="Viajes con cobro >20% sobre lo estimado")
eje.yaxis.set_major_formatter(PercentFormatter(xmax=100))
eje.set_ylim(0, max(porcentaje) * 1.20)
eje.grid(axis="y", alpha=0.22)
eje.set_axisbelow(True)
figura.tight_layout()
figura.savefig("grafico_ejecutivo.png", dpi=150)
plt.close(figura)
print("Graficos guardados: grafico_tecnico.png y grafico_ejecutivo.png")
