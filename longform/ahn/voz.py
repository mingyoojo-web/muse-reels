"""Narration: one clip per line, cached by its text and settings. ef_dora tells the story; quotes ('q') get a second voice."""
import hashlib, json, os, re, sys
import numpy as np, soundfile as sf
sys.path.insert(0, '/home/claude/engine-wt/scripts')
import narrate
from guion import L
OUT = 'voz'; os.makedirs(OUT, exist_ok=True)
CFG = {'n': dict(voice='ef_dora', speed=.95), 'q': dict(voice='em_alex', speed=.92)}
PAUSE = {'.': .36, '?': .46, '!': .42, '…': .4, 'split': 'sentence', 'min_words': 4}
_k = None
def kokoro():
    global _k
    if _k is None:
        from kokoro_onnx import Kokoro
        os.environ.setdefault('KOKORO_DIR', '/home/claude/tts'); narrate.MODEL_DIR = '/home/claude/tts'; _k = Kokoro(*narrate.ensure_models())
    return _k
def clip(x):
    c = CFG[x['v']]; key = hashlib.md5(json.dumps([x['say'], c, PAUSE], ensure_ascii=False).encode()).hexdigest()[:12]; p = f'{OUT}/{key}.wav'
    if not os.path.exists(p):
        a, sr = narrate.synth(kokoro(), x['say'], c['voice'], c['speed'], 'es-419', PAUSE); a = narrate.trim(a, sr); sf.write(p, a, sr, subtype='PCM_16')
    return p
if __name__ == '__main__':
    tot = 0; words = 0; ch = None; per = {}
    for x in L:
        if 'chapter' in x: ch = x['chapter']; continue
        p = clip(x); d = sf.info(p).duration; x['dur'] = d; tot += d; words += len(x['say'].split()); per[ch] = per.get(ch, 0) + d + x['gap']
    print('speech', round(tot, 1), 's', words, 'words', round(words / tot, 2), 'w/s; with pauses', round(sum(per.values()), 1)); print({k: round(v, 1) for k, v in per.items()})
