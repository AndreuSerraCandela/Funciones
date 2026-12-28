# -*- coding: utf-8 -*-
"""Simula la ficha ya combinada: sustituye los controles de imagen por fotos apaisadas."""
import shutil
import zipfile
from pathlib import Path

from lxml import etree
from PIL import Image, ImageDraw

ROOT = Path(r"C:\Users\Andres\Source\Bc\Funciones")
SRC = ROOT / r"src\report\layout\DisponibilidadWord.docx"
WORK = ROOT / r".vscode\sql\tmp-mail-plantillas\sim-merge"
OUT = ROOT / r".vscode\sql\tmp-mail-plantillas\sim-merge.docx"
FOTO = ROOT / r".vscode\sql\tmp-mail-plantillas\Disponibilidad.pdf"

W = "http://schemas.openxmlformats.org/wordprocessingml/2006/main"
WP = "http://schemas.openxmlformats.org/drawingml/2006/wordprocessingDrawing"


def q(ns, tag):
    return f"{{{ns}}}{tag}"


def main():
    if WORK.exists():
        shutil.rmtree(WORK)
    WORK.mkdir(parents=True)
    with zipfile.ZipFile(SRC) as z:
        z.extractall(WORK)

    # Fotos de muestra con la proporción del PDF anterior de Julià.
    Image.new("RGB", (1200, 840), (70, 110, 150)).save(WORK / "word" / "media" / "foto2027.png")
    mapa = Image.new("RGB", (900, 500), (230, 230, 220))
    draw = ImageDraw.Draw(mapa)
    draw.rectangle((20, 20, 880, 480), outline=(120, 120, 120), width=4)
    mapa.save(WORK / "word" / "media" / "mapa2027.png")

    doc_path = WORK / "word" / "document.xml"
    tree = etree.parse(str(doc_path))
    root = tree.getroot()
    # Foto 340x238 pt, mapa 320x178 pt. BC conserva la proporción de la imagen real.
    sizes = {
        "Foto": ("4318000", "2794000"),
        "Mapa": ("4064000", "2032000"),
    }
    for ext in root.findall(".//" + q(WP, "extent")):
        docpr = ext.getparent().find(q(WP, "docPr"))
        if docpr is None or docpr.get("name") not in sizes:
            continue
        cx, cy = sizes[docpr.get("name")]
        ext.set("cx", cx)
        ext.set("cy", cy)
        aext = ext.getparent().find(".//{http://schemas.openxmlformats.org/drawingml/2006/main}ext")
        if aext is not None:
            aext.set("cx", cx)
            aext.set("cy", cy)
    # Quitar el control para que Word no vuelva a cuadrar el marcador.
    for sdt in list(root.findall(".//" + q(W, "sdt"))):
        pr = sdt.find(q(W, "sdtPr"))
        if pr is None or pr.find(q(W, "picture")) is None:
            continue
        parent = sdt.getparent()
        content = sdt.find(q(W, "sdtContent"))
        idx = list(parent).index(sdt)
        for child in list(content):
            parent.insert(idx, child)
            idx += 1
        parent.remove(sdt)
    tree.write(str(doc_path), xml_declaration=True, encoding="UTF-8", standalone=True)
    if OUT.exists():
        OUT.unlink()
    with zipfile.ZipFile(OUT, "w", zipfile.ZIP_DEFLATED) as z:
        for f in WORK.rglob("*"):
            if f.is_file():
                z.write(f, f.relative_to(WORK).as_posix())
    print("sim", OUT)


if __name__ == "__main__":
    main()
