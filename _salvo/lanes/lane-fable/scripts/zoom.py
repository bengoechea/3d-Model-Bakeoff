# usage: zoom.py pid x0 y0 w h scale out [grid]
import sys; sys.path.insert(0,__file__.rsplit('/',1)[0])
from reflib import *
pid=sys.argv[1]; x0,y0,w,h=map(int,sys.argv[2:6]); s=float(sys.argv[6]); out=sys.argv[7]; g=int(sys.argv[8]) if len(sys.argv)>8 else 50
im=load(pid)[y0:y0+h,x0:x0+w]
im=cv2.resize(im,(int(w*s),int(h*s)),interpolation=cv2.INTER_CUBIC)
if len(sys.argv)>9: # CLAHE
    lab=cv2.cvtColor(im,cv2.COLOR_BGR2LAB); lab[...,0]=cv2.createCLAHE(2.0,(8,8)).apply(lab[...,0]); im=cv2.cvtColor(lab,cv2.COLOR_LAB2BGR)
M=28
can=np.full((im.shape[0]+M,im.shape[1]+M,3),255,np.uint8); can[M:,M:]=im
for X in range((x0//g+1)*g,x0+w,g):
    px=int((X-x0)*s)+M; cv2.line(can,(px,M-6),(px,M),(0,0,0),1); cv2.putText(can,str(X),(px-12,M-9),cv2.FONT_HERSHEY_SIMPLEX,0.36,(0,0,0),1)
    cv2.line(can,(px,M),(px,can.shape[0]),(0,255,255),1) if g>=50 and False else None
for Y in range((y0//g+1)*g,y0+h,g):
    py=int((Y-y0)*s)+M; cv2.line(can,(M-6,py),(M,py),(0,0,0),1); cv2.putText(can,str(Y),(0,py+4),cv2.FONT_HERSHEY_SIMPLEX,0.33,(0,0,0),1)
# faint dotted grid
for X in range((x0//g+1)*g,x0+w,g):
    for Y in range((y0//g+1)*g,y0+h,g):
        cv2.circle(can,(int((X-x0)*s)+M,int((Y-y0)*s)+M),2,(0,255,255),-1)
cv2.imwrite(LANE+"work/"+out,can,[cv2.IMWRITE_JPEG_QUALITY,90]); print(can.shape)
