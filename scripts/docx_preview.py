"""把生成的 .docx 反向渲染成 HTML 预览，用来肉眼核对排版。

为什么不是把 Markdown 转 HTML：那样只能验证 md 写得对不对，
验证不了 Word 里真实的字号、缩进、表格边框和图注位置。
这里直接读 docx 的段落 / 表格 / 图片（含字号、颜色、对齐、缩进），
按 A4 页面比例还原，图片用同目录下的同名 .png 代替 EMF（浏览器不认 EMF）。

用法：python scripts/docx_preview.py docs/xxx.docx docs/figures
"""
import html
import os
import sys

from docx import Document
from docx.oxml.ns import qn
from docx.table import Table
from docx.text.paragraph import Paragraph

PT2PX = 1.3333
INK = "000000"


def _emit_runs(p):
    out = []
    for r in p.runs:
        if not r.text:
            continue
        size = r.font.size.pt if r.font.size else None
        color = r.font.color.rgb if (r.font.color and r.font.color.type is not None) else None
        css = []
        if size:
            css.append("font-size:%.2fpt" % size)
        if r.bold:
            css.append("font-weight:700")
        if r.italic:
            css.append("font-style:italic")
        if color:
            try:
                hexstr = "%02X%02X%02X" % (color[0], color[1], color[2])
            except Exception:
                hexstr = str(color)
            css.append("color:#%s" % hexstr)
        rPr = r._element.rPr
        if rPr is not None:
            rf = rPr.find(qn("w:rFonts"))
            if rf is not None and rf.get(qn("w:eastAsia")):
                css.append("font-family:'%s'" % rf.get(qn("w:eastAsia")))
        out.append('<span style="%s">%s</span>' % (";".join(css), html.escape(r.text)))
    return "".join(out)


def _para_css(p, style_name):
    css = []
    pf = p.paragraph_format
    if pf.first_line_indent is not None:
        css.append("text-indent:%.2fpt" % pf.first_line_indent.pt)
    if pf.left_indent is not None:
        css.append("margin-left:%.2fpt" % pf.left_indent.pt)
    if pf.space_before is not None:
        css.append("margin-top:%.2fpt" % pf.space_before.pt)
    if pf.space_after is not None:
        css.append("margin-bottom:%.2fpt" % pf.space_after.pt)
    if pf.line_spacing:
        css.append("line-height:%.2f" % float(pf.line_spacing))
    if p.alignment is not None:
        css.append({0: "text-align:left", 1: "text-align:center",
                    2: "text-align:right", 3: "text-align:justify"}.get(int(p.alignment), ""))
    return ";".join([c for c in css if c])


def _figure_html(p, figures_dir):
    blip = p._p.findall(".//" + qn("a:blip"))
    if not blip:
        return None
    rid = blip[0].get(qn("r:embed"))
    part = p.part.related_parts[rid]
    base = os.path.basename(str(part.partname))
    png = os.path.join(figures_dir, os.path.splitext(base)[0] + ".png")
    if not os.path.exists(png):
        return None
    return '<div class="fig"><img src="%s" style="width:16cm"></div>' % os.path.abspath(png).replace("\\", "/")


def _table_html(t):
    # 单格单行 = 封面信息框，按 div 还原成一整块，而不是三线表
    if len(t.rows) == 1 and len(t.columns) == 1:
        cell = t.cell(0, 0)
        inner = "<br>".join(_emit_runs(p) for p in cell.paragraphs if p.text.strip())
        return '<div class="cbox">%s</div>' % inner
    rows = []
    ws = []
    for j, col in enumerate(t.columns):
        w = col.width
        if w is None and len(t.rows):
            w = t.rows[0].cells[j].width
        ws.append(w.cm if w is not None else None)
    colgroup = ""
    if ws and all(ws):
        colgroup = "<colgroup>%s</colgroup>" % "".join('<col style="width:%.2fcm">' % w for w in ws)
    for i, row in enumerate(t.rows):
        cells = []
        for cell in row.cells:
            txt = "<br>".join(_emit_runs(p) for p in cell.paragraphs if p.text.strip())
            cells.append("<t%s>%s</t%s>" % ("h" if i == 0 else "d", txt, "h" if i == 0 else "d"))
        rows.append("<tr>%s</tr>" % "".join(cells))
    return "<table>%s%s</table>" % (colgroup, "".join(rows))


