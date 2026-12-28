"""Web/donnees -> fichiers et tableaux pour Unreal : ImportUE/{tex,texte,sons}, et ImportUE/jeu_ue.json (DSL, variables, valeurs).

Usage : python prepare_ue.py [code]   ("code" : ne refait que le DSL et les tableaux)
"""
import json
import math
import shutil
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, r".\Outils")
import pont  # noqa: E402
import traduit  # noqa: E402

W = Path(r".\Web\donnees"); U = Path(r".\ImportUE"); J = json.loads((W / "jeu.json").read_text(encoding="utf-8")); A = J["anims"]; code = "code" in sys.argv
for d in ("tex", "texte", "sons", "couches"):
    (U / d).mkdir(parents=True, exist_ok=True)
NE, NB, NT, NX, NP = 40, 20, 36, 90, 110
TEX, INF = [], []          # chemin d'import, (n, w, h, px, dessous, ips)


def ajoute(nom, sous, n=1, w=1, h=1, px=0, dessous=0, ips=1):
    TEX.append(f"{sous}/{nom}"); INF.append((n, w, h, px, dessous, ips)); C[f"S_{nom}"] = len(TEX) - 1; return len(TEX) - 1


C = dict(NE=NE, NB=NB, NT=NT, NX=NX, NP=NP)
# ---------------------------------------------------------------- sprites et decors
for n in sorted(A):  # l'ordre alphabetique garde les paires <montant>_a / <montant>_b voisines
    a = A[n]; ajoute(n, "tex", a["n"], a["w"], a["h"], a["px"], a["dessous"], a["ips"])
    if not code:
        shutil.copy(W / "sprites" / f"{n}.png", U / "tex" / f"{n}.png")
