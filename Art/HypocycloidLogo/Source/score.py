"""The sound of the film, made from the same numbers as the picture.
It begins under water, with a heartbeat. Each base pair is a note as it lights: A, C and G are themselves, T is ti, the B;
together they are an A minor ninth. The first are warm wood, the later ones cold glass. While the strand runs on to
infinity a tone climbs that never gets any higher. Each letter tube hums out of tune by exactly as much as it hangs out of
line, so name and chord come true together."""
import sys, math
import numpy as np
from scipy import signal
import soundfile as sf
import film as F

SR = 48000
N = int(F.DUR * SR)
rng = np.random.default_rng(5)
t = np.arange(N) / SR
dry, wet = np.zeros((N, 2)), np.zeros((N, 2))          # wet goes to the echo
NOTE = {"A": 220.0, "C": 261.626, "G": 391.995, "T": 246.942, "*": 440.0}
S = np.vectorize(F.S)


def pan(x, p):
    a = (np.clip(p, -1, 1) + 1) * math.pi / 4
    return np.stack([x * np.cos(a), x * np.sin(a)], 1) if np.isscalar(p) else np.stack([x * np.cos(a), x * np.sin(a)], 1)


def put(bus, at, x):
    i = int(at * SR)
    if i >= N: return
    n = min(len(x), N - i); bus[i:i + n] += x[:n]


def where(p, at):
    """Where a point of the set sits in the frame, left to right, and how near it is."""
    c = F.camera(at); az, el, ro = (math.radians(c[k]) for k in ("az", "el", "roll"))
    back = np.array([math.sin(az) * math.cos(el), -math.cos(az) * math.cos(el), math.sin(el)])
    r = np.cross([0, 0, 1], back); r /= np.linalg.norm(r); u = np.cross(back, r)
    r = r * math.cos(ro) + u * math.sin(ro)
    d = np.asarray(p) - np.array([c["tx"], c["ty"], c["tz"]])
    k = max(0.08, 1 - c["w"] * float(d @ back))
    return float(np.clip((d @ r) / k / (c["h"] * 1.78), -1, 1)), k


def glass(f, dur, bright):
    """A struck glass rod."""
    n = int(dur * SR); x = np.arange(n) / SR
    y = np.zeros(n)
    for ratio, amp, dec in ((1, 1.0, 1.0), (2.0, 0.22, .55), (2.756, 0.30 * bright, .30), (5.404, 0.16 * bright, .16), (8.933, 0.07 * bright, .09)):
        if f * ratio < 16000:
            y += amp * np.sin(2 * math.pi * f * ratio * x + rng.uniform(0, 6.28)) * np.exp(-x / (dec * dur * 0.30))
    y *= 1 - np.exp(-x / 0.0012)
    k = int(0.004 * SR); tick = rng.standard_normal(k) * np.exp(-np.arange(k) / (0.0009 * SR))
    y[:k] += 0.22 * bright * tick
    return y * np.minimum(1, (n - np.arange(n)) / (0.02 * SR))


def wood(f, dur):
    """The same note on something that grew."""
    n = int(dur * SR); x = np.arange(n) / SR; y = np.zeros(n)
    for ratio, amp, dec in ((1, 1.0, .26), (3.93, 0.20, .06), (9.2, 0.05, .025)):
        if f * ratio < 12000: y += amp * np.sin(2 * math.pi * f * ratio * x) * np.exp(-x / dec)
    return y * (1 - np.exp(-x / 0.0035)) * np.minimum(1, (n - np.arange(n)) / (0.02 * SR))


# --- the water, and what lives in it
band = lambda lo, hi, x: signal.sosfilt(signal.butter(2, [lo, hi], "bandpass", fs=SR, output="sos"), x, axis=0)
bed = band(70, 380, rng.standard_normal((N, 2))) * (1 + 0.35 * np.sin(2 * math.pi * 0.7 * t + np.array([[0.0], [1.9]])).T)
bed *= (S(t, 0, 0.30) * (1 - S(t, 0.9, 2.2)))[:, None]
dry += bed * 0.105; wet += bed * 0.05
for at, f, p, a in ((0.07, 420, -.6, .8), (0.21, 610, .5, .6), (0.27, 820, .7, .4), (0.52, 380, -.3, .7), (0.71, 560, -.8, .5), (0.93, 700, .4, .4), (1.22, 460, .8, .35)):
    k = int(0.075 * SR); z = np.arange(k) / SR                                             # a bubble
    y = np.sin(2 * math.pi * f * (z + 5.5 * z * z)) * np.exp(-z / 0.020) * (1 - np.exp(-z / 0.003))
    put(dry, at, pan(y, p) * 0.040 * a); put(wet, at, pan(y, p) * 0.070 * a)
