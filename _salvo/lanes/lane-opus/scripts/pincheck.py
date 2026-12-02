import json,sys
from PIL import Image,ImageDraw
L=sys.argv[1]; A=json.load(open(L+'/data/fit_annotations.json'))
def tile(k,f,box,scale):
    im=Image.open(f).convert('RGB').crop(box); im=im.resize((int(im.width*scale),int(im.height*scale)),Image.LANCZOS); d=ImageDraw.Draw(im)
    for p in A[k]['pins']:
        x,y=p['pixel']; x=(x-box[0])*scale; y=(y-box[1])*scale
        d.line([x-6,y,x+6,y],fill=(255,0,0)); d.line([x,y-6,x,y+6],fill=(255,0,0)); d.text((x+5,y+3),p['landmark'][:10],fill=(255,255,0))
    return im
a=tile('front-classroom','01-fitting-photos/front-classroom.png',(560,360,980,760),1.6)
b=tile('profile-large','01-fitting-photos/profile-large.webp',(380,150,700,675),1.28)
o=Image.new('RGB',(a.width+b.width,max(a.height,b.height))); o.paste(a,(0,0)); o.paste(b,(a.width,0))
o.thumbnail((1400,1400)); o.save(L+'/renders/pincheck.jpg',quality=88); print(o.size)
