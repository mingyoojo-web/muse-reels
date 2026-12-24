"""Original music for the long film: 13 chapters, one theme that comes back. TimGM6mb soundfont (free), our own room.
python3 musica.py [chapter ...]  -> son/m_<name>.wav plus son/musica.json with the start time and level of every piece."""
import json, sys, types, os; sys.modules.setdefault('pyaudio', types.ModuleType('pyaudio'))
import numpy as np, soundfile as sf, tinysoundfont as ts
from scipy.signal import fftconvolve, butter, sosfilt
SR = 48000; J = json.load(open('tiempos.json')); L = J['lines']; C = [c['t'] for c in J['chapters']] + [J['total']]
s_ = lambda i, d=0.: L[i][0] + d
e_ = lambda i, d=0.: L[i][1] + d
STR, SLOW, TREM, PIZ, CEL, VIO, CB, PNO, KOTO, SHAKU, FLU, CHO, OOH, TAI, TIM, CLS, BOX, BELL, HRN, TBN, ORG, HARP, ACC = 48, 49, 44, 45, 42, 40, 43, 0, 107, 77, 73, 52, 53, 116, 47, 8, 10, 14, 60, 57, 19, 46, 21
PC = dict(C=0, Db=1, D=2, Eb=3, E=4, F=5, Gb=6, G=7, Ab=8, A=9, Bb=10, B=11)
def pcs(c):
    c = c.split('/')[0]; r = c[:2] if c[1:2] == 'b' else c[:1]; q = c[len(r):]; iv = {'': (0, 4, 7), 'm': (0, 3, 7), 'sus': (0, 5, 7), 'dim': (0, 3, 6), 'm7': (0, 3, 7, 10), '7': (0, 4, 7, 10), 'add9': (0, 4, 7, 2), 'madd9': (0, 3, 7, 2), 'maj7': (0, 4, 7, 11)}[q]; return [(PC[r] + i) % 12 for i in iv]
def bas(c, lo=33): r = c.split('/')[-1] if '/' in c else (c[:2] if c[1:2] == 'b' else c[:1]); k = PC[r] + 24; return next(k + 12 * i for i in range(5) if k + 12 * i >= lo)
def near(c, prev, ctr):
    best = None; P = pcs(c)
    for base in range(ctr - 12, ctr + 8):
        if base % 12 not in P: continue
        v = [base]
        while len(v) < len(P): k = v[-1] + 1; k = next(q for q in range(k, k + 13) if q % 12 in P and q % 12 not in [x % 12 for x in v]); v.append(k)
        d = sum(abs(a - b) for a, b in zip(v, prev)) if prev else abs(np.mean(v) - ctr) * 3
        if best is None or d < best[0]: best = (d, v)
    return best[1]
class Cue:
    def __init__(s, name, t0, t1, bars, gain=1., fi=.6, fo=1.4, tail=2.2): s.name, s.t0, s.t1, s.bars, s.gain, s.fi, s.fo, s.tail = name, t0, t1, bars, gain, fi, fo, tail; s.B = (t1 - t0) / bars; s.b = s.B / 4; s.P = {}; s.n = []; s.dyn = [(0, 1), (bars, 1)]
    def ch(s, prog):
        if prog not in s.P: s.P[prog] = [c for c in range(16) if c != 9][len(s.P)]
        return s.P[prog]
    def at(s, sec): return (sec - s.t0) / s.b        # film time -> beat of this piece
    def note(s, prog, k, beat, dur, v):   # beat counted from the start of the piece
        f = np.interp(beat / 4, [a for a, _ in s.dyn], [b for _, b in s.dyn]); v = int(np.clip(v * f, 1, 126)); s.n.append((9 if prog == 'drum' else s.ch(prog), int(k), max(0, beat * s.b), dur * s.b, v))
    def pad(s, prog, seq, v, ctr=60, bar=0, step=4, oct2=False, hold=1.03):
        pr = None
        for i, c in enumerate(seq):
            if c == '-': continue
            pr = near(c, pr, ctr)
            for k in pr + ([pr[0] + 12] if oct2 else []): s.note(prog, k, bar * 4 + i * step, step * hold, v)
    def bass(s, prog, seq, v, lo=33, bar=0, step=4, pat=((0, 1),)):   # pat: (start, length) as parts of the step
        for i, c in enumerate(seq):
            if c != '-': [s.note(prog, bas(c, lo), bar * 4 + (i + a) * step, d * step, v) for a, d in pat]
    def arp(s, prog, seq, v, ctr=62, bar=0, step=4, div=8, order=(0, 1, 2, 3, 2, 1, 2, 1), ln=1.6, acc=8):
        pr = None
        for i, c in enumerate(seq):
            if c == '-': continue
            pr = near(c, pr, ctr); q = pr + [pr[0] + 12, pr[1] + 12]
            for j in range(div): s.note(prog, q[order[j % len(order)]], bar * 4 + (i + j / div) * step, step / div * ln, v + (acc if j % 4 == 0 else 0))
    def mel(s, prog, notes, v, bar=0, tr=0, leg=1.0, k=1.):   # notes: midi, beats ; 0 = rest ; k stretches
        t = bar * 4
        for m, d in notes:
            if m: s.note(prog, m + tr, t, d * k * leg, v + (6 if d >= 2 else 0))
            t += d * k
    def hits(s, prog, k, beats, v, d=2.): [s.note(prog, k, b, d, v) for b in beats]
    def roll(s, prog, k, b0, b1, v0, v1, div=8):
        n = int((b1 - b0) * div / 1)
        for i in range(n): s.note(prog, k, b0 + i / div, 1.2 / div, lerp(v0, v1, i / max(1, n - 1)))
