import unreal, os
out = r".\Outils\sonde"
os.makedirs(out, exist_ok=True)
def w(n, t):
    open(os.path.join(out, n), "w", encoding="utf-8").write(str(t))
w("version.txt", unreal.SystemLibrary.get_engine_version())
noms = [n for n in dir(unreal) if any(k in n for k in ("Paper", "BlueprintDsl", "BlueprintToolset", "Toolset"))]
w("classes.txt", "\n".join(noms))
for n in ("BlueprintDslToolset", "BlueprintToolset", "PaperFlipbook", "PaperFlipbookFactory", "PaperSpriteFactory", "PaperSprite", "PaperCharacter", "ToolsetRegistry"):
    c = getattr(unreal, n, None)
    w(n + ".txt", "ABSENT" if c is None else (c.__doc__ or "") + "\n\n" + "\n".join(f"{m}: {(getattr(c, m).__doc__ or '')[:400]}" for m in dir(c) if not m.startswith("_")))
try:
    w("dsl_docs.txt", unreal.BlueprintDslToolset.docs())
except Exception as e:
    w("dsl_docs.txt", "ERREUR " + repr(e))
print("SONDE FINIE")