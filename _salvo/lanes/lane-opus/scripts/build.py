# Parametric de-novo head-and-shoulders builder (lane-opus). Blender 4.5 headless.
# usage: Blender -b --factory-startup --python build.py -- LANE PARAMS TAG [render|norender]
import bpy, bmesh, json, sys, os, math, time
import numpy as np
from mathutils import Matrix, Vector
argv = sys.argv[sys.argv.index('--')+1:]
LANE, PARAMS, TAG = argv[0], argv[1], argv[2]
DO_RENDER = (len(argv) < 4) or argv[3] != 'norender'
P = json.load(open(PARAMS))
ANN = json.load(open(os.path.join(LANE, 'data/fit_annotations.json')))
t0 = time.time()
def log(*a): print('[build]', round(time.time()-t0, 1), *a, flush=True)
def knots(k, x):
    k = np.array(k, float); k = k[np.argsort(k[:, 0])]; return np.interp(x, k[:, 0], k[:, 1])
def sstep(a, b, x):
    t = np.clip((x-a)/(b-a), 0, 1); return t*t*(3-2*t)

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene

# ---------------- sagittal profile from traced photo outline ----------------
def resample(poly, step):
    d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(poly, axis=0), axis=1))]
    s = np.arange(0, d[-1], step)
    return np.stack([np.interp(s, d, poly[:, 0]), np.interp(s, d, poly[:, 1])], 1)
def gsmooth(poly, sig):
    n = len(poly); r = int(3*sig)+1; k = np.exp(-0.5*(np.arange(-r, r+1)/sig)**2); k /= k.sum()
    pad = np.vstack([np.repeat(poly[:1], r, 0), poly, np.repeat(poly[-1:], r, 0)])
    return np.stack([np.convolve(pad[:, i], k, 'valid') for i in range(2)], 1)

def profile():
    pr = P['profile']; src = ANN[pr['src']]
    segs = {s['part']: s['pixels'] for s in src['contours'][0]['segments']}
    pins = {p['landmark']: p['pixel'] for p in src['pins']}
    pts = []
    for o in pr['order']:
        pts.extend([pins[o[1:]]] if o.startswith('@') else segs[o])
    pts = np.array(pts, float)
    s = pr['s']; pxN, pyN = pins['nasion']; yN, zN = pr['nasion_model']
    r = math.radians(pr.get('rot_deg', 0)); c, sn = math.cos(r), math.sin(r)
    def tm(px, py):
        y = -(px-pxN)/s; z = (pyN-py)/s
        return np.stack([c*y-sn*z+yN, sn*y+c*z+zN], -1)
    poly = tm(pts[:, 0], pts[:, 1])
    for e in pr.get('edits', []):          # local sculpt edits on the profile curve: shift points near z
        w = np.exp(-((poly[:, 1]-e['z'])/e['rz'])**2)
        poly[:, 0] += e['dy']*w
    poly = np.vstack([poly, poly[-1]+np.array(pr['underchin'])])
    poly = gsmooth(resample(poly, 0.0005), pr.get('smooth', 3.0))
    pm = {k: tm(*v).tolist() for k, v in pins.items()}
    for e in pr.get('edits', []):
        for k in pm:
            pm[k][0] += e['dy']*math.exp(-((pm[k][1]-e['z'])/e['rz'])**2)
    return poly, pm

def face_poly(poly, pm):
    f = poly.copy()
    z0 = pm['nasion'][1] - P['nose']['top_below_nasion']; z1 = pm['subnasale'][1]
    i0 = np.argmin(np.abs(f[:, 1]-z0) + 10*(f[:, 1] < z1-0.02)); i1 = np.argmin(np.linalg.norm(f-np.array(pm['subnasale']), axis=1))
    i0, i1 = min(i0, i1), max(i0, i1)
    t = np.linspace(0, 1, i1-i0+1)[:, None]
    f[i0:i1+1] = f[i0]*(1-t)+f[i1]*t
    f[i0:i1+1, 0] += P['nose']['base_setback']*np.sin(np.pi*t[:, 0])
    return f

