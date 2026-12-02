# host python: solve weak-perspective (orthographic) camera per photo from landmark correspondences
import json, sys, numpy as np
from scipy.optimize import least_squares
HERE=sys.path[0]
PRIORPX=12.0
photos=json.load(open(HERE+"/photos.json"))
def rot(ypr):
    y,p,r=np.radians(ypr)
    Rz=np.array([[np.cos(y),-np.sin(y),0],[np.sin(y),np.cos(y),0],[0,0,1]])
    Rx=np.array([[1,0,0],[0,np.cos(p),-np.sin(p)],[0,np.sin(p),np.cos(p)]])
    Ry=np.array([[np.cos(r),0,np.sin(r)],[0,1,0],[-np.sin(r),0,np.cos(r)]])
    return Ry@Rx@Rz
def project(P3,par):
    R=rot(par[:3]); s,tx,ty=par[3:]
    q=(R@P3.T).T
    return np.column_stack([tx+s*q[:,0], ty-s*q[:,2]])
def blend(lmN, lmS, v):
    return {n:(None if lmN.get(n) is None else (np.array(lmN[n])+v*(np.array(lmS.get(n,lmN[n]))-np.array(lmN[n]))).tolist()) for n in lmN}
def fit(name, lm3d):
    ph=photos[name]; box=ph['box']; k=ph['k']
    names=[n for n in ph['lm'] if n in lm3d and lm3d[n] is not None]
    P3=np.array([lm3d[n] for n in names]); p2=np.array([[(ph['lm'][n][0]-box[0])*k,(ph['lm'][n][1]-box[1])*k] for n in names])
    w=np.array([ph.get('w',{}).get(n,1.0) for n in names])
    W=int((box[2]-box[0])*k); H=int((box[3]-box[1])*k)
    best=None
    for dy in (0,-6,6):
        for dp in (0,-6,6):
            init=np.array([ph['init'][0]+dy,ph['init'][1]+dp,ph['init'][2],3500*k/ (1.0)*0+ k*4000*0+ 0.0,0,0],float)
            # scale guess: eye-to-menton etc ~ use spread ratio
            spread2=np.ptp(p2,axis=0).max(); spread3=np.ptp(P3,axis=0).max()
            init[3]=spread2/spread3*1.0; init[4]=p2[:,0].mean(); init[5]=p2[:,1].mean()
            sig=np.array(ph.get('sig',[8,6,4]),float)
            def res(par): return np.concatenate([((project(P3,par)-p2)*w[:,None]).ravel(), (par[:3]-np.array(ph['init']))/sig*PRIORPX])
            r=least_squares(res,init,bounds=([-100,-40,-30,1,-1e5,-1e5],[100,40,30,1e5,1e5,1e5]))
            if best is None or r.cost<best.cost: best=r
    par=best.x; pr=project(P3,par); err=np.linalg.norm(pr-p2,axis=1)
    return dict(ypr=par[:3].tolist(),s=float(par[3]),t=[float(par[4]),float(par[5])],size=[W,H]), dict(zip(names,(err/k).round(1).tolist())), dict(zip(names,pr.round(1).tolist())), p2
if __name__=="__main__":
    lmN=json.load(open(sys.argv[1])); lmSf=json.load(open(sys.argv[1].replace('_lm.json','_lmS.json'))); out=sys.argv[2]
    cams={}; allerr={}
    for n in photos:
        lm=blend(lmN,lmSf,photos[n].get('expr',0.0)); c,e,pr,_=fit(n,lm); cams[n]=c; cams[n]['expr']=photos[n].get('expr',0.0); allerr[n]=e
        print(n,"ypr",np.round(c['ypr'],1),"s",round(c['s']),"mean err(orig px)",round(float(np.mean(list(e.values()))),1)," ",e)
    json.dump(cams,open(out,'w'),indent=1); json.dump(allerr,open(out.replace('.json','_err.json'),'w'),indent=1)
