#!/usr/bin/env python3
"""Draw the catalog icon as a 64 px PNG: a pump jack beside a pipeline.

No publisher logo (EDF's and MethaneSAT's marks are theirs). stac-js rejects
SVG icons, hence PNG.

    python3 tools/icon.py
"""
from pathlib import Path

from PIL import Image, ImageDraw

OUT = Path(__file__).resolve().parent.parent / "catalog" / "_assets" / "icon.png"
S = 256  # drawn at 4x, saved at 64 px
img = Image.new("RGBA", (S, S), (0, 0, 0, 0))
mask = Image.new("L", (S, S), 0)
ImageDraw.Draw(mask).rounded_rectangle([0, 0, S - 1, S - 1], radius=48, fill=255)
img.paste(Image.new("RGBA", (S, S), "#eef2f5"), (0, 0), mask)
d = ImageDraw.Draw(img)
d.line([(0, 214), (S, 214)], fill="#7f3b08", width=16)          # pipeline
d.polygon([(70, 200), (110, 96), (150, 200)], outline="#263238", width=12)  # A-frame
d.line([(40, 92), (200, 60)], fill="#263238", width=18)        # walking beam
d.polygon([(30, 70), (56, 66), (62, 126), (36, 132)], fill="#d7301f")  # horse head
d.line([(46, 128), (46, 200)], fill="#263238", width=6)        # polished rod
d.ellipse([(176, 150), (220, 194)], outline="#263238", width=12)  # crank
d.line([(196, 66), (198, 172)], fill="#263238", width=10)      # pitman arm
d.line([(30, 204), (226, 204)], fill="#263238", width=8)       # base
img.resize((64, 64), Image.LANCZOS).save(OUT)
print(OUT)
