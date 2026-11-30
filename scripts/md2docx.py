"""把 docs/ 下的参赛文档 Markdown（附件4/附件5 格式）转换为排版好的 Word 版。

排版口径（中文公文/学术惯例）：
  · 封面独立成页，大标题深蓝 + 副标题 + 信息块；
  · 正文宋体 10.5pt / 行距 1.5 / 首行缩进 2 字符；
  · 标题黑体分级（一级带下划线），段前段后成节奏；
  · 表格用三线表：表头浅蓝底、上下粗线、内部细线、隔行淡纹；
  · 图居中 + 图注小五灰色；表题居中加粗；
  · 页脚居中「第 X 页 / 共 Y 页」。

用法：
    python scripts/md2docx.py docs/联伴需求文档-附件4格式.md docs/联伴需求文档-附件4格式.docx
"""
import os
import re
import struct
import sys

from docx import Document
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.opc.constants import RELATIONSHIP_TYPE as RT
from docx.opc.packuri import PackURI
from docx.opc.part import Part
from docx.oxml import OxmlElement, parse_xml
from docx.oxml.ns import nsdecls, qn
from docx.shared import Cm, Pt, RGBColor

EMU_PER_MM = 36000
IMG_RE = re.compile(r"^!\[(?P<alt>[^\]]*)\]\((?P<path>[^)]+)\)")

# —— 配色：全篇黑体 + 纯黑文字，表格只用灰阶 ——
C_INK = "000000"
C_BLUE = "000000"   # 保留变量名，实际为黑，避免逐处改写
C_SUB = "000000"
C_MUTED = "000000"
C_RULE = "BFBFBF"
C_HEAD_BG = "F2F2F2"
C_ZEBRA = "FAFAFA"

SONG = "黑体"       # 全篇统一黑体
HEI = "黑体"
LATIN = "Arial"     # 黑体的西文搭档，避免直接落到宋体西文
BODY_PT = 10.5


# ============================ 字体与段落基础 ============================
def _apply_font(el, east=SONG, latin=LATIN):
    """给 run / style 元素同时设西文与东亚字体（只设 font.name 对中文无效）。"""
    rPr = el.get_or_add_rPr() if hasattr(el, "get_or_add_rPr") else None
    if rPr is None:
        return
    rf = rPr.find(qn("w:rFonts"))
    if rf is None:
        rf = OxmlElement("w:rFonts")
        rPr.append(rf)
    rf.set(qn("w:ascii"), latin)
    rf.set(qn("w:hAnsi"), latin)
    rf.set(qn("w:eastAsia"), east)


def set_run(run, size=BODY_PT, bold=False, color=C_INK, east=SONG, latin=LATIN, italic=False):
    run.font.size = Pt(size)
    run.bold = bold
    run.italic = italic
    run.font.color.rgb = RGBColor.from_string(color)
    run.font.name = latin
    _apply_font(run._element, east, latin)


def add_runs(paragraph, text, base_bold=False, size=BODY_PT, color=C_INK, east=SONG):
    """把 **bold** 片段拆成多个 run。"""
    for i, part in enumerate(re.split(r"\*\*(.+?)\*\*", text)):
        if not part:
            continue
        run = paragraph.add_run(part)
        set_run(run, size=size, bold=base_bold or (i % 2 == 1), color=color, east=east)


def _bottom_rule(paragraph, color=C_BLUE, sz=8, space=6):
    pPr = paragraph._p.get_or_add_pPr()
    pBdr = OxmlElement("w:pBdr")
    bottom = OxmlElement("w:bottom")
    bottom.set(qn("w:val"), "single")
    bottom.set(qn("w:sz"), str(sz))
    bottom.set(qn("w:space"), str(space))
    bottom.set(qn("w:color"), color)
    pBdr.append(bottom)
    pPr.append(pBdr)


