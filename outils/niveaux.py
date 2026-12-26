"""Donnees des deux niveaux, communes a la version Unreal et a la version navigateur. Aucune dependance au moteur.

Positions : (tableau, x, z) dans le tableau ; z = None -> pose au sol. Sortie : jeu.json (coordonnees absolues).
"""
import json
import sys
from pathlib import Path

sys.path.insert(0, r".\dessin\outils")
import monde  # noqa: E402
from calage import CALAGE  # noqa: E402
import terrains as te  # noqa: E402

L, H = te.L, te.H
GEO = {**{n: (t["sol"], t["plats"]) for n, t in te.TABLEAUX.items()}, **{n: (t["sol"], t["plats"]) for n, t in monde.MONDE.items()}, **CALAGE}

# ennemis : (genre, tableau, x[, z]) ; cines : (tableau, x, suite) ; objets : (sprite, tableau, x, z, profondeur)
CARTES = [
    dict(id="boutique", titre="NIVEAU 1", sous="Le magasin de jouets", mode="pied", perso="emilie", musique="boutique", ambiance="poussiere", montant="tronc",
         tableaux=["t1_vitrine", "t2_rayon", "t3_fosse", "t4_reserve", "t5_atelier", "t6_collines", "t7_chateau"], debut=(0, 55, 130), intro="ouverture1",
         ennemis=[("soldat", 0, 640), ("soldat", 0, 760), ("lapin", 1, 120), ("voiture", 1, 790), ("soldat", 1, 640), ("ours", 2, 480), ("soldat", 2, 400), ("lapin", 2, 760),
                  ("soldat", 3, 400), ("ours", 3, 640), ("soldat", 3, 740), ("voiture", 4, 190), ("soldat", 4, 300), ("lapin", 4, 780), ("voiture", 5, 380), ("soldat", 5, 230),
                  ("ours", 5, 740), ("soldat", 6, 110), ("soldat", 6, 430), ("ours", 6, 540)],
         etoiles=[(0, 180, 250), (0, 405, 300), (0, 450, 210), (0, 600, 383), (0, 650, 383), (1, 105, 253), (1, 270, 232), (1, 330, 275), (1, 620, 430), (1, 680, 430), (2, 105, 430),
                  (2, 330, 350), (2, 425, 350), (2, 520, 350), (2, 420, 100), (2, 480, 100), (2, 590, 200), (3, 235, 262), (3, 470, 273), (3, 680, 190), (3, 720, 283), (4, 125, 190),
                  (4, 310, 276), (4, 495, 338), (4, 580, 203), (5, 120, 253), (5, 430, 240), (5, 505, 275), (5, 580, 240), (5, 700, 321), (5, 760, 321), (6, 85, 323), (6, 245, 305),
                  (6, 430, 370), (6, 480, 370)],
         coeurs=[(2, 740, 430), (4, 540, 200)], caisses=[(1, 560, 330), (5, 420, 230)],
         objets=[("lapin", 0, 285, 111, -5), ("licorne", 2, 745, 396, -8), ("boulon_bras", 4, 420, 123.5, -3)],
         trains=[(2, 425, 260)], tambours=[(2, 600, 60), (4, 585, 54)],
         cines=[(1, 70, "betises"), (2, 720, "perle"), (4, 370, "boulon")], fin=dict(x=(6, 700), suite="chateau", vers="nuit")),
    dict(id="nuit", titre="La nuit des jouets", sous="Chut... ils se réveillent !", mode="pied", perso="emilie", musique="nuit", ambiance="lucioles", montant="tronc_nuit",
         tableaux=["n1_clairiere", "n2_coussins", "n3_cubes", "n4_montagne"], debut=(0, 55, 130), intro="nuit",
         ennemis=[("soldat", 0, 330), ("ours", 0, 520), ("lapin", 0, 760), ("voiture", 0, 800), ("soldat", 1, 250), ("ours", 1, 520), ("soldat", 1, 640), ("voiture", 1, 780), ("soldat", 2, 130),
                  ("soldat", 2, 300), ("lapin", 2, 480), ("ours", 2, 630), ("soldat", 2, 770)],
         coeurs=[(1, 640, 370), (3, 290, 230)], caisses=[(1, 260, 260)], cines=[(0, 300, "ours"), (2, 60, "lumiere")],
         boss=dict(genre="dino", tableau=3, x=660, entree=210, avant="boss1", apres="envol", vers="ciel")),
    dict(id="ciel", ciel="ciel_etoiles", titre="L'envol de Perle", sous="Accroche-toi !", mode="vol", perso="perle_vol", musique="envol", ambiance="plumes", montant="nuage", vitesse=48,
         tableaux=["p1_ciel", "p2_ciel", "p1_ciel", "p3_ciel"], debut=(0, 140, 280), intro=None,
         ennemis=[("avion", 0, 700, 330), ("avion", 0, 800, 230), ("ballon", 1, 60, 200), ("avion", 1, 200, 380), ("avion", 1, 260, 300), ("avion", 1, 320, 220), ("ballon", 1, 520, 330), ("ballon", 1, 640, 190),
                  ("avion", 1, 780, 300), ("avion", 2, 40, 400), ("avion", 2, 40, 180), ("ballon", 2, 220, 290), ("avion", 2, 380, 350), ("avion", 2, 440, 280), ("avion", 2, 500, 210), ("ballon", 2, 700, 380),
                  ("ballon", 2, 720, 200), ("avion", 3, 60, 300), ("avion", 3, 140, 380), ("avion", 3, 140, 220), ("ballon", 3, 320, 290)],
         coeurs=[(1, 420, 260), (2, 620, 290)], caisses=[(0, 600, 330), (2, 380, 230)], cines=[], fin=dict(x=(3, 600), suite="sommet", vers="sommet")),
    dict(id="sommet", titre="Le sommet de l'étagère", sous="Boulon a besoin d'aide", mode="pied", perso="emilie", musique="nuit", ambiance="plumes", montant="tronc_nuit",
         tableaux=["n5_sommet"], debut=(0, 55, 130), intro=None, ennemis=[("soldat", 0, 260), ("lapin", 0, 440), ("soldat", 0, 580)], coeurs=[(0, 250, 325)],
         objets=[("boulon_bras", 0, 770, 296, -3)], cines=[], fin=dict(x=(0, 700), suite="fin1", vers="port", bravo="NIVEAU 1 TERMINÉ")),
    dict(id="port", titre="NIVEAU 2", sous="Le port de Tonnerre", mode="pied", perso="mar", compagnon=True, musique="port", ambiance="poussiere", montant="mat",
         tableaux=["a1_plage", "a2_quai", "a3_marche", "a4_jetee"], debut=(0, 55, 120), intro="ouverture2",
         ennemis=[("crabe", 0, 250), ("crabe", 0, 420), ("mouette", 0, 640, 300), ("crabe", 0, 760), ("crabe", 1, 120), ("mouette", 1, 330, 380), ("crabe", 1, 400), ("mouette", 1, 620, 360), ("crabe", 1, 720),
                  ("mouette", 2, 120, 380), ("crabe", 2, 330), ("crabe", 2, 420), ("crabe", 2, 540), ("mouette", 2, 560, 400), ("crabe", 2, 740), ("mouette", 3, 160, 370), ("crabe", 3, 400), ("crabe", 3, 520),
                  ("mouette", 3, 560, 340)],
         coeurs=[(1, 715, 320), (3, 420, 245)], caisses=[(1, 300, 300)], cines=[(0, 380, "trace"), (1, 260, "alerte")], fin=dict(x=(3, 640), suite="plongee", vers="mer")),
    dict(id="mer", ciel="ciel_mer", titre="La Baie Bleue", sous="Le Grillon plonge", mode="vol", perso="grillon", musique="mer", ambiance="bulles", montant="corail", vitesse=42,
         tableaux=["m1_mer", "m2_mer", "m1_mer", "m3_mer"], debut=(0, 140, 280), intro=None,
         ennemis=[("meduse", 0, 620, 220), ("poisson", 0, 720, 340), ("meduse", 0, 820, 260), ("poisson", 1, 60, 200), ("poisson", 1, 140, 380), ("meduse", 1, 260, 300), ("meduse", 1, 360, 200), ("poisson", 1, 420, 320),
                  ("meduse", 1, 560, 380), ("poisson", 1, 640, 240), ("poisson", 1, 700, 300), ("poisson", 1, 760, 360), ("meduse", 2, 60, 220), ("meduse", 2, 130, 340), ("poisson", 2, 260, 260), ("poisson", 2, 360, 400),
                  ("meduse", 2, 440, 180), ("poisson", 2, 560, 300), ("meduse", 2, 640, 380), ("meduse", 2, 720, 260), ("poisson", 3, 60, 200), ("poisson", 3, 60, 380), ("meduse", 3, 200, 300)],
         coeurs=[(1, 480, 260), (2, 500, 330)], caisses=[(0, 570, 330), (2, 300, 300)], cines=[], fin=dict(x=(3, 600), suite="rencontre", vers="ville")),
    dict(id="ville", titre="Tonnerre en ville", sous="Il marche sur la pointe des pattes", mode="pied", perso="mar", compagnon=True, musique="ville", ambiance="lucioles", montant="lampadaire",
         ciel="ciel_ville", geant="tonnerre_marche", tableaux=["c1_ruelle", "c2_toits", "c3_mur"], debut=(0, 55, 130), intro="ville",
         ennemis=[("baril", 0, 280), ("crabe", 0, 420), ("mouette", 0, 520, 380), ("baril", 0, 700), ("crabe", 0, 760), ("crabe", 1, 70), ("mouette", 1, 200, 430), ("crabe", 1, 340), ("mouette", 1, 480, 440),
                  ("baril", 1, 690), ("mouette", 1, 760, 400)],
         coeurs=[(1, 625, 415), (2, 320, 250)], caisses=[(0, 410, 330), (1, 350, 420)], cines=[], boss=dict(genre="klaxon", tableau=2, x=690, entree=230, avant="boss2", apres="regard", vers="phare")),
    dict(id="phare", titre="Le grand phare", sous="Il tourne, et tourne, et tourne", mode="pied", perso="mar", compagnon=True, vertical=True, musique="phare", ambiance="poussiere", montant=None, nacelle="nacelle", trains=[(0, 415, 455)], plus=[(0, 322, 492, 545)],  # palier fixe : on passe meme sans la nacelle
        
         tableaux=["d1_phare", "d2_phare", "d3_phare"], debut=(0, 80, 80), intro="phare",
         ennemis=[("crabe", 0, 420), ("baril", 0, 700, 325), ("mouette", 0, 200, 420), ("crabe", 0, 180, 495), ("baril", 1, 700, 25), ("mouette", 1, 420, 200), ("crabe", 1, 180, 195), ("baril", 1, 680, 365),
                  ("mouette", 1, 600, 480), ("crabe", 2, 420, 65), ("mouette", 2, 650, 260)],
         coeurs=[(1, 170, 240), (2, 700, 190)], caisses=[(1, 415, 330)], cines=[], fin=dict(x=(0, 330), z=1425, suite="oeuf", vers="queue")),
    dict(id="queue", ciel="ciel_queue", titre="Le plus long toboggan du monde", sous="Doucement... doucement...", mode="glisse", perso="mar", musique="envol", ambiance="plumes", montant=None,
         tableaux=[("e1_queue", 220), ("e2_queue", 220), ("e2_queue", 110), ("e2_queue", 0), ("e3_queue", 0)], debut=(0, 60, 660), intro=None,
         ennemis=[("ecaille", 0, 500), ("ecaille", 0, 760), ("ecaille", 1, 200), ("mouette", 1, 420, 330), ("ecaille", 1, 560), ("ecaille", 1, 790), ("ecaille", 2, 150), ("ecaille", 2, 400), ("mouette", 2, 560, 330),
                  ("ecaille", 2, 720), ("ecaille", 3, 120), ("ecaille", 3, 360), ("ecaille", 3, 430), ("ecaille", 3, 740), ("ecaille", 4, 150)],
         coeurs=[(2, 280, 370)], cines=[], fin=dict(x=(4, 660), suite="fin2", vers="generique", bravo="NIVEAU 2 TERMINÉ")),
]

