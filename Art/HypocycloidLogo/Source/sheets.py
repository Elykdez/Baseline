"""The design sheets, drawn from the film's own geometry and finished frames:
python sheets.py ../Design [film.mp4]        (without the film: all but the storyboard)"""
import math, os, re, sys
import film as F
import marks as M

BG, INK, SOFT, FAINT = "#07053A", "#EEF2FF", "#B3B9EA", "#3A369A"
C, L = M.INK["dark"], M.INK["light"]
FONT = "Jost,'Century Gothic',Futura,'Segoe UI',sans-serif"
HERE = os.path.dirname(os.path.abspath(__file__))
r1 = lambda v: ("%.1f" % v).rstrip("0").rstrip(".")


# --- drawing --------------------------------------------------------------------------------------------------

def text(x, y, s, size=20, fill=SOFT, anchor="start", weight=400, more=""):
    s = s.replace("&", "&amp;").replace("<", "&lt;")
    return f'<text x="{r1(x)}" y="{r1(y)}" font-size="{size}" fill="{fill}" text-anchor="{anchor}" font-weight="{weight}"{more}>{s}</text>'


def line(pts, stroke, w, more=""):
    return f'<path d="M{"L".join(r1(x) + " " + r1(y) for x, y in pts)}" stroke="{stroke}" stroke-width="{w}"{more}/>'


def circle(x, y, r, stroke, w, fill="none", more=""):
    return f'<circle cx="{r1(x)}" cy="{r1(y)}" r="{r1(r)}" stroke="{stroke}" stroke-width="{w}" fill="{fill}"{more}/>'


def sheet(name, w, h, body, title, ground=BG):
    s = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img" aria-label="{title}"><title>{title}</title>'
         f'<rect width="{w}" height="{h}" fill="{ground}"/><g fill="none" stroke-linecap="round" stroke-linejoin="round" font-family="{FONT}">{body}</g></svg>\n')
    s = re.sub(r'(<text[^>]*)', lambda m: m.group(1) + ' stroke="none"', s)
    open(os.path.join(OUT, name + ".svg"), "w", encoding="utf-8", newline="\n").write(s)
    print(f"{name}.svg {len(s) / 1024:.0f} KB")


def logo(name, x, y, w, tag):
    """One of the flat logos, set in at a width. Its gradient needs a name of its own."""
    s = open(os.path.join(HERE, "..", "Flat", name + ".svg"), encoding="utf-8").read()
    box = re.search(r'viewBox="([^"]+)"', s).group(1); bw, bh = map(float, box.split()[2:])
    inner = re.sub(r"<title>.*?</title>", "", s[s.index(">") + 1:s.rindex("</svg>")]).replace('id="g"', f'id="{tag}"').replace("url(#g)", f"url(#{tag})")
    return f'<svg x="{r1(x)}" y="{r1(y)}" width="{r1(w)}" height="{r1(w * bh / bw)}" viewBox="{box}" stroke-linecap="butt" stroke-linejoin="miter">{inner}</svg>', w * bh / bw


def mix(a, b, t):
    p, q = (tuple(int(h[i:i + 2], 16) for i in (1, 3, 5)) for h in (a, b))
    return "#%02X%02X%02X" % tuple(round(u + (v - u) * t) for u, v in zip(p, q))


def tint(z):
    """The metal: cyan at the top of the ring, violet at the bottom."""
    a, b, d = C["g"]; t = (1 - z) / 2
    return mix(a, b, t * 2) if t < .5 else mix(b, d, min(1, t * 2 - 1))


# --- the figure: a wheel in a ring, pushed forward, seen down the axis ------------------------------------------

