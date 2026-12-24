"""Every sound effect of the film, made with numpy only. fx(name, seconds, seed) -> mono or stereo array at 48 kHz, peak about 1."""
import numpy as np, pickle, os, zlib
from scipy.signal import butter, sosfilt, resample_poly, fftconvolve
SR = 48000
def flt(x, f, k, o=2): return sosfilt(butter(o, f, k, fs=SR, output='sos'), x, axis=0)
T = lambda s: np.arange(int(s * SR)) / SR
def norm(x, p=1.): m = np.abs(x).max(); return x / m * p if m > 0 else x
def slow(r, n, step, lo, hi):   # a smooth random curve
    k = np.arange(0, n / SR + 2 * step, step); return np.interp(np.arange(n) / SR, k, r.uniform(lo, hi, len(k)))
def st(f, r, d):   # two different noises for width
    return np.stack([f(r, d), f(r, d)], 1)
def room(x, sec=1.6, mix=.35, dark=3000, seed=3):
    r = np.random.default_rng(seed); u = T(sec); x = x if x.ndim > 1 else np.stack([x, x], 1); x = np.concatenate([x, np.zeros((int(sec * SR), 2))]); ir = np.stack([flt(r.standard_normal(len(u)), dark, 'low') * np.exp(-u * 4.2 / sec) for _ in (0, 1)], 1)
    w = np.stack([fftconvolve(x[:, c], ir[:, c])[:len(x)] for c in (0, 1)], 1); return x * (1 - mix) + norm(w, np.abs(x).max()) * mix
def fade(x, a=.4, b=.6):
    n = len(x); e = np.ones(n); i, j = min(n, int(a * SR)), min(n, int(b * SR)); e[:i] *= np.linspace(0, 1, i); e[n - j:] *= np.linspace(1, 0, j); return x * (e if x.ndim == 1 else e[:, None])
def drops(r, n, rate, make):   # many small events thrown over n samples
    x = np.zeros(n); t = r.exponential(1 / rate)
    while t < n / SR: e = make(r); i = int(t * SR); e = e[:n - i]; x[i:i + len(e)] += e; t += r.exponential(1 / rate)
    return x
def click(r, f0, f1, dec, g=1.): u = T(5 / dec); return flt(r.standard_normal(len(u)), [f0, f1], 'band') * np.exp(-u * dec) * g
F = {}
def fxd(n):
    def w(f): F[n] = f; return f
    return w
@fxd('viento')
def _(r, d): return fade(st(lambda r, d: (lambda n: flt(r.standard_normal(n), 380, 'low') * slow(r, n, .7, .3, 1.) + flt(r.standard_normal(n), [420, 900], 'band', 1) * slow(r, n, .9, 0, .5) ** 2 * .7)(int(d * SR)), r, d), .8, 1.)
@fxd('vapor')
def _(r, d): return fade(st(lambda r, d: (lambda n: flt(r.standard_normal(n), [900, 7500], 'band') * slow(r, n, .5, .25, 1.) ** 1.6 * .8 + flt(r.standard_normal(n), 260, 'low') * .6)(int(d * SR)), r, d), .3, .9)
@fxd('soplido')   # one burst of steam
def _(r, d): u = T(d); return st(lambda r, d: flt(r.standard_normal(len(u)), [700, 8000], 'band') * np.interp(u, (0, .06, .3, d), (0, 1, .5, 0)) + flt(r.standard_normal(len(u)), 200, 'low') * np.exp(-u * 4), r, d)
_talk = None
@fxd('murmullo')
def _(r, d):
    global _talk
    if _talk is None: _z = np.load('murmullo.npz'); _talk = [flt(resample_poly(_z[f'a{i}'].astype(np.float64) * _z['peak'] / 32000, 4, 1), [180, 1300], 'band') for i in range(len(_z.files) - 1)]
    n = int(d * SR); x = np.zeros((n, 2)); t = -.8
    while t < d: a = _talk[int(r.integers(len(_talk)))]; a = resample_poly(a, 100, int(r.uniform(88, 116))); i = int(t * SR); a = a[max(0, -i):]; i = max(0, i); a = a[:n - i]; p = r.uniform(0, 1); x[i:i + len(a)] += a[:, None] * np.array([np.sqrt(1 - p), np.sqrt(p)]) * r.uniform(.3, 1); t += r.exponential(.09)
    return fade(x, .7, .9)
