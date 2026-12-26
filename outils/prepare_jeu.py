"""Assemble tout ce que le jeu utilise, pour les deux versions : ./Web/donnees (decors, sprites, cine, voix, sons, musiques, jeu.json).

Usage : python prepare_jeu.py [decors,sprites,cine,voix,sons,musiques,titre]   (sans argument : tout)
"""
import json
import shutil
import subprocess
import sys
import wave
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage

sys.path[:0] = [r".\dessin\outils", r".\Outils"]
import cine_tout as ct  # noqa: E402
import monde  # noqa: E402
import niveaux  # noqa: E402
import style_ms as ms  # noqa: E402
import suite345  # noqa: E402
import terrains as te  # noqa: E402

D = Path(r".\Web\donnees"); TMP = Path(r".\Outils\sonde\tmp"); ENCRE = (24, 14, 30); SB = ms.JEU / "sprites_ms" / "bandes"; P = ms.JEU / "sources" / "persos"
for x in ("decors", "sprites", "cine", "voix", "sons", "musiques"):
    (D / x).mkdir(parents=True, exist_ok=True)
TMP.mkdir(exist_ok=True)
quoi = set(sys.argv[1].split(",")) if len(sys.argv) > 1 else {"decors", "sprites", "cine", "voix", "sons", "musiques"}


def couleurs(im, n):
    return im.quantize(n, Image.MEDIANCUT, dither=Image.Dither.NONE)


def rose(a):
    """Fond magenta relie, frange nettoyee. Renvoie (couleurs, plein)."""
    r = np.minimum(a[..., 0], a[..., 2]) - a[..., 1]; coin = max(120, np.percentile(r, 98)); m = r < coin * .42; lab, n = ndimage.label(~m)
    m = ~np.isin(lab, 1 + np.flatnonzero(ndimage.sum(~m, lab, range(1, n + 1)) > 60)); m = ndimage.binary_erosion(m, iterations=1, border_value=1)
    f = m & ndimage.binary_dilation(~m, iterations=7) & (r > 8); a[f, 0] -= r[f]; a[f, 2] -= r[f]; return a.clip(0, 255), m


def raccords():
    """Correction de couleur, tres douce, pour que deux tableaux voisins se fondent : {nom: champ 555 x 832 x 3}."""
    import niveaux
    paires = []; P = {}; larg = np.clip(1 - np.arange(832) / 330, 0, 1) ** 1.6
    for c in niveaux.compile_jeu().values() if isinstance(niveaux.compile_jeu(), dict) else niveaux.compile_jeu():
        t = [x for x in c["tableaux"] if x["nom"][0] in "mpaeuvwx"]
        paires += [(a["nom"], b["nom"], round(b["z"] - a["z"])) for a, b in zip(t, t[1:]) if abs(b["x"] - a["x"] - 832) < 3]
    for n in {n for q in paires for n in q[:2]}:
        f = te.T / f"{n}.png"
        if not f.exists():
            return {}
        a = np.asarray(Image.open(f).convert("RGB").resize((832, 555), Image.LANCZOS)).astype(float); P[n] = [ndimage.gaussian_filter1d(a[:, k].mean(1), 34, axis=0) for k in (slice(0, 36), slice(-36, None))]
    D0 = {n: [np.zeros((555, 3)), np.zeros((555, 3))] for n in P}
    for _ in range(30):
        for a, b, dz in paires:  # la ligne y de b correspond a la ligne y - dz de a
            y = np.arange(max(0, dz), min(555, 555 + dz)); e = (P[b][0] + D0[b][0])[y] - (P[a][1] + D0[a][1])[y - dz]
            D0[a][1][y - dz] += e / 4; D0[b][0][y] -= e / 4
    return {n: ndimage.gaussian_filter1d(g, 8, axis=0)[:, None] * larg[None, :, None] + ndimage.gaussian_filter1d(d, 8, axis=0)[:, None] * larg[None, ::-1, None] for n, (g, d) in D0.items()}


RAC = {}
PLAN_UNIQUE = set()  # tableaux dont la separation ne convient pas


