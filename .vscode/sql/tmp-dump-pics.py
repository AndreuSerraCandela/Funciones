# -*- coding: utf-8 -*-
import zipfile
from lxml import etree

W = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"

def local(el):
    return etree.QName(el).localname

def walk(el, indent=0):
    attrs = " ".join(f"{etree.QName(k).localname}={v}" for k, v in el.attrib.items())
    print("  " * indent + local(el) + ((" " + attrs) if attrs else ""))
    for c in el:
        walk(c, indent + 1)

def dump(path, label):
    print("====", label)
    root = etree.fromstring(zipfile.ZipFile(path).read("word/document.xml"))
    pics = root.xpath("//w:sdt[w:sdtPr/w:picture]", namespaces={"w": "http://schemas.openxmlformats.org/wordprocessingml/2006/main"})
    walk(pics[0])

dump(r"C:\Users\Andres\Source\Bc\Funciones\src\report\layout\DisponibilidadWord.pre2027.docx", "old")
dump(r"C:\Users\Andres\Source\Bc\Funciones\src\report\layout\DisponibilidadWord.docx", "new")
