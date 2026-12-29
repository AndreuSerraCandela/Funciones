# -*- coding: utf-8 -*-
"""Reconstruye DisponibilidadWord.docx con la plantilla apaisada 2027."""
import shutil
import zipfile
from pathlib import Path

from lxml import etree
from PIL import Image

ROOT = Path(r"C:\Users\Andres\Source\Bc\Funciones")
SRC = ROOT / r"src\report\layout\DisponibilidadWord.docx"
BACKUP = ROOT / r"src\report\layout\DisponibilidadWord.pre2027.docx"
PLANT = ROOT / r".vscode\sql\_msg_plantillas"
OUT = SRC

W = "http://schemas.openxmlformats.org/wordprocessingml/2006/main"
R = "http://schemas.openxmlformats.org/officeDocument/2006/relationships"
WP = "http://schemas.openxmlformats.org/drawingml/2006/wordprocessingDrawing"
A = "http://schemas.openxmlformats.org/drawingml/2006/main"
PIC = "http://schemas.openxmlformats.org/drawingml/2006/picture"
NSMAP_KEEP = None

STORE = "{192B8FF4-E501-4156-A822-32BD331C3A52}"
RED = "99092C"
GRAY = "858585"
BLACK = "000000"
WHITE = "FFFFFF"
FONT = "Montserrat"

_id = 1000


def nid():
    global _id
    _id += 1
    return str(_id)


def q(ns, tag):
    return f"{{{ns}}}{tag}"


FONT_BY_WEIGHT = {
    "regular": "Montserrat",
    "medium": "Montserrat Medium",
    "semibold": "Montserrat SemiBold",
    "bold": "Montserrat",
    "extrabold": "Montserrat ExtraBold",
}


def rfonts(rpr, bold=False, size=22, color=BLACK, weight="regular"):
    if bold and weight == "regular":
        weight = "bold"
    fonts = etree.SubElement(rpr, q(W, "rFonts"))
    face = FONT_BY_WEIGHT.get(weight, FONT)
    for a in ("ascii", "hAnsi", "cs", "eastAsia"):
        fonts.set(q(W, a), face)
    if weight in ("bold", "semibold", "extrabold") or bold:
        etree.SubElement(rpr, q(W, "b"))
        etree.SubElement(rpr, q(W, "bCs"))
    sz = etree.SubElement(rpr, q(W, "sz"))
    sz.set(q(W, "val"), str(size))
    szcs = etree.SubElement(rpr, q(W, "szCs"))
    szcs.set(q(W, "val"), str(size))
    c = etree.SubElement(rpr, q(W, "color"))
    c.set(q(W, "val"), color)


def p_text(text, *, bold=False, size=22, color=BLACK, align=None, before=0, after=40, weight="regular"):
    p = etree.Element(q(W, "p"))
    ppr = etree.SubElement(p, q(W, "pPr"))
    sp = etree.SubElement(ppr, q(W, "spacing"))
    sp.set(q(W, "before"), str(before))
    sp.set(q(W, "after"), str(after))
    if align:
        jc = etree.SubElement(ppr, q(W, "jc"))
        jc.set(q(W, "val"), align)
    rpr = etree.SubElement(ppr, q(W, "rPr"))
    rfonts(rpr, bold, size, color, weight)
    if text:
        r = etree.SubElement(p, q(W, "r"))
        rr = etree.SubElement(r, q(W, "rPr"))
        rfonts(rr, bold, size, color, weight)
        t = etree.SubElement(r, q(W, "t"))
        t.set("{http://www.w3.org/XML/1998/namespace}space", "preserve")
        t.text = text
    return p


def sdt_text(xpath_tail, placeholder, *, bold=False, size=22, color=RED, align=None, weight="regular"):
    sdt = etree.Element(q(W, "sdt"))
    pr = etree.SubElement(sdt, q(W, "sdtPr"))
    alias = etree.SubElement(pr, q(W, "alias"))
    alias.set(q(W, "val"), f"#Nav: /{xpath_tail}")
    tag = etree.SubElement(pr, q(W, "tag"))
    tag.set(q(W, "val"), "#Nav: DisponibilidadWord/50038")
    i = etree.SubElement(pr, q(W, "id"))
    i.set(q(W, "val"), nid())
    bind = etree.SubElement(pr, q(W, "dataBinding"))
    bind.set(q(W, "prefixMappings"), "xmlns:ns0='urn:microsoft-dynamics-nav/reports/DisponibilidadWord/50038/'")
    parts = xpath_tail.split("/")
    if parts[0] == "User_Setup":
        xp = f"/ns0:NavWordReportXmlPart[1]/ns0:User_Setup[1]/ns0:{parts[1]}[1]"
    else:
        xp = f"/ns0:NavWordReportXmlPart[1]/ns0:Resource[1]/ns0:{parts[1]}[1]"
    bind.set(q(W, "xpath"), xp)
    bind.set(q(W, "storeItemID"), STORE)
    rpr = etree.Element(q(W, "rPr"))
    rfonts(rpr, bold, size, color, weight)
    pr.insert(0, rpr)
    content = etree.SubElement(sdt, q(W, "sdtContent"))
    # BC solo rellena el control si dentro hay un run de texto. Un marcador vacío deja el campo en blanco.
    content.append(p_text(placeholder or " ", bold=bold, size=size, color=color, align=align, after=0, weight=weight))
    return sdt


