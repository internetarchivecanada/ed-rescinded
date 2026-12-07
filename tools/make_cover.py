#!/usr/bin/env python3
"""Tile cover (1200x630): title at left, first pages of twelve of the documents at right."""
import io, pymupdf
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
ROOT = Path(__file__).resolve().parent.parent
W, H = 1200, 630
im = Image.new("RGB", (W, H), "#faf8f3"); d = ImageDraw.Draw(im)
F = "/System/Library/Fonts/Supplemental/"
f = lambda n, s: ImageFont.truetype(F + n, s)
d.rectangle([0, 0, W, 9], fill="#1b1b1b")
d.text((56, 64), "U.S. DEPARTMENT OF EDUCATION · DECEMBER 2026", font=f("Arial Bold.ttf", 17), fill="#4a4741")
y = 104
for line in ["118 rescinded", "guidance", "documents"]:
    d.text((56, y), line, font=f("Georgia Bold.ttf", 54), fill="#1b1b1b"); y += 62
body = ["Dear Colleague letters, fact sheets and", "program memos the Department withdrew,", "each saved in the Wayback Machine and", "searchable in full"]
y += 22
for line in body:
    d.text((56, y), line, font=f("Arial.ttf", 23), fill="#4a4741"); y += 32
files = sorted((ROOT / "data/files").glob("*.pdf"))
pick = files[3::8][:12]
x0, y0, tw, th, g = 600, 48, 118, 152, 16
for i, p in enumerate(pick):
    pg = pymupdf.open(p)[0]
    pix = pg.get_pixmap(matrix=pymupdf.Matrix(1.2, 1.2))
    t = Image.open(io.BytesIO(pix.tobytes("png"))).convert("RGB")
    t = t.crop((0, 0, t.width, min(t.height, int(t.width * th / tw)))).resize((tw, th))
    x, yy = x0 + (i % 4) * (tw + g), y0 + (i // 4) * (th + g)
    d.rectangle([x - 1, yy - 1, x + tw, yy + th], outline="#bdb7a8"); im.paste(t, (x, yy))
d.line([56, 566, W - 56, 566], fill="#8a3b12", width=3)
d.text((56, 584), "118 DOCUMENTS · ", font=f("Arial Bold.ttf", 18), fill="#1b1b1b")
d.text((56 + 175, 584), "FULL TEXT · FROM THE WAYBACK MACHINE", font=f("Arial Bold.ttf", 18), fill="#8a3b12")
d.text((W - 56 - 150, 584), "INTERNET ARCHIVE", font=f("Arial Bold.ttf", 18), fill="#1b1b1b")
im.save(ROOT / "src/ed-rescinded-cover.jpg", quality=90)
