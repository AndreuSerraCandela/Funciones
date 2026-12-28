# -*- coding: utf-8 -*-
import zipfile
from lxml import etree

p = r"C:\Users\Andres\Source\Bc\Funciones\src\report\layout\DisponibilidadWord.docx"
z = zipfile.ZipFile(p)
root = etree.fromstring(z.read("word/document.xml"))
W = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"
body = root.find(f"{W}body")
print("children", len(body))
for i, child in enumerate(body):
    tag = child.tag.split("}")[-1]
    print("---", i, tag, "len", len(etree.tostring(child)))

# print first resource-related sdt alias and a shortened xml of the repeating control start
xml = z.read("word/document.xml").decode("utf-8")
i = xml.find("#Nav: /Resource\"")
print("repeat idx", i)
print(xml[i-400:i+500])
print("===== CUSTOM item3 head =====")
print(z.read("customXml/item3.xml").decode("utf-8")[:1500])
print("===== CUSTOM item2 head =====")
print(z.read("customXML/item2.xml").decode("utf-8")[:800])
