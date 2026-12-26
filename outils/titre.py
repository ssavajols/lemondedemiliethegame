"""Ecran d'accueil et accessoires peints -> donnees/logo.webp, titre.webp, titre.json, sprites cloche, onde, tambour, coeur."""
import json
from pathlib import Path

import numpy as np
from PIL import Image, ImageFilter
from scipy import ndimage as nd

import relief as R

D = Path(r".\Web\donnees"); J = json.loads((D / "jeu.json").read_text(encoding="utf-8"))["anims"]


def detoure(im):
    a = np.asarray(im.convert("RGB")).astype(np.float32); ex = np.minimum(a[..., 0], a[..., 2]) - a[..., 1]; fond = R.magenta(a) | (ex > 120); lab, n = nd.label(fond); t = nd.sum(fond, lab, range(1, n + 1)); fond = np.isin(lab, 1 + np.flatnonzero(t > 150)); m = nd.binary_erosion(~fond, iterations=2)
    f = nd.binary_dilation(~m, iterations=5) & (ex > 20); q = np.where(f, ex - 20, 0); a[..., 0] -= q; a[..., 2] -= q; return Image.fromarray(np.dstack([a, nd.gaussian_filter(m.astype(np.float32), .7) * 255]).clip(0, 255).astype(np.uint8), "RGBA")


def logo(im):
    """Seul le magenta relie au bord de l'image est retire : les lettres roses et le lisere prune restent."""
    a = np.asarray(im.convert("RGB")).astype(np.float32); ex = np.minimum(a[..., 0], a[..., 2]) - a[..., 1]; f = (ex > 150) & (a[..., 0] > 190); lab, n = nd.label(f); f = lab == lab[3, 3]; m = nd.binary_erosion(nd.binary_fill_holes(nd.binary_opening(~f, iterations=3)), iterations=3)
    b = m & ~nd.binary_erosion(m, iterations=7); q = np.where(b & (ex > 60), ex - 40, 0); a[..., 0] -= q; a[..., 2] -= q; return Image.fromarray(np.dstack([a, nd.gaussian_filter(m.astype(np.float32), .8) * 255]).clip(0, 255).astype(np.uint8), "RGBA")


l = logo(Image.open(R.MAT / "titre__logo1.png").resize((2496, 1664), Image.LANCZOS)); l = l.crop(l.getchannel("A").point(lambda v: 255 * (v > 90)).getbbox()); l = l.resize((1100, round(1100 * l.height / l.width)), Image.LANCZOS); l.save(D / "logo.webp", quality=94)
f = Image.open(R.MAT / "titre__fond1.png").convert("RGB"); h = round(f.width * 9 / 16); f.crop((0, 40, f.width, 40 + h)).resize((1280, 720), Image.LANCZOS).save(D / "titre.webp", quality=93)
(D / "titre.json").write_text(json.dumps(dict(logo=[24, 10], l=272, menu=[160, 160])))
o = R.objets("titre", "props1"); print([x.size for x in o])
for n, k in (("cloche", 1), ("onde", 2), ("tambour", 4), ("coeur", 6)):
    a = J[n]; p = D / "sprites" / f"{n}.png"; v = Image.open(p).convert("RGBA"); N = a["n"]; w, hh = v.width // N, v.height; q = o[k]; e = min((w - 2) / q.width, (hh - 2) / q.height) if n != "tambour" else (hh - 2) / q.height; q = q.resize((max(1, round(q.width * e)), max(1, round(q.height * e))), Image.LANCZOS); W = max(w, q.width + 2)
    s = Image.new("RGBA", (W * N, hh))
    for i in range(N):
        z = q.rotate(-14 * i, Image.BICUBIC) if n == "onde" else q; t = Image.new("RGBA", (W, hh)); t.alpha_composite(z.crop((0, 0, min(W, z.width), min(hh, z.height))), ((W - min(W, z.width)) // 2, hh - 1 - min(hh - 1, z.height))); s.paste(t, (i * W, 0))
    print(n, "avant", v.size, N, {k_: v_ for k_, v_ in a.items()}, "apres", s.size)
    if s.size == v.size:
        s.save(p)
    else:
        s.save(p.with_name(n + "_neuf.png"))
