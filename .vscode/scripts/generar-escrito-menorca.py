# -*- coding: utf-8 -*-
from docx import Document
from docx.shared import Pt, Cm
from docx.enum.text import WD_ALIGN_PARAGRAPH

out_path = r"C:\Users\Andres\Source\Bc\Funciones\Escrito-incidencia-divisa-clientes-Menorca-Publicidad.docx"

doc = Document()
section = doc.sections[0]
section.top_margin = Cm(2.5)
section.bottom_margin = Cm(2.5)
section.left_margin = Cm(2.5)
section.right_margin = Cm(2.5)

style = doc.styles["Normal"]
style.font.name = "Calibri"
style.font.size = Pt(11)

def add_title(text):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = p.add_run(text)
    run.bold = True
    run.font.size = Pt(14)

def add_heading(text):
    p = doc.add_paragraph()
    run = p.add_run(text)
    run.bold = True
    run.font.size = Pt(12)
    p.paragraph_format.space_before = Pt(12)
    p.paragraph_format.space_after = Pt(6)

def add_para(text, bold=False):
    p = doc.add_paragraph(text)
    if bold:
        for run in p.runs:
            run.bold = True
    p.paragraph_format.space_after = Pt(6)

add_title("ESCRITO INFORMATIVO")
add_title("Incidencia por divisa en alta de clientes")
doc.add_paragraph()

add_para("Empresa: Menorca Publicidad")
add_para("Asunto: Creación de clientes con divisa EUR y bloqueo en remesas")
add_para("Fecha del escrito: 29 de septiembre de 2025")
doc.add_paragraph()

add_heading("1. Objeto")
add_para(
    "Dejar constancia de la incidencia detectada en la creación de clientes con divisa EUR, "
    "sus efectos en la gestión de remesas, las actuaciones realizadas y el estado actual de la situación."
)

add_heading("2. Descripción del problema")
add_para(
    "Se crearon clientes nuevos con la divisa EUR en lugar de la configuración habitual del sistema. "
    "Lo más probable es que el origen esté en el cambio de personal encargado del alta de clientes, "
    "sin seguir el criterio establecido."
)
add_para(
    "Esa divisa incorrecta impedía añadir esos clientes a las remesas, porque el banco asociado al cobro "
    "tenía la divisa en blanco, y el sistema no permitía conciliar correctamente cliente, recibos y remesa."
)

add_heading("3. Detección")
add_para(
    "La incidencia se detectó el 25 de agosto de 2025 en el cliente «New Business». "
    "Ese mismo día se envió un correo electrónico informando del problema a las personas implicadas "
    "en la gestión y corrección."
)

add_heading("4. Actuaciones realizadas")
add_para("Tras la detección:", bold=False)
for item in [
    "Se identificaron y corrigieron los clientes dados de alta con divisa incorrecta.",
    "Se regularizaron los recibos generados en relación con esos clientes.",
    "Se comunicó el alcance y la solución mediante el correo del 25/08/2025.",
]:
    doc.add_paragraph(item, style="List Bullet")

add_heading("5. Situación actual")
add_para(
    "A fecha de hoy (29/09/2025), la incidencia está completamente resuelta."
)
for item in [
    "No queda ningún documento afectado pendiente de regularización.",
    "No existe ningún documento pendiente de cobro derivado de este problema.",
    "La operativa de remesas puede continuar con normalidad respecto a este caso.",
]:
    doc.add_paragraph(item, style="List Bullet")

add_heading("6. Conclusión")
add_para(
    "La anomalía fue puntual, acotada en el tiempo y corregida de forma íntegra. "
    "Se recomienda reforzar en el alta de clientes la validación de divisa y el procedimiento "
    "de onboarding del personal nuevo, para evitar repeticiones."
)

doc.add_paragraph()
doc.add_paragraph()
add_para("Redactado por: ___________________________")
add_para("Cargo: ___________________________")
add_para("Firma: ___________________________")

doc.save(out_path)
print(out_path)
