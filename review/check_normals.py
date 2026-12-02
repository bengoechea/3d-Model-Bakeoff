"""Report signed volume per mesh (negative = faces wound inside-out). Run inside Blender on a .blend or after importing a GLB.
usage: Blender --background --factory-startup [file.blend] --python check_normals.py -- [file.glb]"""
import bpy, bmesh, sys, json
a = sys.argv[sys.argv.index("--")+1:] if "--" in sys.argv else []
if a:
    bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=a[0])
out = []
dg = bpy.context.evaluated_depsgraph_get()
for o in bpy.data.objects:
    if o.type != "MESH": continue
    bm = bmesh.new(); bm.from_object(o, dg); bmesh.ops.triangulate(bm, faces=bm.faces)
    out.append({"mesh": o.name, "tris": len(bm.faces), "signed_volume": round(bm.calc_volume(signed=True), 6)}); bm.free()
print("NORMALS_JSON " + json.dumps(out))
