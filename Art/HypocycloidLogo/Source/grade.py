"""The darkroom: glow of the lens, halation, colour, grain. Scene-linear EXR in, display picture out."""
import os, sys, math
os.environ["OPENCV_IO_ENABLE_OPENEXR"] = "1"
import cv2, numpy as np, torch
import torch.nn.functional as Fn
DEV = "cuda" if torch.cuda.is_available() else "cpu"


def load(path):
    a = cv2.imread(path, cv2.IMREAD_UNCHANGED)
    if a is None: raise FileNotFoundError(path)
    a = a[..., :3][..., ::-1].astype(np.float32).copy()
    return torch.from_numpy(np.nan_to_num(a, nan=0, posinf=0)).to(DEV).permute(2, 0, 1)[None].clamp_min(0)


def blur(x, s):
    """Gaussian of any width, done on a shrunken copy when it is wide."""
    h, w = x.shape[-2:]
    k = max(1, int(s / 3))
    y = Fn.interpolate(x, size=(max(4, h // k), max(4, w // k)), mode="area") if k > 1 else x
    s2 = s * y.shape[-2] / h
    r = max(1, int(3 * s2 + 0.5))
    g = torch.exp(-0.5 * (torch.arange(-r, r + 1, device=x.device, dtype=x.dtype) / s2) ** 2); g /= g.sum()
    y = Fn.pad(y, (r, r, 0, 0), "replicate"); y = Fn.conv2d(y, g.view(1, 1, 1, -1).repeat(3, 1, 1, 1), groups=3)
    y = Fn.pad(y, (0, 0, r, r), "replicate"); y = Fn.conv2d(y, g.view(1, 1, -1, 1).repeat(3, 1, 1, 1), groups=3)
    return Fn.interpolate(y, size=(h, w), mode="bicubic", align_corners=False).clamp_min(0) if k > 1 else y


def m3(rows): return torch.tensor(rows, device=DEV, dtype=torch.float32)
TO2020 = m3([[0.6274, 0.3293, 0.0433], [0.0691, 0.9195, 0.0113], [0.0164, 0.0880, 0.8956]])
TO709 = torch.linalg.inv(TO2020)
INSET = m3([[0.856627153315983, 0.0951212405381588, 0.0482516061458583], [0.137318972929847, 0.761241990602591, 0.101439036467562],
            [0.11189821299995, 0.0767994186031903, 0.811302368396859]])
OUTSET = torch.linalg.inv(INSET)


def mul(m, x): return torch.einsum("ij,bjhw->bihw", m, x)


def agx(x, contrast=1.22, sat=1.28):
    x = mul(INSET, mul(TO2020, x)).clamp_min(1e-10).log2()
    x = ((x + 12.47393) / (4.026069 + 12.47393)).clamp(0, 1)
    x2 = x * x; x4 = x2 * x2
    y = 15.5 * x4 * x2 - 40.14 * x4 * x + 31.96 * x4 - 6.868 * x2 * x + 0.4298 * x2 + 0.1191 * x - 0.00232
    y = y.clamp(0, 1)
    y = y ** contrast                                     # the look: deeper shadows, richer colour
    l = (y * torch.tensor([0.2627, 0.6780, 0.0593], device=y.device).view(1, 3, 1, 1)).sum(1, keepdim=True)
    y = (l + (y - l) * sat).clamp_min(0)
    y = mul(OUTSET, y).clamp_min(0) ** 2.2
    y = mul(TO709, y).clamp(0, 1)
    return torch.where(y <= 0.0031308, 12.92 * y, 1.055 * y.clamp_min(1e-8) ** (1 / 2.4) - 0.055)


def shafts(x, cx, cy, radius):
    """Light thrown outwards from the bright parts of the star, as it is through haze. Works on a half-size copy."""
    h, w = x.shape[-2:]
    y = Fn.interpolate(x, scale_factor=0.5, mode="area")
    a = w / h
    yy, xx = torch.meshgrid(torch.linspace(-1, 1, y.shape[-2], device=x.device), torch.linspace(-1, 1, y.shape[-1], device=x.device), indexing="ij")
    r = (((xx - cx) * a) ** 2 + (yy - cy) ** 2).sqrt()
    y = blur((y - 0.25).clamp(0, 3.5), y.shape[-2] * 0.004) * ((radius * 1.02 - r) / (radius * 0.10)).clamp(0, 1)      # no one point outshines the rest
    step, n = 0.008, 7
    for k in range(n):                                     # each pass doubles the length of the streak
        s = (1 - step) ** (2 ** k)
        g = torch.stack([cx + (xx - cx) * s, cy + (yy - cy) * s], -1)[None]
        y = 0.5 * y + 0.5 * 0.985 ** (2 ** k) * Fn.grid_sample(y, g, mode="bilinear", padding_mode="zeros", align_corners=True)
    px, py = (xx - cx) * a, yy - cy
    for d in (0.005, 0.01, 0.02, 0.04):                    # and four degrees to either side, so that no ray is a hard line
        turn = lambda q: Fn.grid_sample(y, torch.stack([cx + (px * math.cos(q) - py * math.sin(q)) / a, cy + px * math.sin(q) + py * math.cos(q)], -1)[None], mode="bilinear", padding_mode="border", align_corners=True)
        y = 0.5 * (turn(d) + turn(-d))
    y = y * (1 + 1.6 * r / radius) * torch.exp(-((r / radius - 1).clamp_min(0) / 0.85) ** 2)
    return Fn.interpolate(y, size=(h, w), mode="bilinear", align_corners=False)


def develop(x, seed=0, exposure=1.0, bloom=1.0, grain=1.0, vignette=1.0, rays=0.0, star=(0.0, -0.276, 0.50)):
    """star: where the mark stands in the finished frame, and its radius, all in half heights."""
    h, w = x.shape[-2:]
    x = x * exposure
    if rays > 1e-3: x = x + shafts(x, *star) * rays
    g = blur(x, h * 0.0035) * 0.10 + blur(x, h * 0.012) * 0.065 + blur(x, h * 0.045) * 0.040 + blur(x, h * 0.14) * 0.022
    hal = blur((x - 1.2).clamp_min(0).clamp_max(40), h * 0.006)
    hal = hal * torch.tensor([1.0, 0.45, 0.75], device=x.device).view(1, 3, 1, 1)
    x = x * (1 - 0.18 * bloom) + g * bloom + hal * 0.022 * bloom
    if vignette:
        yy, xx = torch.meshgrid(torch.linspace(-1, 1, h, device=x.device), torch.linspace(-1, 1, w, device=x.device), indexing="ij")
        x = x * (1 - 0.30 * vignette * ((xx * xx * 0.62 + yy * yy * 0.38).clamp(0, 1) ** 1.4))[None, None]
    y = agx(x)
    if grain:
        gen = torch.Generator(device=x.device).manual_seed(1000 + seed)
        n = torch.randn((1, 3, h, w), device=x.device, generator=gen)
        n = 0.75 * n.mean(1, keepdim=True) * 1.7 + 0.25 * n
        n = Fn.avg_pool2d(Fn.pad(n, (1, 1, 1, 1), "reflect"), 3, 1) * 1.6
        l = y.mean(1, keepdim=True)
        y = y + n * 0.013 * grain * (0.35 + 1.3 * (l * (1 - l)).clamp_min(0).sqrt())
    return y.clamp(0, 1)


def to8(y):
    d = torch.rand_like(y) / 255 - 0.5 / 255
    return ((y + d).clamp(0, 1) * 255).round().byte()[0].permute(1, 2, 0).cpu().numpy()


if __name__ == "__main__":
    # grade.py sheet.png cols file.exr ...
    out, cols, files = sys.argv[1], int(sys.argv[2]), sys.argv[3:]
    ims = [to8(develop(load(f), i)) for i, f in enumerate(files)]
    h, w = ims[0].shape[:2]
    rows = -(-len(ims) // cols)
    sheet = np.zeros((rows * h + (rows - 1) * 6, cols * w + (cols - 1) * 6, 3), np.uint8) + 60
    for i, im in enumerate(ims):
        y, x = (i // cols) * (h + 6), (i % cols) * (w + 6); sheet[y:y + h, x:x + w] = im
        cv2.putText(sheet, os.path.basename(files[i])[1:5], (x + 8, y + 22), 0, 0.55, (255, 255, 255), 1, cv2.LINE_AA)
    cv2.imwrite(out, sheet[..., ::-1])
