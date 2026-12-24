"""What is alive in the film: the cells behind the strand, one of them dividing, and what drifts in the water.
Everything here is light with no hard surface, so it stays clean however far out of focus it is."""
import bpy, bmesh, math, random
from mathutils import Vector, Matrix, noise
import film as F
import build as B

GOLD, CORAL, PALE = (1.0, 0.36, 0.055), (1.0, 0.19, 0.06), (0.95, 0.60, 0.26)
SKIN = [(0.07, 0.62, 0.46), (0.05, 0.50, 0.55), (0.62, 0.40, 0.13)]      # membranes: water green, and a little gold


# ---- materials -----------------------------------------------------------------------------------------------
def prop(ns, name):
    a = ns.new("ShaderNodeAttribute"); a.attribute_type = "OBJECT"; a.attribute_name = name; return a


def facing(ns, ls):
    lw = B.node(ns, "ShaderNodeLayerWeight", Blend=0.5)
    return lw.outputs["Facing"]


def mat_membrane():
    m, ns, ls = B.material("cell: membrane"); m.cycles.emission_sampling = "NONE"
    M = lambda op, a, b=None, c=None: B.math_node(ns, ls, op, a, b, c)
    out = B.node(ns, "ShaderNodeOutputMaterial"); f = facing(ns, ls)
    info = B.node(ns, "ShaderNodeObjectInfo"); lv = prop(ns, "level").outputs["Fac"]
    tc = B.node(ns, "ShaderNodeTexCoord")
    nz = B.node(ns, "ShaderNodeTexNoise", Scale=2.6, Detail=4.0, Roughness=0.6); ls.new(tc.outputs["Object"], nz.inputs["Vector"])
    grain = B.node(ns, "ShaderNodeTexNoise", Scale=11.0, Detail=3.0, Roughness=0.7); ls.new(tc.outputs["Object"], grain.inputs["Vector"])
    rim = M("ADD", M("MULTIPLY", M("POWER", f, 2.6), 0.46), M("MULTIPLY", M("POWER", f, 8.0), 0.85))
    rim = M("MULTIPLY", rim, M("ADD", 0.45, M("MULTIPLY", nz.outputs[0], 1.1)))
    body = M("MULTIPLY", M("POWER", M("SUBTRACT", 1.0, f), 0.8), M("ADD", 0.004, M("MULTIPLY", M("POWER", grain.outputs[0], 2.5), 0.105)))
    st = M("MULTIPLY", M("ADD", rim, body), lv)
    pale = B.node(ns, "ShaderNodeMix"); pale.data_type = "RGBA"; ls.new(M("MULTIPLY", M("POWER", f, 14.0), 0.60), pale.inputs[0])
    film = B.node(ns, "ShaderNodeTexNoise", Scale=0.9, Detail=1.0, Distortion=0.8); ls.new(tc.outputs["Object"], film.inputs["Vector"])
    sheen = M("MULTIPLY", B.smooth(ns, ls, film.outputs[0], 0.44, 0.66), M("MULTIPLY", M("POWER", f, 2.0), 0.30))       # the colours of a soap bubble
    ls.new(B.blend(ns, ls, sheen, info.outputs["Color"], (0.30, 0.22, 1.0)), pale.inputs[6]); pale.inputs[7].default_value = (0.85, 1.0, 0.86, 1)
    em = ns.new("ShaderNodeEmission"); ls.new(pale.outputs[2], em.inputs[0]); ls.new(st, em.inputs[1])
    veil = B.node(ns, "ShaderNodeMix"); veil.data_type = "RGBA"; ls.new(M("MULTIPLY", M("POWER", f, 1.6), lv), veil.inputs[0])
    veil.inputs[6].default_value = (1, 1, 1, 1); veil.inputs[7].default_value = (0.38, 0.55, 0.55, 1)
    tr = ns.new("ShaderNodeBsdfTransparent"); ls.new(veil.outputs[2], tr.inputs[0])
    add = ns.new("ShaderNodeAddShader"); ls.new(em.outputs[0], add.inputs[0]); ls.new(tr.outputs[0], add.inputs[1])
    bump = B.node(ns, "ShaderNodeBump", Strength=0.25, Distance=0.05); ls.new(nz.outputs[0], bump.inputs["Height"])
    gl = ns.new("ShaderNodeBsdfGlossy"); gl.inputs["Roughness"].default_value = 0.14
    ls.new(bump.outputs[0], gl.inputs["Normal"])
    wet = M("MULTIPLY", M("ADD", 0.022, M("MULTIPLY", M("POWER", f, 4.0), 0.22)), lv)
    mix = ns.new("ShaderNodeMixShader"); ls.new(wet, mix.inputs[0]); ls.new(add.outputs[0], mix.inputs[1]); ls.new(gl.outputs[0], mix.inputs[2])
    ls.new(mix.outputs[0], out.inputs[0])
    return m


