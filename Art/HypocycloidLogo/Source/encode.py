"""encode.py frames_dir score.wav out.mp4 [crf] [first last] [lead=seconds]  -> graded, colour-tagged H.264 with sound
lead puts the sound that much ahead of the picture, for a player that is late with it (0.08 for Unity)."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, torch, av, soundfile as sf
import torch.nn.functional as Fn
from fractions import Fraction
import grade as G, film as F
lead = sum(float(k[5:]) for k in sys.argv if k.startswith("lead=")); args = [k for k in sys.argv if not k.startswith("lead=")]
src, wav, out = args[1:4]; crf = args[4] if len(args) > 4 else "14"
a, b = (int(args[5]), int(args[6])) if len(args) > 6 else (0, F.FRAMES)
FPS = F.FPS


def yuv(y, seed):
    """BT.709, video range, chroma averaged down: done here so that no library guesses the matrix."""
    r, g, bl = y[0]
    Y = 0.2126 * r + 0.7152 * g + 0.0722 * bl
    U, V = (bl - Y) / 1.8556, (r - Y) / 1.5748
    c = Fn.avg_pool2d(torch.stack([U, V])[None], 2)[0]
    gen = torch.Generator(device=y.device).manual_seed(seed)
    dz = lambda t: torch.rand(t.shape, device=t.device, generator=gen) - 0.5
    Yq = (16 + 219 * Y); Uq = (128 + 224 * c[0]); Vq = (128 + 224 * c[1])
    return [(p + dz(p)).round().clamp(lo, hi).byte().cpu().numpy() for p, lo, hi in ((Yq, 16, 235), (Uq, 16, 240), (Vq, 16, 240))]


o = av.open(out, "w", options={"movflags": "+faststart"})
o.metadata["title"] = "Hypocycloid Studio"
f0 = G.load(os.path.join(src, "f%04d.exr" % a)); h, w = f0.shape[-2:]
v = o.add_stream("libx264", rate=FPS); v.width, v.height, v.pix_fmt = w, h, "yuv420p"
v.options = {"crf": crf, "preset": "slow", "tune": "film", "profile": "high", "g": str(FPS), "x264-params": "level=4.2:ref=4:bframes=0:vbv-maxrate=50000:vbv-bufsize=62500:colorprim=bt709:transfer=bt709:colormatrix=bt709:range=tv"}
# Level 4.2 is what every 1080p60 decoder takes. No B-frames: they are stored out of order, and a player that does not
# read the file's shift table (Unity on Windows) then guesses the times, and now and then stands still.
v.codec_context.color_primaries = 1; v.codec_context.color_trc = 1; v.codec_context.colorspace = 1; v.codec_context.color_range = 1
v.time_base = v.codec_context.time_base = Fraction(1, FPS)
snd, sr = sf.read(wav, dtype="float32")
snd = snd[int(a / FPS * sr):int(b / FPS * sr)]
s = o.add_stream("aac", rate=sr); s.bit_rate = 256000; s.layout = "stereo"
frames = (G.load(os.path.join(src, "f%04d.exr" % n)) for n in range(a, b))
for i, x in enumerate(frames):
    planes = yuv(G.develop(x, a + i, exposure=F.light((a + i) / FPS), rays=F.rays((a + i) / FPS)), a + i)
    fr = av.VideoFrame(w, h, "yuv420p")
    for p, d in zip(fr.planes, planes):
        buf = np.frombuffer(p, np.uint8).reshape(-1, p.line_size); buf[:d.shape[0], :d.shape[1]] = d
    fr.pts = i; fr.time_base = Fraction(1, FPS); fr.color_range = 1; fr.colorspace = 1
    for p in v.encode(fr): o.mux(p)
# An AAC file opens with 1024 samples of the coder's own run-up. They take the place of the first 21 ms, which are
# silent, so sound and picture both start at nought and need no shift table either.
cut = 1024 + int(lead * sr)
snd = np.pad(snd, ((0, cut - 1024), (0, 0)))[cut:]
snd[:240] *= np.linspace(0, 1, 240, dtype=np.float32)[:, None]
for i in range(0, len(snd), 1024):
    k = snd[i:i + 1024]
    fr = av.AudioFrame.from_ndarray(np.ascontiguousarray(k.T), format="fltp", layout="stereo"); fr.sample_rate = sr; fr.pts = i + 1024; fr.time_base = Fraction(1, sr)
    for p in s.encode(fr): o.mux(p)
for st in (v, s):
    for p in st.encode(None): o.mux(p)
o.close()
print(out, "%.1f MB" % (os.path.getsize(out) / 1e6), f"{b - a} frames {w}x{h}")
