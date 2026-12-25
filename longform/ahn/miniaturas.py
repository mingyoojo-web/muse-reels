"""Thumbnails for YouTube, 1280 x 720: the background from the film's own drawings (esc9.js, press look), the headline strips from the
reels' cover maker (thumbs/thumb.py wide), so films and reels look like one series. Short words, the topic big, faces never covered,
nothing important at the lower right (YouTube puts the length there)."""
import json, os, struct, subprocess, sys, cv2, numpy as np, montar as M
HERE = os.path.dirname(os.path.abspath(__file__)); TH = next(p for p in (os.path.join(HERE, '..', '..', 'thumbs'), '/home/claude/engine-wt/thumbs') if os.path.exists(os.path.join(p, 'thumb.py')))
RED = '#d3261a'
MINI = [
    dict(scene='mini1', place=dict(t='HARBIN, 1909', x=70, y=118), lines=[dict(t='¿HÉROE', x=-16, y=214, w=900, h=258), dict(t='O CRIMINAL?', x=36, w=1000, h=238, accent=1)]),
    dict(scene='mini2', lines=[dict(t='1909', x='c', y=96, w=560, h=150, r=-.03), dict(t='3 DISPAROS', x='c', y=700, w=1280, h=250, r=-.02, accent=1)]),
    dict(scene='mini3', place=dict(t='RUSIA, 1909', x=70, y=118), lines=[dict(t='EL PACTO', x=-16, y=214, w=940, h=258), dict(t='DE SANGRE', x=36, w=960, h=250, accent=1)]),
]
js = open('peli.html').read(); open('mini.html', 'w').write(js.replace('<script src=planos.js></script>', f"<script src=esc9.js></script><script>const PL={json.dumps([[f'a{i + 1}' if i else 'a1-1.1', m['scene']] for i, m in enumerate(MINI)])};</script>"))
r = open('rodar.js').read(); open('rodar_mini.js', 'w').write(r.replace("'peli.html'", "'mini.html'"))
info = json.loads(subprocess.check_output(['node', 'rodar_mini.js', 'list'])) if '--list' in sys.argv else None
if info: print(json.dumps(info)[:1500]); raise SystemExit
AT = sys.argv[1] if len(sys.argv) > 1 else '3,12,20'
p = subprocess.Popen(['node', 'rodar_mini.js', 'stills', AT], stdout=subprocess.PIPE); jobs = []
for i, m in enumerate(MINI, 1):
    k = json.loads(M.read(p.stdout, struct.unpack('<I', M.read(p.stdout, 4))[0])); im = cv2.imdecode(np.frombuffer(M.read(p.stdout, struct.unpack('<I', M.read(p.stdout, 4))[0]), np.uint8), 1); out = np.empty_like(im); k['t'] = 0; M.look(k, np.ascontiguousarray(im), out)
    bg = os.path.join(HERE, f'fondo{i}.png'); cv2.imwrite(bg, out[..., ::-1]); jobs.append(dict({a: b for a, b in m.items() if a != 'scene'}, bg=bg, accent=RED, seed=i * 9, out=os.path.join(HERE, f'Miniatura {i}.jpg')))
json.dump(jobs, open('mini.json', 'w'), ensure_ascii=False); subprocess.run([sys.executable, os.path.join(TH, 'thumb.py'), 'wide', os.path.join(HERE, 'mini.json')], check=True)