def decor(nom):
    if not RAC:
        RAC.update(raccords() or {"": 0})
    if nom in te.TABLEAUX:
        im = Image.open(te.T / "final" / f"{nom}.png").convert("RGB")
    elif (te.T / f"{nom}.png").exists():
        im = Image.open(te.T / f"{nom}.png").convert("RGB")
    else:
        Image.open(te.T / f"{nom}_plan.png").convert("RGB").resize((te.L, te.H)).save(D / "decors" / f"{nom}.png"); return "PROVISOIRE " + nom
    a = np.asarray(im).astype(int).copy(); plan = np.asarray(Image.open(te.T / f"{nom}_plan.png").convert("RGB")).astype(int); trou = (plan == te.MAG).all(2)
    if nom[0] == "c" and trou.any():
        a, m = rose(a); a[~m] = ENCRE; p = ms.reduire(Image.fromarray(a.astype(np.uint8)), (te.L, te.H)); pl = np.asarray(Image.fromarray((m * 255).astype(np.uint8)).resize((te.L, te.H), Image.BOX)) > 127
        o = np.dstack([np.asarray(couleurs(p, 200).convert("RGB")), pl * np.uint8(255)]); Image.fromarray(o).save(D / "decors" / f"{nom}.png", optimize=True); return f"{nom} ciel vide {100 * (1 - pl.mean()):.0f} %"
    if nom in RAC:
        ch = np.dstack([np.asarray(Image.fromarray(RAC[nom][..., k].astype(np.float32)).resize(im.size, Image.BICUBIC)) for k in range(3)]); im = Image.fromarray((np.asarray(im) + ch).clip(0, 255).astype(np.uint8))
    (D / "decors" / f"loin_{nom}.png").unlink(missing_ok=True); pl = te.T / "plans" / f"{nom}_masque.png"; lo = te.T / "plans" / f"{nom}_loin.png"
    if pl.exists() and lo.exists() and nom not in PLAN_UNIQUE:  # deux plans : le proche decoupe, le lointain qui glisse derriere
        l = Image.open(lo).convert("RGB").resize(im.size, Image.LANCZOS)
        if nom in RAC:
            l = Image.fromarray((np.asarray(l) + ch).clip(0, 255).astype(np.uint8))
        couleurs(l.resize((te.L, te.H), Image.LANCZOS), 200).save(D / "decors" / f"loin_{nom}.png", optimize=True) if nom[0] not in "mpe" and nom not in ("w4_pente", "w5_pente", "w6_arrivee", "v8_tour", "v9_tour", "x1_sommet") else None  # ces cartes ont un grand fond continu
        m = np.asarray(Image.open(pl).resize((te.L, te.H), Image.BOX)) > 127; o = np.dstack([np.asarray(couleurs(ms.reduire(im, (te.L, te.H)), 224).convert("RGB")), m * np.uint8(255)]); o = barque(o) if nom == "a2_quai" else o; Image.fromarray(o).save(D / "decors" / f"{nom}.png", optimize=True); return nom + "+"
    couleurs(ms.reduire(im, (te.L, te.H)), 224).save(D / "decors" / f"{nom}.png", optimize=True); return nom


def barque(o, k=55):
    """Maree haute : la barque et l'eau remontent de k, pour que la barque serve vraiment de marche."""
    r = o.copy(); g = o[:, 476:573]; r[:, 476:573] = 0; r[:-k, 476:573] = g[k:]; r[-k:, 476:573] = g[-1:-k - 1:-1]; return r


TACHES = {"lancer": ((1,), .43, .34, 195), "saut": ((4, 5, 6), .5, .5, 256)}  # images ou un reste gris est colle a la chevelure : (images, x max, y max, clarte max)


def cheveux(im, n, bord=False, tache=None):
    """Points blancs ou gris isoles dans une matiere brune ou blonde (reste du fond d'origine) : reprennent la couleur voisine."""
    a = np.asarray(im.convert("RGBA")).copy(); w = a.shape[1] // n; total = 0
    for k in range(n):
        f = a[:, k * w:(k + 1) * w]
        for _ in range(3):
            c = f[..., :3].astype(int); op = f[..., 3] > 0; hi, lo = c.max(2), c.min(2); r, v, b = c[..., 0], c[..., 1], c[..., 2]
            brun = op & (r > v) & (v >= b) & (hi > 60) & ((hi - lo) > .38 * hi) & ((v - b) * 1.0 > .12 * (r - b)); gris = op & (hi > 88) & ((hi - lo) < np.maximum(34, .2 * hi))
            encre = op & (hi < 60); lab, q = ndimage.label(gris, np.ones((3, 3))); change = np.zeros_like(op)
            for j in range(1, q + 1):
                t = lab == j
                if bord:  # ennemis : seulement les gris du contour, jamais les yeux ni les griffes
                    if t.sum() > 10 or hi[t].mean() > 205 or not (t & ndimage.binary_dilation(~op, np.ones((3, 3)), iterations=2)).any():
                        continue
                if t.sum() <= 14 or (t.sum() <= 60 and hi[t].mean() < 185 and np.nonzero(t)[0].mean() < f.shape[0] * .42):  # tache grise dans la chevelure
                    an = ndimage.binary_dilation(t, np.ones((3, 3)), iterations=2) & op & ~t & ~encre
                    if an.sum() and brun[an].mean() >= (.62 if t.sum() <= 14 else .4):
                        change |= t
            if tache and k in tache[0]:
                zone = np.zeros_like(op); zone[:int(op.shape[0] * tache[2]), :int(w * tache[1])] = True; change |= zone & op & (hi > 60) & (hi < tache[3]) & (gris | ((hi - lo) < .5 * hi) & (hi < 195))
            if not change.any():
                break
            _, (iy, ix) = ndimage.distance_transform_edt(~brun, return_indices=True); f[change, :3] = f[iy[change], ix[change], :3]; total += int(change.sum())
    return Image.fromarray(a), total


