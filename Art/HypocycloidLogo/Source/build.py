"""Builds the sculpture, the light tubes, the well and the camera in Blender; cells.py adds what is alive. Run inside Blender."""
import bpy, bmesh, sys, os, math, random
from mathutils import Vector, Matrix, Quaternion
HERE = os.path.dirname(os.path.abspath(__file__)) if "__file__" in globals() else os.getcwd()
sys.path.insert(0, HERE)
import film as F

COL = {  # scene-linear light of each base
    "C": (0.02, 0.62, 1.00), "G": (0.03, 0.16, 1.00),
    "A": (0.36, 0.045, 1.00), "T": (0.56, 0.60, 1.00), "*": (0.9, 0.92, 1.0)}
R_STRAND, R_GLASS, R_CORE = 0.0255, 0.0118, 0.0058


# ---- node helpers --------------------------------------------------------------------------------------------
def material(name):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    m.node_tree.nodes.clear()
    return m, m.node_tree.nodes, m.node_tree.links


def node(nodes, kind, **kw):
    n = nodes.new(kind)
    for k, v in kw.items():
        if k in n.inputs:
            n.inputs[k].default_value = v
        else:
            setattr(n, k, v)
    return n


def math_node(ns, ls, op, a, b=None, c=None):
    n = ns.new("ShaderNodeMath"); n.operation = op
    for i, v in enumerate((a, b, c)):
        if v is None: continue
        if hasattr(v, "links"): ls.new(v, n.inputs[i])
        else: n.inputs[i].default_value = v
    return n.outputs[0]


def principled(ns, **kw):
    p = ns.new("ShaderNodeBsdfPrincipled")
    for k, v in kw.items():
        p.inputs[k.replace("_", " ")].default_value = v
    return p


def prop(ns, name, out="Fac"):
    a = ns.new("ShaderNodeAttribute"); a.attribute_type = "OBJECT"; a.attribute_name = name; return a.outputs[out]


def smooth(ns, ls, x, a, b, to0=0.0, to1=1.0):
    r = ns.new("ShaderNodeMapRange"); r.interpolation_type = "SMOOTHERSTEP"
    if hasattr(x, "links"): ls.new(x, r.inputs[0])
    for i, v in enumerate((a, b, to0, to1)): r.inputs[i + 1].default_value = v
    return r.outputs[0]


def blend(ns, ls, fac, a, b):
    m = ns.new("ShaderNodeMix"); m.data_type = "RGBA"
    if hasattr(fac, "links"): ls.new(fac, m.inputs[0])
    else: m.inputs[0].default_value = fac
    for i, v in ((6, a), (7, b)):
        if hasattr(v, "links"): ls.new(v, m.inputs[i])
        else: m.inputs[i].default_value = (*v, 1)
    return m.outputs[2]


def star_ramp(ns, ls, z):
    """Cyan at the top of the ring to violet at the bottom, as the studio's mark has always been coloured."""
    mr = node(ns, "ShaderNodeMapRange"); ls.new(z, mr.inputs[0])
    mr.inputs[1].default_value, mr.inputs[2].default_value = -0.85, 1.0
    ramp = node(ns, "ShaderNodeValToRGB"); ls.new(mr.outputs[0], ramp.inputs[0])
    e = ramp.color_ramp.elements
    e[0].position, e[0].color = 0.0, (0.46, 0.05, 1.0, 1)
    e[1].position, e[1].color = 1.0, (0.06, 0.90, 1.0, 1)
    x = e.new(0.52); x.color = (0.05, 0.20, 1.0, 1)
    ramp.color_ramp.interpolation = "B_SPLINE"
    return ramp.outputs[0]


def passed(ns, ls, y):
    """How long ago the light passed this place: film.pulse_time, for the shader."""
    M = lambda op, a, b=None: math_node(ns, ls, op, a, b)
    u = M("SUBTRACT", 0.5, M("DIVIDE", y, F.LENGTH))
    on = M("MULTIPLY", M("POWER", M("MAXIMUM", M("DIVIDE", M("SUBTRACT", u, F.U0), 1 - F.U0), 0.0), 1 / F.RUSH), F.T_READ - F.T_PART)
    off = M("MULTIPLY", M("POWER", M("MAXIMUM", M("DIVIDE", M("SUBTRACT", F.U0, u), F.U0), 0.0), 1 / F.RUSH_BACK), F.BACK)
    return M("SUBTRACT", M("SUBTRACT", prop(ns, "clock"), F.T_PART), M("ADD", on, off))


