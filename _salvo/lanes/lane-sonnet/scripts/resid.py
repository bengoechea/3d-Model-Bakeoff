import sys, json, numpy as np, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fit_cam as F
lmN=json.load(open(sys.argv[1])); lmS=json.load(open(sys.argv[1].replace('_lm.json','_lmS.json'))); cams=json.load(open(sys.argv[2]))
for n,ph in F.photos.items():
    lm=F.blend(lmN,lmS,F.photos[n].get('expr',0.0)); c=cams[n]; par=np.array(c['ypr']+[c['s']]+c['t']); box=ph['box']; k=ph['k']
    names=[a for a in ph['lm'] if lm.get(a)]
    pr=F.project(np.array([lm[a] for a in names]),par)
    out=[]
    for a,p in zip(names,pr):
        t=(np.array(ph['lm'][a])-np.array(box[:2]))*k
        d=(t-p)/c['s']*1000   # mm, +x = photo further right, +y = photo further DOWN
        out.append(f"{a}:({d[0]:+.1f},{d[1]:+.1f})")
    print(n,"ypr",np.round(c['ypr'],1),"\n   dx,dy mm (photo-model; +y=down):"," ".join(out))
