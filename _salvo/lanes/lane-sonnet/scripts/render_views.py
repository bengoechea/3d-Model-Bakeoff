import bpy, sys, os, json, math, mathutils
argv = sys.argv[sys.argv.index("--")+1:]
BLEND, CAMS, OUTDIR, TAG = argv[0], argv[1], argv[2], argv[3]
MODE = argv[4] if len(argv)>4 else "clay"
VIEWS = argv[5].split(",") if len(argv)>5 else None
if BLEND.endswith(".glb"):
    bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=BLEND)
else:
    bpy.ops.wm.open_mainfile(filepath=BLEND)
cams = json.load(open(CAMS))
SMILE_OVERRIDE = float(os.environ['SMILE']) if 'SMILE' in os.environ else None
sc = bpy.context.scene
sc.render.engine = 'BLENDER_WORKBENCH'
sc.render.film_transparent = True
sc.render.image_settings.file_format='PNG'; sc.render.image_settings.color_mode='RGBA'
sh = sc.display.shading
sh.light='STUDIO'; sh.studio_light='rim.sl' if False else 'studio.sl'
sh.show_cavity=True; sh.cavity_type='BOTH'; sh.cavity_ridge_factor=0.6; sh.cavity_valley_factor=0.8
sh.show_shadows=True; sh.shadow_intensity=0.35
if MODE=="clay":
    sh.color_type='SINGLE'; sh.single_color=(0.74,0.72,0.70)
else:
    sh.color_type='VERTEX'
sc.display.render_aa='8'
for _n in os.environ.get('HIDE','').split(','):
    if _n in bpy.data.objects: bpy.data.objects[_n].hide_render=True
cam_d = bpy.data.cameras.new("cam"); cam_o = bpy.data.objects.new("cam", cam_d); sc.collection.objects.link(cam_o); sc.camera = cam_o
cam_d.type='ORTHO'; cam_d.sensor_fit='HORIZONTAL'; cam_d.clip_start=0.01; cam_d.clip_end=10
for name, c in cams.items():
    if VIEWS and name not in VIEWS: continue
    for ob in bpy.data.objects:
        if ob.type=='MESH' and ob.data.shape_keys:
            kb=ob.data.shape_keys.key_blocks
            if 'smile' in kb: kb['smile'].value = float(c.get('expr',0.0)) if SMILE_OVERRIDE is None else SMILE_OVERRIDE
            if 'jaw_open' in kb: kb['jaw_open'].value = float(c.get('jaw',0.0))
    yaw,pitch,roll = [math.radians(v) for v in c['ypr']]
    Rz = mathutils.Matrix.Rotation(yaw,3,'Z'); Rx = mathutils.Matrix.Rotation(pitch,3,'X'); Ry = mathutils.Matrix.Rotation(roll,3,'Y')
    R = Ry @ Rx @ Rz; RT = R.transposed()
    W,H = c['size']; s = c['s']; tx,ty = c['t']
    cam_d.ortho_scale = W/s
    pos = RT @ mathutils.Vector(((W/2-tx)/s, -1.0, (ty-H/2)/s))
    right = RT @ mathutils.Vector((1,0,0)); up = RT @ mathutils.Vector((0,0,1)); view = RT @ mathutils.Vector((0,1,0))
    M = mathutils.Matrix(((right.x,up.x,-view.x,pos.x),(right.y,up.y,-view.y,pos.y),(right.z,up.z,-view.z,pos.z),(0,0,0,1)))
    cam_o.matrix_world = M
    sc.render.resolution_x, sc.render.resolution_y = W,H; sc.render.resolution_percentage=100
    sc.render.filepath = os.path.join(OUTDIR, f"{TAG}_{name}_{MODE}.png")
    bpy.ops.render.render(write_still=True)
print("RENDER_OK", list(cams.keys()))
