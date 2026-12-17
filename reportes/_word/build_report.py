#!/usr/bin/env python3
"""Lay out a report (.qmd) in the Word template for technical reports of the CGIAR Accelerator
on Digital Transformation ("Draft template for technical reports V1", .dotx).

Usage, from reportes/:
    python3 _word/build_report.py <report.qmd> <template.dotx> [output.docx]

Without an output path it writes _output/<report folder>/<name>.docx. The template is not in
this repository: pass its path. Needs PyYAML and Pillow. See "Word version" in README.md.
"""
import os
import re
import shutil
import sys
import tempfile
import zipfile
from xml.sax.saxutils import escape

import yaml
from PIL import Image

if len(sys.argv) not in (3, 4):
    sys.exit(__doc__)
REPORTES = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
QMD = os.path.abspath(sys.argv[1])
OUT = (os.path.abspath(sys.argv[3]) if len(sys.argv) == 4 else
       os.path.join(REPORTES, "_output", os.path.basename(os.path.dirname(QMD)),
                    os.path.splitext(os.path.basename(QMD))[0] + ".docx"))
_tmp = tempfile.TemporaryDirectory()
TPL = os.path.join(_tmp.name, "plantilla")
BUILD = os.path.join(_tmp.name, "build")
zipfile.ZipFile(sys.argv[2]).extractall(TPL)
QDIR = os.path.dirname(QMD)

# ---------------------------------------------------------------- geometry (twips)
L = 417                      # left indent of the content (same as the template's title)
TEXT_W = 12240 - 360 - 720   # width between the margins
CW = TEXT_W - L              # usable width in one column
COL_W, COL_SP = 5550, 60     # body columns
COLTXT = COL_W - L           # usable width inside a column
INFO_W, INFO_SP = 3750, 70   # INFO column
EMU = 635                    # EMU per twip

VERDE, AZUL, TIERRA = "5C9A3C", "0B5A8A", "C4622D"   # colors of the report's chart
T_VERDE = "033529"                                   # dark green of the template


# ---------------------------------------------------------------- source: qmd + variables
raw = open(QMD, encoding="utf8").read()
_, fm_txt, body_txt = raw.split("---\n", 2)
VARS = yaml.safe_load(open(os.path.join(REPORTES, "_variables.yml"), encoding="utf8"))
META = yaml.safe_load(fm_txt)


def lookup(tree, dotted):
    cur = tree
    for k in dotted.split("."):
        cur = cur[k] if k in cur else cur[{"yes": True, "no": False}.get(k, k)]
    return str(cur)


def resolve(s):
    for _ in range(4):
        s2 = re.sub(r"\{\{<\s*var\s+([\w.-]+)\s*>\}\}", lambda m: lookup(VARS, m.group(1)), s)
        s2 = re.sub(r"\{\{<\s*meta\s+([\w.-]+)\s*>\}\}", lambda m: lookup(META, m.group(1)), s2)
        if s2 == s:
            break
        s = s2
    assert "{{<" not in s, s[s.index("{{<"):][:80]
    return s


def include(m):
    return open(os.path.join(REPORTES, m.group(1).lstrip("/")), encoding="utf8").read()


body_txt = re.sub(r"\{\{<\s*include\s+(\S+)\s*>\}\}", include, body_txt)
body_txt = resolve(body_txt)


# ---------------------------------------------------------------- package resources
rels = []          # (rId, type, target, external)
_rid = [100]
media = []         # (source, name in word/media)
_docpr = [500]
num_xml = []       # <w:num> extra
_numid = [40]
NUM_HEAD, ABS_OL, NUM_UL = 30, 21, 31


def new_rid():
    _rid[0] += 1
    return "rId%d" % _rid[0]


_links = {}


def link_rid(url):
    if url not in _links:
        _links[url] = new_rid()
        rels.append((_links[url], "hyperlink", url, True))
    return _links[url]


def new_ol():
    _numid[0] += 1
    n = _numid[0]
    num_xml.append(
        '<w:num w:numId="%d"><w:abstractNumId w:val="%d"/><w:lvlOverride w:ilvl="0">'
        '<w:startOverride w:val="1"/></w:lvlOverride></w:num>' % (n, ABS_OL))
    return n


# ---------------------------------------------------------------- XML pieces
def rpr(b=False, i=False, sz=None, font=None, color=None, sup=False, style=None):
    x = ""
    if style:
        x += '<w:rStyle w:val="%s"/>' % style
    if font:
        x += '<w:rFonts w:ascii="{0}" w:eastAsia="{0}" w:hAnsi="{0}" w:cs="{0}"/>'.format(font)
    if b:
        x += "<w:b/><w:bCs/>"
    if i:
        x += "<w:i/><w:iCs/>"
    if color:
        x += '<w:color w:val="%s"/>' % color
    if sz:
        x += '<w:sz w:val="%d"/><w:szCs w:val="%d"/>' % (sz, sz)
    if sup:
        x += '<w:vertAlign w:val="superscript"/>'
    return "<w:rPr>%s</w:rPr>" % x if x else ""


def run(text, **kw):
    return '<w:r>%s<w:t xml:space="preserve">%s</w:t></w:r>' % (rpr(**kw), escape(text))


