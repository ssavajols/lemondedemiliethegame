"""Planche de relecture des ecrans peints d'une carte. Usage : python relecture.py carte sortie.jpg"""
import re
import sys
from pathlib import Path
from PIL import Image, ImageDraw
F = Path("./dessin/sources/fresques"); l = sorted(F.glob(f"{sys.argv[1]}~*.png"), key=lambda p: int(re.findall(r"~(\d+)", p.name)[0])); c = 3; w, h = 830, 553
f = Image.new("RGB", (c * w, -(-len(l) // c) * h))
for i, p in enumerate(l):
    a = Image.open(p).convert("RGB").resize((w, h), Image.LANCZOS); ImageDraw.Draw(a).text((8, 8), p.stem, fill="white"); f.paste(a, (i % c * w, i // c * h))
f.save("./Outils/sonde/" + sys.argv[2], quality=88)
