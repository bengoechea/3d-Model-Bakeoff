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
    from scipy.ndimage import gaussian_filter1d
    zzs = np.minimum(zs, P.Z_ELL)
    S = P.SECT
    Farr = C.interp(S, zzs, 1); Barr = C.interp(S, zzs, 2); Warr = C.interp(S, zzs, 3); narr = C.interp(S, zzs, 4); Wsarr = C.interp(S, zzs, 5)
    sg = P.SMOOTH
    Farr = gaussian_filter1d(Farr, sg['F'], mode='nearest'); Barr = gaussian_filter1d(Barr, sg['B'], mode='nearest')
    Warr = gaussian_filter1d(Warr, sg['W'], mode='nearest'); Wsarr = gaussian_filter1d(Wsarr, sg['Ws'], mode='nearest'); narr = gaussian_filter1d(narr, sg['W'], mode='nearest')
    verts = []; ring_idx = []
    for k, z in enumerate(zs):
        F = Farr[k]; B = Barr[k]; W = Warr[k]; n = narr[k]; Ws = Wsarr[k]
        if z > P.Z_ELL:
            e = math.sqrt(max(0.0, 1 - ((z-P.Z_ELL)/(P.Z_TOP-P.Z_ELL))**2)); F*=e; B*=e; W*=e; Ws*=e
        if z >= P.Z_TOP - 1e-9:
            ring_idx.append([len(verts)]*1); verts.append((0.0, 0.0, z)); continue
        p = 2.0/n
        tt = np.clip((0.45-c)/0.9,0,1); tt = tt*tt*(3-2*tt)
        Wc = W + (Ws-W)*tt
        x = Wc*np.sign(s)*np.abs(s)**p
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


def g3(V, c, r): return np.exp(-0.5*(((V-np.array(c))/np.array(r))**2).sum(1))
def smile_deform(V0, faces=None):
    S = P.SMILE; V = V0.copy(); x=V0[:,0]; f=V0[:,1]; z=V0[:,2]
    front = np.clip((f-0.03)/0.04,0,1); front=front*front*(3-2*front)
    ax = np.abs(x)
    gzw = np.exp(-0.5*((z+0.061)/0.012)**2)*front
    taper = np.exp(-0.5*(np.maximum(0, ax-0.040)/0.010)**2)
    kside = np.where(x<0, S['kx_R'], S['kx_L'])
    xn = x*(1+kside*gzw*taper)                      # widen the mouth (corners move out)
    V[:,0] = xn
    axn = np.abs(xn)
    sx = np.clip(axn/0.040, 0, 1.3)**2 * np.exp(-0.5*(np.maximum(0, axn-0.044)/0.012)**2)
    Aside = np.where(x<0, S['A_R'], S['A_L'])
    V[:,2] += Aside*sx*gzw
    V[:,2] += S['seam_lift']*gzw*np.exp(-0.5*(x/0.032)**2)     # lips ride up with the smile (smile key only)
    for sg,Ac in ((-1,S['A_R']),(1,S['A_L'])):
        wc = g3(V0,(sg*0.047,0.098,-0.040),(0.020,0.03,0.018))*front
        V[:,2] += S['cheek']*(Ac/0.012)*wc*0.8
        V[:,1] += S['cheek_f']*(Ac/0.012)*wc
        wl = g3(V0,(sg*0.0325,0.108,-0.014),(0.020,0.03,0.006))*front
        V[:,2] += S['lowerlid']*(Ac/0.012)*wl
    # thin the lip rolls in the smile key only (undo part of the neutral lip bumps along the normal)
    if faces is not None:
        Tt = tri_faces(faces); Nn = C.vnormals(V0, Tt); rr = V0.copy(); rr[:,2]=0
        if (Nn*rr).sum() < 0: Nn = -Nn
        for ft in P.FEATURES:
            if ft['name'] in ('upper_lip','lower_lip'):
                w = g3(V0, ft['c'], ft['r'])
                V += Nn*(-S['lip_thin']*ft['amp']*w)[:,None]
        zs0 = -0.0635; wl2 = np.exp(-0.5*((z-zs0)/0.012)**2)*np.exp(-0.5*(x/0.032)**2)*front
        V[:,2] = zs0 + (V[:,2]-zs0)*(1-S['lip_compress']*wl2)
    return V