for at, a in ((0.10, 1.0), (0.29, 0.66), (0.95, 0.70), (1.14, 0.46)):                    # and a heart
    k = int(0.5 * SR); z = np.arange(k) / SR
    y = np.sin(2 * math.pi * (47 * z + 26 * 0.035 * (1 - np.exp(-z / 0.035)))) * np.exp(-z / 0.105) * (1 - np.exp(-z / 0.004))
    put(dry, at, pan(y, 0.0) * 0.40 * a)

# --- the reading: every pair of the strand, as it lights
seq = F.code()
for k, b in enumerate(seq):
    u, at = F.rung_u(k), F.pair_time(k); far = u < F.U0
    nxt = F.pair_time(k + 1) if k + 1 < F.N else at + 0.05
    rate = 1 / max(1e-3, abs(nxt - at))
    p, near = where(F.middle(u, at + 0.10), at)
    cold = F.S(at, 0.75, 1.75)
    octave = 2 ** round(0.65 + 0.85 * math.cos(F.theta(u)) + 1.05 * cold)                # the coil's rise and fall is the tune's
    accent = 1.0 if k % 4 == 0 else 0.62                                                 # a letter every four bases
    lv = accent * (0.70 + 0.25 * u) * min(1.25, 1 / near ** 0.5) * min(1.0, 11.0 / rate) ** 0.60 * (0.40 if far else 1.0)
    f = NOTE[b] * octave
    if cold < 0.98: put(dry, at, pan(wood(f, 0.9), 0.55 * p) * lv * 0.21 * (1 - cold)); put(wet, at, pan(wood(f, 0.9), 0.35 * p) * lv * 0.13 * (1 - cold))
    if cold > 0.02:
        x = glass(f, 1.2 if b != "*" else 2.4, 0.35 + 0.60 * cold)
        put(dry, at, pan(x, 0.55 * p) * lv * 0.105 * cold); put(wet, at, pan(x, 0.35 * p) * lv * 0.150 * cold)
    if k % 4 == 0 and not far:                                                           # and its root, low and soft
        n = int(0.9 * SR); y = np.arange(n) / SR
        body = np.sin(2 * math.pi * NOTE[b] / 2 * y) * np.exp(-y / 0.22) * (1 - np.exp(-y / 0.004))
        put(dry, at, pan(body, 0.3 * p) * 0.085 * (0.5 + 0.6 * u))

T = F.T_LOCK

# --- the space: air and a held fifth, waking as the water goes
air = signal.sosfilt(signal.butter(2, [180, 1400], "bandpass", fs=SR, output="sos"), rng.standard_normal((N, 2)), axis=0)
wet += air * (0.020 * S(t, 0.7, 2.0) * (1 - 0.65 * S(t, T - 0.65, T)))[:, None]
for f, g, p in ((55.0, .105, 0), (82.41, .085, -.4), (110.0, .07, .4), (164.81, .030, -.7), (246.94, .016, .7)):
    trem = 1 + 0.16 * np.sin(2 * math.pi * (0.13 + 0.05 * p) * t + 3 * p)
    pad = np.sin(2 * math.pi * f * t + 0.25 * np.sin(2 * math.pi * 0.21 * t)) + 0.25 * np.sin(4 * math.pi * f * t)
    env = S(t, 0, 0.6) * (0.55 + 0.62 * S(t, 1.6, T - 0.3)) * (1 - 0.35 * S(t, T, T + 1.2)) * (1 - S(t, F.DUR - 0.9, F.DUR))
    dry += pan(pad * trem * env * g * 0.55, p * 0.6); wet += pan(pad * trem * env * g * 0.35, p)

# --- infinity: a tone that climbs for ever, octave over octave, and is on the note when it all folds flat
a, b = 2.30, T
rise = 2.0 * np.clip((t - a) / (b - a), 0, 1) ** 1.5
for o in range(-1, 8):
    f = 55.0 * 2 ** (o + rise)
    w = np.exp(-((np.log2(f) - math.log2(620.0)) / 1.25) ** 2)
    v = np.sin(2 * math.pi * np.cumsum(f) / SR + 1.7 * o) * w * S(t, a, b - 0.15) ** 1.3 * (1 - S(t, T - 0.004, T + 0.05))
    dry += pan(v, 0.55 * (-1) ** o) * 0.034; wet += pan(v, 0.8 * (-1) ** (o + 1)) * 0.060

# --- the camera: air moved by its own speed, measured from its own path
g = np.linspace(0, F.DUR, 1200)
pos = []
for s in g:
    c = F.camera(s); az, el = math.radians(c["az"]), math.radians(c["el"]); d = 1 / max(c["w"], 1 / F.D_WELL)      # the swing, not the pull back
    pos.append([c["tx"] + d * math.sin(az) * math.cos(el), c["ty"] - d * math.cos(az) * math.cos(el), c["tz"] + d * math.sin(el)])
