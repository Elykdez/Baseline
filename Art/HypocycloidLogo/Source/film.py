"""Hypocycloid Studio logo film: geometry of the mark and the choreography.
Pure Python + numpy, so the set (Blender), the grade and the score all read the same numbers.

A wheel 2/5 the size of its ring rolls inside it; the two ends of the wheel's diameter draw the same five-cusped
hypocycloid. Let the wheel also travel forward and the two ends draw the strands of a double helix, with the
diameters as its base pairs. From the side: DNA. Down the axis: the mark."""
import math
import numpy as np

FPS = 60
DUR = 6.0
FRAMES = int(round(FPS * DUR))

R_ORBIT, R_HALF = 0.6, 0.4      # wheel centre's orbit, half the wheel's diameter (ring radius 1)
LOOPS = 4                       # trips of the wheel round the ring: 6 turns of the helix
N = 73                          # base pairs: 72 spell the name, one is the key
LENGTH = 14.0
TAU = 2 * math.pi

NAME = "HYPOCYCLOID STUDIO"
BASES = "ACGT"                  # 00 01 10 11
PAIR = {"A": "T", "T": "A", "C": "G", "G": "C"}


def code():
    out = []
    for ch in NAME:
        b = ord(ch)
        out += [BASES[(b >> s) & 3] for s in (6, 4, 2, 0)]
    return out + ["*"]          # the key: carries no letter


def xz(th, side):
    """A strand's place in the ring (right, up); a cusp points straight up at th = 0."""
    x = R_ORBIT * math.cos(th) + side * R_HALF * math.cos(1.5 * th)
    y = R_ORBIT * math.sin(th) - side * R_HALF * math.sin(1.5 * th)
    return -y, x


def theta(u):
    return TAU * LOOPS * u


def along(u):
    """Along the strand: u = 0 is the far end, u = 1 the end that meets the camera."""
    return LENGTH * (0.5 - u)


def strand(u, side):
    x, z = xz(theta(u), side)
    return (x, along(u), z)


def rung_u(k):
    return (k + 0.5) / N


# --- time -----------------------------------------------------------------------------------------------------

def S(t, a, b):
    x = min(1.0, max(0.0, (t - a) / (b - a)))
    return x * x * x * (x * (6 * x - 15) + 10)


def lerp(a, b, x):
    return a + (b - a) * x


def light(t):
    """Black at both ends, so the film can sit between any two screens."""
    return S(t, 0.0, 0.16) * (1 - S(t, DUR - 0.34, DUR - 0.03))


T_PART = 0.40                   # the thread starts to part
T_READ = 2.42                   # and the light has run its whole length
T_LOCK = 3.75                   # everything lines up
H_END, SHIFT_END = 2.12, -0.585  # what the last frame holds: half its height, and how far below the axis it sits
T_NAME = 2.35                   # the letter tubes are there from here on
LAMPS = (2.70, 3.68)            # the studio lamps come up on the metal


# --- the thread -----------------------------------------------------------------------------------------------
# At first the two chains lie wound together as one thread. A light starts a quarter of the way along it and runs to both
# ends. Where it passes, the chains part with a pair alight between them, a plain ladder at first; then the ladder swings
# out from the axis to its orbit, and it is the wheel's own figure. Gently where it starts, and quicker as it goes.

U0, RUSH = 0.25, 1.85
BACK, RUSH_BACK = 1.15, 1.20    # the shorter way, to the far end
PLY, LAY, TURN = 0.0265, 10.5, -2.3  # wound up: how far each chain is from the middle of the thread, how tightly it is laid
                                # (radians a metre), and how much further round it is where it has only just come apart


def pulse(t):
    """The light, 0..1 along the strand."""
    return U0 + (1 - U0) * max(0.0, (t - T_PART) / (T_READ - T_PART)) ** RUSH


def pulse_time(u):
    if u >= U0:
        return T_PART + (T_READ - T_PART) * ((u - U0) / (1 - U0)) ** (1 / RUSH)
    return T_PART + BACK * ((U0 - u) / U0) ** (1 / RUSH_BACK)


def spring(d, rise):
    """0 to 1 in 'rise' seconds, a little too far, and back; exactly 1 after twice that."""
    if d <= 0:
        return 0.0
    if d >= 2 * rise:
        return 1.0
    z, w = 0.66, math.pi / rise * 0.92
    q = z / math.sqrt(1 - z * z)
    return 1 - math.exp(-d * w * q) * (math.cos(w * d) + q * math.sin(w * d)) * (1 - S(d, 1.2 * rise, 2 * rise))


