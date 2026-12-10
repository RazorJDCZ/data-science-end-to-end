"""Exporta las dos diapositivas de 14.2 desde los resultados reproducibles."""

import csv
import json
from pathlib import Path

from reportlab.lib.colors import HexColor
from reportlab.lib.styles import ParagraphStyle
from reportlab.pdfgen.canvas import Canvas
from reportlab.platypus import Paragraph

DOCS = Path(__file__).resolve().parent
LABORATORIOS = DOCS.parents[2] / "laboratorios"
ANCHO, ALTO = 960, 540
TINTA, SUAVE = "#182B3A", "#465C6C"
FONDO, PANEL, BLANCO = "#F6F8F7", "#E8EFEC", "#FFFFFF"
VERDE, VERDE_SUAVE = "#10685C", "#C2DCD5"
AZUL, LINEA = "#396881", "#C7D4D5"


def escribir(lienzo, contenido, x, y, ancho, tam=15, color=TINTA, fuente="Helvetica"):
    estilo = ParagraphStyle("texto", fontName=fuente, fontSize=tam, leading=tam * 1.24,
                            textColor=HexColor(color))
    texto = Paragraph(contenido, estilo)
    _, alto = texto.wrap(ancho, ALTO)
    if y + alto > ALTO:
        raise ValueError("El texto sale de la diapositiva.")
    texto.drawOn(lienzo, x, ALTO - y - alto)


def caja(lienzo, x, y, ancho, alto, color, radio=12):
    lienzo.setFillColor(HexColor(color))
    lienzo.roundRect(x, ALTO - y - alto, ancho, alto, radio, fill=1, stroke=0)


def base(archivo, audiencia, titulo):
    lienzo = Canvas(str(DOCS / archivo), pagesize=(ANCHO, ALTO), invariant=True)
    lienzo.setAuthor("Juan Diego Cadena, 329220")
    lienzo.setTitle(titulo.replace("<br/>", " "))
    caja(lienzo, 0, 0, ANCHO, ALTO, FONDO, radio=0)
    escribir(lienzo, "ECU 911  /  PRONÓSTICO A TRES DÍAS", 46, 25, 620, 12, VERDE, "Helvetica-Bold")
    escribir(lienzo, audiencia, 745, 25, 170, 12, SUAVE, "Helvetica-Bold")
    escribir(lienzo, titulo, 46, 52, 872, 33, TINTA, "Helvetica-Bold")
    return lienzo


def numero(valor, decimales=2):
    return f"{valor:,.{decimales}f}".replace(",", "_").replace(".", ",").replace("_", ".")


def pie(lienzo, texto):
    caja(lienzo, 46, 488, 868, 1, LINEA, radio=0)
    escribir(lienzo, texto, 46, 501, 868, 10, SUAVE)
    lienzo.showPage()
    lienzo.save()


