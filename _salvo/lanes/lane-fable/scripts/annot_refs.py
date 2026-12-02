import sys; sys.path.insert(0,__file__.rsplit('/',1)[0])
from reflib import *
for pid in PHOTOS:
    c=crop(pid); a=c.copy()
    m=manifest(pid); ha=m["historicalAnnotations"]
    for pin in ha["pins"]:
        if not pin["visible"]: continue
        x,y=to_crop(pid,pin["pixel"])[0]
        cv2.circle(a,(int(x),int(y)),4,(0,255,255),1); cv2.putText(a,pin["landmark"][:10],(int(x)+6,int(y)),cv2.FONT_HERSHEY_SIMPLEX,0.35,(0,255,255),1)
    for con in ha["contours"]:
        for seg in con["segments"]:
            pts=to_crop(pid,seg["pixels"]).astype(np.int32)
            cv2.polylines(a,[pts],False,(0,255,0),1)
            print(pid,con["name"],seg["part"],len(pts),seg.get("flip"),seg.get("expression_sensitive"))
    print(pid,"notes:",json.dumps(ha.get("initialFitNotes"))[:600])
    cv2.imwrite(LANE+"work/crop_%s.jpg"%pid,c,[cv2.IMWRITE_JPEG_QUALITY,92])
    cv2.imwrite(LANE+"work/annot_%s.jpg"%pid,a,[cv2.IMWRITE_JPEG_QUALITY,90])
    print(pid,c.shape)
