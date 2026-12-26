"""Icone du jeu pour l'ecran d'accueil : Emilie sur un ciel rayonnant en gros pixels. Ecrit ./Web/icones/."""
import math
from pathlib import Path
from PIL import Image, ImageDraw, ImageFilter

S = Path("./dessin/sources/ms/emilie_victoire.png"); D = Path("./Web/icones")


def emilie():
    i = Image.open(S).convert("RGB"); m = i.copy()
    fond = (255, 0, 255)
    for p in ((2, 2), (i.width - 3, 2), (2, i.height - 3), (i.width - 3, i.height - 3)):
        ImageDraw.floodfill(m, p, fond, thresh=60)
    a = Image.new("L", i.size); a.putdata([0 if p == fond else 255 for p in m.get_flattened_data()])
    a = a.filter(ImageFilter.MinFilter(3)).filter(ImageFilter.GaussianBlur(.7)); i = i.convert("RGBA"); i.putalpha(a)
    return i.crop(i.getbbox())


def ciel(n=64):
    """Rayons bleus et violets autour de la tete, dessines petit puis agrandis sans lissage."""
    f = Image.new("RGB", (n, n)); px = f.load(); cx, cy = n / 2, n * .46
    for y in range(n):
        for x in range(n):
            dx, dy = x + .5 - cx, y + .5 - cy; r = math.hypot(dx, dy) / n; ray = int((math.atan2(dy, dx) / math.tau * 24) % 2)
            c = ((74, 138, 226), (46, 96, 190))[ray] if r < .52 else ((58, 104, 200), (40, 70, 160))[ray]
            px[x, y] = c
    return f


def icone(taille, part, bas):
    """part : hauteur visible du personnage ; bas : ou s'arrete la coupe, en part de l'icone."""
    G = 1024; f = ciel().resize((G, G), Image.NEAREST).convert("RGBA"); e = emilie(); e = e.crop((0, 0, e.width, int(e.height * .60)))
    k = G * part / e.height; e = e.resize((round(e.width * k), round(e.height * k)), Image.LANCZOS); x = (G - e.width) // 2 - round(G * .02); y = round(G * bas) - e.height
    a = Image.new("L", (G, G)); a.paste(e.getchannel("A"), (x, y)); liser = a.filter(ImageFilter.MaxFilter(25)).filter(ImageFilter.GaussianBlur(1.5)); ombre = liser.filter(ImageFilter.GaussianBlur(18)).point(lambda v: int(v * .45))
    f.paste((24, 14, 30, 255), (0, 14), ombre); f.paste((255, 246, 214, 255), (0, 0), liser); f.alpha_composite(e, (x, y))
    return f.convert("RGB").resize((taille, taille), Image.LANCZOS)


D.mkdir(exist_ok=True)
for nom, t, part, bas in (("icone-512", 512, .85, 1.02), ("icone-192", 192, .85, 1.02), ("apple-180", 180, .85, 1.02), ("icone-48", 48, .97, 1.03), ("masque-512", 512, .70, 1.0), ("masque-192", 192, .70, 1.0)):
    icone(t, part, bas).save(D / f"{nom}.png", optimize=True)
v = Image.new("RGB", (1300, 520), "#444"); v.paste(Image.open(D / "icone-512.png"), (4, 4))
m = Image.open(D / "masque-512.png"); r = Image.new("L", (512, 512)); ImageDraw.Draw(r).ellipse((51, 51, 461, 461), fill=255); v.paste(m, (524, 4), r); v.paste(Image.open(D / "apple-180.png"), (1050, 4)); v.paste(Image.open(D / "icone-48.png"), (1050, 220))
v.save("./Outils/sonde/icones.png")