def figure():
    b, R, cy = "", 190, 262
    # the wheel
    cx, th0 = 270, 2.05; at = lambda p: (cx + p[0] * R, cy - p[1] * R)
    whole = [at(F.xz(F.TAU * 2 * i / 400, 1)) for i in range(401)]
    b += circle(cx, cy, R, SOFT, 1.5, more=' stroke-dasharray="2 7"') + line(whole, FAINT, 2)
    for side, col in ((1, C["g"][0]), (-1, C["g"][2])):
        b += line([at(F.xz(th0 * i / 60, side)) for i in range(61)], col, 5)
    o = at((-F.R_ORBIT * math.sin(th0), F.R_ORBIT * math.cos(th0))); p, q = at(F.xz(th0, 1)), at(F.xz(th0, -1))
    b += circle(*o, F.R_HALF * R, INK, 2, "#4A8DFF", ' fill-opacity=".16"') + line([p, o], C["C"], 5) + line([o, q], C["G"], 5)
    b += "".join(circle(*e, 8, "none", 0, INK) for e in (p, q)) + circle(*o, 4, "none", 0, INK)
    # pushed forward as it rolls
    ox, k, az, el = 800, 128, math.radians(38), math.radians(14); span = 3.0
    def see(x, y, z):
        X = y * math.cos(az) + x * math.sin(az); d = -y * math.sin(az) + x * math.cos(az)
        return ox + X * k, cy - (z * math.cos(el) - d * math.sin(el)) * k, d * math.cos(el) + z * math.sin(el)
    ths = lambda i, n: F.TAU * 1.75 * i / n; ys = lambda i, n: span * (i / n - .5); parts = []
    for i in range(0, 8):
        th, y = ths(i, 7), ys(i, 7); ring = [see(-F.R_ORBIT * math.sin(th) + F.R_HALF * math.cos(a), y, F.R_ORBIT * math.cos(th) + F.R_HALF * math.sin(a)) for a in (F.TAU * j / 40 for j in range(41))]
        parts.append((min(r[2] for r in ring) - 1, line([r[:2] for r in ring], SOFT, 1.2, ' opacity=".5"')))
    n = 33; code = F.code()
    for i in range(n + 1):
        th, y = ths(i, n), ys(i, n); (x1, z1), (x2, z2) = F.xz(th, 1), F.xz(th, -1); e, g = see(x1, y, z1), see(x2, y, z2); m = [(u + v) / 2 for u, v in zip(e, g)]; h = code[i]
        parts += [((e[2] + m[2]) / 2, line([e[:2], m[:2]], C[h], 5)), ((g[2] + m[2]) / 2, line([g[:2], m[:2]], C[F.PAIR[h]], 5))]
    for side in (1, -1):
        for i in range(0, 240, 3):
            seg = [(F.xz(ths(j, 240), side), ys(j, 240)) for j in range(i, i + 4)]; v = [see(x, y, z) for (x, z), y in seg]
            parts.append((sum(p[2] for p in v) / 4 + .05, line([p[:2] for p in v], tint(seg[1][0][1]), 9)))
    b += "".join(s for _, s in sorted(parts, key=lambda p: p[0]))
    # and down the axis
    s, h = logo("mark-dark", 1330 - 201, cy - 207, 402, "fig"); b += s
    for x, a, t in ((270, "Roll a wheel in a ring", "It is 2/5 the ring's size. Both ends of"), (800, "Push it forward", "The ends wind a double helix, and"), (1330, "Look down the axis", "All of it falls on one five-pointed")):
        b += text(x, 512, a, 28, INK, "middle", 500) + text(x, 546, t, 20, SOFT, "middle")
    for x, t in ((270, "its diameter draw the same star."), (800, "the diameters are its base pairs."), (1330, "figure: the hypocycloid.")):
        b += text(x, 572, t, 20, SOFT, "middle")
    sheet("figure", 1600, 612, b, "How a rolling wheel draws the DNA strand and the mark")


# --- the code: the strand spells the name ---------------------------------------------------------------------

