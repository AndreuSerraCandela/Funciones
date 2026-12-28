# -*- coding: utf-8 -*-
import zipfile
z = zipfile.ZipFile(r"C:\Users\Andres\Source\Bc\Funciones\src\report\layout\DisponibilidadWord.docx")
text = z.read("customXML/item2.xml").decode("utf-16")
i = text.find("<Resource>")
print(text[i:i+1800])
print("--- item3 resource ---")
text3 = z.read("customXml/item3.xml").decode("utf-16")
j = text3.find("<Resource>")
print("j", j)
print(text3[j:j+400] if j>=0 else text3[text3.find("Resource")-80:text3.find("Resource")+200])
