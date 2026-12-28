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


def rfonts(rpr, bold=False, size=22, color=BLACK, weight="regular"):
    fonts = etree.SubElement(rpr, q(W, "rFonts"))
    for a in ("ascii", "hAnsi", "cs", "eastAsia"):
        fonts.set(q(W, a), FONT)
    if bold or weight in ("bold", "semibold", "extrabold"):
        etree.SubElement(rpr, q(W, "b"))
        etree.SubElement(rpr, q(W, "bCs"))
    sz = etree.SubElement(rpr, q(W, "sz"))
    sz.set(q(W, "val"), str(size))
    szcs = etree.SubElement(rpr, q(W, "szCs"))
    szcs.set(q(W, "val"), str(size))
    c = etree.SubElement(rpr, q(W, "color"))
    c.set(q(W, "val"), color)


def p_text(text, *, bold=False, size=22, color=BLACK, align=None, before=0, after=40):
    p = etree.Element(q(W, "p"))
    ppr = etree.SubElement(p, q(W, "pPr"))
    sp = etree.SubElement(ppr, q(W, "spacing"))
    sp.set(q(W, "before"), str(before))
    sp.set(q(W, "after"), str(after))
    if align:
        jc = etree.SubElement(ppr, q(W, "jc"))
        jc.set(q(W, "val"), align)
    rpr = etree.SubElement(ppr, q(W, "rPr"))
    rfonts(rpr, bold, size, color)
    if text:
        r = etree.SubElement(p, q(W, "r"))
        rr = etree.SubElement(r, q(W, "rPr"))
        rfonts(rr, bold, size, color)
        t = etree.SubElement(r, q(W, "t"))
        t.set("{http://www.w3.org/XML/1998/namespace}space", "preserve")
        t.text = text
    return p


def sdt_text(xpath_tail, placeholder, *, bold=False, size=22, color=RED, align=None):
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
    content = etree.SubElement(sdt, q(W, "sdtContent"))
    content.append(p_text(placeholder, bold=bold, size=size, color=color, align=align, after=20))
    return sdt


def drawing(rid, name, cx, cy, doc_id):
    d = etree.Element(q(W, "drawing"))
    inline = etree.SubElement(d, q(WP, "inline"))
    for a in ("distT", "distB", "distL", "distR"):
        inline.set(a, "0")
    ext = etree.SubElement(inline, q(WP, "extent"))
    ext.set("cx", str(cx))
    ext.set("cy", str(cy))
    docpr = etree.SubElement(inline, q(WP, "docPr"))
    docpr.set("id", str(doc_id))
    docpr.set("name", name)
    graphic = etree.SubElement(inline, q(A, "graphic"))
    gdata = etree.SubElement(graphic, q(A, "graphicData"))
    gdata.set("uri", PIC)
    pic = etree.SubElement(gdata, q(PIC, "pic"))
    nv = etree.SubElement(pic, q(PIC, "nvPicPr"))
    cnv = etree.SubElement(nv, q(PIC, "cNvPr"))
    cnv.set("id", "0")
    cnv.set("name", name)
    etree.SubElement(nv, q(PIC, "cNvPicPr"))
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
    jc = etree.SubElement(ppr, q(W, "jc"))
    jc.set(q(W, "val"), align)
    r = etree.SubElement(p, q(W, "r"))
    r.append(drawing(rid, name, cx, cy, doc_id))
    return p


