import wave
import numpy as np

SR = 48000


def ma(x, k):
    if k <= 1:
        return x
    c = np.cumsum(np.concatenate([np.zeros(1), x]))
    y = (c[k:] - c[:-k]) / k
    return np.concatenate([y, np.full(k - 1, y[-1] if len(y) else 0.0)])


def _add(out, t0, sig, gain=1.0, pan=0.0):
    i0 = int(round(t0 * SR))
    if i0 < 0:
        sig = sig[-i0:]
        i0 = 0
    n = min(len(sig), len(out) - i0)
    if n <= 0:
        return
    gl = gain * min(1.0, 1 - pan)
    gr = gain * min(1.0, 1 + pan)
    out[i0:i0 + n, 0] += sig[:n] * gl
    out[i0:i0 + n, 1] += sig[:n] * gr


def whoosh(rng, dur=0.42):
    n = int(dur * SR)
    t = np.arange(n) / SR
    k = t / dur
    nz = rng.normal(0, 1, n)
    lo = ma(nz, 40)
    hi = nz - ma(nz, 8)
    sig = (lo * 3.0 * (1 - k) + hi * 0.6 * k) * np.sin(np.pi * k) ** 1.6
    return sig / (np.abs(sig).max() + 1e-9)


def tick(freq=1500, dur=0.035):
    n = int(dur * SR)
    t = np.arange(n) / SR
    return np.sin(2 * np.pi * freq * t) * np.exp(-t * 140)


def clack(rng):
    n = int(0.06 * SR)
    t = np.arange(n) / SR
    nz = rng.normal(0, 1, n)
    nz = nz - ma(nz, 6)
    return nz * np.exp(-t * 300) * 0.8 + np.sin(2 * np.pi * 650 * t) * np.exp(-t * 90) * 0.6


def impact(rng):
    n = int(0.9 * SR)
    t = np.arange(n) / SR
    f = 46 + 30 * np.exp(-t * 18)
    ph = 2 * np.pi * np.cumsum(f) / SR
    body = np.sin(ph) * np.exp(-t * 5.5)
    nz = ma(rng.normal(0, 1, n), 10) * np.exp(-t * 40) * 3
    return body + nz


def hit(rng):
    n = int(2.2 * SR)
    t = np.arange(n) / SR
    out = np.zeros(n)
    i = impact(rng)
    out[:len(i)] += i
    nz = rng.normal(0, 1, n)
    nz = nz - ma(nz, 4)
    return out + nz * np.exp(-t * 2.2) * 0.25


def flash_pop(rng):
    n = int(0.12 * SR)
    t = np.arange(n) / SR
    return rng.normal(0, 1, n) * np.exp(-t * 60) * 0.7 + np.sin(2 * np.pi * 2600 * t) * np.exp(-t * 80) * 0.3


def thump(rng):
    n = int(0.25 * SR)
    t = np.arange(n) / SR
    return np.sin(2 * np.pi * (70 + 40 * np.exp(-t * 30)) * t) * np.exp(-t * 18)


def crackle(rng, dur):
    n = int(dur * SR)
    out = np.zeros(n)
    for _ in range(int(dur * 30)):
        i = int(rng.integers(0, max(1, n - 400)))
        L = int(rng.integers(40, 300))
        out[i:i + L] += rng.normal(0, 1, L) * np.exp(-np.arange(L) / (L / 4)) * rng.uniform(0.3, 1.0)
    rumble = ma(rng.normal(0, 1, n), 200) * 6
    t = np.arange(n) / SR
    env = np.clip(np.minimum(t / 0.3, (dur - t) / 0.3), 0, 1)
    return (out * 0.6 + rumble) * env


def riser(rng, dur):
    n = int(dur * SR)
    t = np.arange(n) / SR
    k = t / dur
    nz = rng.normal(0, 1, n)
    nz = nz - ma(nz, 3)
    f = 180 + 700 * k ** 2
    ph = 2 * np.pi * np.cumsum(f) / SR
    return (nz * 0.35 + np.sin(ph) * 0.5) * k ** 2.2


def synth(total, events, seed, base_f):
    n = int(total * SR)
    t = np.arange(n) / SR
    rng = np.random.default_rng(seed)
    out = np.zeros((n, 2), np.float64)
    env = np.clip(t / 1.2, 0, 1) * np.clip((total - t) / 0.5, 0, 1)
    lfo = 0.65 + 0.35 * np.sin(2 * np.pi * 0.11 * t)
    dr = (np.sin(2 * np.pi * base_f * t) + 0.6 * np.sin(2 * np.pi * base_f * 1.5 * t + 1) +
          0.35 * np.sin(2 * np.pi * base_f * 2 * t + 2) + 0.22 * np.sin(2 * np.pi * base_f * 2.378 * t + 0.5))
    dr *= 0.05 * lfo * env
    out[:, 0] += dr
    out[:, 1] += dr
    for ch in range(2):
        br = np.cumsum(rng.normal(0, 1, n))
        br -= ma(br, 4800)
        br /= np.abs(br).max() + 1e-9
        out[:, ch] += 0.03 * br * env
    for k in range(int(total)):
        _add(out, k + 0.05, tick(1800 if k % 2 == 0 else 1450, 0.03), 0.05)
    for ev in events:
        te, kind = ev[0], ev[1]
        if kind == 'whoosh':
            _add(out, te - 0.18, whoosh(rng), 0.22, float(rng.uniform(-0.4, 0.4)))
        elif kind == 'tick':
            _add(out, te, tick(1000, 0.04), 0.09)
        elif kind == 'impact':
            _add(out, te, impact(rng), 0.55)
        elif kind == 'hit':
            _add(out, te, hit(rng), 0.6)
        elif kind == 'clack':
            _add(out, te, clack(rng), 0.16, float(rng.uniform(-0.3, 0.3)))
        elif kind == 'flash':
            _add(out, te, flash_pop(rng), 0.2)
        elif kind == 'thump':
            _add(out, te, thump(rng), 0.28)
        elif kind == 'crackle':
            _add(out, te, crackle(rng, ev[2]), 0.12)
        elif kind == 'riser':
            _add(out, te, riser(rng, ev[2]), 0.16)
    out = np.tanh(out * 1.3) / np.tanh(1.3)
    peak = np.abs(out).max()
    if peak > 0:
        out *= 0.9 / peak
    return out.astype(np.float32)


def write_wav(path, data):
    d16 = (np.clip(data, -1, 1) * 32767).astype(np.int16)
    with wave.open(path, 'wb') as w:
        w.setnchannels(2)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes(d16.tobytes())
