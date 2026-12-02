# Blender --background --factory-startup --python verify_glb.py -- IN.glb OUTPREFIX
import bpy, sys, math
argv = sys.argv[sys.argv.index("--") + 1:]
glb, out = argv[0], argv[1]
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=glb)
tris = 0; names = []
for o in bpy.context.scene.objects:
    if o.type == "MESH":
        names.append(o.name)
        o.data.calc_loop_triangles(); tris += len(o.data.loop_triangles)
print("GLB_OBJECTS", names)
print("GLB_TRIANGLES", tris)
dims = [o.dimensions for o in bpy.context.scene.objects if o.type == "MESH"]
print("GLB_HEAD_DIMS_M", [round(v,4) for v in dims[0]] if dims else None)
S = 0.000708
cam_d = bpy.data.cameras.new("Cam"); cam_d.type = "ORTHO"; cam_d.ortho_scale = 1076 * S
cam = bpy.data.objects.new("Cam", cam_d); bpy.context.collection.objects.link(cam)
cam.location = ((390 - 382) * S, -5.0, (213.5 - 538) * S); cam.rotation_euler = (math.radians(90), 0, 0)
bpy.context.scene.camera = cam
sc = bpy.context.scene
sc.render.engine = "BLENDER_WORKBENCH"; sc.render.resolution_x = 780; sc.render.resolution_y = 1076; sc.render.resolution_percentage = 100
sc.render.film_transparent = True; sc.render.image_settings.file_format = "PNG"; sc.render.image_settings.color_mode = "RGBA"
sc.display.shading.light = "STUDIO"; sc.display.shading.color_type = "MATERIAL"
sc.render.filepath = out + "_front.png"
bpy.ops.render.render(write_still=True)
print("VERIFY_DONE")
