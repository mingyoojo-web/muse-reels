"""What a free speech recogniser hears in every line, next to the script. Only lines with differences are printed."""
import sys, json, os, soundfile as sf
sys.path.insert(0, '/home/claude/engine-wt/hyperframes')
import asrcheck as A
from guion import L
from voz import clip
A.ensure_model(); out = []; J = 'oido.json'; old = json.load(open(J)) if os.path.exists(J) else {}
for x in L:
    if 'id' not in x: continue
    p = clip(x)
    if p in old: h = old[p]
    else: a, sr = sf.read(p, dtype='float32'); h = A.hear(a, sr, 'es'); old[p] = h; json.dump(old, open(J, 'w'), ensure_ascii=False)
    r, w = A.words(x['say'], 'es'), A.words(h, 'es'); e = A.errors(r, w)
    if e: print(f"{x['id']:4} {e}/{len(r)}\n   S {x['say']}\n   H {h}", flush=True)
print('done')
