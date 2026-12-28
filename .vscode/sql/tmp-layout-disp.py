# -*- coding: utf-8 -*-
import zipfile, re
p = r"C:\Users\Andres\Source\Bc\Funciones\src\report\layout\DisponibilidadWord.docx"
z = zipfile.ZipFile(p)
xml = z.read("word/document.xml").decode("utf-8", errors="replace")
print("INSTR")
for m in re.findall(r"<w:instrText[^>]*>([^<]*)</w:instrText>", xml):
    print(" ", m)
print("--- Ubicacion contexts ---")
idx = 0
n = 0
while True:
    i = xml.find("Ubicacion", idx)
    if i < 0:
        break
    n += 1
    print(n, xml[max(0, i-120):i+80].replace("\n", " "))
    idx = i + 9
print("custom parts", [n for n in z.namelist() if "custom" in n.lower()])
for n in z.namelist():
    if n.endswith("item1.xml") or n.endswith("item2.xml") or n.endswith("item3.xml") or "customXml" in n:
        t = z.read(n).decode("utf-8", errors="replace")
        if "Ubicacion" in t or "Seleccion" in t or "Disponibilidad" in t:
            print("XML", n, "Ubicacion", t.count("Ubicacion"), "Imagen", t.count("Imagen"))