def code():
    x0, w, cy, k = 58, 1484, 176, 104; b = ""; X = lambda u: x0 + u * w; seq = F.code(); parts = []
    for i, h in enumerate(seq):
        u = F.rung_u(i); (x1, z1), (x2, z2) = F.xz(F.theta(u), 1), F.xz(F.theta(u), -1); m = (z1 + z2) / 2; dep = lambda a, c: (a + c) / 2
        for x, z, col in ((x1, z1, C[h]), (x2, z2, C[F.PAIR.get(h, "*")])):
            parts.append((dep(x, (x1 + x2) / 2), line([(X(u), cy - z * k), (X(u), cy - m * k)], col, 7)))
    for side in (1, -1):
        for i in range(0, 720, 4):
            v = [(u := j / 720, *F.xz(F.theta(u), side)) for j in range(i, i + 5)]
            parts.append((sum(p[1] for p in v) / 5 + .03, line([(X(p[0]), cy - p[2] * k) for p in v], tint(v[2][2]), 9)))
    b += "".join(s for _, s in sorted(parts, key=lambda p: p[0]))
    for i, ch in enumerate(F.NAME):
        a, z = X(4 * i / F.N) + 5, X(4 * (i + 1) / F.N) - 5; mid = (a + z) / 2
        b += line([(a, 312), (z, 312)], FAINT, 2) + text(mid, 350, ch if ch != " " else "space", 30 if ch != " " else 18, INK, "middle", 500)
        for j in range(4):
            h = seq[4 * i + j]; b += text(X(F.rung_u(4 * i + j)), 376, h, 15, C[h], "middle", 500)
    b += text(X(F.rung_u(72)), 350, "key", 18, INK, "middle")
    x = x0 + 4
    for h, bits in zip(F.BASES, ("00", "01", "10", "11")):
        b += line([(x, 428), (x + 26, 428)], C[h], 9) + line([(x + 26, 428), (x + 52, 428)], C[F.PAIR[h]], 9) + text(x + 68, 435, f"{h} = {bits}, with {F.PAIR[h]}", 20); x += 270
    b += text(X(1), 435, "H is 01 00 10 00 in ASCII: C A G A", 20, SOFT, "end")
    sheet("code", 1600, 466, b, "The 73 base pairs spell Hypocycloid Studio, four to a letter")


# --- the letters: tubes at different depths -------------------------------------------------------------------

def letters():
    b, strokes, k = "", F.wordmark(), 262
    def row(cx, base, deg, scale):
        a = math.radians(deg); s = ""
        for t in sorted(strokes, key=lambda t: -t["y"]):
            far = (t["y"] + 6) / 11; pts = [(cx + (x * math.cos(a) + t["y"] * math.sin(a)) * scale, base - (z + 1.8) * scale) for x, z in t["pts"]]
            s += line(pts, mix(C["word"], C["g"][1], far * .75) if deg else C["word"], r1((.038 if t["kind"] == "big" else .021) * scale), ' stroke-linecap="butt"')
        return s
    rows = ((170, 9.0, "Nine degrees to the side"), (390, 2.6, "Nearly there"))
    for y, deg, t in rows: b += row(1010, y, deg, 200) + text(60, y - 20, t, 24, INK, weight=500)
    b += text(60, 180, "34 tubes, each hung at", 20) + text(60, 206, "a depth of its own", 20) + text(60, 400, "They fall into line as the", 20) + text(60, 426, "perspective drains away", 20)
    cx, base = 1010 - 0, 690; cap = .345 * k; x0, x1 = cx - 2.19 * k, cx + 2.19 * k
    for y in (base, base - cap): b += line([(x0 - 26, y), (x1 + 26, y)], FAINT, 1.5, ' stroke-dasharray="2 6"')
    b += row(cx, base, 0, k) + text(60, base - 60, "Down the axis", 24, INK, weight=500)
    b += text(60, base - 30, "One weight, 11% of the height.", 20) + text(60, base - 4, "A sliver of air between two", 20) + text(60, base + 22, "strokes: each is its own tube.", 20)
    sheet("letters", 1640, 836, b, "The name is 34 light tubes at different depths that line up only from the axis")


# --- the studies: which wheel ---------------------------------------------------------------------------------

