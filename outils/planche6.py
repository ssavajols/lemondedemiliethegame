from PIL import Image
f=Image.new('RGB',(1890,790))
for k in range(6):
    a=Image.open(f'./Outils/sonde/web_diag_p{k+1}.png').convert('RGB'); a=a.resize((940,round(940*a.height/a.width))) if k<2 else a.resize((465,round(465*a.height/a.width))); f.paste(a,(k*945,0) if k<2 else ((k-2)*472,545))
f.save('./Outils/sonde/z.jpg',quality=90)