for f in sorted((W / "decors").glob("*.webp")):  # couches des cartes ; hauteur completee au multiple de 4 pour la compression
    im = Image.open(f); h = -(-im.height // 4) * 4; ajoute(f.stem, "couches", 1, 832, h); s = U / "couches" / f"{f.stem}.png"
    if not code and (not s.exists() or s.stat().st_mtime < f.stat().st_mtime):
        a = np.asarray(im.convert("RGB" if f.stem.startswith("lo_") else "RGBA")); Image.fromarray(np.pad(a, ((0, h - a.shape[0]), (0, 0), (0, 0)), mode="edge")).save(s)
if not code:
    for s in (U / "couches").glob("*.png"):
        if not (W / "decors" / f"{s.stem}.webp").exists():
            s.unlink()
Z = 3; POL = lambda t: ImageFont.truetype(r"C:\Windows\Fonts\trebucbd.ttf", round(t * Z)); ENCRE = (24, 14, 30, 255); OR = (255, 208, 50, 255); CREME = (255, 246, 214, 255)


def texte(nom, w, h, lignes, fond=(0, 0, 0, 0)):
    """lignes : (texte, y du bas des lettres, taille, couleur, contour)"""
    ajoute(nom, "texte", 1, w, h)
    if code:
        return
    im = Image.new("RGBA", (w * Z, h * Z), fond); d = ImageDraw.Draw(im)
    for s, y, t, c, b in lignes:
        d.text((w * Z / 2, y * Z), s, font=POL(t), fill=c, anchor="ms", stroke_width=round(b * Z / 2), stroke_fill=ENCRE)
    im.save(U / "texte" / f"{nom}.png")


def double(nom, s, choix=0):
    """Ligne de menu : etat normal puis etat choisi, toujours voisins."""
    t = 16 if len(s) < 34 else 13; texte(nom, 300, 25, [(s, 18, t, CREME, 3)]); texte(nom + "_x", 300, 25, [(f"<  {s}  >" if choix else s, 18, t + (len(s) < 34), OR, 3)]); return C[f"S_{nom}"]


for c in J["cartes"]:
    texte(f"ti_{c['id']}", 640, 80, [(c["titre"], 36, 28, OR, 6), (c["sous"], 60, 14, CREME, 3)])
    bv = c.get("fin", c.get("boss", {})).get("bravo")
    if bv:
        texte(f"br_{c['id']}", 640, 60, [(bv, 40, 34, OR, 6)])
TITRE = json.loads((W / "titre.json").read_text()); C.update(TLX=float(TITRE["logo"][0]), TLY=float(TITRE["logo"][1]), TMX=float(TITRE["menu"][0]), TMY=float(TITRE["menu"][1]))
NIV = [i for i, c in enumerate(J["cartes"]) if c["titre"].startswith("NIVEAU")]
for k, i in enumerate(NIV):
    double(f"t_niv_{k}", f"Niveau {k + 1} : {J['cartes'][i]['sous']}", 1)
for k, s in enumerate(("facile", "normal")):
    double(f"t_dif_{k}", f"Difficulté : {s}", 1)
for k, s in enumerate(("activé", "coupé")):
    double(f"t_son_{k}", f"Son : {s}", 1)
for k in range(12):
    double(f"t_mus_{k}", "Musique : " + (f"{k * 10} %" if k < 11 else "coupé"), 1)
for k in range(12):
    double(f"t_eff_{k}", "Effets et voix : " + (f"{k * 10} %" if k < 11 else "coupé"), 1)
for k, s in enumerate(("À deux sur ce PC : non", "À deux sur ce PC : oui")):
    double(f"t_duo_{k}", s, 1)
for k, (s, q) in enumerate((("Valentin", (127, 230, 216, 255)), ("Boulon", (127, 230, 216, 255)), ("Émilie", (255, 214, 80, 255)))):
    texte(f"t_nom_{k}", 70, 16, [(s, 13, 12, q, 2)])
for k, s in enumerate(("Jouer en ligne", "En ligne : ton ami peut venir", "En ligne : à deux")):
    double(f"t_ligne_{k}", s)
for k, s in enumerate(("L'autre joueur est là !", "L'autre joueur est parti", "L'hôte a quitté la partie.", "La connexion a été coupée.")):
    texte(f"t_l_info_{k}", 400, 22, [(s, 16, 14, OR, 3)])
texte("t_l_hote", 400, 22, [("En attente de l'hôte...", 16, 16, OR, 3)]); texte("t_l_charge", 400, 22, [("L'autre joueur charge le niveau...", 16, 15, OR, 3)]); texte("t_suite_inv", 440, 18, [("L'hôte lance la suite", 13, 11, CREME, 2)])
texte("t_cloche", 400, 22, [("Tire sur une cloche pour l'étourdir !", 16, 15, CREME, 4)]); texte("t_vasy", 400, 22, [("Vas-y, tire sur lui !", 16, 15, CREME, 4)])
ajoute("t_fleche", "texte", 1, 32, 32)
if not code:
    im = Image.new("RGBA", (32 * Z, 32 * Z)); q = [(16, 28), (4, 14), (11, 14), (11, 4), (21, 4), (21, 14), (28, 14)]; q = [(x * Z, y * Z) for x, y in q]; d = ImageDraw.Draw(im); d.line(q + q[:2], fill=ENCRE, width=5 * Z, joint="curve"); d.polygon(q, fill=(255, 208, 50, 255)); im.save(U / "texte" / "t_fleche.png")
texte("t_attends", 120, 16, [("Attends-moi !", 11, 12, (255, 246, 214, 255), 3)]); texte("t_j1", 40, 16, [("J1", 13, 12, (255, 214, 80, 255), 3)]); texte("t_j2", 40, 16, [("J2", 13, 12, (127, 230, 216, 255), 3)])
D = {}; D["ORDRE"] = [1, 9, 10, 2, 3, 4, -1] if __import__("os").environ.get("EMILIE_WEB") else [1, 9, 10, 2, 3, 4, 5]; D["MENU"] = [double(f"m_{k}", s) for k, s in enumerate(("Continuer", "Nouvelle partie", "Niveau", "Difficulté", "Son", "Quitter le jeu", "Reprendre", "Recommencer le niveau", "Retour au menu", "Joueurs", "En ligne", "L'hôte prépare la partie...", "Quitter la partie en ligne", "Reprendre la partie", "Musique", "Effets et voix"))]
for k, s in enumerate(("Facile : 5 coeurs, tu reprends là où tu étais", "Normal : 3 coeurs, et retour au début du niveau si tu les perds tous")):
    texte(f"t_aide_{k}", 640, 16, [(s, 12, 11, (191, 230, 255, 255), 2)])
texte("t_touches", 640, 18, [("Flèches : bouger    Espace : sauter    X : lancer des étoiles    Haut + côté : tir en diagonale    R ou L : viser sans bouger    Échap : pause", 13, 10, CREME, 2)])
texte("t_touches2", 640, 18, [("Joueur 1 : manette 1 ou ZQSD, Espace, F        Joueur 2 : manette 2 ou flèches, Maj droite, Entrée        R ou L : viser sans bouger", 13, 10, CREME, 2)])
texte("t_fin", 640, 280, [("FIN", 56, 54, OR, 9), ("étoiles ramassées :", 82, 13, CREME, 3), ("Et dans la boule à neige, tout au fond, quelqu'un chante un peu faux.", 124, 13, CREME, 3), ("À SUIVRE...", 178, 26, OR, 6), ("De nouveaux niveaux arrivent bientôt !", 206, 17, CREME, 3), ("Appuie pour voir les crédits", 268, 12, CREME, 3)])
MOI, BLEU = "Sylvain", (191, 230, 255, 255)   # memes credits que dans jeu.js : ecart avec la ligne du dessus, texte, taille, couleur
CREDITS = [(0, "LE MONDE D'ÉMILIE", 30, OR), (30, "le jeu", 14, BLEU), (72, "Un jeu de", 14, BLEU), (30, MOI, 26, CREME), (26, "Projet solo", 14, OR), (76, "Histoire et personnages", 13, BLEU), (22, MOI, 17, CREME), (44, "Niveaux et boss", 13, BLEU), (22, MOI, 17, CREME), (44, "Direction artistique", 13, BLEU), (22, MOI, 17, CREME), (44, "Réalisation", 13, BLEU), (22, MOI, 17, CREME), (84, "D'après la série Le Monde d'Émilie", 15, CREME), (22, "à voir sur YouTube", 13, BLEU), (230, "Merci d'avoir joué !", 30, OR), (36, "À bientôt pour de nouveaux niveaux", 15, CREME)]
yc, lc = 30, []
for e, s, t, q in CREDITS:
    yc += e; lc.append((s, yc, t, q, 5 if t > 20 else 3))
C["HCRED"] = float(yc - 30); texte("t_credits", 640, yc + 30, lc); texte("t_revient", 440, 18, [("Appuie pour revenir au début", 13, 12, CREME, 2)])
texte("t_pause", 640, 60, [("PAUSE", 40, 32, OR, 6)]); [texte(f"t_{b}", 320, 24, [(s, 17, 11, OR, 3)]) for b, s in dict(dino="DINO-ÉCHELLE", klaxon="LE GRAND KLAXON", artichaut="LE GROS ARTICHAUT", biff="BIFF", grincheux="LE GRINCHEUX").items()]; texte("zzz", 16, 16, [("Z", 13, 13, (221, 255, 255, 255), 2)])
texte("t_suite", 440, 18, [("Appuie pour continuer", 13, 11, CREME, 2)]); texte("t_vie", 60, 20, [("+1 vie", 15, 14, (255, 154, 154, 255), 3)]); texte("t_mot", 320, 30, [("Une vie de plus !", 22, 20, OR, 5)]); ajoute("t_bilan", "texte", 1, 440, 250)
if not code:
    shutil.copy(W / "bilan.png", U / "texte" / "t_bilan.png")
ajoute("chiffres", "texte", 1, 120, 16); ajoute("nuee", "texte", 1, 16, 16); ajoute("titre", "tex", 1, 640, 360); ajoute("fond_titre", "texte", 1, 640, 360); lo = Image.open(W / "logo.webp").size; ajoute("logo", "texte", 1, TITRE["l"], round(TITRE["l"] * lo[1] / lo[0]))
if not code:
    im = Image.new("RGBA", (120 * Z, 16 * Z)); d = ImageDraw.Draw(im)
    for i in range(10):
        d.text(((i * 12 + 6) * Z, 13 * Z), str(i), font=POL(14), fill=(255, 236, 150, 255), anchor="ms", stroke_width=4, stroke_fill=ENCRE)
    im.save(U / "texte" / "chiffres.png"); im = Image.new("RGBA", (64, 64)); ImageDraw.Draw(im).ellipse((2, 2, 61, 61), fill=(244, 230, 204, 255)); im.save(U / "texte" / "nuee.png")
    Image.open(W / "cine" / "titre.jpg").convert("RGB").save(U / "tex" / "titre.png"); Image.open(W / "titre.webp").convert("RGB").save(U / "texte" / "fond_titre.png"); Image.open(W / "logo.webp").save(U / "texte" / "logo.png")

# ---------------------------------------------------------------- cinematiques : images puis sous-titres, dans l'ordre des suites
COUL = dict(narrator="#fff6d6", papa="#96d2ff", emilie="#ffd650", valentin="#9fe0a8", moustache="#ff9a86", boulon="#7fe6d8", perle="#f3d6ff", maman="#ffb59a", baptiste="#a8c4ff", doc="#c8f0c0", doc_jeune="#c8f0c0", papa_ado="#96d2ff", papa_ado_bal="#96d2ff", lou="#ffc27a", lou_nuit="#ffc27a", grincheux="#ffa050", vieux="#d8e4c8", garcon="#b8e0ff")
PL, SU, SU0, SU1 = [], list(J["suites"]), [], []
for s in SU:
    C[f"SUITE_{s}"] = len(SU0); SU0.append(len(PL)); PL += J["suites"][s]; SU1.append(len(PL))
C["CINE0"] = len(TEX)
for p in PL:
    TEX.append(f"tex/cine_{p['id']}"); INF.append((1, 640, 360, 0, 0, 1))
C["SOUS0"] = len(TEX)
for p in PL:
    TEX.append(f"texte/sous_{p['id']}"); INF.append((1, 640, 48, 0, 0, 1))


def sous_titre(p):
    Image.open(W / "cine" / f"{p['id']}.jpg").convert("RGB").save(U / "tex" / f"cine_{p['id']}.png")
    im = Image.new("RGB", (640 * Z, 48 * Z)); d = ImageDraw.Draw(im); f = POL(13); l = [""]
    for m in p["texte"].split():
        t = (l[-1] + " " + m).strip()
        if d.textlength(t, font=f) > 570 * Z:
            l.append(m)
        else:
            l[-1] = t
    for k, t in enumerate(l):
        d.text((320 * Z, ((18 if len(l) > 1 else 27) + k * 17) * Z), t, font=f, fill=COUL.get(p["qui"], "#fff"), anchor="ms")
    im.save(U / "texte" / f"sous_{p['id']}.png")


# ---------------------------------------------------------------- sons
MUS = [f.stem for f in sorted((W / "musiques").glob("*.mp3"))]
for i, n in enumerate(J["sons"]):
    C[f"SON_{n}"] = i
for n in {"boss", "douce", *(c["musique"] for c in J["cartes"])}:
    C[f"MUS_{n}"] = MUS.index(n) if n in MUS else -1
    print("MUSIQUE ABSENTE", n) if n not in MUS else None


def wav(q):
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(q[0]), "-ar", "44100", "-c:a", "pcm_s16le", str(U / "sons" / q[1])], check=True)