@fxd('rieles')   # wheels over the rail joints
def _(r, d, v=1.):
    n = int(d * SR); x = flt(r.standard_normal(n), 170, 'low') * slow(r, n, .3, .6, 1.) * .9 + flt(r.standard_normal(n), [300, 1200], 'band') * .10; P = .62 / v; t = .05
    while t < d:
        for q in (0, .115 / v): i = int((t + q) * SR); e = click(r, 250, 2600, 38, .9) + 0; e = e[:max(0, n - i)]; x[i:i + len(e)] += e
        t += P
    return fade(x, .5, .8)
@fxd('locomotora')   # chuffing that slows down to a stop
def _(r, d):
    n = int(d * SR); x = flt(r.standard_normal(n), 120, 'low') * np.linspace(1, .3, n) * .8; t = 0; gap = .24
    while t < d - .5: L = T(min(.5, gap * 1.6)); e = flt(r.standard_normal(len(L)), [220, 2400], 'band') * np.interp(L, (0, .02, L[-1] * .5, L[-1]), (0, 1, .35, 0)); i = int(t * SR); e = e[:n - i]; x[i:i + len(e)] += e * (1 - .5 * t / d); t += gap; gap *= 1.085
    return fade(x, .4, .5)
@fxd('silbato')
def _(r, d): u = T(d); e = np.interp(u, (0, .10, d - .35, d), (0, 1, .85, 0)); v = 1 + .004 * np.sin(2 * np.pi * 5.2 * u) - .05 * np.exp(-u * 9); return room(sum(g * np.sin(2 * np.pi * np.cumsum(f * v) / SR) for f, g in ((466, .5), (587, .45), (698, .4), (932, .16), (1174, .12))) * e + flt(r.standard_normal(len(u)), [1500, 6000], 'band') * e * .12, 2.6, .5, 2400)
@fxd('campana')   # small station bell, three strokes
def _(r, d):
    x = np.zeros(int(d * SR))
    for t in (0, .55, 1.1): u = T(1.6); e = sum(g * np.sin(2 * np.pi * f * u) * np.exp(-u * q) for f, g, q in ((1180, .5, 3), (2380, .3, 5), (3570, .16, 8))); i = int(t * SR); e = e[:max(0, len(x) - i)]; x[i:i + len(e)] += e
    return room(x, 1.8, .35)
@fxd('campanon')   # one deep bell
def _(r, d): u = T(d); return room(sum(g * np.sin(2 * np.pi * f * u + p) * np.exp(-u * q) for f, g, q, p in ((98, .8, .55, 0), (196.8, .6, .8, 1), (233, .42, .9, 2), (294.5, .34, 1.2, .5), (392, .28, 1.6, 0), (588, .16, 2.4, 1), (787, .10, 3.4, 2))) * np.minimum(1, u / .004), 2.5, .4)
@fxd('tic')
def _(r, d): u = T(.12); return (np.sin(2 * np.pi * 2350 * u) * .5 + np.sin(2 * np.pi * 3700 * u) * .25) * np.exp(-u * 95) + click(r, 900, 5000, 160, 1.4)[:len(u)] if len(click(r, 900, 5000, 160)) >= len(u) else click(r, 900, 5000, 160, 1.4)
@fxd('relojes')   # a clock ticking; acc: it runs faster and faster
def _(r, d, paso=.5, acc=1.):
    n = int(d * SR); x = np.zeros(n); t = 0.; k = 0
    while t < d: u = T(.10); f = 1 if k % 2 else .86; e = (np.sin(2 * np.pi * 2300 * f * u) * .5 + np.sin(2 * np.pi * 3800 * f * u) * .25) * np.exp(-u * 100) + flt(r.standard_normal(len(u)), [900, 5200], 'band') * np.exp(-u * 150) * 1.2; i = int(t * SR); e = e[:n - i]; x[i:i + len(e)] += e; t += max(.045, paso); paso *= acc; k += 1
    return room(x, .9, .22)[:n]
