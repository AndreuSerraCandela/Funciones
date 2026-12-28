# -*- coding: utf-8 -*-
import zipfile
from pathlib import Path
from lxml import etree

W = "http://schemas.openxmlformats.org/wordprocessingml/2006/main"
path = Path(r"C:\Users\Andres\Source\Bc\Funciones\src\report\layout\DisponibilidadWord.docx")
print("docx", path.exists(), path.stat().st_size if path.exists() else 0)

with zipfile.ZipFile(path) as z:
    xml = z.read("word/document.xml")
    print("media", [n for n in z.namelist() if n.startswith("word/media")])

root = etree.fromstring(xml)
ns = {"w": W}
for sect in root.xpath("//w:sectPr", namespaces=ns):
    pg = sect.find(f"{{{W}}}pgSz")
    if pg is not None:
        print("pgSz", pg.get(f"{{{W}}}w"), pg.get(f"{{{W}}}h"), "orient", pg.get(f"{{{W}}}orient"))
    mar = sect.find(f"{{{W}}}pgMar")
    if mar is not None:
        print("pgMar", {k.split('}')[-1]: mar.get(k) for k in mar.attrib})

texts = root.xpath("//w:t", namespaces=ns)
print("text count", len(texts))
for t in texts:
    if t.text:
        print("T:", t.text[:120])

sdts = root.xpath("//w:sdt", namespaces=ns)
print("sdt", len(sdts))
for sdt in sdts:
    alias = sdt.find(f".//{{{W}}}alias")
    tag = sdt.find(f".//{{{W}}}tag")
    print(" SDT", None if alias is None else alias.get(f"{{{W}}}val"), "|", None if tag is None else tag.get(f"{{{W}}}val"))

drawings = root.xpath("//w:drawing", namespaces=ns)
print("drawings", len(drawings))
