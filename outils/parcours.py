"""Parcours des cartes en relief : une seule ligne de sol continue par carte (x absolu, z), au lieu d'ecrans juxtaposes.

zones : (x de depart, matiere) ; plats : (x0, x1, z, meuble) avec meuble = -1 pour un plateau suspendu.
Regles : saut de 105 de haut et 150 de long ; paroi a monter <= 95 ; trou <= 130 sans relais ; chaque route haute part d'un meuble a portee.
"""
PARCOURS = {
    "boutique": dict(largeur=5824, zones=[(0, "boutique"), (2860, "atelier"), (4180, "royaume")],
        sol=[(0, 110), (230, 110), (350, 165), (520, 165), (610, 125), (760, 125), (880, 190), (1010, 262), (1180, 262), (1180, 180), (1360, 180), (1450, 225), (1560, 225), (1650, 170), (1710, 170), (1712, -60), (1828, -60), (1830, 170), (2000, 170),
             (2000, 90), (2250, 90), (2360, 60), (2560, 60), (2562, -60), (2858, -60), (2860, 110), (3000, 110), (3120, 185), (3260, 185), (3260, 270), (3460, 270), (3560, 215), (3720, 215), (3720, 130), (3900, 130), (4010, 80), (4200, 80),
             (4340, 150), (4480, 205), (4600, 205), (4720, 150), (4860, 150), (4862, -60), (4988, -60), (4990, 150), (5100, 150), (5240, 235), (5360, 300), (5460, 300), (5560, 260), (5824, 260)],
        plats=[(395, 515, 258, 0), (560, 650, 340, 1), (690, 810, 300, -1), (1210, 1330, 272, 3), (1420, 1540, 318, 2), (1590, 1700, 385, -1), (2050, 2190, 182, 0), (2240, 2330, 266, 1), (2390, 2500, 330, -1), (2650, 2770, 130, -1),
               (3130, 3240, 282, 4), (3300, 3430, 364, 0), (3500, 3600, 335, 5), (3770, 3890, 225, 3), (3950, 4050, 300, -1), (4470, 4590, 300, 0), (4650, 4740, 370, 1), (4890, 4960, 205, -1), (5130, 5220, 285, 4), (5580, 5700, 352, 5)],
        change=dict(objets=[("licorne", 2, 780, 331, -8), ("boulon_bras", 4, 420, 131, -3)], trains=[], tambours=[(2, 816, 60), (4, 500, 130)], coeurs=[(2, 740, 380), (4, 560, 190)], caisses=[(1, 560, 330), (5, 420, 340)],
             ennemis=[("soldat", 0, 640), ("soldat", 0, 720), ("lapin", 1, 280), ("voiture", 1, 790), ("soldat", 1, 640), ("ours", 2, 560), ("soldat", 2, 420), ("lapin", 2, 760), ("soldat", 3, 420), ("ours", 3, 700), ("soldat", 3, 900), ("voiture", 4, 190), ("soldat", 4, 330),
                      ("lapin", 4, 800), ("voiture", 5, 380), ("soldat", 5, 230), ("ours", 5, 640), ("soldat", 6, 60), ("soldat", 6, 430), ("ours", 6, 600)])),
}


def trace(t, larg, z=110):
    """Petit langage : _200 plat ; +60/130 monte ; -50/110 descend ; ^70 paroi vers le haut ; v80 vers le bas ; o120 trou ; P20,110,92,0 plateforme (decalage, largeur, hauteur au-dessus du sol, meuble ou -1) ; T20,150,80,0 plateforme mobile (decalage, hauteur, amplitude en x, en z) ; B40 tambour."""
    x, s, pl, mob, tam = 0, [(0, z)], [], [], []
    for j in t.split():
        a, k = j[0], j[1:]
        if a == "P":
            d, l, h, q = (int(v) for v in k.split(",")); pl.append((x + d, x + d + l, z + h, q)); continue
        if a == "T":
            d, h, ax, az = (int(v) for v in k.split(",")); mob.append((0, x + d, z + h - 41, ax, az, len(mob) * 1.7)); continue
        if a == "B":
            tam.append((0, x + int(k), z)); continue
        if a == "_":
            x += int(k)
        elif a in "+-":
            h, l = (int(v) for v in k.split("/")); x += l; z += h if a == "+" else -h
        elif a in "^v":
            z += int(k) if a == "^" else -int(k)
        elif a == "o":
            l = int(k); s += [(x + 2, -60), (x + l - 2, -60)]; x += l
        s.append((x, z))
    assert x <= larg, (x, larg); s.append((larg, z)); return s, pl, mob, tam


