"""Assemble les vues des cartes. Usage : python vues.py sortie.jpg carte[:x] ..."""
import sys
from PIL import Image
S = './Outils/sonde/'; i = []
for x in sys.argv[2:]:
    n, _, d = x.partition(':'); a = Image.open(f'{S}scene_{n}.jpg'); d = int(d or 0); i.append(a.crop((d, 0, min(a.width, d + 1960), min(a.height, 465 if len(sys.argv) > 4 else 930))))
f = Image.new('RGB', (1960, sum(x.height + 6 for x in i))); y = 0
for x in i:
    f.paste(x, (0, y)); y += x.height + 6
f.save(S + sys.argv[1], quality=88)
