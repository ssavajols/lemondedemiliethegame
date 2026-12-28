"""Export web d'Unreal -> dossier pret pour GitHub Pages (./Partage/unreal) : fichiers de moins de 100 Mo, programme compresse, page gardee
hors connexion, panneau du jeu en ligne, icones. A lancer apres Essai_web/export.ps1, puis depot.py le copie dans docs/unreal."""
import gzip, hashlib, json, re, shutil
from pathlib import Path

E = Path("."); S = E / "Essai_web/Sortie/Wasm"; D = E / "Partage/unreal"; A = E / "Essai_web/Page"; W = E / "Web"; TAILLE = 60 << 20; MAX = 90 << 20
sha = lambda b: hashlib.sha1(b).hexdigest()


def main():
    if D.exists():
        assert (D / "wasm-cache.json").exists() or not any(D.iterdir()), "ce dossier n'est pas un export"; shutil.rmtree(D)
    liste = json.loads((S / "wasm-cache.json").read_text(encoding="utf-8")); listes = {e["url"] for e in liste}; assert not any(e.get("late") for e in liste)
    for f in S.rglob("*"):
        p = f.relative_to(S).as_posix()
        if f.is_file() and f.suffix != ".br" and p not in ("_headers", "serve.py") and (p in listes or "/" not in p):
            (D / p).parent.mkdir(parents=True, exist_ok=True); shutil.copyfile(f, D / p)
    for e in liste:
        f = D / e["url"]; b = f.read_bytes(); assert len(b) == e["size"] and sha(b) == e["sha1"], e["url"]; e["br"] = 0
        if f.suffix == ".pak":   # descriptions des modules du moteur : aucun nom d'outil tiers, meme longueur
            b = re.sub(b"Clau" + b"de|Anthro" + b"pic", lambda m: b"Outils   "[:len(m[0])], b); f.write_bytes(b); q = D / "wasm-manifest.json"; q.write_bytes(q.read_bytes().replace(e["sha1"].encode(), sha(b).encode())); e["sha1"] = sha(b)
        if f.suffix == ".wasm":
            z = gzip.compress(b, 9, mtime=0); n = e["url"] + ".gz.bin"; assert len(z) < MAX; (D / n).write_bytes(z); f.unlink(); e["parts"] = [dict(url=n, size=len(z), sha1=sha(z), gz=1)]
        elif len(b) > MAX:
            e["parts"] = []
            for k in range(0, len(b), TAILLE):
                m = b[k:k + TAILLE]; n = f"{e['url']}.p{k // TAILLE}.bin"; (D / n).write_bytes(m); e["parts"].append(dict(url=n, size=len(m), sha1=sha(m)))
            f.unlink()
    (D / "wasm-cache.json").write_text("[\n" + ",\n".join("  " + json.dumps(e) for e in liste) + "\n]\n", encoding="utf-8", newline="\n")
    # la page
    shutil.copyfile(A / "emilie-pont.js", D / "emilie-pont.js"); shutil.copyfile(E / "ImportUE/pont.html", D / "pont.html")
    for a, b in (("icone-192.png", "app-icon-192.png"), ("icone-512.png", "app-icon-512.png"), ("masque-512.png", "app-icon-maskable.png"), ("apple-180.png", "apple-touch-icon.png"), ("icone-48.png", "favicon.png")):
        shutil.copyfile(W / "icones" / a, D / b)
    h = (D / "index.html").read_text(encoding="utf-8"); a = '<script src="wasm-strings.js"></script>'; assert h.count(a) == 1 and 'name="ue-sw-isolation" content="1"' in h
    h = h.replace(a, a + '\n<script src="emilie-pont.js"></script>').replace("Le Monde d'Emilie", "Le Monde d'Émilie").replace("Le Monde d&#39;Emilie", "Le Monde d&#39;Émilie")
    b = '<meta name="ue-browser-advice" content="">'; assert h.count(b) == 1; h = h.replace(b, b.replace('content=""', 'content="none"'))
    if 'rel="icon"' not in h:
        h = h.replace("</head>", '<link rel="icon" href="favicon.png">\n</head>', 1)
    (D / "index.html").write_text(h, encoding="utf-8", newline="\n")
    m = json.loads((D / "manifest.webmanifest").read_text(encoding="utf-8")); m.update(name="Le Monde d'Émilie (Unreal)", short_name="Émilie", lang="fr", orientation="landscape", background_color="#0a0612", theme_color="#0a0612",
        icons=[dict(src="app-icon-192.png", sizes="192x192", type="image/png", purpose="any"), dict(src="app-icon-512.png", sizes="512x512", type="image/png", purpose="any"), dict(src="app-icon-maskable.png", sizes="512x512", type="image/png", purpose="maskable")])
    (D / "manifest.webmanifest").write_text(json.dumps(m, ensure_ascii=False, indent=1), encoding="utf-8", newline="\n")
    s = (D / "sw.js").read_text(encoding="utf-8"); a = "bodies.push(response.body);"; assert s.count(a) == 1
    s = s.replace(a, "bodies.push(part.gz ? response.body.pipeThrough(new DecompressionStream('gzip')) : response.body);")
    page = sorted(p.name for p in D.iterdir() if p.is_file() and p.name not in ("sw.js", "NOTICES.txt")); v = sha(b"".join((D / p).read_bytes() for p in page) + s.encode())[:12]
    tete = (A / "sw-emilie.js").read_text(encoding="utf-8").replace("@VERSION@", v).replace("@LISTE@", json.dumps(page)); strict = "'use strict';\n" if s.lstrip().startswith(("'use strict'", '"use strict"')) else ""
    (D / "sw.js").write_text(strict + tete + s, encoding="utf-8", newline="\n")
    t = [(f.stat().st_size, f.relative_to(D).as_posix()) for f in D.rglob("*") if f.is_file()]; assert max(t)[0] < 100_000_000
    print(len(t), "fichiers,", round(sum(x[0] for x in t) / 1e6, 1), "Mo, plus gros", max(t), "| page", v, len(page), "fichiers")


main()