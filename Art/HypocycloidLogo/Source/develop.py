"""develop.py in.exr out.png [seconds]  -> one frame, graded as it is in the film (5.2 s if not told)"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import grade as G, film as F, cv2
t = float(sys.argv[3]) if len(sys.argv) > 3 else 5.2
y = G.to8(G.develop(G.load(sys.argv[1]), 7, exposure=F.light(t), rays=F.rays(t), grain=0.6))
cv2.imwrite(sys.argv[2], y[..., ::-1])
print(sys.argv[2], y.shape)
