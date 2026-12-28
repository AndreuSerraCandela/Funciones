# -*- coding: utf-8 -*-
"""Deja dos fichas seguidas, como hará BC al combinar varios recursos."""
import shutil
import zipfile
from copy import deepcopy
from pathlib import Path

from lxml import etree

SRC = Path(r"C:\Users\Andres\Source\Bc\Funciones\.vscode\sql\tmp-mail-plantillas\sim-merge.docx")
WORK = Path(r"C:\Users\Andres\Source\Bc\Funciones\.vscode\sql\tmp-mail-plantillas\sim-two")
OUT = Path(r"C:\Users\Andres\Source\Bc\Funciones\.vscode\sql\tmp-mail-plantillas\sim-two.docx")
W = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"
W15 = "{http://schemas.microsoft.com/office/word/2012/wordml}"

if WORK.exists():
    shutil.rmtree(WORK)
WORK.mkdir()
with zipfile.ZipFile(SRC) as z:
    z.extractall(WORK)
doc = WORK / "word" / "document.xml"
tree = etree.parse(str(doc))
root = tree.getroot()

def unwrap_repeating(root):
    changed = True
    while changed:
        changed = False
        for sdt in list(root.findall(".//" + W + "sdt")):
            pr = sdt.find(W + "sdtPr")
            if pr is None:
                continue
            if pr.find(W15 + "repeatingSection") is None and pr.find(W15 + "repeatingSectionItem") is None:
                continue
            parent = sdt.getparent()
            content = sdt.find(W + "sdtContent")
            idx = list(parent).index(sdt)
            for child in list(content):
                parent.insert(idx, child)
                idx += 1
            parent.remove(sdt)
            changed = True
            break

unwrap_repeating(root)
resource = None
for tbl in root.findall(".//" + W + "tbl"):
    texts = "".join(tbl.itertext())
    if "VALLA" in texts and "Medidas:" in texts:
        resource = tbl
        break
if resource is None:
    raise SystemExit("no resource table")
if "--duplicate" in __import__("sys").argv:
    parent = resource.getparent()
    idx = list(parent).index(resource)
    parent.insert(idx + 1, deepcopy(resource))
tree.write(str(doc), xml_declaration=True, encoding="UTF-8", standalone=True)
if OUT.exists():
    OUT.unlink()
with zipfile.ZipFile(OUT, "w", zipfile.ZIP_DEFLATED) as z:
    for f in WORK.rglob("*"):
        if f.is_file():
            z.write(f, f.relative_to(WORK).as_posix())
print("two", OUT)
