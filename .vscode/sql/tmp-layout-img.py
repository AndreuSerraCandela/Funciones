# -*- coding: utf-8 -*-
import zipfile
p = r"C:\Users\Andres\Source\Bc\Funciones\src\report\layout\DisponibilidadWord.docx"
z = zipfile.ZipFile(p)
xml = z.read("word/document.xml").decode("utf-8")
i = xml.find("/Resource/Imagen")
print("idx", i)
print(xml[i-700:i+900])
print("----- custom item3 -----")
raw = z.read("customXml/item3.xml")
print(raw[:4])
text = raw.decode("utf-16")
print(text[:2000])
print("----- item2 -----")
raw2 = z.read("customXML/item2.xml")
print(raw2[:4])
print(raw2.decode("utf-16")[:600] if raw2[:2] == b"\xff\xfe" else raw2[:200])
