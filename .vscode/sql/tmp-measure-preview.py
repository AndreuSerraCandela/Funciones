# -*- coding: utf-8 -*-
import fitz

import sys
pdf = sys.argv[1] if len(sys.argv) > 1 else r"C:\Users\Andres\Source\Bc\Funciones\.vscode\sql\tmp-mail-plantillas\preview-layout.pdf"
doc = fitz.open(pdf)
print("pages", doc.page_count)
for idx in range(doc.page_count):
    page = doc[idx]
    print("---", idx + 1)
    for b in page.get_text("dict")["blocks"]:
        if b.get("type") == 1:
            print("img", [round(x, 1) for x in b["bbox"]])
            continue
        for l in b.get("lines", []):
            t = "".join(s["text"] for s in l["spans"]).strip()
            if not t:
                continue
            s = l["spans"][0]
            print(f"{s['bbox'][1]:6.1f} {s['bbox'][0]:6.1f} {s['size']:4.1f} {s['font']:24} {t}")
    for d in page.get_drawings():
        r = d.get("rect")
        if r.width > 80 and r.height > 40:
            print("box", [round(x, 1) for x in r])
