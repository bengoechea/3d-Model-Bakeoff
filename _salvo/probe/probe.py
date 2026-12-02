import bpy, sys, json, time, os
t=time.time()
out = os.path.dirname(os.path.abspath(__file__))
mods={}
for m in ("numpy","cv2","scipy","PIL","skimage"):
    try: __import__(m); mods[m]=True
    except Exception: mods[m]=False
engines=[e.identifier for e in bpy.types.RenderSettings.bl_rna.properties['engine'].enum_items]
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.mesh.primitive_uv_sphere_add(radius=1)
cam=bpy.data.cameras.new("c"); co=bpy.data.objects.new("c",cam); bpy.context.scene.collection.objects.link(co)
co.location=(0,-5,0); co.rotation_euler=(1.5708,0,0); bpy.context.scene.camera=co
s=bpy.context.scene; s.render.engine='BLENDER_WORKBENCH'; s.render.resolution_x=256; s.render.resolution_y=256
s.render.filepath=os.path.join(out,"probe.png")
bpy.ops.render.render(write_still=True)
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(out,"probe.blend"))
print("PROBE_JSON "+json.dumps({"version":bpy.app.version_string,"mods":mods,"engines":engines,"python":sys.version.split()[0],"secs":round(time.time()-t,2)}))