def garnit(sol, plats, larg, genres, debut=260, fin=140, graine=1, elan=150):
    """Pose les adversaires a intervalles reguliers, au sol, loin des trous et des parois."""
    import random
    r = random.Random(graine); vol = {"mouette": 200, "pigeon": 200, "brocohaut": 0, "glacon": 330, "meduse": 170, "poisson": 180}

    def h(x):
        c = [a[1] + (b[1] - a[1]) * (x - a[0]) / (b[0] - a[0]) for a, b in zip(sol, sol[1:]) if a[0] <= x <= b[0] and b[0] - a[0] > 3]; return max(c) if c else -99
    res = []; pas = (larg - debut - fin) / max(1, len(genres))
    for i, g in enumerate(genres):
        for k in range(60):
            x = round(debut + (i + .5) * pas + (r.uniform(-.35, .35) + (k * .02 * (-1) ** k)) * pas); q = [h(x + d) for d in (-46, -20, 0, 20, 46)]
            if min(q) > 0 and (k > 45 or all(h(x + d) > 0 for d in range(-100, elan, 14))) and max(q) - min(q) < 34 and all(abs(x - e[1]) > 60 for e in res):
                res.append((g, x, h(x) + vol[g] if g in vol else None)); break
    return res


def carte(nom, larg, zones, t, genres, z=110, **k):
    sol, plats, mob, tam = trace(t, larg, z); change = k.pop("change", {}); fin = 900 if k.get("boss_tab") else 140
    change["ennemis"] = [(g, 0, x, e) if e is not None else (g, 0, x) for g, x, e in garnit(sol, plats, larg, genres.split(), k.pop("debut", 260), fin, len(nom), 300 if nom in ("planche", "eclair", "luge") else 150)]
    PARCOURS[nom] = dict(largeur=larg, zones=zones, sol=sol, plats=plats, change=dict(trains=mob, tambours=tam, objets=[], plus=[]) | change, **k)


def creuse(nom, trous, ennemis):
    """Trous ajoutes dans un sol deja peint, meme en pente : les bords gardent la hauteur du dessin. Remplace aussi les obstacles (demande du 25/12/2026 : moins de caisses, plus de trous)."""
    p = PARCOURS[nom]; s = [tuple(map(float, q)) for q in p["sol"]]
    h = lambda x: next(za + (zb - za) * (x - xa) / (xb - xa) for (xa, za), (xb, zb) in zip(s, s[1:]) if xa <= x <= xb and xb - xa > 12)
    for a, b in trous:
        ha, hb = h(a), h(b); s = [q for q in s if q[0] < a] + [(a, ha), (a + 2, -60.0), (b - 2, -60.0), (b, hb)] + [q for q in s if q[0] > b]
    p["sol"] = s; p["change"]["ennemis"] = [(g, 0, x) for g, x in ennemis]


ARENE = "P240,110,95,0 P440,110,95,3 _832"
carte("nuit", 4160, [(0, "nuit")], "_260 P-40,120,95,3 +70/150 B65 _130 P0,110,88,0 P130,90,165,-1 -50/120 _80 P20,110,92,4 ^80 _170 T60,190,0,60 +60/140 P30,120,96,1 _140 v90 _150 o120 _110 P10,120,92,0 P150,100,176,-1 +90/170 T40,185,90,0 _150 -60/120 _70 o290 P-232,154,20,-1 ^40 _170 P-120,110,94,5 -70/150 _130 P10,110,90,2 +50/110 _100 -80/150 _90",
      "soldat ours soldat lapin voiture soldat ours lapin soldat voiture soldat", boss_tab=4, change=dict(coeurs=[(1, 640, 400), (4, 290, 240)], caisses=[(1, 160, 330)]))
