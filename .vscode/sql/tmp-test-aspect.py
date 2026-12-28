# -*- coding: utf-8 -*-
import shutil
import zipfile
from pathlib import Path
from lxml import etree
from PIL import Image

src = Path(r"C:\Users\Andres\Source\Bc\Funciones\src\report\layout\DisponibilidadWord.pre2027.docx")
dst = Path(r"C:\Users\Andres\Source\Bc\Funciones\.vscode\sql\tmp-mail-plantillas\aspect-test.docx")
work = Path(r"C:\Users\Andres\Source\Bc\Funciones\.vscode\sql\tmp-mail-plantillas\aspect-test")
if work.exists():
    shutil.rmtree(work)
work.mkdir()
with zipfile.ZipFile(src) as z:
    z.extractall(work)
doc = work / "word" / "document.xml"
root = etree.parse(str(doc))
WP = "{http://schemas.openxmlformats.org/drawingml/2006/wordprocessingDrawing}"
A = "{http://schemas.openxmlformats.org/drawingml/2006/main}"
R = "{http://schemas.openxmlformats.org/officeDocument/2006/relationships}"
# localizar el blip de la foto
rels = etree.parse(str(work / "word" / "_rels" / "document.xml.rels"))
print("rels ok")
for ext in root.findall(".//" + WP + "extent"):
    if ext.get("cx") == "4575810":
        ext.set("cx", "5969000")
        ext.set("cy", "2921000")
for ext in root.findall(".//" + A + "ext"):
    if ext.get("cx") == "4575810":
        ext.set("cx", "5969000")
        ext.set("cy", "2921000")
root.write(str(doc), xml_declaration=True, encoding="UTF-8", standalone=True)
# sustituir la imagen enlazada por la foto, sea cual sea
for media in (work / "word" / "media").glob("*"):
    print("media", media.name, media.stat().st_size)
if dst.exists():
    dst.unlink()
with zipfile.ZipFile(dst, "w", zipfile.ZIP_DEFLATED) as z:
    for f in work.rglob("*"):
        if f.is_file():
            z.write(f, f.relative_to(work).as_posix())
print("wrote", dst)