def setup_styles(doc):
    normal = doc.styles["Normal"]
    normal.font.size = Pt(BODY_PT)
    normal.font.name = LATIN
    _apply_font(normal.element, SONG, LATIN)
    pf = normal.paragraph_format
    pf.line_spacing = 1.5
    pf.space_before = Pt(0)
    pf.space_after = Pt(4)

    spec = [
        ("Heading 1", 16, C_BLUE, 20, 10),
        ("Heading 2", 13, C_INK, 14, 6),
        ("Heading 3", 11.5, C_SUB, 10, 4),
    ]
    for name, size, color, before, after in spec:
        st = doc.styles[name]
        st.font.size = Pt(size)
        st.font.bold = True
        st.font.color.rgb = RGBColor.from_string(color)
        st.font.name = LATIN
        _apply_font(st.element, HEI, LATIN)
        hpf = st.paragraph_format
        hpf.space_before = Pt(before)
        hpf.space_after = Pt(after)
        hpf.line_spacing = 1.3
        hpf.keep_with_next = True
        hpf.first_line_indent = Pt(0)


def add_footer(sec, left_text):
    p = sec.footer.paragraphs[0]
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after = Pt(0)

    def field(code):
        r = p.add_run()
        set_run(r, size=9, color=C_MUTED)
        b = OxmlElement("w:fldChar")
        b.set(qn("w:fldCharType"), "begin")
        r._r.append(b)
        r2 = p.add_run()
        set_run(r2, size=9, color=C_MUTED)
        it = OxmlElement("w:instrText")
        it.set(qn("xml:space"), "preserve")
        it.text = " %s " % code
        r2._r.append(it)
        r3 = p.add_run()
        set_run(r3, size=9, color=C_MUTED)
        sep = OxmlElement("w:fldChar")
        sep.set(qn("w:fldCharType"), "separate")
        r3._r.append(sep)
        r4 = p.add_run("1")
        set_run(r4, size=9, color=C_MUTED)
        r5 = p.add_run()
        set_run(r5, size=9, color=C_MUTED)
        end = OxmlElement("w:fldChar")
        end.set(qn("w:fldCharType"), "end")
        r5._r.append(end)

    r = p.add_run("第 ")
    set_run(r, size=9, color=C_MUTED)
    field("PAGE")
    r = p.add_run(" 页 / 共 ")
    set_run(r, size=9, color=C_MUTED)
    field("NUMPAGES")
    r = p.add_run(" 页")
    set_run(r, size=9, color=C_MUTED)


# ============================ 表格（三线表） ============================
def _shade(cell, hex_fill):
    tcPr = cell._tc.get_or_add_tcPr()
    old = tcPr.find(qn("w:shd"))
    if old is not None:
        tcPr.remove(old)
    shd = OxmlElement("w:shd")
    shd.set(qn("w:val"), "clear")
    shd.set(qn("w:color"), "auto")
    shd.set(qn("w:fill"), hex_fill)
    tcPr.append(shd)


# OOXML 要求 tcPr / tblPr 的子元素按固定顺序出现，否则 Word 会忽略部分属性
_TC_ORDER = ["cnfStyle", "tcW", "gridSpan", "hMerge", "vMerge", "tcBorders", "shd",
             "noWrap", "tcMar", "textDirection", "tcFitText", "vAlign", "hideMark"]
_TBL_ORDER = ["tblStyle", "tblpPr", "tblOverlap", "bidiVisual", "tblStyleRowBandSize",
              "tblStyleColBandSize", "tblW", "jc", "tblCellSpacing", "tblInd", "tblBorders",
              "shd", "tblLayout", "tblCellMar", "tblLook", "tblCaption", "tblDescription"]


def _sort_children(parent, order):
    def key(el):
        tag = el.tag.split("}")[-1]
        return order.index(tag) if tag in order else len(order)

    kids = list(parent)
    kids.sort(key=key)
    for el in kids:
        parent.remove(el)
        parent.append(el)


def _cell_border_bottom(cell, sz, color):
    tcPr = cell._tc.get_or_add_tcPr()
    borders = OxmlElement("w:tcBorders")
    bottom = OxmlElement("w:bottom")
    bottom.set(qn("w:val"), "single")
    bottom.set(qn("w:sz"), str(sz))
    bottom.set(qn("w:space"), "0")
    bottom.set(qn("w:color"), color)
    borders.append(bottom)
    tcPr.append(borders)