def sdt_picture(field, rid, name, cx, cy, doc_id):
    sdt = etree.Element(q(W, "sdt"))
    pr = etree.SubElement(sdt, q(W, "sdtPr"))
    alias = etree.SubElement(pr, q(W, "alias"))
    alias.set(q(W, "val"), f"#Nav: /Resource/{field}")
    tag = etree.SubElement(pr, q(W, "tag"))
    tag.set(q(W, "val"), "#Nav: DisponibilidadWord/50038")
    i = etree.SubElement(pr, q(W, "id"))
    i.set(q(W, "val"), nid())
    bind = etree.SubElement(pr, q(W, "dataBinding"))
    bind.set(q(W, "prefixMappings"), "xmlns:ns0='urn:microsoft-dynamics-nav/reports/DisponibilidadWord/50038/'")
    bind.set(q(W, "xpath"), f"/ns0:NavWordReportXmlPart[1]/ns0:Resource[1]/ns0:{field}[1]")
    bind.set(q(W, "storeItemID"), STORE)
    etree.SubElement(pr, q(W, "picture"))
    content = etree.SubElement(sdt, q(W, "sdtContent"))
    p = etree.SubElement(content, q(W, "p"))
    r = etree.SubElement(p, q(W, "r"))
    r.append(drawing(rid, name, cx, cy, doc_id))
    return sdt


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
    for side, val in (("top", "80"), ("left", "140"), ("bottom", "80"), ("right", "140")):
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
    tc = cell(width)
    tc.append(header_bar(logo_rid, width, logo_cx, logo_cy))

    left_w, right_w = 5600, 10200
    left = cell(left_w, WHITE)
    left.append(sdt_text("Resource/TipoRecurso", "VALLA", bold=True, size=32, color=RED))
    left.append(p_text("Medidas:", bold=True, size=22, color=BLACK, before=80, after=0))
    left.append(sdt_text("Resource/Medidas", "8X3", bold=True, size=22, color=RED))
    left.append(p_text("ID:", bold=True, size=22, color=BLACK, before=40, after=0))
    left.append(sdt_text("Resource/No", "01-00000-00", bold=True, size=22, color=RED))
    left.append(p_text("Descripción", bold=True, size=22, color=BLACK, before=120, after=0))
    left.append(sdt_text("Resource/Name", "Descripción", bold=True, size=22, color=RED))
    left.append(sdt_text("Resource/Titulo_Categoria", "Categoría", bold=True, size=22, color=BLACK))
    left.append(sdt_text("Resource/Categoria", "Categoría", bold=True, size=22, color=RED))
    left.append(sdt_text("Resource/Alquiler", "Alquiler", bold=True, size=22, color=BLACK))
    left.append(sdt_text("Resource/Anual", "Anual", bold=True, size=22, color=RED))
    left.append(sdt_text("Resource/Temporada", "Temporada", bold=True, size=22, color=RED))
    left.append(sdt_text("Resource/Disponibiliad", "Disponibilidad", size=16, color=BLACK))
    left.append(sdt_text("Resource/Titulo_Prohibiciones", "Prohibiciones", bold=True, size=18, color=BLACK))
    left.append(sdt_text("Resource/Prohibiciones", "", size=18, color=RED))
    left.append(sdt_text("Resource/texto_iva", "", size=14, color=BLACK))
    left.append(sdt_text("Resource/DtoAgencia", "", size=14, color=BLACK))
    left.append(sdt_text("Resource/FechaLinea", "", size=14, color=BLACK))

    right = cell(right_w, GRAY)
    right.append(sdt_picture("Imagen", photo_rid, "Foto", 5400000, 3000000, 31))
    right.append(sdt_picture("Mapa", map_rid, "Mapa", 5400000, 2100000, 32))
    right.append(sdt_text("Resource/TextoMapa", "Click sobre el mapa para abrir la ubicación", size=14, color=WHITE, align="center"))
    right.append(sdt_text("Resource/Ubicacion", "http://maps.google.es/", size=4, color=GRAY, align="center"))

    tc.append(table([left_w, right_w], [[left, right]]))
    tc.append(page_break())
    tr.append(tc)
    return tbl


def build_body(sect, logo_rid, cover_rid, back_rid, photo_rid, map_rid, logo_cx, logo_cy):
    body = etree.Element(q(W, "body"))
    full = 15800
    # Portada
    body.append(p_drawing(cover_rid, "Portada", 10058400, 5654700, 1))
    body.append(page_break())
    # Datos
    body.append(header_bar(logo_rid, full, logo_cx, logo_cy))
    body.append(p_text("Comercial:", bold=True, size=36, color=BLACK, align="center", before=900, after=60))
    body.append(sdt_text("User_Setup/Comerial", "Nombre", bold=True, size=32, color=RED, align="center"))
    body.append(p_text("Cliente:", bold=True, size=36, color=BLACK, align="center", before=280, after=60))
    body.append(sdt_text("User_Setup/Cliente", "Nombre", bold=True, size=32, color=RED, align="center"))
    body.append(sdt_text("User_Setup/Fecha", "Fecha", bold=True, size=28, color=RED, align="center"))
    body.append(page_break())

    body.append(repeating_resource_table(full, logo_rid, photo_rid, map_rid, logo_cx, logo_cy))

    body.append(p_drawing(back_rid, "Contraportada", 10058400, 5654700, 2))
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
    pad = 36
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
    im.save(dest, "JPEG", quality=88)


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
    logo_cy = 720000
    logo_cx = int(logo_cy * logo.size[0] / logo.size[1])
    fit_jpeg(PLANT / "PÁGINA 1.jpg", media / "portada2027.jpg", (1800, 1012))
    fit_jpeg(PLANT / "PÁGINA 4.jpg", media / "cierre2027.jpg", (1800, 1012))
    Image.new("RGB", (800, 520), (180, 180, 180)).save(media / "foto2027.png")
    Image.new("RGB", (800, 360), (210, 210, 210)).save(media / "mapa2027.png")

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
    for attr, val in (("top", "280"), ("right", "400"), ("bottom", "280"), ("left", "400"), ("header", "200"), ("footer", "200")):
        pgmar.set(q(W, attr), val)
    new_body = build_body(sect, "rIdLogo27", "rIdPort27", "rIdBack27", "rIdFoto27", "rIdMapa27", logo_cx, logo_cy)
    root.replace(body, new_body)
    doc.write(str(doc_path), xml_declaration=True, encoding="UTF-8", standalone=True)

    # esquema de diseño: añadir Mapa y TextoMapa
    for rel in ("customXML/item2.xml", "customXml/item3.xml"):
        p = work / rel
        raw = p.read_bytes()
        text = raw.decode("utf-16")
        if "<Mapa>" not in text:
            text = text.replace("<Medidas>", "<Mapa>Mapa</Mapa>\r\n    <Medidas>", 1)
            text = text.replace("<Temporada>", "<TextoMapa>TextoMapa</TextoMapa>\r\n    <Temporada>", 1)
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
    ct.write(str(ct_path), xml_declaration=True, encoding="UTF-8", standalone=True)

    if OUT.exists():
        OUT.unlink()
    with zipfile.ZipFile(OUT, "w", zipfile.ZIP_DEFLATED) as z:
        for f in work.rglob("*"):
            if f.is_file():
                z.write(f, f.relative_to(work).as_posix())
    print("layout", OUT, OUT.stat().st_size)


if __name__ == "__main__":
    main()
