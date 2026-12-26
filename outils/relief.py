"""Constructeur de terrain en relief : un seul terrain continu par carte, sans raccord entre ecrans.

Pour chaque colonne x, la bande de sol peinte (dessus + tranche) est posee le long de la ligne de marche h(x) :
  plat     : dessus large, pieds au milieu ;  descente : dessus plus large, bascule vers la camera ;  montee : le bord avant depasse les pieds et les cache.
Deux images par morceau : sol_<carte>_<i> (derriere les personnages) et av_<carte>_<i> (devant eux). Memes images pour Unreal et le navigateur.
"""
from pathlib import Path

import numpy as np
from scipy import ndimage as nd
from PIL import Image

MAT = Path(r".\dessin\sources\matieres")
PX = 832 / 1248            # une image de matiere fait 832 unites de large
ARR, AVA = 17., 21.        # profondeur du dessus derriere et devant les pieds, sur le plat
RAIDE = 2.                 # au-dela : paroi


def lisse(v, r):
    k = np.hanning(2 * r + 3)[1:-1]; k /= k.sum(); return np.convolve(np.pad(v, r, mode="edge"), k, "valid")


def bruit(n, pas, graine):
    r = np.random.default_rng(graine); p = r.uniform(-1, 1, n // pas + 4); x = np.arange(n) / pas; i = x.astype(int); t = x - i; t = t * t * (3 - 2 * t); return p[i] * (1 - t) + p[i + 1] * t


def nuage(haut, larg, pas, graine):
    """Bruit a deux dimensions, entre -1 et 1 environ (pas de stries)."""
    n = nd.gaussian_filter(np.random.default_rng(graine).normal(size=(haut // 2 + 1, larg // 2 + 1)).astype(np.float32), pas / 2); n = n / (n.std() * 2 + 1e-6); return np.repeat(np.repeat(n, 2, 0), 2, 1)[:haut, :larg]


def lis(zone, role):
    im = Image.open(MAT / f"{zone}__{role}.png").convert("RGB"); return np.asarray(im.resize((round(im.width * PX), round(im.height * PX)), Image.LANCZOS)).astype(np.float32)


def magenta(a):
    r, g, b = a[..., 0], a[..., 1], a[..., 2]; k = np.minimum(r, b) - g; return (k > 70) | (k > 26) & (k > .45 * np.maximum(r, b))


class Bande:
    """Bande de sol peinte : bord arriere mesure colonne par colonne, dessus et tranche redresses."""
    def __init__(s, zone, role, avant=440 * PX):
        a = lis(zone, role); m = magenta(a); y = round(avant); bon = (m[y - 14:y + 60].mean(0) < .1) & (m[y - 34:y - 14].mean(0) < .5); q = np.flatnonzero(bon); assert len(q) > 300, f'{zone} {role} : bord avant introuvable'; q = q[(q > q[0] + 6) & (q < q[-1] - 6)]; a, m = a[:, q[0]:q[-1] + 1], m[:, q[0]:q[-1] + 1]; s.l = a.shape[1]; plein = np.flatnonzero(m[y + 40:].mean(1) > .04); s.bas = min(a.shape[0] - 3, y + 40 + (plein[0] if len(plein) else 9999) - 8); haut = np.array([(lambda r: r[-1] + 3 if len(r) else 0)(np.flatnonzero(m[:y - 18, x])) for x in range(s.l)]); s.haut = np.minimum(lisse(np.median(np.lib.stride_tricks.sliding_window_view(np.pad(haut, 4, mode="edge"), 9), 1), 6), avant - 20); s.haut = np.maximum(s.haut, avant - 112); s.avant = avant
        g = a.copy(); y0 = round(avant) - 6  # le dessus sera ecrase en hauteur : adouci d'abord, sinon il grenaille
        from scipy.ndimage import gaussian_filter1d; g[:y0] = gaussian_filter1d(a, 1.15, axis=0)[:y0]; s.a = g
        s.irreg = haut - s.haut

    def colonne(s, u, v):
        """u : abscisse (tableau), v : 0 bord arriere, 1 bord avant, au-dela : unites sous le bord avant. Plus bas que l'image : la tranche reprend, decalee de cote et fondue."""
        p = s.bas - s.avant - 60; w = np.maximum(v - 1, 0); tour = np.maximum(0, np.floor((w - 36) / p)).astype(int); r = w - tour * p; a = s.point(u, v, r, tour); f = np.clip(1 - (r - 36) / 24, 0, 1) * (tour > 0)
        return a * (1 - f[..., None]) + s.point(u, v, r + p, tour - 1) * f[..., None] if (f > 0).any() else a

    def point(s, u, v, w, tour):
        u0 = (np.floor(u).astype(int) + 263 * np.maximum(tour, 0)) % s.l; h = s.haut[u0]; y = np.where(v <= 1, h + v * (s.avant - h), s.avant + w); y = np.clip(y, 0, s.a.shape[0] - 1.01); i = y.astype(int); t = (y - i)[..., None]
        return s.a[i, u0] * (1 - t) + s.a[i + 1, u0] * t


def bandes(zone, roles):
    r = []
    for x in roles:
        if (MAT / f"{zone}__{x}.png").exists():
            try:
                r.append(Bande(zone, x))
            except AssertionError as e:
                print("IGNORE", e)
    return r


def melange(bandes, x, v, graine):
    """Bandes bout a bout, fondues sur 60 unites : aucune couture visible."""
    l = bandes[0].l - 60; k = np.floor(x / l).astype(int); u = x - k * l; r = np.random.default_rng(graine); ordre = r.integers(0, len(bandes), 400); dec = np.zeros(400, int)  # jamais de miroir : les motifs symetriques se voient
    def val(k, u):
        c = np.zeros(x.shape + (3,), np.float32); choix = ordre[k]; m = dec[k]
        for b in range(len(bandes)):
            for d in (0, 1):
                q = (choix == b) & (m == d)
                if q.any():
                    c[q] = bandes[b].colonne((bandes[b].l - 1 - u[q]) if d else u[q], v[q])
        return c
    c = val(k, u); f = np.clip(u / 60, 0, 1); q = (f < 1) & (k > 0)
    if q.any():
        c[q] = c[q] * f[q][:, None] + val(k - 1, u + l)[q] * (1 - f[q][:, None])
    return c


def hauteurs(sol, larg):
    h = np.full(larg + 1, -999.)
    for (xa, za), (xb, zb) in zip(sol, sol[1:]):
        if xb > xa and abs(zb - za) < RAIDE * (xb - xa):
            x = np.arange(int(np.ceil(xa)), min(larg, int(xb)) + 1); h[x] = np.maximum(h[x], za + (zb - za) * (x - xa) / (xb - xa))
    return h


def terrain(sol, larg, haut, zone, graine=1, roles=("sol1", "sol2")):
    """-> (derriere, devant) : deux images RGBA de larg x haut, z = 0 en bas."""
    B = bandes(zone, roles); h = hauteurs(sol, larg)[:larg]; plein = h > -900; X = np.arange(larg); der = np.zeros((haut, larg, 4), np.float32); dev = der.copy()
    bord = np.flatnonzero(np.abs(np.diff(np.where(plein, h, -400))) > 12); segs = np.split(X, bord + 1); ordre = sorted((s for s in segs if plein[s[0]]), key=lambda s: h[s].mean())
    for s in ordre:                      # du plus bas au plus haut : la paroi du plus haut recouvre le dessus du plus bas
        hs = h[s]; colle = [s[0] == 0 or h[s[0] - 1] > hs[0], s[-1] == larg - 1 or h[min(larg - 1, s[-1] + 1)] > hs[-1]]; g0 = 9 if colle[0] and s[0] > 9 else 0; d0 = 9 if colle[1] and s[-1] < larg - 10 else 0; s = np.arange(s[0] - g0, s[-1] + 1 + d0); hs = np.pad(hs, (g0, d0), mode='edge'); n = len(s);  # le plus bas continue sous la paroi voisine : pas de fente
        p = lisse(np.gradient(hs), 16) if n > 3 else np.zeros(n); mont, desc = np.clip(p, 0, .7), np.clip(-p, 0, .7); g = graine * 97 + int(s[0])
        arr = ARR + 10 * mont + bruit(n, 9, g) * 1.2; ava = AVA + 26 * desc - 48 * mont + bruit(n, 13, g + 1) * 2 + bruit(n, 4, g + 2) * .8; ava = np.maximum(ava, -9)  # montee : le bord avant passe au-dessus des pieds
        # coins arrondis au bord des parois, et debord vers le vide
        for cote in (0, 1):
            d = np.arange(n) if cote == 0 else np.arange(n)[::-1]; bout = colle[cote]
            if not bout:
                k = np.clip(1 - d / 13, 0, 1) ** 2; arr = arr - (ARR + 0) * .75 * k; ava = ava - 5 * k
        zar, zav = hs + arr, hs - ava; Z = haut - 1 - np.arange(haut)[:, None]; dedans = Z <= zar[None]; v = np.where(Z >= zav, (zar - Z) / np.maximum(zar - zav, 1), 1 + (zav - Z))
        yy, xx = np.nonzero(dedans); vv = v[yy, xx]; c = melange(B, s[xx].astype(np.float64), vv, graine)
        loin = vv - 1 + nuage(haut, larg, 9, g + 9)[yy, s[xx]] * 7; kf = np.clip((loin - 26) / 16, 0, 1); q = kf > 0   # la bordure suit la pente ; dessous, la paroi reste d'aplomb (briques, tiroirs et fenetres droits)
        if q.any():
            c2 = melange(B, s[xx][q].astype(np.float64), (31 + hs.max() - (haut - 1 - yy[q])).astype(np.float64), graine); c[q] = c[q] * (1 - kf[q])[:, None] + c2 * kf[q][:, None]
        # lumiere : dessus plus clair sur l'arriere des descentes, liseré clair au bord avant, ombre portee sous le bord, tranche de plus en plus sombre
        f = np.ones(len(vv), np.float32); t = vv <= 1; f[t] = 1 + (.10 * desc[xx] - .12 * mont[xx])[t] + .08 * (vv[t] - .5); b = vv - 1; q = b > 0; f[q] = np.where(b[q] < 2, 1.25, .72 + .42 * np.clip((b[q] - 2) / 26, 0, 1)) * (1 - .38 * np.clip(b[q] / 300, 0, 1))
        for cote in (0, 1):              # parois : arete eclairee a gauche, ombre a droite
            d = xx if cote == 0 else n - 1 - xx; bout = colle[cote]
            if not bout:
                f *= 1 + (.32 if cote == 0 else -.45) * np.exp(-d / 5.)
        c = np.clip(c * f[:, None], 0, 255); a = np.ones(len(vv), np.float32)
        for cote in (0, 1):              # bord des parois irregulier
            d = xx if cote == 0 else n - 1 - xx; bout = colle[cote]
            if not bout:
                w = 2.5 + 2.5 * bruit(haut, 11, g + 5 + cote); a[(d < w[yy]) & (vv > 1)] = 0
        X2 = s[xx]; der[yy, X2, :3] = np.where(a[:, None] > 0, c, der[yy, X2, :3]); der[yy, X2, 3] = np.maximum(der[yy, X2, 3], a * 255)
        dev[yy, X2, 3] = 0               # un terrain plus haut efface le devant du plus bas
        k = (vv > .97) & (a > 0); dev[yy[k], X2[k], :3] = c[k]; dev[yy[k], X2[k], 3] = 255
    # contact doux : ombre legere au pied des parois sur le sol du dessous
    for i in bord:
        if i + 1 < larg and plein[i] and plein[i + 1]:
            bas = i + 1 if h[i] > h[i + 1] else i; sens = 1 if bas == i + 1 else -1
            for k in range(26):
                x = bas + sens * k
                if 0 <= x < larg and abs(h[x] - h[bas]) < 6:
                    y0 = int(haut - 1 - h[x] - ARR); y1 = int(haut - 1 - h[x] + AVA); der[max(0, y0):y1, x, :3] *= .55 + .45 * k / 26
    return [Image.fromarray(np.clip(i, 0, 255).astype(np.uint8), "RGBA") for i in (der, dev)]


HALO = {("bleue", "objets"): (1,), ("caverne", "objets"): (1,), ("foret", "objets"): (2,), ("horloge", "objets"): (5,), ("maison", "objets"): (0,), ("nuit", "objets"): (0, 6), ("nuit", "devant"): (1,), ("phare", "objets"): (0,),
        ("pluie", "objets"): (0,), ("pluie", "devant"): (10,), ("ville", "objets"): (0,), ("ville", "devant"): (5,)}
OTE = {("maison", "objets"): (0,), ("bleue", "objets"): (1,), ("nuit", "objets"): (6,), ("nuit", "devant"): (1,), ("ecole", "devant"): (1,), ("pluie", "devant"): (9,), ("royaume", "devant"): (10,), ("ville", "devant"): (2,), ("ville", "objets"): (3,)}   # carres de sol et objets illisibles


def objets(zone, role, mini=900):
    """Planche magenta -> liste d'images detourees, dans l'ordre de lecture."""
    from scipy import ndimage as nd
    a = lis(zone, role); m = ~magenta(a); m = nd.binary_opening(m, iterations=1); L, n = nd.label(nd.binary_dilation(m, iterations=3)); r = []
    for i, b in enumerate(nd.find_objects(L), 1):
        q = m[b] & (L[b] == i)
        if q.sum() < mini:
            continue
        q = nd.binary_fill_holes(nd.binary_erosion(q)) & ~magenta(a[b]); c = a[b].copy(); bordm = q & ~nd.binary_erosion(q, iterations=2); g = c[..., 1]; c[..., 0] = np.where(bordm, np.minimum(c[..., 0], g + 60), c[..., 0]); c[..., 2] = np.where(bordm, np.minimum(c[..., 2], g + 20), c[..., 2])
        im = Image.fromarray(np.dstack([c, q * 255.]).astype(np.uint8), "RGBA"); r.append((b[0].start // 180, b[1].start, im.crop(im.getbbox())))
    r = [x[2] for x in sorted(r, key=lambda x: x[:2])]
    for i in HALO.get((zone, role), ()):   # lueur rose restee autour d'une lampe
        v = np.asarray(r[i]).copy(); c = v[..., :3].astype(int); m = ((c[..., 0] > c[..., 1] + 38) & (c[..., 2] > c[..., 1] + 14) & (c[..., 0] > 105)) | ((c[..., 0] > 165) & (c[..., 1] > 88) & (c[..., 0] > c[..., 1] + 22) & (c[..., 2] > c[..., 1] - 14)); v[nd.binary_dilation(m), 3] = 0
        l, n = nd.label(v[..., 3] > 0, np.ones((3, 3))); s = nd.sum(v[..., 3] > 0, l, range(1, n + 1)); v[~np.isin(l, 1 + np.flatnonzero(s > .04 * s.max())), 3] = 0; r[i] = Image.fromarray(v, "RGBA"); r[i] = r[i].crop(r[i].getbbox())
    return [x for i, x in enumerate(r) if i not in OTE.get((zone, role), ())]
