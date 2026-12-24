"""blender -b --factory-startup -P still.py -- out=FILE.exr [frame=312] [w=3840 h=2160] [cut=1]
A still of any frame. cut=1: the mark alone on nothing, square, for use as a picture with transparency."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy, build
a = dict(x.split("=", 1) for x in sys.argv[sys.argv.index("--") + 1:])
sc = build.build(); cut = a.get("cut") == "1"
build.settings(sc, int(a.get("w", 3840)), int(a.get("h", 2160)), int(a.get("spp", 256)), thr=0.008)
sc.frame_set(int(a.get("frame", 312))); sc.render.use_motion_blur = False
if cut:
    cam = sc.camera.data; c = cam.cycles_custom
    cam.animation_data_clear(); c["Aspect"] = 1.0; c["HalfHeight"] = 1.06; c["ShiftY"] = 0.085; c["InvDistance"] = 0.0; c["Iris"] = 0.0
    sc.render.film_transparent = True; sc.render.image_settings.color_mode = "RGBA"
    clear = bpy.data.materials.new("clear"); clear.use_nodes = True; nt = clear.node_tree; nt.nodes.clear()    # bare metal has nothing to mirror
    nt.links.new(nt.nodes.new("ShaderNodeBsdfTransparent").outputs[0], nt.nodes.new("ShaderNodeOutputMaterial").inputs[0])
    bpy.data.collections["Base pairs"].objects[0].data.materials[2] = clear
    for col in bpy.data.collections:                        # the two chains, the pairs and the lamps stay; all else goes
        if col.name in ("Strands", "Base pairs"): continue
        for o in col.objects:
            if o.type != "LIGHT": o.animation_data_clear(); o.hide_render = True
sc.render.filepath = os.path.abspath(a["out"])
bpy.ops.render.render(write_still=True)
print("STILL", sc.render.filepath)