def ppr(style=None, keep_next=False, keep_lines=False, num=None, border=None, tabs=None,
        before=None, after=None, line=None, line_rule="auto", left=None, right=None,
        hanging=None, first=None, jc=None, mark=None, sect=None):
    x = ""
    if style:
        x += '<w:pStyle w:val="%s"/>' % style
    if keep_next:
        x += "<w:keepNext/>"
    if keep_lines:
        x += "<w:keepLines/>"
    if num:
        x += '<w:numPr><w:ilvl w:val="%d"/><w:numId w:val="%d"/></w:numPr>' % (num[1], num[0])
    if border:
        side, color = border
        x += ('<w:pBdr><w:%s w:val="single" w:sz="4" w:space="5" w:color="%s"/></w:pBdr>'
              % (side, color))
    if tabs:
        x += "<w:tabs>%s</w:tabs>" % "".join(
            '<w:tab w:val="left" w:pos="%d"/>' % t for t in tabs)
    sp = ""
    if before is not None:
        sp += ' w:before="%d"' % before
    if after is not None:
        sp += ' w:after="%d"' % after
    if line is not None:
        sp += ' w:line="%d" w:lineRule="%s"' % (line, line_rule)
    if sp:
        x += "<w:spacing%s/>" % sp
    ind = ""
    if left is not None:
        ind += ' w:left="%d"' % left
    if right is not None:
        ind += ' w:right="%d"' % right
    if hanging is not None:
        ind += ' w:hanging="%d"' % hanging
    if first is not None:
        ind += ' w:firstLine="%d"' % first
    if ind:
        x += "<w:ind%s/>" % ind
    if jc:
        x += '<w:jc w:val="%s"/>' % jc
    if mark:
        x += mark
    if sect:
        x += sect
    return "<w:pPr>%s</w:pPr>" % x


def para(runs, **kw):
    return "<w:p>%s%s</w:p>" % (ppr(**kw), runs)


def smartq(s):
    s = re.sub(r'(^|[\s(\[—–])"', "\\1\u201c", s)
    s = s.replace('"', "\u201d")
    s = re.sub(r"(^|[\s(\[])'", "\\1\u2018", s)
    return s.replace("'", "\u2019")


FIG, TBL = {}, {}
TOKEN = re.compile(
    r"`@(fig-[\w-]+)`\{=typst\}|@(fig-[\w-]+)|@(tbl-[\w-]+)|\[([^\]]+)\]\(([^)\s]+)\)"
    r"|\*\*(.+?)\*\*|\*(.+?)\*|`([^`]+)`")


def inline(text, _top=True, **base):
    """Inline Markdown -> Word runs."""
    if _top:
        text = smartq(" ".join(text.split()))
    out, pos = [], 0
    for m in TOKEN.finditer(text):
        if m.start() > pos:
            out.append(run(text[pos:m.start()], **base))
        if m.group(1) or m.group(2):
            out.append(run("Figure %d" % FIG[m.group(1) or m.group(2)], **base))
        elif m.group(3):
            out.append(run("Table %d" % TBL[m.group(3)], **base))
        elif m.group(4):
            kw = dict(base)
            kw["style"] = "Hyperlink"
            out.append('<w:hyperlink r:id="%s" w:history="1">%s</w:hyperlink>'
                       % (link_rid(m.group(5)), run(m.group(4), **kw)))
        elif m.group(6):
            out.append(inline(m.group(6), _top=False, **dict(base, b=True)))
        elif m.group(7):
            out.append(inline(m.group(7), _top=False, **dict(base, i=True)))
        else:
            kw = dict(base, font="Courier New")
            kw["sz"] = base.get("sz", 20) - 2
            out.append(run(m.group(8), **kw))
        pos = m.end()
    if pos < len(text):
        out.append(run(text[pos:], **base))
    return "".join(out)


def sect_pr(cols=1, first=False, kind="continuous", info=False):
    x = "<w:sectPr>"
    if first:
        x += ('<w:headerReference w:type="default" r:id="rId12"/>'
              '<w:footerReference w:type="default" r:id="rId13"/>'
              '<w:headerReference w:type="first" r:id="rId10"/>'
              '<w:footerReference w:type="first" r:id="rId11"/>')
    x += '<w:type w:val="%s"/>' % kind
    x += ('<w:pgSz w:w="12240" w:h="15840"/><w:pgMar w:top="1940" w:right="720" w:bottom="1620" '
          'w:left="360" w:header="796" w:footer="830" w:gutter="0"/>')
    if first:
        x += '<w:pgNumType w:start="1"/>'
    if info:
        x += ('<w:cols w:num="2" w:space="%d" w:equalWidth="0"><w:col w:w="%d" w:space="%d"/>'
              '<w:col w:w="%d"/></w:cols>' % (INFO_SP, INFO_W, INFO_SP, TEXT_W - INFO_W - INFO_SP))
    elif cols == 2:
        x += ('<w:cols w:num="2" w:space="%d" w:equalWidth="0"><w:col w:w="%d" w:space="%d"/>'
              '<w:col w:w="%d"/></w:cols>' % (COL_SP, COL_W, COL_SP, COL_W))
    else:
        x += '<w:cols w:space="720"/>'
    if first:
        x += "<w:titlePg/>"
    return x + '<w:docGrid w:linePitch="299"/></w:sectPr>'