carte("sommet", 3328, [(0, "nuit")], "_220 +90/170 P20,120,92,0 _150 ^80 _130 P20,110,95,3 o120 T60,170,0,50 _140 +60/120 _110 v70 _120 -90/180 _120 P10,110,92,1 P130,90,170,-1 o125 _150 +70/140 T70,180,0,60 _140 ^80 _150 P-130,100,94,2 o290 P-232,154,10,-1 _150 v70 _120 +60/120", "soldat lapin soldat ours voiture soldat lapin ours", fin=(3, 700), change=dict(coeurs=[(1, 60, 330)], objets=[("boulon_bras", 1, 760, None, -3)]))
carte("port", 4160, [(0, "port")], "_240 -40/110 _110 P0,120,92,4 +90/190 _140 P-100,120,94,1 P60,110,176,-1 ^70 T80,170,60,0 _160 v70 o125 _150 P20,120,95,1 -60/130 _110 P30,110,90,3 ^80 B70 _150 P0,110,95,0 +60/130 _130 T150,150,90,0 o300 P-242,164,-10,-1 _160 P20,110,92,2 -90/180 _120 P-20,120,94,5 +50/100 _120 P20,130,92,1 ^70 _120 -80/170 _110 o120 _200",
      "crabe crabe mouette crabe crabe mouette crabe crabe mouette crabe crabe mouette crabe", fin=(4, 640), change=dict(coeurs=[(2, 100, 330), (4, 120, 260)], caisses=[(1, 300, 340)]))
carte("ville", 4160, [(0, "ville")], "_250 +60/120 _110 P-60,110,94,0 ^90 T90,185,0,50 _170 P40,100,95,3 v90 _120 o125 _150 P10,110,90,4 +100/190 _120 P-80,110,94,2 ^70 _150 T140,140,80,0 o280 P-222,154,10,-1 _130 P10,110,95,0 -90/170 _100 v60 B60 _130 P0,120,92,5 +60/120 _120 o120 _130 -70/140 _60",
      "baril crabe mouette baril crabe crabe mouette crabe mouette baril mouette", boss_tab=4, geant=1, ciel=1, change=dict(coeurs=[(2, 200, 380), (4, 320, 250)], caisses=[(1, 350, 380)]))
carte("envers", 4160, [(0, "maison")], "_300 P-20,130,92,0 P160,110,95,3 _380 P-40,110,170,-1 _408 o340 _220 P0,140,92,2 ^60 _190 v60 _200 P0,110,92,4 B60 +50/120 _150 ^60 _140 P0,120,92,1 -60/140 _130 o120 _170 P-40,120,92,5 -50/120 _130 P0,110,92,2 ^60 _150 P-60,110,92,3 o125 _150 -60/130", "pois brocoloup brocoloup brocoloup pois brocoloup carotte brocoloup pois carotte", fin=(4, 700), plafond=430, change=dict(coeurs=[(2, 250, 280)], caisses=[(1, 425, 300)]))
carte("rue", 4160, [(0, "bleue")], "_230 +50/120 P10,120,130,0 _150 P60,110,220,-1 -50/120 _110 T180,190,110,0 o360 P-300,110,60,-1 P-130,100,120,-1 _170 P20,110,130,2 ^90 T70,190,0,60 _150 +60/130 _110 P-60,110,150,1 T170,170,0,55 o340 P-242,144,90,-1 _160 v90 _120 P10,130,130,5 ^90 _120 ^80 _150 P10,120,130,2 -80/170 _130 o200 P-140,80,10,-1 _150 +70/150 _120",
      "brocoloup carotte brocoloup pois carotte brocoloup pois brocoloup carotte pois", fin=(4, 720), change=dict(coeurs=[(1, 475, 330), (3, 300, 330)], caisses=[(0, 480, 340)]))