if not code:
    with ThreadPoolExecutor(8) as ex:
        list(ex.map(sous_titre, PL)); list(ex.map(wav, [(W / "sons" / f"{n}.mp3", f"son_{n}.wav") for n in J["sons"]] + [(W / "musiques" / f"{n}.mp3", f"mus_{n}.wav") for n in MUS] + [(W / "voix" / f"{p['voix']}.mp3", f"voix_{p['voix']}.wav") for p in PL]))

# ---------------------------------------------------------------- genres d'ennemis (memes nombres que jeu.js)
G = dict(soldat=(2, 13, 70, "soldat", 1), ours=(4, 22, 72, "ours_quilles", -1), voiture=(1, 26, 36, "voiture", -1), lapin=(3, 18, 72, "lapin_chante", -1), crabe=(1, 20, 32, "crabe", 0), mouette=(1, 22, 34, "mouette", -1),
         baril=(2, 18, 36, "baril", 0), ecaille=(99, 9, 24, "ecaille", 0), avion=(2, 28, 40, "avion", -1), ballon=(4, 24, 74, "ballon", 0), meduse=(2, 20, 46, "meduse", 0), poisson=(2, 20, 38, "poisson", -1),
         brocoloup=(1, 20, 38, "brocoloup", -1), brocohaut=(1, 20, 38, "brocoloup", -1), pois=(3, 17, 58, "pois", -1), carotte=(2, 16, 52, "carotte", 0), poule=(1, 18, 34, "poule", -1), pigeon=(1, 20, 32, "pigeon", -1), velo=(2, 30, 44, "velo", -1), foin=(2, 18, 36, "foin", 0),
         chat=(1, 20, 34, "chat", -1), cageot=(99, 16, 22, "cageot", 0), souche=(99, 14, 22, "souche", 0), canard=(1, 19, 36, "canard", -1), bonhomme=(4, 20, 60, "bonhomme", -1), chaussette=(2, 16, 46, "chaussette", -1), glacon=(2, 10, 52, "glacon", 0))