def sect_break(sect, after=0):
    """Minimal paragraph that closes a section."""
    return ('<w:p><w:pPr><w:spacing w:before="0" w:after="%d" w:line="20" w:lineRule="exact"/>'
            '<w:rPr><w:sz w:val="2"/></w:rPr>%s</w:pPr></w:p>' % (after, sect))


def body_p(text, left=L, after=110, **base):
    return para(inline(text, **base), style="BodyText", before=0, after=after, line=264, left=left)


def heading(text, level, numbered):
    if level == 1:
        if numbered:
            return para(run(text), style="Heading1", keep_next=True, keep_lines=True,
                        num=(NUM_HEAD, 0), before=280, after=100, left=L + 360, hanging=360)
        return para(run(text), style="Heading1", keep_next=True, keep_lines=True,
                    before=280, after=100, left=L, first=0)
    if level == 2:
        if numbered:
            return para(run(text), style="Heading2", keep_next=True, keep_lines=True,
                        num=(NUM_HEAD, 1), before=200, after=70, left=L + 480, hanging=480)
        return para(run(text), style="Heading2", keep_next=True, keep_lines=True,
                    before=220, after=70, left=L, first=0)
    return para(run(text), style="Heading3", keep_next=True, keep_lines=True,
                before=160, after=50, left=L)


def list_items(items, ordered):
    num = (new_ol(), 0) if ordered else (NUM_UL, 0)
    out = []
    short = sum(len(it) for it in items) < 420
    for k, it in enumerate(items):
        out.append(para(inline(it, sz=20), style="ListParagraph", num=num, before=0,
                        keep_next=short and k < len(items) - 1,
                        after=110 if k == len(items) - 1 else 50, line=264,
                        left=L + 360, hanging=300, jc="left"))
    return out


def picture(path, width_tw, alt, frame):
    name = "report-%s" % os.path.basename(path)
    rid = new_rid()
    media.append((path, name))
    rels.append((rid, "image", "media/" + name, False))
    w, h = Image.open(path).size
    cx = int(width_tw * EMU)
    cy = int(cx * h / w)
    _docpr[0] += 1
    n = _docpr[0]
    ln = ('<a:ln w="6350"><a:solidFill><a:srgbClr val="BFBFBF"/></a:solidFill></a:ln>'
          if frame else "")
    A = "http://schemas.openxmlformats.org/drawingml/2006/main"
    PIC = "http://schemas.openxmlformats.org/drawingml/2006/picture"
    return (
        '<w:r><w:rPr><w:noProof/></w:rPr><w:drawing><wp:inline distT="0" distB="0" distL="0" '
        'distR="0"><wp:extent cx="{cx}" cy="{cy}"/><wp:effectExtent l="0" t="0" r="0" b="0"/>'
        '<wp:docPr id="{n}" name="Picture {n}" descr="{alt}"/><wp:cNvGraphicFramePr>'
        '<a:graphicFrameLocks xmlns:a="{A}" noChangeAspect="1"/></wp:cNvGraphicFramePr>'
        '<a:graphic xmlns:a="{A}"><a:graphicData uri="{PIC}"><pic:pic xmlns:pic="{PIC}">'
        '<pic:nvPicPr><pic:cNvPr id="{n}" name="{name}"/><pic:cNvPicPr/></pic:nvPicPr>'
        '<pic:blipFill><a:blip r:embed="{rid}"/><a:stretch><a:fillRect/></a:stretch>'
        '</pic:blipFill><pic:spPr><a:xfrm><a:off x="0" y="0"/><a:ext cx="{cx}" cy="{cy}"/>'
        '</a:xfrm><a:prstGeom prst="rect"><a:avLst/></a:prstGeom>{ln}</pic:spPr></pic:pic>'
        '</a:graphicData></a:graphic></wp:inline></w:drawing></w:r>'
    ).format(cx=cx, cy=cy, n=n, alt=escape(alt, {'"': "&quot;"}), A=A, PIC=PIC,
             name=escape(name), rid=rid, ln=ln)


def figure(blk, wide):
    path = os.path.join(QDIR, blk["img"])
    is_shot = path.endswith(".png") if blk.get("frame") is None else blk["frame"]
    if blk.get("frame") is None:
        width = (CW if is_shot else 8400) if wide else COLTXT
    else:
        width = int((CW if wide else COLTXT) * blk.get("scale", 1.0))
    cap = "Figure %d: %s" % (blk["n"], blk["caption"])
    return [
        para(picture(path, width, blk["caption"], is_shot), style="BodyText", keep_next=True,
             before=80, after=70, left=L, jc="center"),
        para(inline(cap, sz=18), style="Subtitle", before=0, after=200, left=L, jc="center"),
    ]


def cell(runs, w, fill=None, jc=None, before=80, after=40, extra="", keep=False):
    shd = '<w:shd w:val="clear" w:color="auto" w:fill="%s"/>' % fill if fill else ""
    return ('<w:tc><w:tcPr><w:tcW w:w="%d" w:type="dxa"/>%s%s</w:tcPr>%s</w:tc>'
            % (w, shd, extra, para(runs, before=before, after=after, jc=jc, keep_next=keep)))