def mat_heart():
    """A nucleus: a ball of light, brightest along the threads wound up inside it, with no edge to speak of."""
    m, ns, ls = B.material("cell: nucleus"); m.cycles.emission_sampling = "NONE"
    M = lambda op, a, b=None, c=None: B.math_node(ns, ls, op, a, b, c)
    out = B.node(ns, "ShaderNodeOutputMaterial"); f = facing(ns, ls); lv = prop(ns, "level").outputs["Fac"]
    tc = B.node(ns, "ShaderNodeTexCoord")
    nz = B.node(ns, "ShaderNodeTexNoise", Scale=4.2, Detail=2.5, Roughness=0.55, Distortion=2.2); ls.new(tc.outputs["Object"], nz.inputs["Vector"])
    thread = M("POWER", M("SUBTRACT", 1.0, M("ABSOLUTE", M("SUBTRACT", M("MULTIPLY", nz.outputs[0], 2.0), 1.0))), 9.0)
    ball = M("POWER", M("SUBTRACT", 1.0, f), 1.15)
    st = M("ADD", M("MULTIPLY", ball, M("ADD", 0.26, M("MULTIPLY", thread, 1.75))), M("MULTIPLY", M("POWER", f, 5.0), 0.22))
    st = M("MULTIPLY", st, lv)
    hot = B.node(ns, "ShaderNodeMix"); hot.data_type = "RGBA"; ls.new(M("MULTIPLY", M("MULTIPLY", thread, ball), 0.55), hot.inputs[0])
    ls.new(prop(ns, "heart").outputs["Color"], hot.inputs[6]); hot.inputs[7].default_value = (1.0, 0.70, 0.26, 1)
    em = ns.new("ShaderNodeEmission"); ls.new(hot.outputs[2], em.inputs[0]); ls.new(st, em.inputs[1])
    veil = B.node(ns, "ShaderNodeMix"); veil.data_type = "RGBA"; ls.new(M("MULTIPLY", ball, M("MINIMUM", lv, 1.0)), veil.inputs[0])
    veil.inputs[6].default_value = (1, 1, 1, 1); veil.inputs[7].default_value = (0.62, 0.45, 0.34, 1)
    tr = ns.new("ShaderNodeBsdfTransparent"); ls.new(veil.outputs[2], tr.inputs[0])
    add = ns.new("ShaderNodeAddShader"); ls.new(em.outputs[0], add.inputs[0]); ls.new(tr.outputs[0], add.inputs[1])
    ls.new(add.outputs[0], out.inputs[0])
    return m


def mat_grain():
    """Specks inside a cell, and the motes outside: each carries its colour, and a colder one for later."""
    m, ns, ls = B.material("cell: grains"); m.cycles.emission_sampling = "NONE"
    M = lambda op, a, b=None, c=None: B.math_node(ns, ls, op, a, b, c)
    out = B.node(ns, "ShaderNodeOutputMaterial"); f = facing(ns, ls); lv = prop(ns, "level").outputs["Fac"]
    a = ns.new("ShaderNodeAttribute"); a.attribute_name = "warm"; b = ns.new("ShaderNodeAttribute"); b.attribute_name = "cold"
    mix = B.node(ns, "ShaderNodeMix"); mix.data_type = "RGBA"; ls.new(prop(ns, "living").outputs["Fac"], mix.inputs[0])
    ls.new(b.outputs["Color"], mix.inputs[6]); ls.new(a.outputs["Color"], mix.inputs[7])
    em = ns.new("ShaderNodeEmission"); ls.new(mix.outputs[2], em.inputs[0]); ls.new(M("MULTIPLY", M("POWER", M("SUBTRACT", 1.0, f), 0.9), lv), em.inputs[1])
    tr = ns.new("ShaderNodeBsdfTransparent"); add = ns.new("ShaderNodeAddShader")
    ls.new(em.outputs[0], add.inputs[0]); ls.new(tr.outputs[0], add.inputs[1]); ls.new(add.outputs[0], out.inputs[0])
    return m