COMME = dict(brocoloup="crabe", brocohaut="haut", pois="ours", carotte="saute", poule="crabe", pigeon="mouette", velo="voiture", foin="baril", chat="crabe", cageot="ecaille", souche="ecaille", canard="soldat", bonhomme="ours", chaussette="saute", glacon="tombe"); LANCE = dict(pois="petitpois", bonhomme="neige")
VOLE = {"brocohaut", "pigeon", "glacon", "mouette", "avion", "ballon", "meduse", "poisson"}; g = list(G); absent = sorted({v[3] for v in G.values()} - set(A))
for i, n in enumerate(g):
    C[f"G_{n}"] = i
for n in ("tonnerre_marche", "klaxon", "klaxon_tir", "dino_jouet", "dino_attaque", "grillon", "perle_vol", "lancer", "mar_lancer", "mar_touchee", "mar_saut", "mar_repos", "mar_course", "val_course", "val_repos", "cube", *[v[3] for v in G.values()]):
    if f"S_{n}" not in C:
        print("SPRITE ABSENT, remplace :", n); C[f"S_{n}"] = C[{"mar_lancer": "S_repos", "lancer": "S_repos", "mar_touchee": "S_touchee", "mar_saut": "S_saut", "mar_repos": "S_repos", "mar_course": "S_course", "cube": "S_boule"}.get(n, "S_soldat")]
