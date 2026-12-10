"""Exporta la propuesta de negocio en seis diapositivas de una página."""
from pathlib import Path

from reportlab.lib.colors import HexColor
from reportlab.lib.styles import ParagraphStyle
from reportlab.pdfgen.canvas import Canvas
from reportlab.platypus import Paragraph

DOCS = Path(__file__).resolve().parent
ANCHO, ALTO = 960, 540
FONDO, TEXTO, VERDE, SUAVE = "#F3F7F5", "#19313C", "#146757", "#4A616B"
PAGINAS = [
    ("Problema", "Planificar recursos con tres días de anticipación", "Referencia diaria por cantón para la coordinación de emergencias.",
     [("Qué falta hoy", "Antes de cerrar turnos, la guardia necesita saber qué cantones pueden requerir refuerzos."),
      ("Qué propongo", "Comparar el pronóstico con la referencia operativa actual durante cuatro semanas.")]),
    ("Decisión", "La guardia decide si conviene reforzar", "Un conteo esperado alto abre una revisión, con los recursos reales a la vista.",
     [("Entrada", "Conteos recientes, cantón y calendario. Se conoce la información al cerrar el día."),
      ("Acción", "Revisar el plan, contrastar incidentes y registrar la decisión y su motivo.")]),
    ("Datos", "La muestra permite evaluar un prototipo", "40.992 registros cantón-día · 224 cantones · abril a septiembre de 2026",
     [("Acceso confirmado", "La OBT local contiene conteos históricos agregados y calendario por cantón."),
      ("Para el piloto", "Confirmar acceso de lectura a cierres diarios y disponibilidad de recursos por turno.")]),
    ("Evidencia", "El pronóstico redujo el error en la prueba histórica", "Error medio en cuatro semanas completas posteriores al entrenamiento",
     [("5,23 emergencias", "Pronóstico del proyecto por cantón y día."),
      ("6,09 emergencias", "Referencia del mismo día de la semana anterior.")]),
    ("Riesgos", "Los picos y los retrasos requieren revisión", "Evaluar por cantón y registrar la cobertura de cada lote.",
     [("Cambios inesperados", "Un pico futuro puede tardar en verse en los conteos. Mantener reportes de guardia y revisión humana."),
      ("Datos incompletos", "Publicar la vigencia del lote y pasar a la referencia habitual cuando falta cobertura.")]),
    ("Pedido", "Autorizar cuatro semanas de prueba en paralelo", "Medir turnos con déficit y horas extra antes de decidir sobre el piloto.",
     [("Operaciones", "Designar una persona de guardia e indicar qué acciones están al alcance de cada coordinación."),
      ("Datos", "Dar acceso de lectura a los cierres y revisar juntos la evidencia al final del período.")]),
]


def texto(lienzo, valor, x, y, ancho, size, color=TEXTO, negrita=False):
    estilo = ParagraphStyle("texto", fontName="Helvetica-Bold" if negrita else "Helvetica",
                            fontSize=size, leading=size * 1.25, textColor=HexColor(color))
    p = Paragraph(valor, estilo)
    _, alto = p.wrap(ancho, ALTO)
    p.drawOn(lienzo, x, ALTO-y-alto)


def main():
    lienzo = Canvas(str(DOCS/"presentacion.pdf"), pagesize=(ANCHO, ALTO), invariant=True)
    lienzo.setTitle("Propuesta del pronóstico ECU 911")
    lienzo.setAuthor("Juan Diego Cadena, 329220")
    for etiqueta, titulo, resumen, tarjetas in PAGINAS:
        lienzo.setFillColor(HexColor(FONDO))
        lienzo.rect(0, 0, ANCHO, ALTO, fill=1, stroke=0)
        texto(lienzo, "ECU 911  /  "+etiqueta.upper(), 49, 35, 850, 13, VERDE, True)
        texto(lienzo, titulo, 49, 68, 820, 34, negrita=True)
        texto(lienzo, resumen, 49, 168, 860, 19, SUAVE)
        for x, (subtitulo, contenido) in zip((49, 488), tarjetas):
            lienzo.setFillColor(HexColor("#FFFFFF"))
            lienzo.roundRect(x, 128, 420, 157, 12, fill=1, stroke=0)
            texto(lienzo, subtitulo, x+18, 279, 381, 20, VERDE, True)
            texto(lienzo, contenido, x+18, 316, 381, 17)
        pie = "Juan Diego Cadena, 329220 · Muestra histórica del ECU 911 · Prueba retrospectiva"
        texto(lienzo, pie, 49, 475, 800, 11, SUAVE)
        lienzo.showPage()
    lienzo.save()


if __name__ == "__main__":
    main()