def sdt_inline_center(xpath_tail, placeholder, *, size=16, color=WHITE, weight="semibold"):
    p = etree.Element(q(W, "p"))
    ppr = etree.SubElement(p, q(W, "pPr"))
    sp = etree.SubElement(ppr, q(W, "spacing"))
    sp.set(q(W, "before"), "40")
    sp.set(q(W, "after"), "20")
    jc = etree.SubElement(ppr, q(W, "jc"))
    jc.set(q(W, "val"), "center")
    sdt = etree.SubElement(p, q(W, "sdt"))
    pr = etree.SubElement(sdt, q(W, "sdtPr"))
    rpr = etree.SubElement(pr, q(W, "rPr"))
    rfonts(rpr, size=size, color=color, weight=weight)
    alias = etree.SubElement(pr, q(W, "alias"))
    alias.set(q(W, "val"), f"#Nav: /{xpath_tail}")
    tag = etree.SubElement(pr, q(W, "tag"))
    tag.set(q(W, "val"), "#Nav: DisponibilidadWord/50038")
    etree.SubElement(pr, q(W, "id")).set(q(W, "val"), nid())
    bind = etree.SubElement(pr, q(W, "dataBinding"))
    bind.set(q(W, "prefixMappings"), "xmlns:ns0='urn:microsoft-dynamics-nav/reports/DisponibilidadWord/50038/'")
    parts = xpath_tail.split("/")
    bind.set(q(W, "xpath"), f"/ns0:NavWordReportXmlPart[1]/ns0:Resource[1]/ns0:{parts[1]}[1]")
    bind.set(q(W, "storeItemID"), STORE)
    content = etree.SubElement(sdt, q(W, "sdtContent"))
    r = etree.SubElement(content, q(W, "r"))
    rr = etree.SubElement(r, q(W, "rPr"))
    rfonts(rr, size=size, color=color, weight=weight)
    t = etree.SubElement(r, q(W, "t"))
    t.text = placeholder
    return p


def sdt_link(xpath_tail, placeholder):
    """Control en línea cuyo nombre acaba en _Url. BC lo convierte en hipervínculo."""
    p = etree.Element(q(W, "p"))
    ppr = etree.SubElement(p, q(W, "pPr"))
    sp = etree.SubElement(ppr, q(W, "spacing"))
    sp.set(q(W, "before"), "40")
    sp.set(q(W, "after"), "40")
    jc = etree.SubElement(ppr, q(W, "jc"))
    jc.set(q(W, "val"), "center")

    def space_run():
        r = etree.SubElement(p, q(W, "r"))
        t = etree.SubElement(r, q(W, "t"))
        t.set("{http://www.w3.org/XML/1998/namespace}space", "preserve")
        t.text = " "

    space_run()
    sdt = etree.SubElement(p, q(W, "sdt"))
    pr = etree.SubElement(sdt, q(W, "sdtPr"))
    rpr = etree.SubElement(pr, q(W, "rPr"))
    rfonts(rpr, size=16, color="0563C1", weight="semibold")
    u = etree.SubElement(rpr, q(W, "u"))
    u.set(q(W, "val"), "single")
    alias = etree.SubElement(pr, q(W, "alias"))
    alias.set(q(W, "val"), f"#Nav: /{xpath_tail}")
    tag = etree.SubElement(pr, q(W, "tag"))
    tag.set(q(W, "val"), "#Nav: DisponibilidadWord/50038")
    etree.SubElement(pr, q(W, "id")).set(q(W, "val"), nid())
    bind = etree.SubElement(pr, q(W, "dataBinding"))
    bind.set(q(W, "prefixMappings"), "xmlns:ns0='urn:microsoft-dynamics-nav/reports/DisponibilidadWord/50038/'")
    parts = xpath_tail.split("/")
    bind.set(q(W, "xpath"), f"/ns0:NavWordReportXmlPart[1]/ns0:Resource[1]/ns0:{parts[1]}[1]")
    bind.set(q(W, "storeItemID"), STORE)
    content = etree.SubElement(sdt, q(W, "sdtContent"))
    r = etree.SubElement(content, q(W, "r"))
    rr = etree.SubElement(r, q(W, "rPr"))
    rfonts(rr, size=16, color="0563C1", weight="semibold")
    uu = etree.SubElement(rr, q(W, "u"))
    uu.set(q(W, "val"), "single")
    t = etree.SubElement(r, q(W, "t"))
    t.text = placeholder
    space_run()
    return p


