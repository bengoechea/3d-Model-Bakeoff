"""List image datablocks in .blend files and embedded images in .glb files (run inside Blender).
usage: Blender --background --factory-startup --python check_embedded_images.py -- <dir>"""
import bpy, sys, os, json, struct
root = sys.argv[sys.argv.index("--")+1]
out = []
for dp, dn, fn in os.walk(root):
    for f in sorted(fn):
        p = os.path.join(dp, f)
        if f.endswith(".glb"):
            with open(p, "rb") as fh:
                fh.read(12); n, _ = struct.unpack("<I4s", fh.read(8)); j = json.loads(fh.read(n))
            out.append({"file": os.path.relpath(p, root), "kind": "glb", "images": len(j.get("images", [])), "textures": len(j.get("textures", []))})
        elif f.endswith(".blend"):
            bpy.ops.wm.open_mainfile(filepath=p, load_ui=False)
            imgs = [{"name": i.name, "packed": bool(i.packed_file), "src": i.source, "path": i.filepath} for i in bpy.data.images if i.source not in {"VIEWER"} and i.name not in {"Render Result"}]
            out.append({"file": os.path.relpath(p, root), "kind": "blend", "images": imgs})
print("CHECK_JSON " + json.dumps(out))