def mat_seam():
    """The light shut in between the two chains. It leaks out along the groove, and goes where they part."""
    m, ns, ls = material("seam"); m.cycles.emission_sampling = "NONE"
    M = lambda op, a, b=None: math_node(ns, ls, op, a, b)
    out = node(ns, "ShaderNodeOutputMaterial"); geo = node(ns, "ShaderNodeNewGeometry")
    sep = node(ns, "ShaderNodeSeparateXYZ"); ls.new(geo.outputs["Position"], sep.inputs[0])
    d = passed(ns, ls, sep.outputs["Y"]); near = smooth(ns, ls, d, -0.22, 0.0)
    em = ns.new("ShaderNodeEmission"); ls.new(blend(ns, ls, near, (1.0, 0.60, 0.20), (1.0, 0.78, 0.48)), em.inputs[0])
    ls.new(M("MULTIPLY", prop(ns, "level"), M("ADD", 1.0, M("MULTIPLY", near, 1.6))), em.inputs[1])
    mix = ns.new("ShaderNodeMixShader"); ls.new(M("LESS_THAN", d, 0.045), mix.inputs[0]); ls.new(ns.new("ShaderNodeBsdfTransparent").outputs[0], mix.inputs[1]); ls.new(em.outputs[0], mix.inputs[2])
    ls.new(mix.outputs[0], out.inputs[0])
    return m


def mat_strand():
    """Two chains. Wound together they are one thread of warm light. Where the light has passed they are cold metal, cyan at
    the top of the ring to violet at the bottom, and hot for a moment from the parting."""
    m, ns, ls = material("strand"); m.cycles.emission_sampling = "NONE"
    M = lambda op, a, b=None: math_node(ns, ls, op, a, b)
    out = node(ns, "ShaderNodeOutputMaterial")
    geo = node(ns, "ShaderNodeNewGeometry")
    sep = node(ns, "ShaderNodeSeparateXYZ"); ls.new(geo.outputs["Position"], sep.inputs[0])
    p = principled(ns, Metallic=1.0, Roughness=0.27, Coat_Weight=0.18, Coat_Roughness=0.05)
    d = passed(ns, ls, sep.outputs["Y"])
    shut = smooth(ns, ls, d, 0.02, 0.45, 1.0, 0.0)
    ls.new(blend(ns, ls, shut, blend(ns, ls, 0.03, star_ramp(ns, ls, sep.outputs["Z"]), (0.93, 0.95, 1.0)), (0.30, 0.10, 0.02)), p.inputs["Base Color"])
    ls.new(M("SUBTRACT", 1.0, M("MULTIPLY", shut, 0.8)), p.inputs["Metallic"])
    face = node(ns, "ShaderNodeLayerWeight", Blend=0.5).outputs["Facing"]
    round_ = M("ADD", 0.05, M("POWER", M("MAXIMUM", M("SUBTRACT", 1.25, M("MULTIPLY", M("POWER", face, 1.3), 1.15)), 0.0), 2.0))
    fork = M("EXPONENT", M("MULTIPLY", M("POWER", M("DIVIDE", M("SUBTRACT", d, 0.015), 0.050), 2.0), -1.0))
    e1 = ns.new("ShaderNodeEmission"); e1.inputs[0].default_value = (1.0, 0.345, 0.045, 1); ls.new(M("MULTIPLY", M("MULTIPLY", smooth(ns, ls, d, 0.0, 0.26, 1.0, 0.0), round_), prop(ns, "thread")), e1.inputs[1])
    e2 = ns.new("ShaderNodeEmission"); e2.inputs[0].default_value = (1.0, 0.74, 0.50, 1); ls.new(M("MULTIPLY", M("MULTIPLY", fork, round_), prop(ns, "spark")), e2.inputs[1])
    a1 = ns.new("ShaderNodeAddShader"); ls.new(e1.outputs[0], a1.inputs[0]); ls.new(e2.outputs[0], a1.inputs[1])
    a2 = ns.new("ShaderNodeAddShader"); ls.new(a1.outputs[0], a2.inputs[0]); ls.new(p.outputs[0], a2.inputs[1])
    ls.new(a2.outputs[0], out.inputs[0])
    return m


def mat_deep():
    """The strands' run on down the well: only light, revealed as far as the light has got."""
    m, ns, ls = material("strand: down the well"); m.cycles.emission_sampling = "NONE"
    M = lambda op, a, b=None: math_node(ns, ls, op, a, b)
    out = node(ns, "ShaderNodeOutputMaterial"); geo = node(ns, "ShaderNodeNewGeometry")
    sep = node(ns, "ShaderNodeSeparateXYZ"); ls.new(geo.outputs["Position"], sep.inputs[0]); y = sep.outputs["Y"]
    seen = M("LESS_THAN", y, prop(ns, "front"))
    fade = M("ADD", 0.30, M("MULTIPLY", M("EXPONENT", M("DIVIDE", M("SUBTRACT", F.along(0.0), y), 20.0)), 0.85))
    edge = M("MULTIPLY", M("EXPONENT", M("DIVIDE", M("SUBTRACT", y, prop(ns, "front")), 2.2)), 4.0)
    em = ns.new("ShaderNodeEmission"); ls.new(star_ramp(ns, ls, sep.outputs["Z"]), em.inputs[0])
    ls.new(M("MULTIPLY", M("ADD", fade, edge), M("MULTIPLY", prop(ns, "level"), 2.2)), em.inputs[1])
    mix = ns.new("ShaderNodeMixShader"); ls.new(seen, mix.inputs[0]); ls.new(ns.new("ShaderNodeBsdfTransparent").outputs[0], mix.inputs[1]); ls.new(em.outputs[0], mix.inputs[2])
    ls.new(mix.outputs[0], out.inputs[0])
    return m