D.update(GV=[v[0] for v in G.values()], GL=[float(v[1]) for v in G.values()], GH=[float(v[2]) for v in G.values()], GS=[C[f"S_{v[3]}"] for v in G.values()], GF=[v[4] for v in G.values()], GVOLE=[int(n in VOLE) for n in g], GFIXE=[int(v[0] == 99) for v in G.values()], GB=[C[f"S_{LANCE.get(n, 'boule')}"] for n in g])
C.update(K_haut=100, K_saute=101, K_tombe=102); D["GK"] = [C.get(f"G_{COMME.get(n, n)}", C.get(f"K_{COMME.get(n, n)}")) for n in g]
BOSS = dict(dino=(30, 190, "dino_jouet", "dino_attaque", .95), klaxon=(26, 152, "klaxon", "klaxon_tir", .42), artichaut=(30, 180, "artichaut", "artichaut_tir", .5), biff=(30, 112, "biff", "biff_charge", 1), grincheux=(36, 146, "grincheux", "grincheux_tir", .5)); b = BOSS.values()  # comme BO dans jeu.js
D.update(BOV=[float(x[0]) for x in b], BOH=[float(x[1]) for x in b], BOR=[C[f"S_{x[2]}"] for x in b], BOA=[C[f"S_{x[3]}"] for x in b], BOD=[float(x[4]) for x in b], BOX0=[-100., -108., -76., -44., -56.], BOX1=[94., 64., 52., 44., 56.], BOXH=[200., 150., 190., 120., 156.], BOTX=[-146., -78., -22., 4., -14.], BOTZ=[138., 148., 192., 118., 154.], BOL=[C[f"S_t_{n}"] for n in BOSS], NIVC=NIV); C["NNIV"] = len(NIV)
D.update({k: [C[f"S_{p}{s}"] for p in ("", "mar_", "pyj_")] for k, s in dict(PTOU="touchee", PSAU="saut", PREP="repos", PCOU="course", PLANC="lancer").items()})
for k, s in dict(PTOU="touchee", PSAU="saut", PREP="repos", PCOU="course", PLANC="lancer").items():   # 3 Valentin, 4 Boulon
    D[k] += [C[f"S_val_{s}"], C["S_boulon_marche" if s == "course" else f"S_boulon_{s}"]]

