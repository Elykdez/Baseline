"""cutout.py in.exr out.png  -> the graded mark with straight alpha"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import grade as G, numpy as np, torch, cv2
a = np.nan_to_num(cv2.imread(sys.argv[1], cv2.IMREAD_UNCHANGED).astype(np.float32)); al = np.clip(a[..., 3:], 0, 1)
rgb = np.where(al > 1e-3, a[..., 2::-1] / np.maximum(al, 1e-3), 0)
y = G.to8(G.agx(torch.from_numpy(rgb.copy()).to(G.DEV).permute(2, 0, 1)[None]))
cv2.imwrite(sys.argv[2], np.dstack([y[..., ::-1], (al * 255).round().astype(np.uint8)]))
print(sys.argv[2], y.shape, "covered %.0f%%" % (al.mean() * 100))
