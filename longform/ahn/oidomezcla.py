"""what a speech recogniser hears in the finished mix, line by line; only lines with differences are printed"""
import sys,json,numpy as np,soundfile as sf
sys.path.insert(0,'/home/claude/engine-wt/hyperframes')
import asrcheck as A
from scipy.signal import resample_poly
from guion import L
from textos import TM
A.ensure_model(); x,sr=sf.read('son/mezcla.wav',dtype='float32'); x=x.mean(1); old=json.load(open('oido.json')); from voz import clip; bad=tot=0
for l in L:
    if 'id' not in l: continue
    a,b=TM[l['id']]; y=resample_poly(x[int(max(0,a-.2)*sr):int((b+.2)*sr)],1,2).astype(np.float32); h=A.hear(y,sr//2,'es'); r=A.words(l['say'],'es'); e=A.errors(r,A.words(h,'es')); e0=A.errors(r,A.words(old.get(clip(l),h),'es')); tot+=len(r); bad+=e
    if e>e0: print(f"{l['id']:4} mix {e} clean {e0} of {len(r)}\n   S {l['say']}\n   H {h}",flush=True)
print('words',tot,'errors in the mix',bad)