def col_widths(header, rows, aligns, total):
    n = len(header)
    numeric = [a == "right" for a in aligns]
    fixed = [max(1150, 105 * len(header[k]) + 260) if numeric[k] else 0 for k in range(n)]
    rest = total - sum(fixed)
    weight = [0 if numeric[k] else
              max(12, min(46, max(len(r[k]) for r in rows + [header]))) for k in range(n)]
    ws = [fixed[k] if numeric[k] else int(rest * weight[k] / sum(weight)) for k in range(n)]
    ws[weight.index(max(weight))] += total - sum(ws)
    return ws


def table(blk, total, ind):
    header, rows, aligns = blk["header"], blk["rows"], blk["aligns"]
    if blk.get("widths"):
        ws = [int(total * w / sum(blk["widths"])) for w in blk["widths"]]
        ws[-1] += total - sum(ws)
    else:
        ws = col_widths(header, rows, aligns, total)
    x = ('<w:tbl><w:tblPr><w:tblStyle w:val="CGIAR"/><w:tblW w:w="%d" w:type="dxa"/>'
         '<w:tblInd w:w="%d" w:type="dxa"/><w:tblBorders><w:bottom w:val="single" w:sz="4" '
         'w:space="0" w:color="000000"/></w:tblBorders><w:tblLayout w:type="fixed"/>'
         '<w:tblLook w:val="04A0" w:firstRow="1" w:lastRow="0" w:firstColumn="1" '
         'w:lastColumn="0" w:noHBand="0" w:noVBand="1"/></w:tblPr><w:tblGrid>%s</w:tblGrid>'
         % (total, ind, "".join('<w:gridCol w:w="%d"/>' % w for w in ws)))
    x += ('<w:tr><w:trPr><w:cantSplit/><w:tblHeader/><w:cnfStyle w:val="100000000000" '
          'w:firstRow="1" w:lastRow="0" w:firstColumn="0" w:lastColumn="0" w:oddVBand="0" '
          'w:evenVBand="0" w:oddHBand="0" w:evenHBand="0" w:firstRowFirstColumn="0" '
          'w:firstRowLastColumn="0" w:lastRowFirstColumn="0" w:lastRowLastColumn="0"/></w:trPr>')
    for k, h in enumerate(header):
        x += cell(inline(h, font="Arial", b=True, sz=18, color="FFFFFF"), ws[k], fill=T_VERDE,
                  jc=aligns[k], before=110, after=110, keep=True)
    x += "</w:tr>"
    small = len(rows) <= 9
    for ri, r in enumerate(rows):
        x += "<w:tr><w:trPr><w:cantSplit/></w:trPr>"
        for k, c in enumerate(r):
            x += cell(inline(c, font="Arial", sz=18, color="000000"), ws[k], jc=aligns[k],
                      keep=small and ri < len(rows) - 1)
        x += "</w:tr>"
    return x + "</w:tbl>"


def table_block(blk, annex):
    two_num = len(blk["header"]) == 2 and blk["aligns"][1] == "right"
    out = []
    if blk.get("caption"):
        total = 6200 if two_num else CW
        ind = L + (CW - total) // 2
        title = "Table %d. %s" % (blk["n"], blk["caption"].rstrip("."))
        out.append(para(inline(title, font="Arial", b=True, sz=24), keep_next=True, before=200,
                        after=110, left=L, jc="center"))
    else:
        total = 5600 if two_num else (CW if annex else COLTXT)
        ind = L
    out.append(table(blk, total, ind))
    if annex:
        out.append(para("", style="BodyText", before=0, after=60, line=120, line_rule="exact"))
    return out


def cards(pairs):
    n = len(pairs)
    w = COLTXT // n
    edge = ('<w:tcBorders>' + "".join(
        '<w:%s w:val="single" w:sz="18" w:space="0" w:color="FFFFFF"/>' % s
        for s in ("left", "right")) + "</w:tcBorders>")
    x = ('<w:tbl><w:tblPr><w:tblW w:w="%d" w:type="dxa"/><w:tblInd w:w="%d" w:type="dxa"/>'
         '<w:tblLayout w:type="fixed"/><w:tblCellMar><w:left w:w="100" w:type="dxa"/>'
         '<w:right w:w="100" w:type="dxa"/></w:tblCellMar></w:tblPr><w:tblGrid>%s</w:tblGrid>'
         '<w:tr><w:trPr><w:cantSplit/></w:trPr>' % (w * n, L, '<w:gridCol w:w="%d"/>' % w * n))
    for value, label in pairs:
        x += ('<w:tc><w:tcPr><w:tcW w:w="%d" w:type="dxa"/>%s<w:shd w:val="clear" w:color="auto" '
              'w:fill="F2F2F2"/></w:tcPr>%s%s</w:tc>'
              % (w, edge,
                 para(run(value, font="Arial", b=True, sz=34, color=T_VERDE), before=90, after=20),
                 para(inline(label, font="Arial", sz=16, color="000000"), before=0, after=90)))
    x += "</w:tr></w:tbl>"
    return [x, para("", style="BodyText", before=0, after=110, line=120, line_rule="exact")]


