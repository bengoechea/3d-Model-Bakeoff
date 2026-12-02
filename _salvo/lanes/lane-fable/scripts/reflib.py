# host-side reference library (cv2). Fixed crops, recorded here. Pixel convention: original image px.
import cv2, json, os, numpy as np
ROOT="/Users/kenbengoetxea/Project Management/Core-Functions/3D-Model-Bakeoff"
PK=ROOT+"/Feynman 3D Rebuild Baton/"
LANE=ROOT+"/_salvo/lanes/lane-fable/"
# id: (relative path, crop x0,y0,w,h in original px, render scale)
PHOTOS={
 "front":  ("01-fitting-photos/front-classroom.png", (420,40,640,800), 1.0),
 "plarge": ("01-fitting-photos/profile-large.webp", (0,0,720,675), 1.25),
 "forest": ("01-fitting-photos/profile-forest.webp", (140,80,440,440), 2.0),
 "tv":     ("01-fitting-photos/tv-threequarter-left-1983.webp", (470,0,350,350), 2.4),
}
MID={"front":"front-classroom","plarge":"profile-large","forest":"profile-forest","tv":"tv-threequarter-left-1983"}
def load(pid):
    path,crop,s=PHOTOS[pid]
    im=cv2.imread(PK+path)
    return im
def crop(pid):
    path,(x0,y0,w,h),s=PHOTOS[pid]
    im=load(pid)[y0:y0+h,x0:x0+w]
    return cv2.resize(im,(int(round(w*s)),int(round(h*s))),interpolation=cv2.INTER_CUBIC if s>1 else cv2.INTER_AREA)
def to_crop(pid,pts):
    path,(x0,y0,w,h),s=PHOTOS[pid]
    p=np.asarray(pts,float).reshape(-1,2)
    return (p-[x0,y0])*s
def manifest(pid):
    m=json.load(open(PK+"Reference Manifest.json"))
    for p in m["photographs"]:
        if p["id"]==MID[pid]: return p
