"""Voice + music + effects -> son/mezcla.wav (48 kHz, about -14 LUFS). python3 mezcla.py [seconds]  (only the first seconds, for a sample)"""
import json, re, subprocess, sys, zlib
import numpy as np, soundfile as sf
from scipy.signal import resample_poly, fftconvolve
from efectos import fx, flt, SR, room
from guion import L
from voz import clip
from textos import when, TM, TOTAL
from sonidos import FX
END = float(sys.argv[1]) if len(sys.argv) > 1 else TOTAL; N = int(END * SR); F = np.float32
V, X, M = (np.zeros((N, 2), F) for _ in range(3))
def put(D, a, at, g=1., pan=0.):
    i = int(round(at * SR)); a = np.stack([a, a], 1) if a.ndim == 1 else a
    if i < 0: a = a[-i:]; i = 0
    a = a[:max(0, N - i)]
    if len(a): D[i:i + len(a)] += (a * g * np.array([min(1, 1 - pan), min(1, 1 + pan)])).astype(F)
for x in L:
    if 'id' not in x or TM[x['id']][0] >= END: continue
    v, sr = sf.read(clip(x)); v = resample_poly(v, SR // np.gcd(SR, sr), sr // np.gcd(SR, sr)); v = flt(v, 80, 'high'); v = v + .24 * flt(v, [2400, 6500], 'band') + .10 * flt(v, [120, 260], 'band'); v = v / np.sqrt(np.mean(v[np.abs(v) > .02 * np.abs(v).max()] ** 2)) * .155
    if x['v'] == 'q': v = room(flt(v, [170, 5200], 'band'), 1.7, .20, 3200); v = v / np.sqrt(np.mean(v[np.abs(v) > .02] ** 2)) * .15
    put(V, v, TM[x['id']][0])
for q in FX:
    w, n, d, g = q[:4]; o = dict(q[4]) if len(q) > 4 else {}; t = when(w)
    if t >= END: continue
    pan, lp, seed, src = o.pop('pan', 0.), o.pop('lp', None), o.pop('seed', 1), o.pop('src', None)
    a = sf.read(src)[0] if src else fx(n, d, seed, **o)
    if lp: a = flt(a, lp, 'low'); a = a / np.abs(a).max()
    put(X, a, t, g * .62, pan)
for m in json.load(open('son/musica.json')):
    if m['t0'] < END: put(M, sf.read(f"son/m_{m['name']}.wav")[0], m['t0'])
import gc
def env(a, f, k):   # slow level curve, in float32, made at 1/48 of the rate to save memory
    q = 48; n = len(a) // q; e = np.abs(a[:n * q]).reshape(n, q, -1).max(2).mean(1).astype(np.float64); from scipy.signal import butter, sosfilt; e = np.clip(sosfilt(butter(2, f, 'low', fs=SR / q, output='sos'), e) / k, 0, 1); return np.interp(np.arange(len(a)) / q, np.arange(n), e).astype(F)
ev = env(V[:, :1], 6, .045); lx = env(X, 5, .20)
X *= (1 - .42 * ev)[:, None]; M *= (1.12 * (1 - .50 * ev) * (1 - .45 * lx))[:, None]; X += M; bed = X.mean(1)
if '-v' in sys.argv or END < 200:
    r = lambda A, a, b: 20 * np.log10(np.sqrt(np.mean(A[int(a * SR):int(b * SR)] ** 2)) + 1e-9)
    for a in np.arange(0, END - 3, 6): print(f'{a:6.1f}  voice {r(V, a, a + 6):6.1f}  music {r(M, a, a + 6):6.1f}  all but voice {r(X, a, a + 6):6.1f}')
del M; gc.collect(); rows = []
for k, (a, b) in TM.items():
    if b > END: continue
    v, w = V[int(a * SR):int(b * SR), 0], bed[int(a * SR):int(b * SR)]; on = np.abs(v) > .01; sp = lambda q: 20 * np.log10(np.sqrt(np.mean(flt(q.astype(np.float64), [300, 4000], 'band')[on] ** 2)) + 1e-9); rows.append((round(sp(v) - sp(w), 1), k))
print('speech over the rest, dB in the voice band; lowest:', sorted(rows)[:14]); X += V; del V, bed, ev, lx; gc.collect(); out = X
# a very faint room tone under everything, so that a pause never sounds like the sound broke off (a 20 s loop without a seam)
q = 20 * SR; rg = np.random.default_rng(3); f = np.fft.rfftfreq(q, 1 / SR); w = np.where((f > 50) & (f < 7000), 1 / np.sqrt(np.maximum(f, 50)), 0); tone = np.stack([np.fft.irfft(np.fft.rfft(rg.standard_normal(q)) * w, q) for _ in (0, 1)], 1); tone = (tone / np.sqrt((tone ** 2).mean()) * .0013).astype(F)
for a in range(0, N, q): e = min(N, a + q); out[a:e] += tone[:e - a]
t = np.arange(N, dtype=np.float64) / SR; out *= np.interp(t, (0, .25, END - 1.6, END), (0, 1, 1, 0)).astype(F)[:, None]; del t; out = np.tanh(out / F(1.15)) * F(1.15); sf.write('son/raw.wav', out, SR, subtype='FLOAT')
def loud(p): q = subprocess.run(['ffmpeg', '-hide_banner', '-nostats', '-i', p, '-af', 'ebur128=peak=true', '-f', 'null', '-'], capture_output=True, text=True).stderr; return float(re.findall(r'I:\s+(-?[\d.]+) LUFS', q)[-1]), float(re.findall(r'LRA:\s+(-?[\d.]+) LU', q)[-1]), float(re.findall(r'Peak:\s+(-?[\d.]+) dBFS', q)[-1])
from scipy.ndimage import maximum_filter1d, uniform_filter1d
I = loud('son/raw.wav')[0]; out *= F(10 ** ((-13.8 - I) / 20)); LIM = .76
from scipy.signal import butter, sosfilt
for c in (0, 1): out[:, c] = sosfilt(butter(6, 16500, 'low', fs=SR, output='sos'), out[:, c]).astype(F)
def gain(y):   # look-ahead limiter, half-sample points included
    h = np.array([-.11, .61, .61, -.11], F); pk = np.abs(y).max(1)
    for c in (0, 1): pk = np.maximum(pk, np.abs(np.convolve(y[:, c], h, 'same').astype(F)))
    return uniform_filter1d(np.minimum(1, LIM / np.maximum(1e-6, maximum_filter1d(pk, 385))), 193)
B = 60 * SR; P = 2 * SR
for _ in range(2):
    src = out.copy()
    for a in range(0, N, B): p, q = max(0, a - P), min(N, a + B + P); g = gain(src[p:q]); e = min(N, a + B); out[a:e] = src[a:e] * g[a - p:e - p, None]
    del src
sf.write('son/mezcla.wav', out, SR, subtype='PCM_16'); print('loudness, range, peak:', loud('son/mezcla.wav'))