carte("ecole", 4160, [(0, "bleue"), (900, "ecole")], "_200 -90/170 _150 P-30,120,92,3 _130 P30,120,95,2 +60/120 _130 ^80 B120 _160 P20,110,95,1 v80 _150 P10,120,92,0 o125 _160 P0,110,94,5 P130,110,178,-1 +80/160 _120 -60/120 _110 T140,150,90,0 o280 P-227,164,15,-1 _150 P0,110,95,4 ^70 _130 -90/170 _90 P-20,110,92,2",
      "brocoloup carotte pois brocoloup carotte pois brocoloup carotte brocoloup pois", z=200, boss_tab=4, change=dict(coeurs=[(1, 690, 300), (4, 290, 250)], caisses=[(2, 150, 360)]))
carte("village", 4160, [(0, "village")], "_230 +60/140 _110 P-70,120,94,0 P80,110,180,-1 ^70 _150 -90/180 _130 P0,120,92,4 o125 _160 P20,110,95,2 +50/100 _140 P0,130,94,5 v70 B70 _140 +110/200 _130 P-60,110,94,1 T145,150,95,0 o290 P-232,154,0,-1 _150 -80/160 _120 P0,120,92,3 ^80 T60,190,0,55 _140 P10,110,95,0 v80 _130 o120 _140 +60/130 _90",
      "poule foin poule pigeon poule velo poule pigeon foin poule pigeon velo poule", fin=(4, 740), change=dict(coeurs=[(1, 395, 380), (3, 750, 330)], caisses=[(2, 150, 300)], cines=[(0, 200, "an1996"), (3, 330, "banc")]))
carte("planche", 5824, [(0, "village")], "_420 +50/160 _50 o110 _40 -50/170 _260 o110 _260 +70/200 _160 o120 _220 -70/220 _100 o120 _80 +60/170 _150 o120 _240 -60/190 _50 o110 _40 +60/180 _240 o130 _260 +70/210 _170 o150 _230 -90/260", "cageot cageot cageot pigeon cageot cageot pigeon cageot cageot cageot pigeon cageot cageot cageot pigeon cageot", debut=560, fin=(6, 700), change=dict(coeurs=[(2, 620, 280)], debut=(0, 200, None)))
PARCOURS["planche"]["change"]["ennemis"] = [("cageot", 0, 1640), ("pigeon", 0, 2330), ("cageot", 0, 3480), ("pigeon", 0, 4740), ("cageot", 0, 5450)]
carte("bal", 2496, [(0, "bal")], "_260 P-20,120,92,2 +60/130 _140 P0,110,94,1 P130,100,176,-1 ^70 T70,185,60,0 _150 -70/140 _110 P0,120,92,4 o125 _150 P20,110,95,0 v40 _120", "meduse poisson meduse poisson meduse poisson", boss_tab=2, change=dict(coeurs=[(1, 60, 330), (2, 290, 250)], caisses=[(0, 600, 380)]))
carte("eclair", 5824, [(0, "pluie")], "_380 +50/170 _70 o120 _30 -50/170 _240 o130 _280 +60/200 _200 o140 _260 -60/200 _300 o150 _280 +90/280 _60 o130 _30 -40/160 _180 o140 _300 +40/170 _60 o130 _30 -90/300 _260", "cageot cageot cageot cageot cageot cageot cageot cageot cageot cageot cageot", debut=560, fin=(6, 560), change=dict(coeurs=[(2, 400, 260)]))
PARCOURS["eclair"]["change"]["ennemis"] = [("cageot", 0, x) for x in (1650, 2510, 3340, 5320)]   # moins de caisses, plus de trous (demande du 25/12/2026)
carte("flocon", 4160, [(0, "flocon")], "_240 P-20,110,92,2 +70/150 _130 P0,120,95,0 ^70 B40 _150 P60,100,92,-1 -90/170 _130 P0,110,90,3 o125 _150 +90/180 _120 P-60,120,94,0 v80 _130 P20,110,92,4 ^90 T50,190,0,55 _130 ^70 _150 P0,100,94,1 T140,150,90,0 o280 P-227,154,-10,-1 _150 -80/160 _110 P-20,110,94,5 +50/110 _130 o120 _140 -60/130 _110",
      "canard bonhomme canard chaussette bonhomme canard chaussette canard bonhomme chaussette canard", fin=(4, 720), change=dict(coeurs=[(1, 435, 380), (3, 230, 370)], caisses=[(0, 480, 360)], cines=[(0, 420, "lou"), (1, 560, "grincheux")]))