def mat_end():
    """The light at the bottom of the well."""
    m, ns, ls = material("the light at the end"); m.cycles.emission_sampling = "NONE"
    M = lambda op, a, b=None: math_node(ns, ls, op, a, b)
    out = node(ns, "ShaderNodeOutputMaterial"); face = node(ns, "ShaderNodeLayerWeight", Blend=0.5).outputs["Facing"]
    em = ns.new("ShaderNodeEmission"); em.inputs[0].default_value = (0.13, 0.32, 1.0, 1)
    ls.new(M("MULTIPLY", M("POWER", M("SUBTRACT", 1.0, face), 5.0), prop(ns, "level")), em.inputs[1])
    add = ns.new("ShaderNodeAddShader"); ls.new(em.outputs[0], add.inputs[0]); ls.new(ns.new("ShaderNodeBsdfTransparent").outputs[0], add.inputs[1])
    ls.new(add.outputs[0], out.inputs[0])
    return m


def mat_metal():
    m, ns, ls = material("fittings: dark chrome")
    out = node(ns, "ShaderNodeOutputMaterial")
    p = principled(ns, Metallic=1.0, Roughness=0.20, Base_Color=(0.085, 0.09, 0.15, 1))
    ls.new(p.outputs[0], out.inputs[0])
    return m


def mat_glass():
    """Real glass to the lens; clear to every other ray, so the light inside gets out without noise."""
    m, ns, ls = material("tube: glass")
    out = node(ns, "ShaderNodeOutputMaterial")
    lp = node(ns, "ShaderNodeLightPath")
    g = node(ns, "ShaderNodeBsdfGlass", IOR=1.46, Roughness=0.0)
    t = node(ns, "ShaderNodeBsdfTransparent")
    a = math_node(ns, ls, "MAXIMUM", lp.outputs["Is Shadow Ray"], lp.outputs["Is Diffuse Ray"])
    b = math_node(ns, ls, "MAXIMUM", a, lp.outputs["Is Volume Scatter Ray"])
    c = math_node(ns, ls, "MAXIMUM", b, lp.outputs["Is Glossy Ray"])
    mix = node(ns, "ShaderNodeMixShader")
    ls.new(c, mix.inputs[0]); ls.new(g.outputs[0], mix.inputs[1]); ls.new(t.outputs[0], mix.inputs[2])
    ls.new(mix.outputs[0], out.inputs[0])
    return m


def mat_core(name, gain, milk=0.10, pale=0.0):
    """The light itself: the object's colour times its 'level'. Switched off it is a milk-white rod."""
    m, ns, ls = material(name)
    out = node(ns, "ShaderNodeOutputMaterial")
    info = node(ns, "ShaderNodeObjectInfo")
    at = node(ns, "ShaderNodeAttribute"); at.attribute_type = "OBJECT"; at.attribute_name = "level"
    st = math_node(ns, ls, "MULTIPLY", at.outputs["Fac"], gain)
    p = principled(ns, Roughness=0.5, Base_Color=(milk, milk, milk * 1.05, 1))
    # a tube is a round thing: hot and pale down the middle, deeper in colour towards its edge
    lw = node(ns, "ShaderNodeLayerWeight", Blend=0.5)
    edge = math_node(ns, ls, "POWER", lw.outputs["Facing"], 1.5)
    st = math_node(ns, ls, "MULTIPLY", st, math_node(ns, ls, "SUBTRACT", 1.32, math_node(ns, ls, "MULTIPLY", edge, 1.10)))
    hot = math_node(ns, ls, "MULTIPLY", math_node(ns, ls, "POWER", math_node(ns, ls, "SUBTRACT", 1.0, lw.outputs["Facing"]), 3.0), pale)
    tint = node(ns, "ShaderNodeMix"); tint.data_type = "RGBA"; ls.new(hot, tint.inputs[0])
    ls.new(info.outputs["Color"], tint.inputs[6]); tint.inputs[7].default_value = (0.92, 0.96, 1.0, 1)
    ls.new(tint.outputs[2], p.inputs["Emission Color"])
    ls.new(st, p.inputs["Emission Strength"])
    ls.new(p.outputs[0], out.inputs[0])
    return m