def drawing(rid, name, cx, cy, doc_id):
    d = etree.Element(q(W, "drawing"))
    inline = etree.SubElement(d, q(WP, "inline"))
    for a in ("distT", "distB", "distL", "distR"):
        inline.set(a, "0")
    ext = etree.SubElement(inline, q(WP, "extent"))
    ext.set("cx", str(cx))
    ext.set("cy", str(cy))
    effect = etree.SubElement(inline, q(WP, "effectExtent"))
    for side in ("l", "t", "r", "b"):
        effect.set(side, "0")
    docpr = etree.SubElement(inline, q(WP, "docPr"))
    docpr.set("id", str(doc_id))
    docpr.set("name", name)
    frame = etree.SubElement(inline, q(WP, "cNvGraphicFramePr"))
    locks = etree.SubElement(frame, q(A, "graphicFrameLocks"))
    locks.set("noChangeAspect", "0")
    graphic = etree.SubElement(inline, q(A, "graphic"))
    gdata = etree.SubElement(graphic, q(A, "graphicData"))
    gdata.set("uri", PIC)
    pic = etree.SubElement(gdata, q(PIC, "pic"))
    nv = etree.SubElement(pic, q(PIC, "nvPicPr"))
    cnv = etree.SubElement(nv, q(PIC, "cNvPr"))
    cnv.set("id", "0")
    cnv.set("name", name)
    cnvpic = etree.SubElement(nv, q(PIC, "cNvPicPr"))
    piclocks = etree.SubElement(cnvpic, q(A, "picLocks"))
    piclocks.set("noChangeAspect", "0")
    blipfill = etree.SubElement(pic, q(PIC, "blipFill"))
    blip = etree.SubElement(blipfill, q(A, "blip"))
    blip.set(q(R, "embed"), rid)
    stretch = etree.SubElement(blipfill, q(A, "stretch"))
    etree.SubElement(stretch, q(A, "fillRect"))
    sppr = etree.SubElement(pic, q(PIC, "spPr"))
    xfrm = etree.SubElement(sppr, q(A, "xfrm"))
    off = etree.SubElement(xfrm, q(A, "off"))
    off.set("x", "0")
    off.set("y", "0")
    ext2 = etree.SubElement(xfrm, q(A, "ext"))
    ext2.set("cx", str(cx))
    ext2.set("cy", str(cy))
    prst = etree.SubElement(sppr, q(A, "prstGeom"))
    prst.set("prst", "rect")
    etree.SubElement(prst, q(A, "avLst"))
    return d


def p_drawing(rid, name, cx, cy, doc_id, align="center"):
    p = etree.Element(q(W, "p"))
    ppr = etree.SubElement(p, q(W, "pPr"))
    sp = etree.SubElement(ppr, q(W, "spacing"))
    sp.set(q(W, "before"), "0")
    sp.set(q(W, "after"), "0")
    sp.set(q(W, "line"), "240")
    sp.set(q(W, "lineRule"), "auto")
    jc = etree.SubElement(ppr, q(W, "jc"))
    jc.set(q(W, "val"), align)
    r = etree.SubElement(p, q(W, "r"))
    r.append(drawing(rid, name, cx, cy, doc_id))
    return p


def sdt_picture(field, rid, name, cx, cy, doc_id):
    """El control de imagen de BC es en línea: el dibujo va en un run dentro del párrafo."""
    p = etree.Element(q(W, "p"))
    ppr = etree.SubElement(p, q(W, "pPr"))
    sp = etree.SubElement(ppr, q(W, "spacing"))
    sp.set(q(W, "before"), "40")
    sp.set(q(W, "after"), "40")
    jc = etree.SubElement(ppr, q(W, "jc"))
    jc.set(q(W, "val"), "center")
    sdt = etree.SubElement(p, q(W, "sdt"))
    pr = etree.SubElement(sdt, q(W, "sdtPr"))
    rpr = etree.SubElement(pr, q(W, "rPr"))
    rfonts(rpr, size=16, color=WHITE)
    alias = etree.SubElement(pr, q(W, "alias"))
    alias.set(q(W, "val"), f"#Nav: /Resource/{field}")
    tag = etree.SubElement(pr, q(W, "tag"))
    tag.set(q(W, "val"), "#Nav: DisponibilidadWord/50038")
    etree.SubElement(pr, q(W, "id")).set(q(W, "val"), nid())
    bind = etree.SubElement(pr, q(W, "dataBinding"))
    bind.set(q(W, "prefixMappings"), "xmlns:ns0='urn:microsoft-dynamics-nav/reports/DisponibilidadWord/50038/'")
    bind.set(q(W, "xpath"), f"/ns0:NavWordReportXmlPart[1]/ns0:Resource[1]/ns0:{field}[1]")
    bind.set(q(W, "storeItemID"), STORE)
    etree.SubElement(pr, q(W, "picture"))
    content = etree.SubElement(sdt, q(W, "sdtContent"))
    r = etree.SubElement(content, q(W, "r"))
    rpr_run = etree.SubElement(r, q(W, "rPr"))
    etree.SubElement(rpr_run, q(W, "noProof"))
    r.append(drawing(rid, name, cx, cy, doc_id))
    return p


