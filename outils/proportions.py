"""Controle des proportions : toutes les poses d'un personnage cote a cote, meme sol, meme regle (1 trait = 10 unites).

Usage : python proportions.py  -> sonde/prop_<personnage>.jpg, et la hauteur du sommet de chaque mouvement
"""
import json
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

D = Path(r".\Web\donnees"); A = json.loads((D / "jeu.json").read_text(encoding="utf-8"))["anims"]; S = Path(r".\Outils\sonde")
E = ("repos", "course", "saut", "lancer", "touchee")
G = {"robe": E, "marin": ["mar_" + x for x in E], "pyjama": ["pyj_" + x for x in E] + ["luge"], "freres": ("val_repos", "val_course", "bap_repos", "bap_course", "bap_planche")}
K = 4
for g, noms in G.items():
    pl = Image.new("RGB", (2100, 440), (120, 150, 170)); d = ImageDraw.Draw(pl); x = 6
    for z in range(0, 110, 10):
        d.line((0, 420 - z * K, 2100, 420 - z * K), fill=(255, 255, 0) if z % 50 == 0 else (150, 175, 190))
    for n in noms:
        a = A[n]; im = Image.open(D / "sprites" / f"{n}.png").convert("RGBA"); al = np.asarray(im)[..., 3]; w = a["w"]
        haut = [a["h"] - np.flatnonzero(al[:, k * w:(k + 1) * w].any(1))[0] - a["dessous"] for k in range(a["n"])]; print(f"{n:14s} sommet {np.median(haut):.0f} (max {max(haut):.0f})")
        for k in ([0, a["n"] // 2] if a["n"] > 1 else [0]):
            c = im.crop((k * w, 0, (k + 1) * w, a["h"])); b = c.getbbox(); c = c.crop((b[0], 0, b[2], a["h"])).resize(((b[2] - b[0]) * K, a["h"] * K), 0); pl.paste(c, (x, 420 - c.height + round(a["dessous"] * K)), c); d.text((x, 2), n, fill="black"); x += c.width + 4
    pl.save(S / f"prop_{g}.jpg", quality=92)