def studies():
    kinds = ((.6, .4, 1.5, 2, "Wheel 2/5 of the ring", "Chosen: a star at any size, and"), (.4, .6, 2 / 3, 3, "3/5", "Ten points: too busy when small"),
             (1 / 3, 2 / 3, .5, 2, "2/3", "Three points: a tent, not a star"), (.8, .2, 4, 1, "1/5", "An empty ring: no middle, and"))
    more = ("room for the pairs inside", "", "", "the pairs are too short to read"); b = ""; R = 150
    for i, (o, h, w, turns, t, why) in enumerate(kinds):
        cx, cy = 215 + 390 * i, 190; T = F.TAU * turns
        def P(a, s): x, y = o * math.cos(a) + s * h * math.cos(w * a), o * math.sin(a) - s * h * math.sin(w * a); return cx - y * R, cy - x * R
        for j, base in enumerate(F.code()):
            a = j / F.N * T; p, q = P(a, 1), P(a, -1); m = ((p[0] + q[0]) / 2, (p[1] + q[1]) / 2); b += line([p, m], C[base], 1.8) + line([q, m], C[F.PAIR.get(base, "*")], 1.8)
        for s in (1, -1): b += line([P(j / 600 * T, s) for j in range(601)], INK if i else C["g"][0], 5 if i else 6, "" if i else ' stroke="#4BEBF2"')
        b += text(cx, 402, t, 26, INK, "middle", 500) + text(cx, 434, why, 19, SOFT, "middle") + (text(cx, 459, more[i], 19, SOFT, "middle") if more[i] else "")
    b = b.replace(' stroke="#4BEBF2" stroke-width="6" stroke="#4BEBF2"', ' stroke="#4BEBF2" stroke-width="6"')
    sheet("studies", 1600, 492, b, "Four wheels tried for the mark")


# --- the colours ----------------------------------------------------------------------------------------------

def colours():
    rows = (("Flat, on dark", ("on any deep blue or black",), ((BG, "ground"), (C["C"], "C"), (C["G"], "G"), (C["A"], "A"), (C["T"], "T"), (C["*"], "key"), (C["word"], "name")), C["g"]),
            ("Flat, on light", ("the same, deeper, to hold", "their own on white"), (("#FFFFFF", "ground"), (L["C"], "C"), (L["G"], "G"), (L["A"], "A"), (L["T"], "T"), (L["*"], "key"), (L["word"], "name")), L["g"]),
            ("Film: alive", ("amber water, gold chains,", "green membranes"), (("#071109", "water"), ("#41280A", "amber"), ("#275C45", "membrane"), ("#916134", "chain, shade"), ("#C38E53", "chain"), ("#E3B87E", "chain, lit")), None),
            ("Film: exact", ("ultramarine space,", "cold light"), (("#000022", "space"), ("#02012F", "sky"), ("#0D0845", "sky, lit"), ("#225FA8", "metal"), ("#5697D7", "metal, lit"), ("#9D6DDD", "violet light"), ("#D4DEF4", "white light")), None))
    b = ""
    for i, (t, why, sw, g) in enumerate(rows):
        y = 44 + 158 * i; b += text(56, y + 34, t, 26, INK, weight=500) + "".join(text(56, y + 64 + 24 * n, w, 19) for n, w in enumerate(why))
        for j, (col, use) in enumerate(sw):
            x = 420 + 134 * j; b += f'<rect x="{x}" y="{y}" width="120" height="74" rx="6" fill="{col}" stroke="{FAINT}" stroke-width="1"/>' + text(x, y + 98, col, 17, INK) + text(x, y + 120, use, 17)
        if g:
            x = 420 + 134 * 7 + 6; n = f"grad{i}"; b += (f'<defs><linearGradient id="{n}" x1="0" y1="0" x2="1" y2="0"><stop stop-color="{g[0]}"/><stop offset=".5" stop-color="{g[1]}"/><stop offset="1" stop-color="{g[2]}"/></linearGradient></defs>'
                 f'<rect x="{x}" y="{y}" width="200" height="74" rx="6" fill="url(#{n})"/>') + text(x, y + 98, "star, top to bottom", 17, INK) + text(x, y + 120, " ".join(g), 13)
    sheet("colours", 1600, 676, b, "The colours of the flat logos and of the film")


# --- how to place it ------------------------------------------------------------------------------------------