def _table_borders(table):
    tblPr = table._tbl.tblPr
    old = tblPr.find(qn("w:tblBorders"))
    if old is not None:
        tblPr.remove(old)
    borders = OxmlElement("w:tblBorders")
    for name, sz, color, val in (
        ("top", 12, C_BLUE, "single"),
        ("left", 0, "auto", "none"),
        ("bottom", 12, C_BLUE, "single"),
        ("right", 0, "auto", "none"),
        ("insideH", 4, C_RULE, "single"),
        ("insideV", 0, "auto", "none"),
    ):
        el = OxmlElement("w:%s" % name)
        el.set(qn("w:val"), val)
        el.set(qn("w:sz"), str(sz))
        el.set(qn("w:space"), "0")
        el.set(qn("w:color"), color)
        borders.append(el)
    tblPr.append(borders)


def _cell_margins(table, top=40, bottom=40, left=90, right=90):
    tblPr = table._tbl.tblPr
    mar = OxmlElement("w:tblCellMar")
    for name, val in (("top", top), ("left", left), ("bottom", bottom), ("right", right)):
        el = OxmlElement("w:%s" % name)
        el.set(qn("w:w"), str(val))
        el.set(qn("w:type"), "dxa")
        mar.append(el)
    tblPr.append(mar)


def add_table(doc, rows):
    cells = [[c.strip() for c in r.strip().strip("|").split("|")] for r in rows]
    cells = [r for r in cells if not all(re.fullmatch(r":?-{2,}:?", c or "---") for c in r)]
    if not cells:
        return
    width = max(len(r) for r in cells)
    table = doc.add_table(rows=len(cells), cols=width)
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    table.autofit = False
    _table_borders(table)
    _cell_margins(table)

    # 显式列宽：交给 Word 自动分配会把「电脑端」挤成两行
    widths = {3: [2.9, 4.3, 8.8], 4: [1.8, 3.6, 5.1, 5.5]}.get(width)
    if widths is None:
        widths = [16.0 / width] * width
    for j, cm in enumerate(widths):
        table.columns[j].width = Cm(cm)

    for i, row in enumerate(cells):
        tr = table.rows[i]
        tr.height = Cm(0.62)
        for j in range(width):
            text = row[j] if j < len(row) else ""
            cell = table.cell(i, j)
            cell.text = ""
            cell.width = Cm(widths[j])
            cell.vertical_alignment = 1  # center
            p = cell.paragraphs[0]
            p.alignment = WD_ALIGN_PARAGRAPH.LEFT
            p.paragraph_format.space_before = Pt(0)
            p.paragraph_format.space_after = Pt(0)
            p.paragraph_format.line_spacing = 1.15
            p.paragraph_format.first_line_indent = Pt(0)
            header = i == 0
            add_runs(p, text, base_bold=header, size=9.5,
                     color=C_BLUE if header else C_INK, east=HEI if header else SONG)
            if header:
                _shade(cell, C_HEAD_BG)
                _cell_border_bottom(cell, 8, C_BLUE)
            elif i % 2 == 0:
                _shade(cell, C_ZEBRA)
            _sort_children(cell._tc.get_or_add_tcPr(), _TC_ORDER)

    # 跨页时表头重复
    trPr = table.rows[0]._tr.get_or_add_trPr()
    th = OxmlElement("w:tblHeader")
    th.set(qn("w:val"), "true")
    trPr.append(th)
    _sort_children(table._tbl.tblPr, _TBL_ORDER)

    gap = doc.add_paragraph()
    gap.paragraph_format.space_after = Pt(4)
    gap.paragraph_format.line_spacing = 1.0


# ============================ 图片 ============================
def emf_size_emu(path):
    """从 EMR_HEADER 的 rclFrame（0.01mm）取物理尺寸，换算成 EMU。"""
    data = open(path, "rb").read(88)
    fl, ft, fr, fb = struct.unpack_from("<iiii", data, 24)
    return (round((fr - fl) / 100 * EMU_PER_MM), round((fb - ft) / 100 * EMU_PER_MM))