@fxd('corazon')
def _(r, d, bpm=66):
    n = int(d * SR); x = np.zeros(n); t = 0
    while t < d:
        for q, g in ((0, 1), (.24, .7)): u = T(.30); e = np.sin(2 * np.pi * np.cumsum(46 + 34 * np.exp(-u * 40)) / SR) * np.exp(-u * 15) * g; i = int((t + q) * SR); e = e[:max(0, n - i)]; x[i:i + len(e)] += e
        t += 60 / bpm
    return x
@fxd('tiro')   # pistol shot in a station: crack, body, echo off the roof
def _(r, d): u = T(d); x = np.tanh(3.2 * r.standard_normal(len(u)) * np.exp(-u * 75)) * .9 + flt(r.standard_normal(len(u)), [80, 620], 'band') * np.exp(-u * 9) * 1.5 + np.sin(2 * np.pi * np.cumsum(58 + 90 * np.exp(-u * 45)) / SR) * np.exp(-u * 9) * .9; e = flt(r.standard_normal(len(u)), [280, 2400], 'band') * np.exp(-u * 6); x = x + .5 * np.roll(e, int(.13 * SR)) + .3 * np.roll(e, int(.29 * SR)); return room(np.tanh(x), 2.8, .34, 2600)
@fxd('fusil')   # far rifle shot
def _(r, d): return room(flt(np.tanh(3 * r.standard_normal(int(d * SR)) * np.exp(-T(d) * 55)), 4200, 'low') + flt(r.standard_normal(int(d * SR)), [90, 700], 'band') * np.exp(-T(d) * 7) * .9, 3., .55, 1800)
@fxd('destello')
def _(r, d): u = T(.7); return flt(r.standard_normal(len(u)), [700, 9000], 'band') * np.exp(-u * 12) * .5 + flt(r.standard_normal(len(u)), 240, 'low') * np.exp(-u * 7)
@fxd('golpe')
def _(r, d): u = T(2.2); return np.sin(2 * np.pi * np.cumsum(39 * (1 + 1.3 * np.exp(-u * 24))) / SR) * np.exp(-u * 3.2) + .35 * flt(r.standard_normal(len(u)), [100, 800], 'band') * np.exp(-u * 12)
@fxd('sello')   # a heavy stamp on paper and wood
def _(r, d): u = T(.9); return np.sin(2 * np.pi * np.cumsum(70 * (1 + 1.1 * np.exp(-u * 40))) / SR) * np.exp(-u * 13) + flt(r.standard_normal(len(u)), [250, 3200], 'band') * np.exp(-u * 30) * .8
@fxd('tela')
def _(r, d): n = int(d * SR); return flt(r.standard_normal(n), [700, 4800], 'band') * np.interp(T(d), np.linspace(0, d, 9), [0, .7, .25, 1, .35, .8, .2, .4, 0])
@fxd('metal')
def _(r, d):
    x = np.zeros(int(.7 * SR))
    for t, g in ((0, .8), (.07, .5), (.30, 1), (.36, .6)): u = T(.10); e = (np.sin(2 * np.pi * r.uniform(1900, 2600) * u) * .4 + np.sin(2 * np.pi * r.uniform(3600, 5200) * u) * .3 + flt(r.standard_normal(len(u)), [1200, 8000], 'band') * .7) * np.exp(-u * 60) * g; i = int(t * SR); x[i:i + len(e)] += e
    return x
