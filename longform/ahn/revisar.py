"""Contact sheets of the film with its texts, straight from the filmed shots. python3 revisar.py <from s> <to s> <step s> [cols] [cell width] [name]"""
import subprocess, sys, os
from concurrent.futures import ThreadPoolExecutor
import numpy as np, cv2
from filmar import shots
a, b, st = map(float, sys.argv[1:4]); C = int(sys.argv[4]) if len(sys.argv) > 4 else 5; W = int(sys.argv[5]) if len(sys.argv) > 5 else 384; H = W * 9 // 16; nm = sys.argv[6] if len(sys.argv) > 6 else 'r'
S = shots()
def one(t):
    f = int(round(t * 30)); x = next(s for s in S if s['a'] <= f < s['b']); u = (f - x['a']) / 30
    o = subprocess.run(['ffmpeg', '-v', 'error', '-ss', f'{u:.4f}', '-i', x['f'], '-frames:v', '1', '-vf', f'setpts=PTS-STARTPTS+{f/30}/TB,ass=textos.ass:fontsdir=ttf,scale={W}:{H}:flags=area,format=bgr24', '-f', 'rawvideo', '-'], capture_output=True).stdout
    if len(o) != W * H * 3: return np.zeros((H, W, 3), np.uint8)
    im = np.frombuffer(o, np.uint8).reshape(H, W, 3).copy(); s = f"{int(t//60)}:{t%60:04.1f}"; cv2.putText(im, s, (5, 14), 0, .42, (0, 0, 0), 3, cv2.LINE_AA); cv2.putText(im, s, (5, 14), 0, .42, (80, 255, 255), 1, cv2.LINE_AA); return im
T = list(np.arange(a, b, st))
with ThreadPoolExecutor(2) as p: R = list(p.map(one, T))
n = C * (1900 // H)
for k in range(0, len(R), n):
    r = R[k:k + n]; r += [np.zeros((H, W, 3), np.uint8)] * (-len(r) % C); cv2.imwrite(f'rev/{nm}{k // n + 1}.jpg', np.vstack([np.hstack(r[i:i + C]) for i in range(0, len(r), C)]), [1, 88])
print(len(T), 'frames', len(range(0, len(R), n)), 'sheets')
