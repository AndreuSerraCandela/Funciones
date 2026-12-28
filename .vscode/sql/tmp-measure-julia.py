# -*- coding: utf-8 -*-
import fitz

doc = fitz.open(r"C:\Users\Andres\Source\Bc\Funciones\.vscode\sql\tmp-mail-plantillas\Disponibilidad.pdf")
print("pages", doc.page_count, doc[0].rect)
for i, page in enumerate(doc):
    print("---", i + 1)
    for b in page.get_text("dict")["blocks"]:
        if b.get("type") == 1:
            print("img", [round(x, 1) for x in b["bbox"]], b.get("width"), b.get("height"))