@fxd('papel')
def _(r, d): u = T(.8); return flt(r.standard_normal(len(u)), [1500, 8500], 'band') * np.interp(u, (0, .1, .22, .32, .55, .8), (0, 1, .2, .8, .3, 0))
@fxd('pincel')   # brush on paper
def _(r, d): return fade(drops(r, int(d * SR), 2.6, lambda r: (lambda L: flt(r.standard_normal(len(L)), [1100, 5200], 'band') * np.hanning(len(L)) * r.uniform(.4, 1))(T(r.uniform(.14, .38)))), .1, .3)
@fxd('grillos')
def _(r, d):
    n = int(d * SR); x = np.zeros((n, 2)); u = np.arange(n) / SR
    for f, p, s in ((4150, .3, .0), (4420, .75, .4), (3890, .55, .2)): x += (np.sin(2 * np.pi * f * u) * np.clip(np.sin(2 * np.pi * 31 * u + s), 0, 1) * (np.sin(2 * np.pi * (.8 + s) * u + s * 9) > -.1))[:, None] * np.array([1 - p, p])
    return fade(x, .6, .8)
@fxd('alas')   # birds taking off
def _(r, d):
    n = int(d * SR); x = np.zeros((n, 2))
    for k in range(16):
        t = r.uniform(0, .5); f = r.uniform(9, 15); p = r.uniform(.1, .9)
        while t < d: L = T(.05); e = flt(r.standard_normal(len(L)), [350, 2600], 'band') * np.hanning(len(L)) * np.exp(-t * 1.5); i = int(t * SR); e = e[:n - i]; x[i:i + len(e)] += e[:, None] * np.array([1 - p, p]); t += 1 / f
    return x
@fxd('fuego')
def _(r, d): n = int(d * SR); return fade(flt(r.standard_normal(n), [90, 500], 'band') * slow(r, n, .15, .3, 1.) * .5 + drops(r, n, 16, lambda r: click(r, 900, 7000, r.uniform(120, 420), r.uniform(.2, 1.6))), .4, .6)
@fxd('lluvia')
def _(r, d): return fade(st(lambda r, d: (lambda n: flt(r.standard_normal(n), [1100, 9500], 'band') * slow(r, n, 1.2, .7, 1.) * .55 + flt(r.standard_normal(n), 420, 'low') * .25 + drops(r, n, 38, lambda r: click(r, 700, 5200, r.uniform(90, 260), r.uniform(.2, 1.2))))(int(d * SR)), r, d), .8, 1.)
@fxd('trueno')
def _(r, d): u = T(d); return st(lambda r, d: flt(r.standard_normal(len(u)), 160, 'low') * np.interp(u, (0, .15, .5, .8, 1.4, d), (0, 1, .5, .9, .4, 0)) * 1.4 + flt(r.standard_normal(len(u)), [160, 700], 'band') * np.exp(-u * 3) * .35, r, d)
@fxd('olas')
def _(r, d): u = T(d); return fade(st(lambda r, d: flt(r.standard_normal(len(u)), [200, 3800], 'band') * (np.clip(np.sin(2 * np.pi * u / 4.6 - 1.2), 0, 1) ** 1.6 + .16) + flt(r.standard_normal(len(u)), 200, 'low') * .5, r, d), .6, .9)
@fxd('rio')
def _(r, d): return fade(st(lambda r, d: (lambda n: flt(r.standard_normal(n), [350, 2600], 'band') * slow(r, n, .25, .5, 1.) + drops(r, n, 24, lambda r: (lambda L: np.sin(2 * np.pi * np.cumsum(r.uniform(400, 1100) * (1 + 1.2 * L / L[-1])) / SR) * np.hanning(len(L)) * r.uniform(.2, .9))(T(r.uniform(.03, .09)))))(int(d * SR)), r, d), .5, .8)
@fxd('pasos')   # one walker
def _(r, d, gap=.56):
    n = int(d * SR); x = np.zeros(n); t = .08
    while t < d: e = click(r, 160, 2000, 42, r.uniform(.7, 1.)); i = int(t * SR); e = e[:n - i]; x[i:i + len(e)] += e; t += gap * r.uniform(.96, 1.04)
    return x
@fxd('marcha')   # many boots together
def _(r, d, gap=.52):
    n = int(d * SR); x = np.zeros((n, 2)); t = .05
    while t < d:
        for _ in range(20): e = click(r, 130, 1700, r.uniform(30, 60), r.uniform(.2, .7)); i = int(max(0, t + r.normal(0, .017)) * SR); e = e[:max(0, n - i)]; p = r.uniform(0, 1); x[i:i + len(e)] += e[:, None] * np.array([1 - p, p])
        t += gap
    return x