def shade(tc, fill):
    tcpr = tc.find(q(W, "tcPr"))
    if tcpr is None:
        tcpr = etree.Element(q(W, "tcPr"))
        tc.insert(0, tcpr)
    shd = etree.SubElement(tcpr, q(W, "shd"))
    shd.set(q(W, "val"), "clear")
    shd.set(q(W, "color"), "auto")
    shd.set(q(W, "fill"), fill)


def cell(width, fill=None):
    tc = etree.Element(q(W, "tc"))
    tcpr = etree.SubElement(tc, q(W, "tcPr"))
    tcw = etree.SubElement(tcpr, q(W, "tcW"))
    tcw.set(q(W, "w"), str(width))
    tcw.set(q(W, "type"), "dxa")
    if fill:
        shade(tc, fill)
    mar = etree.SubElement(tcpr, q(W, "tcMar"))
    for side, val in (("top", "40"), ("left", "140"), ("bottom", "40"), ("right", "140")):
        el = etree.SubElement(mar, q(W, side))
        el.set(q(W, "w"), val)
        el.set(q(W, "type"), "dxa")
    return tc


def table(widths, rows_cells):
    tbl = etree.Element(q(W, "tbl"))
    tblpr = etree.SubElement(tbl, q(W, "tblPr"))
    tblw = etree.SubElement(tblpr, q(W, "tblW"))
    tblw.set(q(W, "w"), str(sum(widths)))
    tblw.set(q(W, "type"), "dxa")
    borders = etree.SubElement(tblpr, q(W, "tblBorders"))
    for edge in ("top", "left", "bottom", "right", "insideH", "insideV"):
        el = etree.SubElement(borders, q(W, edge))
        el.set(q(W, "val"), "nil")
    grid = etree.SubElement(tbl, q(W, "tblGrid"))
    for w in widths:
        gc = etree.SubElement(grid, q(W, "gridCol"))
        gc.set(q(W, "w"), str(w))
    for cells in rows_cells:
        tr = etree.SubElement(tbl, q(W, "tr"))
        for c in cells:
            tr.append(c)
    return tbl


def page_break():
    p = etree.Element(q(W, "p"))
    r = etree.SubElement(p, q(W, "r"))
    br = etree.SubElement(r, q(W, "br"))
    br.set(q(W, "type"), "page")
    return p


def page_break_before(paragraph):
    ppr = paragraph.find(q(W, "pPr"))
    if ppr is None:
        ppr = etree.Element(q(W, "pPr"))
        paragraph.insert(0, ppr)
    if ppr.find(q(W, "pageBreakBefore")) is None:
        ppr.insert(0, etree.Element(q(W, "pageBreakBefore")))
    return paragraph


def header_bar(logo_rid, width, logo_cx, logo_cy):
    tc = cell(width, RED)
    tc.append(p_drawing(logo_rid, "Logo", logo_cx, logo_cy, 21, align="left"))
    return table([width], [[tc]])