def raycast(poly, C2, nang=2880):
    al = np.linspace(-np.pi, np.pi, nang, endpoint=False)
    A0 = poly[:-1]; E = poly[1:]-A0; rhs = A0-C2
    R = np.full(nang, np.nan); S = np.full(nang, np.nan)
    for i, a in enumerate(al):
        ux, uz = -math.cos(a), math.sin(a)
        det = -ux*E[:, 1] + uz*E[:, 0]
        with np.errstate(all='ignore'):
            t = (-rhs[:, 0]*E[:, 1] + E[:, 0]*rhs[:, 1])/det
            s = (ux*rhs[:, 1] - uz*rhs[:, 0])/det
        ok = (s >= 0) & (s <= 1) & (t > 0) & np.isfinite(t)
        if ok.any():
            j = np.argmax(np.where(ok, t, -1)); R[i] = t[j]; S[i] = j+s[j]
    return al, R, S

POLY, PM = profile()
FPOLY = face_poly(POLY, PM)
C = np.array(P['C'], float); C2 = C[1:]
AL, RF, SF = raycast(POLY, C2)
_, RFACE, _ = raycast(FPOLY, C2)
NSEG = len(POLY)-1
WT = np.where(np.isnan(SF), 0, sstep(0, P['profile']['ramp_top']/0.0005, np.nan_to_num(SF)) *
              (1-sstep(NSEG-P['profile']['ramp_bot']/0.0005, NSEG, np.nan_to_num(SF))))
ZHIT = C[2] + np.nan_to_num(RF)*np.sin(AL)
log('profile pts', len(POLY), 'hits', int(np.isfinite(RF).sum()))

# ---------------- head (radial field on a front-warped icosphere) ----------------
def env_R(d):
    e = P['env']
    ay = np.where(d[:, 1] < 0, e['ayF'], e['ayB']); az = np.where(d[:, 2] > 0, e['azT'], e['azB'])
    return 1/np.sqrt((d[:, 0]/e['ax'])**2+(d[:, 1]/ay)**2+(d[:, 2]/az)**2)

def head_dirs():
    bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=P['subdiv'], radius=1.0)
    me = bpy.data.meshes.new('Head'); bm.to_mesh(me); bm.free()
    n = len(me.vertices); d = np.empty(n*3); me.vertices.foreach_get('co', d); d = d.reshape(-1, 3)
    d /= np.linalg.norm(d, axis=1, keepdims=True)
    f = np.array(P['warp_axis'], float); f /= np.linalg.norm(f)
    cth = np.clip(d@f, -1, 1); th = np.arccos(cth)
    e = d - cth[:, None]*f; en = np.linalg.norm(e, axis=1, keepdims=True); e = np.where(en > 1e-9, e/np.maximum(en, 1e-12), 0)
    th2 = 2*np.arctan(P['warp_k']*np.tan(np.clip(th/2, 0, np.pi/2-1e-7)))
    d2 = np.cos(th2)[:, None]*f + np.sin(th2)[:, None]*e
    return me, d2/np.linalg.norm(d2, axis=1, keepdims=True)

def tab(arr, a):
    return np.interp(a, AL, np.nan_to_num(arr), period=2*np.pi)

def radial_head(d):
    al = np.arctan2(d[:, 2], -d[:, 1]); be = np.arcsin(np.clip(d[:, 0], -1, 1))
    Re = env_R(d)
    d0 = np.stack([np.zeros_like(al), -np.cos(al), np.sin(al)], 1); Re0 = env_R(d0)
    wt = tab(WT, al); zh = tab(ZHIT, al)
    Rf = tab(RF, al); Rfa = tab(RFACE, al)
    W = (Rfa-Re0)*wt; N = np.clip(Rf-Rfa, 0, None)*wt
    ww = knots(P['ww'], zh); nw = knots(P['nose']['nw'], zh); npow = P['nose'].get('pow', 2.0)
    R = Re + W*np.exp(-(be/ww)**2) + N*np.exp(-np.abs(be/nw)**npow)
    return C + R[:, None]*d

def apply_kx(V):
    a, b = P['kx']['a'], P['kx']['b']
    ax = np.abs(V[:, 0]); t = np.clip((ax-a)/(b-a), 0, 1)
    I = np.where(ax < a, 0, np.where(ax > b, ax-(a+b)/2, (b-a)*(t**3-t**4/2)))
    k = np.where(V[:, 0] < 0, knots(P['kx']['R'], V[:, 2]), knots(P['kx']['L'], V[:, 2]))
    V[:, 0] = np.sign(V[:, 0])*(ax-(1-k)*I)

