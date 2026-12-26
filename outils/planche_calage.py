"""Planches de calage : chaque plateforme et chaque sol, agrandis, avec la ligne de collision et une regle (graduation 5 unites)."""
import json,sys
from PIL import Image,ImageDraw
d=r".\Web\donnees"; S=r".\Outils\sonde\cale"; J=json.load(open(d+r"\jeu.json",encoding="utf-8")); vus=set(); K=3
def fond(n):
    im=Image.open(rf"{d}\decors\{n}.png").convert("RGBA"); b=Image.new("RGBA",im.size,(255,0,255,255)); b.alpha_composite(im); return b.convert("RGB")
for c in J["cartes"]:
    if c["mode"]=="vol": continue
    for t in c["tableaux"]:
        n=t["nom"]
        if n in vus or c["id"]=="phare" or (len(sys.argv)>1 and n not in sys.argv[1].split(",")): continue
        vus.add(n); im=fond(n); V=[]
        seg=[(a-t["x"],b-t["x"],z-t["z"],y-t["z"],"P") for a,b,z,y in t["plats"]]+[(p[0]-t["x"],q[0]-t["x"],p[1]-t["z"],q[1]-t["z"],"S") for p,q in zip(t["sol"],t["sol"][1:]) if q[0]-p[0]>12 and max(p[1],q[1])-t["z"]>5]
        for i,(a,b,za,zb,g) in enumerate(seg):
            x0,x1=max(0,int(a)-14),min(832,int(b)+14); y0,y1=int(555-max(za,zb))-26,int(555-min(za,zb))+34
            v=im.crop((x0,y0,x1,y1)).resize(((x1-x0)*K,(y1-y0)*K),0); q=ImageDraw.Draw(v); X=lambda x:(x-x0)*K; Y=lambda z:(555-z-y0)*K
            for u in range(int((x1-x0)/8)):
                xx=x0+u*8
                if a<=xx<=b-3: zz=za+(zb-za)*(xx-a)/(b-a); q.line((X(xx),Y(zz),X(xx+3),Y(zz+(zb-za)*3/(b-a))),fill=(0,255,255),width=1)
            for k in range(-6,5):
                q.line((0,Y(za+k*5),12 if k%2 else 20,Y(za+k*5)),fill=(255,255,0) if k else (255,0,0),width=1); q.line((v.width-(12 if k%2 else 20),Y(zb+k*5),v.width,Y(zb+k*5)),fill=(255,255,0) if k else (255,0,0),width=1)
            for x in (a,b): q.line((X(x),Y(za if x==a else zb)-12,X(x),Y(za if x==a else zb)+12),fill=(255,0,0))
            q.rectangle((22,0,150,11),fill="black"); q.text((24,0),f"{g}{i} {a:.0f}-{b:.0f} z{za:.0f}/{zb:.0f}",fill="white"); V.append(v)
        W=1560; x=y=h=0; pos=[]
        for v in V:
            if x+v.width>W and x: x=0; y+=h+6; h=0
            pos.append((x,y)); x+=v.width+6; h=max(h,v.height)
        s=Image.new("RGB",(max(W,max(v.width for v in V)),y+h),(40,40,40))
        for v,p in zip(V,pos): s.paste(v,p)
        s.save(rf"{S}\{n}.png"); print(n,s.size)