HEAD = """<!doctype html><meta charset="utf-8">
<style>
  body { margin:0; padding:24px 0; background:#E9EDF3;
         font-family:"黑体","SimHei",sans-serif; color:#%s; }
  .sheet { width:21cm; min-height:29.7cm; background:#fff; margin:0 auto 18px;
           padding:2.5cm; box-sizing:border-box; box-shadow:0 2px 10px rgba(20,40,70,.14); }
  p { margin:0; text-align:justify; }
  h1 { font-family:"黑体"; border-bottom:1pt solid #BFBFBF; padding-bottom:3pt; }
  .cbox { width:13.6cm; margin:96pt auto 0; border:.5pt solid #BFBFBF; background:#FAFAFA;
          padding:14pt 16pt; box-sizing:border-box; line-height:1.75; font-size:10.5pt; }
  .fig { text-align:center; margin:10pt 0 4pt; }
  .fig img { width:16cm; border:0; }
  table { width:100%%; border-collapse:collapse; margin:6pt 0 10pt; table-layout:fixed;
          border-top:1.5pt solid #000; border-bottom:1.5pt solid #000; }
  th, td { font-size:9.5pt; padding:4pt 5pt; text-align:left; vertical-align:middle;
           border-bottom:.5pt solid #BFBFBF; }
  th { background:#F2F2F2; color:#000; font-family:"黑体"; font-weight:700;
       border-bottom:.75pt solid #000; }
  tr:nth-child(even) td { background:#FAFAFA; }
  .cover { text-align:center; }
  .note { width:21cm; margin:0 auto 10px; font:12px/1.6 system-ui;
          color:#5B6472; text-align:center; }
</style>
""" % INK


def convert(docx_path, figures_dir, out_html):
    doc = Document(docx_path)
    pages = [[]]
    for child in doc.element.body.iterchildren():
        if child.tag == qn("w:p"):
            p = Paragraph(child, doc)
            # 分页符：把当前页收尾，开新页
            page_break = bool(child.findall(".//" + qn("w:br"))) and any(
                br.get(qn("w:type")) == "page" for br in child.findall(".//" + qn("w:br"))
            )
            if p.paragraph_format.page_break_before:
                if pages[-1]:
                    pages.append([])
                page_break = False
            h = _figure_html(p, figures_dir)
            if h:
                pages[-1].append(h)
                continue
            if not p.text.strip():
                if page_break:
                    pages.append([])
                    continue
                pages[-1].append('<p style="margin-top:6pt"></p>')
                continue
            name = p.style.name if p.style is not None else ""
            css = _para_css(p, name)
            if name.startswith("Heading"):
                lvl = int(name.split()[-1])
                tag = "h%d" % min(lvl, 3)
                pages[-1].append("<%s style=\"%s\">%s</%s>" % (tag, css, _emit_runs(p), tag))
            else:
                pages[-1].append("<p style=\"%s\">%s</p>" % (css, _emit_runs(p)))
            if page_break:
                pages.append([])
        elif child.tag == qn("w:tbl"):
            pages[-1].append(_table_html(Table(child, doc)))
    sheets = "".join('<div class="sheet">%s</div>' % "\n".join(pg) for pg in pages if pg)
    doc_html = HEAD + '<div class="note">以下为 docx 的反向渲染预览，用于核对版式；分页按 Word 的分页符还原，' \
        '最终以 Word 打开为准</div>' + sheets
    open(out_html, "w", encoding="utf-8").write(doc_html)
    print("OK", out_html, "pages=%d" % len([pg for pg in pages if pg]))


if __name__ == "__main__":
    convert(sys.argv[1], sys.argv[2], sys.argv[3])