def grabs(V, G):
    for g in G:
        cs = [(np.array(g['c'], float), np.array(g['d'], float))]
        if g.get('mirror'):
            c2 = cs[0][0]*[-1, 1, 1]; d2 = cs[0][1]*[-1, 1, 1]; cs.append((c2, d2))
        r = np.array(g['r'], float)
        for c, dv in cs:
            q = (((V-c)/r)**2).sum(1)
            w = np.exp(-q) if g.get('fall', 'gauss') == 'gauss' else np.exp(-q*q)
            if g.get('front_only'): w = w*(V[:, 1] < g.get('ycut', -0.03))
            V += w[:, None]*dv

def eye_fields(V, ex):
    E = P['eye']; r = E['r']
    for side, nm in ((-1, 'R'), (1, 'L')):
        a = ex['eye'+nm] if ('eye'+nm) in ex else ex['eye']
        cx = side*E['x']; cz = E['z']; cy = E['y_center']
        dx = V[:, 0]-cx; dz = V[:, 2]-cz
        front = V[:, 1] < cy
        q = (dx/E['sock_rx'])**2+(dz/E['sock_rz'])**2
        Em = np.exp(-q**2)*front
        ycarve = V[:, 1]+E['sock_depth']*Em
        rho2 = dx*dx+dz*dz; inside = rho2 < r*r
        yball = np.where(inside, cy-np.sqrt(np.clip(r*r-rho2, 0, None)), np.inf)
        ylid = yball - E['lid_t']*(1+E.get('lid_thick_up', 0)*np.clip(dz/0.006, 0, 1))
        ynew = np.minimum(ycarve, ylid)
        u = dx*side/a['w']
        base = np.clip(1-u*u, 0, None)**a.get('pow', 0.7)
        sk = a.get('skew', 0.0)*u
        zu = a['up']*base*(1+0.25*sk) + a['tilt']*u + a['dz']
        zl = -a['dn']*base*(1-0.25*sk) + a['tilt']*u + a['dz']
        soft = 0.0006
        Am = sstep(-soft, soft, zu-dz)*sstep(-soft, soft, dz-zl)*(np.abs(u) < 1.02)*inside
        ybf = np.where(inside, yball, 0.0)
        ynew = np.where(Am > 0, ynew*(1-Am) + (ybf+0.003)*Am, ynew)
        sel = (front & (Em > 1e-4)) | (Am > 0)
        V[:, 1] = np.where(sel, np.where(np.isfinite(ynew), ynew, V[:, 1]), V[:, 1])

def seg_dist(Pxy, poly):
    best = np.full(len(Pxy), np.inf); sgn = np.zeros(len(Pxy))
    for i in range(len(poly)-1):
        a = np.array(poly[i]); b = np.array(poly[i+1]); e = b-a
        t = np.clip(((Pxy-a)@e)/(e@e), 0, 1); q = a+t[:, None]*e; dd = np.linalg.norm(Pxy-q, axis=1)
        cr = e[0]*(Pxy[:, 1]-a[1]) - e[1]*(Pxy[:, 0]-a[0])
        m = dd < best; best = np.where(m, dd, best); sgn = np.where(m, np.sign(cr), sgn)
    return best, sgn