def add_emf_picture(doc, img_path, alt, name):
    """把 EMF 作为矢量图嵌入 docx。

    python-docx 的 add_picture 只认 png/jpeg 等位图，这里手工建 image part
    并拼 DrawingML —— Word 打开后是「图片」，双击可编辑缩放，任意放大不糊。
    """
    blob = open(img_path, "rb").read()
    cx, cy = emf_size_emu(img_path)
    ext = os.path.splitext(img_path)[1].lower()
    ctype = {".emf": "image/x-emf", ".wmf": "image/x-wmf"}.get(ext, "image/png")
    package = doc.part.package
    partname = PackURI("/word/media/%s" % os.path.basename(img_path))
    image_part = Part(partname, ctype, blob, package)
    rId = doc.part.relate_to(image_part, RT.IMAGE)

    pic_id = abs(hash(img_path)) % 100000 + 100
    xml = (
        '<w:r %s>'
        "<w:drawing>"
        '<wp:inline distT="0" distB="0" distL="0" distR="0">'
        '<wp:extent cx="%d" cy="%d"/>'
        '<wp:effectExtent l="0" t="0" r="0" b="0"/>'
        '<wp:docPr id="%d" name="%s" descr="%s"/>'
        '<wp:cNvGraphicFramePr><a:graphicFrameLocks noChangeAspect="1"/></wp:cNvGraphicFramePr>'
        "<a:graphic>"
        '<a:graphicData uri="http://schemas.openxmlformats.org/drawingml/2006/picture">'
        "<pic:pic>"
        '<pic:nvPicPr><pic:cNvPr id="%d" name="%s" descr="%s"/><pic:cNvPicPr/></pic:nvPicPr>'
        '<pic:blipFill><a:blip r:embed="%s"/><a:stretch><a:fillRect/></a:stretch></pic:blipFill>'
        '<pic:spPr><a:xfrm><a:off x="0" y="0"/><a:ext cx="%d" cy="%d"/></a:xfrm>'
        '<a:prstGeom prst="rect"><a:avLst/></a:prstGeom></pic:spPr>'
        "</pic:pic></a:graphicData></a:graphic></wp:inline></w:drawing></w:r>"
    ) % (nsdecls("w", "wp", "a", "pic", "r"), cx, cy, pic_id, name, alt,
         pic_id, name, alt, rId, cx, cy)
    return parse_xml(xml)


def add_figure(doc, md_dir, alt, rel_path):
    img_path = rel_path if os.path.isabs(rel_path) else os.path.join(md_dir, rel_path)
    if not os.path.exists(img_path):
        p = doc.add_paragraph()
        add_runs(p, "【缺图：%s】" % rel_path)
        return
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(10)
    p.paragraph_format.space_after = Pt(4)
    p.paragraph_format.line_spacing = 1.0
    p.paragraph_format.first_line_indent = Pt(0)
    p.paragraph_format.keep_with_next = True
    try:
        p._p.append(add_emf_picture(doc, img_path, alt, os.path.basename(img_path)))
    except Exception as exc:  # 兜底：退回位图
        print("  ! %s 嵌入失败（%s），改用同名 png" % (rel_path, exc))
        png = os.path.splitext(img_path)[0] + ".png"
        if os.path.exists(png):
            p.add_run().add_picture(png, width=Cm(16))
    if alt:
        cap = doc.add_paragraph()
        cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
        cap.paragraph_format.space_before = Pt(2)
        cap.paragraph_format.space_after = Pt(14)
        cap.paragraph_format.first_line_indent = Pt(0)
        run = cap.add_run(alt)
        set_run(run, size=9, color=C_MUTED)


# ============================ 封面 ============================
def _clean_cover(s):
    """把模板里的填空下划线与方括号去掉，读起来像成品而不是表格。"""
    s = re.sub(r"_{2,}", "", s)
    s = re.sub(r"[\[【]\s*([^\]】]*?)\s*[\]】]", r"\1", s)
    s = re.sub(r"\s+", " ", s)
    s = re.sub(r"(\S)\s*-\s*(\S)", r"\1 · \2", s)
    return s.strip()


