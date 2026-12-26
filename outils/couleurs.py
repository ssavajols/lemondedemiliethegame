# Compare les couleurs du plancher et du mur a l'ecran avec celles des fichiers importes.
import sys

import numpy as np
from PIL import Image

vue = np.asarray(Image.open(sys.argv[1] if len(sys.argv) > 1 else r".\Outils\sonde\vue.png").convert("RGB")).astype(int)
sol = np.asarray(Image.open(r".\Import\sprites\plancher.png").convert("RGB")).astype(int)
lin = lambda c: np.where(c / 255 <= .04045, c / 255 / 12.92, ((c / 255 + .055) / 1.055) ** 2.4)
k = vue.shape[1] // 640
for nom, dy in (("bande claire", 2), ("liseré", 4)):
    a = np.median(sol[dy], 0)
    # sol : dessus a z=2 -> ligne ecran 180+130-2 = 308
    for y in range(306, 311):
        b = np.median(vue[(y + dy) * k], 0)
        print(nom, "fichier", a, "ecran y", y + dy, b, "gain lineaire", np.round(lin(b) / np.maximum(lin(a), 1e-4), 2))
