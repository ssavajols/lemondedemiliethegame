"""Page de liaison de la version PC (ImportUE/pont.html) : le panneau, le QR code et reseau.js du jeu web, tels quels, plus pont.js.

Appele par prepare_ue.py, qui lui donne les listes de noms dans l'ordre d'Unreal."""
import json
import re
from pathlib import Path

W = Path(r".\Web"); O = Path(r".\Outils"); U = Path(r".\ImportUE")


def fait(J, C, genres, boss, mus, niv):
    h = (W / "index.html").read_text(encoding="utf-8"); lis = lambda f: (W / f).read_text(encoding="utf-8")
    css = "\n".join(x for x in re.search(r"<style>(.*?)</style>", h, re.S)[1].split("\n") if re.match(r"\s*#l", x) and "#logo" not in x)
    deb = h.index('<div id="ligne"'); panneau = h[deb:h.index('<script src="qr.js">')].strip(); assert "lmdph" in css + panneau and "#lcadre" in css
    cartes = [dict(id=c["id"], mode=c["mode"], perso=c["perso"], musique=c["musique"], bravo=c.get("fin", c.get("boss", {})).get("bravo") or "", niveau=J["cartes"][max(i for i in niv if i <= k)]["sous"]) for k, c in enumerate(J["cartes"])]
    suites, p = {}, 0
    for n, l in J["suites"].items():
        suites[n] = (p, [dict(id=q["id"]) for q in l]); p += len(l)
    bal = ("boule", "note", "cube", "anneau", "feuille", "onde", "petitpois", "neige", "chaussebal", "glacon"); num = {n: C[f"S_{n}"] for n in bal if f"S_{n}" in C}
    tab = dict(cartes=cartes, en=genres, boss=boss, sons=J["sons"], mus=mus, numeros=num, sprites={str(v): k for k, v in num.items()})
    js = "const TAB = " + json.dumps(tab, ensure_ascii=False) + "; TAB.suites = {}; for (const [n, p, l] of " + json.dumps([[n, a, b] for n, (a, b) in suites.items()], ensure_ascii=False) + ") { TAB.suites[n] = l; l.p0 = p; }"
    assert "</script" not in (js + lis("qr.js") + lis("reseau.js") + (O / "pont.js").read_text(encoding="utf-8")).lower()
    page = f"""<!DOCTYPE html><html lang="fr"><head><meta charset="utf-8"><title>Jouer en ligne</title><style>
html, body {{ margin: 0; height: 100%; overflow: hidden; background: #0a0612; font-family: "Trebuchet MS", Verdana, sans-serif; user-select: none; }}
{css}
#ligne {{ background: radial-gradient(#3a2348, #0a0612 75%); }}
</style></head><body>{panneau}
<script>{js}</script>
<script>{lis("qr.js")}</script>
<script>{lis("reseau.js")}</script>
<script>{(O / "pont.js").read_text(encoding="utf-8")}</script></body></html>"""
    (U / "pont.html").write_text(page, encoding="utf-8"); print("page de liaison", len(page) // 1024, "Ko")
