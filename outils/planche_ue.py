import sys
from pathlib import Path
from PIL import Image
f=sorted(Path(r".\Outils\sonde").glob("essai_*/**/*.png")); n=len(f); W=470; H=264; pl=Image.new("RGB",(4*W,-(-n//4)*H))
for i,x in enumerate(f): pl.paste(Image.open(x).convert("RGB").resize((W-2,H-2),Image.LANCZOS),(i%4*W,i//4*H))
pl.save(r".\Outils\sonde\planche_ue.jpg",quality=88); print(n,Image.open(f[0]).size)
