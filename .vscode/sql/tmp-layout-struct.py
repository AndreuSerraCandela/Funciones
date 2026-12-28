# -*- coding: utf-8 -*-
import zipfile, re
from lxml import etree

p = r"C:\Users\Andres\Source\Bc\Funciones\src\report\layout\DisponibilidadWord.docx"
z = zipfile.ZipFile(p)
print("PARTS")
for n in z.namelist():
    print(" ", n, z.getinfo(n).file_size)

xml = z.read("word/document.xml")
root = etree.fromstring(xml)
ns = {"w": "http://schemas.openxmlformats.org/wordprocessingml/2006/main"}
body = root.find("w:body", ns)
print("BODY children", len(list(body)))
for i, child in enumerate(body):
    tag = child.tag.split("}")[-1]
    texts = [t.text or "" for t in child.findall(".//w:t", ns)]
    aliases = [a.get("{http://schemas.openxmlformats.org/wordprocessingml/2006/main}val") for a in child.findall(".//w:alias", ns)]
    joined = " | ".join(t for t in texts if t.strip())[:140]
    if tag == "sectPr" or joined or aliases:
        print(i, tag, "aliases", aliases[:6], "txt", joined)

print("--- sectPr ---")
for sect in root.findall(".//w:sectPr", ns):
    pg = sect.find("w:pgSz", ns)
    mar = sect.find("w:pgMar", ns)
    print("pgSz", pg.attrib if pg is not None else None)
    print("pgMar", mar.attrib if mar is not None else None)
    typ = sect.find("w:type", ns)
    print("type", typ.attrib if typ is not None else None)