def mouth_fields(V, ex):
    M = ex['mouth']; xR, zR = M['corner_r']; xL, zL = M['corner_l']; z0 = M['stomion_z']; x0 = M.get('stomion_x', 0.0)
    a, b, c = np.linalg.solve(np.array([[xR*xR, xR, 1], [x0*x0, x0, 1], [xL*xL, xL, 1]]), [zR, z0, zL])
    x = V[:, 0]; zs = a*x*x+b*x+c; dz = V[:, 2]-zs
    t = np.where(x < x0, (x-x0)/(xR-x0), (x-x0)/(xL-x0))
    front = (V[:, 1] < -0.035)
    tp = 1-sstep(0.9, 1.08, t)
    V[:, 1] += front*tp*M['groove']*np.exp(-(dz/M['groove_w'])**2)
    tp2 = 1-sstep(0.55, 1.0, t)
    hu = M['h_up']; hl = M['h_lo']
    up = np.exp(-((dz-0.5*hu)/(0.55*hu))**2); lo = np.exp(-((dz+0.5*hl)/(0.55*hl))**2)
    V[:, 1] -= front*tp2*(M['lip_up']*up + M['lip_lo']*lo)
    # chin/mentolabial sulcus below lower lip
    if 'sulcus' in M:
        s = M['sulcus']; V[:, 1] += front*(1-sstep(0.4, 0.9, t))*s['d']*np.exp(-((dz+s['h'])/s['w'])**2)
    for (cx, cz) in ((xR, zR), (xL, zL)):
        q = ((x-cx)/M['pocket_r'])**2+((V[:, 2]-cz)/(M['pocket_r']*0.8))**2
        V[:, 1] += front*M['pocket']*np.exp(-q)
    return dict(a=a, b=b, c=c)

def folds(V, ex):
    for F in ex.get('folds', []):
        for side in ((-1, 1) if F.get('mirror', True) else (1,)):
            poly = [[side*p[0], p[1]] for p in F['poly']]
            amp = F.get('amp_'+('R' if side < 0 else 'L'), 1.0)
            d, sg = seg_dist(V[:, [0, 2]], poly)
            lateral = (sg*side*F.get('lat_sign', 1.0)) > 0
            front = V[:, 1] < -0.03
            V[:, 1] += front*amp*F['crease']*np.exp(-(d/F['w'])**2)
            V[:, 1] -= front*amp*lateral*F['bulge']*np.exp(-((d-F['w2'])/F['w2'])**2)

def build_head_coords(d, ex):
    V = radial_head(d)
    apply_kx(V)
    grabs(V, P.get('grabs', []))
    eye_fields(V, ex)
    mi = mouth_fields(V, ex)
    folds(V, ex)
    grabs(V, ex.get('grabs', []))
    return V, mi

me, D = head_dirs()
EXN = P['expr']['neutral']; EXS = dict(P['expr']['neutral']); EXS.update(P['expr']['smile'])
Vn, _ = build_head_coords(D, EXN)
Vs, MI = build_head_coords(D, EXS)
me.vertices.foreach_set('co', Vn.ravel())
me.polygons.foreach_set('use_smooth', [True]*len(me.polygons))
head = bpy.data.objects.new('Head', me); scene.collection.objects.link(head)
head.shape_key_add(name='Basis', from_mix=False)
sk = head.shape_key_add(name='smile', from_mix=False)
sk.data.foreach_set('co', Vs.ravel()); sk.value = P.get('smile_value', 1.0)
log('head verts', len(Vn), 'tris', 2*len(Vn)-4)

# ---------------- other parts ----------------
def grid_obj(name, X, cap_bottom=False, cap_top=False):
    nr, na, _ = X.shape; verts = X.reshape(-1, 3).tolist(); faces = []
    for i in range(nr-1):
        for j in range(na):
            a = i*na+j; b = i*na+(j+1) % na; faces.append((a, b, b+na, a+na))
    if cap_top: faces.append(tuple(range((nr-1)*na, nr*na)))
    if cap_bottom: faces.append(tuple(reversed(range(na))))
    m = bpy.data.meshes.new(name); m.from_pydata(verts, [], faces); m.update()
    m.polygons.foreach_set('use_smooth', [True]*len(m.polygons))
    o = bpy.data.objects.new(name, m); scene.collection.objects.link(o); return o

def tube(name, spec, na=64):
    zs = np.linspace(spec['z0'], spec['z1'], spec['nr'])
    th = np.linspace(0, 2*np.pi, na, endpoint=False)
    X = np.zeros((len(zs), na, 3))
    for i, z in enumerate(zs):
        hw = knots(spec['hw'], z); hd = knots(spec['hd'], z); yc = knots(spec['yc'], z); n = knots(spec['n'], z)
        c = np.cos(th); s = np.sin(th)
        X[i, :, 0] = hw*np.sign(c)*np.abs(c)**(2/n)
        X[i, :, 1] = yc + hd*np.sign(s)*np.abs(s)**(2/n)
        X[i, :, 2] = z
        if 'front_dz' in spec:   # lower the front (V-neck/collar), raise back
            X[i, :, 2] += spec['front_dz']*(-s.clip(max=0))
    return grid_obj(name, X)

