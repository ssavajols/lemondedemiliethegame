"""Lettres E-M-I-L-I-E a ramasser et panneau de fin de niveau, communs aux deux versions.

- place(cartes) : ajoute c["lettres"] = [(x, z, rang)] ; appele par niveaux.compile_jeu()
- dessine(pose, dossier) : sprites lettre, lettre_vide, gde_etoile, gde_vide et bilan.png ; appele par prepare_jeu.py
Controle : node essai_lettres.js (chaque lettre est attrapee avec la vraie physique du jeu)
"""
import math

MOT = "ÉMILIE"
# combien de lettres par carte ; six par niveau
PAR_CARTE = dict(boutique=2, nuit=2, ciel=1, sommet=1, port=2, mer=1, ville=1, phare=1, queue=1, envers=2, rue=2, ecole=2,
                 village=2, planche=1, bal=1, horloge=1, eclair=1, flocon=2, luge=2, caverne=2)


def _sol(c, x):
    r = [-999]
    for t in c["tableaux"]:
        for (xa, za), (xb, zb) in zip(t["sol"], t["sol"][1:]):
            if xa <= x <= xb and xb - xa > 12:
                r.append(za + (zb - za) * (x - xa) / (xb - xa))
    return max(r)


def _accessibles(c, plats):
    """Plateformes que l'on peut atteindre de proche en proche depuis le sol, avec une bonne marge de saut."""
    sols = [(a[0], b[0], min(a[1], b[1])) for t in c["tableaux"] for a, b in zip(t["sol"], t["sol"][1:]) if min(a[1], b[1]) > 0 and b[0] - a[0] > 12]
    ok, reste, bouge = list(sols), list(plats), True
    while bouge:
        bouge = False
        for p in list(reste):
            if any(p[2] - q[2] <= 92 and max(p[0] - q[1], q[0] - p[1], 0) <= 100 for q in ok):
                ok.append(p[:3]); reste.remove(p); bouge = True
    return [p for p in plats if p not in reste]


def _envers(c, x):
    """Vrai la ou la pesanteur est retournee."""
    r = False
    for xb, s in sorted(c.get("bascules", [])):
        if x > xb - 90:
            r = s > 0 or x < xb + 90
    return r


def _pied(c, n):
    fin = min([c["largeur"] - 200] + [c["boss"]["arene"] - 80 for _ in [0] if "boss" in c] + [c["fin"]["x"] - 60 for _ in [0] if "fin" in c])
    plats = [p for t in c["tableaux"] for p in t["plats"] if p[2] == p[3] and p[1] - p[0] >= 50]; bons = _accessibles(c, plats); r = []
    for k in range(n):
        vise = 200 + (fin - 200) * (k + .6) / n; cand = []
        for p in bons:
            x = (p[0] + p[1]) / 2
            if 150 < x < fin and not _envers(c, x) and all(abs(x - q[0]) > 500 for q in r) and p[2] + 78 < 440 and p[2] > _sol(c, x) + 40:
                cand.append((abs(x - vise) / fin * 3 - p[2] / 300, x, p[2] + 76))
        if not cand:
            for t in c["tableaux"]:
                for (xa, za), (xb, zb) in zip(t["sol"], t["sol"][1:]):
                    x = (xa + xb) / 2
                    if za == zb > 0 and xb - xa > 90 and 150 < x < fin and not _envers(c, x) and all(abs(x - q[0]) > 400 for q in r):
                        cand.append((abs(x - vise) / fin, x, za + 104))
        r.append(min(cand)[1:])
    return sorted(r)


def _vertical(c, n):
    plats = sorted((p for t in c["tableaux"] for p in t["plats"] if p[1] - p[0] >= 50), key=lambda p: p[2]); p = plats[round(len(plats) * .55)]
    return [((p[0] + p[1]) / 2, p[2] + 76)]


def _glisse(c, n):
    """Au-dessus d'un trou, au sommet du saut."""
    s = [q for t in c["tableaux"] for q in t["sol"]]; trous = [((a[0] + b[0]) / 2, (s[i - 1][1] + s[i + 2][1]) / 2) for i, (a, b) in enumerate(zip(s, s[1:])) if i and a[1] < 0 and b[1] < 0]
    return sorted((x, z + 150) for x, z in (min(trous, key=lambda q: abs(q[0] - c["largeur"] * (k + .55) / n)) for k in range(n)))


def _vol(c, n):
    x = c["largeur"] * .5
    while any(abs(e[1] - x) < 90 for e in c["ennemis"]) and x < c["largeur"] - 700:
        x += 20
    s = 280 + 90 * math.sin((x - 420) / 46 * .42)
    return [(x, 350 if s < 280 else 205)]


def place(cartes):
    k = 0
    for i, c in enumerate(cartes):
        if c["titre"].startswith("NIVEAU"):
            assert k in (0, 6), c["id"]
            k = 0
        n = PAR_CARTE[c["id"]]; f = _vertical if c.get("vertical") else dict(pied=_pied, glisse=_glisse, vol=_vol)[c["mode"]]
        c["lettres"] = [(round(x, 1), round(z, 1), k + j) for j, (x, z) in enumerate(f(c, n))]; k += n
        # chaque fin de niveau a son bilan, le dernier aussi
        if i == len(cartes) - 1 or cartes[i + 1]["titre"].startswith("NIVEAU"):
            v = c.get("fin") or c.get("boss"); m = sum(q["titre"].startswith("NIVEAU") for q in cartes[:i + 1]); v.setdefault("bravo", f"NIVEAU {m} TERMINÉ")
    assert k == 6


