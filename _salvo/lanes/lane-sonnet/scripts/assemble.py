import bpy, bmesh, sys, os, json, math, importlib
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import params as P, hairparams as H, common as C
argv = sys.argv[sys.argv.index("--")+1:]
SRC, OUT = argv[0], argv[1]
rng = np.random.default_rng(H.SEED)
bpy.ops.wm.open_mainfile(filepath=SRC)
skin = bpy.data.objects["Skin_HeadBust"]
me = skin.data
n = len(me.vertices)
Vb = np.empty(n*3); me.vertices.foreach_get("co", Vb); Vb = Vb.reshape(-1,3)
V = np.column_stack([Vb[:,0], -Vb[:,1], Vb[:,2]])        # face frame (x,f,z)
polys = [tuple(p.vertices) for p in me.polygons]
T = []
for f in polys: T += [(f[0],f[1],f[2])] if len(f)==3 else [(f[0],f[1],f[2]),(f[0],f[2],f[3])]
T = np.array(T)
N = C.vnormals(V, T); rad=V.copy(); rad[:,2]=0
if (N*rad).sum()<0: N=-N
# ---------- vertex colours on skin: curvature cavity + lips + brows
nb = np.zeros_like(V); cnt = np.zeros(n)
for a,b in ((0,1),(1,2),(2,0)):
    np.add.at(nb, T[:,a], V[T[:,b]]); np.add.at(cnt, T[:,a], 1)
    np.add.at(nb, T[:,b], V[T[:,a]]); np.add.at(cnt, T[:,b], 1)
nb /= np.maximum(cnt,1)[:,None]
curv = ((nb - V)*N).sum(1)            # >0 : valley (neighbours above the vertex)
cav = np.clip(curv/0.0012, 0, 1)
skin_c = np.tile(np.array(H.COL['skin']), (n,1))
skin_c *= (1.0 - 0.45*cav)[:,None]
x,f,z = V[:,0],V[:,1],V[:,2]
lipw = np.exp(-0.5*(((z+0.0625)/0.0095)**2 + (x/0.030)**2))*(f>0.09)
skin_c = skin_c*(1-lipw[:,None]) + np.array(H.COL['lip'])*lipw[:,None]
for sg in (1,-1):
    d = np.full(n,1e9)
    pts=[(sg*0.006,0.1235,0.0165),(sg*0.025,0.1235,0.019),(sg*0.045,0.112,0.0185),(sg*0.062,0.095,0.0135)]
    for a,b in zip(pts[:-1],pts[1:]):
        a=np.array(a); b=np.array(b); ab=b-a; t=np.clip(((V-a)@ab)/(ab@ab),0,1); d=np.minimum(d,np.linalg.norm(V-(a+t[:,None]*ab),axis=1))
    bw = np.exp(-0.5*(d/0.0045)**2)*(f>0.05)*0.9
    skin_c = skin_c*(1-bw[:,None]) + np.array(H.COL['brow'])*bw[:,None]
cheek = np.exp(-0.5*(((np.abs(x)-0.045)/0.02)**2+((z+0.03)/0.02)**2))*(f>0.07)
skin_c *= (1+0.06*cheek)[:,None]*np.array([1.08,0.97,0.95])
skin_c = np.clip(skin_c,0,1)
def set_colors(obj, rgb, name="Col"):
    m = obj.data
    if name in m.color_attributes: m.color_attributes.remove(m.color_attributes[name])
    ca = m.color_attributes.new(name=name, type='FLOAT_COLOR', domain='POINT')
    rgba = np.column_stack([rgb, np.ones(len(rgb))]).astype(np.float32).ravel()
    ca.data.foreach_set("color", rgba)
def material(name, rough=0.6, spec=0.2):
    m = bpy.data.materials.new(name); m.use_nodes=True
    nt = m.node_tree; bs = nt.nodes["Principled BSDF"]
    vc = nt.nodes.new("ShaderNodeVertexColor"); vc.layer_name="Col"
    nt.links.new(vc.outputs["Color"], bs.inputs["Base Color"])
    bs.inputs["Roughness"].default_value=rough
    try: bs.inputs["Specular IOR Level"].default_value=spec
    except Exception: pass
    return m