lerp = lambda a, b, k: a + (b - a) * k
_ir = None
def render(c):
    global _ir
    y = ts.Synth(samplerate=SR, gain=-8); f = y.sfload('/usr/share/sounds/sf2/TimGM6mb.sf2')
    for p, h in c.P.items(): y.program_select(h, f, 0, p)
    y.program_select(9, f, 128, 0); ev = []
    for h, k, a, d, v in c.n: ev += [(a, 1, h, k, v), (a + d, 0, h, k, 0)]
    out = []; pos = 0; tot = int((c.t1 - c.t0 + c.tail) * SR)
    def gen(m):
        nonlocal pos
        while m > 0: q = min(m, 48000); out.append(np.frombuffer(bytes(y.generate(q)), np.float32).reshape(-1, 2).copy()); pos += q; m -= q
    for a, on, h, k, v in sorted(ev, key=lambda e: (e[0], e[1])):
        m = min(int(a * SR), tot) - pos; gen(m); y.noteon(h, k, v) if on else y.noteoff(h, k)
    gen(tot - pos); x = np.concatenate(out).astype(np.float64)
    if _ir is None: r = np.random.default_rng(2); m = int(2.8 * SR); u = np.arange(m) / SR; _ir = sosfilt(butter(1, 3000, fs=SR, output='sos'), r.standard_normal((m, 2)), axis=0) * (np.exp(-u * 2.3) * np.minimum(1, u / .025))[:, None]
    w = np.stack([fftconvolve(x[:, q], _ir[:, q])[:len(x)] for q in (0, 1)], 1); x = x / np.abs(x).max() + .42 * w / np.abs(w).max(); k = SR // 2; e = np.sqrt(np.array([np.mean(x[i:i + k] ** 2) for i in range(0, len(x) - k, k)])); x = x / np.percentile(e, 85) * .09 * c.gain
    n = len(x); g = np.ones(n); a, b = int(c.fi * SR), int(c.fo * SR); g[:a] *= np.linspace(0, 1, a) ** 1.3; end = int((c.t1 - c.t0) * SR) + int(.0 * SR); z = min(n, end + int(.35 * SR)); g[max(0, z - b):z] *= np.linspace(1, 0, z - max(0, z - b)); g[z:] = 0
    if c.fo < .3: g = np.ones(n); g[:a] *= np.linspace(0, 1, a); g[end:end + int(.06 * SR)] *= np.linspace(1, 0, len(g[end:end + int(.06 * SR)])); g[end + int(.06 * SR):] = 0
    x = np.tanh(x * g[:, None] / .9) * .9; sf.write(f'son/m_{c.name}.wav', x.astype(np.float32), SR, subtype='FLOAT'); print(f'{c.name:9} {c.t0:7.2f} {c.t1:7.2f}  bar {c.B:.2f} s  peak {np.abs(x).max():.2f}', flush=True); return dict(name=c.name, t0=c.t0)