neck = tube('Neck', P['neck']); torso = tube('Torso', P['torso'], 96)
if 'torso_grabs' in P:
    v = np.empty(len(torso.data.vertices)*3); torso.data.vertices.foreach_get('co', v); v = v.reshape(-1, 3)
    grabs(v, P['torso_grabs']); torso.data.vertices.foreach_set('co', v.ravel()); torso.data.update()

def uv_sphere(name, r, loc, seg=32, rings=16):
    bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=seg, v_segments=rings, radius=r)
    m = bpy.data.meshes.new(name); bm.to_mesh(m); bm.free()
    m.polygons.foreach_set('use_smooth', [True]*len(m.polygons))
    o = bpy.data.objects.new(name, m); scene.collection.objects.link(o); o.location = loc; return o

E = P['eye']; eyes = []
for side, nm in ((-1, 'R'), (1, 'L')):
    eb = uv_sphere('Eye_'+nm, E['r'], (side*E['x'], E['y_center'], E['z']), 40, 20)
    co = uv_sphere('Cornea_'+nm, E['cornea_r'], (side*E['x'], E['y_center']-(E['r']-E['cornea_r'])-E['cornea_bulge'], E['z']), 32, 16)
    eyes += [eb, co]

ER = P['ear']; ears = []
Vs_head = Vs
for side, nm in ((-1, 'R'), (1, 'L')):
    sel = (np.abs(Vs_head[:, 1]-ER['y']) < 0.01) & (np.abs(Vs_head[:, 2]-ER['z']) < 0.01) & (Vs_head[:, 0]*side > 0)
    xs = np.abs(Vs_head[sel, 0]).max() if sel.any() else 0.075
    o = uv_sphere('Ear_'+nm, 1.0, (0, 0, 0), 32, 24)
    v = np.empty(len(o.data.vertices)*3); o.data.vertices.foreach_get('co', v); v = v.reshape(-1, 3)
    # ellipsoid: x thickness, y width, z height; cup the outer face
    v[:, 0] *= ER['t']; v[:, 1] *= ER['w']*(1-0.25*np.clip(-v[:, 2], 0, 1)); v[:, 2] *= ER['h']
    rr = np.sqrt((v[:, 1]/ER['w'])**2+(v[:, 2]/ER['h'])**2)
    v[:, 0] -= np.where(v[:, 0] > 0, ER['cup']*np.exp(-(rr/0.6)**4), 0)
    v[:, 0] = v[:, 0]*side
    tilt = math.radians(ER['tilt']); flare = math.radians(ER['flare'])
    Rt = np.array(Matrix.Rotation(tilt, 3, 'X')); Rf = np.array(Matrix.Rotation(-side*flare, 3, 'Z'))
    v = v@Rt.T@Rf.T
    v += np.array([side*(xs+ER['gap']), ER['y'], ER['z']])
    o.data.vertices.foreach_set('co', v.ravel()); o.data.update(); ears.append(o)

clay = bpy.data.materials.new('Clay'); clay.diffuse_color = (0.75, 0.72, 0.68, 1)
for o in scene.collection.objects: o.data.materials.append(clay)

# ---------------- landmarks (smile state) ----------------
def surf_pt(x, z, V=Vs):
    m = (V[:, 1] < -0.02)
    dd = (V[:, 0]-x)**2+(V[:, 2]-z)**2; dd = np.where(m, dd, np.inf)
    idx = np.argsort(dd)[:6]; return V[idx].mean(0)
LM = {}
for nm, side in (('eye_right', -1), ('eye_left', 1)):
    LM[nm] = [side*E['x'], E['y_center']-E['r']-E['cornea_bulge'], E['z']]
for k in ('glabella', 'nasion', 'nose_tip', 'subnasale', 'chin_groove', 'chin', 'menton'):
    y, z = PM[k]
    # surface point on midline nearest to the profile point
    m = np.abs(Vs[:, 0]) < 0.002
    i = np.argmin(np.where(m, (Vs[:, 1]-y)**2+(Vs[:, 2]-z)**2, np.inf)); LM[k] = Vs[i].tolist()
