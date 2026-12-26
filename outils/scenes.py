"""Assemble les cartes en relief : terrain continu + meubles + objets, sur six profondeurs. Sortie Web/donnees/decors/<couche>_<carte>_<i>.webp (832 de large).

Couches : lo (x 0.2), mo (x 0.5), so (sol et tout ce qui est derriere les personnages), av (devant les personnages), pp (premier plan, x 1.3).
Usage : python scenes.py carte[,carte...]   -> decors + sonde/scene_<carte>.jpg (vue d'ensemble)
"""
import sys
import zlib
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from scipy import ndimage as nd

import sys; sys.path.append(r".\dessin\outils")
import relief as R
from parcours import PARCOURS

D = Path(r".\Web\donnees\decors"); H, L = 555, 832
FACT = dict(lo=.2, mo=.5, so=1., av=1., pp=1.3)
CACHE = {}


def planche(zone, role):
    if (zone, role) not in CACHE:
        CACHE[zone, role] = R.objets(zone, role) if (R.MAT / f"{zone}__{role}.png").exists() else []
    return CACHE[zone, role]


def ajuste(im, l=None, h=None):
    k = l / im.width if l else h / im.height; return im.resize((max(1, round(im.width * k)), max(1, round(im.height * k))), Image.LANCZOS)


def net(im):
    """Bords francs, comme les personnages."""
    a = np.asarray(im.convert("RGBA")).copy(); a[..., 3] = np.where(a[..., 3] > 127, 255, 0); return Image.fromarray(a)


def teinte(im, k, c=(0, 0, 0)):
    a = np.asarray(im.convert("RGBA")).astype(np.float32).copy(); a[..., :3] = a[..., :3] * (1 - k) + np.array(c, np.float32) * k; return Image.fromarray(a.clip(0, 255).astype(np.uint8), "RGBA")


def pose(t, im, x, z):
    """Pose im sur la toile t, centre du bas en (x, z)."""
    t.alpha_composite(im, (max(0, round(x - im.width / 2)), max(0, round(H - z - im.height)))) if x - im.width / 2 >= 0 and x + im.width / 2 <= t.width and z + im.height <= H else None


def ombre(t, x, z, l, h=7, f=90):
    o = Image.new("RGBA", (round(l), h)); a = np.asarray(o).copy(); y, q = np.mgrid[0:h, 0:round(l)]; e = 1 - ((q - l / 2) / (l / 2)) ** 2 - ((y - h / 2) / (h / 2)) ** 2; a[..., 3] = (np.clip(e * 1.6, 0, 1) * f).astype(np.uint8); a[..., :3] = (30, 14, 20); pose(t, Image.fromarray(a), x, z - h / 2)


