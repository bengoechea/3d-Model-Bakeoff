import bpy, bmesh, sys, os, json, math, importlib
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import params as P, common as C
importlib.reload(P)
argv = sys.argv[sys.argv.index("--")+1:] if "--" in sys.argv else []
OUT = argv[0]; LM_OUT = argv[1] if len(argv)>1 else None
NZ_HEAD, NZ_BODY, NA = 118, 34, 192

def build_loft():
    zs_head = np.linspace(P.Z_TOP, -0.13, NZ_HEAD)
    zs_body = np.linspace(-0.13, -0.40, NZ_BODY+1)[1:]
    zs = np.concatenate([zs_head, zs_body])
    S = P.SECT
    phi = np.linspace(0, 2*np.pi, NA, endpoint=False)
    s, c = np.sin(phi), np.cos(phi)
    verts = []; ring_idx = []
    for k, z in enumerate(zs):
        zz = min(z, P.Z_ELL)
        F = C.interp(S, zz, 1); B = C.interp(S, zz, 2); W = C.interp(S, zz, 3); n = C.interp(S, zz, 4)
        if z > P.Z_ELL:
            e = math.sqrt(max(0.0, 1 - ((z-P.Z_ELL)/(P.Z_TOP-P.Z_ELL))**2)); F*=e; B*=e; W*=e
        if z >= P.Z_TOP - 1e-9:
            ring_idx.append([len(verts)]*1); verts.append((0.0, 0.0, z)); continue
        p = 2.0/n
        x = W*np.sign(s)*np.abs(s)**p
        f = np.where(c>=0, F*np.abs(c)**p, -B*np.abs(c)**p)
        start = len(verts)
        for j in range(NA): verts.append((x[j], f[j], z))
        ring_idx.append(list(range(start, start+NA)))
    V = np.array(verts, float)
    faces = []
    for k in range(len(zs)-1):
        a, b = ring_idx[k], ring_idx[k+1]
        if len(a) == 1:
            for j in range(NA): faces.append((a[0], b[(j+1)%NA], b[j]))
        else:
            for j in range(NA):
                j2 = (j+1) % NA
                faces.append((a[j], a[j2], b[j2], b[j]))
    return V, faces, ring_idx, zs

def tri_faces(faces):
    t = []
    for f in faces:
        if len(f)==3: t.append(f)
        else: t += [(f[0],f[1],f[2]),(f[0],f[2],f[3])]
    return np.array(t)

def seg_dist(Pp, pts):
    d = np.full(len(Pp), 1e9)
    for a, b in zip(pts[:-1], pts[1:]):
        a = np.array(a); b = np.array(b); ab = b-a
        t = np.clip(((Pp-a)@ab)/(ab@ab), 0, 1)
        q = a + t[:,None]*ab
        d = np.minimum(d, np.linalg.norm(Pp-q, axis=1))
    return d