def render_cover(doc, lines):
    raw = [re.sub(r"^\s*#+\s*", "", x) for x in lines if x.strip()]
    block = [x for x in raw if x.strip()]
    if not block:
        return
    title = _clean_cover(block[0])
    sub = _clean_cover(block[1]) if len(block) > 1 else ""
    rest = [_clean_cover(x) for x in block[2:]]

    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(118)
    p.paragraph_format.space_after = Pt(10)
    p.paragraph_format.first_line_indent = Pt(0)
    run = p.add_run(title)
    set_run(run, size=25, bold=True, color=C_BLUE, east=HEI)

    if sub:
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.space_after = Pt(2)
        p.paragraph_format.first_line_indent = Pt(0)
        run = p.add_run(sub)
        set_run(run, size=15, color=C_MUTED, east=HEI)
        # 副标题下方一条短的居中装饰线（靠左右缩进把边框收窄）
        rule = doc.add_paragraph()
        rule.paragraph_format.first_line_indent = Pt(0)
        rule.paragraph_format.left_indent = Cm(6.6)
        rule.paragraph_format.right_indent = Cm(6.6)
        rule.paragraph_format.space_before = Pt(12)
        rule.paragraph_format.space_after = Pt(0)
        rule.paragraph_format.line_spacing = 1.0
        _bottom_rule(rule, color=C_RULE, sz=12, space=1)

    # 信息块：浅底细框，避免封面下半页空得像没写完
    if not rest:
        return
    spacer = doc.add_paragraph()
    spacer.paragraph_format.space_before = Pt(132)
    spacer.paragraph_format.first_line_indent = Pt(0)

    box = doc.add_table(rows=1, cols=1)
    box.alignment = WD_TABLE_ALIGNMENT.CENTER
    box.autofit = False
    box.columns[0].width = Cm(13.6)
    cell = box.cell(0, 0)
    cell.width = Cm(13.6)
    _shade(cell, "FAFAFA")
    tcPr = cell._tc.get_or_add_tcPr()
    borders = OxmlElement("w:tcBorders")
    for name in ("top", "left", "bottom", "right"):
        el = OxmlElement("w:%s" % name)
        el.set(qn("w:val"), "single")
        el.set(qn("w:sz"), "4")
        el.set(qn("w:space"), "0")
        el.set(qn("w:color"), C_RULE)
        borders.append(el)
    tcPr.append(borders)
    _cell_margins(box, top=200, bottom=200, left=220, right=220)

    cell.text = ""
    for idx, line in enumerate(rest):
        p = cell.paragraphs[0] if idx == 0 else cell.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.LEFT
        p.paragraph_format.line_spacing = 1.75
        p.paragraph_format.space_before = Pt(0)
        p.paragraph_format.space_after = Pt(0)
        p.paragraph_format.first_line_indent = Pt(0)
        is_label = line.endswith("：") or line.endswith(":")
        run = p.add_run(line)
        set_run(run, size=10.5, color=C_INK, east=HEI if is_label else SONG)