@fxd('nieve')   # steps in snow
def _(r, d, gap=.72):
    n = int(d * SR); x = np.zeros(n); t = .1
    while t < d: L = T(.26); e = drops(r, len(L), 220, lambda r: click(r, 1500, 7000, 400, r.uniform(.3, 1))) * np.hanning(len(L)) + flt(r.standard_normal(len(L)), [300, 1500], 'band') * np.hanning(len(L)) * .5; i = int(t * SR); e = e[:n - i]; x[i:i + len(e)] += e; t += gap * r.uniform(.95, 1.05)
    return x
@fxd('chirrido')   # door hinge
def _(r, d): u = T(.9); f = 190 + 150 * (u / .9) ** 2 + 24 * np.sin(2 * np.pi * 9 * u); return room(flt(np.sign(np.sin(2 * np.pi * np.cumsum(f) / SR)) * (.5 + .5 * np.sin(2 * np.pi * 33 * u)), [500, 2600], 'band') * np.interp(u, (0, .15, .7, .9), (0, .6, 1, 0)), 1.4, .3)
@fxd('portazo')
def _(r, d): u = T(1.8); return room(np.sin(2 * np.pi * np.cumsum(41 * (1 + 1.2 * np.exp(-u * 26))) / SR) * np.exp(-u * 5) + .9 * flt(r.standard_normal(len(u)), [120, 1100], 'band') * np.exp(-u * 13) + sum(g * np.sin(2 * np.pi * f * u) * np.exp(-u * 5) for f, g in ((187, .16), (311, .12), (523, .10), (871, .06))), 2., .35)
@fxd('cerrojo')
def _(r, d):
    x = np.zeros(int(.9 * SR))
    for t, g, f in ((0, .7, 900), (.26, 1, 620)): u = T(.35); e = (flt(r.standard_normal(len(u)), [400, 5000], 'band') * np.exp(-u * 45) + np.sin(2 * np.pi * f * u) * np.exp(-u * 28) * .5 + np.sin(2 * np.pi * f * 2.7 * u) * np.exp(-u * 34) * .3) * g; i = int(t * SR); x[i:i + len(e)] += e
    return room(x, 1.2, .3)
@fxd('golpes')   # fists on a wooden door
def _(r, d):
    n = int(d * SR); x = np.zeros(n)
    for t in (0, .28, .55, 1.35, 1.60, 1.84, 2.08):
        if t < d - .3: u = T(.5); e = np.sin(2 * np.pi * np.cumsum(88 * (1 + .8 * np.exp(-u * 60))) / SR) * np.exp(-u * 20) + flt(r.standard_normal(len(u)), [150, 1500], 'band') * np.exp(-u * 34) * .7; i = int(t * SR); e = e[:n - i]; x[i:i + len(e)] += e * r.uniform(.8, 1)
    return room(x, 1., .28)
@fxd('prensa')   # printing press
def _(r, d):
    n = int(d * SR); x = flt(r.standard_normal(n), 200, 'low') * .25; t = 0
    while t < d:
        for q, f0, f1, g in ((0, 90, 900, 1), (.20, 600, 3500, .45), (.38, 150, 1400, .7), (.55, 1500, 6000, .28)): e = click(r, f0, f1, 24, g); i = int((t + q) * SR); e = e[:max(0, n - i)]; x[i:i + len(e)] += e
        t += .74
    return fade(x, .3, .5)
@fxd('telegrafo')
def _(r, d):
    n = int(d * SR); x = np.zeros(n); t = 0
    while t < d: L = r.choice([.06, .17]); u = T(L); e = np.sin(2 * np.pi * 720 * u) * np.minimum(1, np.minimum(u, L - u) / .004) * .4; c = click(r, 1200, 6000, 200, .8); i = int(t * SR); e = e[:n - i]; x[i:i + len(e)] += e; c = c[:n - i]; x[i:i + len(c)] += c; t += L + r.choice([.06, .06, .18])
    return x