def apply_features(V, faces):
    T = tri_faces(faces)
    # nose (absolute forward profile)
    z = V[:,2]; x = V[:,0]; f = V[:,1]
    front = f > 0.05
    Fmid = C.interp(P.SECT, np.clip(z, -0.4, P.Z_ELL), 1)
    NF = np.interp(z, P.NOSE_F[:,0], P.NOSE_F[:,1], left=0, right=0)
    inside = (z >= P.NOSE_F[0,0]) & (z <= P.NOSE_F[-1,0])
    wx = np.interp(z, P.NOSE_WX[:,0], P.NOSE_WX[:,1])
    g = np.exp(-(np.abs(x)/wx)**4)
    delta = np.where(front & inside, g*np.maximum(0, NF-Fmid), 0)
    V[:,1] += delta
    for sgn in (1,-1):
        for d in (P.ALA, P.NOSTRIL):
            c = np.array(d['c']); c[0]*=sgn; r = np.array(d['r'])
            w = np.exp(-0.5*(((V-c)/r)**2).sum(1)); V[:,1] += d['amp']*w*front
    N = C.vnormals(V, T)
    # make sure normals face outward (face frame): flip if mean dot radial negative
    rad = V.copy(); rad[:,2]=0
    if (N*rad).sum() < 0: N = -N
    D = np.zeros_like(V)
    for ft in P.FEATURES:
        mir = [1,-1] if ft.get('mirror') else [1]
        for sgn in mir:
            if ft['kind']=='g':
                c = np.array(ft['c'],float); c[0]*=sgn; r = np.array(ft['r'])
                w = np.exp(-0.5*(((V-c)/r)**2).sum(1))
                D += N*(ft['amp']*w)[:,None]
            elif ft['kind']=='path':
                pts = [(p[0]*sgn,p[1],p[2]) for p in ft['pts']]
                d = seg_dist(V, pts); w = np.exp(-0.5*(d/ft['r'])**2)
                w *= (V[:,1] > 0.0)
                D += N*(ft['amp']*w)[:,None]
            elif ft['kind']=='ap':
                cx = ft['c'][0]*sgn; cz = ft['c'][2]
                q = ((V[:,0]-cx)/ft['a'])**2 + ((V[:,2]-cz)/ft['b'])**2
                w = np.exp(-q**2) * (V[:,1]>0.05)
                D[:,1] += -ft['depth']*w
                rim = np.exp(-((np.sqrt(q)-1.35)/0.30)**2)*(V[:,1]>0.05)
                D += N*(0.0018*rim)[:,None]
    V = V + D
    return V

def make_obj(name, V, faces, smooth=True):
    Vb = np.column_stack([V[:,0], -V[:,1], V[:,2]])
    me = bpy.data.meshes.new(name+"Mesh")
    me.from_pydata([tuple(v) for v in Vb], [], [tuple(int(i) for i in f) for f in faces])
    me.update()
    ob = bpy.data.objects.new(name, me); bpy.context.collection.objects.link(ob)
    if smooth:
        for p in me.polygons: p.use_smooth = True
    return ob

def ear_mesh(side):
    E = P.EAR
    nu, nv = 36, 28
    verts=[]; faces=[]
    u = np.linspace(-1,1,nu); v = np.linspace(0,2*np.pi,nv,endpoint=False)
    # flattened ellipsoid in (thickness along x, width along f, height z)
    th = np.linspace(0, np.pi, nu)
    for i,t in enumerate(th):
        for j,p in enumerate(v):
            hz = E['h']/2*np.cos(t); rr = np.sin(t)
            wf = E['w']/2*rr*np.cos(p) ; tx = E['thick']/2*rr*np.sin(p)
            # taper: lobe narrower at bottom
            taper = 1.0 - 0.28*max(0,-np.cos(t))
            wf *= taper
            # helix rim + concha: displace thickness
            tx += 0.0
            verts.append((tx, wf, hz))
    V = np.array(verts)
    # concha dent on outer face (+x side before mirroring): reduce thickness near centre
    r = np.hypot(V[:,1]/(E['w']/2), V[:,2]/(E['h']/2))
    V[:,0] = np.where(V[:,0]>0, V[:,0]*(0.35+0.65*np.clip(r*1.5,0,1)), V[:,0])
    # flare: rotate about z so top/back stands off the head
    a = math.radians(-12)
    xs, fs = V[:,0].copy(), V[:,1].copy()
    # offset so medial half buried in head
    V[:,0] += E['x'] + E['thick']*0.0 + 0.004 ; V[:,1] += E['f']; V[:,2] += E['z']
    V[:,0] += 0.004*np.clip((V[:,2]-E['z'])/(E['h']/2),-1,1)  # top stands further out
    faces=[]
    for i in range(nu-1):
        for j in range(nv):
            j2=(j+1)%nv
            faces.append((i*nv+j, i*nv+j2, (i+1)*nv+j2, (i+1)*nv+j))
    if side<0: V[:,0]*=-1; faces=[f[::-1] for f in faces]
    return V, faces