# the theme, 8 bars
TH = [(69, 2), (72, 1), (76, 1), (74, 1.5), (72, .5), (69, 2), (67, 2), (72, 1), (74, 1), (71, 2), (74, 2), (76, 2), (72, 1), (69, 1), (77, 1.5), (76, .5), (72, 2), (74, 1), (76, 1), (77, 1), (74, 1), (76, 3), (68, 1)]
THC = ['Am', 'F', 'C', 'G', 'Am', 'F', 'Dm', 'E']
KOR = [(76, 1.5), (74, .5), (72, 1), (69, 1), (67, 1), (69, 3), (72, 1.5), (74, .5), (76, 1), (79, 1), (76, 4)]     # five-note tune for flute and koto
MOTHER = [(76, 1), (77, 1), (76, 1), (72, 1), (74, 2), (69, 2), (72, 1), (74, 1), (72, 1), (69, 1), (67, 4), (69, 1), (72, 1), (77, 1), (76, 1), (74, 2), (72, 2), (71, 1), (72, 1), (74, 1), (71, 1), (69, 4)]
CHIBA = [(64, 1), (62, 1), (57, 2), (64, 1), (67, 1), (69, 2)]
Q = []
def cue(*a, **k): c = Cue(*a, **k); Q.append(c); return c
def score():
    # ---- 0
    x = cue('0a', 0., e_('a4', -.2), 10, .92, fi=1.2, fo=.05); x.dyn = [(0, .75), (6, .95), (10, 1.25)]
    x.bass(CB, ['Am'] * 10, 62, 33, pat=[(i / 8, .11) for i in range(8)]); x.bass(CB, ['F/F'] * 2, 58, 29, bar=6); x.pad(TREM, ['-', '-', 'Am', 'Am', 'F', 'F', 'Dm', 'Dm', 'E', 'E'], 50, 69); x.hits(PNO, 33, [0, 16, 32], 74, 6); x.hits(PNO, 45, [0, 16, 32], 60, 6); x.hits(TAI, 40, [16, 18, 20, 22, 24, 26, 28, 30, 32, 33, 34, 35], 66); x.roll(TAI, 43, 36, 40, 40, 104, 4); x.pad(TBN, ['E', 'E'], 54, 48, bar=8); x.mel(VIO, [(88, 16)], 34, bar=6)
    x = cue('0b', s_('a5', .15), s_('a7', -.1), 4, .62, fi=.5, fo=1.); x.pad(SLOW, ['Am', 'F', 'Am', 'E'], 44, 57); x.bass(CB, ['Am', 'F', 'Am', 'E'], 46); x.mel(PNO, [(69, 2), (72, 1), (76, 1), (74, 3), (72, 1), (69, 4), (68, 4)], 62)
    x = cue('0c', s_('a7', -.1), s_('a10', -.35), 6, .78, fi=.4, fo=.6); q = ['C', 'G', 'Am', 'F', 'Dm', 'E']; x.pad(SLOW, q, 54, 57); x.bass(CB, q, 54); x.arp(KOTO, q, 40, 60); x.mel(CEL, [(67, 2), (72, 1), (74, 1), (71, 2), (74, 2), (76, 2), (72, 1), (69, 1), (77, 1.5), (76, .5), (72, 2), (74, 1), (76, 1), (77, 2), (76, 4)], 78, tr=-12)
    x = cue('0d', s_('a10', -.35), C[1] + .9, 4, 1.25, fi=.25, fo=1.8, tail=2.5); q = ['F', 'G', 'Am', 'Am']; x.dyn = [(0, .8), (1.6, 1.1), (4, .8)]; x.pad(STR, q, 84, 60, oct2=True); x.pad(CHO, q, 62, 64); x.bass(CB, q, 90); x.bass(TBN, q, 70, 41); x.mel(VIO, [(77, 2), (76, 1), (77, 1), (79, 2), (81, 1), (83, 1), (84, 4), (81, 4)], 84); x.mel(HRN, [(65, 2), (64, 1), (65, 1), (67, 2), (69, 1), (71, 1), (72, 4), (69, 4)], 88); x.hits(TIM, 41, [0], 92, 3); x.hits(TIM, 43, [4], 96, 3); x.hits(TIM, 45, [8], 112, 5); x.roll(TIM, 43, 6, 8, 50, 100, 6); x.hits(TAI, 40, [0, 4, 8, 12], 96)
    # ---- 1
    x = cue('1a', C[1], s_('b6', -.1), 12, .74, fi=.5, fo=1.); q = ['Am', 'Am', 'F', 'G', 'Am', 'F', 'C', 'G', 'F', 'C', 'Dm', 'Em']; x.pad(SLOW, q, 46, 57); x.bass(CB, q, 42); x.arp(KOTO, q[:9], 58, 64, order=(0, 2, 1, 3, 2, 4, 3, 1)); x.mel(FLU, KOR, 60, bar=2); x.mel(FLU, [(76, 1.5), (74, .5), (72, 1), (69, 1), (67, 4)], 56, bar=6.5); x.pad(CHO, ['F', 'C', 'Dm', 'Em'], 48, 62, bar=8); x.arp(HARP, ['F', 'C', 'Dm', 'Em'], 38, 67, bar=8)
    for i in range(7): x.note(CLS, [81, 84, 86, 88, 91, 93, 96][i], x.at(s_('b3', .35 + i * .28)), 3, 50)
    x = cue('1b', s_('b6', -.1), C[2] + .2, 6, .92, fi=.5, fo=1.2); q = ['Dm', 'Bb', 'Dm', 'Bb', 'Gm', 'A']; x.dyn = [(0, .75), (3.4, 1.15), (4.4, .7), (6, .55)]; x.pad(SLOW, q, 60, 53); x.bass(CB, q, 62, 29); x.pad(TREM, q[:4], 40, 69); x.roll(TIM, 38, x.at(s_('b7', .8)), x.at(s_('b7', 2.5)), 26, 84, 6); [x.hits(p, k, [x.at(s_('b7', t))], v, 5) for t in (2.5, 4.5) for p, k, v in ((TIM, 38, 116), (TAI, 38, 110), (TBN, 38, 86), (TBN, 45, 80))]; x.mel(SHAKU, [(74, 1.5), (72, .5), (69, 2), (67, 1), (69, 3)], 66, bar=4.2)
    # ---- 2
    x = cue('2a', C[2], s_('c4', -.4), 8, .86, fi=.9, fo=1.); q = ['Dm', 'Dm', 'Bb', 'A', 'Dm', 'Gm', 'Bb', 'A']; x.dyn = [(0, .9), (3.4, 1.15), (4, .7), (8, .75)]; x.pad(OOH, q, 50, 50); x.bass(CB, q, 60, 29); x.pad(TREM, q[:4], 46, 65); x.hits(TAI, 36, [0, 3, 4, 7, 8, 11, 12, 13, 14, 15], 74); x.mel(VIO, [(77, 2), (76, 1), (74, 1), (74, 2), (69, 2), (70, 2), (69, 1), (67, 1), (69, 4)], 58, bar=4)
    x = cue('2b', s_('c4', -.4), e_('c7', .15), 13, .84, fi=.4, fo=.25); q = ['Dm', 'Dm', 'Gm', 'Dm', 'Bb', 'Gm', 'A', 'A', 'Dm', 'Dm', 'Bb', 'Gm', 'A']; x.dyn = [(0, .7), (6, .9), (12, 1.2), (13, 1.2)]; x.bass(CB, q, 72, 29, pat=[(0, .10), (.25, .10), (.375, .10), (.5, .10), (.75, .10), (.875, .10)]); x.pad(SLOW, q, 48, 53); x.bass(TBN, q[6:], 50, 38, bar=6); x.hits(TIM, 38, [i * 8 for i in range(6)], 60); x.pad(TREM, q[8:], 46, 69, bar=8); x.roll(TIM, 33, 46, 52, 20, 80, 6)
    x = cue('2c', s_('c8', -.3), C[3] + .3, 8, .90, fi=.3, fo=1.4); q = ['Dm', 'Bb', 'Gm', 'A', 'Dm', 'Bb', 'Gm', 'Dm']; x.pad(SLOW, q, 62, 55, oct2=True); x.bass(CB, q, 60, 29); x.mel(CEL, [(69, 3), (67, 1), (65, 2), (62, 2), (67, 2), (65, 1), (64, 1), (64, 4), (65, 2), (69, 2), (74, 3), (72, 1), (70, 2), (69, 1), (67, 1), (62, 4)], 80, tr=-5 + 5); x.hits(TIM, 38, [0], 84, 4); [x.note('drum', 38, 20 + i / 6, .15, 18 + i * 1.6) for i in range(24)]; x.hits(TAI, 36, [24, 28], 70)
    # ---- 3
    x = cue('3a', C[3], s_('d5', -.3), 9, .74, fi=.6, fo=1.); q = ['C', 'G/B', 'Am', 'F', 'C', 'G/B', 'Am', 'Am', 'E']; x.arp(PIZ, q[:7], 60, 60, order=(0, 2, 1, 2)); x.pad(SLOW, q, 48, 60); x.bass(CB, q, 48); x.mel(FLU, [(76, 1), (79, 1), (76, 1), (72, 1), (74, 2), (71, 2), (72, 1), (76, 1), (81, 1), (79, 1), (77, 4)], 58); x.mel(CLS, [(84, 1), (88, 1), (86, 1), (84, 1), (83, 2), (79, 2), (76, 4)], 46, bar=4); x.hits(TAI, 36, [28, 30, 32, 33, 34, 35], 64)
    x = cue('3b', s_('d5', -.3), s_('d8', -.2), 10, .98, fi=.3, fo=.5); q = ['Am', 'G', 'F', 'G', 'Am', 'G', 'F', 'E', 'Am', 'E']; x.dyn = [(0, .8), (5, 1), (10, 1.1)]; x.bass(CB, q, 78, 33, pat=[(i / 8, .10) for i in (0, 2, 3, 4, 6, 7)]); x.pad(STR, q, 58, 57); x.mel(HRN, [(69, 2), (72, 1), (76, 1), (74, 3), (71, 1), (72, 2), (69, 1), (65, 1), (67, 4), (69, 2), (72, 1), (76, 1), (79, 3), (74, 1), (77, 2), (76, 1), (72, 1), (71, 4)], 80, tr=-5 + 5)
    for b in range(40): x.note('drum', 38, b, .2, 34 + 12 * (b % 4 == 0)); (b % 2 == 0) and [x.note('drum', 38, b + .5 + i / 4, .1, 24) for i in (0, 1)]; (b % 4 == 0) and x.note(TAI, 38, b, 1, 78)
    x = cue('3c', s_('d8', -.2), s_('d9', .9), 5, .92, fi=.7, fo=.9); q = ['F', 'C', 'G', 'Am', 'F']; x.pad(SLOW, q, 60, 60, oct2=True); x.bass(CB, q, 54); x.mel(CEL, [(69, 2), (72, 1), (77, 1), (76, 3), (72, 1), (74, 2), (71, 1), (67, 1), (72, 4), (69, 4)], 82, tr=-12 + 12); x.arp(HARP, q, 38, 64)
    x = cue('3d', s_('d9', 1.1), e_('d10', .3), 5, 1.05, fi=.2, fo=.8); q = ['Am', 'Bb', 'Am', 'Bb', 'E']; x.dyn = [(0, .55), (1.2, 1.1), (5, 1)]; x.pad(TREM, q, 72, 62, oct2=True); x.bass(CB, q, 80, 29, pat=[(i / 16, .06) for i in range(16)]); x.hits(TAI, 38, [4, 5, 6, 6.5, 7, 8, 9.5, 10, 11, 12, 12.5, 13, 14, 15, 16, 17], 92); x.hits(TBN, 45, [4, 8, 12, 16], 84, 1.5); x.hits(TBN, 46, [4, 8, 12, 16], 70, 1.5)
    x = cue('3e', s_('d11', -.4), C[4] + .4, 5, .84, fi=.8, fo=1.6); q = ['Dm', 'Am', 'F', 'E', 'Am']; x.pad(SLOW, q, 46, 55); x.bass(CB, q, 46); x.mel(CEL, [(74, 2), (77, 1), (76, 1), (72, 2), (69, 2), (69, 1), (67, 1), (65, 1), (69, 1), (68, 4), (69, 4)], 82, tr=-12)
    # ---- 4
    x = cue('4a', C[4], s_('e4', -.3), 8, .84, fi=1., fo=.8); q = ['Dm', 'Dm', 'Bb', 'Dm', 'Gm', 'Dm', 'A', 'A']; x.pad(OOH, q, 54, 48); x.bass(CB, q, 58, 29); x.hits(TAI, 34, [0, 8, 16, 24, 28], 96, 4); x.hits(TAI, 38, [7.5, 15.5, 23.5], 60); x.mel(SHAKU, [(0, 2), (74, 2), (72, .5), (74, 3.5), (0, 2), (69, 1), (67, 1), (69, 4), (0, 2), (72, 1), (69, 1), (67, 1), (65, 1), (64, 4)], 62)
    x = cue('4b', s_('e4', -.3), s_('e6', -.2), 6, .98, fi=.5, fo=.8); q = ['Dm', 'F', 'Gm', 'Bb', 'Dm', 'A']; x.dyn = [(0, .75), (3, 1.05), (6, .95)]; x.pad(STR, q, 62, 58, oct2=True); x.bass(CB, q, 66, 29); x.hits(TAI, 34, [0, 4, 8, 12, 16, 20, 22], 88, 3); x.mel(CEL, [(62, 2), (65, 1), (69, 1), (72, 1.5), (70, .5), (69, 2), (70, 2), (67, 1), (74, 1), (74, 4), (69, 2), (65, 1), (62, 1), (64, 4)], 84); x.pad(CHO, q[2:], 50, 62, bar=2)
    x = cue('4c', s_('e6', -.2), C[5] + .2, 5, .72, fi=.6, fo=.7); q = ['Dm', 'Dm', 'Bb', 'A', 'A']; x.pad(OOH, q, 46, 50); x.bass(CB, q, 46, 29); x.mel(PNO, [(74, 2), (69, 2), (65, 4), (70, 2), (69, 2), (64, 4)], 62); x.hits(CB, 33, [12 + i / 2 for i in range(16)], 58, .4)
    # ---- 5
    x = cue('5a', C[5], s_('f7', -.3), 14, .84, fi=.4, fo=.9); q = ['Am', 'Am', 'F', 'G', 'Am', 'Am', 'F', 'E', 'Am', 'G', 'F', 'Dm', 'E', 'E']; x.dyn = [(0, .7), (4, .95), (14, 1.08)]; x.arp(PIZ, q, 66, 57, order=(0, 1, 2, 1), acc=14); x.bass(CB, q, 66, 33, pat=((0, .2), (.5, .2))); x.pad(SLOW, q, 42, 60); x.mel(CLS, [(76, 1), (0, 1), (74, 1), (0, 1), (72, 2), (69, 2)] * 2, 40, bar=4); x.mel(VIO, [(69, 2), (72, 1), (76, 1), (74, 1.5), (72, .5), (69, 2), (69, 2), (71, 1), (72, 1), (71, 4), (72, 2), (76, 2), (74, 4)], 60, bar=6)
    for b in range(56): x.note('drum', 42, b, .1, 26 + 10 * (b % 2 == 0)); x.note('drum', 42, b + .5, .1, 18)
    x = cue('5b', s_('f7', -.3), C[6] + .2, 8, .86, fi=.4, fo=1.2); q = ['Dm', 'Dm', 'Bb', 'A', 'Dm', 'Bb', 'Am', 'E']; x.pad(TREM, q[:5], 48, 62); x.bass(CB, q, 60, 29); x.hits(TIM, 38, [0, 8, 14, 15], 74); x.pad(SLOW, q[5:], 52, 57, bar=5); x.mel(HRN, [(64, 1), (69, 3), (72, 1), (71, 1), (68, 2), (69, 4)], 66, bar=5)
    # ---- 6
    x = cue('6a', C[6], s_('g7', -.1), 12, .74, fi=1.2, fo=.5); x.dyn = [(0, .65), (6, .85), (12, 1.35)]; q = ['Am', 'Am', 'F', 'F', 'Am', 'Am', 'F', 'F', 'Dm', 'Dm', 'E', 'E']; x.bass(CB, q, 52, 33); x.pad(TREM, q[2:], 36, 62, bar=2); x.mel(VIO, [(88, 48)], 34); x.hits(CB, 45, [i for i in range(16, 48)], 44, .3); x.hits(TAI, 36, [i * 4 for i in range(4, 12)], 52)
    x = cue('6b', s_('g8', .1), s_('g10', -.2), 4, .84, fi=.6, fo=.8); q = ['Am', 'Bb', 'Am', 'E']; x.pad(OOH, q, 56, 50); x.bass(CB, q, 60, 29); x.pad(TREM, q, 40, 66); x.hits(TIM, 33, [0, 8, 14], 70)
    x = cue('6c', e_('g10', .15), s_('g11', -.1), 4, 1.12, fi=.2, fo=1.1); q = ['F', 'G', 'Am', 'Am']; x.pad(STR, q, 80, 60, oct2=True); x.bass(CB, q, 84); x.mel(HRN, [(65, 2), (64, 1), (65, 1), (67, 2), (69, 1), (71, 1), (72, 4), (69, 4)], 84); x.hits(TAI, 38, [0, 4, 8], 96); x.hits(TIM, 45, [8], 100, 4)
    x = cue('6d', s_('g11', -.1), C[7] + .3, 5, .72, fi=.5, fo=1.3); q = ['Dm', 'Am', 'F', 'C', 'F']; x.pad(SLOW, q, 44, 57); x.bass(CB, q, 44); x.mel(PNO, [(65, 2), (62, 2), (64, 4)], 54); x.pad(ORG, q[2:], 34, 60, bar=2)
    # ---- 7
    x = cue('7', C[7], e_('h8', .1), 18, .84, fi=.8, fo=.4); q = ['Am', 'E/Ab', 'G', 'D/Gb', 'F', 'C/E', 'Dm', 'E', 'Am', 'E/Ab', 'G', 'D/Gb', 'F', 'C/E', 'Dm', 'E', 'F', 'E']; x.dyn = [(0, .75), (8, .95), (14, .85), (18, 1.2)]; x.pad(SLOW, q, 54, 60); x.bass(CB, q, 58, 29); x.arp(PNO, q[:8], 40, 57, div=4, order=(0, 1, 2, 1), ln=1.2); x.mel(CEL, [(69, 3), (71, 1), (68, 4), (67, 3), (69, 1), (66, 4), (65, 2), (69, 2), (67, 4), (65, 1), (69, 1), (74, 2), (71, 4)], 74, bar=8); x.hits(TIM, 33, [32, 40, 48, 56], 58); x.roll(TIM, 33, 64, 71.6, 20, 92, 6)
    # ---- 8
    x = cue('8', C[8], C[9] + .2, 12, .74, fi=.8, fo=1.3); q = ['F', 'C', 'G', 'Am', 'F', 'C', 'Dm', 'G', 'F', 'C', 'Dm', 'Am']; x.pad(SLOW, q, 46, 60); x.bass(CB, q, 44); x.arp(KOTO, q[:8], 52, 64, order=(0, 2, 1, 3, 2, 1, 3, 2)); x.mel(FLU, [(72, 2), (69, 1), (72, 1), (76, 3), (74, 1), (74, 2), (71, 2), (72, 4)], 54); x.mel(PNO, CHIBA, 66, bar=9); x.mel(PNO, [(57, 4)], 56, bar=11)
    # ---- 9
    x = cue('9', C[9], C[10] + .1, 9, .70, fi=.8, fo=1.4); q = ['Am', 'F', 'C', 'Dm', 'F', 'C', 'E', 'Am', 'Am']; x.pad(SLOW, q, 44, 57); x.bass(CB, q, 42); x.mel(BOX, MOTHER, 62, k=8 * 4 / sum(d for _, d in MOTHER)); x.mel(CEL, [(69, 4), (72, 2), (69, 2), (67, 4), (65, 2), (69, 2), (72, 4), (67, 4), (68, 4), (69, 4)], 58, tr=-12)
    # ---- 10
    x = cue('10', C[10], e_('k5', .1), 12, .84, fi=.8, fo=.5); q = ['C', 'G/B', 'Am', 'F', 'C', 'G/B', 'Am', 'F', 'C/E', 'F', 'Dm', 'Gsus']; x.dyn = [(0, .7), (6, 1.0), (10, 1.1), (12, .8)]; x.arp(PNO, q, 54, 64, order=(0, 2, 3, 2, 1, 2, 3, 2)); x.pad(STR, q, 50, 60); x.bass(CB, q, 54); x.mel(HRN, [(67, 2), (72, 1), (74, 1), (74, 3), (71, 1), (72, 2), (76, 2), (77, 3), (76, 1), (76, 2), (72, 2), (77, 2), (76, 1), (74, 1), (74, 4), (72, 4)], 66, bar=4)
    # ---- 11
    x = cue('11a', C[11], e_('m4', .9), 9, .62, fi=1.4, fo=1.2); q = ['Am', 'Am', 'F', 'C', 'Dm', 'Am', 'F', 'E', 'Am']; x.pad(SLOW, q, 38, 57); x.bass(CB, q, 40); x.mel(PNO, [(76, 4), (72, 2), (69, 2), (69, 4), (67, 4)], 52); x.mel(KOTO, CHIBA + [(64, 4)], 60, bar=5)
    x = cue('11b', s_('m5', -.3), e_('m6', .3), 6, .76, fi=.8, fo=.9); q = ['F', 'C', 'Dm', 'Am', 'F', 'Gsus']; x.pad(SLOW, q, 56, 60, oct2=True); x.bass(CB, q, 50); x.pad(CHO, q, 40, 64); x.mel(CEL, [(69, 2), (72, 1), (77, 1), (76, 4), (74, 2), (69, 1), (65, 1), (64, 4), (69, 2), (72, 2), (74, 4)], 70)
    x = cue('11c', s_('m9', -.3), s_('m10', -.1), 8, .30, fi=.5, fo=.6)   # a far waltz behind a window
    for i, c in enumerate(['F', 'C', 'C', 'F', 'F', 'Bb', 'C', 'F']): x.note(ACC, bas(c, 41), i * 4, 1.2, 60); [x.note(ACC, k, i * 4 + j, .9, 48) for j in (4 / 3, 8 / 3) for k in near(c, None, 62)]
    x.mel(ACC, [(77, 2.67), (76, 1.33), (72, 4), (74, 2.67), (76, 1.33), (77, 4), (81, 2.67), (77, 1.33), (74, 4), (72, 1.33), (74, 1.33), (76, 1.33), (77, 4)], 70)
    x = cue('11d', s_('m10', -.1), C[12] + .3, 5, .84, fi=.5, fo=1.6); q = ['Dm', 'Bb', 'Gm', 'A', 'Dm']; x.pad(SLOW, q, 54, 53); x.bass(CB, q, 60, 29); x.hits(TIM, 38, [0, 8, 16], 72, 3); x.mel(CEL, [(69, 2), (65, 2), (62, 2), (65, 2), (67, 3), (65, 1), (64, 4), (62, 4)], 70)
    # ---- 12
    x = cue('12a', C[12], s_('n3', -.1), 8, .82, fi=1., fo=.4); x.dyn = [(0, .7), (4, .85), (8, 1.3)]; x.pad(SLOW, THC, 54, 60); x.bass(CB, THC, 50); x.mel(FLU, TH, 70); x.pad(STR, THC[4:], 52, 67, bar=4); x.roll(TIM, 40, 27, 32, 20, 96, 6)
    x = cue('12b', s_('n3', -.1), s_('n4', .2), 5, 1.22, fi=.05, fo=1.4); x.dyn = [(0, .72), (2.3, .78), (2.65, 1.15), (5, 1)]; q = ['A', 'D/A', 'E/A', 'A', 'A']; x.pad(STR, q, 88, 61, oct2=True); x.pad(CHO, q, 66, 66); x.bass(CB, q, 90); x.mel(HRN, [(69, 2), (73, 1), (76, 1), (78, 2), (76, 1), (74, 1), (76, 2), (80, 2), (81, 8)], 92); x.mel(VIO, [(81, 2), (85, 1), (88, 1), (90, 2), (88, 1), (86, 1), (88, 2), (92, 2), (93, 8)], 66); x.hits(TIM, 45, [0, 8, 12], 112, 4); x.hits(TAI, 40, [0, 2, 4, 6, 8, 10, 12], 92)
    x = cue('12c', s_('n4', -.1), s_('n6', -.3), 9, .70, fi=1., fo=1.2); q = ['Am', 'F', 'Dm', 'E', 'Am', 'F', 'C', 'E', 'Am']; x.pad(SLOW, q, 44, 57); x.bass(CB, q, 44); x.mel(VIO, [(76, 2), (72, 2), (69, 4), (74, 2), (69, 2), (68, 4), (72, 2), (71, 1), (69, 1), (72, 4), (67, 2), (64, 2), (64, 4), (69, 4)], 50)
    x = cue('12d', s_('n6', -.3), s_('n9', -.2), 9, .86, fi=.6, fo=1.); q = ['F', 'C', 'Dm', 'Am', 'F', 'C/E', 'F', 'G', 'C']; x.dyn = [(0, .75), (6, 1.05), (9, .9)]; x.pad(SLOW, q, 54, 60, oct2=True); x.bass(CB, q, 50); x.mel(PNO, CHIBA + CHIBA, 64); x.arp(HARP, q[4:], 40, 64, bar=4); x.mel(CEL, [(69, 2), (72, 1), (77, 1), (76, 3), (72, 1), (77, 2), (76, 1), (74, 1), (74, 2), (76, 1), (71, 1), (72, 4)], 80, bar=4)
    x = cue('12e', s_('n9', -.2), C[13], 10, 1.02, fi=.4, fo=2.4, tail=3.); q = ['Am', 'F', 'C', 'G', 'Am', 'F', 'G', 'A', 'D/A', 'A']; x.dyn = [(0, .62), (4, .8), (6, 1.12), (10, .9)]; x.pad(STR, q, 68, 60, oct2=True); x.bass(CB, q, 72); x.arp(KOTO, q[:6], 48, 62); x.mel(HRN, [(69, 2), (72, 1), (76, 1), (74, 1.5), (72, .5), (69, 2), (67, 2), (72, 1), (74, 1), (71, 2), (74, 2), (76, 2), (72, 1), (69, 1), (77, 1.5), (76, .5), (72, 2), (74, 2), (79, 2), (76, 4), (78, 2), (74, 2), (73, 4)], 80); x.hits(TIM, 45, [28, 36], 100, 4); x.roll(TIM, 43, 26, 28, 40, 96, 6); x.hits(TAI, 40, [16, 20, 24, 26, 28, 32, 36], 84); x.pad(CHO, q[6:], 58, 66, bar=6)
if __name__ == '__main__':
    os.makedirs('son', exist_ok=True); score(); want = sys.argv[1:]; M = {m['name']: m for m in json.load(open('son/musica.json'))} if os.path.exists('son/musica.json') else {}
    for c in Q:
        if want and not any(c.name == w or c.name.rstrip('abcde') == w for w in want): continue
        M[c.name] = render(c)
    json.dump([M[c.name] for c in Q if c.name in M], open('son/musica.json', 'w'))