def assign(obj, mat):
    obj.data.materials.clear(); obj.data.materials.append(mat)
set_colors(skin, skin_c); assign(skin, material("Skin",0.55,0.25))
# ---------- eyes: sclera/iris/pupil by angle from the forward axis (-Y)
for nm in ("Eye_L","Eye_R"):
    o = bpy.data.objects[nm]; m=o.data; k=len(m.vertices)
    co = np.empty(k*3); m.vertices.foreach_get("co",co); co=co.reshape(-1,3)
    c0 = np.array(o.location); r = co - 0  # local coords relative to origin (primitive at origin before location)
    r = co/np.linalg.norm(co,axis=1,keepdims=True)
    ang = np.arccos(np.clip(-r[:,1],-1,1))     # angle from forward (-Y)
    col = np.tile(np.array(H.COL['sclera']),(k,1))
    iris = ang<0.50; pup = ang<0.20
    ring = (ang>0.44)&(ang<0.52)
    ic = np.array(H.COL['iris']); col[iris]=ic*(1.0+0.6*np.clip((ang[iris]-0.2)/0.3,0,1))[:,None]
    col[ring]=ic*0.5; col[pup]=np.array(H.COL['pupil'])
    # veins/shade towards the lid corners
    set_colors(o, np.clip(col,0,1)); assign(o, material("Eye",0.15,0.8))
    # eye gaze: rotate slightly so the eyes look at the camera (front view): zero rotation = straight ahead
# ---------- ears share skin material
for nm in ("Ear_L","Ear_R"):
    o=bpy.data.objects[nm]; m=o.data; k=len(m.vertices)
    set_colors(o, np.tile(np.array(H.COL['skin'])*np.array([1.05,0.92,0.9]),(k,1))); assign(o, bpy.data.materials["Skin"])
def mk(name, Vf, faces, colors, mat, smooth=True):
    Vb2 = np.column_stack([Vf[:,0], -Vf[:,1], Vf[:,2]])
    faces = [tuple(int(i) for i in fc) for fc in faces]
    _t=[(f[0],f[k],f[k+1]) for f in faces for k in range(1,len(f)-1)]; _t=np.array(_t)
    if np.einsum('ij,ij->i',Vb2[_t[:,0]],np.cross(Vb2[_t[:,1]],Vb2[_t[:,2]])).sum()<0: faces=[f[::-1] for f in faces]
    m2 = bpy.data.meshes.new(name+"Mesh"); m2.from_pydata([tuple(v) for v in Vb2], [], [tuple(int(i) for i in fc) for fc in faces]); m2.update()
    ob = bpy.data.objects.new(name, m2); bpy.context.collection.objects.link(ob)
    if smooth:
        for p in m2.polygons: p.use_smooth=True
    set_colors(ob, colors); assign(ob, mat); return ob
# ---------- HAIR cap
hp = H.HAIR
def sstep(e0,e1,v): t=np.clip((v-e0)/(e1-e0),0,1); return t*t*(3-2*t)
zh = 0.080 - 0.010*np.clip(np.abs(x-hp['part_x'])/0.05,0,1)**1.5 - 0.050*sstep(0.050,0.072,np.abs(x))     # hairline height by x (temples recede)
front_mask = sstep(zh-0.004, zh+0.004, z)
side_mask  = sstep(0.012,-0.012, f)*sstep(-0.095,-0.070,z*-1)*0 + sstep(0.012,-0.010,f)*sstep(-0.120,-0.085,z)*(z<0.12)
back_mask  = sstep(0.0,-0.015,f)*sstep(-0.165,-0.120,z)
sidehang = sstep(0.050,0.070,np.abs(x))*sstep(0.060,0.020,f)*sstep(-0.095,-0.060,z)   # sideburn mass around ear front
M = np.clip(np.maximum.reduce([front_mask*(f>-0.02), side_mask, back_mask, sidehang*0.9]),0,1)
M *= (z>-0.17)
M *= sstep(-0.19,-0.12,z)
th = hp['base_th'] + hp['side_mass']*sstep(0.05,0.075,np.abs(x))*sstep(0.02,-0.03,f)*sstep(-0.10,-0.04,z) \
     + hp['back_mass']*sstep(0.005,-0.05,f)*sstep(-0.13,-0.02,z) \
     + hp['crown']*sstep(0.02,0.075,z)*sstep(0.09,0.0,f) + hp['front']*sstep(0.06,0.085,z)*(f>0.03)