def main():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    V, faces, ring_idx, zs = build_loft()
    V = apply_features(V, faces)
    # orientation check against radial
    T = tri_faces(faces); N = C.vnormals(V,T); rad=V.copy(); rad[:,2]=0
    if (N*rad).sum() < 0: faces=[f[::-1] for f in faces]
    head = make_obj("Skin_HeadBust", V, faces)
    # eyes
    for sgn,nm in ((1,"Eye_L"),(-1,"Eye_R")):
        bpy.ops.mesh.primitive_uv_sphere_add(segments=48, ring_count=32, radius=P.EYE['R'], location=(P.EYE['c'][0]*sgn, -P.EYE['c'][1], P.EYE['c'][2]))
        o = bpy.context.active_object; o.name = nm
        bpy.ops.object.shade_smooth()
    # ears
    for sgn,nm in ((1,"Ear_L"),(-1,"Ear_R")):
        EV, EF = ear_mesh(sgn)
        make_obj(nm, EV, EF)
    bpy.ops.wm.save_as_mainfile(filepath=OUT)
    # landmark probe on actual mesh
    if LM_OUT:
        def surf(x0, z0, tol=0.0035, fmax=True):
            m = (np.abs(V[:,0]-x0)<tol)&(np.abs(V[:,2]-z0)<tol)&(V[:,1]>0.0)
            idx = np.where(m)[0]
            if len(idx)==0: return None
            k = idx[np.argmax(V[idx,1])]
            return [float(V[k,0]), float(-V[k,1]), float(V[k,2])]
        lm = {}
        zc = P.EYE['c'][2]
        lm['eyeL_c'] = [P.EYE['c'][0], -(P.EYE['c'][1]+P.EYE['R']), zc]
        lm['eyeR_c'] = [-P.EYE['c'][0], -(P.EYE['c'][1]+P.EYE['R']), zc]
        # nose tip: max forward near midline
        m = (np.abs(V[:,0])<0.006)&(V[:,2]>-0.045)&(V[:,2]<-0.02)
        idx=np.where(m)[0]; k=idx[np.argmax(V[idx,1])]; lm['nose_tip']=[float(V[k,0]),float(-V[k,1]),float(V[k,2])]
        lm['nasion']=surf(0,0.0); lm['glabella']=surf(0,0.022); lm['subnasale']=surf(0,-0.0447,0.002)
        lm['upper_lip']=surf(0,-0.0535,0.002); lm['seam_c']=surf(0,-0.0665,0.0015)
        lm['lower_lip']=surf(0,-0.0722,0.0015); lm['sulcus']=surf(0,-0.0790,0.002); lm['pogonion']=surf(0,-0.093,0.002)
        m=(np.abs(V[:,0])<0.006)&(V[:,2]<-0.09)&(V[:,2]>-0.118)&(V[:,1]>0.085); idx=np.where(m)[0]; k=idx[np.argmin(V[idx,2])]
        lm['menton']=[float(V[k,0]),float(-V[k,1]),float(V[k,2])]
        lm['seam_endL']=surf(0.028,-0.0645,0.002); lm['seam_endR']=surf(-0.028,-0.0645,0.002)
        lm['dimpleL']=surf(0.042,-0.067,0.003); lm['dimpleR']=surf(-0.042,-0.067,0.003)
        lm['alaL']=surf(0.0195,-0.0385,0.002); lm['alaR']=surf(-0.0195,-0.0385,0.002)
        lm['browL']=surf(0.030,0.026,0.003); lm['browR']=surf(-0.030,0.026,0.003)
        lm['cheekL']=surf(0.0585,-0.015,0.003); lm['cheekR']=surf(-0.0585,-0.015,0.003)
        lm['earlobeL']=[P.EAR['x']+0.006, -P.EAR['f'], P.EAR['z']-P.EAR['h']/2]
        lm['earlobeR']=[-(P.EAR['x']+0.006), -P.EAR['f'], P.EAR['z']-P.EAR['h']/2]
        json.dump(lm, open(LM_OUT,'w'), indent=1)
    tris = sum(len(f)-2 for f in faces)
    print("BUILD_OK verts", len(V), "tris(head)", tris)
main()
