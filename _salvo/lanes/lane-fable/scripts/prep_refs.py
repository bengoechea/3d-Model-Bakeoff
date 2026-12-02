import cv2, os, sys, numpy as np
ROOT="/Users/kenbengoetxea/Project Management/Core-Functions/3D-Model-Bakeoff"
P=ROOT+"/Feynman 3D Rebuild Baton/01-fitting-photos/"
L=ROOT+"/_salvo/lanes/lane-fable/work/"
for n in ["front-classroom.png","profile-forest.webp","profile-large.webp","tv-threequarter-left-1983.webp"]:
    im=cv2.imread(P+n); print(n, None if im is None else im.shape)
    if im is None:
        from PIL import Image
        im=cv2.cvtColor(np.array(Image.open(P+n).convert('RGB')),cv2.COLOR_RGB2BGR); print(' via PIL',im.shape)
    h,w=im.shape[:2]; s=min(1.0,1200/max(h,w))
    cv2.imwrite(L+"ref_"+n.split('.')[0]+".jpg", cv2.resize(im,(int(w*s),int(h*s)),interpolation=cv2.INTER_AREA),[cv2.IMWRITE_JPEG_QUALITY,88])
im=cv2.imread(ROOT+"/Feynman 3D Rebuild Baton/04-art-direction/era-look-painting.jpg"); print('art',im.shape)
h,w=im.shape[:2]; s=min(1.0,900/max(h,w)); cv2.imwrite(L+"ref_art.jpg",cv2.resize(im,(int(w*s),int(h*s))))