wave = 1+0.20*np.sin(95*x+30*z+5*np.sin(33*f))+0.12*np.sin(210*x-40*z+3*f*40)
th = th*wave*M
Vh = V + N*th[:,None]
# drop faces where hair is thin
keep = []
for fc in polys:
    if np.mean(M[list(fc)]) > 0.08: keep.append(fc)
used = sorted(set(i for fc in keep for i in fc)); remap = {o:i for i,o in enumerate(used)}
Vh2 = Vh[used]; F2 = [tuple(remap[i] for i in fc) for fc in keep]
# hair colours: dark with grey streaks
g = np.clip(0.5+0.9*np.sin(240*Vh2[:,0]+50*np.sin(22*Vh2[:,2]+9*Vh2[:,1])),0,1)
g = np.clip((g-0.45)*1.6,0,1)*0.8
hc = np.array(H.COL['hair_dark'])[None,:]*(1-g[:,None]) + np.array(H.COL['hair_grey'])[None,:]*g[:,None]
hair_mat = material("Hair",0.75,0.15)
cap = mk("Hair_Cap", Vh2, F2, hc, hair_mat)
# ---------- HAIR locks: wavy flat ribbons that follow the head surface
from scipy.spatial import cKDTree
tree = cKDTree(V)
def ribbon(p0, flow, L, width, thick, nseg=12, wl=0.05, wa=0.010, ph=0.0):
    pts=[np.array(p0,float)]; d=np.array(flow,float); d/=np.linalg.norm(d)
    p=pts[0].copy(); step=L/nseg
    for i in range(nseg):
        _,k = tree.query(p); nn = N[k]
        side = np.cross(d, nn); side/= (np.linalg.norm(side)+1e-9)
        dd = d + side*wa*18*np.cos(2*np.pi*(i*step)/wl+ph)/ (1.0) *0.5
        dd[2] -= 0.25                      # gravity
        dd/=np.linalg.norm(dd); p = p + dd*step
        # keep outside the skull
        _,k = tree.query(p); gap = np.dot(p-V[k], N[k])
        if gap < 0.007: p = p + N[k]*(0.007-gap)
        pts.append(p.copy())
    pts=np.array(pts); verts=[]; faces=[]
    for i,p in enumerate(pts):
        t = pts[min(i+1,len(pts)-1)]-pts[max(i-1,0)]; t/=np.linalg.norm(t)+1e-9
        _,k = tree.query(p); nn=N[k]; a=np.cross(t,nn); a/=np.linalg.norm(a)+1e-9
        wi = width*(1.0-0.55*(i/nseg)**2); ti = thick
        for sa,sb in ((1,1),(1,-1),(-1,-1),(-1,1)): verts.append(p + a*sa*wi/2 + nn*sb*ti/2)
    for i in range(nseg):
        for s in range(4):
            s2=(s+1)%4; faces.append((i*4+s,i*4+s2,(i+1)*4+s2,(i+1)*4+s))
    return np.array(verts), faces
allV=[]; allF=[]; allC=[]; off=0
cand = np.where((M>0.45)&(z<0.035)&(z>-0.075)&((np.abs(x)>0.055)|(f<-0.01)))[0]
back = np.where((M>0.45)&(z<-0.04)&(f<-0.03)&(z>-0.13))[0]
for li in range(hp['n_locks']):
    i = rng.choice(back) if li%3==0 else rng.choice(cand)
    s0 = Vh[i]; sgn = 1 if x[i]>=0 else -1
    flow = np.array([sgn*0.20, -0.15 if f[i]>-0.03 else 0.0, -1.0])
    L = min(rng.uniform(0.06,0.12), s0[2]+0.165)
    if L<0.03: continue
    vv,ff = ribbon(s0, flow, L, rng.uniform(0.012,0.022), 0.0055, ph=rng.uniform(0,6.28), wl=rng.uniform(0.035,0.07))
    gg = rng.random()<hp['grey_frac']
    col = np.array(H.COL['hair_grey'] if gg else H.COL['hair_dark'])*rng.uniform(0.8,1.2)
    allV.append(vv); allF += [tuple(np.array(fc)+off) for fc in ff]; allC.append(np.tile(np.clip(col,0,1),(len(vv),1))); off+=len(vv)