def mat_sky():
    """What is behind everything at the end: a cloud of indigo, violet and a little sea green, brightest behind the mark,
    black before the edges of the frame."""
    m, ns, ls = material("sky"); m.cycles.emission_sampling = "NONE"
    M = lambda op, a, b=None: math_node(ns, ls, op, a, b)
    out = node(ns, "ShaderNodeOutputMaterial")
    geo = node(ns, "ShaderNodeNewGeometry")
    sep = node(ns, "ShaderNodeSeparateXYZ"); ls.new(geo.outputs["Position"], sep.inputs[0])
    x, z = M("DIVIDE", sep.outputs["X"], 3.9), M("DIVIDE", M("ADD", sep.outputs["Z"], 0.22), 2.55)
    fall = M("POWER", M("DIVIDE", 1.0, M("ADD", 1.0, M("ADD", M("MULTIPLY", x, x), M("MULTIPLY", z, z)))), 1.9)
    def cloud(scale, off, detail=6.0, warp=0.7):
        mp = node(ns, "ShaderNodeMapping"); mp.inputs["Location"].default_value = off; mp.inputs["Scale"].default_value = (scale * 0.8, 1, scale)
        ls.new(geo.outputs["Position"], mp.inputs["Vector"])
        n = node(ns, "ShaderNodeTexNoise", Scale=1.0, Detail=detail, Roughness=0.56, Distortion=warp); ls.new(mp.outputs[0], n.inputs["Vector"]); return n.outputs[0]
    a = smooth(ns, ls, cloud(0.46, (3.1, 0.0, 1.7), 7.0, 1.0), 0.34, 0.68, 0.10, 1.0)
    b = smooth(ns, ls, cloud(0.30, (9.4, 0.0, 5.2)), 0.38, 0.62)
    c = smooth(ns, ls, cloud(0.40, (1.3, 0.0, 8.8)), 0.44, 0.66)
    col = blend(ns, ls, b, (0.0110, 0.0125, 0.105), (0.058, 0.0100, 0.125))
    col = blend(ns, ls, M("MULTIPLY", c, 0.85), col, (0.0035, 0.052, 0.090))
    em = ns.new("ShaderNodeEmission"); ls.new(col, em.inputs[0]); ls.new(M("MULTIPLY", M("MULTIPLY", fall, a), prop(ns, "level")), em.inputs[1])
    add = node(ns, "ShaderNodeAddShader"); tr = node(ns, "ShaderNodeBsdfTransparent")
    ls.new(em.outputs[0], add.inputs[0]); ls.new(tr.outputs[0], add.inputs[1]); ls.new(add.outputs[0], out.inputs[0])
    return m


def mat_haze(density):
    m, ns, ls = material("haze")
    out = node(ns, "ShaderNodeOutputMaterial")
    v = node(ns, "ShaderNodeVolumeScatter", Density=density, Anisotropy=0.35)
    v.inputs["Color"].default_value = (0.80, 0.84, 1.0, 1)
    ls.new(v.outputs[0], out.inputs["Volume"])
    return m


# ---- geometry ------------------------------------------------------------------------------------------------
def link(ob, col):
    col.objects.link(ob); return ob


def collection(name):
    c = bpy.data.collections.new(name); bpy.context.scene.collection.children.link(c); return c


def lathe(bm, profile, slot, seg=40):
    """Turn (x, r) points round the X axis."""
    rings = []
    for x, r in profile:
        if r <= 1e-7:
            rings.append([bm.verts.new((x, 0, 0))])
        else:
            rings.append([bm.verts.new((x, r * math.cos(F.TAU * i / seg), r * math.sin(F.TAU * i / seg))) for i in range(seg)])
    for a, b in zip(rings, rings[1:]):
        for i in range(seg):
            j = (i + 1) % seg
            if len(a) == 1: f = bm.faces.new((a[0], b[j], b[i]))
            elif len(b) == 1: f = bm.faces.new((a[i], a[j], b[0]))
            else: f = bm.faces.new((a[i], a[j], b[j], b[i]))
            f.material_index = slot; f.smooth = True


def rod(x0, x1, r, bev, steps=5):
    p = [(x0, 0)]
    p += [(x0 + bev - bev * math.cos(a), r - bev + bev * math.sin(a)) for a in [math.pi / 2 * i / steps for i in range(steps + 1)]]
    p += [(x1 - bev + bev * math.sin(a), r - bev + bev * math.cos(a)) for a in [math.pi / 2 * i / steps for i in range(steps + 1)]]
    return p + [(x1, 0)]


def half_rung_mesh(mats):
    bm = bmesh.new()
    s = F.R_HALF - R_STRAND
    lathe(bm, rod(0.018, s - 0.010, R_GLASS, 0.004), 0)
    lathe(bm, rod(0.021, s - 0.013, R_CORE, 0.002), 1, 24)
    lathe(bm, rod(-0.001, 0.019, 0.0150, 0.003), 2)
    lathe(bm, rod(s - 0.020, s + 0.006, 0.0150, 0.003), 2)
    me = bpy.data.meshes.new("half base pair"); bm.normal_update(); bm.to_mesh(me); bm.free()
    for m in mats: me.materials.append(m)
    return me