def repeating_resource_table(width, logo_rid, photo_rid, map_rid, logo_cx, logo_cy):
    """BC solo repite una ficha si el repetidor es una fila con repeatingSectionItem."""
    tbl = etree.Element(q(W, "tbl"))
    tblpr = etree.SubElement(tbl, q(W, "tblPr"))
    tblw = etree.SubElement(tblpr, q(W, "tblW"))
    tblw.set(q(W, "w"), str(width))
    tblw.set(q(W, "type"), "dxa")
    borders = etree.SubElement(tblpr, q(W, "tblBorders"))
    for edge in ("top", "left", "bottom", "right", "insideH", "insideV"):
        el = etree.SubElement(borders, q(W, edge))
        el.set(q(W, "val"), "nil")
    grid = etree.SubElement(tbl, q(W, "tblGrid"))
    gc = etree.SubElement(grid, q(W, "gridCol"))
    gc.set(q(W, "w"), str(width))

    outer = etree.SubElement(tbl, q(W, "sdt"))
    opr = etree.SubElement(outer, q(W, "sdtPr"))
    alias = etree.SubElement(opr, q(W, "alias"))
    alias.set(q(W, "val"), "#Nav: /Resource")
    tag = etree.SubElement(opr, q(W, "tag"))
    tag.set(q(W, "val"), "#Nav: DisponibilidadWord/50038")
    etree.SubElement(opr, q(W, "id")).set(q(W, "val"), nid())
    bind = etree.SubElement(opr, "{http://schemas.microsoft.com/office/word/2012/wordml}dataBinding")
    bind.set(q(W, "prefixMappings"), "xmlns:ns0='urn:microsoft-dynamics-nav/reports/DisponibilidadWord/50038/'")
    bind.set(q(W, "xpath"), "/ns0:NavWordReportXmlPart[1]/ns0:Resource")
    bind.set(q(W, "storeItemID"), STORE)
    etree.SubElement(opr, "{http://schemas.microsoft.com/office/word/2012/wordml}repeatingSection")

    ocontent = etree.SubElement(outer, q(W, "sdtContent"))
    item = etree.SubElement(ocontent, q(W, "sdt"))
    ipr = etree.SubElement(item, q(W, "sdtPr"))
    etree.SubElement(ipr, q(W, "id")).set(q(W, "val"), nid())
    etree.SubElement(ipr, "{http://schemas.microsoft.com/office/word/2012/wordml}repeatingSectionItem")
    icontent = etree.SubElement(item, q(W, "sdtContent"))

    tr = etree.SubElement(icontent, q(W, "tr"))
    trpr = etree.SubElement(tr, q(W, "trPr"))
    etree.SubElement(trpr, q(W, "cantSplit"))
    tc = cell(width)
    tc.append(header_bar(logo_rid, width, logo_cx, logo_cy))

    left_w, right_w = 6000, 10400
    left = cell(left_w, WHITE)
    left.append(sdt_text("Resource/TipoRecurso", "VALLA", size=36, color=RED, weight="extrabold"))
    left.append(p_text("Medidas:", size=32, color=BLACK, before=180, after=0, weight="semibold"))
    left.append(sdt_text("Resource/Medidas", "8X3", size=32, color=RED, weight="semibold"))
    left.append(p_text("ID:", size=32, color=BLACK, before=140, after=0, weight="semibold"))
    left.append(sdt_text("Resource/No", "01-00000-00", size=32, color=RED, weight="semibold"))
    left.append(p_text("Descripción", size=32, color=BLACK, before=140, after=0, weight="semibold"))
    left.append(sdt_text("Resource/Name", "Descripción", size=32, color=RED, weight="semibold"))
    left.append(p_text("", size=10, before=80, after=0))
    left.append(sdt_text("Resource/Titulo_Categoria", "Categoría", size=32, color=BLACK, weight="semibold"))
    left.append(sdt_text("Resource/Categoria", "Categoría", size=32, color=RED, weight="semibold"))
    left.append(p_text("", size=10, before=80, after=0))
    left.append(sdt_text("Resource/Alquiler", "Alquiler", size=32, color=BLACK, weight="semibold"))
    left.append(sdt_text("Resource/Anual", "Anual", size=32, color=RED, weight="semibold"))
    left.append(sdt_text("Resource/Temporada", "Temporada", size=32, color=RED, weight="semibold"))
    left.append(p_text("", size=10, before=100, after=0))
    left.append(sdt_text("Resource/Disponibiliad", "Disponibilidad", size=18, color=BLACK, weight="medium"))
    left.append(sdt_text("Resource/texto_iva", "**Todos los precios son sin iva", size=18, color=BLACK, weight="semibold"))
    left.append(sdt_text("Resource/Titulo_Prohibiciones", "Prohibiciones", size=18, color=BLACK, weight="semibold"))
    left.append(sdt_text("Resource/Prohibiciones", "RESTAURANTES", size=18, color=RED, weight="semibold"))
    left.append(sdt_text("Resource/DtoAgencia", " ", size=16, color=BLACK))
    left.append(p_text("", size=10, before=80, after=0))
    left.append(sdt_text("Resource/FechaLinea", "Fecha", size=18, color=BLACK, weight="medium"))

    right = cell(right_w, GRAY)
    valign = etree.SubElement(right.find(q(W, "tcPr")), q(W, "vAlign"))
    valign.set(q(W, "val"), "center")
    # Alto limitado para que foto, mapa y enlace quepan en una página A4 apaisada.
    right.append(sdt_picture("Imagen", photo_rid, "Foto", 3291840, 2468880, 31))
    right.append(sdt_picture("Mapa", map_rid, "Mapa", 3566160, 2011680, 32))
    right.append(sdt_inline_center("Resource/TextoMapa", "Click sobre el mapa para abrir la ubicación", size=16, color=WHITE, weight="semibold"))
    right.append(sdt_inline_center("Resource/Mapa_Url", " ", size=4, color=GRAY, weight="regular"))
    right.append(sdt_link("Resource/Ubicacion_Url", "http://maps.google.es/"))

    tc.append(table([left_w, right_w], [[left, right]]))
    # La celda cierra con el salto para que el siguiente recurso empiece en página nueva.
    tc.append(page_break())
    tr.append(tc)
    return tbl


