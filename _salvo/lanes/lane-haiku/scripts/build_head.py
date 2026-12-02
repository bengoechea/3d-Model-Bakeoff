# Usage: Blender --background --factory-startup --python build_head.py -- params.json OUTPREFIX MODE
# MODE: clay (head+neck+torso, neutral) ; full (adds hair). Writes OUTPREFIX_model.blend, and if EXPORT=1 a GLB,
# and OUTPREFIX_front.png (model-only, transparent background), 780x1076 render, ortho camera matched to photo scale.
import bpy, bmesh, json, sys, math, os
argv = sys.argv[sys.argv.index("--") + 1:]
P = json.load(open(argv[0])); OUT = argv[1]; MODE = argv[2]; EXPORT = len(argv) > 3 and argv[3] == "1"
bpy.ops.wm.read_factory_settings(use_empty=True)

def bump_list(bumps):
    out = []
    for b in bumps:
        c, s, d = b["c"], b["s"], b["d"]
        out.append((c, s, d))
        if b.get("sym") and abs(c[0]) > 1e-6:
            out.append(([-c[0], c[1], c[2]], s, [-d[0], d[1], d[2]]))
    return out

def make_head(P):
    hp = P["head"]
    me = bpy.data.meshes.new("Head")
    ob = bpy.data.objects.new("Head", me)
    bpy.context.collection.objects.link(ob)
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=64, v_segments=40, radius=1.0)
    bumps = bump_list(P["bumps"])
    for v in bm.verts:
        x, y, z = v.co
        X = x * hp["rx"]; Y = y * hp["ry"]; Z = z * hp["rz"] + hp["cz"]
        if Z < 0:
            Z *= hp["bottom_squash"]
        # jaw taper below cheek level
        t = min(1.0, max(0.0, (hp["taper_z"] - Z) / hp["taper_span"]))
        X *= 1.0 - hp["taper"] * t
        p = [X, Y, Z]
        for (c, s, d) in bumps:
            dx, dy, dz = p[0] - c[0], p[1] - c[1], p[2] - c[2]
            g = math.exp(-(dx*dx + dy*dy + dz*dz) / (2 * s * s))
            p[0] += d[0] * g; p[1] += d[1] * g; p[2] += d[2] * g
        v.co = p
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    bm.to_mesh(me); bm.free()
    for poly in me.polygons: poly.use_smooth = True
    m = ob.modifiers.new("Subsurf", "SUBSURF"); m.levels = 1; m.render_levels = 1
    bpy.context.view_layer.objects.active = ob
    bpy.ops.object.modifier_apply(modifier=m.name)
    return ob

def prim(kind, loc, scale, name):
    if kind == "cyl":
        bpy.ops.mesh.primitive_cylinder_add(vertices=40, radius=1, depth=2, location=loc)
    else:
        bpy.ops.mesh.primitive_uv_sphere_add(segments=48, ring_count=24, radius=1, location=loc)
    o = bpy.context.active_object; o.name = name; o.scale = scale
    bpy.ops.object.transform_apply(scale=True)
    for poly in o.data.polygons: poly.use_smooth = True
    return o

head = make_head(P)
parts = [head]
nk = P["neck"]; parts.append(prim("cyl", nk["loc"], nk["scale"], "Neck"))
tr = P["torso"]; parts.append(prim("sph", tr["loc"], tr["scale"], "Torso"))
if MODE == "full":
    hr = P["hair"]
    hm = bpy.data.meshes.new("Hair"); ho = bpy.data.objects.new("Hair", hm)
    bpy.context.collection.objects.link(ho)
    bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=48, v_segments=32, radius=1.0)
    for v in bm.verts:
        x, y, z = v.co
        X = x * hr["rx"]; Y = y * hr["ry"] + hr["oy"]; Z = z * hr["rz"] + hr["cz"]
        if Z < hr["cut_z"]:
            X *= hr["side_flare"]
        v.co = (X, Y, max(Z, hr["cut_z"]))
    # cycle 8: cut a face window so the shell hugs the skull and leaves forehead/face visible
    fw = hr.get("face_window")
    if fw:
        kill = [f for f in bm.faces if (lambda c: (c.y < fw["front_y"] and c.z < fw["z_min"]) or (c.y < fw["y_front"] and c.z >= fw["z_min"] and abs(c.x) < fw["half_w"]))(f.calc_center_median())]
        bmesh.ops.delete(bm, geom=kill, context="FACES")
    bm.to_mesh(hm); bm.free()
    for poly in hm.polygons: poly.use_smooth = True
    parts.append(ho)

# Clay material (single colour, no texture yet)
mat = bpy.data.materials.new("Clay"); mat.diffuse_color = (0.78, 0.76, 0.72, 1.0)
hairmat = bpy.data.materials.new("Hair"); hairmat.diffuse_color = (0.42, 0.40, 0.38, 1.0)
for o in parts:
    o.data.materials.clear()
    o.data.materials.append(hairmat if o.name == "Hair" else mat)

# Camera: ortho, matched to the 780x1076 half-resolution photo frame.
# 1 render px = 0.000708 m. World origin = eye midpoint. Photo eye midpoint at render px (382, 213.5).
S = 0.000708
cam_d = bpy.data.cameras.new("Cam"); cam_d.type = "ORTHO"; cam_d.ortho_scale = 1076 * S; cam_d.clip_start = 0.01; cam_d.clip_end = 50
cam = bpy.data.objects.new("Cam", cam_d); bpy.context.collection.objects.link(cam)
cam.location = ((390 - 382) * S, -5.0, (213.5 - 538) * S)
cam.rotation_euler = (math.radians(90), 0, 0)
bpy.context.scene.camera = cam

sc = bpy.context.scene
sc.render.engine = "BLENDER_WORKBENCH"
sc.render.resolution_x = 780; sc.render.resolution_y = 1076; sc.render.resolution_percentage = 100
sc.render.film_transparent = True
sc.render.image_settings.file_format = "PNG"; sc.render.image_settings.color_mode = "RGBA"
sh = sc.display.shading
sh.light = "STUDIO"; sh.color_type = "MATERIAL"; sh.show_shadows = False

bpy.ops.render.render  # warm up no-op
sc.render.filepath = OUT + "_front.png"
bpy.ops.render.render(write_still=True)

bpy.ops.wm.save_as_mainfile(filepath=OUT + "_model.blend")
if EXPORT:
    bpy.ops.object.select_all(action="DESELECT")
    for o in parts: o.select_set(True)
    bpy.ops.export_scene.gltf(filepath=OUT + ".glb", export_format="GLB", use_selection=True, export_apply=True)
tris = 0
for o in parts:
    o.data.calc_loop_triangles(); tris += len(o.data.loop_triangles)
print("TRIANGLES", tris)
print("DONE", OUT)