def parted(u, t):
    """How far the chains have come apart at u, and how far out their middle has swung."""
    d, q = t - pulse_time(u), S(abs(u - U0) * LENGTH, 0.0, 3.0)
    return spring(d, lerp(0.40, 0.20, q)), spring(d - lerp(0.16, 0.07, q), lerp(0.62, 0.33, q))


T_SET = pulse_time(1.022) + 0.07 + 2 * 0.33      # from here on the sculpture no longer changes; only the lens does


def sway(u, t):
    """While it lives it moves with the water."""
    a, y = 0.045 * (1 - S(t, 1.1, 2.4)), along(u)
    return a * math.sin(1.15 * y - 4.2 * t + 0.6), a * 0.9 * math.sin(0.90 * y + 3.4 * t + 2.1)


def chain(u, side, t):
    """Where a chain is, at u, at time t."""
    p, o = parted(u, t); th, y = theta(u), along(u); shut = 1 - min(1.0, p)
    a = 0.5 * math.pi - 1.5 * th + TURN * shut                      # the way the pair points
    x = -o * R_ORBIT * math.sin(th) + side * p * R_HALF * math.cos(a)
    z = o * R_ORBIT * math.cos(th) + side * p * R_HALF * math.sin(a)
    r, b = side * PLY * shut, LAY * y + 1.6 * t                     # and in the thread
    dx, dz = sway(u, t)
    return x + r * math.cos(b) + dx, y, z + r * math.sin(b) + dz


def middle(u, t):
    """Halfway between the chains at u."""
    a, b = chain(u, 1, t), chain(u, -1, t)
    return tuple((p + q) / 2 for p, q in zip(a, b))


_READ = [pulse_time((k + 0.5) / N) + 0.045 for k in range(N)]


def pair_time(k):
    return _READ[k]


def living(t):
    """1: warm water, first light. 0: cold, exact."""
    return 1 - S(t, 0.75, 1.95)


def crowd_level(t):
    """The cells: all there is at first, then a glow a long way behind the strand, then gone."""
    return (1 - 0.62 * S(t, 0.45, 1.45)) * (1 - S(t, 1.55, 2.45))


# --- the end of it --------------------------------------------------------------------------------------------
# Down the axis the strand goes on for ever, star inside star, until the lens folds all of it flat.

WELL = 62.0                     # how far the chains run on behind the far end


def well(t):
    """How far down the light has run."""
    return lerp(along(0.0), WELL, S(t, T_READ - 0.30, T_READ + 0.30))


def well_level(t):
    return S(t, T_READ - 0.30, T_READ) * (1 - S(t, T_LOCK - 0.05, T_LOCK + 0.12))


def end_level(t):
    """The light at the bottom of the well. It arrives with the lock and is spent in it."""
    x = t - T_LOCK
    return 6.0 * S(t, 2.70, 3.05) if x < 0 else 6.0 * math.exp(-x / 0.055)


def rays(t):
    """Light thrown towards the lens through the star: put in when the film is developed."""
    x = t - T_LOCK
    return 0.16 * S(t, T_LOCK - 0.35, T_LOCK) if x < 0 else 0.30 * math.exp(-x / 0.26) * (1 - S(x, 0.5, 1.2))


def sky_level(t):
    return S(t, 2.45, 3.60) * (1 + 0.55 * math.exp(-max(0.0, t - T_LOCK) / 0.30) * (t >= T_LOCK))


def rung_level(k, t):
    d = t - _READ[k]
    if d < 0:
        return 0.0
    flash = lerp(13.0, 1.2, S(_READ[k], 1.95, 2.40))      # the last ones light right in front of the lens: gently
    lv = 1.0 * (1 - math.exp(-d / 0.02)) + flash * math.exp(-d / 0.09)
    lv *= 1 - 0.42 * S(t, T_LOCK - 0.60, T_LOCK)     # the front lamps are up: the tubes can sit back and keep their colour
    if t >= T_LOCK:
        lv += 5.0 * math.exp(-(t - T_LOCK) / 0.16)
    return lv


def stroke_time(i, n):
    return 2.80 + 0.62 * (i / max(1, n - 1)) + 0.05 * math.sin(i * 12.9898)


def stroke_level(i, n, t):
    """Letter tubes strike like fluorescents, left to right, while the lens still has them scattered."""
    d = t - stroke_time(i, n)
    if d < 0:
        return 0.0
    if d < 0.05:
        return 2.2
    if d < 0.09:
        return 0.08
    lv = 1.0 * (1 - math.exp(-(d - 0.09) / 0.06)) + 0.9 * math.exp(-(d - 0.09) / 0.10)
    if t >= T_LOCK:
        lv += 1.6 * math.exp(-(t - T_LOCK) / 0.18)
    return lv


