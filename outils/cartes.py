"""Zones deja peintes -> cartes construites en parallele. Usage : python cartes.py [carte,...]"""
import sys
from concurrent.futures import ProcessPoolExecutor
import relief as R
import scenes as s
from parcours import PARCOURS


def f(n):
    c, _ = s.construit(n); s.ensemble(n, c); return n


if __name__ == "__main__":
    pret = lambda z: all((R.MAT / f"{z}__{r}.png").exists() for r in ("sol1", "meubles", "objets", "devant", "moyen", "loin")) and R.bandes(z, ("sol1", "sol2"))
    l = [n for n in (sys.argv[1].split(",") if len(sys.argv) > 1 else PARCOURS) if all(pret(z) for _, z in PARCOURS[n]["zones"])]
    with ProcessPoolExecutor(5) as ex:
        print("construites :", list(ex.map(f, l)), "| absentes :", [n for n in PARCOURS if n not in l] if len(sys.argv) < 2 else "")
    import subprocess; subprocess.run([sys.executable, "-X", "utf8", r".\Outils\leve.py"], stdout=subprocess.DEVNULL); subprocess.run([sys.executable, "-X", "utf8", r".\Outils\prepare_jeu.py", "rien"], stdout=subprocess.DEVNULL)   # la liste des decors suit toujours les fichiers