# ---- geometry ------------------------------------------------------------------------------------------------
def specks(name, items, mat, sub=2):
    """Many small balls in one mesh. items: (position, radius, warm colour, cold colour)."""
    bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=sub, radius=1.0)
    V = [v.co.copy() for v in bm.verts]; T = [[v.index for v in f.verts] for f in bm.faces]; bm.free()
    vs, fs, wa, co = [], [], [], []
    for p, r, w, c in items:
        k = len(vs); p = Vector(p); vs += [p + v * r for v in V]; fs += [[i + k for i in t] for t in T]
        wa += [(*w, 1.0)] * len(V); co += [(*c, 1.0)] * len(V)
    me = bpy.data.meshes.new(name); me.from_pydata(vs, [], fs); me.shade_smooth()
    for nm, col in (("warm", wa), ("cold", co)):
        at = me.color_attributes.new(nm, "FLOAT_COLOR", "POINT"); at.data.foreach_set("color", [q for c in col for q in c])
    me.materials.append(mat)
    return me


def grains(rng, n, r0, r1, size, skin):
    out = []
    for _ in range(n):
        d = Vector((rng.gauss(0, 1), rng.gauss(0, 1), rng.gauss(0, 1))).normalized() * rng.uniform(r0, r1)
        c = rng.choice([GOLD, CORAL, skin, skin, PALE]); g = rng.choice([0.25, 0.4, 0.8])
        out.append((d, size * rng.choice([0.5, 0.7, 1.0, 1.5]), tuple(q * g for q in c), tuple(q * g for q in c)))
    return out


def root(f, a, b):
    for _ in range(40):
        m = (a + b) / 2
        if (f(m) > 0) == (f(a) > 0): a = m
        else: b = m
    return (a + b) / 2


def girth(x, c, k=2.0):
    """Radius of a dividing cell at x from its waist, when its halves, each of radius 1, are centred at +c and -c.
    The waist is gone when c reaches sqrt(1 + ln 2 / k) = 1.16."""
    q = 1 + math.log(math.exp(-k * (x - c) ** 2) + math.exp(-k * (x + c) ** 2) + 1e-300) / k
    return math.sqrt(q) if q > 0 else 0.0


def half_cell(c, sgn, t, rows, seg):
    """One half of the dividing cell, from its outer pole to the waist (or, once they have let go, to its own inner pole)."""
    g = lambda x: girth(x, c) - 1e-6
    x1 = root(g, c, c + 2.0); x0 = 0.0 if girth(0.0, c) > 0 else root(g, 0.0, c)
    vs = [(0.0, sgn * x1, 0.0)]
    for i in range(1, rows + 1):
        x = x0 + (x1 - x0) * (1 + math.cos(math.pi * i / rows)) / 2; r, y = girth(x, c), sgn * x
        for j in range(seg):
            p = F.TAU * j / seg
            w = 1 + 0.030 * math.sin(2 * p + 1.7 * y - 2.6 * t) + 0.018 * math.sin(3 * p - 2.6 * y + 2.2 * t + 1) + 0.008 * math.sin(5 * p + 3.1 * y + 3 * t)
            vs.append((r * w * math.cos(p), y, r * w * math.sin(p)))
    return vs


def half_faces(rows, seg):
    fs = [(0, 1 + (j + 1) % seg, 1 + j) for j in range(seg)]
    for i in range(rows - 1):
        a, b = 1 + i * seg, 1 + (i + 1) * seg
        fs += [(a + j, a + (j + 1) % seg, b + (j + 1) % seg, b + j) for j in range(seg)]
    return fs


def morph(ob, shapes, frames):
    """Bake a changing form: one shape key per listed frame, straight lines between them."""
    kb = ob.shape_key_add(name="basis", from_mix=False)
    keys = []
    for fr, co in zip(frames, shapes):
        k = ob.shape_key_add(name=f"f{fr}", from_mix=False); k.data.foreach_set("co", [q for v in co for q in v]); keys.append(k.name)
    K = ob.data.shape_keys; ad = K.animation_data_create(); ad.action = bpy.data.actions.new(ob.name + " form")
    for i, nm in enumerate(keys):
        fc = ad.action.fcurve_ensure_for_datablock(K, f'key_blocks["{nm}"].value')
        pts = ([(frames[i - 1], 0.0)] if i else []) + [(frames[i], 1.0)] + ([(frames[i + 1], 0.0)] if i + 1 < len(frames) else [])
        fc.keyframe_points.add(len(pts)); fc.keyframe_points.foreach_set("co", [q for p in pts for q in p])
        fc.keyframe_points.foreach_set("interpolation", [1] * len(pts)); fc.update()