Ms = EXS['mouth']
LM['mouth_corner_right'] = surf_pt(*Ms['corner_r']).tolist(); LM['mouth_corner_left'] = surf_pt(*Ms['corner_l']).tolist()
LM['stomion_upper'] = surf_pt(Ms.get('stomion_x', 0.0), Ms['stomion_z']).tolist()
ev = np.array([v.co[:] for v in ears[1].data.vertices]); LM['ear_outer_left'] = ev[np.argmax(ev[:, 0])].tolist()
ev = np.array([v.co[:] for v in ears[0].data.vertices]); LM['ear_outer_right'] = ev[np.argmin(ev[:, 0])].tolist()

# ---------------- camera fit (landmark reprojection) ----------------
from scipy.optimize import least_squares
def cam_basis(yaw, elev, roll):
    y, e, r = map(math.radians, (yaw, elev, roll))
    o = np.array([math.sin(y)*math.cos(e), -math.cos(y)*math.cos(e), math.sin(e)]); f = -o
    right = np.cross(f, [0, 0, 1]); right /= np.linalg.norm(right); up = np.cross(right, f)
    cr, sr = math.cos(r), math.sin(r)
    return f, cr*right+sr*up, -sr*right+cr*up
def project(prm, pts, fpx, cxy, T0):
    yaw, elev, roll, D, a, b = prm
    f, right, up = cam_basis(yaw, elev, roll)
    T = T0 + a*right + b*up; Pc = T - D*f
    v = pts-Pc; xc = v@right; yc = v@up; zc = v@f
    return np.stack([cxy[0]+fpx*xc/zc, cxy[1]-fpx*yc/zc], 1), Pc, (f, right, up)

CAMS = {}
for vn, V in P['views'].items():
    W, H = ANN[vn]['size']; pins = {p['landmark']: p['pixel'] for p in ANN[vn]['pins']}
    names = [k for k in V['pins'] if k in pins and k in LM]
    w = np.array([V['pins'][k] for k in names]); obs = np.array([pins[k] for k in names], float)
    pts = np.array([LM[k] for k in names]); T0 = np.array(V.get('target', [0, -0.05, -0.03]))
    fpx = V['fpx']; cxy = (W/2, H/2)
    init = V['init']; x0 = np.array([init['yaw'], init['elev'], init['roll'], init.get('D', 2.0), 0, 0], float)
    free = [i for i, k in enumerate(['yaw', 'elev', 'roll', 'D', 'a', 'b']) if k in V['fit']]
    def res(xf):
        x = x0.copy(); x[free] = xf
        uv, _, _ = project(x, pts, fpx, cxy, T0)
        r = ((uv-obs)*np.sqrt(w)[:, None]).ravel()
        prior = [(x[0]-init['yaw'])/V.get('yaw_sigma', 10)*3, (x[1]-init['elev'])/V.get('elev_sigma', 10)*3]
        return np.r_[r, prior]
    # coarse init of D from scale
    sol = least_squares(res, x0[free], loss='soft_l1', f_scale=5.0)
    x = x0.copy(); x[free] = sol.x
    uv, Pc, basis = project(x, pts, fpx, cxy, T0)
    err = np.linalg.norm(uv-obs, axis=1)
    CAMS[vn] = dict(params=dict(zip(['yaw', 'elev', 'roll', 'D', 'a', 'b'], x.tolist())), fpx=fpx, size=[W, H],
                    pos=Pc.tolist(), pins={k: dict(obs=obs[i].tolist(), model=uv[i].tolist(), err=float(err[i]), w=float(w[i])) for i, k in enumerate(names)},
                    rms_w=float(np.sqrt((w*err**2).sum()/w.sum())))
    # project all landmarks for drawing
    allk = list(LM.keys()); uva, _, _ = project(x, np.array([LM[k] for k in allk]), fpx, cxy, T0)
    CAMS[vn]['all_model'] = {k: uva[i].tolist() for i, k in enumerate(allk)}
    CAMS[vn]['_basis'] = [b_.tolist() for b_ in basis]
    log(vn, 'cam', {k: round(v, 2) for k, v in CAMS[vn]['params'].items()}, 'rms_w', round(CAMS[vn]['rms_w'], 2))