def bars(blk, width):
    """100% stacked bars: a one-row table per bar, inside one cell that does not split across
    pages (title, bars and legend stay together)."""
    colors = (VERDE, AZUL, TIERRA)
    inner = para(run("Trust in AI-generated conclusions (% of answers)", font="Arial", b=True,
                     sz=17), before=60, after=50)
    for label, vals in blk["rows"]:
        inner += para(run(label, font="Arial", sz=16), before=50, after=20)
        ws = [int(width * v / sum(vals)) for v in vals]
        ws[1] += width - sum(ws)
        x = ('<w:tbl><w:tblPr><w:tblW w:w="%d" w:type="dxa"/><w:tblInd w:w="0" w:type="dxa"/>'
             '<w:tblBorders><w:insideV w:val="single" w:sz="12" w:space="0" w:color="FFFFFF"/>'
             '</w:tblBorders><w:tblLayout w:type="fixed"/><w:tblCellMar><w:left w:w="0" '
             'w:type="dxa"/><w:right w:w="0" w:type="dxa"/></w:tblCellMar></w:tblPr><w:tblGrid>%s'
             '</w:tblGrid><w:tr><w:trPr><w:cantSplit/><w:trHeight w:val="340" w:hRule="exact"/>'
             '</w:trPr>' % (width, "".join('<w:gridCol w:w="%d"/>' % w for w in ws)))
        for w, v, c in zip(ws, vals, colors):
            txt = "%d%%" % v if v >= 9 else ""
            x += cell(run(txt, font="Arial", b=True, sz=16, color="FFFFFF"), w, fill=c,
                      jc="center", before=0, after=0, extra='<w:vAlign w:val="center"/>')
        inner += x + "</w:tr></w:tbl>"
    legend = ""
    for name, c in zip(blk["cats"], colors):
        legend += run("\u25a0 ", font="Arial", sz=18, color=c) + run(name + "     ", font="Arial",
                                                                       sz=16)
    inner += para(legend, before=90, after=40)
    outer = ('<w:tbl><w:tblPr><w:tblW w:w="%d" w:type="dxa"/><w:tblInd w:w="%d" w:type="dxa"/>'
             '<w:tblLayout w:type="fixed"/><w:tblCellMar><w:left w:w="0" w:type="dxa"/>'
             '<w:right w:w="0" w:type="dxa"/></w:tblCellMar></w:tblPr><w:tblGrid>'
             '<w:gridCol w:w="%d"/></w:tblGrid><w:tr><w:trPr><w:cantSplit/></w:trPr><w:tc><w:tcPr>'
             '<w:tcW w:w="%d" w:type="dxa"/></w:tcPr>%s</w:tc></w:tr></w:tbl>'
             % (width, L, width, width, inner))
    return [outer, para("", style="BodyText", before=0, after=110, line=120, line_rule="exact")]


# ---------------------------------------------------------------- body parser
def parse(txt):
    lines = txt.split("\n")
    blocks, i, n = [], 0, len(lines)
    while i < n:
        ln = lines[i]
        if not ln.strip():
            i += 1
            continue
        if ln.startswith("```{=typst}"):
            j = i + 1
            while not lines[j].startswith("```"):
                j += 1
            blocks.append(typst("\n".join(lines[i + 1:j])))
            i = j + 1
            continue
        mi = re.match(r"!\[(.*)\]\(([^)\s]+)\)\{#(fig-[\w-]+)([^}]*)\}\s*$", ln)
        if mi:
            at = mi.group(4)
            sc = re.search(r"scale=([\d.]+)", at)
            blocks.append({"t": "fig", "img": mi.group(2), "caption": mi.group(1),
                           "wide": ".wide" in at, "frame": ".frame" in at, "id": mi.group(3),
                           "scale": float(sc.group(1)) if sc else 1.0})
            i += 1
            continue
        m = re.match(r"(#+)\s+(.*?)(\s*\{\.unnumbered\})?\s*$", ln)
        if m:
            blocks.append({"t": "h", "level": len(m.group(1)), "text": smartq(m.group(2)),
                           "numbered": not m.group(3)})
            i += 1
            continue
        if ln.startswith("|"):
            j = i
            while j < n and lines[j].startswith("|"):
                j += 1
            rows = [[c.strip() for c in r.strip().strip("|").split("|")] for r in lines[i:j]]
            aligns = ["right" if c.endswith(":") else "left" for c in rows[1]]
            blk = {"t": "table", "header": rows[0], "rows": rows[2:], "aligns": aligns}
            k = j
            while k < n and not lines[k].strip():
                k += 1
            if k < n and lines[k].startswith(": "):
                mc = re.match(r": (.*?)\s*\{#(tbl-[\w-]+)([^}]*)\}\s*$", lines[k])
                blk["caption"], blk["id"] = mc.group(1), mc.group(2)
                mw = re.search(r'widths="([\d, ]+)"', mc.group(3))
                if mw:
                    blk["widths"] = [int(v) for v in mw.group(1).split(",")]
                j = k + 1
            blocks.append(blk)
            i = j
            continue
        mo = re.match(r"(\d+\.|-)\s+(.*)", ln)
        if mo:
            ordered, items = mo.group(1) != "-", []
            while i < n and lines[i].strip():
                mi = re.match(r"(\d+\.|-)\s+(.*)", lines[i])
                if mi:
                    items.append(mi.group(2))
                else:
                    items[-1] += " " + lines[i].strip()
                i += 1
            kind = "ol" if ordered else "ul"
            if kind == "ul" and blocks and blocks[-1]["t"] == "ul":
                blocks[-1]["items"].extend(items)
            else:
                blocks.append({"t": kind, "items": items})
            continue
        j = i
        while j < n and lines[j].strip() and not lines[j].startswith(("```", "|", "#")):
            j += 1
        blocks.append({"t": "p", "text": " ".join(lines[i:j])})
        i = j
    return blocks


