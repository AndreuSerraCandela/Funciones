# -*- coding: utf-8 -*-
import zipfile
from lxml import etree

W = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"
root = etree.fromstring(zipfile.ZipFile(r"C:\Users\Andres\Source\Bc\Funciones\.vscode\sql\tmp-mail-plantillas\sim-merge.docx").read("word/document.xml"))
for sdt in root.findall(".//" + W + "sdt"):
    pr = sdt.find(W + "sdtPr")
    names = [] if pr is None else [etree.QName(c).localname for c in pr]
    alias = None if pr is None or pr.find(W + "alias") is None else pr.find(W + "alias").get(W + "val")
    print(alias, names)
