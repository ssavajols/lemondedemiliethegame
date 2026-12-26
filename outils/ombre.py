"""Repousse dans l'ombre une forme peinte qui ressemble a un sol, sur la fresque d'une carte.

Usage : python ombre.py carte "x,y x,y x,y ..." [force] [teinte r,g,b]     coordonnees lues sur sonde/scene_<carte>.jpg (rangees de 1960 x 465)
La version d'avant est gardee dans sonde/<carte>_avant_ombre.png.
"""
import shutil, sys
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as nd
F = Path(r".\dessin\sources\fresques"); nom = sys.argv[1]; P = F / f"{nom}.png"; im = Image.open(P)
force = float(sys.argv[3]) if len(sys.argv) > 3 else .3; t = np.array([float(v) for v in sys.argv[4].split(",")]) if len(sys.argv) > 4 else np.array([.95, .92, 1.1])
haute = im.height > 1000; sauve = Path("sonde") / f"{nom}_avant_ombre.png"
if not sauve.exists() or sauve.stat().st_mtime < P.stat().st_mtime - 3600: shutil.copy(P, sauve)
pts = [tuple(int(v) for v in p.split(",")) for p in sys.argv[2].split()]
if not haute: r = pts[0][1] // 465; pts = [(x + 1960 * r, y - 465 * r) for x, y in pts]
m = Image.new("L", im.size); ImageDraw.Draw(m).polygon([(x, y + 90) for x, y in pts], fill=255); m = nd.gaussian_filter(np.asarray(m) / 255., 5)[..., None]
a = np.asarray(im).astype(np.float32).copy(); c = a[..., :3]; g = c.mean(2, keepdims=True); a[..., :3] = c * (1 - m) + (c * .5 + g * .5) * force * t * m
Image.fromarray(a.clip(0, 255).astype(np.uint8), im.mode).save(P); print("ombre", nom, pts)