def build_body(sect, logo_rid, cover_rid, back_rid, photo_rid, map_rid, logo_cx, logo_cy):
    body = etree.Element(q(W, "body"))
    full = 16838
    # Portada a página completa A4 apaisada
    body.append(p_drawing(cover_rid, "Portada", 10692000, 7550000, 1))
    # Datos
    header = header_bar(logo_rid, full, logo_cx, logo_cy)
    body.append(header)
    page_break_before(header.find(".//" + q(W, "p")))
    body.append(p_text("Comercial:", size=64, color=BLACK, align="center", before=1100, after=60, weight="extrabold"))
    body.append(sdt_text("User_Setup/Comerial", "Nombre", size=56, color=RED, align="center", weight="semibold"))
    body.append(p_text("Cliente:", size=64, color=BLACK, align="center", before=420, after=60, weight="extrabold"))
    body.append(sdt_text("User_Setup/Cliente", "Nombre", size=56, color=RED, align="center", weight="semibold"))
    body.append(p_text("", size=28, before=900, after=0))
    body.append(sdt_text("User_Setup/Fecha", "Fecha", size=48, color=RED, align="center", weight="semibold"))
    body.append(page_break())

    body.append(repeating_resource_table(full, logo_rid, photo_rid, map_rid, logo_cx, logo_cy))

    back = p_drawing(back_rid, "Contraportada", 10692000, 7550000, 2)
    body.append(back)
    body.append(sect)
    return body


def crop_logo(src):
    im = Image.open(src).convert("RGB")
    w, h = im.size
    minx, miny, maxx, maxy = w, h, 0, 0
    for y in range(min(h, 280)):
        for x in range(w):
            r, g, b = im.getpixel((x, y))
            if r > 220 and g > 220 and b > 220:
                minx = min(minx, x)
                miny = min(miny, y)
                maxx = max(maxx, x)
                maxy = max(maxy, y)
    pad = 70
    box = (
        max(0, minx - pad),
        max(0, miny - pad),
        min(w, maxx + pad + 1),
        min(h, maxy + pad + 1),
    )
    return im.crop(box)


def fit_jpeg(src, dest, size):
    im = Image.open(src).convert("RGB")
    im = im.resize(size, Image.Resampling.LANCZOS)
    im.save(dest, "JPEG", quality=90)


def cover_a4(src, dest, size):
    """La plantilla es 16:9. Se recorta al centro para llenar A4 apaisado."""
    im = Image.open(src).convert("RGB")
    target = size[0] / size[1]
    w, h = im.size
    if w / h > target:
        new_w = int(h * target)
        left = (w - new_w) // 2
        im = im.crop((left, 0, left + new_w, h))
    else:
        new_h = int(w / target)
        top = (h - new_h) // 2
        im = im.crop((0, top, w, top + new_h))
    im = im.resize(size, Image.Resampling.LANCZOS)
    im.save(dest, "JPEG", quality=90)