def cell_mesh(rng, mats, r=1.0, c=0.0, lumps=0.07):
    """A cell for the crowd: membrane, nucleus against its wall, grains. c > 0: it is dividing too."""
    vs, fs, mi, wa = [], [], [], []
    seg, rows, off = 56, 28, Vector((rng.uniform(0, 50), rng.uniform(0, 50), 0))
    for sgn in ((1, -1) if c else (1,)):
        k = len(vs)
        if c:
            co = [Vector(v) for v in half_cell(c, sgn, 0, rows, seg)]; f = half_faces(rows, seg)
        else:
            co = [Vector((0, 1, 0))]
            for i in range(1, rows + 1):
                q = math.pi * i / rows
                co += [Vector((math.sin(q) * math.cos(F.TAU * j / seg), math.cos(q), math.sin(q) * math.sin(F.TAU * j / seg))) for j in range(seg)]
            f = half_faces(rows, seg)
        co = [v * (1 + lumps * noise.noise(v * 1.3 + off)) * r for v in co]
        vs += co; fs += [[i + k for i in q] for q in f]; mi += [0] * len(f); wa += [(1, 1, 1)] * len(co)
    bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=4, radius=1.0)
    V = [v.co.copy() for v in bm.verts]; T = [[v.index for v in f.verts] for f in bm.faces]; bm.free()
    def ball(p, s, slot, col):
        k = len(vs); vs.extend(Vector(p) + v * s for v in V); fs.extend([i + k for i in q] for q in T); mi.extend([slot] * len(T)); wa.extend([col] * len(V))
    if c:
        for sgn in (1, -1): ball((0.05 * sgn, sgn * c * r, 0.06), 0.36 * r, 1, (1, 1, 1))
    else: ball(Vector((rng.gauss(0, 1), rng.gauss(0, 1), rng.gauss(0, 1))).normalized() * 0.42 * r, 0.40 * r, 1, (1, 1, 1))
    me = bpy.data.meshes.new("cell"); me.from_pydata(vs, [], fs); me.polygons.foreach_set("material_index", mi); me.shade_smooth()
    for m in mats: me.materials.append(m)
    return me


