from pathlib import Path
from PIL import Image
f = sorted(Path(r".\Saved\Screenshots\WindowsEditor").glob("*.png"))
if f:
    pas = max(1, -(-len(f) // 20)); f = f[::pas]
    pl = Image.new("RGB", (4 * 484, -(-len(f) // 4) * 274))
    for i, n in enumerate(f):
        pl.paste(Image.open(n).convert("RGB").resize((480, 270), Image.LANCZOS), (i % 4 * 484, i // 4 * 274))
    pl.save(r".\Outils\sonde\partie.png"); print(len(f), Image.open(f[0]).size)