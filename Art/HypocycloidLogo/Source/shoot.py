"""blender -b --factory-startup -P shoot.py -- out=DIR frames=0,30,60 w=640 h=360 spp=32 [key=value ...]"""
import sys, os, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy, build, film as F
a = dict(x.split("=", 1) for x in sys.argv[sys.argv.index("--") + 1:])
num = lambda k, d: float(a.get(k, d))
t0 = time.time()
sc = build.build()
build.settings(sc, int(num("w", 640)), int(num("h", 360)), int(num("spp", 32)), a.get("dn", "1") == "1", a.get("blur", "1") == "1", num("thr", 0.02))
print("BUILD %.1fs" % (time.time() - t0), flush=True)
if a.get("save"):                                   # the set as a project file, with no trace of the machine it was built on
    import re, hashlib
    cam = sc.camera.data
    cam.custom_bytecode = re.sub(r'(?m)^# options:.*$', '# options:', re.sub(r'[A-Za-z]:[\\/][^"\n]*[\\/]([\w.]+)', lambda m: "lens.osl" if m[1].startswith("tmp") else m[1], cam.custom_bytecode))
    cam.custom_bytecode_hash = hashlib.md5(cam.custom_bytecode.encode()).hexdigest()
    for area in (r for w in bpy.data.screens for r in w.areas):
        for sp in area.spaces:
            if sp.type == "FILE_BROWSER" and sp.params: sp.params.directory = b"//" + b"_" * 250; sp.params.directory = b"//"
    sc.frame_set(330); sc.render.filepath = "//frames/f"; bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(a["save"]), compress=True)
fr = a["frames"]
if ":" in fr:
    p = [int(x) for x in fr.split(":")]; frames = list(range(p[0], p[1], p[2] if len(p) > 2 else 1))
else: frames = [int(x) for x in fr.split(",")]
a["out"] = os.path.abspath(a["out"]); os.makedirs(a["out"], exist_ok=True)      # Blender reads a bare name as a folder at the root of the drive
for f in frames:
    path = os.path.join(a["out"], "f%04d.exr" % f)
    if a.get("skip") == "1" and os.path.exists(path): continue
    t1 = time.time(); sc.frame_set(f); sc.render.filepath = path
    bpy.ops.render.render(write_still=True)
    print("SHOT %d %.2fs" % (f, time.time() - t1), flush=True)