def fit_back_a4(src, dest, size):
    """La contraportada lleva logos en los bordes: se encaja entera sobre fondo rojo."""
    im = Image.open(src).convert("RGB")
    canvas = Image.new("RGB", size, (153, 9, 44))
    scale = min(size[0] / im.size[0], size[1] / im.size[1])
    new_size = (int(im.size[0] * scale), int(im.size[1] * scale))
    im = im.resize(new_size, Image.Resampling.LANCZOS)
    canvas.paste(im, ((size[0] - new_size[0]) // 2, (size[1] - new_size[1]) // 2))
    canvas.save(dest, "JPEG", quality=90)


def obfuscate_font(src, dest, font_key):
    data = bytearray(Path(src).read_bytes())
    raw = font_key.strip("{}").replace("-", "")
    b = bytes.fromhex(raw)
    key = bytes([b[3], b[2], b[1], b[0], b[5], b[4], b[7], b[6], b[8], b[9], b[10], b[11], b[12], b[13], b[14], b[15]])
    for i in range(min(32, len(data))):
        data[i] ^= key[i % 16]
    Path(dest).write_bytes(data)


def embed_fonts(work):
    fonts_dir = Path(r"C:\Users\Andres\AppData\Local\Microsoft\Windows\Fonts")
    faces = [
        ("Montserrat", "Montserrat-Regular.ttf", "embedRegular"),
        ("Montserrat", "Montserrat-Bold.ttf", "embedBold"),
        ("Montserrat Medium", "Montserrat-Medium.ttf", "embedRegular"),
        ("Montserrat SemiBold", "Montserrat-SemiBold.ttf", "embedRegular"),
        ("Montserrat ExtraBold", "Montserrat-ExtraBold.ttf", "embedRegular"),
    ]
    font_dir = work / "word" / "fonts"
    font_dir.mkdir(exist_ok=True)
    rels_path = work / "word" / "_rels" / "fontTable.xml.rels"
    rel_ns = "http://schemas.openxmlformats.org/package/2006/relationships"
    rels = etree.Element(f"{{{rel_ns}}}Relationships")
    table_path = work / "word" / "fontTable.xml"
    table = etree.parse(str(table_path))
    root = table.getroot()
    by_name = {}
    for i, (face, filename, embed_tag) in enumerate(faces, start=1):
        key = "{A1B2C3D4-E5F6-7890-ABCD-EF1234567890}"
        # clave distinta por fichero
        key = "{A1B2C3D4-E5F6-7890-ABCD-EF12345678%02d}" % i
        target = f"fonts/font{i}.odttf"
        obfuscate_font(fonts_dir / filename, font_dir / f"font{i}.odttf", key)
        rid = f"rIdFont{i}"
        rel = etree.SubElement(rels, f"{{{rel_ns}}}Relationship")
        rel.set("Id", rid)
        rel.set("Type", "http://schemas.openxmlformats.org/officeDocument/2006/relationships/font")
        rel.set("Target", target)
        font_el = by_name.get(face)
        if font_el is None:
            font_el = None
            for existing in root.findall(q(W, "font")):
                if existing.get(q(W, "name")) == face:
                    font_el = existing
                    break
            if font_el is None:
                font_el = etree.SubElement(root, q(W, "font"))
                font_el.set(q(W, "name"), face)
            by_name[face] = font_el
        emb = etree.SubElement(font_el, q(W, embed_tag))
        emb.set(q(R, "id"), rid)
        emb.set(q(W, "fontKey"), key)
    table.write(str(table_path), xml_declaration=True, encoding="UTF-8", standalone=True)
    etree.ElementTree(rels).write(str(rels_path), xml_declaration=True, encoding="UTF-8", standalone=True)

    settings_path = work / "word" / "settings.xml"
    settings = etree.parse(str(settings_path))
    sroot = settings.getroot()
    if sroot.find(q(W, "embedTrueTypeFonts")) is None:
        sroot.insert(0, etree.Element(q(W, "embedTrueTypeFonts")))
    settings.write(str(settings_path), xml_declaration=True, encoding="UTF-8", standalone=True)


def main():
    if not BACKUP.exists():
        shutil.copy2(SRC, BACKUP)
    work = ROOT / r".vscode\sql\_layout_build"
    if work.exists():
        shutil.rmtree(work)
    work.mkdir(parents=True)
    with zipfile.ZipFile(BACKUP) as z:
        z.extractall(work)

    media = work / "word" / "media"
    logo = crop_logo(PLANT / "PÁGINA 2.jpg")
    logo.save(media / "logo2027.png")
    logo_cy = 980000
    logo_cx = int(logo_cy * logo.size[0] / logo.size[1])
    cover_a4(PLANT / "PÁGINA 1.jpg", media / "portada2027.jpg", (2000, 1414))
    fit_back_a4(PLANT / "PÁGINA 4.jpg", media / "cierre2027.jpg", (2000, 1414))
    Image.new("RGB", (720, 720), (245, 245, 245)).save(media / "foto2027.png")
    Image.new("RGB", (720, 720), (250, 250, 250)).save(media / "mapa2027.png")

    rels_path = work / "word" / "_rels" / "document.xml.rels"
    rels = etree.parse(str(rels_path))
    relroot = rels.getroot()
    ns = {"pr": "http://schemas.openxmlformats.org/package/2006/relationships"}
    existing = [r.get("Id") for r in relroot]
    def add_rel(rid, target):
        if rid in existing:
            return
        el = etree.SubElement(relroot, "{http://schemas.openxmlformats.org/package/2006/relationships}Relationship")
        el.set("Id", rid)
        el.set("Type", "http://schemas.openxmlformats.org/officeDocument/2006/relationships/image")
        el.set("Target", target)
    add_rel("rIdLogo27", "media/logo2027.png")
    add_rel("rIdPort27", "media/portada2027.jpg")
    add_rel("rIdBack27", "media/cierre2027.jpg")
    add_rel("rIdFoto27", "media/foto2027.png")
    add_rel("rIdMapa27", "media/mapa2027.png")
    rels.write(str(rels_path), xml_declaration=True, encoding="UTF-8", standalone=True)

    doc_path = work / "word" / "document.xml"
    parser = etree.XMLParser(huge_tree=True)
    doc = etree.parse(str(doc_path), parser)
    root = doc.getroot()
    body = root.find(q(W, "body"))
    sect = body.find(q(W, "sectPr"))
    # márgenes cortos y página A4 apaisada
    pgmar = sect.find(q(W, "pgMar"))
    for attr, val in (("top", "0"), ("right", "0"), ("bottom", "0"), ("left", "0"), ("header", "0"), ("footer", "0")):
        pgmar.set(q(W, attr), val)
    new_body = build_body(sect, "rIdLogo27", "rIdPort27", "rIdBack27", "rIdFoto27", "rIdMapa27", logo_cx, logo_cy)
    root.replace(body, new_body)
    doc.write(str(doc_path), xml_declaration=True, encoding="UTF-8", standalone=True)

    # esquema de diseño: añadir Mapa y TextoMapa
    for rel in ("customXML/item2.xml", "customXml/item3.xml"):
        p = work / rel
        raw = p.read_bytes()
        text = raw.decode("utf-16")
        if "<Mapa>" not in text and "<Mapa " not in text:
            text = text.replace("<Medidas>", "<Mapa>Mapa</Mapa>\r\n    <Medidas>", 1)
            text = text.replace("<Medidas ", "<Mapa ElementType=\"Column\" ElementId=\"1706444029\" DataType=\"Media\">Mapa</Mapa>\r\n    <Medidas ", 1)
        if "<TextoMapa>" not in text and "<TextoMapa " not in text:
            text = text.replace("<Temporada>", "<TextoMapa>TextoMapa</TextoMapa>\r\n    <Temporada>", 1)
            text = text.replace("<Temporada ", "<TextoMapa ElementType=\"Column\" ElementId=\"1706444030\" DataType=\"Text\">TextoMapa</TextoMapa>\r\n    <Temporada ", 1)
        if "<Mapa_Url>" not in text and "<Mapa_Url " not in text:
            text = text.replace("<Medidas>", "<Mapa_Url>Mapa_Url</Mapa_Url>\r\n    <Medidas>", 1)
            text = text.replace("<Medidas ", "<Mapa_Url ElementType=\"Column\" ElementId=\"1706444031\" DataType=\"Text\">Mapa_Url</Mapa_Url>\r\n    <Medidas ", 1)
        if "<Ubicacion_Url>" not in text and "<Ubicacion_Url " not in text:
            text = text.replace("<Ubicacion>", "<Ubicacion_Url>Ubicacion_Url</Ubicacion_Url>\r\n    <Ubicacion>", 1)
            text = text.replace("<Ubicacion ", "<Ubicacion_Url ElementType=\"Column\" ElementId=\"1706444032\" DataType=\"Text\">Ubicacion_Url</Ubicacion_Url>\r\n    <Ubicacion ", 1)
        p.write_bytes(text.encode("utf-16"))

    ct_path = work / "[Content_Types].xml"
    ct = etree.parse(str(ct_path))
    ctroot = ct.getroot()
    ctypes = "http://schemas.openxmlformats.org/package/2006/content-types"
    defaults = {d.get("Extension") for d in ctroot}
    if "png" not in defaults:
        el = etree.SubElement(ctroot, f"{{{ctypes}}}Default")
        el.set("Extension", "png")
        el.set("ContentType", "image/png")
    if "jpg" not in defaults:
        el = etree.SubElement(ctroot, f"{{{ctypes}}}Default")
        el.set("Extension", "jpg")
        el.set("ContentType", "image/jpeg")
    if "odttf" not in defaults:
        el = etree.SubElement(ctroot, f"{{{ctypes}}}Default")
        el.set("Extension", "odttf")
        el.set("ContentType", "application/vnd.openxmlformats-officedocument.obfuscatedFont")
    ct.write(str(ct_path), xml_declaration=True, encoding="UTF-8", standalone=True)

    embed_fonts(work)

    if OUT.exists():
        OUT.unlink()
    with zipfile.ZipFile(OUT, "w", zipfile.ZIP_DEFLATED) as z:
        for f in work.rglob("*"):
            if f.is_file():
                z.write(f, f.relative_to(work).as_posix())
    print("layout", OUT, OUT.stat().st_size)


if __name__ == "__main__":
    main()