def tube_curve(name, pts, r, mat, res=10):
    cu = bpy.data.curves.new(name, "CURVE"); cu.dimensions = "3D"
    sp = cu.splines.new("POLY"); sp.points.add(len(pts) - 1)
    sp.points.foreach_set("co", [c for p in pts for c in (*p, 1.0)])
    cu.bevel_depth = r; cu.bevel_resolution = res; cu.use_fill_caps = True
    cu.twist_mode = "MINIMUM"
    cu.materials.append(mat)
    for s in cu.splines: s.use_smooth = True
    return bpy.data.objects.new(name, cu)


def trim(pts, cut):
    """The same path, shorter by 'cut' at each end."""
    def one(p):
        p, left = list(p), cut
        while len(p) > 2 and (p[1] - p[0]).length <= left:
            left -= (p[1] - p[0]).length; p.pop(0)
        p[0] = p[0] + (p[1] - p[0]).normalized() * left
        return p
    return one(one(pts)[::-1])[::-1]


def frame_x(d):
    """A rotation that carries +X onto d."""
    return Vector((1, 0, 0)).rotation_difference(Vector(d).normalized())


# ---- animation -----------------------------------------------------------------------------------------------
def bake(idb, path, values, t0=0):
    n = len(values)
    dims = len(values[0]) if hasattr(values[0], "__len__") else 0
    ad = idb.animation_data_create()
    if ad.action is None: ad.action = bpy.data.actions.new(idb.name)
    for i in range(max(1, dims)):
        fc = ad.action.fcurve_ensure_for_datablock(idb, path, index=i) if dims else ad.action.fcurve_ensure_for_datablock(idb, path)
        fc.keyframe_points.add(n)
        co = [0.0] * (2 * n)
        for k, v in enumerate(values):
            co[2 * k] = t0 + k; co[2 * k + 1] = v[i] if dims else v
        fc.keyframe_points.foreach_set("co", co)
        fc.keyframe_points.foreach_set("interpolation", [1] * n)
        fc.update()


def camera_pose(c):
    az, el = math.radians(c["az"]), math.radians(c["el"])
    back = Vector((math.sin(az) * math.cos(el), -math.cos(az) * math.cos(el), math.sin(el)))   # target -> camera
    right = Vector((0, 0, 1)).cross(back)
    right.normalize()
    up = back.cross(right)
    m = Matrix((right, up, back)).transposed()                                                 # looks down -Z
    q = (m.to_quaternion() @ Quaternion((0, 0, 1), math.radians(c["roll"])))
    return Vector((c["tx"], c["ty"], c["tz"])), q