carte("luge", 5824, [(0, "foret")], "_120 -90/420 _160 o120 -80/360 +30/110 _120 -110/440 _140 o125 -70/330 _150 +30/120 -100/420 _150 o120 -90/380 _120 +70/190 _150 o130 -60/300 _120 +50/160 _140 -70/320 -60/220", "souche souche souche souche souche souche souche souche souche souche souche souche souche", z=650, haut=832, debut=420, fin=(6, 700), change=dict(coeurs=[(2, 280, 520)], tableaux=1, debut=(0, 60, None)))
carte("caverne", 4160, [(0, "caverne")], "_250 +60/130 _130 P-60,120,94,0 -60/120 _110 P0,110,92,2 o125 _150 ^80 T70,185,0,60 _140 P0,100,95,1 +70/140 _120 T145,150,95,0 o290 P-237,154,-5,-1 _140 -90/170 _120 P0,120,92,4 v60 _130 P20,110,94,5 ^90 B70 _150 o125 _140 P0,110,92,0 -80/160 _70",
      "chaussette glacon chaussette glacon chaussette glacon chaussette glacon chaussette glacon", boss_tab=4, change=dict(coeurs=[(1, 235, 300), (4, 290, 250)], caisses=[(2, 125, 330)]))
# vol : le sol n'est qu'un decor, sous la zone de jeu
PARCOURS["ciel"] = dict(largeur=3328, zones=[(0, "ciel")], sol=trace("_200 +18/160 _180 -26/200 _160 +30/190 _120 -20/180 _200 +16/150 _140 -24/210 _180 +26/180 _160 -18/160", 3328, 104)[0], plats=[], change=dict(objets=[]))
PARCOURS["mer"] = dict(largeur=3328, zones=[(0, "mer")], sol=trace("_160 +26/180 _140 -30/170 _180 +34/210 _120 -22/160 _150 +20/140 _200 -30/200 _140 +24/190 _160", 3328, 102)[0], plats=[], change=dict(objets=[]))
MURS = [(0, 1700), (24, 1700), (26, 70), (806, 70), (808, 1700), (832, 1700)]
PARCOURS["phare"] = dict(largeur=832, haut=1664, zones=[(0, "phare")], sol=MURS, plats=[(60, 260, 155, -2), (285, 430, 240, -2), (465, 770, 325, -2), (330, 440, 410, -2), (60, 300, 495, -2), (335, 485, 580, -2), (520, 770, 665, -2), (380, 500, 750, -2), (200, 345, 835, -2), (60, 170, 920, -2),
    (205, 340, 1005, -2), (375, 640, 1090, -2), (675, 800, 1175, -2), (480, 640, 1260, -2), (260, 445, 1345, -2), (0, 832, 1430, -2)],
    change=dict(plus=[], tambours=[], objets=[], trains=[(0, 640, 455, 0, 70, 0.), (0, 610, 850, 110, 0, 1.), (0, 90, 1130, 0, 90, 2.)], coeurs=[(0, 95, 975), (0, 745, 1230)], caisses=[(0, 640, 610)],
                ennemis=[("crabe", 0, 420), ("baril", 0, 720, 325), ("mouette", 0, 200, 420), ("crabe", 0, 180, 495), ("baril", 0, 730, 665), ("mouette", 0, 420, 830), ("crabe", 0, 250, 835), ("mouette", 0, 600, 1010), ("crabe", 0, 510, 1090), ("mouette", 0, 300, 1180), ("crabe", 0, 310, 1345)]))
