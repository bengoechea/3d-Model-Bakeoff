import numpy as np, math
def interp(tab, z, col):
    from scipy.interpolate import PchipInterpolator
    return PchipInterpolator(tab[:,0], tab[:,col], extrapolate=False)(np.clip(z, tab[0,0], tab[-1,0]))
def vnormals(V, F):
    n = np.zeros_like(V)
    tri = F
    a,b,c = V[tri[:,0]],V[tri[:,1]],V[tri[:,2]]
    fn = np.cross(b-a, c-a)
    for k in range(3): np.add.at(n, tri[:,k], fn)
    l = np.linalg.norm(n,axis=1,keepdims=True); l[l==0]=1
    return n/l
