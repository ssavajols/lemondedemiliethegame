import relief as R
from PIL import Image
n=['titre__logo1','titre__logo2','titre__logo3','titre__fond1','titre__fond2','titre__props1','titre__props2','phare__sol1','horloge__sol1','queue__sol1','ville__sol1','ville__sol2','ciel__sol1','ciel__sol2','phare__moyen']
f=Image.new('RGB',(1890,5*425))
for i,x in enumerate(n):
    p=R.MAT/f'{x}.png'
    if p.exists():
        a=Image.open(p).convert('RGB'); a.thumbnail((625,420)); f.paste(a,(i%3*630,i//3*425))
    else: print('absent',x)
f.save('sonde/titre.jpg',quality=90)