def build():
    import cells
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    random.seed(7)
    M = dict(strand=mat_strand(), metal=mat_metal(), glass=mat_glass(), core=mat_core("tube: light", 4.2),
             word=mat_core("name: light", 5.6, pale=0.34), seam=mat_seam(), sky=mat_sky(), deep=mat_deep(), end=mat_end())
    T = [f / F.FPS for f in range(-1, F.FRAMES + 1)]

    # the sculpture
    metal = col = collection("Strands")
    ns = 2700
    u0, u1 = -0.022, 1.022      # both ends run on past the last pair and taper away to nothing
    for side, nm in ((1, "strand A"), (-1, "strand B")):
        us = [F.lerp(u0, u1, i / ns) for i in range(ns + 1)]
        o = link(tube_curve(nm, [F.strand(u, side) for u in us], R_STRAND, M["strand"], 12), col)
        thin = lambda u: max(0.02, math.sin(math.pi / 2 * min(1.0, (u - u0) / 0.022, (u1 - u) / 0.022)))
        o.data.splines[0].points.foreach_set("radius", [thin(u) for u in us])
        fr = list(range(-2, int(F.T_SET * F.FPS) + 1, 2))
        for key in ("clock", "thread", "spark"): o[key] = 0.0
        cells.morph(o, [[F.chain(u, side, f / F.FPS) for u in us] for f in fr], fr)
        bake(o, '["clock"]', T, -1); bake(o, '["thread"]', [F.lerp(1.7, 2.4, F.S(t, 0.9, 1.6)) * (1 - 0.75 * F.S(t, 2.1, 2.5)) for t in T], -1)
        bake(o, '["spark"]', [2.6 * F.S(t, F.T_PART, F.T_PART + 0.15) * (1 - 0.8 * F.S(t, 2.1, 2.5)) for t in T], -1)
        far = [F.lerp(0.012, -(F.WELL - F.along(0)) / F.LENGTH, i / 4200) for i in range(4201)]      # and on, down the well
        o = link(tube_curve(nm + ", on", [F.strand(u, side) for u in far], 0.019, M["deep"], 3), col); o["front"] = 0.0; o["level"] = 0.0
        bake(o, '["front"]', [F.well(t) for t in T], -1); bake(o, '["level"]', [F.well_level(t) for t in T], -1)
        bake(o, "hide_render", [0.0 if F.well_level(t) > 0.002 else 1.0 for t in T], -1)
    us = [F.lerp(u0, u1, i / 1500) for i in range(1501)]; fr = list(range(-2, int(F.T_READ * F.FPS) + 9, 3))
    o = link(tube_curve("the light between them", [F.strand(u, 1) for u in us], 0.0165, M["seam"], 4), col); o["clock"] = 0.0; o["level"] = 0.0
    def seam(u, t): q = F.sway(u, t); return (q[0], F.along(u), q[1])
    cells.morph(o, [[seam(u, f / F.FPS) for u in us] for f in fr], fr)
    bake(o, '["clock"]', T, -1); bake(o, '["level"]', [F.lerp(5.5, 8.0, F.S(t, 0.9, 1.6)) for t in T], -1); bake(o, "hide_render", [1.0 if t > F.T_READ + 0.12 else 0.0 for t in T], -1)
    col = collection("Base pairs")
    half = half_rung_mesh([M["glass"], M["core"], M["metal"]])
    seq = F.code()
    still = int(F.T_SET * F.FPS) + 1
    for k in range(F.N):
        u, tk = F.rung_u(k), F.pair_time(k)
        lv = [F.rung_level(k, t) for t in T]; hide = [1.0 if t < tk - 0.02 else 0.0 for t in T]
        ends = [(Vector(F.chain(u, 1, t)), Vector(F.chain(u, -1, t))) for t in T[:still]] + [(Vector(F.strand(u, 1)), Vector(F.strand(u, -1)))]
        for i, base in ((0, seq[k]), (1, F.PAIR.get(seq[k], "*"))):
            o = bpy.data.objects.new(f"pair {k:02d} {base}", half)
            o.rotation_mode = "QUATERNION"; pos, rot, big, last = [], [], [], None
            for e in ends:
                mid = (e[0] + e[1]) / 2; d = e[i] - mid; q = frame_x(d)
                if last and last.dot(q) < 0: q = -q
                last = q; pos.append(tuple(mid)); rot.append(tuple(q)); big.append((d.length / F.R_HALF,) * 3)
            bake(o, "location", pos, -1); bake(o, "rotation_quaternion", rot, -1); bake(o, "scale", big, -1)
            o.color = (*COL[base], 1); o["level"] = 0.0
            link(o, col); bake(o, '["level"]', lv, -1); bake(o, "hide_render", hide, -1)

    # the light at the bottom of the well
    bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=5, radius=0.42); me = bpy.data.meshes.new("the light at the end"); bm.to_mesh(me); bm.free()
    me.shade_smooth(); me.materials.append(M["end"])
    o = link(bpy.data.objects.new("the light at the end", me), col); o.location = (0, F.WELL, 0); o["level"] = 0.0
    bake(o, '["level"]', [F.end_level(t) for t in T], -1)

    # the name
    col = collection("Name")
    for w in F.wordmark():
        big = w["kind"] == "big"
        pts = [Vector((x, w["y"], z)) for x, z in w["pts"]]
        rg, rc = (0.0180, 0.0094) if big else (0.0098, 0.0052)
        g = tube_curve("name glass", pts, rg, M["glass"], 8)
        c = tube_curve("name light", trim(pts, 0.005), rc, M["word"], 6)
        c.color = (0.50, 0.76, 1.0, 1) if big else (0.30, 0.60, 1.0, 1)
        c["level"] = 0.0
        # glass shows a rod 1.46 times as wide as it is, and mirrors its ends. Once the name stands still that would be seen:
        # from the lock on, a plain rod of the width that the glass showed
        q = tube_curve("name light, plain", trim(pts, 0.005), rc * 1.46, M["word"], 8); q.color = c.color; q["level"] = 0.0
        for o in (g, c): link(o, col); bake(o, "hide_render", [0.0 if F.T_NAME <= t < F.T_LOCK - 1e-6 else 1.0 for t in T], -1)
        link(q, col); bake(q, "hide_render", [1.0 if t < F.T_LOCK - 1e-6 else 0.0 for t in T], -1)
        for o in (c, q): bake(o, '["level"]', [F.stroke_level(w["rank"], w["n"], t) for t in T], -1)

    # behind it all
    col = collection("Space")
    me = bpy.data.meshes.new("sky"); me.from_pydata([(-45, 0, -30), (45, 0, -30), (45, 0, 30), (-45, 0, 30)], [], [(0, 1, 2, 3)]); me.materials.append(M["sky"])
    o = link(bpy.data.objects.new("sky", me), col); o.location = (0, 30, 0); o["level"] = 0.0
    bake(o, '["level"]', [F.sky_level(t) for t in T], -1)
    me = bpy.data.meshes.new("haze"); bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1.0); bm.to_mesh(me); bm.free()
    me.materials.append(mat_haze(0.010))
    o = bpy.data.objects.new("haze", me); o.scale = (30, 46, 17); o.location = (0, 5, 0)
    link(o, col)

    # lamps, all out of the lens's sight
    def area(name, size, loc, aim, colr, power, only=None):
        la = bpy.data.lights.new(name, "AREA"); la.shape = "RECTANGLE"; la.size, la.size_y = size
        if callable(colr): bake(la, "color", [colr(t) for t in T], -1)
        else: la.color = colr
        o = bpy.data.objects.new(name, la); o.location = loc
        o.rotation_mode = "QUATERNION"
        o.rotation_quaternion = (Vector(aim) - Vector(loc)).to_track_quat("-Z", "Y")
        o.visible_camera = False; o.visible_volume_scatter = False
        if only: o.light_linking.receiver_collection = only
        bake(la, "energy", [power(t) if callable(power) else power for t in T], -1)
        return link(o, col)
    up = lambda t: F.S(t, *F.LAMPS)
    turn = lambda cold, warm: (lambda t: tuple(F.lerp(a, b, F.living(t)) for a, b in zip(cold, warm)))
    area("strip overhead", (16, 0.5), (-1.6, 0, 4.2), (0, 0, 0), turn((0.75, 0.90, 1.0), (0.70, 1.0, 0.88)), lambda t: 280 * (1 - 0.6 * up(t)))
    area("rim violet", (16, 0.8), (3.5, 0, 1.5), (0, 0, 0), turn((0.45, 0.16, 1.0), (0.80, 0.26, 0.55)), lambda t: 260 * (1 - 0.5 * up(t)))
    area("front sheet", (38, 30), (0, -17, 1.0), (0, 0, 0), (0.86, 0.94, 1.0), lambda t: 21000 * up(t), metal)
    area("front edge", (14, 5), (-7.0, -12, 9.0), (0, 0, 0), (1.0, 1.0, 1.0), lambda t: 6000 * up(t), metal)

    rim = lambda p: (lambda t: p * (0.12 + 0.88 * up(t)))
    area("back left", (9, 14), (-15, 15, 2.5), (0, -2, 0), (0.45, 0.92, 1.0), rim(5200), metal)
    area("back right", (9, 14), (15, 15, 2.5), (0, -2, 0), (0.55, 0.45, 1.0), rim(5200), metal)
    area("back top", (20, 8), (0, 15, 13), (0, -2, 0), (0.40, 0.95, 1.0), rim(5200), metal)
    area("back low", (18, 7), (0, 11, -2.9), (0, 4, 4), (0.60, 0.25, 1.0), rim(5200 * 0.55), metal)

    w = bpy.data.worlds.new("dark"); sc.world = w; w.use_nodes = True
    ns, ls = w.node_tree.nodes, w.node_tree.links
    bg = ns.get("Background") or ns.new("ShaderNodeBackground")
    tc = ns.new("ShaderNodeTexCoord"); sp = ns.new("ShaderNodeSeparateXYZ"); ls.new(tc.outputs["Generated"], sp.inputs[0]); up_ = sp.outputs["Z"]
    alive = ns.new("ShaderNodeValue"); alive.name = "living"
    M_ = lambda op, a, b=None: math_node(ns, ls, op, a, b)
    # water: daylight a long way up, in slow beams
    mp = ns.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (3.2, 3.2, 0.55); ls.new(tc.outputs["Generated"], mp.inputs[0])
    nz = ns.new("ShaderNodeTexNoise"); nz.inputs["Detail"].default_value = 2.0; nz.inputs["Scale"].default_value = 1.0; ls.new(mp.outputs[0], nz.inputs["Vector"])
    lit = M_("MULTIPLY", M_("EXPONENT", M_("MULTIPLY", M_("SUBTRACT", up_, 0.75), 2.3)), smooth(ns, ls, nz.outputs[0], 0.34, 0.68, 0.45, 1.25))
    water = blend(ns, ls, lit, (0.0004, 0.0022, 0.0036), (0.0065, 0.062, 0.050))
    # and a warm light far off in it, the way the thread leads
    dp = ns.new("ShaderNodeVectorMath"); dp.operation = "DOT_PRODUCT"; ls.new(tc.outputs["Generated"], dp.inputs[0]); dp.inputs[1].default_value = (0.0, -0.985, 0.17)
    ad = ns.new("ShaderNodeMix"); ad.data_type = "RGBA"; ad.blend_type = "ADD"; ad.inputs[7].default_value = (0.150, 0.058, 0.0105, 1); ls.new(water, ad.inputs[6])
    ls.new(M_("MULTIPLY", M_("EXPONENT", M_("MULTIPLY", M_("SUBTRACT", dp.outputs["Value"], 1.0), 5.0)), smooth(ns, ls, nz.outputs[0], 0.30, 0.70, 0.6, 1.2)), ad.inputs[0]); water = ad.outputs[2]
    # and space: a band of light round the middle
    band = M_("EXPONENT", M_("MULTIPLY", M_("ABSOLUTE", M_("SUBTRACT", up_, 0.03)), -4.5))
    n2 = ns.new("ShaderNodeTexNoise"); n2.inputs["Detail"].default_value = 6.0; n2.inputs["Scale"].default_value = 2.1; n2.inputs["Distortion"].default_value = 0.9; ls.new(tc.outputs["Generated"], n2.inputs["Vector"])
    n3 = ns.new("ShaderNodeTexNoise"); n3.inputs["Detail"].default_value = 3.0; n3.inputs["Scale"].default_value = 1.3; ls.new(tc.outputs["Generated"], n3.inputs["Vector"])
    space = blend(ns, ls, M_("MULTIPLY", band, smooth(ns, ls, n2.outputs[0], 0.34, 0.70, 0.12, 1.0)), (0.0008, 0.0006, 0.0050),
                  blend(ns, ls, smooth(ns, ls, n3.outputs[0], 0.40, 0.62), (0.0040, 0.0110, 0.046), (0.0170, 0.0036, 0.046)))
    ls.new(blend(ns, ls, alive.outputs[0], space, water), bg.inputs[0]); bg.inputs[1].default_value = 1.0
    bake(w.node_tree, 'nodes["living"].outputs[0].default_value', [F.living(t) for t in T], -1)

    cells.build(T)

    # the camera
    cam = bpy.data.cameras.new("camera"); co = bpy.data.objects.new("camera", cam)
    sc.collection.objects.link(co); sc.camera = co
    txt = bpy.data.texts.new("hypocycloid_lens.osl"); txt.write(open(os.path.join(HERE, "lens.osl")).read())
    cam.type = "CUSTOM"; cam.custom_mode = "INTERNAL"; cam.custom_shader = txt
    import cycles.osl as osl
    ok = osl.update_custom_camera_shader(cam, lambda lv, msg: print("OSL", lv, msg))
    print("LENS", ok, list(cam.cycles_custom.keys()))
    C = [F.camera(t) for t in T]
    pose = [camera_pose(c) for c in C]
    qs = []
    for _, q in pose:
        if qs and qs[-1].dot(q) < 0: q = -q
        qs.append(q)
    co.rotation_mode = "QUATERNION"
    bake(co, "location", [tuple(p) for p, _ in pose], -1)
    bake(co, "rotation_quaternion", [tuple(q) for q in qs], -1)
    for key, get in (("HalfHeight", lambda c: c["h"]), ("InvDistance", lambda c: c["w"]), ("FocusOffset", lambda c: c["focus"]),
                     ("Iris", lambda c: c["iris"]), ("ShiftY", lambda c: c["shift_y"])):
        bake(cam, f'cycles_custom["{key}"]', [get(c) for c in C], -1)
    return sc


