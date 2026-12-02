import sys, json, numpy as np, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fit_cam as F
T=sys.argv[1]; W="work/"
cams=json.load(open(W+T+"_cams.json")); V=np.load(W+T+"_skin.npy"); VS=np.load(W+T+"_skinS.npy")
ph=F.photos['front']; V=V+ph.get('expr',0.0)*(VS-V); c=cams['front']; par=np.array(c['ypr']+[c['s']]+c['t']); box=ph['box']; k=ph['k']
pr=F.project(V[V[:,1]<0.0],par)   # front-facing hemisphere only is irrelevant for silhouette; use all
pr=F.project(V,par); ox=pr[:,0]/k+box[0]; oy=pr[:,1]/k+box[1]
e=ph['edges']; out=[]
for y,l,r in zip(e['rows'],e['left'],e['right']):
    m=np.abs(oy-y)<3
    # exclude ear x-range by using only vertices with |model x|<0.062 (skin/cheek, not ear)
    m&=(np.abs(V[:,0])<0.068)&(V[:,1]<-0.045)
    L=ox[m].min(); R=ox[m].max()
    out.append((y,round(L-l,1),round(R-r,1)))
print("front edge diff orig px (model-photo) [row, left, right]; width model-photo:",out)