def tecnica(resultados, validacion):
    lienzo = base("resultados_tecnico.pdf", "EQUIPO DE DATOS",
                  "El bosque reduce el error y requiere<br/>monitoreo con conteos reales")
    prueba = resultados["evaluacion_semanas_completas"]
    bosque = prueba["bosque"]
    regla = prueba["regla_semana_anterior"]
    mediana = prueba["linea_base_mediana"]
    normal = resultados["verificacion_normal"][-1]
    choque = resultados["deriva_conceptual"]

    caja(lienzo, 46, 151, 518, 266, BLANCO)
    escribir(lienzo, "Cuatro semanas completas fuera de entrenamiento", 64, 166, 480, 16, TINTA, "Helvetica-Bold")
    escribir(lienzo, "6.272 cantones-día emitidos del 31 ago. al 27 sep. de 2026", 64, 191, 485, 12, SUAVE)
    escribir(lienzo, "MAE · emergencias por cantón-día", 64, 226, 460, 12, SUAVE, "Helvetica-Bold")
    for i, (nombre, valor, color) in enumerate([
        ("Bosque, 60 árboles", bosque["mae"], VERDE),
        ("Mismo día de la semana anterior", regla["mae"], AZUL),
    ]):
        y = 252 + 48 * i
        escribir(lienzo, nombre, 64, y - 3, 216, 12)
        largo = 190 * valor / max(bosque["mae"], regla["mae"])
        caja(lienzo, 282, y, largo, 13, color, radio=3)
        escribir(lienzo, numero(valor), 488, y - 3, 54, 14, TINTA, "Helvetica-Bold")
    escribir(lienzo, f"Mediana global de 8 casos: MAE {numero(mediana['mae'])}.", 64, 351, 480, 12)
    escribir(lienzo, f"Costo ponderado: bosque {numero(bosque['costo'])} · regla {numero(regla['costo'])}.",
             64, 377, 480, 12)

    caja(lienzo, 580, 151, 334, 266, PANEL)
    escribir(lienzo, "Validación temporal · Semana 11", 598, 166, 298, 16, TINTA, "Helvetica-Bold")
    escribir(lienzo, f"<b>{numero(float(validacion['mae_promedio']))}</b> MAE medio en 3 pliegues.<br/>"
             f"<b>{numero(float(validacion['costo_promedio']))}</b> puntos por predicción.<br/>"
             "Cada caso faltante pesa el doble.", 598, 194, 298, 14)
    escribir(lienzo, "Monitoreo · Semana 14.1", 598, 277, 298, 16, TINTA, "Helvetica-Bold")
    escribir(lienzo, "El cambio de mezcla elevó el PSI a 0,415 (umbral 0,02).<br/>"
             f"Con el choque futuro, el PSI quedó estable y el costo subió de "
             f"<b>{numero(normal['costo'])}</b> a <b>{numero(choque['costo'])}</b>.",
             598, 305, 298, 14)
    escribir(lienzo, "Límite: replay de una muestra de seis meses. Un pico futuro puede escapar al PSI "
             "hasta que se registren los casos reales.", 49, 439, 857, 14)
    pie(lienzo, "Fuente: muestra OBT ECU 911 (abril a septiembre de 2026), validación de 11.2 y replay de 14.1. "
        "Los choques de monitoreo son simulados.")


def ejecutiva(resultados):
    lienzo = base("resultados_ejecutivo.pdf", "OPERACIONES",
                  "Propongo probar el pronóstico en paralelo<br/>a la planificación de cada cantón")
    prueba = resultados["evaluacion_semanas_completas"]
    porcentaje = 100 * prueba["proporcion_dentro_de_5"]

    caja(lienzo, 46, 151, 354, 273, PANEL)
    escribir(lienzo, f"{numero(porcentaje, 1)} %", 65, 167, 320, 58, VERDE, "Helvetica-Bold")
    escribir(lienzo, "de los pronósticos quedó a cinco emergencias o menos del conteo real.",
             68, 251, 305, 20, TINTA, "Helvetica-Bold")
    escribir(lienzo, "Revisé 6.272 pronósticos históricos para distintos cantones y días, "
             "emitidos con tres días de anticipación.", 68, 356, 302, 13, SUAVE)

    caja(lienzo, 416, 151, 498, 273, BLANCO)
    for y, titulo, detalle in [
        (170, "Usar el pronóstico como segunda referencia",
         "Compararlo con el plan actual durante cuatro semanas. La guardia sigue decidiendo cómo distribuir los recursos."),
        (255, "Autorizar la prueba y nombrar un responsable",
         "Pido a Operaciones asignar una persona de guardia para registrar anomalías, "
         "cotejar los casos al cierre y revisar el resultado por cantón."),
        (340, "Revisar los aumentos inesperados",
         "Un pico repentino puede pasar desapercibido hasta que llegan los conteos. "
         "Para actuar en el momento, la guardia usa los reportes de incidentes."),
    ]:
        escribir(lienzo, titulo, 437, y, 455, 16, TINTA, "Helvetica-Bold")
        escribir(lienzo, detalle, 437, y + 25, 445, 14)
    escribir(lienzo, "La tolerancia de cinco casos se propone para la prueba. "
             "Operaciones debe validarla según los recursos disponibles en cada cantón.",
             49, 439, 857, 14)
    pie(lienzo, "Fuente: muestra histórica del ECU 911 de abril a septiembre de 2026; "
        "cuatro semanas de evaluación. Juan Diego Cadena, 329220.")


if __name__ == "__main__":
    ruta_validacion = LABORATORIOS / "semana-09-sesion-02/plantilla-pipeline/resultados_validacion_proyecto.csv"
    with ruta_validacion.open(encoding="utf-8", newline="") as archivo:
        validacion = next(fila for fila in csv.DictReader(archivo)
                          if fila["modelo"] == "bosque aleatorio" and fila["validacion"] == "temporal")
    resultados = json.loads((DOCS.parent / "monitoreo/resultados_deriva.json").read_text(encoding="utf-8"))
    tecnica(resultados, validacion)
    ejecutiva(resultados)
