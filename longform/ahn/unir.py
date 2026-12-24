"""python3 unir.py <first frame> <last frame> <out.mp4> <height> <crf|bitrate like 7000k> [preset]  joins the filmed shots, burns the texts in, adds the sound."""
import json, os, subprocess, sys
from filmar import shots
a, b, out, h, q = int(sys.argv[1]), int(sys.argv[2]), sys.argv[3], int(sys.argv[4]), sys.argv[5]; pre = sys.argv[6] if len(sys.argv) > 6 else 'medium'
S = [x for x in shots() if x['a'] >= a and x['b'] <= b]; miss = [x['s'] for x in S if not os.path.exists(x['f'])]
if miss: raise SystemExit(f'not filmed yet: {miss}')
open('lista.txt', 'w').write(''.join(f"file '{x['f']}'\n" for x in S)); d = (S[-1]['b'] - S[0]['a']) / 30; t0 = S[0]['a'] / 30
# the texts are timed from the start of the film; the picture starts at t0
vf = f"setpts=PTS+{t0}/TB,ass=textos.ass:fontsdir=ttf,setpts=PTS-{t0}/TB" + (f",scale=-2:{h}:flags=lanczos" if h != 1080 else '') + ",format=yuv420p"
base = ['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', 'lista.txt', '-ss', str(t0), '-t', str(d), '-i', 'son/mezcla.wav', '-map', '0:v', '-map', '1:a', '-vf', vf, '-c:v', 'libx264', '-preset', pre, '-pix_fmt', 'yuv420p', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-g', '60', '-r', '30']
if q.endswith('k'):
    k = int(q[:-1]); R = ['-b:v', q, '-maxrate', f'{int(k * 1.8)}k', '-bufsize', f'{k * 3}k', '-passlogfile', 'x264p']; subprocess.run(base[:-0 or None] + R + ['-pass', '1', '-an', '-f', 'mp4', '/dev/null'], check=True); subprocess.run(base + R + ['-pass', '2', '-c:a', 'aac', '-b:a', '256k', '-t', str(d), '-movflags', '+faststart', out], check=True)
else: subprocess.run(base + ['-crf', q, '-c:a', 'aac', '-b:a', '256k', '-t', str(d), '-movflags', '+faststart', out], check=True)
print(out, round(os.path.getsize(out) / 1e6, 1), 'MB', round(d, 2), 's')