@fxd('cable')   # a wire snaps
def _(r, d): u = T(1.4); return (np.sin(2 * np.pi * np.cumsum(900 * np.exp(-u * 2.2) + 120) / SR) * np.exp(-u * 5) * .7 + np.sin(2 * np.pi * np.cumsum(1370 * np.exp(-u * 2.6) + 160) / SR) * np.exp(-u * 6) * .4 + flt(r.standard_normal(len(u)), [1800, 9000], 'band') * np.exp(-u * 60) * 1.4)
@fxd('sable')   # a blade leaves its sheath
def _(r, d): u = T(1.1); return sum(g * np.sin(2 * np.pi * f * (1 + .01 * u) * u) for f, g in ((2630, .3), (3710, .28), (5480, .2), (7120, .12))) * np.interp(u, (0, .22, .3, 1.1), (0, .25, 1, 0)) ** 1.5 + flt(r.standard_normal(len(u)), [3000, 11000], 'band') * np.interp(u, (0, .1, .28, .34, 1.1), (0, .6, 1, .1, 0)) * .6
@fxd('gota')
def _(r, d): u = T(.5); return room(np.sin(2 * np.pi * np.cumsum(700 + 900 * np.minimum(1, u / .05)) / SR) * np.exp(-u * 26) * np.minimum(1, u / .003), 2.2, .55, 4000)
@fxd('monedas')
def _(r, d):
    x = np.zeros(int(1.5 * SR))
    for k in range(7): t = k * .11 + r.uniform(0, .05); u = T(.5); f = r.uniform(3200, 5200); e = (np.sin(2 * np.pi * f * u) + .6 * np.sin(2 * np.pi * f * 1.52 * u) + .3 * np.sin(2 * np.pi * f * 2.3 * u)) * np.exp(-u * r.uniform(14, 26)) * r.uniform(.4, 1); i = int(t * SR); e = e[:max(0, len(x) - i)]; x[i:i + len(e)] += e
    return x
@fxd('vals')   # placeholder for the far dinner: glasses
def _(r, d):
    n = int(d * SR); x = np.zeros(n)
    for t in np.arange(.2, d, .9): u = T(.9); f = r.uniform(1900, 2900); e = (np.sin(2 * np.pi * f * u) + .4 * np.sin(2 * np.pi * f * 2.76 * u)) * np.exp(-u * 7) * r.uniform(.4, 1); i = int((t + r.uniform(0, .3)) * SR); e = e[:max(0, n - i)]; x[i:i + len(e)] += e
    return x
@fxd('zumbido')   # ears ringing after the shots
def _(r, d): u = T(d); return (np.sin(2 * np.pi * 5200 * u) + .5 * np.sin(2 * np.pi * 5235 * u)) * np.interp(u, (0, .1, d), (0, 1, 0)) ** 2
@fxd('proyector')
def _(r, d):
    n = int(d * SR); x = flt(r.standard_normal(n), [300, 2400], 'band') * .25; t = 0
    while t < d: e = click(r, 700, 5200, 180, r.uniform(.6, 1.)); i = int(t * SR); e = e[:n - i]; x[i:i + len(e)] += e; t += 1 / 18
    return fade(x, .2, .5)
@fxd('tiza')   # chalk on a board
def _(r, d): return fade(drops(r, int(d * SR), 3.4, lambda r: np.concatenate([click(r, 900, 6000, 120, 1.)[:900], flt(r.standard_normal(int(r.uniform(.06, .18) * SR)), [2200, 7000], 'band') * .30])), .05, .2)
def fx(name, d=1., seed=1, **k):
    r = np.random.default_rng(zlib.crc32(name.encode()) % 100000 + seed); x = F[name](r, d, **k); return norm(np.asarray(x, np.float64))
if __name__ == '__main__':
    for n in F: a = fx(n, 3.); print(f'{n:11} {len(a)/SR:4.1f} s  ch {a.ndim}  rms {20*np.log10(np.sqrt(np.mean(a**2))+1e-9):6.1f}', 'NaN' if np.isnan(a).any() else '')
