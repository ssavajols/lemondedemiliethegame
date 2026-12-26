"""Ecrit dans sw.js la liste des fichiers du jeu (empreinte, taille) pour le mode hors connexion. Usage : python pwa.py <dossier publie>
A lancer en dernier, une fois tous les fichiers du dossier definitifs."""
import hashlib, json, sys
from pathlib import Path


def signe(d):
    d = Path(d); l = {}
    for f in sorted(d.rglob("*")):
        p = f.relative_to(d).as_posix()
        if f.is_file() and not p.startswith("unreal/") and p != "sw.js" and not p.startswith(".") and f.name != "LISEZ-MOI.txt" and f.suffix != ".json":
            b = f.read_bytes(); l[p] = [hashlib.sha256(b).hexdigest()[:12], len(b)]
    s = d / "sw.js"; t = s.read_text(encoding="utf-8").splitlines(); i = [k for k, x in enumerate(t) if x.startswith("const LISTE = ")]; assert len(i) == 1
    t[i[0]] = "const LISTE = " + json.dumps(l, ensure_ascii=False, separators=(",", ":")) + ";"; s.write_text("\n".join(t) + "\n", encoding="utf-8", newline="\n")
    print("hors connexion :", len(l), "fichiers,", round(sum(x[1] for x in l.values()) / 1e6, 1), "Mo")


if __name__ == "__main__":
    signe(sys.argv[1])
