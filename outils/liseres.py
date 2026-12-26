# Mesure les pixels clairs poses sur le bord exterieur des sprites (les "points blancs") et montre un gros plan.
import sys
from pathlib import Path

import numpy as np
from PIL import Image
from scipy import ndimage

D = Path(sys.argv[1] if len(sys.argv) > 1 else r".\Import\sprites")
gros = []
total = 0
for f in sorted(D.glob("*.png")):
    if f.stem == "plancher" or f.stem.startswith(("etoile", "fond")):
        continue
    a = np.asarray(Image.open(f).convert("RGBA")).astype(int)
    p = np.pad(a[..., 3] > 127, 1)
    dehors = ndimage.binary_dilation(~p)[1:-1, 1:-1] & (a[..., 3] > 127)
    # point blanc : pixel clair et gris/creme a moins de 3 px du bord, avec du trait noir juste derriere lui
    plein = a[..., 3] > 127; lum = a[..., :3].sum(2)
    prof = ndimage.distance_transform_cdt(np.pad(plein, 1), "taxicab")[1:-1, 1:-1]
    pale = plein & (lum > 300) & (a[..., :3].max(2) - a[..., :3].min(2) < 60)
    noir = plein & (lum < 150)
    clair = np.zeros_like(plein)
    for dy, dx in ((0, 1), (0, -1), (1, 0), (-1, 0)):
        clair |= pale & (prof == 2) & np.roll(noir & (prof >= 3), (dy, dx), (0, 1)) & np.roll(prof == 1, (-dy, -dx), (0, 1))
    total += clair.sum()
    print(f"{f.stem:22s} bord {dehors.sum():5d}  clairs {clair.sum():4d}  ({100 * clair.sum() / max(1, dehors.sum()):.0f} %)")
    if f.stem in ("ours", "emilie_course_1", "train", "etagere_m"):
        im = Image.fromarray(a.astype(np.uint8)).crop((0, 0, 90, 66)).resize((720, 528), Image.NEAREST)
        fd = Image.new("RGB", im.size, (70, 40, 50)); fd.paste(im, (0, 0), im); gros.append(fd)
print("TOTAL clairs au bord :", total)
pl = Image.new("RGB", (1444, 1060))
for i, g in enumerate(gros):
    pl.paste(g, (i % 2 * 724, i // 2 * 532))
pl.save(r".\Outils\sonde\liseres.png")