locks = mk("Hair_Locks", np.vstack(allV), allF, np.vstack(allC), hair_mat, smooth=False)
# ---------- SHIRT
sh = H.SHIRT
zs = np.linspace(sh['z_top'], sh['z_bot'], 44); NA=128
phi = np.linspace(0,2*np.pi,NA,endpoint=False); s_, c_ = np.sin(phi), np.cos(phi)
verts=[]; 
for zz in zs:
    Fz=C.interp(P.SECT,zz,1)+sh['th']; Bz=C.interp(P.SECT,zz,2)+sh['th']; Wz=C.interp(P.SECT,zz,3)+sh['th']; nz=C.interp(P.SECT,zz,4)
    p=2.0/nz
    # loosen the shirt at the chest
    Fz += 0.006*sstep(-0.20,-0.30,zz)
    xx=Wz*np.sign(s_)*np.abs(s_)**p; ff_=np.where(c_>=0,Fz*np.abs(c_)**p,-Bz*np.abs(c_)**p)
    for j in range(NA): verts.append((xx[j],ff_[j],zz))
verts=np.array(verts); faces=[]
for i in range(len(zs)-1):
    for j in range(NA):
        j2=(j+1)%NA; faces.append((i*NA+j,i*NA+j2,(i+1)*NA+j2,(i+1)*NA+j))
# V-opening cull
vw = lambda zz: sh['v_top_w']*np.clip((zz-sh['v_bot_z'])/(sh['z_top']-sh['v_bot_z']),0,1)**0.9
keepf=[]
for fc in faces:
    cx=np.mean([verts[i][0] for i in fc]); cf=np.mean([verts[i][1] for i in fc]); cz=np.mean([verts[i][2] for i in fc])
    if cf>0.0 and abs(cx) < vw(cz)+0.002 and cz>sh['v_bot_z']-0.006: continue
    keepf.append(fc)
scol = np.tile(np.array(H.COL['shirt']),(len(verts),1))*(1-0.06*np.abs(np.sin(26*verts[:,2]+9*verts[:,0]))[:,None])
shirt = mk("Shirt_Body", verts, keepf, scol, material("Shirt",0.85,0.1))
# collar flaps: two triangular-quad wings + back collar band
tipx,tipf,tipz = sh['collar_tip']
col_verts=[]; col_faces=[]
def add_quad(a,b,c,d):
    o=len(col_verts); col_verts.extend([a,b,c,d]); col_faces.append((o,o+1,o+2,o+3))
for sg in (1,-1):
    neck_f = C.interp(P.SECT,-0.150,1)+0.016
    A=(sg*0.030,neck_f,-0.128); B=(sg*0.060,neck_f-0.040,-0.128); Cc=(sg*tipx,tipf,tipz); D=(sg*0.040,neck_f+0.002,-0.300+0.04)
    E=(sg*0.056,0.030,-0.150)
    # flap lying on the chest, starting at the neck line down to the tip
    add_quad(A,(sg*0.062,0.036,-0.150),(sg*tipx,tipf,tipz),(sg*0.034,neck_f-0.004,-0.265))
    # side/back collar stand
    add_quad((sg*0.062,0.036,-0.150),(sg*0.062,-0.030,-0.140),(sg*0.060,-0.030,-0.175),(sg*tipx,tipf,tipz))
# back band
for j in range(0,NA):
    pass
cv=np.array(col_verts)
collar = mk("Shirt_Collar", cv, col_faces, np.tile(np.array(H.COL['shirt']),(len(cv),1)), bpy.data.materials["Shirt"], smooth=False)
mod = collar.modifiers.new("Solid","SOLIDIFY"); mod.thickness=0.003
bpy.context.view_layer.objects.active = collar
bpy.ops.object.modifier_apply(modifier="Solid")
bpy.ops.wm.save_as_mainfile(filepath=OUT)
print("ASSEMBLE_OK", {o.name:len(o.data.vertices) for o in bpy.data.objects if o.type=='MESH'})