CIELS = {"ciel_ville": "ciel_ville", "ciel_mer": "plans/m1_mer_loin", "ciel_etoiles": "plans/p2_ciel_loin", "ciel_queue": "fond_q2", "ciel_neige": "plans/w4_pente_loin", "ciel_orage": "plans/v9_tour_loin"}


def ciel():
    """Grands fonds continus, chacun raccorde avec lui-meme."""
    r = []
    for nom, f in CIELS.items():
        f = te.T / f"{f}.png"; f = f if f.exists() else te.T / "ciel_ville.png"
        a = np.asarray(Image.open(f).convert("RGB").resize((1032, 688), Image.LANCZOS)).astype(float)[60:615] if nom != "ciel_queue" else np.asarray(Image.open(f).convert("RGB").resize((1032, 688), Image.LANCZOS)).astype(float)[:555]
        k = np.linspace(0, 1, 200)[None, :, None]; k = k * k * (3 - 2 * k); b = a[:, :832].copy(); b[:, :200] = a[:, :200] * k + a[:, 832:1032] * (1 - k); couleurs(Image.fromarray(b.astype(np.uint8)), 224).save(D / "decors" / f"{nom}.png", optimize=True); r.append(nom)
    return r


A = {}


def pose(nom, im, px=None, dessous=0, n=1, ips=1):
    im = im.convert("RGBA"); im.save(D / "sprites" / f"{nom}.png", optimize=True); w = im.width // n; A[nom] = dict(n=n, w=w, h=im.height, px=round(px if px is not None else w / 2, 1), dessous=dessous, ips=ips)


def montant(source, nom, larg, sombre, miroir):
    """Grand objet de premier plan qui cache les jonctions."""
    a = np.asarray(Image.open(source).convert("RGB")).astype(int)[:, ::-1 if miroir else 1].copy()
    if "tronc_b" in source.name:
        a, m = rose(a)
    else:
        import persos as pe
        m = pe.cle(a, pe.V) < .42; m = ndimage.binary_erosion(m, iterations=1, border_value=1); a[..., 1] = np.minimum(a[..., 1], np.maximum(a[..., 0], a[..., 2]) + 8)
    lab, n = ndimage.label(ndimage.binary_opening(m, iterations=2)); m &= ndimage.binary_dilation(lab == 1 + ndimage.sum(m, lab, range(1, n + 1)).argmax(), iterations=3)
    ys, xs = np.nonzero(m); x0, x1, y0, y1 = xs.min(), xs.max() + 1, ys.min(), ys.max() + 1; z = larg / np.median(m[y0:y1].sum(1)); k = max(1, 700 / ((y1 - y0) * z))
    l, h = round((x1 - x0) * z), round((y1 - y0) * z * k); a = (a * sombre[0] + np.array(sombre[1])).clip(0, 255).astype(np.uint8); a[~m] = ENCRE
    p = np.asarray(couleurs(ms.reduire(Image.fromarray(a).crop((x0, y0, x1, y1)), (l, h)), 64).convert("RGB")); pl = np.asarray(Image.fromarray((m * 255).astype(np.uint8)).crop((x0, y0, x1, y1)).resize((l, h), Image.BOX)) > 127
    pose(nom, Image.fromarray(np.dstack([p, pl * np.uint8(255)])))


def forme(t, f, K=6):
    """Petit dessin net : dessine en grand par f(d, K), reduit, entoure d'encre."""
    g = Image.new("RGBA", (t[0] * K, t[1] * K)); f(ImageDraw.Draw(g), K); a = np.asarray(g.resize(t, Image.BOX)).copy(); m = a[..., 3] > 120; a[m, 3] = 255; a[~m] = 0
    a = np.pad(a, ((1, 1), (1, 1), (0, 0))); m = a[..., 3] > 0; a[ndimage.binary_dilation(m) & ~m] = (*ENCRE, 255); return Image.fromarray(a)


NETS = ("course", "repos", "saut", "lancer", "touchee", "mar_course", "mar_repos", "mar_saut", "mar_lancer", "mar_touchee", "perle_vol", "pyj_course", "pyj_repos", "pyj_saut", "pyj_lancer", "pyj_touchee", "reception", "mar_reception", "pyj_reception")
CONTOUR = ("soldat", "ours_quilles")