PARCOURS["horloge"] = dict(largeur=832, haut=1664, zones=[(0, "horloge")], sol=MURS, plats=[(560, 780, 155, -2), (400, 525, 240, -2), (100, 365, 325, -2), (400, 505, 410, -2), (540, 780, 495, -2), (640, 780, 580, -2), (450, 605, 665, -2), (250, 415, 750, -2), (70, 215, 835, -2),
    (250, 360, 920, -2), (395, 515, 1005, -2), (550, 780, 1090, -2), (400, 515, 1175, -2), (190, 365, 1260, -2), (400, 640, 1345, -2), (0, 832, 1430, -2)],
    change=dict(plus=[], tambours=[], objets=[], trains=[(0, 150, 470, 0, 80, 0.), (0, 660, 760, 90, 0, 1.), (0, 150, 1080, 60, 60, 2.)], coeurs=[(0, 105, 890), (0, 700, 1145)], caisses=[(0, 710, 635)],
                ennemis=[("chat", 0, 640), ("pigeon", 0, 620, 560), ("chat", 0, 200, 325), ("chat", 0, 660, 495), ("pigeon", 0, 300, 640), ("chat", 0, 280, 750), ("pigeon", 0, 560, 930), ("chat", 0, 670, 1090), ("pigeon", 0, 300, 1130), ("chat", 0, 530, 1345)]))
carte("queue", 5824, [(0, "queue")], "_100 -80/420 +40/160 -110/460 _100 +30/110 -90/400 _90 -100/480 +40/170 -60/420 _120 +50/200 _110 -80/420 +30/140 -90/460 _120 -60/380", "ecaille ecaille mouette ecaille ecaille ecaille ecaille mouette ecaille ecaille ecaille mouette ecaille ecaille ecaille mouette ecaille ecaille", z=650, haut=832, debut=420, fin=(6, 660), change=dict(coeurs=[(2, 280, 520)], tableaux=1, debut=(0, 60, None)))
for k in ("nuit", "ville", "ecole", "bal", "caverne"):  # arene de boss : plate, deux meubles
    p = PARCOURS[k]; a = p["largeur"] - 832; s = [q for q in p["sol"] if q[0] < a - 170]; z = 110; p["sol"] = s + [(a - 170, s[-1][1]), (a - 20, z), (p["largeur"], z)]; p["plats"] = [q for q in p["plats"] if q[1] < a - 170] + ([] if k in ("bal", "caverne") else [(a + 240, a + 350, z + 95, 0), (a + 440, a + 550, z + 95, 2)])
    p["change"]["ennemis"] = [e for e in p["change"]["ennemis"] if e[2] < a - 160]
# dalles peintes identiques aux vraies : elles portent maintenant le joueur (retour du 25/12/2026)
for n, a, b, z in [('boutique', 4920, 5030, 283), ('port', 1008, 1125, 253), ('ville', 1006, 1110, 362), ('envers', 773, 867, 278), ('envers', 918, 1032, 200), ('envers', 1998, 2167, 295), ('rue', 836, 950, 372), ('rue', 2028, 2132, 400), ('ecole', 1030, 1150, 306), ('ecole', 1965, 2162, 335), ('ecole', 3013, 3122, 301), ('village', 836, 944, 343), ('flocon', 843, 937, 274), ('bal', 233, 360, 266)]:
    PARCOURS[n]["plats"] = [*PARCOURS[n]["plats"], (a, b, z, -1)]
creuse("queue", [(1140, 1250), (2010, 2125), (2920, 3030), (3780, 3895), (4490, 4605)], [("ecaille", 680), ("ecaille", 1640), ("mouette", 2440), ("ecaille", 3400), ("mouette", 4200), ("ecaille", 5050), ("ecaille", 5450)])
creuse("luge", [(1295, 1410), (2620, 2735), (3790, 3905), (4965, 5085)], [("souche", 1700), ("souche", 2370), ("souche", 3060), ("souche", 4660), ("souche", 5420)])