sp = np.linalg.norm(np.gradient(np.array(pos), g, axis=0), axis=1)
sp = np.interp(t, g, signal.savgol_filter(sp, 81, 2)); sp = np.clip(sp / sp.max(), 0, 1)
noise = rng.standard_normal((N, 2)); out = np.zeros((N, 2))
bands = np.geomspace(140, 5200, 9)
for i, (lo, hi) in enumerate(zip(bands, bands[1:])):                                     # the faster, the brighter
    b = signal.sosfilt(signal.butter(2, [lo, hi], "bandpass", fs=SR, output="sos"), noise, axis=0)
    out += b * (np.exp(-((i / 7 - (0.08 + 0.82 * sp)) / 0.22) ** 2) * sp ** 1.7)[:, None] / (1 + 0.15 * i)
side = np.interp(t, g, np.gradient(np.radians([F.camera(s)["az"] for s in g]), g)); side = side / np.abs(side).max()
out *= np.stack([1 - 0.28 * side, 1 + 0.28 * side], 1)
dry += out * 0.20; wet += out * 0.13

# --- the name: one voice per tube, as far out of tune as it is out of line
chord = [110.0, 164.814, 220.0, 261.626, 329.628, 391.995, 493.883, 659.255]
w = np.interp(t, g, [F.camera(s)["w"] for s in g]) * F.D_WELL                                  # 1 with the wide lens, 0 at infinity
for s in F.wordmark():
    i, n = s["rank"], s["n"]
    t0 = F.stroke_time(i, n)
    f0 = chord[(i * 5) % len(chord)] * (1 if s["kind"] == "big" else 2)
    f = f0 * 2 ** (s["y"] / 6.0 * 0.85 * w)
    ph = 2 * math.pi * np.cumsum(f) / SR + rng.uniform(0, 6.28)
    v = np.sin(ph) + 0.32 * np.sin(2 * ph) + 0.12 * np.sin(3 * ph)
    env = S(t, t0, t0 + 0.30) * (0.60 + 0.80 * S(t, T - 0.65, T)) * np.where(t > T, np.exp(-(t - T) / 0.85), 1) * (1 - S(t, F.DUR - 0.8, F.DUR))
    x = float(np.mean([q[0] for q in s["pts"]])) / 2.2
    a = pan(v * env / f0 ** 0.28 * 0.105, 0.8 * x); dry += a * 0.55; wet += a * 0.55
    k = int(0.05 * SR); z = np.arange(k) / SR                                             # the tube strikes
    strike = (np.sin(2 * math.pi * 120 * z) * 0.5 + rng.standard_normal(k) * 0.6 * (np.sin(2 * math.pi * 120 * z) > 0.6)) * np.exp(-z / 0.014)
    strike = signal.sosfilt(signal.butter(1, 1800, "highpass", fs=SR, output="sos"), strike)
    put(dry, t0, pan(strike, 0.8 * x) * 0.050); put(dry, t0 + 0.09, pan(strike, 0.8 * x) * 0.030)

# --- the lock
n = int((F.DUR - T) * SR); z = np.arange(n) / SR
boom = np.sin(2 * math.pi * (55 * z + 34 * 0.05 * (1 - np.exp(-z / 0.05)))) * np.exp(-z / 0.62) * (1 - np.exp(-z / 0.003))
thud = signal.sosfilt(signal.butter(2, 260, "lowpass", fs=SR, output="sos"), rng.standard_normal(n)) * np.exp(-z / 0.045)
put(dry, T, pan(boom * 0.44 + thud * 0.34, 0.0)); put(wet, T, pan(boom * 0.12 + thud * 0.36, 0.0))
breath = band(900, 8500, rng.standard_normal((n, 2))) * (np.exp(-z / 0.23) * (1 - np.exp(-z / 0.010)))[:, None]        # the burst of light: air, let go
put(dry, T, breath * 0.050); put(wet, T, breath * 0.085)
for i, f in enumerate((220.0, 329.628, 440.0, 523.251, 783.991, 987.767, 1318.51, 1975.53)):
    x = glass(f, 3.0, 0.8); put(dry, T + 0.004 * i, pan(x, (-1) ** i * 0.09 * i) * 0.085 / (1 + 0.11 * i)); put(wet, T + 0.004 * i, pan(x, (-1) ** i * 0.12 * i) * 0.13 / (1 + 0.11 * i))
swell = signal.sosfilt(signal.butter(2, [900, 7000], "bandpass", fs=SR, output="sos"), rng.standard_normal((N, 2)), axis=0)
dry += swell * (0.055 * np.clip((t - (T - 0.60)) / 0.60, 0, 1) ** 3.0 * (t < T))[:, None]