# ---- the scene -----------------------------------------------------------------------------------------------
def build(T):
    rng = random.Random(11)
    skin, heart, grain = mat_membrane(), mat_heart(), mat_grain()
    at = lambda f0, f1, st: list(range(f0, f1 + 1, st))

    # one of them divides, just behind the thread, while the lens is still on it
    col = B.collection("The cell that divides")
    rows, seg = 56, 84; fr = at(-2, int(1.3 * F.FPS), 2)
    c0, o0, r0, u0, b0 = F.lens(0.15)
    mid, size, tint = Vector(F.in_frame(0.15, 0.88, -0.40, 5.0)), 0.80, SKIN[0]
    lie = Vector(r0 * math.cos(0.42) + u0 * math.sin(0.42)); turn = Matrix((lie.cross(Vector(b0)), lie, Vector(b0))).transposed()     # it lies along the thread
    wide = lambda t: 0.70 + 0.95 * F.S(t, -0.30, 1.05)
    lv = [F.crowd_level(t) * (1 - F.S(t, 0.95, 1.45)) for t in T]; gone = [1.0 if v <= 0.001 else 0.0 for v in lv]
    for sgn in (-1, 1):
        sh = [half_cell(wide(f / F.FPS), sgn, f / F.FPS, rows, seg) for f in fr]
        me = bpy.data.meshes.new("half a cell"); me.from_pydata(sh[0], [], half_faces(rows, seg)); me.shade_smooth(); me.materials.append(skin)
        o = B.link(bpy.data.objects.new("daughter cell", me), col); o.location = mid; o.rotation_euler = turn.to_euler(); o.scale = (size,) * 3
        o.color = (*tint, 1); o["level"] = 1.0
        morph(o, sh, fr); B.bake(o, '["level"]', [0.80 * v for v in lv], -1); B.bake(o, "hide_render", gone, -1)
        bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=5, radius=0.42 * size)
        n = bpy.data.meshes.new("nucleus"); bm.to_mesh(n); bm.free(); n.shade_smooth(); n.materials.append(heart)
        g = specks("grains", [(p * size, r * size, w, c) for p, r, w, c in grains(rng, 40, 0.50, 0.98, 0.034, tint)], grain)
        for nm, me, k in (("nucleus", n, 1.2), ("grains", g, 1.3)):
            o = B.link(bpy.data.objects.new(nm, me), col); o["level"] = 1.0; o["heart"] = GOLD; o["living"] = 1.0
            B.bake(o, "location", [tuple(mid + turn @ Vector((0, sgn * wide(t) * size, 0))) for t in T], -1)
            B.bake(o, "rotation_euler", [(0.3, sgn * 0.8 * t, 0.2) for t in T], -1)
            B.bake(o, '["level"]', [k * v for v in lv], -1); B.bake(o, "hide_render", gone, -1)

    # the crowd
    col = B.collection("The crowd")
    kinds = [cell_mesh(rng, (skin, heart), lumps=q) for q in (0.10, 0.16, 0.13)]
    put = [  # a few, each in its place. When it is seen, across, up (half heights), how far beyond the thread, size, kind, skin
        (0.12, -0.98, 0.44, 5.6, 1.10, 0, 0), (0.12, 0.10, 0.80, 9.0, 1.05, 1, 2), (0.12, -1.62, -0.22, 9.5, 1.15, 2, 1),
        (0.12, -0.30, -0.80, 11.0, 1.20, 1, 1), (0.12, 1.62, 0.30, 11.0, 1.15, 2, 0),
        (1.65, -1.15, 0.62, 10.0, 1.25, 0, 1), (1.65, 0.62, 0.66, 12.0, 1.20, 2, 0), (1.65, 1.42, -0.60, 9.0, 1.25, 1, 2), (1.65, -0.30, -0.74, 12.0, 1.30, 0, 0)]
    cells = [(Vector(F.in_frame(t, sx, sy, dp)), s, k, c) for t, sx, sy, dp, s, k, c in put]
    path = [Vector(b) for b in ((lambda q: q[1] + q[4] / max(q[0]["w"], 1 / 40))(F.lens(t)) for t in [i / 20 for i in range(0, 62)])]
    for i, (p, s, k, c) in enumerate(cells):
        o = B.link(bpy.data.objects.new("cell", kinds[k]), col); o.scale = (s, s, s); o.color = (*SKIN[c], 1); o["level"] = 1.0
        o["heart"] = rng.choice([GOLD, GOLD, CORAL, PALE])
        v = Vector((rng.gauss(0, .16), rng.gauss(0, .22), rng.uniform(0.02, .30))); e = [rng.uniform(0, 6.28) for _ in range(3)]; w = [rng.gauss(0, .30) for _ in range(3)]
        B.bake(o, "location", [tuple(p + v * t) for t in T], -1); B.bake(o, "rotation_euler", [tuple(a + b * t for a, b in zip(e, w)) for t in T], -1)
        late = rng.uniform(-0.12, 0.12)
        lv = [F.crowd_level(t + late) for t in T]
        B.bake(o, '["level"]', [0.72 * q for q in lv], -1); B.bake(o, "hide_render", [1.0 if q < 0.002 else 0.0 for q in lv], -1)

    # motes: plankton first, stars after
    col = B.collection("Motes")
    ease = lambda t: t - 0.72 * max(0.0, t - 2.2) if t < F.T_LOCK else F.T_LOCK - 0.72 * (F.T_LOCK - 2.2) + 0.28 * (t - F.T_LOCK)
    for part in range(3):
        v = Vector((rng.gauss(0, .10), rng.gauss(0, .14), 0.10 + 0.08 * part)); it = []
        while len(it) < 150:
            p = Vector((rng.uniform(-9, 17), rng.uniform(-13, 26), rng.uniform(-6.5, 6.5)))
            if min((p - q).length for q in path) < 2.4: continue
            for t in (F.T_LOCK - 0.3, F.T_LOCK + 0.8, F.DUR):                         # none in front of, or behind, the mark and the name
                e = p + v * ease(t)
                if math.hypot(e.x, e.z) < 1.35 or (abs(e.x) < 2.7 and -2.75 < e.z < -1.15): break
            else:
                g = rng.choice([0.2, 0.3, 0.3, 0.5, 0.9]); w = rng.choice([(0.35, 0.95, 0.70), (0.9, 0.75, 0.35), (0.3, 0.8, 0.9), (1.0, 0.45, 0.2)])
                c = rng.choice([(0.55, 0.72, 1.0), (0.80, 0.86, 1.0), (0.62, 0.45, 1.0), (0.30, 0.80, 1.0)])
                it.append((p, rng.uniform(0.006, 0.015), tuple(q * g for q in w), tuple(q * g for q in c)))
        o = B.link(bpy.data.objects.new("motes", specks("motes", it, grain, 1)), col); o["level"] = 1.0; o["living"] = 1.0
        B.bake(o, "location", [tuple(v * ease(t)) for t in T], -1)
        B.bake(o, '["level"]', [F.lerp(3.6, 2.6, F.S(t, 1.5, 3.4)) for t in T], -1); B.bake(o, '["living"]', [F.living(t) for t in T], -1)