def smile_creases(V, faces):
    T = tri_faces(faces); N = C.vnormals(V, T); rad=V.copy(); rad[:,2]=0
    if (N*rad).sum() < 0: N = -N
    S = P.SMILE; D = np.zeros_like(V)
    for pts in (S['crease_R'], S['crease_L']):
        d = seg_dist(V, pts); w = np.exp(-0.5*(d/0.0024)**2)*np.clip((V[:,1]-0.03)/0.04,0,1)
        D += N*(S['crease_amp']*w)[:,None]
    NL = P.NASOLAB
    for sg in (-1,1):
        pts=[(p[0]*sg,p[1],p[2]) for p in NL['pts']]
        d = seg_dist(V, pts); w = np.exp(-0.5*(d/NL['r'])**2)*np.clip((V[:,1]-0.03)/0.04,0,1)
        D += N*(NL['amp']*w)[:,None]
    return V + D
def jaw_deform(V0):
    J = P.JAW; V=V0.copy(); a=math.radians(J['angle_deg'])
    w = np.clip((J['z0']-V0[:,2])/J['ramp'],0,1); w=w*w*(3-2*w)
    w *= np.clip((V0[:,1]+0.02)/0.06,0,1)    # front of face moves, back of head does not
    fp,zp = J['pivot']
    df = V0[:,1]-fp; dz = V0[:,2]-zp
    # rotation about x-axis pivot: chin goes down/back when opening
    nf = fp + df*np.cos(a*w) + dz*np.sin(a*w)
    nz = zp - df*np.sin(a*w) + dz*np.cos(a*w)
    V[:,1]=nf; V[:,2]=nz
    return V

def outward_faces(Vb, faces):
    """Return faces wound so the signed volume is positive (outward normals). Face-frame -> Blender is a reflection, so this must be checked in Blender coords."""
    tri=[]
    for f in faces:
        f=[int(i) for i in f]
        for k in range(1,len(f)-1): tri.append((f[0],f[k],f[k+1]))
    t=np.array(tri); a,b,c=Vb[t[:,0]],Vb[t[:,1]],Vb[t[:,2]]
    vol=np.einsum('ij,ij->i',a,np.cross(b,c)).sum()/6.0
    return [tuple(f[::-1]) for f in faces] if vol<0 else [tuple(f) for f in faces]
def make_obj(name, V, faces, smooth=True):
    Vb = np.column_stack([V[:,0], -V[:,1], V[:,2]])
    faces = outward_faces(Vb, faces)
    me = bpy.data.meshes.new(name+"Mesh")
    me.from_pydata([tuple(v) for v in Vb], [], [tuple(int(i) for i in f) for f in faces])
    me.update()
    ob = bpy.data.objects.new(name, me); bpy.context.collection.objects.link(ob)
    if smooth:
        for p in me.polygons: p.use_smooth = True
    return ob