D["PREC"] = [C.get(f"S_{p}reception", -1) for p in ("", "mar_", "pyj_", "val_", "boulon_")]
# ---------------------------------------------------------------- cartes, mises bout a bout
L = lambda *n: D.update({x: [] for x in n})
L("HF", "CHF", "CMUS", "CLARG", "CHAUT", "CMODE", "CVERT", "CPERSO", "CPV", "CEN0", "CEN1", "ENG", "ENX", "ENZ", "CPR0", "CPR1", "PRG", "PRX", "PRZ", "CDX", "CDZ", "CINTRO", "CPL0", "CPL1", "PLA", "PLB", "PLZ", "PLY", "CTB0", "CTB1", "CTX", "CTZ", "CTS", "CTL",
  "COB0", "COB1", "OBS", "OBX", "OBZ", "CDEB", "CNACS", "CTR0", "CTR1", "TRX", "TRZ", "TRA", "TRB", "TRP", "LAY", "CLO0", "CLO1", "CMO0", "CMO1", "CSO0", "CSO1", "CAV0", "CAV1", "CPP0", "CPP1", "CTA0", "CTA1", "TAX", "TAZ", "CCI0", "CCI1", "CIX", "CIS", "CFX", "CFZ", "CFS", "CFB", "CBG", "CBX", "CBZ", "CBE", "CBA", "CBV", "CBS", "CMON", "CAMB", "CTI", "CGEANT", "CCIEL", "CCOMP", "CVIT", "CGRAV", "CRAP", "CPOUR", "CCC", "CCR", "CBB0", "CBB1", "BAX", "BAS", "CTP", "CDUO", "CDV", "CPD", "CNIV", "CNE")
