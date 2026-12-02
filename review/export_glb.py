"""Export a .blend's meshes to a self-contained GLB for review (run inside Blender).
usage: Blender --background --factory-startup <file.blend> --python export_glb.py -- <out.glb> [key=value ...]
key=value sets shape-key values (e.g. smile=1.0) before export; modifiers are applied."""
import bpy, sys, json
a = sys.argv[sys.argv.index("--")+1:]; out = a[0]; keys = dict(kv.split("=") for kv in a[1:])
info = []
for o in bpy.data.objects:
    if o.type == "MESH" and o.data.shape_keys:
        for kb in o.data.shape_keys.key_blocks[1:]:
            kb.value = float(keys.get(kb.name, 0.0)); info.append((o.name, kb.name, kb.value))
import bmesh
flipped = []
for o in bpy.data.objects:  # review copies must render in a back-face-culling viewer: fix inside-out winding and report it
    if o.type != "MESH": continue
    bm = bmesh.new(); bm.from_mesh(o.data)
    if bm.calc_volume(signed=True) < 0:
        bmesh.ops.reverse_faces(bm, faces=bm.faces); bm.to_mesh(o.data); o.data.update(); flipped.append(o.name)
    bm.free()
for o in bpy.data.objects: o.select_set(o.type == "MESH" and not o.hide_render)
bpy.ops.export_scene.gltf(filepath=out, export_format="GLB", use_selection=True, export_apply=True,
                          export_morph=False, export_cameras=False, export_lights=False, export_yup=True)
print("EXPORT_JSON " + json.dumps({"out": out, "shape_keys": info, "flipped_inside_out": flipped, "meshes": [o.name for o in bpy.data.objects if o.type == "MESH"]}))
