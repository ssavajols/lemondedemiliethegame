"""Tableaux peints -> sprites de terrain detoures, lointains, premiers plans, train d'etoiles, tambour. Complete infos.json."""
import json
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage

sys.path.insert(0, r".\dessin\outils")
import niveau1_ms  # noqa: E402
import reduit_ms  # noqa: E402
import style_ms as ms  # noqa: E402
import terrains as te  # noqa: E402

O = Path(r".\Import"); ENCRE = np.array((24, 14, 30))
infos = json.loads((O / "infos.json").read_text(encoding="utf-8"))


def pose(nom, im):
    im.save(O / "sprites" / f"{nom}.png"); infos["sprites"][nom] = {"w": im.width, "h": im.height, "px": im.width / 2}


def couleurs(p, n):
    return np.asarray(Image.fromarray(p).quantize(n, Image.MEDIANCUT, dither=Image.Dither.NONE).convert("RGB")).copy()


def terrain(nom):
    a = np.asarray(Image.open(te.T / "final" / f"{nom}.png").convert("RGB")).astype(int)
    plan = np.asarray(Image.open(te.T / f"{nom}_plan.png").convert("RGB")).astype(int)
    vide = (plan == te.MAG).all(2)
    ciel = np.median(a[vide], 0) if vide.any() else np.zeros(3)
    # magenta du fond : proche de la teinte mediane, ou rose vif, et relie a une grande zone de fond
    loin = np.abs(a - ciel).sum(2)
    rose = (a[..., 0] - a[..., 1] > 95) & (a[..., 2] - a[..., 1] > 70)
    fond = (loin < 70) | (rose & (loin < 170))
    if ciel[0] - ciel[1] < 95:
        fond[:] = False  # ciel peint par le dessin : tableau plein, sans decoupe
    lab, n = ndimage.label(fond)
    aires = ndimage.sum(fond, lab, range(1, n + 1))
    fond = np.isin(lab, 1 + np.flatnonzero(aires > 60))
    # frange rosee du bord : encre
    frange = ndimage.binary_dilation(fond, iterations=4) & ~fond & (a[..., 0] - a[..., 1] > 40) & (a[..., 2] - a[..., 1] > 25)
    a[frange] = ENCRE; a[fond] = ENCRE
    p = couleurs(np.asarray(ms.reduire(Image.fromarray(a.astype(np.uint8)), (te.L, te.H))), 160)
    plein = np.asarray(Image.fromarray(((~fond) * 255).astype(np.uint8)).resize((te.L, te.H), Image.BOX)) > 127
    lab, n = ndimage.label(plein); aires = ndimage.sum(plein, lab, range(1, n + 1))
    plein = np.isin(lab, 1 + np.flatnonzero(aires > 40))
    bord = plein & ~ndimage.binary_erosion(plein, border_value=1); p[bord] = (p[bord] * .35).astype(np.uint8)
    # ecart entre la ligne de marche du plan et le dessus peint
    s = te.TABLEAUX[nom]["sol"]; ec = []
    for (xa, za), (xb, zb) in zip(s, s[1:]):
        for x in range(xa + 6, xb - 6, 6) if abs(zb - za) < xb - xa else ():
            y = te.H - (za + (zb - za) * (x - xa) / (xb - xa)); col = plein[int(max(0, y - 6)):int(y) + 30, min(x, te.L - 1)]
            ec.append(int(np.argmax(col)) - 6 if col.any() else 99)
    pose(nom, Image.fromarray(np.dstack([p, plein * np.uint8(255)])))
    return f"{nom}: fond {100 * fond.mean():.0f} % (plan {100 * vide.mean():.0f} %), sol creux de plus de 6 px : {100 * np.mean(np.array(ec) > 6):.0f} %"


def lointain(nom):
    im = Image.open(te.T / f"{nom}.png").convert("RGB")
    a = couleurs(np.asarray(ms.reduire(im, (te.L, te.H))), 96).astype(float)
    # brume : moins de contraste et plus sombre que le terrain, pour que les personnages se detachent
    teinte = np.array({"f0_boutique": (92, 58, 66), "f1_reserve": (44, 48, 82), "f2_royaume": (128, 96, 150)}[nom])
    a = a * .60 + teinte * .34
    Image.fromarray(a.clip(0, 255).astype(np.uint8)).save(O / "fonds" / f"{nom}.png")
    return nom


def avant(nom, h):
    """Objet au tout premier plan : grand et dans l'ombre."""
    b = list(ms.IMAGES[nom]); b[2] = h; ms.IMAGES[nom] = tuple(b)
    a = np.asarray(reduit_ms.sprite(nom)[0]).copy()
    a[..., :3] = (a[..., :3] * .34 + np.array((22, 12, 34)) * .5).astype(np.uint8)
    pose("av_" + nom, Image.fromarray(a))
    return nom


