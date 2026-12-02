# host: build composite photo | model render | edge-overlay with landmarks. usage: composite.py TAG cams.json lm.json err.json views...
import sys, json, numpy as np, cv2, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fit_cam as F
TAG, CAMS, LM = sys.argv[1], sys.argv[2], sys.argv[3]; views = sys.argv[4:]
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
PH = "/Users/kenbengoetxea/Project Management/Core-Functions/3D-Model-Bakeoff/Feynman 3D Rebuild Baton/01-fitting-photos/"
cams = json.load(open(CAMS)); lmN = json.load(open(LM)); lmS = json.load(open(LM.replace('_lm.json','_lmS.json'))); photos = F.photos
for v in views:
    ph = photos[v]; c = cams[v]; lm = F.blend(lmN,lmS,ph.get('expr',0.0)); box = ph['box']; k = ph['k']; W,H = c['size']
    im = cv2.imread(PH+ph['file'], cv2.IMREAD_COLOR)
    if im is None:
        from PIL import Image; im = cv2.cvtColor(np.array(Image.open(PH+ph['file']).convert('RGB')), cv2.COLOR_RGB2BGR)
    crop = im[box[1]:box[3], box[0]:box[2]]; crop = cv2.resize(crop, (W,H), interpolation=cv2.INTER_CUBIC)
    r = cv2.imread(f"{ROOT}/renders/{TAG}_{v}_{os.environ.get('MODE','clay')}.png", cv2.IMREAD_UNCHANGED)
    if r is None: continue
    a = r[:,:,3:4].astype(float)/255; bg = np.full((H,W,3), 128, np.uint8)
    model = (r[:,:,:3]*a + bg*(1-a)).astype(np.uint8)
    mask = (r[:,:,3] > 128).astype(np.uint8)
    cnt,_ = cv2.findContours(mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
    ov = crop.copy(); cv2.drawContours(ov, cnt, -1, (0,0,255), 1)
    # edges of model shading
    g = cv2.cvtColor(model, cv2.COLOR_BGR2GRAY); ed = cv2.Canny(g, 40, 100); ov[ed>0] = (0,200,255)
    par = np.array(c['ypr']+[c['s']]+c['t'])
    names = [n for n in ph['lm'] if lm.get(n)]
    P3 = np.array([lm[n] for n in names]); pr = F.project(P3, par)
    for n,p in zip(names, pr):
        t = ((np.array(ph['lm'][n]) - np.array(box[:2]))*k)
        cv2.circle(ov, (int(t[0]),int(t[1])), 4, (0,255,0), -1)   # photo landmark (green)
        cv2.circle(ov, (int(p[0]),int(p[1])), 4, (255,0,0), 1)    # model landmark (blue ring)
        cv2.line(ov, (int(t[0]),int(t[1])), (int(p[0]),int(p[1])), (255,255,0), 1)
    PW = int(os.environ.get('PW','460')); P2 = os.environ.get('PANELS','3')=='2'
    pw = PW; sc = pw/W
    panels = (crop, model) if P2 else (crop, model, ov)
    row = np.hstack([cv2.resize(x,(pw,int(H*sc))) for x in panels])
    out = f"{ROOT}/renders/{TAG}_{v}_{os.environ.get('MODE','clay')}comp{'2' if P2 else ''}.jpg"; cv2.imwrite(out, row, [cv2.IMWRITE_JPEG_QUALITY, 85]); print(out, row.shape)