def sprites():
    I = json.loads((SB / "bandes.json").read_text())
    for n, i in I.items():
        if n not in ("caisse_surprise",):
            im = Image.open(SB / f"{n}.png").convert("RGBA"); im, q = cheveux(im, i["n"], n in CONTOUR, TACHES.get(n)) if n in NETS + CONTOUR else (im, 0); print(n, q, "points nettoyes") if q else None; im.save(D / "sprites" / f"{n}.png", optimize=True); A[n] = {k: i[k] for k in ("n", "w", "h", "px", "dessous", "ips")}
    if "caisse_surprise" in I:
        pose("cube", Image.open(SB / "caisse_surprise.png"))
    for n in ("boulon_bras", "licorne", "lapin", "train"):
        pose(n, Image.open(ms.JEU / "sprites_ms" / f"{n}.png"))
    pose("tambour", Image.open(r".\Import\sprites\tambour.png")); e = [Image.open(rf".\Import\sprites\etoile_{k}.png").convert("RGBA") for k in range(4)]; b = Image.new("RGBA", (24 * 4, 24))
    for k, x in enumerate(e):
        b.paste(x, (k * 24, 0))
    pose("etoile", b, n=4, ips=8)
    def coeur(d, K):
        for c, o in (((214, 34, 62), 0), ((255, 84, 98), 1.2)):
            d.ellipse((1 * K + o * K, 1 * K + o * K, 9 * K - o * K, 9 * K - o * K), fill=c); d.ellipse((8 * K + o * K, 1 * K + o * K, 16 * K - o * K, 9 * K - o * K), fill=c); d.polygon(((1.6 + o) * K, 6.6 * K, (15.4 - o) * K, 6.6 * K, 8.5 * K, (15.4 - o * 1.5) * K), fill=c)
        d.ellipse((3.4 * K, 3 * K, 6 * K, 5.4 * K), fill=(255, 214, 214))
    pose("coeur", forme((17, 16), coeur))
    def bulle(d, K):
        d.ellipse((0, 0, 16 * K - 1, 16 * K - 1), fill=(120, 214, 240)); d.ellipse((1.6 * K, 1.6 * K, 14 * K, 14 * K), fill=(176, 240, 250)); d.ellipse((3 * K, 5 * K, 13.6 * K, 14.4 * K), fill=(136, 222, 244)); d.ellipse((4 * K, 3 * K, 7.4 * K, 6 * K), fill=(255, 255, 255))
    pose("bulle", forme((16, 16), bulle))
    def boule(d, K):
        d.ellipse((0, 0, 18 * K - 1, 18 * K - 1), fill=(38, 52, 118)); d.ellipse((1 * K, 1 * K, 14 * K, 14 * K), fill=(66, 92, 180)); d.ellipse((3 * K, 2.6 * K, 7.6 * K, 6.6 * K), fill=(190, 214, 255))
        for x, y in ((10, 6), (13, 7), (11, 10)):
            d.ellipse((x * K, y * K, (x + 2) * K, (y + 2) * K), fill=(18, 20, 52))
    pose("boule", forme((18, 18), boule))
    def note(d, K):
        c = (255, 120, 190); d.ellipse((0, 13 * K, 8 * K, 19 * K), fill=c); d.ellipse((10 * K, 11 * K, 18 * K, 17 * K), fill=c); d.rectangle((6 * K, 3 * K, 8 * K, 16 * K), fill=c); d.rectangle((16 * K, 1 * K, 18 * K, 14 * K), fill=c); d.polygon((6 * K, 3 * K, 18 * K, 0, 18 * K, 4 * K, 6 * K, 7 * K), fill=(255, 170, 214))
    pose("note", forme((18, 19), note))
    def ecaille(d, K):
        d.polygon((0, 34 * K, 5 * K, 14 * K, 16 * K, 0, 20 * K, 16 * K, 30 * K, 34 * K), fill=(214, 176, 112)); d.polygon((2 * K, 34 * K, 7 * K, 15 * K, 15.6 * K, 2 * K, 15 * K, 20 * K, 13 * K, 34 * K), fill=(255, 238, 190)); d.polygon((13 * K, 34 * K, 15 * K, 18 * K, 16 * K, 4 * K, 19 * K, 18 * K, 22 * K, 34 * K), fill=(240, 208, 146))
        for y in (12, 20, 28):
            d.line((8 * K, (y + 3) * K, 20 * K, y * K), fill=(196, 150, 92), width=K // 2)
    pose("ecaille", forme((30, 34), ecaille), dessous=4)
    def nacelle(d, K):
        for x in (12, 118):
            d.line((x * K, 38 * K, 65 * K, 2 * K), fill=(214, 176, 112), width=2 * K)
        d.ellipse((60 * K, 0, 70 * K, 10 * K), fill=(240, 196, 80)); d.rounded_rectangle((0, 38 * K, 130 * K, 50 * K), 3 * K, fill=(150, 88, 44)); d.rectangle((2 * K, 38 * K, 128 * K, 42 * K), fill=(226, 160, 84))
        for x in range(20, 130, 22):
            d.line((x * K, 42 * K, x * K, 50 * K), fill=(96, 52, 30), width=K)
    pose("nacelle", forme((130, 51), nacelle), dessous=-29)  # plancher sous les pieds (z + 41)
    def palier(d, K):
        for x in (22, 208):
            c = 1 if x < 100 else -1; d.polygon((x * K, 14 * K, (x + 26 * c) * K, 14 * K, x * K, 40 * K), fill=(96, 56, 34)); d.polygon(((x + 3 * c) * K, 14 * K, (x + 18 * c) * K, 14 * K, (x + 3 * c) * K, 30 * K), fill=(134, 82, 46))
        d.rounded_rectangle((0, 0, 230 * K, 15 * K), 2 * K, fill=(150, 90, 46)); d.rectangle((1 * K, 0, 229 * K, 4 * K), fill=(238, 180, 100)); d.rectangle((1 * K, 11 * K, 229 * K, 15 * K), fill=(104, 58, 32))
        for x in (38, 84, 121, 170, 204):
            d.line((x * K, 1 * K, x * K, 15 * K), fill=(92, 48, 28), width=K)
        for x in range(8, 226, 23):
            d.line((x * K, 7 * K, (x + 13) * K, 7 * K), fill=(178, 112, 60), width=K); d.line(((x + 5) * K, 9 * K, (x + 17) * K, 9 * K), fill=(126, 74, 40), width=K)
    pose("palier", forme((230, 41), palier), dessous=41)
    bande = Image.new("RGBA", (4 * 30, 56))
    for k in range(4):
        def anneau(d, K, k=k):
            for j, c in enumerate(((255, 150, 40), (255, 214, 80), (255, 250, 210))):
                e = (j * 1.4 + (k % 2) * .6) * K; d.ellipse((2 * K + e + (k - 1.5) * K, 1 * K + e, 26 * K - e, 53 * K - e), outline=c, width=round(1.9 * K))
        x = forme((28, 54), anneau); bande.paste(x, (k * 30, 0))
    pose("anneau", bande, n=4, ips=12)
    T = te.T / "tronc_b.png"; nuit = (.42, (4, 8, 40)); jour = (.62, (14, 8, 16))
    for k, mi in (("a", True), ("b", False)):
        montant(T, f"tronc_{k}", 120, jour, mi); montant(T, f"tronc_nuit_{k}", 120, nuit, mi)
        for n, l, s in (("mat", 96, (.8, (0, 0, 6))), ("corail", 150, (.72, (0, 10, 24))), ("lampadaire", 130, (.8, (2, 2, 12))), ("nuage", 130, (.86, (0, 2, 12))), ("rideau", 130, (.72, (0, 4, 20))), ("sapin", 130, (.72, (0, 4, 22)))):
            f = P / f"tronc_{n}.png"
            if f.exists():
                montant(f, f"{n}_{k}", l, s, mi)
    def pois(d, K):
        d.ellipse((0, 0, 14 * K - 1, 14 * K - 1), fill=(70, 140, 44)); d.ellipse((1 * K, 1 * K, 11.5 * K, 11.5 * K), fill=(134, 206, 78)); d.ellipse((3 * K, 2.4 * K, 6.4 * K, 5.4 * K), fill=(226, 255, 190))
    pose("petitpois", forme((14, 14), pois))
    def neige(d, K):
        d.ellipse((0, 0, 16 * K - 1, 16 * K - 1), fill=(150, 184, 226)); d.ellipse((.8 * K, .8 * K, 13.6 * K, 13.6 * K), fill=(240, 248, 255)); d.ellipse((9 * K, 8 * K, 11.5 * K, 10 * K), fill=(200, 220, 244)); d.ellipse((5 * K, 10 * K, 7 * K, 11.6 * K), fill=(200, 220, 244))
    pose("neige", forme((16, 16), neige))
    def chauss(d, K):
        v, r = (92, 168, 96), (150, 84, 170); d.rounded_rectangle((4 * K, 0, 13 * K, 17 * K), 2 * K, fill=v); d.rounded_rectangle((4 * K, 12 * K, 23 * K, 21 * K), 4 * K, fill=v); d.ellipse((17 * K, 12 * K, 23.6 * K, 21 * K), fill=r)
        for y in (3, 8):
            d.rectangle((4 * K, y * K, 13 * K, (y + 2.4) * K), fill=r)
        d.rectangle((4 * K, 0, 13 * K, 1.8 * K), fill=(236, 220, 180)); d.ellipse((6 * K, 14 * K, 9 * K, 17 * K), fill=(236, 220, 180))
    pose("chaussebal", forme((24, 22), chauss))
    A.update({n: V["anims"][n] for n in ("feuille", "cloche", "onde") if n in V.get("anims", {}) and n not in A}); provisoires()
    print(len(A), "sprites")


def provisoires():
    """Tant que les dessins des niveaux 3 a 5 ne sont pas faits : silhouettes de la bonne taille, pour essayer les regles."""
    import persos as pe
    _, _, regle, fixes, _ = suite345.personnages(pe); larg = dict(auto=160, luge=96, velo=64, artichaut=130, artichaut_tir=130, grincheux=130, grincheux_tir=130, biff=70, biff_charge=80, cageot=40, souche=40, glacon=20); faits = []
    for n, h in {**{k: v[0] for k, v in regle.items()}, **fixes}.items():
        if n in A:
            continue
        faits.append(n); base = n[4:] if n.startswith("pyj_") else {"bap_course": "val_course", "bap_repos": "val_repos", "val_saut": "val_course", "val_lancer": "val_repos", "val_touchee": "val_repos", "boulon_repos": "boulon_marche", "boulon_saut": "boulon_marche", "boulon_lancer": "boulon_marche", "boulon_touchee": "boulon_marche", "pyj_luge": "luge"}.get(n)
        if base in A:
            shutil.copy(D / "sprites" / f"{base}.png", D / "sprites" / f"{n}.png"); A[n] = dict(A[base]); continue
        l = larg.get(n, round(h * .8)); c = tuple(90 + sum(map(ord, n)) * k % 140 for k in (3, 7, 11)); im = Image.new("RGBA", (l, h)); d = ImageDraw.Draw(im); d.rounded_rectangle((0, 0, l - 1, h - 1), 6, fill=c, outline=ENCRE, width=2); d.text((3, h // 2 - 5), n[:l // 7], fill="white"); pose(n, im)
    print("SPRITES PROVISOIRES :", faits)


BASES = {1: ct.cm.M.parent, 2: ct.EP2, **suite345.EP}


def lis(ep, f):
    d = json.loads((BASES[ep] / f).read_text(encoding="utf-8")); return {s["n"]: s for s in (d.get("shots", d) if isinstance(d, dict) else d)}


def suites():
    S = {e: (lis(e, "shots.json"), lis(e, "timing.json")) for e in BASES}; r = {}
    for nom, (e, l) in ct.SUITES.items():
        r[nom] = []
        for n in l:
            v = S[e][0][n]["voice"]; a = S[e][1][n]["audio"]; i = f"e{e}_{n:03d}"
            r[nom].append(dict(id=i, qui=v[-1]["who"] if len(v) > 1 else v[0]["who"], texte=" ".join(x["text"].strip() for x in v), voix=i, dur=round(sum(x["dur"] for x in a) + .3 * (len(a) - 1) + .75, 2)))
    return r, S


def voix(S, e, n):
    a = S[e][1][n]["audio"]; ent = [x for q in a for x in ("-i", str(BASES[e] / q["file"]))]
    fc = "".join(f"[{k}:a]aresample=44100,aformat=channel_layouts=mono,apad=pad_dur=0.3[a{k}];" for k in range(len(a))) + "".join(f"[a{k}]" for k in range(len(a))) + f"concat=n={len(a)}:v=0:a=1,loudnorm=I=-17:TP=-1.5[o]"
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", *ent, "-filter_complex", fc, "-map", "[o]", "-ar", "44100", "-b:a", "72k", str(D / "voix" / f"e{e}_{n:03d}.mp3")], check=True)


def image_cine(e, n):
    i = f"e{e}_{n:03d}"; p = ct.ancien(e, n) or ct.cm.SORTIE / f"{i}.png"
    if not p.exists():
        Image.open(ct.source(e, n)).convert("RGB").resize((640, 360), Image.LANCZOS).save(D / "cine" / f"{i}.jpg", quality=88); return i
    Image.open(p).convert("RGB").resize((640, 360), Image.NEAREST).save(D / "cine" / f"{i}.jpg", quality=92, subsampling=0); return None


SR = 44100
rng = np.random.default_rng(1)


def ecris(nom, x, gain=.6):
    x = np.asarray(x, float); x = x / max(1e-9, np.abs(x).max()) * gain; f = min(200, len(x) // 4); x[-f:] *= np.linspace(1, 0, f); w = TMP / f"{nom}.wav"
    with wave.open(str(w), "wb") as h:
        h.setnchannels(1); h.setsampwidth(2); h.setframerate(SR); h.writeframes((x * 32767).astype("<i2").tobytes())
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(w), "-b:a", "96k", str(D / "sons" / f"{nom}.mp3")], check=True)


def tt(s):
    return np.arange(int(SR * s)) / SR


def osc(f, forme="sin"):
    p = 2 * np.pi * np.cumsum(f) / SR; return np.sin(p) if forme == "sin" else np.sign(np.sin(p)) if forme == "carre" else 2 / np.pi * np.arcsin(np.sin(p))


def bruit(n, k):
    return ndimage.uniform_filter1d(rng.standard_normal(n), k)


def sons():
    u = lambda t: np.ones_like(t)
    t = tt(.2); ecris("saut", osc(300 + 1500 * t, "tri") * np.exp(-t * 10))
    t = tt(.07); ecris("pas", bruit(len(t), 40) * np.exp(-t * 60), .5)
    t = tt(.16); ecris("tir", osc(1250 - 4200 * t, "tri") * np.exp(-t * 18) + .5 * osc(2500 * u(t)) * np.exp(-t * 30), .5)
    t = tt(.16); ecris("bulle", osc(380 + 2600 * t) * np.exp(-t * 16), .6)
    t = tt(.1); ecris("touche", osc(520 - 2200 * t, "tri") * np.exp(-t * 34) + .6 * bruit(len(t), 6) * np.exp(-t * 60))
    t = tt(.4); ecris("pouf", bruit(len(t), 14) * np.exp(-t * 11) * np.minimum(1, t * 90) + .06 * osc(880 - 1100 * t) * np.exp(-t * 6))
    t = tt(.34); ecris("rebond", osc(240 + 520 * np.abs(np.sin(t * 22)) * np.exp(-t * 7)) * np.exp(-t * 7))
    t = tt(.42); ecris("etoile", (osc(1318 * u(t)) * (t < .08) + osc(1976 * u(t)) * (t >= .08)) * np.exp(-t * 7), .5)
    t = tt(.6); ecris("coeur", sum(osc(f * u(t)) * (t >= k * .09) * np.exp(-np.maximum(0, t - k * .09) * 7) for k, f in enumerate((659, 831, 988, 1319))), .5)
    t = tt(.35); ecris("aie", osc(560 - 900 * t, "tri") * np.exp(-t * 8), .6)
    t = tt(.7); ecris("boule", bruit(len(t), 90) * (1 + .6 * np.sin(2 * np.pi * 13 * t)) * np.exp(-t * 3), .6)
    t = tt(.35); ecris("note", (osc(740 * (1 + .012 * np.sin(2 * np.pi * 7 * t))) + .4 * osc(1480 * u(t))) * np.exp(-t * 6), .45)
    t = tt(.8); ecris("moteur", osc(70 + 90 * t, "carre") * (1 + .5 * np.sin(2 * np.pi * 30 * t)) * np.exp(-t * 2.4), .35)
    t = tt(.4); ecris("mouette", osc(1500 + 500 * np.sin(np.pi * np.minimum(1, t / .3)) - 500 * t, "tri") * np.sin(np.pi * np.minimum(1, t / .4)) * (1 + .4 * np.sin(2 * np.pi * 45 * t)), .4)
    t = tt(1.1); e = np.sin(np.pi * np.minimum(1, t / 1.1)) ** .6; ecris("rugit", (osc(110 + 60 * np.sin(np.pi * t / 1.1) + 9 * np.sin(2 * np.pi * 27 * t), "carre") * .5 + bruit(len(t), 22) * 2.2) * e, .8)
    t = tt(.5); ecris("siffle", osc(1500 - 1900 * t) * np.minimum(1, t * 20) * np.exp(-t * 2), .3)
    t = tt(.55); f = 233 * (1 + .01 * np.sin(2 * np.pi * 9 * t)); ecris("klaxon", sum(osc(f * k) / k for k in (1, 2, 3, 4, 5)) * np.minimum(1, t * 50) * np.exp(-np.maximum(0, t - .3) * 14), .6)
    t = tt(.3); ecris("choc", bruit(len(t), 10) * np.exp(-t * 20) + .8 * osc(190 - 300 * t) * np.exp(-t * 14))
    t = tt(.9); ecris("atchoum", osc(300 + 420 * np.minimum(1, t / .4), "tri") * (t < .4) * np.minimum(1, t * 6) * .35 + bruit(len(t), 9) * 3 * (t >= .42) * np.exp(-np.maximum(0, t - .42) * 9) + .5 * osc(420 - 300 * t, "carre") * (t >= .42) * np.exp(-np.maximum(0, t - .42) * 12), .7)
    t = tt(2.2); g = [(0, 523), (.14, 659), (.28, 784), (.42, 1047), (.72, 784), (.86, 1047)]; ecris("bravo", sum((osc(q * u(t), "tri") + .5 * osc(2 * q * u(t))) * (t >= d) * np.exp(-np.maximum(0, t - d) * (2.2 if d > .8 else 6)) for d, q in g), .6)


NOMS_SONS = "saut pas tir bulle touche pouf rebond etoile coeur aie boule note moteur mouette rugit siffle klaxon choc bravo atchoum".split()


def musique(f):
    """Boucle : le dernier fondu recouvre le debut."""
    d = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(f)], capture_output=True, text=True).stdout); x = 3; b = d - 6
    fc = f"[0:a]atrim=1:{b},asetpts=N/SR/TB,asplit[p][q];[p]atrim=0:{x},asetpts=N/SR/TB[deb];[q]atrim={x},asetpts=N/SR/TB[suite];[suite][deb]acrossfade=d={x}:c1=qsin:c2=qsin,loudnorm=I=-18:TP=-2[o]"
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(f), "-filter_complex", fc, "-map", "[o]", "-ar", "44100", "-b:a", "128k", str(D / "musiques" / f"{f.stem}.mp3")], check=True); return f.stem