def settings(sc, w=1920, h=1080, spp=128, denoise=True, blur=True, thr=0.01):
    p = bpy.context.preferences.addons["cycles"].preferences
    p.compute_device_type = "OPTIX"; p.get_devices()
    for d in p.devices: d.use = d.type == "OPTIX"
    r = sc.render; r.engine = "CYCLES"; cy = sc.cycles; cy.device = "GPU"
    r.resolution_x, r.resolution_y, r.resolution_percentage = w, h, 100
    sc.frame_start, sc.frame_end, r.fps = 0, F.FRAMES - 1, F.FPS
    cy.samples = spp; cy.use_adaptive_sampling = thr > 0; cy.adaptive_threshold = max(thr, 0.0001); cy.adaptive_min_samples = min(spp, 24)
    cy.use_denoising = denoise; cy.denoiser = "OPENIMAGEDENOISE"; cy.denoising_use_gpu = True
    cy.denoising_input_passes = "RGB_ALBEDO_NORMAL"; cy.denoising_prefilter = "FAST" if spp < 64 else "ACCURATE"
    cy.max_bounces = 8; cy.diffuse_bounces = 2; cy.glossy_bounces = 4; cy.transmission_bounces = 8
    cy.volume_bounces = 0; cy.transparent_max_bounces = 48
    cy.caustics_reflective = cy.caustics_refractive = False
    cy.sample_clamp_indirect = 8.0; cy.sample_clamp_direct = 0.0; cy.use_light_tree = True
    cy.filter_width = 1.4
    r.use_motion_blur = blur; r.motion_blur_shutter = 1.0      # 1/60 s: the blur of a film camera, twice as often
    r.use_persistent_data = True
    sc.view_settings.view_transform = "AgX"
    im = r.image_settings; im.file_format = "OPEN_EXR"; im.color_mode = "RGB"; im.color_depth = "16"; im.exr_codec = "ZIP"
    r.use_file_extension = True
