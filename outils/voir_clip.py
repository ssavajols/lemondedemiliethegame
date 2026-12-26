import sys; sys.path.insert(0,r".\dessin\outils")
import numpy as np, anime_ms as an
from PIL import Image, ImageDraw
def pl(nom,sortie,col=10,t=186):
    f=an.lit(nom); p=Image.new("RGB",(col*t,-(-len(f)//col)*t))
    for i,x in enumerate(f):
        im=Image.fromarray(np.asarray(x).astype(np.uint8)).resize((t-2,t-2),Image.LANCZOS); ImageDraw.Draw(im).text((3,3),str(i),fill="white"); p.paste(im,(i%col*t,i//col*t))
    p.save(sortie); print(nom,len(f))
if __name__=="__main__": pl(sys.argv[1],r".\Outils\sonde\clip.jpg")