def tuile(a, m, n, coupe):
    """Repete l'image sans miroir : coupee la ou la silhouette est basse, puis fondue avec la suivante."""
    q = L // 4; w = 26 if coupe else 150; cout = nd.uniform_filter1d(m.sum(0) + np.abs(np.gradient(a.mean(2), axis=1)).mean(0) * 3, w)
    g, d = (int(np.argmin(cout[w:q])) + w - w // 2, L - q + int(np.argmin(cout[L - q:L - w])) + w // 2) if coupe else (0, L)
    pas = d - g - w; x = np.arange(n); k = x // pas; u = x - k * pas; i1 = g + u; i0 = np.clip(i1 + pas, 0, L - 1); f = np.where(k > 0, np.clip(u / w, 0, 1), 1.); f = f * f * (3 - 2 * f)
    if coupe:
        f = (f > .5).astype(float)
    f = f[None, :]; am = m[:, i1] * f; bm = m[:, i0] * (1 - f); t = np.maximum(am + bm, 1e-3); return (a[:, i1] * am[..., None] + a[:, i0] * bm[..., None]) / t[..., None], (am + bm > .5).astype(np.float32)


def bande(zones, larg, role, f, brume, flou, haut=555):
    """Plan lointain continu : les images se suivent fondues, et les zones aussi."""
    H = 555; n = round(640 + (larg - 640) * f); r = np.zeros((H, n, 4), np.float32)
    for k, (x0, z) in enumerate(zones):
        p = R.MAT / f"{z}__{role}.png"
        if not p.exists():
            continue
        im = Image.open(p).convert("RGB").resize((L, H), Image.LANCZOS); a = np.asarray(im).astype(np.float32); m = ~R.magenta(a) if role == "moyen" else np.ones((H, L), bool)
        if role == "moyen":
            q = np.minimum(a[..., 0], a[..., 2]) - a[..., 1] - 8; q = np.where(m, np.maximum(q, 0), 0); a[..., 0] -= q; a[..., 2] -= q; m = nd.binary_opening(m, iterations=2); m = nd.binary_erosion(m, iterations=1, border_value=1); frange = m & ~nd.binary_erosion(m, iterations=3, border_value=1); a[frange, 0] = np.minimum(a[frange, 0], a[frange, 1] + 40); a[frange, 2] = np.minimum(a[frange, 2], a[frange, 1] + 30)
        a = np.asarray(Image.fromarray(a.clip(0, 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(flou))).astype(np.float32); c = np.asarray(Image.open(R.MAT / f"{z}__loin.png").convert("RGB").resize((1, 1), Image.BOX)).astype(np.float32)[0, 0] if (R.MAT / f"{z}__loin.png").exists() else np.array([180, 180, 180.])
        c = np.clip(c * .6 + 95, 0, 235); a = a * (1 - brume) + c * brume; a, m = tuile(a, m.astype(np.float32), n, role == "moyen")
        s = lambda x: x * f + 320 * (1 - f); g = s(x0); d = s(zones[k + 1][0]) if k + 1 < len(zones) else 1e9; x = np.arange(n); p = np.clip((x - g) / 220 + .5, 0, 1) if k else np.ones(n); p = p * np.clip((d - x) / 220 + .5, 0, 1); p = p[None, :, None]; r[..., :3] += a * p * m[..., None]; r[..., 3:] += p * m[..., None]
    if haut > H:  # carte haute : l'image monte en se refletant
        v = np.arange(haut) % (2 * H); r = r[(H - 1 - np.where(v < H, v, 2 * H - 1 - v))[::-1]]
    q = r[..., 3:] > .02; r[..., :3] = np.where(q, r[..., :3] / np.maximum(r[..., 3:], .02), 0); r[..., 3] = np.where(r[..., 3] > .5, 255, 0); return Image.fromarray(r.clip(0, 255).astype(np.uint8), "RGBA")


def dalle(l, zone, graine):
    """Plateau d'une plateforme : meme matiere que le sol, dessus vu en relief, bouts arrondis."""
    e = 46; o = graine * 131 % 560; der, _ = R.terrain([(20 + o, 40), (20 + o + l, 40)], l + 40 + o, 70, zone, graine); a = np.asarray(der)[:, o:].copy();  b = nd.gaussian_filter1d(np.random.default_rng(graine).uniform(-3, 3, l + 40), 3); y = np.arange(70)[:, None]; bord = 62.5 + b[None]; a[..., :3] = a[..., :3] * np.clip(1 - (y - 52) / 14, .4, 1)[..., None]; a[y > bord] = 0; return Image.fromarray(a), e


FRESQUES = R.MAT.parent / "fresques"


def plateforme(so, x0, x1, z, zo, graine):
    """Dalle de la meme matiere que le sol ; les tres longues sont faites de plusieurs morceaux qui se chevauchent."""
    n = -(-(x1 - x0) // 420); l = (x1 - x0) / n
    for j in range(n):
        a, b = x0 + j * l - 14 * (j > 0), x0 + (j + 1) * l + 14 * (j < n - 1); d = net(dalle(round(b - a), zo, graine * 13 + j)[0]); x = round((a + b) / 2 - d.width / 2); y = round(H - z + 29 - d.height); g = max(0, -x); so.alpha_composite(d.crop((g, 0, min(d.width, so.width - x), d.height)), (x + g, y))


def propre(im):
    """Efface les restes de violet de detourage : chaque point fautif prend la couleur du voisin sain le plus proche."""
    a = np.asarray(im).copy(); c = a[..., :3].astype(int); m = (np.minimum(c[..., 0], c[..., 2]) - c[..., 1] > 58) & (c[..., 1] < 48) & (c[..., 0] > 62) & (a[..., 3] > 40); lab, n = nd.label(m)
    if not n:
        return im
    t = nd.sum(m, lab, range(1, n + 1)); m = nd.binary_dilation(np.isin(lab, 1 + np.flatnonzero(t > 40)), iterations=3); i = nd.distance_transform_edt(m | (a[..., 3] < 40), return_distances=False, return_indices=True); a[m, :3] = a[..., :3][i[0], i[1]][m]; return Image.fromarray(a, "RGBA")


def fond_peint(nom, terre, h, larg):
    """La fresque, avec le sol d'origine a l'interieur du terrain (trace exact) et la peinture qui deborde dessus ; les trous plongent dans l'ombre."""
    f = np.asarray(Image.open(FRESQUES / f"{nom}.png").convert("RGBA")).astype(np.float32); t = np.asarray(terre).astype(np.float32); dedans = t[..., 3] > 128
    prof = nd.distance_transform_edt(np.pad(dedans, ((0, 1), (1, 1)), mode="edge"))[:-1, 1:-1]; n = R.nuage(H, larg, 8, 5); k = np.clip((prof - 13 - 9 * n) / 8, 0, 1) * dedans
    proche = np.abs(f[..., :3] - t[..., :3]).mean(2) < 60; k = np.maximum(k, dedans * (f[..., 3] < 128)); k = np.maximum(k, dedans * ~proche * np.clip((prof - 5) / 6, 0, 1)); k = nd.gaussian_filter(k.astype(np.float32), .8) * dedans; k = k[..., None]
    a = np.maximum(f[..., 3], t[..., 3] * dedans); c = f[..., :3] * (1 - k) + t[..., :3] * k
    if H <= 900:
        x = np.arange(larg); bon = h[:larg] > 0; g = np.interp(x, x[bon], h[:larg][bon]) if bon.any() else np.full(larg, -999.); q = ~bon & (g > 0); z = H - 1 - np.arange(H)[:, None]; o = (np.clip((g[None] + 52 - z) / 48, 0, 1) ** 1.3 * .88 + np.clip((g[None] - 4 - z) / 60, 0, 1) * .1) * q[None]; o = nd.gaussian_filter1d(o, 5, axis=1) * ~dedans; al = a / 255; al2 = 1 - (1 - al) * (1 - o); c = (c * (al * (1 - o))[..., None] + np.array([12, 7, 20]) * o[..., None]) / np.maximum(al2, .01)[..., None]; a = al2 * 255
    return Image.fromarray(np.dstack([c, a]).clip(0, 255).astype(np.uint8), "RGBA")


def recule(im, terre, plats, force):
    """Le decor peint prend un peu de distance (moins de contraste et de couleur, plus sombre) ; le sol reste net et une ombre douce detache chaque vraie plateforme.
    Le decor et le niveau restent la meme peinture : on voit seulement ou l'on peut marcher."""
    a = np.asarray(im).astype(np.float32).copy(); c = a[..., :3]; m = np.asarray(terre)[..., 3] > 128
    f = c.mean(2); f = nd.gaussian_filter(np.abs(f - nd.gaussian_filter(f, 5)), 14); f = .5 + .5 * nd.gaussian_filter(np.clip((f - 2) / 6, 0, 1), (55, 90))   # un ciel uni garde presque ses couleurs
    v = (np.clip(nd.distance_transform_edt(~m) / 16, 0, 1) * f)[..., None] * force; loin = np.dstack([nd.gaussian_filter(c[..., k], 26) for k in range(3)]); g = c.mean(2, keepdims=True)
    d = c * .8 + g * .2; d = (d * .64 + loin * .36) * .88; c = c * (1 - v) + d * v
    o = np.zeros(m.shape, np.float32)
    for x0, x1, z, *_ in plats:
        y = round(m.shape[0] - z); o[max(0, y - 14):y + 40, max(0, x0 - 8):x1 + 8] = 1
    o = np.clip(nd.gaussian_filter(o, 13) * 1.25, 0, 1)[..., None] * .5 * ~m[..., None]; a[..., :3] = c * (1 - o) + np.array([14, 8, 24]) * o
    return Image.fromarray(a.clip(0, 255).astype(np.uint8), "RGBA")


def lisere(so, avant, plats):
    """Arete eclairee sur le dessus des vraies plateformes : le meme signe partout dans le jeu."""
    a = np.asarray(so).astype(np.float32).copy(); h = a.shape[0]
    for x0, x1, z, *_ in plats:
        y0, y1 = max(0, round(h - z) - 40), round(h - z) + 14; q, b = a[y0:y1, max(0, x0 - 4):x1 + 4], np.asarray(avant).astype(np.float32)[y0:y1, max(0, x0 - 4):x1 + 4]; neuf = np.abs(q[..., :3] - b[..., :3]).max(2) > 6
        haut = np.where(neuf.any(0), neuf.argmax(0), 9999)[None]; yy = np.arange(y1 - y0)[:, None]; k = np.where((yy - haut >= 2) & (yy - haut < 5), .5, np.where((yy - haut >= 5) & (yy - haut < 24), .1, 0))[..., None]; q[..., :3] = q[..., :3] * (1 - k) + np.array([255, 250, 222]) * k
    return Image.fromarray(a.clip(0, 255).astype(np.uint8), "RGBA")


def construit(nom, depart=False):
    global H
    p = PARCOURS[nom]; H = p.get("haut", 555); larg = p["largeur"]; zones = p["zones"]; g = zlib.crc32(nom.encode()) % 9999; rng = np.random.default_rng(g); zone_a = lambda x: [z for x0, z in zones if x0 <= x][-1]
    morceaux = []
    for k, (x0, z) in enumerate(zones):  # sol : une matiere par zone, fondue sur 160 unites
        morceaux.append((x0, R.terrain(p["sol"], larg, H, z, g + k)))
    so, av = [np.asarray(i).astype(np.float32).copy() for i in morceaux[0][1]]
    for x0, (a, b) in morceaux[1:]:
        k = np.clip((np.arange(larg) - x0) / 160 + .5, 0, 1)[None, :, None]; tr = np.clip(R.nuage(H, larg, 12, 3)[..., None] * .5 + .5, 0, 1); k = np.clip((k - tr) * 6 + .5, 0, 1); k = np.where(np.arange(larg)[None, :, None] < x0 - 90, 0, np.where(np.arange(larg)[None, :, None] > x0 + 90, 1, k))
        so = so * (1 - k) + np.asarray(a) * k; av = av * (1 - k) + np.asarray(b) * k
    so, av = Image.fromarray(so.astype(np.uint8), "RGBA"), Image.fromarray(av.astype(np.uint8), "RGBA"); h = R.hauteurs(p["sol"], larg)[:larg]; h = np.append(h, h[-1]); pente = np.abs(np.gradient(np.where(h > -900, h, -300)))
    t = np.asarray(so).astype(np.float32); m = t[..., :3][nd.binary_erosion(t[..., 3] > 128, iterations=45)]; lum = np.median(m.mean(1)) if len(m) > 500 else 70; k = float(np.clip(64 / max(lum, 1), 1, 1.6))   # paroi jamais noire
    if k > 1.02:
        e = lambda i, d: Image.fromarray(np.dstack([np.clip(np.asarray(i)[..., :3] * (1 + (k - 1) * d[..., None]), 0, 255), np.asarray(i)[..., 3]]).astype(np.uint8), "RGBA"); d = np.clip((nd.distance_transform_edt(np.pad(t[..., 3] > 128, ((0, 1), (0, 0)), mode="edge"))[:-1] - 22) / 26, 0, 1); so, av = e(so, d), e(av, d)
    so, av = propre(so), propre(av); terre = so.copy(); peint = not depart and (FRESQUES / f"{nom}.png").exists() and Image.open(FRESQUES / f"{nom}.png").size == so.size   # une fresque d'un ancien trace est ignoree
    if depart:   # image de depart de la fresque : grandes formes derriere, sol devant
        import fresque; q = fresque.structures(nom, h, H); q.alpha_composite(so); so = q
        for i, (x0, x1, z, k) in enumerate(p["plats"]):   # plateformes : la matiere du sol, pour qu'on sache ou marcher
            plateforme(so, x0, x1, z, zone_a(x0), g + i * 7)
    libre = np.ones(larg + 1, bool); occ = np.zeros(larg + 1, bool)
    # meubles qui portent les plateformes, du plus loin au plus proche
    for i, (x0, x1, z, q) in enumerate(p["plats"] if not (depart or peint) else ()):
        zo = zone_a(x0); l = x1 - x0; pl = planche(zo, "meubles"); d, e = dalle(l, zo, g + i * 7); cx = (x0 + x1) / 2; bas = max(-20., h[max(0, x0 + 10):x1 - 10].min())
        if q >= 0 and pl and bas > -15 and z - bas > 24:
            m = pl[q % len(pl)]; haut = round(z - bas); m = ajuste(m, l=l - 8); corps = m.crop((0, min(round(m.height * .3), 40), m.width, m.height)); ht = haut - 8
            if corps.height < ht:   # trop bas : on empile le meme meuble
                pile = Image.new("RGBA", (m.width, ht)); y = ht
                while y > 0:
                    y -= corps.height; pile.alpha_composite(corps, (0, max(0, y)), (0, max(0, -y)))
                corps = pile
            else:
                corps = corps.crop((0, corps.height - ht, corps.width, corps.height)) if corps.height > ht * 1.25 else corps.resize((corps.width, ht), Image.LANCZOS)
            ombre(so, cx, bas + 10, l * 1.1, 12, 110); pose(so, net(teinte(corps, .12, (20, 10, 24))), cx, bas + 8); occ[max(0, x0 - 14):x1 + 14] = True
        elif q == -2:               # palier fixe : deux jambes de force ancrees dans la paroi
            v = Image.new("RGBA", (l, 44)); w = ImageDraw.Draw(v)
            for xx, s in ((16, 1), (l - 17, -1)):
                w.polygon((xx - 4 * s, 0, xx + 34 * s, 0, xx + 26 * s, 6, xx + 4 * s, 10, xx + 4 * s, 40, xx - 4 * s, 44), fill=(74, 46, 40, 255)); w.line((xx + 2 * s, 34, xx + 24 * s, 8), fill=(134, 88, 58, 255), width=4)
            if l < 700:
                pose(so, v, cx, z - 62)
        else:                       # plateau suspendu : deux cordes
            a = np.asarray(so).copy()
            for xx in (x0 + 12, x1 - 12):
                y1 = round(H - z - 8); a[max(0, y1 - 420):y1, xx:xx + 2] = np.where((np.arange(max(0, y1 - 420), y1) % 6 < 3)[:, None, None], (150, 112, 70, 255), (104, 72, 46, 255))
            so = Image.fromarray(a)
        pose(so, net(d), cx, z - 29)
    # objets poses sur l'arriere du sol, et petits elements devant les pieds
    x = 70
    while x < larg - 60:
        ob = planche(zone_a(x), "objets")
        if ob and h[x] > 0 and pente[max(0, x - 34):x + 34].max() < .12 and not occ[max(0, x - 30):x + 30].any() and np.ptp(h[max(0, x - 34):x + 34]) < 5:
            o = ob[rng.integers(len(ob))]; o = ajuste(o, h=int(rng.uniform(*((84, 128) if nom in ("ciel", "mer") else (46, 74))))); o = o.transpose(Image.FLIP_LEFT_RIGHT) if rng.random() < .4 else o; ombre(so, x, h[x] + 11, o.width * 1.05); pose(so, net(teinte(o, .08, (30, 16, 30))), x, h[x] + 9); x += int(o.width + rng.uniform(70, 230))
        else:
            x += 22
    x = 40
    while x < larg - 30:
        de = planche(zone_a(x), "devant")
        if de and h[x] > 0 and np.ptp(h[max(0, x - 14):x + 14]) < 14:
            o = ajuste(de[rng.integers(len(de))], h=int(rng.uniform(17, 33))); o = o.transpose(Image.FLIP_LEFT_RIGHT) if rng.random() < .5 else o; z = h[x] - rng.uniform(13, 19)
            if pente[x] < .1:
                ombre(av, x, z + 2, o.width * 1.1, 5, 110)
            pose(av, net(o), x, z); x += int(o.width + rng.uniform(28, 150))
        else:
            x += 12
    if p.get("plafond"):  # second sol, la tete en bas, avec ses propres objets
        a, b = R.terrain([(0, H - p["plafond"]), (larg, H - p["plafond"])], larg, H, zones[0][1], g + 5); x = 120; terre.alpha_composite(a.transpose(Image.FLIP_TOP_BOTTOM))
        while x < larg - 80:
            ob = planche(zone_a(x), "objets")
            if ob:
                o = ajuste(ob[rng.integers(len(ob))], h=int(rng.uniform(44, 68))); pose(a, net(o), x, H - p["plafond"] + 9); x += int(o.width + rng.uniform(80, 220))
            else:
                break
        so.alpha_composite(a.transpose(Image.FLIP_TOP_BOTTOM)); av.alpha_composite(b.transpose(Image.FLIP_TOP_BOTTOM))
    if depart:
        so.alpha_composite(av); return so, terre
    if peint:
        so = fond_peint(nom, terre, h, larg); import fresque
        if nom not in ("ciel", "mer"):   # en vol, rien ne porte
            so = recule(so, terre, p["plats"], 1. if p["plats"] else 1.25)
        avant = so.copy()
        for i, (x0, x1, z, q) in enumerate(p["plats"]):
            plateforme(so, x0, x1, z, zone_a(x0), g + i * 7)
        so = lisere(so, avant, p["plats"])
    # premier plan : grands objets sombres et flous au bas de l'image, qui passent devant les personnages
    f = FACT["pp"]; n = round(640 + (larg - 640) * f); pp = Image.new("RGBA", (n, H)); x = 260
    while x < n - 120:
        xm = min(larg - 1, max(0, round((x - 320) / f + 320))); de = planche(zone_a(xm), "devant")
        if de and 0 < h[xm] < 235:   # seulement la ou le bas de la carte est a l'ecran
            o = ajuste(de[rng.integers(len(de))], h=int(rng.uniform(52, 86))); b = Image.new("RGBA", (o.width + 12, o.height + 12)); b.paste(o, (6, 6)); o = teinte(b, .58, (22, 10, 26)).filter(ImageFilter.GaussianBlur(1.3)); pose(pp, o, x, -rng.uniform(4, 22))
        x += int(rng.uniform(260, 620))
    couches = dict(lo=(bande(zones, larg, "loin", FACT["lo"], .34, 1.2, 360 + round((H - 360) * .3) if H > 1000 else 555)) if not peint else Image.new('RGBA', (round(640 + (larg - 640) * FACT['lo']), 360 + round((H - 360) * .3) if H > 1000 else 555)), mo=(bande(zones, larg, "moyen", FACT["mo"], .24, .5, 360 + round((H - 360) * .5) if H > 1000 else 555)) if not peint else Image.new('RGBA', (round(640 + (larg - 640) * FACT['mo']), 360 + round((H - 360) * .5) if H > 1000 else 555)), so=so, av=av, pp=pp); n = {}
    for k, im in couches.items():
        for f in D.glob(f"{k}_{nom}_*.*"):
            f.unlink()
        n[k] = []
        for i in range(-(-im.width // L)):
            t = Image.new("RGBA", (L, im.height)); t.paste(im.crop((i * L, 0, min(im.width, (i + 1) * L), im.height)), (0, 0)); vide = t.getchannel("A").getextrema()[1] < 9; n[k].append(int(not vide))
            if not vide:
                (t.convert("RGB") if k == "lo" else t).save(D / f"{k}_{nom}_{i}.webp", quality=91, method=4)
    if p["change"].get("trains"):  # plateforme mobile : le meme plateau que le reste de la carte
        d, _ = dalle(118, zones[0][1], g + 3); net(d).save(D.parent / "sprites" / f"plat_{nom}.png")
    return couches, n


def ensemble(nom, c):
    """Vue de controle : les couches a plat, en trois lignes."""
    larg = c["so"].width; f = Image.new("RGBA", (larg, H), (120, 130, 150, 255))
    for k in ("lo", "mo"):
        for x in range(0, larg, c[k].width):
            f.alpha_composite(c[k].convert("RGBA").crop((0, 0, min(c[k].width, larg - x), H)), (x, 0))
    f.alpha_composite(c["so"]); f.alpha_composite(c["av"]); n = -(-larg // 1960); o = Image.new("RGB", (1960, n * (H - 90)))
    for i in range(n):
        o.paste(f.crop((i * 1960, 90, min(larg, (i + 1) * 1960), H)).convert("RGB"), (0, i * (H - 90)))
    o.save(rf".\Outils\sonde\scene_{nom}.jpg", quality=90)


if __name__ == "__main__":
    for nom in (sys.argv[1].split(",") if len(sys.argv) > 1 else PARCOURS):
        c, n = construit(nom); ensemble(nom, c); print(nom, n, flush=True)