# --- the echo of a large, dark place
m = int(2.6 * SR); z = np.arange(m) / SR
ir = np.zeros((m, 2))
for lo, hi, dec, amp in ((90, 400, .85, .8), (400, 1600, .78, 1.0), (1600, 5000, .50, .8), (5000, 12000, .26, .45)):
    ir += signal.sosfilt(signal.butter(2, [lo, hi], "bandpass", fs=SR, output="sos"), rng.standard_normal((m, 2)), axis=0) * (np.exp(-z / dec * 1.6) * amp)[:, None]
ir *= (1 - np.exp(-z / 0.012))[:, None]; ir /= np.sqrt((ir ** 2).sum(0))
echo = np.stack([signal.fftconvolve(wet[:, c], ir[:, c])[:N] for c in (0, 1)], 1)
d = int(0.022 * SR); echo = np.vstack([np.zeros((d, 2)), echo[:-d]])
mix = dry + 1.05 * echo
mix = signal.sosfilt(signal.butter(2, 28, "highpass", fs=SR, output="sos"), mix, axis=0)


def loudness(x):
    """Integrated loudness, ITU-R BS.1770 with gating."""
    b1, a1 = [1.53512485958697, -2.69169618940638, 1.19839281085285], [1.0, -1.69065929318241, 0.73248077421585]
    b2, a2 = [1.0, -2.0, 1.0], [1.0, -1.99004745483398, 0.99007225036621]
    y = signal.lfilter(b2, a2, signal.lfilter(b1, a1, x, axis=0), axis=0)
    h, l = int(0.1 * SR), int(0.4 * SR)
    p = np.array([(y[i:i + l] ** 2).mean(0).sum() for i in range(0, len(y) - l, h)]) + 1e-12
    db = -0.691 + 10 * np.log10(p); g1 = p[db > -70]; rel = -0.691 + 10 * np.log10(g1.mean()) - 10
    return -0.691 + 10 * np.log10(p[(db > -70) & (db > rel)].mean())


def limit(x, ceil=0.84):
    """A soft hand on the peaks."""
    env = np.abs(signal.resample_poly(x, 2, 1, axis=0)).max(1).reshape(-1, 2).max(1)[:len(x)]
    need = np.minimum(1, ceil / np.maximum(env, 1e-9))
    k = int(0.004 * SR); from scipy.ndimage import minimum_filter1d, uniform_filter1d
    return x * uniform_filter1d(minimum_filter1d(need, 2 * k + 1), 2 * k + 1)[:, None]


for _ in range(3): mix = limit(mix * 10 ** ((-16.0 - loudness(mix)) / 20))
fade = (1 - S(t, F.DUR - 0.55, F.DUR - 0.01))[:, None] * np.minimum(1, t / 0.008)[:, None]        # it goes out with the lights
mix = mix * fade
sf.write(sys.argv[1], mix, SR, subtype="PCM_24")
pk = 20 * np.log10(np.abs(signal.resample_poly(mix, 4, 1, axis=0)).max())
print("loudness %.1f LUFS, true peak %.1f dB" % (loudness(mix), pk))
for a in np.arange(0, F.DUR, 0.7):
    q = mix[int(a * SR):int((a + 0.7) * SR)]; print("%4.1fs  rms %.1f dB  L-R %.1f dB" % (a, 20 * np.log10(np.sqrt((q ** 2).mean()) + 1e-9), 20 * np.log10((np.sqrt((q[:, 0] ** 2).mean()) + 1e-9) / (np.sqrt((q[:, 1] ** 2).mean()) + 1e-9))))
if len(sys.argv) > 2:
    import cv2
    f, tt, Z = signal.spectrogram(mix.mean(1), SR, nperseg=4096, noverlap=3584)
    lf = np.geomspace(40, 16000, 420); Zi = np.stack([np.interp(lf, f, Z[:, i]) for i in range(Z.shape[1])], 1)
    d = 10 * np.log10(Zi + 1e-13); im = np.clip((d + 105) / 75, 0, 1)[::-1]
    im = cv2.applyColorMap((cv2.resize(im, (1500, 520)) * 255).astype(np.uint8), cv2.COLORMAP_MAGMA)
    for a in range(0, int(F.DUR) + 1): cv2.putText(im, f"{a}s", (int(a / F.DUR * 1500) + 3, 14), 0, .45, (255, 255, 255), 1); cv2.line(im, (int(a / F.DUR * 1500), 0), (int(a / F.DUR * 1500), 520), (90, 90, 90), 1)
    for hz in (55, 110, 220, 440, 880, 1760, 3520, 7040): y = int((1 - math.log(hz / 40) / math.log(400)) * 520); cv2.putText(im, str(hz), (3, y), 0, .4, (200, 255, 200), 1)
    cv2.imwrite(sys.argv[2], im)