import suite345  # noqa: E402
from parcours import PARCOURS  # noqa: E402
import json  # noqa: E402
LEVE = json.load(open(r".\Outils\leve.json"))
CARTES += suite345.cartes()
next(c for c in CARTES if c["id"] == "queue")["fin"]["vers"] = "envers"


def sol_brut(sol, x):
    c = [za + (zb - za) * (x - xa) / (xb - xa) for (xa, za), (xb, zb) in zip(sol, sol[1:]) if xa <= x <= xb and xb - xa > 12]
    return max(c) if c else 0


def pentes(plats):
    """Chaque plateforme devient un ou plusieurs segments (x0, x1, z0, z1)."""
    r = []
    for p in plats:
        r += [(xa, xb, za, zb) for (xa, za), (xb, zb) in zip(p, p[1:])] if isinstance(p[0], tuple) else [(p[0], p[1], p[2], p[2])]
    return r


def compile_jeu():
    r = []
    for c in CARTES:
        c = {**c, **PARCOURS.get(c["id"], {}).get("change", {})}; vert = c.get("vertical"); T = []; rel = PARCOURS.get(c["id"]); avant = []
        if rel:   # pieds poses sur le dessus peint des plateformes (mesures de leve.py)
            avant = rel["plats"]; rel = {**rel, "plats": [(a, b, z + v, q) for (a, b, z, q), v in zip(avant, LEVE[c["id"]]["plats"])]}
        if rel:
            c["tableaux"] = [next(iter(GEO))] * (3 if vert else -(-rel["largeur"] // L)); c["montant"] = None; c.pop("ciel", None) if not rel.get("ciel") else None; c.pop("etoiles", None); c.pop("geant", None) if not rel.get("geant") else None
        for i, t in enumerate(c["tableaux"]):
            n, oz = (t if isinstance(t, tuple) else (t, 0)); ox = 0 if vert else i * L; oz = i * H if vert else oz
            sol, plats = GEO[n]; plats = list(plats)
            if vert and i:  # etages du phare : les paliers hauts sont des plateformes, le seul sol est en bas
                plats += [(xa, xb, za) for (xa, za), (xb, zb) in zip(sol, sol[1:]) if za == zb]; sol = []
            plats = [*plats, *(p[1:] for p in c.get("plus", []) if p[0] == i)]
            T.append(dict(nom=n, x=ox, z=oz, sol=[(x + ox, z + oz) for x, z in sol], plats=[(a + ox, b + ox, z + oz, y + oz) for a, b, z, y in pentes(plats)],
                          tops=[((p[0][0] + p[-1][0]) / 2 + ox, max(q[1] for q in p) + oz) if isinstance(p[0], tuple) else ((p[0] + p[1]) / 2 + ox, p[2] + oz) for p in plats]))
        if rel:  # carte en relief : un seul sol continu, range dans le premier morceau
            for i, t in enumerate(T):
                t.update(nom=f"so_{c['id']}_{i}", sol=[(float(x), float(z)) for x, z in rel["sol"]] if i == 0 else [], plats=[(float(a), float(b), float(z), float(z)) for a, b, z, _ in rel["plats"] if (i == 0 if vert else a // L == i)], tops=[((a + b) / 2, z) for a, b, z, _ in rel["plats"] if (i == 0 if vert else a // L == i) and b - a < 500])

        def pos(i, x, z=None, dz=0):
            t = T[i] if not (rel and vert) else T[0]
            if rel and z is None:
                return t["x"] + x, sol_brut(rel["sol"], t["x"] + x) + dz
            return t["x"] + x, (sol_brut([(a - t['x'], b - t['z']) for a, b in t['sol']], x) if z is None else z) + t["z"] + dz
        c["tableaux"] = T
        c["largeur"], c["hauteur"] = (L, H * len(T)) if vert else (L * len(T), H)
        c["debut"] = pos(*c["debut"])
        c["ennemis"] = [(e[0], *pos(e[1], e[2], e[3] if len(e) > 3 else None)) for e in c["ennemis"]]
        c["ennemis"] = [(e[0], e[1], next((n[2] for o, n in zip(avant, rel["plats"]) if o[0] <= e[1] <= o[1] and abs(o[2] - e[2]) < 8), e[2])) if rel else e for e in c["ennemis"]]
        if "etoiles" not in c and c["mode"] != "vol":
            # une etoile au bout de chaque plateforme, une guirlande sur les pentes et les trous
            c["etoiles"] = []
            for t in T:
                for m, z in t["tops"]:
                    c["etoiles"] += [(m - 22, z + 34), (m + 22, z + 34)]
                for (xa, za), (xb, zb) in zip(t["sol"], t["sol"][1:]):
                    if za == zb == t["z"] or rel and zb == za < 0:
                        c["etoiles"] += [((xa + xb) / 2 + k * 34, (sol_brut(t["sol"], xa - 3) + 118 if rel else t["z"] + 285) - abs(k) * 22) for k in (-1, 0, 1)]
                    elif za != zb and xb - xa > 60 and min(za, zb) >= 0:
                        k = 5 if c["mode"] == "glisse" else 2
                        c["etoiles"] += [(xa + (xb - xa) * (j + .5) / k, za + (zb - za) * (j + .5) / k + (95 if c["mode"] == "glisse" and j % 2 else 42)) for j in range(k)]
        elif c["mode"] == "vol":
            import math
            c["etoiles"] = [(420 + k * 46, 280 + 90 * math.sin(k * .42)) for k in range(int((c["largeur"] - 900) / 46)) if k % 9 < 6]
        else:
            c["etoiles"] = [pos(*e) for e in c["etoiles"]]
        if rel and c["mode"] == "pied":  # bonus au-dessus des tambours et des plateformes mobiles
            c["etoiles"] += [(pos(*e)[0], pos(*e)[1] + d) for e in c.get("tambours", []) for d in (150, 195, 240)] + [(e[1] + k, e[2] + 82 + max(0, e[4])) for e in c.get("trains", []) if len(e) > 3 for k in (-24, 0, 24)]
        c["coeurs"] = [pos(*e) for e in c["coeurs"]]; c["caisses"] = [pos(*e) for e in c.get("caisses", [])]  # caisse-surprise : tir triple
        c["objets"] = [(o[0], *pos(o[1], o[2], o[3]), o[4]) for o in c.get("objets", [])]
        if rel:   # un objet pose sur une plateforme monte avec elle
            c["objets"] = [(o[0], o[1], next((n[2] + o[2] - p[2] for p, n in zip(avant, rel["plats"]) if p[0] <= o[1] <= p[1] and abs(o[2] - p[2]) < 14), o[2]), *o[3:]) for o in c["objets"]]
        c["trains"] = [(*pos(*e[:3]), *(e[3:] or (148., 0., 0.))) for e in c.get("trains", [])]; c["tambours"] = [pos(*e) for e in c.get("tambours", [])]
        for t in T:
            t["plafond"] = rel.get("plafond") if rel else monde.MONDE.get(t["nom"], {}).get("plafond")
        c["bascules"] = [(pos(i, x, 0)[0], s) for i, x, s in c.get("bascules", [])]
        c["cines"] = [(pos(i, x)[0], s) for i, x, s in c["cines"]]
        if "fin" in c:
            c["fin"] = {**c["fin"], "x": (rel or {}).get("fin", c["fin"]["x"])[1] + T[(rel or {}).get("fin", c["fin"]["x"])[0]]["x"]}
        if rel:
            c["largeur"] = rel["largeur"]; c["relief"] = 1; c["hr"] = c["hauteur"] = rel.get("haut", H)
        if "boss" in c:
            b = {**c["boss"], "tableau": (rel or {}).get("boss_tab", c["boss"]["tableau"])}; x, z = pos(b["tableau"], b["x"]); c["boss"] = {**b, "x": x, "z": z, "entree": T[b["tableau"]]["x"] + b["entree"], "arene": T[b["tableau"]]["x"]}
        r.append(c)
    import lettres
    lettres.place(r); return r


if __name__ == "__main__":
    j = compile_jeu(); p = Path(r".\Import\cartes.json"); p.write_text(json.dumps(j, indent=1), encoding="utf-8")
    for c in j:
        print(c["id"], c["mode"], c["largeur"], "x", c["hauteur"], len(c["ennemis"]), "ennemis", len(c["etoiles"]), "etoiles")