def typst(src):
    if "#cierre-aqui" in src:
        return {"t": "closing"}
    if "#cifras" in src:
        return {"t": "cards", "pairs": re.findall(r'\("([^"]*)",\s*"([^"]*)"\)', src)}
    if "#barras-proporcion" in src:
        rows = [(lab, [int(v) for v in vals.split(",")])
                for lab, vals in re.findall(r'\("([^"]+)",\s*\(\s*([\d\s,]+?)\s*\)\)', src)]
        cats = re.search(r'\(("Yes"[^)]*)\)', src).group(1)
        return {"t": "bars", "rows": rows, "cats": re.findall(r'"([^"]+)"', cats)}
    img = re.search(r'image\("([^"]+)"', src).group(1)
    wide = "#figura-ancha" in src
    cap = re.search(r"caption:\s*\[(.*)\],?\s*$" if not wide else r"^\s*\[(.*)\],?\s*$", src,
                    flags=re.M).group(1)
    lab = re.search(r'etiqueta:\s*"([\w-]+)"|<(fig-[\w-]+)>', src)
    return {"t": "fig", "img": img, "caption": cap, "wide": wide,
            "id": (lab.group(1) or lab.group(2)) if lab else None}


blocks = parse(body_txt)
nf = nt = 0
for b in blocks:
    if b["t"] == "fig":
        nf += 1
        b["n"] = nf
        if b["id"]:
            FIG[b["id"]] = nf
    elif b["t"] == "table" and b.get("id"):
        nt += 1
        b["n"] = nt
        TBL[b["id"]] = nt

cut = next((k for k, b in enumerate(blocks) if b["t"] == "closing"), None)
main, annex = (blocks, []) if cut is None else (blocks[:cut], blocks[cut + 1:])

# Workshop report only: the agenda and dataset tables go together at the end of section 3,
# so the two-column text is not cut into two-line stretches.
if any(b.get("id") == "tbl-agenda" for b in main):
    anchor = next(k for k, b in enumerate(main)
                  if b["t"] == "h" and b["text"] == "Workshop activities")
    moved = [b for b in main[:anchor] if b.get("id") in ("tbl-agenda", "tbl-datasets")]
    assert len(moved) == 2
    main = [b for b in main[:anchor] if b not in moved] + moved + main[anchor:]


def render(blk, annex_mode):
    """-> (mode, [xml])  mode: 'col' flows in two columns, 'wide' takes the full width."""
    t = blk["t"]
    if t == "h":
        return "col", [heading(blk["text"], blk["level"], blk["numbered"])]
    if t == "p":
        return "col", [body_p(blk["text"])]
    if t in ("ol", "ul"):
        return "col", list_items(blk["items"], t == "ol")
    if t == "table":
        return ("wide" if blk.get("caption") else "col"), table_block(blk, annex_mode)
    if t == "fig":
        return ("wide" if blk["wide"] else "col"), figure(blk, blk["wide"])
    if t == "cards":
        return "col", cards(blk["pairs"])
    if t == "bars":
        return "col", bars(blk, 6600 if annex_mode else COLTXT)
    raise ValueError(t)


# ---------------------------------------------------------------- cover
doc = []
doc.append(para(run(smartq(resolve(META["title"]))), style="Title"))
authors = META["author"]
affs = []
for a in authors:
    aff = resolve(a["affiliations"])
    if aff not in affs:
        affs.append(aff)
runs = ""
for k, a in enumerate(authors):
    sep = "" if k == 0 else (", and " if k == len(authors) - 1 else ", ")
    letter = "abcdefgh"[affs.index(resolve(a["affiliations"]))]
    runs += run(sep + a["name"], sz=24) + run(letter, sz=24, sup=True)
doc.append(para(runs, before=260, after=0, left=L))
for k, aff in enumerate(affs):
    doc.append(para(run("abcdefgh"[k], i=True, sz=16, sup=True) + run(aff, i=True, sz=16),
                    before=200 if k == 0 else 46, after=0, left=L))
doc.append(para("", style="BodyText", before=0, after=0, line=380, line_rule="exact"))
doc.append(sect_break(sect_pr(first=True)))

# INFO | EXECUTIVE SUMMARY
doc.append(para(run("INFO"), style="Heading1", before=0, after=40, left=L, first=0, right=150,
                border=("bottom", "595959")))
months = ["January", "February", "March", "April", "May", "June", "July", "August", "September",
          "October", "November", "December"]
d = META["date"]
info = [("Date", "%d %s %d" % (d.day, months[d.month - 1], d.year)),
        ("Keywords", ", ".join(META["keywords"]))]
info += [(it["label"], resolve(it["value"])) for it in META["info"]]
TAB = 1560
for label, value in info:
    doc.append(para(run(label, i=True, sz=18) + "<w:r><w:tab/></w:r>" + inline(value, sz=18),
                    tabs=[TAB], before=100, after=0, line=252, left=TAB, hanging=TAB - L,
                    right=150, jc="left"))