# ============================ 主流程 ============================
def convert(md_path, docx_path):
    lines = open(md_path, encoding="utf-8").read().splitlines()
    md_dir = os.path.dirname(os.path.abspath(md_path))
    doc = Document()

    sec = doc.sections[0]
    sec.page_width, sec.page_height = Cm(21.0), Cm(29.7)
    sec.left_margin = sec.right_margin = Cm(2.5)
    sec.top_margin = sec.bottom_margin = Cm(2.5)
    setup_styles(doc)
    add_footer(sec, os.path.basename(md_path))

    # 封面：第一个 --- 之前
    cover_end = None
    for idx, ln in enumerate(lines):
        if ln.strip() == "---":
            cover_end = idx
            break
    if cover_end is not None:
        render_cover(doc, lines[:cover_end])
        i = cover_end + 1
    else:
        i = 0
    pending_break = cover_end is not None

    def take_break(par):
        """封面之后的第一段用「段前分页」，避免留一个空的换行段落。"""
        nonlocal pending_break
        if pending_break:
            par.paragraph_format.page_break_before = True
            pending_break = False

    while i < len(lines):
        line = lines[i]
        s = line.strip()
        if not s:
            i += 1
            continue

        m = IMG_RE.match(s)
        if m:
            add_figure(doc, md_dir, m.group("alt"), m.group("path"))
            i += 1
            continue

        if s in ("---", "***"):
            p = doc.add_paragraph()
            p.paragraph_format.first_line_indent = Pt(0)
            _bottom_rule(p, color=C_RULE, sz=6, space=1)
            i += 1
            continue

        if s.startswith("```"):
            lang = s[3:].strip()
            block = []
            i += 1
            while i < len(lines) and not lines[i].strip().startswith("```"):
                block.append(lines[i])
                i += 1
            i += 1
            code = doc.add_paragraph()
            code.paragraph_format.first_line_indent = Pt(0)
            code.paragraph_format.left_indent = Cm(0.5)
            code.paragraph_format.line_spacing = 1.15
            run = code.add_run("\n".join(block))
            set_run(run, size=8.5, color=C_SUB, east=SONG, latin="Consolas")
            continue

        if s.startswith("|") and i + 1 < len(lines) and lines[i + 1].strip().startswith("|"):
            rows = []
            while i < len(lines) and lines[i].strip().startswith("|"):
                rows.append(lines[i])
                i += 1
            add_table(doc, rows)
            continue

        # 表题：**表 1　……**
        if re.match(r"^\*\*表\s*\d", s):
            p = doc.add_paragraph()
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            p.paragraph_format.space_before = Pt(10)
            p.paragraph_format.space_after = Pt(4)
            p.paragraph_format.first_line_indent = Pt(0)
            p.paragraph_format.keep_with_next = True
            run = p.add_run(s.strip("*"))
            set_run(run, size=9.5, bold=True, color=C_INK, east=HEI)
            i += 1
            continue

        m = re.match(r"^(#{1,4})\s+(.*)$", s)
        if m:
            level = len(m.group(1))
            text = m.group(2).replace("**", "")
            h = doc.add_heading("", level=min(level, 3))
            take_break(h)
            run = h.add_run(text)
            _apply_font(run._element, HEI, LATIN)
            if level == 1:
                _bottom_rule(h, color=C_RULE, sz=6, space=6)
            i += 1
            continue

        if s.startswith(">"):
            p = doc.add_paragraph()
            p.paragraph_format.left_indent = Cm(0.6)
            p.paragraph_format.first_line_indent = Pt(0)
            add_runs(p, s.lstrip("> ").strip())
            for r in p.runs:
                r.italic = True
            i += 1
            continue

        m = re.match(r"^[-*]\s+(.*)$", s)
        if m:
            p = doc.add_paragraph(style="List Bullet")
            p.paragraph_format.first_line_indent = Pt(0)
            p.paragraph_format.left_indent = Cm(0.74)
            p.paragraph_format.space_after = Pt(3)
            p.paragraph_format.line_spacing = 1.45
            add_runs(p, m.group(1))
            i += 1
            continue

        # 有序列表：手写序号，不依赖 Word 的自动编号（跨版本易被重置为全 1）
        m = re.match(r"^(\d+)\.\s+(.*)$", s)
        if m:
            p = doc.add_paragraph()
            p.paragraph_format.first_line_indent = Pt(0)
            p.paragraph_format.left_indent = Cm(0.74)
            p.paragraph_format.space_after = Pt(3)
            p.paragraph_format.line_spacing = 1.45
            num = p.add_run(m.group(1) + ".  ")
            set_run(num, color=C_BLUE, bold=True)
            add_runs(p, m.group(2))
            i += 1
            continue

        p = doc.add_paragraph()
        take_break(p)
        p.paragraph_format.first_line_indent = Pt(BODY_PT * 2)  # 首行缩进两字
        add_runs(p, s)
        i += 1

    doc.save(docx_path)
    print(f"OK {docx_path}")


if __name__ == "__main__":
    convert(sys.argv[1], sys.argv[2])
