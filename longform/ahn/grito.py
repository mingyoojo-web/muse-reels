"""One man shouts 'Корея! Ура!' three times in a station: free Supertonic voice, raised pitch and effort, roof echo. -> son/grito.wav (starts of the shouts: 0, 1.6, 3.2)"""
import sys, numpy as np, pyworld as pw, soundfile as sf
sys.path[:0] = ['/home/claude/tts_ko', '/home/claude/engine-wt/hyperframes']; import os; os.chdir('/home/claude/tts_ko'); import ko; os.chdir('/home/claude/yt/long')
from scipy.signal import resample_poly
from efectos import flt, room, norm, SR
import asrcheck as A
def say(tx, sid, sp, st=16):
    g = ko.S.GenerationConfig(); g.sid = sid; g.speed = sp; g.num_steps = st; g.extra = {'lang': 'ru'}; a = ko.t.generate(tx, g); a = resample_poly(np.array(a.samples, np.float64), SR // 100, a.sample_rate // 100); e = np.sqrt(np.convolve(a ** 2, np.ones(480) / 480, 'same')); on = np.where(e > .03 * e.max())[0]; return a[max(0, on[0] - 480):on[-1] + 2400]
def shout(a, up):   # higher, brighter, rougher, level kept even
    f, t = pw.harvest(a, SR, f0_floor=65, f0_ceil=520, frame_period=5.); sp = pw.cheaptrick(a, f, t, SR); ap = pw.d4c(a, f, t, SR); r = np.random.default_rng(5); f2 = f * up * (1 + .014 * r.normal(0, 1, len(f))); b = pw.synthesize(f2, sp, np.clip(ap + .07, 0, 1), SR, 5.); b = flt(b, 150, 'high'); b = b + 1.5 * flt(b, [1100, 3800], 'band'); e = np.sqrt(np.convolve(b ** 2, np.ones(2400) / 2400, 'same')) + 1e-4; b = b * (e / e.max()) ** -.4; return np.tanh(1.6 * b / np.abs(b).max()) / 1.2
best = []
for sid in range(10):
    for sp in (.88, 1.0):
        a = say('Корея! Ура!', sid, sp); f, _ = pw.harvest(a, SR, f0_floor=65, f0_ceil=520); m = np.median(f[f > 0]); 
        if m > 185: continue
        b = shout(a, 1.22); h = A.hear(resample_poly(b, 1, 2).astype(np.float32), 24000, 'ru'); ok = 'коре' in h.lower() and 'ур' in h.lower(); best.append((ok, sid, sp, round(m), round(len(b) / SR, 2), h)); print(best[-1], flush=True)
        if ok: sf.write(f'son/g_{sid}_{sp}.wav', b, SR)
out = np.zeros((int(6.4 * SR), 2))
for t, sp, up, sd in ((0., .84, 1.24, 5), (1.6, .80, 1.30, 5), (3.2, .78, 1.36, 5)):
    b = room(shout(say('Корея! Ура!', sd, sp), up), 2.6, .30, 3000); i = int(t * SR); b = b[:len(out) - i]; out[i:i + len(b)] += b * (1 + .06 * t)
sf.write('son/grito.wav', norm(out, .95), SR); print('shout heard as:', A.hear(resample_poly(out[:, 0], 1, 2).astype(np.float32), 24000, 'ru'))