doc.append('<w:p><w:pPr><w:spacing w:before="0" w:after="0" w:line="20" w:lineRule="exact"/>'
           '<w:rPr><w:sz w:val="2"/></w:rPr></w:pPr><w:r><w:br w:type="column"/></w:r></w:p>')
SUM_L = 280
doc.append(para(run("EXECUTIVE SUMMARY"), style="Heading1", before=0, after=40, left=SUM_L,
                first=0, border=("bottom", "595959")))
doc.append(para(inline(resolve(META["abstract"]), sz=18), before=100, after=0, line=264,
                left=SUM_L))
doc.append(sect_break(sect_pr(info=True), after=120))

# ---------------------------------------------------------------- two-column body
groups = []
for blk in main:
    mode, xml = render(blk, False)
    if groups and groups[-1][0] == mode:
        groups[-1][1].extend(xml)
    else:
        groups.append((mode, list(xml)))
for mode, xml in groups:
    doc.extend(xml)
    if mode == "col":
        doc.append(sect_break(sect_pr(cols=2)))
    else:
        doc.append(para("", before=0, after=0, line=200, line_rule="exact"))
        doc.append(sect_break(sect_pr(cols=1)))

# ---------------------------------------------------------------- closing (AI disclosure + the template's notice)
doc.append(para("", before=300, after=0, line=60, line_rule="exact", left=L,
                border=("bottom", "595959")))
doc.append(para(run("Use of generative AI. ", b=True, sz=16)
                + inline(resolve(META["ai-disclosure"]), sz=16),
                before=110, after=60, line=264, left=L))
tpl_doc = open(os.path.join(TPL, "word", "document.xml"), encoding="utf8").read()
i0 = tpl_doc.rfind("<w:p ", 0, tpl_doc.index("This publication is"))
i1 = tpl_doc.index("</w:p>", i0) + 6
notice = tpl_doc[i0:i1]
notice = re.sub(r"<w:proofErr[^>]*/>", "", notice)
notice = re.sub(r' (w14:paraId|w14:textId|w:rsid\w*)="[^"]*"', "", notice)
notice = notice.replace('<w:spacing w:before="113" w:line="264" w:lineRule="auto"/>'
                        '<w:ind w:left="429" w:right="392"/>',
                        '<w:spacing w:before="0" w:after="0" w:line="264" w:lineRule="auto"/>'
                        '<w:ind w:left="%d"/>' % L)
assert 'w:left="%d"' % L in notice
notice = notice.replace("</w:hyperlink></w:p>", "</w:hyperlink>" + run(".", sz=16) + "</w:p>")
doc.append(notice)
if annex:
    doc.append(sect_break(sect_pr(cols=1)))

# ---------------------------------------------------------------- one-column annex
for blk in annex:
    doc.extend(render(blk, True)[1])
final_sect = sect_pr(cols=1, kind="nextPage" if annex else "continuous")

# ---------------------------------------------------------------- write the package
if os.path.exists(BUILD):
    shutil.rmtree(BUILD)
shutil.copytree(TPL, BUILD)
W = os.path.join(BUILD, "word")

head = tpl_doc[:tpl_doc.index("<w:body>") + 8]
open(os.path.join(W, "document.xml"), "w", encoding="utf8").write(
    head + "".join(doc) + final_sect + "</w:body></w:document>")

# template parts that are no longer used
for f in ("header1.xml", "footer1.xml", "header4.xml", "footer4.xml", "_rels/footer1.xml.rels",
          "_rels/header4.xml.rels", "media/image2.jpg", "media/image3.png"):
    os.remove(os.path.join(W, f))
p = os.path.join(W, "_rels", "document.xml.rels")
r = open(p, encoding="utf8").read()
for rid in ("rId8", "rId9", "rId21", "rId22", "rId14"):
    r, k = re.subn(r'<Relationship Id="%s" [^>]*/>' % rid, "", r)
    assert k == 1, rid
BASE = "http://schemas.openxmlformats.org/officeDocument/2006/relationships/"
extra = ""
for rid, typ, target, ext in rels:
    extra += '<Relationship Id="%s" Type="%s%s" Target="%s"%s/>' % (
        rid, BASE, typ, escape(target, {'"': "&quot;"}), ' TargetMode="External"' if ext else "")
open(p, "w", encoding="utf8").write(r.replace("</Relationships>", extra + "</Relationships>"))
for src, name in media:
    shutil.copy(src, os.path.join(W, "media", name))

p = os.path.join(BUILD, "[Content_Types].xml")
c = open(p, encoding="utf8").read()
c = c.replace("wordprocessingml.template.main+xml", "wordprocessingml.document.main+xml")
for part in ("header1", "footer1", "header4", "footer4"):
    c, k = re.subn(r'<Override PartName="/word/%s.xml"[^>]*/>' % part, "", c)
    assert k == 1, part
open(p, "w", encoding="utf8").write(c)

