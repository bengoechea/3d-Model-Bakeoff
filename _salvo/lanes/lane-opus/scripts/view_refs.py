import json,sys
from PIL import Image,ImageDraw
L=sys.argv[1]; A=json.load(open(L+'/data/fit_annotations.json'))
files={'front-classroom':'01-fitting-photos/front-classroom.png','profile-forest':'01-fitting-photos/profile-forest.webp','profile-large':'01-fitting-photos/profile-large.webp','tv-threequarter-left-1983':'01-fitting-photos/tv-threequarter-left-1983.webp'}
tiles=[]
for k,f in files.items():
    im=Image.open(f).convert('RGB'); d=ImageDraw.Draw(im)
    for p in A[k]['pins']:
        x,y=p['pixel']; d.ellipse([x-3,y-3,x+3,y+3],outline=(255,0,0))
    for c in A[k]['contours']:
        for s in c['segments']:
            d.line([tuple(q) for q in s['pixels']],fill=(0,255,0),width=1)
    tiles.append(im)
W=700
rs=[t.resize((W,int(t.height*W/t.width))) for t in tiles]
H=max(r.height for r in rs[:2])+max(r.height for r in rs[2:])
out=Image.new('RGB',(2*W,H)); out.paste(rs[0],(0,0)); out.paste(rs[1],(W,0))
y=max(r.height for r in rs[:2]); out.paste(rs[2],(0,y)); out.paste(rs[3],(W,y))
out.thumbnail((1400,1400)); out.save(L+'/renders/refs_overview.jpg',quality=85)
print(out.size)