niveau1_ms.preparer()
with ThreadPoolExecutor(6) as ex:
    r = [ex.submit(terrain, n) for n in te.TABLEAUX] + []
    r += [ex.submit(avant, n, h) for n, h in (("ours", 230), ("cubes", 120), ("caisse", 150), ("lapin", 190))]
    for x in r:
        print(x.result())

# grands troncs de premier plan : cachent les raccords, Emilie passe derriere
for nom in ("tronc_a", "tronc_b"):
    a = np.asarray(Image.open(te.T / "tronc_b.png").convert("RGB")).astype(int)[:, ::-1 if nom == "tronc_a" else 1]
    rose = np.minimum(a[..., 0], a[..., 2]) - a[..., 1]; m = rose < 60
    lab, n = ndimage.label(ndimage.binary_opening(m, iterations=2)); m &= ndimage.binary_dilation(lab == 1 + ndimage.sum(m, lab, range(1, n + 1)).argmax(), iterations=3)
    m = ndimage.binary_erosion(m, iterations=2, border_value=1)
    f = (rose > 8) & m; a[f, 0] = np.minimum(a[f, 0], a[f, 1] + 20); a[f, 2] = np.minimum(a[f, 2], a[f, 1])  # reflet rose du bord
    ys, xs = np.nonzero(m); x0, x1, y0, y1 = xs.min(), xs.max() + 1, ys.min(), ys.max() + 1; z = 120 / np.median(m[y0:y1].sum(1)); l, h = round((x1 - x0) * z), round((y1 - y0) * z)
    a = (a * .62 + np.array((14, 8, 16))).clip(0, 255).astype(np.uint8); a[~m] = ENCRE
    p = couleurs(np.asarray(ms.reduire(Image.fromarray(a).crop((x0, y0, x1, y1)), (l, h))), 64)
    pl = np.asarray(Image.fromarray((m * 255).astype(np.uint8)).crop((x0, y0, x1, y1)).resize((l, h), Image.BOX)) > 127
    pose(nom, Image.fromarray(np.dstack([p, pl * np.uint8(255)]))); print(nom, l, h)
# rails d'etoiles
im = Image.new("RGBA", (440, 14)); d = ImageDraw.Draw(im)
for i, x in enumerate(range(6, 436, 12)):
    y = 7 + (i % 2) * 2; d.line((x - 3, y, x + 3, y), fill=(255, 220, 90, 255)); d.line((x, y - 3, x, y + 3), fill=(255, 220, 90, 255)); d.point((x, y), fill=(255, 255, 230, 255))
pose("rails", im)
# tambour rebondissant
im = Image.new("RGBA", (60, 34)); d = ImageDraw.Draw(im); N = (*ENCRE, 255)
d.rounded_rectangle((1, 5, 58, 33), 4, fill=N); d.rectangle((3, 8, 56, 30), fill=(196, 44, 44, 255)); d.rectangle((3, 8, 14, 30), fill=(232, 84, 66, 255)); d.rectangle((46, 8, 56, 30), fill=(140, 26, 40, 255))
for i in range(5):
    x = 3 + i * 11; d.line((x, 28, x + 5, 12), fill=(255, 220, 110, 255), width=2); d.line((x + 5, 12, x + 10, 28), fill=(214, 160, 60, 255), width=2)
d.ellipse((1, 0, 58, 11), fill=N); d.ellipse((3, 1, 56, 9), fill=(255, 246, 220, 255)); d.arc((3, 1, 56, 9), 20, 160, fill=(214, 190, 160, 255), width=2)
d.rectangle((2, 29, 57, 31), fill=(240, 196, 80, 255))
pose("tambour", im)

infos["anime"] = json.loads((ms.JEU / "sprites_ms" / "anime.json").read_text())
for n, i in infos["anime"].items():
    for k in range(i["n"]):
        nom = f"anim_{n}_{k:02d}"; pose(nom, Image.open(ms.JEU / "sprites_ms" / f"{nom}.png")); infos["sprites"][nom].update(px=i["px"], dessous=i["dessous"])
infos["tableaux"] = {n: {k: t[k] for k in ("zone", "sol", "plats")} for n, t in te.TABLEAUX.items()}
infos["taille"] = [te.L, te.H]
(O / "infos.json").write_text(json.dumps(infos, indent=1), encoding="utf-8")

# apercu : les tableaux poses bout a bout sur leur lointain, a l'echelle 1
ap = Image.new("RGB", (te.L * 4, te.H * 2))
for i, (n, t) in enumerate(te.TABLEAUX.items()):
    x, y = i % 4 * te.L, i // 4 * te.H
    s = Image.open(O / "sprites" / f"{n}.png"); ap.paste(s, (x, y), s)
e = Image.open(O / "sprites" / "emilie_repos.png"); ap.paste(e, (200, te.H - 120 - e.height), e)
ap.save(r".\Outils\sonde\niveau.png")
print("niveau pret")