# --- the camera -----------------------------------------------------------------------------------------------

D_WELL = 8.3                    # how far from the middle of the strand it stands when it looks down the axis
T_FOLD = 2.90                   # from here to the lock it backs away to infinity

def camera(t):
    """Target near the axis, where the camera stands round it, and the lens. It is one move: always further away, and
    round to the axis. w = 1/distance, so w = 0 is a camera infinitely far off, where there is no perspective."""
    lg, s = math.log, t - 0.40
    c = {}
    follow = pulse(t - 0.16 * S(t, 0.35, 0.80)) + 0.022 * S(s, 0.55, 1.25)       # just behind the place where the chains part
    u = lerp(follow, 0.5, S(s, 0.75, 1.75))
    c["ty"] = along(u)
    ride = 0.85 * (1 - S(s, 0.35, 1.50))                # early on the lens rides the coil itself, not its axis
    m = middle(u, t); c["tx"], c["tz"] = m[0] * ride, m[2] * ride
    c["az"] = -134 + 8 * S(t, -0.4, 1.0) + 28 * S(s, 0.0, 1.6) + 98 * S(s, 1.36, 2.50)
    c["el"] = 12 - 15 * S(s, 0.10, 1.4) + 9 * S(s, 1.35, 2.05) - 6 * S(s, 1.90, 2.52)
    c["roll"] = -12 + 12 * S(s, -0.1, 1.3) + 7 * S(s, 1.40, 2.00) - 7 * S(s, 1.95, 2.60)
    d = 1.22 * math.exp(lg(1.42 / 1.22) * S(t, -0.4, 1.0) + lg(3.15 / 1.42) * S(s, 0.35, 1.42) + lg(D_WELL / 3.15) * S(s, 1.40, 2.50))
    c["w"] = lerp(1 / d, 0.0, S(t, T_FOLD, T_LOCK))
    f = 0.40 + 0.055 * S(s, 0.35, 1.5)                  # half the height it sees at one metre
    c["h"] = f * d * math.exp(lg(H_END / (0.455 * D_WELL)) * S(t, T_FOLD, T_LOCK))
    c["shift_y"] = SHIFT_END * S(t, T_FOLD + 0.05, T_LOCK)
    if t > T_LOCK:                                      # it takes the blow, then drifts in, very slowly, to the end
        x = t - T_LOCK; c["h"] *= (1 - 0.014 * math.exp(-x / 0.11) * math.sin(x / 0.045)) * (1 - 0.028 * x / (DUR - T_LOCK))
    c["focus"] = 1.15 * (1 - S(t, 0.10, 0.56)) - 3.0 * S(s, 1.6, 2.20) + 3.0 * S(s, 2.15, 2.55)    # nothing is sharp at first
    c["iris"] = 0.062 - 0.012 * S(t, 0.10, 0.80) + 0.032 * S(s, 0.75, 1.35) - 0.066 * S(s, 1.72, 2.28)   # radius of the opening, metres; everything is sharp at last
    calm = 1 - S(s, 2.1, T_LOCK - 0.55)                 # a hand on the camera, until there is none
    c["tx"] += calm * 0.010 * c["h"] * (math.sin(2.9 * t + 0.4) + 0.6 * math.sin(6.1 * t))
    c["tz"] += calm * 0.012 * c["h"] * (math.sin(2.3 * t + 1.9) + 0.5 * math.sin(6.9 * t + 0.7))
    c["roll"] += calm * 0.3 * math.sin(1.9 * t)
    return c


def lens(t):
    """Camera's own axes at time t: target, right, up, back (target to camera), with the roll in."""
    c = camera(t); az, el, ro = (math.radians(c[k]) for k in ("az", "el", "roll"))
    b = np.array([math.sin(az) * math.cos(el), -math.cos(az) * math.cos(el), math.sin(el)])
    r = np.array([-b[1], b[0], 0.0]); r /= np.linalg.norm(r)
    u = np.cross(b, r)
    return c, np.array([c["tx"], c["ty"], c["tz"]]), r * math.cos(ro) + u * math.sin(ro), u * math.cos(ro) - r * math.sin(ro), b


def in_frame(t, sx, sy, depth):
    """The point seen at (sx, sy), in half heights from the middle of the frame, 'depth' beyond the target."""
    c, o, r, u, b = lens(t); k = 1 + depth * c["w"]
    return o + (r * sx + u * sy) * c["h"] * k - b * depth