# header of the inner pages
first = authors[0]["name"].split()
short = "%s, %s et al" % (first[-1], first[0][0])
p = os.path.join(W, "header3.xml")
h = open(p, encoding="utf8").read()
assert h.count("Biswas, S et al") == 2
h = h.replace("Biswas, S et al", short)
# the template has 17 empty paragraphs before the header: outside Word they take half a page
h, k = re.subn(r'<w:p [^>]*><w:pPr><w:pStyle w:val="BodyText"/><w:spacing w:line="14" '
               r'w:lineRule="auto"/>(<w:ind w:firstLine="720"/>)?</w:pPr></w:p>', "", h)
assert k == 17, k
open(p, "w", encoding="utf8").write(h)

# the page-number box fits one digit only: widen it for two
p = os.path.join(W, "footer3.xml")
f = open(p, encoding="utf8").read()
for old, new, cnt in (('<wp:extent cx="152400" cy="165735"/>', '<wp:extent cx="330200" cy="165735"/>', 1),
                      ('<a:ext cx="152400" cy="165735"/>', '<a:ext cx="330200" cy="165735"/>', 1),
                      ("margin-top:739.5pt;width:12pt;", "margin-top:739.5pt;width:26pt;", 1)):
    assert f.count(old) == cnt, (old, f.count(old))
    f = f.replace(old, new)
open(p, "w", encoding="utf8").write(f)

# numbering: headings, numbered lists and bullets
p = os.path.join(W, "numbering.xml")
nx = open(p, encoding="utf8").read()


def lvl(k, fmt, text, left, hang, font=""):
    return ('<w:lvl w:ilvl="%d"><w:start w:val="1"/><w:numFmt w:val="%s"/><w:lvlText w:val="%s"/>'
            '<w:lvlJc w:val="left"/><w:pPr><w:ind w:left="%d" w:hanging="%d"/></w:pPr>%s</w:lvl>'
            % (k, fmt, text, left, hang, font))


SYM = '<w:rPr><w:rFonts w:ascii="Symbol" w:hAnsi="Symbol" w:hint="default"/></w:rPr>'
abs_head = ('<w:abstractNum w:abstractNumId="20"><w:multiLevelType w:val="multilevel"/>'
            + lvl(0, "decimal", "%1.", L + 360, 360) + lvl(1, "decimal", "%1.%2", L + 480, 480)
            + "".join(lvl(k, "decimal", "".join("%%%d." % (j + 1) for j in range(k + 1)),
                          L + 600 + 120 * k, 600 + 120 * k) for k in range(2, 9))
            + "</w:abstractNum>")
abs_ol = ('<w:abstractNum w:abstractNumId="%d"><w:multiLevelType w:val="hybridMultilevel"/>'
          % ABS_OL + lvl(0, "decimal", "%1)", L + 360, 300)
          + lvl(1, "lowerLetter", "%2)", L + 720, 300) + "</w:abstractNum>")
abs_ul = ('<w:abstractNum w:abstractNumId="22"><w:multiLevelType w:val="hybridMultilevel"/>'
          + lvl(0, "bullet", "\uf0b7", L + 360, 300, SYM)
          + lvl(1, "bullet", "\uf0b7", L + 720, 300, SYM) + "</w:abstractNum>")
k = nx.index("<w:num ")
nx = nx[:k] + abs_head + abs_ol + abs_ul + nx[k:]
nums = ('<w:num w:numId="%d"><w:abstractNumId w:val="20"/></w:num>' % NUM_HEAD
        + '<w:num w:numId="%d"><w:abstractNumId w:val="22"/></w:num>' % NUM_UL + "".join(num_xml))
open(p, "w", encoding="utf8").write(nx.replace("</w:numbering>", nums + "</w:numbering>"))

# document properties
title = resolve(META["title"])
names = "; ".join(a["name"] for a in authors)
p = os.path.join(BUILD, "docProps", "core.xml")
c = open(p, encoding="utf8").read()
c = re.sub(r"<dc:title>.*?</dc:title>", "<dc:title>%s</dc:title>" % escape(title), c)
c = re.sub(r"<dc:creator>.*?</dc:creator>", "<dc:creator>%s</dc:creator>" % escape(names), c)
c = re.sub(r"<cp:lastModifiedBy>.*?</cp:lastModifiedBy>",
           "<cp:lastModifiedBy>%s</cp:lastModifiedBy>" % escape(authors[0]["name"]), c)
c = re.sub(r"<cp:revision>.*?</cp:revision>", "<cp:revision>1</cp:revision>", c)
open(p, "w", encoding="utf8").write(c)
p = os.path.join(BUILD, "docProps", "app.xml")
c = open(p, encoding="utf8").read()
c = re.sub(r"<vt:lpstr>C:[^<]*</vt:lpstr>", "<vt:lpstr>%s</vt:lpstr>" % escape(title), c)
open(p, "w", encoding="utf8").write(c)

# zip
os.makedirs(os.path.dirname(OUT), exist_ok=True)
if os.path.exists(OUT):
    os.remove(OUT)
with zipfile.ZipFile(OUT, "w", zipfile.ZIP_DEFLATED) as z:
    z.write(os.path.join(BUILD, "[Content_Types].xml"), "[Content_Types].xml")
    for root, _, files in os.walk(BUILD):
        for f in sorted(files):
            full = os.path.join(root, f)
            arc = os.path.relpath(full, BUILD)
            if arc != "[Content_Types].xml":
                z.write(full, arc)
print("OK", OUT, "| figures:", FIG, "| tables:", TBL, "| blocks:", len(main), len(annex))