def placing():
    b, w = f'<rect x="800" width="800" height="650" fill="#FFFFFF"/>', 470
    for side, (x0, name, ink, soft, edge) in enumerate(((0, "dark", INK, SOFT, C["g"][1]), (800, "light", L["word"], "#4B4A86", L["g"][1]))):
        s, h = logo("lockup-" + name, x0 + 400 - w / 2, 56, w, "pl" + name); unit = w / 4.84; b += s
        # the drawing's own edges, and clear space of one cap height all round
        l, r, t, bt = x0 + 400 - 2.19 * unit, x0 + 400 + 2.19 * unit, 56 + (1.2 - 1.03) * unit, 56 + (1.2 + 2.2) * unit; c = .345 * unit
        b += f'<rect x="{r1(l - c)}" y="{r1(t - c)}" width="{r1(r - l + 2 * c)}" height="{r1(bt - t + 2 * c)}" stroke="{edge}" stroke-width="1.5" stroke-dasharray="3 6"/>'
        for px, py in ((l - c, bt), (r, t - c)): b += f'<rect x="{r1(px)}" y="{r1(py)}" width="{r1(c)}" height="{r1(c)}" fill="{edge}" fill-opacity=".35" stroke="none"/>'
        x = x0 + 128
        for px, n in ((96, "mark"), (48, "mark"), (32, "mark-small"), (20, "mark-small"), (16, "mark-small")):
            m, mh = logo(f"{n}-{name}", x - px / 2, 544 - px / 2 - 4, px, f"s{name}{px}"); b += m + text(x, 616, str(px), 18, soft, "middle"); x += 136
    b += text(400, 456, "Keep one letter height clear on every side", 20, SOFT, "middle") + text(1200, 456, "Under 48 pixels, use the small mark", 20, "#4B4A86", "middle")
    sheet("placing", 1600, 650, b, "Clear space round the logo and its smallest sizes")


# --- the storyboard -------------------------------------------------------------------------------------------

BEATS = ((21, "One golden thread,", "among living cells"), (36, "The first pair lights,", "and the chains part"), (62, "Gold turns to cold blue", "behind the light"), (92, "The camera draws back", ""),
         (130, "DNA, from the side", ""), (150, "Round towards the axis", ""), (163, "Down the axis:", "star inside star"), (196, "The name's tubes strike,", "still scattered"),
         (212, "Perspective drains away,", "and all of it folds flat"), (226, "Everything lines up,", "on the hit"), (300, "The mark and the name,", "all but still"), (350, "Lights out", ""))


def storyboard(path):
    import cv2, numpy as np
    from PIL import Image, ImageDraw, ImageFont
    cap, want, got, i = cv2.VideoCapture(path), {b[0] for b in BEATS}, {}, 0
    while True:
        ok, f = cap.read()
        if not ok: break
        if i in want: got[i] = cv2.cvtColor(cv2.resize(f, (608, 342), interpolation=cv2.INTER_AREA), cv2.COLOR_BGR2RGB)
        i += 1
    font = next((p for p in (r"C:\Windows\Fonts\GOTHIC.TTF", r"C:\Windows\Fonts\segoeui.ttf", "DejaVuSans.ttf") if os.path.exists(p)), "DejaVuSans.ttf")
    big, small = ImageFont.truetype(font, 25), ImageFont.truetype(font, 22); W, H, g = 608, 342, 24
    im = Image.new("RGB", (4 * W + 5 * g, 3 * (H + 104) + 2 * g), BG); d = ImageDraw.Draw(im)
    for n, (fr, a, b) in enumerate(BEATS):
        x, y = g + (n % 4) * (W + g), g + (n // 4) * (H + 104); im.paste(Image.fromarray(got[fr]), (x, y)); t = f"{fr / F.FPS:.2f}"
        d.text((x, y + H + 12), t, INK, big); d.text((x + 82, y + H + 14), a, SOFT, small)
        if b: d.text((x + 82, y + H + 44), b, SOFT, small)
    im.save(os.path.join(OUT, "storyboard.jpg"), quality=92, subsampling=0); print("storyboard.jpg", im.size)


if __name__ == "__main__":
    OUT = sys.argv[1]; os.makedirs(OUT, exist_ok=True)
    figure(); code(); letters(); studies(); colours(); placing()
    if len(sys.argv) > 2: storyboard(sys.argv[2])
