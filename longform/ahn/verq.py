"""python3 verq.py out.jpg cols width t1 t2 …  frames with texts, larger"""
import sys, subprocess, numpy as np, cv2
from filmar import shots
S = shots(); out, C, W = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]); H = W * 9 // 16
def fr(t):
    f = int(round(t * 30)); x = next(s for s in S if s['a'] <= f < s['b']); u = (f - x['a']) / 30
    o = subprocess.run(['ffmpeg', '-v', 'error', '-ss', f'{u:.4f}', '-i', x['f'], '-frames:v', '1', '-vf', f'setpts=PTS-STARTPTS+{f/30}/TB,ass=textos.ass:fontsdir=ttf,scale={W}:{H}:flags=area,format=bgr24', '-f', 'rawvideo', '-'], capture_output=True).stdout
    return np.frombuffer(o, np.uint8).reshape(H, W, 3) if len(o) == W * H * 3 else np.zeros((H, W, 3), np.uint8)
g = [fr(float(t)) for t in sys.argv[4:]]; g += [np.zeros((H, W, 3), np.uint8)] * (-len(g) % C)
cv2.imwrite(out, np.vstack([np.hstack(g[i:i + C]) for i in range(0, len(g), C)]), [1, 90])