for c in J["cartes"]:
    d = D; d["CHF"].append(len(d["HF"])); larg = int(c["largeur"]); h = [-999.0] * (larg + 1)
    for t in c["tableaux"]:
        for (xa, za), (xb, zb) in zip(t["sol"], t["sol"][1:]):
            if xb > xa and abs(zb - za) < 2 * (xb - xa) and not (za == zb == t["z"]):
                for x in range(math.ceil(xa), min(larg, int(xb)) + 1):
                    h[x] = max(h[x], za + (zb - za) * (x - xa) / (xb - xa))
    d["HF"] += [round(v, 2) for v in h]; m = C.get(f"S_{c['montant']}_a", -1) if c["montant"] else -1; assert m < 0 or C[f"S_{c['montant']}_b"] == m + 1
    f, b = c.get("fin"), c.get("boss"); rang = J["cartes"].index(c)
    for k, v in dict(CMUS=C[f"MUS_{c['musique']}"], CLARG=float(larg), CHAUT=float(c["hr"]), CMODE=dict(pied=0, vol=1, glisse=2)[c["mode"]], CVERT=int(bool(c.get("vertical"))), CPERSO=dict(mar=1, pyj=2).get(c["perso"], 0),
                     CPV=C[f"S_{c['perso']}"] if c["mode"] == "vol" or c["mode"] == "glisse" and c["perso"] in A else -1, CDX=float(c["debut"][0]), CDZ=float(c["debut"][1]), CINTRO=C[f"SUITE_{c['intro']}"] if c.get("intro") else -1, CDEB=max(i for i in NIV if i <= rang), CNIV=sum(i <= rang for i in NIV) - 1, CNE=len(c["etoiles"]), CNACS=C[f"S_{c.get('nacelle') or 'train'}"],
                     CFX=float(f["x"]) if f else 99999.0, CFZ=float(f.get("z", -900)) if f else 99999.0, CFS=C[f"SUITE_{f['suite']}"] if f else 0, CFB=C.get(f"S_br_{c['id']}", -1), CBG=list(BOSS).index(b["genre"]) if b else -1,
                     CBX=float(b["x"]) if b else 0.0, CBZ=float(b["z"]) if b else 0.0, CBE=float(b["entree"]) if b else 0.0, CBA=float(b["arene"]) if b else 0.0, CBV=C[f"SUITE_{b['avant']}"] if b else 0, CBS=C[f"SUITE_{b['apres']}"] if b else 0,
                     CMON=m, CAMB=["poussiere", "lucioles", "plumes", "bulles", "duvets", "neige", "pluie"].index(c["ambiance"]), CTI=C[f"S_ti_{c['id']}"], CCIEL=-1, CGEANT=int(bool(c.get("geant"))), CCOMP=int(bool(c.get("compagnon"))), CVIT=float(c.get("vitesse", 0)), CGRAV=float(c.get("grav", 1)), CRAP=float(c.get("rapide", 1)), CPOUR=C[f"S_{c['poursuite']}"] if c.get("poursuite") else -1,
                     CDUO=4 if c["duo"] == "boulon" else 3, CDV=C[f"S_{c['duov']}"] if c.get("duov") else -1, CPD=C[f"S_{c['persoduo']}"] if c.get("persoduo") else (C[f"S_{c['perso']}"] if c["mode"] == "glisse" and c["perso"] in A else -1),
                     CCC=C[dict(bap="S_bap_course", boulon="S_boulon_marche").get(c.get("compagnon"), "S_val_course")], CCR=C[dict(bap="S_bap_repos", boulon="S_boulon_marche").get(c.get("compagnon"), "S_val_repos")]).items():
        d[k].append(v)

    def suite(a, z, listes):
        d[a].append(len(d[next(iter(listes))]))
        for k, v in listes.items():
            d[k] += v
        d[z].append(len(d[next(iter(listes))]))
    assert len(c["ennemis"]) <= NE and len(c["etoiles"]) + len(c["coeurs"]) + len(c["caisses"]) + len(c["lettres"]) <= NP, c["id"]
    suite("CEN0", "CEN1", dict(ENG=[C[f"G_{e[0]}"] for e in c["ennemis"]], ENX=[float(e[1]) for e in c["ennemis"]], ENZ=[float(e[2]) for e in c["ennemis"]]))
    r = [(0, *e) for e in c["etoiles"]] + [(1, *e) for e in c["coeurs"]] + [(2, *e) for e in c["caisses"]] + [(3 + e[2], e[0], e[1]) for e in c["lettres"]]; suite("CPR0", "CPR1", dict(PRG=[e[0] for e in r], PRX=[float(e[1]) for e in r], PRZ=[float(e[2]) for e in r]))
    q = [p for t in c["tableaux"] for p in t["plats"]]; suite("CPL0", "CPL1", dict(PLA=[float(p[0]) for p in q], PLB=[float(p[1]) for p in q], PLZ=[float(p[2]) for p in q], PLY=[float(p[3]) for p in q]))
    suite("CTB0", "CTB1", dict(CTX=[float(t["x"]) for t in c["tableaux"]], CTZ=[float(t["z"]) for t in c["tableaux"]], CTS=[0 for t in c["tableaux"]], CTL=[0 for t in c["tableaux"]])); D["CTP"] += [float(t.get("plafond") or 430) for t in c["tableaux"]]; suite("CBB0", "CBB1", dict(BAX=[float(x) for x, _ in c["bascules"]], BAS=[float(s) for _, s in c["bascules"]]))
    suite("COB0", "COB1", dict(OBS=[C[f"S_{o[0]}"] for o in c["objets"]], OBX=[float(o[1]) for o in c["objets"]], OBZ=[float(o[2]) for o in c["objets"]]))
    suite("CTR0", "CTR1", dict(zip(("TRX", "TRZ", "TRA", "TRB", "TRP"), [[float(t[i]) if len(t) > i else 0.0 for t in c["trains"]] for i in range(5)])))
    for k in ("lo", "mo", "so", "av", "pp"):
        q = c["couches"].get(k) or [1] * len(c["tableaux"]); suite(f"C{k.upper()}0", f"C{k.upper()}1", dict(LAY=[C.get(f"S_{k}_{c['id']}_{i}", -1) if v else -1 for i, v in enumerate(q)]))
    suite("CTA0", "CTA1", dict(TAX=[float(t[0]) for t in c["tambours"]], TAZ=[float(t[1]) for t in c["tambours"]])); suite("CCI0", "CCI1", dict(CIX=[float(x) for x, _ in c["cines"]], CIS=[C[f"SUITE_{s}"] for _, s in c["cines"]]))