# ---------------- render ----------------
from bpy_extras.object_utils import world_to_camera_view
scene.render.engine = 'BLENDER_WORKBENCH'
sh = scene.display.shading
sh.light = 'STUDIO'; sh.color_type = 'SINGLE'; sh.single_color = (0.78, 0.74, 0.70)
sh.show_cavity = True; sh.cavity_type = 'BOTH'; sh.cavity_ridge_factor = 1.0; sh.cavity_valley_factor = 1.0
sh.show_specular_highlight = False
scene.render.film_transparent = True
scene.render.image_settings.file_format = 'PNG'; scene.render.image_settings.color_mode = 'RGBA'
camd = bpy.data.cameras.new('Cam'); camo = bpy.data.objects.new('Cam', camd); scene.collection.objects.link(camo); scene.camera = camo
camd.sensor_fit = 'HORIZONTAL'; camd.sensor_width = 36; camd.clip_start = 0.05; camd.clip_end = 100
os.makedirs(os.path.join(LANE, 'renders'), exist_ok=True)
def set_cam(vn, crop, scale):
    c = CAMS[vn]; f, right, up = [np.array(b_) for b_ in c['_basis']]
    M = Matrix(((right[0], up[0], -f[0], c['pos'][0]), (right[1], up[1], -f[1], c['pos'][1]), (right[2], up[2], -f[2], c['pos'][2]), (0, 0, 0, 1)))
    camo.matrix_world = M
    x0, y0, x1, y1 = crop; cw, ch = x1-x0, y1-y0
    rx, ry = int(round(cw*scale)), int(round(ch*scale)); scene.render.resolution_x = rx; scene.render.resolution_y = ry
    scene.render.resolution_percentage = 100
    camd.lens = c['fpx']*36/cw
    W, H = c['size']; ppx = (W/2-x0)*scale; ppy = (H/2-y0)*scale; md = rx  # shift is in units of the sensor-fit (horizontal) dimension
    camd.shift_x = (rx/2-ppx)/md; camd.shift_y = (ppy-ry/2)/md
    return rx, ry
for vn, V in P['views'].items():
    rx, ry = set_cam(vn, V['crop'], V['scale'])
    bpy.context.view_layer.update()
    # projection consistency check (crop render px)
    k = 'nose_tip'; p = world_to_camera_view(scene, camo, Vector(LM[k]))
    bl = ((p.x*rx), ((1-p.y)*ry)); mine = ((CAMS[vn]['all_model'][k][0]-V['crop'][0])*V['scale'], (CAMS[vn]['all_model'][k][1]-V['crop'][1])*V['scale'])
    CAMS[vn]['proj_check_px'] = float(np.hypot(bl[0]-mine[0], bl[1]-mine[1]))
    CAMS[vn]['crop'] = V['crop']; CAMS[vn]['scale'] = V['scale']; CAMS[vn]['lens_mm'] = camd.lens
    CAMS[vn]['shift'] = [camd.shift_x, camd.shift_y]; CAMS[vn]['rot_euler_deg'] = [math.degrees(a) for a in camo.matrix_world.to_euler()]
    if DO_RENDER:
        scene.render.filepath = os.path.join(LANE, 'renders', f'{TAG}_{vn}.png')
        bpy.ops.render.render(write_still=True)
    log('render', vn, rx, ry, 'projcheck', round(CAMS[vn]['proj_check_px'], 2))
for vn in CAMS: CAMS[vn].pop('_basis', None)
WID = {}
for zq in np.arange(0.08, -0.131, -0.01):
    m = np.abs(Vs[:, 2]-zq) < 0.0025
    if m.any(): WID[round(float(zq), 3)] = [round(float(Vs[m, 0].min()), 4), round(float(Vs[m, 0].max()), 4), round(float(Vs[m, 1].min()), 4)]
json.dump(dict(tag=TAG, widths=WID, cams=CAMS, landmarks=LM, profile_pins_model=PM, mouth=MI,
               tris=sum(sum(len(p.vertices)-2 for p in o.data.polygons) for o in scene.collection.objects if o.type == 'MESH')),
          open(os.path.join(LANE, 'data', f'cams_{TAG}.json'), 'w'), indent=1)
camo.name = 'FitCam_last'
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(LANE, 'work', f'{TAG}.blend'))
log('done')