# ---------------------------------------------------------------- dessins
def dessine(pose, dossier):
    from PIL import Image, ImageDraw, ImageFilter, ImageFont
    encre = (24, 14, 30, 255); police = lambda t: ImageFont.truetype(r"C:\Windows\Fonts\trebucbd.ttf", round(t)); K = 8; T = 28
    fonds = [(226, 62, 70), (56, 128, 222), (66, 172, 92), (240, 150, 36), (150, 92, 214), (226, 84, 156)]

    def cube(l, c, vide):
        g = Image.new("RGBA", (T * K, T * K)); d = ImageDraw.Draw(g); q = lambda *v: tuple(round(x * K) for x in v)
        if vide:
            d.rounded_rectangle(q(1, 1, 27, 27), 5 * K, fill=(24, 14, 30, 150), outline=(255, 246, 214, 110), width=round(1.4 * K))
            d.text(q(14, 21.5), l, font=police((17 if l == "É" else 19) * K), fill=(255, 246, 214, 90), anchor="ms"); return g.resize((T, T), Image.LANCZOS)
        clair = tuple(min(255, round(x * .55 + 255 * .45)) for x in c); fonce = tuple(round(x * .62) for x in c)
        d.rounded_rectangle(q(0, 0, 28, 28), 6 * K, fill=encre); d.rounded_rectangle(q(1.6, 1.6, 26.4, 26.4), 4.6 * K, fill=(*fonce, 255)); d.rounded_rectangle(q(1.6, 1.6, 26.4, 23.6), 4.6 * K, fill=(*clair, 255)); d.rounded_rectangle(q(3.4, 3.4, 26.4, 23.6), 3.6 * K, fill=(*c, 255))
        d.text(q(14, 21.6), l, font=police((17 if l == "É" else 20) * K), fill=(255, 224, 96, 255), anchor="ms", stroke_width=round(1.5 * K), stroke_fill=encre)
        return g.resize((T, T), Image.LANCZOS)
    for nom, vide in (("lettre", 0), ("lettre_vide", 1)):
        b = Image.new("RGBA", (T * 6, T)); [b.paste(cube(l, fonds[i], vide), (i * T, 0)) for i, l in enumerate(MOT)]; pose(nom, b, n=6, ips=1)

    G = 52
    for nom, plein in (("gde_etoile", 1), ("gde_vide", 0)):
        g = Image.new("RGBA", (G * K, G * K)); d = ImageDraw.Draw(g)
        et = lambda r, dy=0, q=.5: [((G / 2 + math.sin(i * math.pi / 5) * (r if i % 2 == 0 else r * q)) * K, (G / 2 + 2 + dy - math.cos(i * math.pi / 5) * (r if i % 2 == 0 else r * q)) * K) for i in range(10)]
        if plein:
            d.line(et(23) + et(23)[:2], fill=encre, width=5 * K, joint="curve"); d.polygon(et(23), fill=(214, 122, 20, 255)); d.polygon(et(21.5, -1), fill=(255, 200, 44, 255)); d.polygon(et(13, -2), fill=(255, 236, 140, 255))
        else:
            d.line(et(23) + et(23)[:2], fill=(255, 246, 214, 90), width=2 * K, joint="curve"); d.polygon(et(23), fill=(24, 14, 30, 170))
        pose(nom, g.resize((G, G), Image.LANCZOS))

    # panneau 440 x 250, dessine trois fois plus grand ; il se place en (100, 64) sur l'ecran 640 x 360
    Z = 3; W, H = 440 * Z, 250 * Z; q = lambda *v: tuple(round(x * Z) for x in v); im = Image.new("RGBA", (W, H))
    om = Image.new("RGBA", (W, H)); ImageDraw.Draw(om).rounded_rectangle(q(5, 9, 435, 247), 20 * Z, fill=(0, 0, 0, 150)); im.alpha_composite(om.filter(ImageFilter.GaussianBlur(3 * Z)))
    d = ImageDraw.Draw(im); d.rounded_rectangle(q(4, 4, 436, 242), 19 * Z, fill=encre); d.rounded_rectangle(q(6, 6, 434, 240), 17 * Z, fill=(196, 118, 24, 255)); d.rounded_rectangle(q(6, 6, 434, 237), 17 * Z, fill=(255, 206, 70, 255)); d.rounded_rectangle(q(10.5, 10.5, 429.5, 234), 13.5 * Z, fill=encre)
    deg = Image.new("RGBA", (1, H)); [deg.putpixel((0, y), (*(round(a + (b - a) * y / H) for a, b in zip((52, 40, 104), (26, 20, 60))), 255)) for y in range(H)]; m = Image.new("L", (W, H)); ImageDraw.Draw(m).rounded_rectangle(q(12, 12, 428, 232.5), 12 * Z, fill=255); im.paste(deg.resize((W, H)), (0, 0), m)
    rang = Image.new("RGBA", (W, H)); r = ImageDraw.Draw(rang)
    for y in (96, 138, 184):
        r.rounded_rectangle(q(24, y, 416, y + (36 if y != 184 else 30)), 9 * Z, fill=(255, 255, 255, 20))
    im.alpha_composite(rang); d = ImageDraw.Draw(im); t = lambda x, y, s, c=(255, 246, 214, 255), g=14, a="ls": d.text(q(x, y), s, font=police(g * Z), fill=c, anchor=a, stroke_width=4, stroke_fill=encre)
    t(52, 119, "Étoiles"); t(36, 161, "Lettres"); t(36, 204, "Temps"); t(252, 204, "Vies"); t(367, 119, "/", (255, 236, 150, 255), 14, "ms"); t(163, 204, ":", (255, 236, 150, 255), 14, "ms")
    d.rounded_rectangle(q(124, 107, 314, 121), 7 * Z, fill=encre); d.rounded_rectangle(q(126, 109, 312, 119), 5 * Z, fill=(70, 58, 120, 255))
    im.save(dossier / "bilan.png", optimize=True)