C.update({f"E_{n}": i for i, n in enumerate("ATT ANN MORD QUEUE COINCE ASPIRE SOUFFLE TIR COEUR CHARGE FREINE SONNE PIED".split())}); C["NC"] = len(J["cartes"]); C["INTERVALLE"] = 4.0; C["DUREE"] = 900.0
D.update(SU0=SU0, SU1=SU1, PLD=[float(p["dur"]) for p in PL], SN=[i[0] for i in INF], SW=[float(i[1]) for i in INF], SH=[float(i[2]) for i in INF], SPX=[float(i[3]) for i in INF], SDE=[float(i[4]) for i in INF], SIPS=[float(i[5]) for i in INF])

# ---------------------------------------------------------------- page de liaison du jeu en ligne
pont.fait(J, C, g, list(BOSS), MUS, NIV)

# ---------------------------------------------------------------- traduction
ext = {k: "af" if v and isinstance(v[0], float) else "ai" for k, v in D.items()}; ext["carte0"] = "i"
N = {"joue": ("(`self.Joue` {} {})", "if", None), "lamusique": ("(`self.LaMusique` {})", "i", None), "pont": ("(`self.Pont`)", "", None), "raccroche": ("(`self.Raccroche`)", "", None), "grand": ("(`self.Grand` {})", "b", None), "litpanneau": ("(`self.LitPanneau`)", "", None), "pousse": ("(`self.Pousse` {})", "f", None), "emet": ("(`self.Emet` {})", "i", None), "voix": ("(`self.Voix` {})", "i", None), "tais": ("(`self.Tais`)", "", None), "prepare": ("(`self.Prepare`)", "", None), "lit": ("(`self.Lit`)", "", None),
     "volume": ("(`self.Volume`)", "", None), "relit": ("(`self.Relit`)", "", None), "ecrit": ("(`self.Ecrit` {})", "i", None), "drapeau": ("(`self.Drapeau` {} {})", "ii", None), "existe": ('(`GameplayStatics.DoesSaveGameExist` (`KismetStringLibrary.BuildString_Int` "" "lettre" {} "") 0)', "i", "b"), "ecritdif": ("(`self.EcritDif` {})", "i", None), "capture": ('(`KismetSystemLibrary.ExecuteConsoleCommand` "shot showui")', "", None), "quitte": ("(`KismetSystemLibrary.QuitGame`)", "", None), "secondes": ("(`GameplayStatics.GetTimeSeconds`)", "", "f"),
     "journal": ("(`self.Journal` {} {} {})", "sff", None), "tuile": ("(`self.Tuile` " + "{} " * 13 + "{})", "i" + "f" * 12 + "b", None), "img": ("(`self.Tuile` {} {} {} {} {} 0.0 0.0 1.0 1.0 1.0 0.0 0.5 0.5 false)", "iffff", None), "rect": ("(`self.Rect` {} {} {} {} {} {} {} {})", "ffffffff", None)}
t = traduit.Traduit(Path(r".\Outils\jeu_ue.py").read_text(encoding="utf-8"), C, N, ext)
V = t.variables(); V.pop("carte0"); V["carte0"] = "Integer"
(U / "jeu_ue.json").write_text(json.dumps(dict(dsl=t.sortie, variables=V, valeurs={**t.init, **D}, tex=TEX, sons=[f"son_{n}" for n in J["sons"]], mus=[f"mus_{n}" for n in MUS], voix=[f"voix_{p['voix']}" for p in PL])), encoding="utf-8")
print(len(TEX), "textures", len(t.sortie), "evenements", len(V), "variables", sum(map(len, t.sortie.values())) // 1024, "Ko de DSL ; musiques", MUS)
