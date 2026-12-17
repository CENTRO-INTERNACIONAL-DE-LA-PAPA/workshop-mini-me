#!/usr/bin/env python3
"""Build the side-by-side screenshots of Mini-Me Desktop v1 and Mini-Me v2.

Usage: python3 fig_comparison.py [output.png]   (default: img/v1-vs-v2.png)
Needs Pillow and the Liberation Sans fonts. The screenshots come from this repository:
v1 as used in the workshop report (the same screens as the v1 user manual), v2 from the
workshop slides of 15 December 2026.
"""
import os
import sys

from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(HERE))
V1 = os.path.join(REPO, "reportes", "mini-me-workshop-2026", "img")
V2 = os.path.join(REPO, "presentacion", "img", "taller")
FONTS = "/usr/share/fonts/truetype/liberation"

GREEN, INK, GREY, RULE = "#033529", "#1A1A1A", "#555555", "#BDBDBD"
WIDTH, GAP = 2238, 40                 # 7.46 in at 300 dpi
COL = (WIDTH - GAP) // 2


def font(size, bold=False):
    name = "LiberationSans-Bold.ttf" if bold else "LiberationSans-Regular.ttf"
    return ImageFont.truetype(os.path.join(FONTS, name), size)


def fit(path, box_h, crop=None):
    """Scale a screenshot to the column width, top-aligned on white, with a thin border."""
    im = Image.open(path).convert("RGB")
    if crop:
        im = im.crop(crop)
    h = round(im.height * COL / im.width)
    im = im.resize((COL, h), Image.LANCZOS)
    out = Image.new("RGB", (COL, box_h), "white")
    out.paste(im.crop((0, 0, COL, min(h, box_h))), (0, 0))
    ImageDraw.Draw(out).rectangle((0, 0, COL - 1, box_h - 1), outline=RULE, width=2)
    return out


columns = [
    ("Mini-Me Desktop v1", "Rust and GPUI"),
    ("Mini-Me v2", "Rust, Tauri and React"),
]
rows = [
    (480, [
        ("One chat: the Coordinator calls fixed specialists",
         os.path.join(V1, "app-literature-search.png"), None),
        ("A library of Mini-Mes to use, duplicate or build",
         os.path.join(V2, "mini-mes.png"), None),
    ]),
    (390, [
        ("Theory generation runs as a background job of the chat",
         os.path.join(V1, "app-theorizer.png"), (0, 330, 1600, 900)),
        ("The Theorist Mini-Me returns each theory as a card",
         os.path.join(V2, "theorist.png"), None),
    ]),
]

HEAD, LABEL, ROWGAP = 78, 56, 34
height = HEAD + sum(LABEL + h for h, _ in rows) + ROWGAP * (len(rows) - 1)
fig = Image.new("RGB", (WIDTH, height), "white")
d = ImageDraw.Draw(fig)

for c, (name, tech) in enumerate(columns):
    x = c * (COL + GAP)
    d.rectangle((x, 0, x + COL, HEAD - 18), fill=GREEN)
    d.text((x + 22, 12), name, font=font(34, bold=True), fill="white")
    w = d.textlength(name, font=font(34, bold=True))
    d.text((x + 22 + w + 26, 17), tech, font=font(28), fill="#CFE3DC")

y = HEAD
for box_h, panels in rows:
    for c, (label, path, crop) in enumerate(panels):
        x = c * (COL + GAP)
        d.text((x + 2, y + 8), label, font=font(29, bold=True), fill=INK)
        fig.paste(fit(path, box_h, crop), (x, y + LABEL))
    y += LABEL + box_h + ROWGAP

OUT = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, "img", "v1-vs-v2.png")
fig.save(OUT, dpi=(300, 300), optimize=True)