def ear_mesh(side):
    E = P.EAR
    nu, nv = 14, 40
    hw, hh = E['w']/2, E['h']/2
    Vf=[]; 
    # outer (front) surface: polar grid on ellipse; height profile with raised helix rim + dented concha
    for i in range(nu+1):
        u = i/nu
        for j in range(nv):
            p = 2*np.pi*j/nv
            a_ = u*hw*np.cos(p)*(1.0 - 0.22*max(0.0,-np.sin(p))*u)   # lobe narrower
            b_ = u*hh*np.sin(p) + E.get('shift',0)*0
            hgt = E['thick']*(0.25 + 1.0*np.exp(-((u-0.82)/0.12)**2) - 0.55*np.exp(-(u/0.42)**2) + 0.35*np.exp(-((u-0.45)/0.10)**2)*(np.cos(p)<0.2))
            hgt *= (1-np.clip((u-0.93)/0.07,0,1))   # fall to zero at the rim edge
            # lobe is thin, top is thick
            if np.sin(p)<-0.4: hgt*=0.55
            Vf.append((a_, b_, hgt))
    Vf = np.array(Vf)
    Wl = C.interp(P.SECT, E['z'], 5)
    out=[]
    for a_,b_,hgt in Vf:
        # a_ along forward(+) / back(-): ear opens toward back -> helix back side stands off more
        stand = E["flare"]*np.clip(0.5+(a_/ (2*hw)),0,1.2)*(0.6+0.4*(b_/hh))   # top/back flares outward
        x = Wl - 0.004 + hgt + stand
        out.append((x, E['f'] - a_*(-1)*(-1) , E['z']+b_))
    V = np.array(out)
    # root disc (back face) pulled into head
    faces=[]
    for i in range(nu):
        for j in range(nv):
            j2=(j+1)%nv
            faces.append((i*nv+j+nv, i*nv+j2+nv, i*nv+j2, i*nv+j))
    # fix centre ring (i=0 collapses to one point repeated nv times) -> fine (degenerate tris dropped in export)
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
    V_s = smile_creases(smile_deform(V, faces), faces); V_j = jaw_deform(V)
    np.save(OUT.replace('.blend','_skinS.npy'), np.column_stack([V_s[:,0], -V_s[:,1], V_s[:,2]]))
    head.shape_key_add(name="Basis", from_mix=False)
    for nm,VV in (("smile",V_s),("jaw_open",V_j)):
        sk = head.shape_key_add(name=nm, from_mix=False)
        for i,v in enumerate(VV): sk.data[i].co = (v[0], -v[1], v[2])
    np.save(OUT.replace('.blend','_skin.npy'), np.column_stack([V[:,0], -V[:,1], V[:,2]]))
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
        lm['eyeL_c'] = [P.EYE['c'][0], -P.EYE['c'][1], zc]
        lm['eyeR_c'] = [-P.EYE['c'][0], -P.EYE['c'][1], zc]
        # nose tip: max forward near midline
        m = (np.abs(V[:,0])<0.006)&(V[:,2]>-0.045)&(V[:,2]<-0.02)
        idx=np.where(m)[0]; k=idx[np.argmax(V[idx,1])]; lm['nose_tip']=[float(V[k,0]),float(-V[k,1]),float(V[k,2])]
        lm['nasion']=surf(0,0.0); lm['glabella']=surf(0,0.022); lm['subnasale']=surf(0,-0.0455,0.002)
        lm['upper_lip']=surf(0,-0.0505,0.002); lm['seam_c']=surf(0,-0.0635,0.0028)
        lm['lower_lip']=surf(0,-0.0692,0.0025); lm['sulcus']=surf(0,-0.0760,0.002); lm["pogonion"]=surf(0,-0.0895,0.002)
        lm['menton']=surf(0,-0.1065,0.0018)
        lm['seam_endL']=surf(0.028,-0.0615,0.003); lm['seam_endR']=surf(-0.028,-0.0615,0.003)
        lm['dimpleL']=surf(0.042,-0.067,0.003); lm['dimpleR']=surf(-0.042,-0.067,0.003)
        lm['alaL']=surf(0.0195,-0.0385,0.002); lm['alaR']=surf(-0.0195,-0.0385,0.002)
        lm['browL']=surf(0.037,0.024,0.003); lm['browR']=surf(-0.037,0.024,0.003)
        lm['cheekL']=surf(0.0585,-0.015,0.003); lm['cheekR']=surf(-0.0585,-0.015,0.003)
        lm['earlobeL']=[P.EAR['x']+0.006, -P.EAR['f'], P.EAR['z']-P.EAR['h']/2]
        lm['earlobeR']=[-(P.EAR['x']+0.006), -P.EAR['f'], P.EAR['z']-P.EAR['h']/2]
        json.dump(lm, open(LM_OUT,'w'), indent=1)
        # smile landmarks: track the same vertices
        def surf_i(x0,z0,tol):
            m=(np.abs(V[:,0]-x0)<tol)&(np.abs(V[:,2]-z0)<tol)&(V[:,1]>0.0); idx=np.where(m)[0]
            return None if len(idx)==0 else idx[np.argmax(V[idx,1])]
        track = {'seam_c':(0,-0.0635,0.0028),'seam_endL':(0.028,-0.0615,0.003),'seam_endR':(-0.028,-0.0615,0.003),'dimpleL':(0.042,-0.067,0.003),'dimpleR':(-0.042,-0.067,0.003),
                 'upper_lip':(0,-0.0505,0.002),'lower_lip':(0,-0.0692,0.0025),'alaL':(0.0195,-0.0385,0.002),'alaR':(-0.0195,-0.0385,0.002)}
        lmS = dict(lm)
        for n,(x0,z0,t) in track.items():
            i = surf_i(x0,z0,t)
            if i is not None: lmS[n]=[float(V_s[i,0]),float(-V_s[i,1]),float(V_s[i,2])]
        json.dump(lmS, open(LM_OUT.replace('_lm.json','_lmS.json'),'w'), indent=1)
    tris = sum(len(f)-2 for f in faces)
    print("BUILD_OK verts", len(V), "tris(head)", tris)
main()