if __name__ == "__main__":
    V = json.loads((D / "jeu.json").read_text(encoding="utf-8")) if (D / "jeu.json").exists() else {}; r, S = suites()
    with ThreadPoolExecutor(8) as ex:
        if "decors" in quoi:
            noms = [n for n in (*te.TABLEAUX, *monde.MONDE)  ]; print(list(ex.map(decor, noms)), ciel())
        if "sprites" in quoi:
            sprites()
        tous = sorted(set(ct.tous()))
        if "cine" in quoi:
            print("cine provisoires :", [x for x in ex.map(lambda q: image_cine(*q), tous) if x])
            t = ms.JEU / "sources" / "titre.png"; im = Image.open(t if t.exists() else D / "cine" / "e1_058.jpg").convert("RGB")
            if im.width / im.height < 16 / 9:
                h = round(im.width * 9 / 16); im = im.crop((0, (im.height - h) // 2, im.width, (im.height + h) // 2))
            ms.reduire(im, (640, 360)).save(D / "cine" / "titre.jpg", quality=93, subsampling=0)
        if "voix" in quoi:
            list(ex.map(lambda q: voix(S, *q), tous)); print(len(tous), "voix")
        if "sons" in quoi:
            sons()
        if "musiques" in quoi:
            print(list(ex.map(musique, sorted((ms.JEU / "sources" / "musique" / "audio" / "musique").glob("*.flac")))))
    cartes = niveaux.compile_jeu()
    if "scenes" in quoi:
        import scenes
        with __import__("concurrent.futures").futures.ProcessPoolExecutor(4) as px:
            list(px.map(scenes.construit, scenes.PARCOURS))
    for c in cartes:
        if c.get("relief"):
            c["couches"] = {k: [int((D / "decors" / f"{k}_{c['id']}_{i}.webp").exists()) for i in range(9) if i <= max([int(f.stem.split("_")[-1]) for f in (D / "decors").glob(f"{k}_{c['id']}_*.webp")], default=-1)] for k in ("lo", "mo", "av", "pp")}; f = D / "sprites" / f"plat_{c['id']}.png"
            if c.get("trains") and f.exists():
                w, h = Image.open(f).size; A[f"plat_{c['id']}"] = dict(n=1, w=w, h=h, px=w / 2, dessous=niveaux.LEVE[c['id']]['train'], ips=1); c["nacelle"] = f"plat_{c['id']}"
    # mode deux joueurs : Boulon la ou il est dans l'histoire (episodes 1 et 5), Valentin ailleurs ; duov : son vehicule
    DUOV = dict(ciel="boulon_avion", mer="val_sousmarin", planche="val_planche", eclair="val_planche", luge="boulon_luge"); ep = 0
    for c in cartes:
        ep += c["titre"].startswith("NIVEAU"); c["duo"] = "boulon" if ep in (1, 5) else "val"
        if c["id"] in DUOV:
            c["duov"] = DUOV[c["id"]]
        if c["id"] == "luge":
            c["persoduo"] = "pyj_luge"
    for c in cartes:
        for k in ("objets", "trains", "tambours", "cines", "coeurs", "bascules"):
            c.setdefault(k, [])
    import lettres; lettres.dessine(pose, D)   # lettres EMILIE, grandes etoiles, panneau de fin de niveau
    (D / "jeu.json").write_text(json.dumps(dict(cartes=cartes, suites=r, loins=sorted(f.stem[5:] for f in (D / "decors").glob("loin_*.png")), sons=NOMS_SONS, anims={**V.get("anims", {}), **A}), ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    import base64; b = {n: base64.b64encode((D / "sons" / f"{n}.mp3").read_bytes()).decode() for n in NOMS_SONS if (D / "sons" / f"{n}.mp3").exists()}  # pour jouer sans serveur, par double-clic
    (D / "jeu.js").write_text("window.DONNEES = " + (D / "jeu.json").read_text(encoding="utf-8") + ";\nwindow.SONS = " + json.dumps(b) + ";\n", encoding="utf-8")
    print("jeu.json", (D / "jeu.json").stat().st_size // 1024, "Ko ; total", sum(f.stat().st_size for f in D.rglob("*") if f.is_file()) // 1048576, "Mo")
