"""The flat marks, drawn from the same geometry as the sculpture: full, small, and with the name; for dark and for light."""
import math, os, sys
import film as F
INK = {"dark": {"C": "#27D3F5", "G": "#3C78FF", "A": "#9A5BFF", "T": "#D3DAFF", "*": "#FFFFFF", "word": "#F2F6FF", "g": ("#4BEBF2", "#4A8DFF", "#9A5BFF")},
       "light": {"C": "#0FA9D6", "G": "#2453E6", "A": "#7A35F0", "T": "#93A0E6", "*": "#1B1464", "word": "#16104F", "g": ("#12B7CF", "#2A5CF0", "#6A22E0")}}
n = lambda v: ("%.4f" % v).rstrip("0").rstrip(".") if abs(v) > 5e-5 else "0"
pt = lambda p: n(p[0]) + " " + n(-p[1])


def smooth(pts, closed=False):
    """A cubic path through points, by Catmull-Rom."""
    d = "M" + pt(pts[0]); m = len(pts); seg = m if closed else m - 1
    for i in range(seg):
        g = (lambda k: pts[k % m]) if closed else (lambda k: pts[min(m - 1, max(0, k))])
        a, b, c, e = g(i - 1), g(i), g(i + 1), g(i + 2)
        d += "C" + pt((b[0] + (c[0] - a[0]) / 6, b[1] + (c[1] - a[1]) / 6)) + " " + pt((c[0] - (e[0] - b[0]) / 6, c[1] - (e[1] - b[1]) / 6)) + " " + pt(c)
    return d + ("Z" if closed else "")


def arms():
    """The strands' path as ten arcs from cusp to cusp, so every cusp is truly sharp."""
    out, step = [], 4 * math.pi / 5
    for k in range(5):
        a = [F.xz(k * step + step * i / 16, 1) for i in range(17)]
        out.append(smooth(a))
    return "".join(out)


def star():
    """The five-cusped hypocycloid the base pairs are all tangent to."""
    d = ""
    for k in range(5):
        a = []
        for i in range(13):
            t = (k + i / 12) * F.TAU / 5; a.append((-(4 * math.sin(t) - math.sin(4 * t)) / 5, (4 * math.cos(t) + math.cos(4 * t)) / 5))
        s = smooth(a); d += s if k == 0 else s[s.index("C"):]
    return d + "Z"


def pairs(c, w):
    by = {}
    for k, b in enumerate(F.code()):
        th = F.theta(F.rung_u(k)); p, q = F.xz(th, 1), F.xz(th, -1); m = ((p[0] + q[0]) / 2, (p[1] + q[1]) / 2)
        for e, col in ((p, b), (q, F.PAIR.get(b, "*"))):
            u = [(e[j] - m[j]) for j in (0, 1)]
            by.setdefault(c[col], []).append("M" + pt((m[0] + u[0] * .035, m[1] + u[1] * .035)) + "L" + pt((m[0] + u[0] * .97, m[1] + u[1] * .97)))
    return "".join(f'<path stroke="{k}" d="{"".join(v)}"/>' for k, v in by.items())


def grad(c):
    a, b, d = c["g"]
    return f'<defs><linearGradient id="g" gradientUnits="userSpaceOnUse" x1="0" y1="-1" x2="0" y2=".82"><stop stop-color="{a}"/><stop offset=".5" stop-color="{b}"/><stop offset="1" stop-color="{d}"/></linearGradient></defs>'


def name(c):
    big = "".join("M" + "L".join(pt(p) for p in s["pts"]) for s in F.wordmark() if s["kind"] == "big")
    small = "".join("M" + "L".join(pt(p) for p in s["pts"]) for s in F.wordmark() if s["kind"] == "small")
    return f'<g stroke="{c["word"]}"><path stroke-width=".038" d="{big}"/><path stroke-width=".021" d="{small}"/></g>'


def svg(box, body, title):
    x, y, w, h = box
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{x} {y} {w} {h}" width="{round(w * 400)}" height="{round(h * 400)}" role="img" aria-label="{title}">'
            f'<title>{title}</title>{body}</svg>\n')


def full(c): return grad(c) + f'<g fill="none"><g stroke-width=".0185">{pairs(c, 0)}</g><path stroke="url(#g)" stroke-width=".05" stroke-linecap="round" stroke-linejoin="round" d="{arms()}"/></g>'
def small(c): return grad(c) + f'<path fill="url(#g)" fill-opacity=".34" d="{star()}"/><path fill="none" stroke="url(#g)" stroke-width=".115" stroke-linecap="round" stroke-linejoin="round" d="{arms()}"/>'


if __name__ == "__main__":
    OUT = sys.argv[1]
    for k, c in INK.items():
        open(os.path.join(OUT, f"mark-{k}.svg"), "w").write(svg((-1.06, -1.09, 2.12, 2.0), full(c), "Hypocycloid Studio mark"))
        open(os.path.join(OUT, f"mark-small-{k}.svg"), "w").write(svg((-1.09, -1.12, 2.18, 2.06), small(c), "Hypocycloid Studio mark"))
        open(os.path.join(OUT, f"lockup-{k}.svg"), "w").write(svg((-2.42, -1.2, 4.84, 3.56), full(c) + f'<g fill="none">{name(c)}</g>', "Hypocycloid Studio"))
    print({f: os.path.getsize(os.path.join(OUT, f)) for f in sorted(os.listdir(OUT)) if f.endswith(".svg")})
