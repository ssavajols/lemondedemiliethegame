"""Mesure, pour chaque plateforme, de combien remonter la ligne de marche pour que les pieds soient SUR le dessus peint. Ecrit leve.json, lu par niveaux.py et prepare_jeu.py.

Usage : python leve.py     (relance par cartes.py)
"""
import json, zlib
import numpy as np, scenes as s
from scipy import ndimage as nd
from parcours import PARCOURS


def bord(d):
    """Bas du dessus eclaire (la plus forte chute de lumiere), et hausse a appliquer."""
    a = np.asarray(d).astype(float); w = a.shape[1]; a = a[:, w // 5:w - w // 5]; op = a[..., 3] > 128; n = np.maximum(op.sum(1), 1); r = nd.gaussian_filter1d((a[..., :3].mean(2) * op).sum(1) / n, 1.5); g = np.gradient(r)
    haut = int(np.median(op.argmax(0))); e = haut + 8 + int(np.argmin(g[haut + 8:min(len(r) - 3, haut + 44)])); return int(np.clip(d.height - 29 - max(haut + 9, e - 6), 0, 22))


if __name__ == "__main__":
    o = {}
    for n, p in PARCOURS.items():
        s.H = p.get("haut", 555); g = zlib.crc32(n.encode()) % 9999; l = []
        for i, (x0, x1, z, q) in enumerate(p["plats"]):
            zo = [k for a, k in p["zones"] if a <= x0][-1]; m = -(-(x1 - x0) // 420); v = [bord(s.net(s.dalle(round((x1 - x0) / m + 14 * (m > 1)), zo, (g + i * 7) * 13 + j)[0])) for j in range(m)]; l.append(int(np.median(v)))
        o[n] = dict(plats=l, train=bord(s.net(s.dalle(118, p["zones"][0][1], g + 3)[0])) if p["change"].get("trains") else 0); print(n, o[n])
    json.dump(o, open(r".\Outils\leve.json", "w"))
