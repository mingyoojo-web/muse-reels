"""Thumbnails for YouTube: the same drawing and press look, 1280 x 720."""
import subprocess, sys, json, numpy as np, cv2, montar as M
js = open('peli.html').read(); open('mini.html', 'w').write(js.replace('<script src=planos.js></script>', "<script src=esc9.js></script><script>const PL=[['a1-1.1','mini1'],['a2','mini2']];</script>"))
r = open('rodar.js').read(); open('rodar_mini.js', 'w').write(r.replace("'peli.html'", "'mini.html'"))
p = subprocess.Popen(['node', 'rodar_mini.js', 'stills', '3,12'], stdout=subprocess.PIPE); import struct
for i in (1, 2):
    m = json.loads(M.read(p.stdout, struct.unpack('<I', M.read(p.stdout, 4))[0])); im = cv2.imdecode(np.frombuffer(M.read(p.stdout, struct.unpack('<I', M.read(p.stdout, 4))[0]), np.uint8), 1); out = np.empty_like(im); m['t'] = 0; M.look(m, np.ascontiguousarray(im), out)
    k = cv2.resize(out, (1280, 720), interpolation=cv2.INTER_AREA); cv2.imwrite(f'Miniatura {i}.jpg', k[..., ::-1], [cv2.IMWRITE_JPEG_QUALITY, 93])