# --- the name, in light tubes ---------------------------------------------------------------------------------
# Each stroke hangs at its own depth. Only from the axis, infinitely far away, do they add up to letters.

def _arc(cx, cy, r, a0, a1):
    n = max(8, int(abs(a1 - a0) / 4))
    return [(cx + r * math.cos(math.radians(a0 + (a1 - a0) * i / n)),
             cy + r * math.sin(math.radians(a0 + (a1 - a0) * i / n))) for i in range(n + 1)]


def _line(x0, y0, x1, y1):
    return [(x0, y0), (x1, y1)]


G = 0.072                       # the air between two tubes, of the cap height


def glyph(ch):
    """Strokes in a cap height of 1, and the advance width."""
    if ch == "H":
        return [_line(0, 0, 0, 1), _line(.70, 0, .70, 1), _line(G, .5, .70 - G, .5)], .70
    if ch == "Y":
        return [_line(0, 1, .37, .50), _line(.74, 1, .37 + G * .55, .50 + G * .75), _line(.37, .50 - G, .37, 0)], .74
    if ch == "P":
        return [_line(0, 0, 0, 1), _line(G, 1, .32, 1) + _arc(.32, .73, .27, 90, -90)[1:] + [(G, .46)]], .60
    if ch == "O":
        return [_arc(.5, .5, .5, 94, 266), _arc(.5, .5, .5, 86, -86)], 1.0
    if ch == "C":
        return [_arc(.5, .5, .5, 48, 176), _arc(.5, .5, .5, 184, 312)], .86
    if ch == "L":
        return [_line(0, 0, 0, 1), _line(G, 0, .50, 0)], .52
    if ch == "I":
        return [_line(0, 0, 0, 1)], 0.0
    if ch == "D":
        return [_line(0, 0, 0, 1), _line(G, 1, .30, 1) + _arc(.30, .5, .5, 90, -90)[1:] + [(G, 0)]], .80
    if ch == "S":
        top = _arc(.29, .735, .265, 38, 270)
        bot = _arc(.29, .235, .265, 90, -142)
        return [top[:-1] + [(.29, .4775)], [(.29 + .02, .4775)] + bot[2:]], .56
    if ch == "T":
        return [_line(0, 1, .70, 1), _line(.35, 1 - G, .35, 0)], .70
    if ch == "U":
        return [[(0, 1), (0, .34)] + _arc(.34, .34, .34, 180, 360)[1:] + [(.68, 1)]], .68
    raise KeyError(ch)


# optical spacing: two stems need more air than two bowls, and an open L or Y needs less
KERN = {"HY": 0.02, "YP": -0.03, "PO": -0.03, "OC": -0.06, "CY": -0.04, "YC": -0.07, "CL": 0.03, "LO": -0.12, "OI": 0.04, "ID": 0.12,
        "ST": -0.04, "TU": 0.02, "UD": 0.14, "DI": 0.06, "IO": 0.06}


def word(text, cap, track, base):
    """Centred on x = 0, standing on z = base."""
    placed, x = [], 0.0
    for ch, nxt in zip(text, text[1:] + " "):
        st, adv = glyph(ch)
        placed += [[(x + px * cap, base + py * cap) for px, py in s] for s in st]
        x += adv * cap + track + KERN.get(ch + nxt, 0.0) * cap
    w = x - track
    return [[(px - w / 2, py) for px, py in s] for s in placed], w


def wordmark():
    big, w1 = word("HYPOCYCLOID", 0.345, 0.172, -1.80)
    small, w2 = word("STUDIO", 0.150, 0.30, -2.185)
    rows = [("big", s) for s in big] + [("small", s) for s in small]
    out, n = [], len(rows)
    order = sorted(range(n), key=lambda i: (rows[i][0] == "small", rows[i][1][0][0]))
    rank = {i: r for r, i in enumerate(order)}
    for i, (kind, s) in enumerate(rows):
        depth = 11.0 * (((i * 0.6180339887) + 0.31) % 1.0) - 6.0      # -6 (near) .. +5 (far), golden-ratio spread
        out.append({"kind": kind, "pts": s, "y": depth, "rank": rank[i], "n": n})
    return out


if __name__ == "__main__":
    c = code()
    print("".join(c), {b: c.count(b) for b in "ACGT*"}, "strokes", len(wordmark()),
          "word x", min(p[0] for s in wordmark() for p in s["pts"]), max(p[0] for s in wordmark() for p in s["pts"]))
