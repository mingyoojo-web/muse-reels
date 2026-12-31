"""Newsreel engine: the look and sound the user approved on 2026-12-21 (old press photo, only red in colour, Korean crowds
shouting 대한독립만세). Free and local: canvas + WebGL in headless Chrome, Kokoro narration, our own stems in sound/.

  python3 newsreel.py <module> <en|es> <n> plan      narrate (cached), check the 8 slots, write plan.json + mix.wav, print the shots
  python3 newsreel.py <module> <en|es> <n> stills    one still per shot -> <project>/sheet_*.jpg (look at all of them)
  python3 newsreel.py <module> <en|es> <n> film      film one part per call-free worker, resume where it stopped, then join -> final mp4
The episode's cover (thumb=dict(...), see ../thumbs/README.md) becomes the first frame of the final file; without it the plan stops.
Modules are the hf_*.py episode modules in ../hyperframes (same format, same script8 check). See README.md for the shot tags."""
import hashlib, json, math, os, re, subprocess, sys, time
import numpy as np, soundfile as sf
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(HERE, '..', 'hyperframes'), os.path.join(HERE, '..', 'scripts'), os.path.join(HERE, '..', 'thumbs')]
import hfreel, thumb, first_frame
from scipy.signal import butter, sosfilt, resample_poly, fftconvolve
SR, FPS, PART = 48000, 30, 300
OUT = os.environ.get('NR_BUILD', '/home/claude/nr/build'); FINAL = hfreel.FINAL
CREDITS = json.load(open(os.path.join(HERE, '..', 'scripts', 'photo_credits.json')))
OPEN = 10.0      # the wordless opening: wind, one man, the crowd (EP 1 of the arc only)
TXT = dict(
    en=dict(rule='KOREA UNDER JAPANESE RULE', day='MARCH 1', year='1919', date='MARCH 1, 1919', indep='KOREAN INDEPENDENCE!', viva='LONG LIVE!',
            full='LONG LIVE KOREAN INDEPENDENCE!', all='PROTESTS ACROSS KOREA', place='AUNAE MARKET · APRIL 1',
            caps=[(4.65, 6.98, 'Koreans demand | independence | from Japan.'), (8.62, 9.95, '3,000 people.')]),
    es=dict(rule='COREA BAJO DOMINIO JAPONÉS', day='1 DE MARZO', year='1919', date='1 DE MARZO DE 1919', indep='¡INDEPENDENCIA DE COREA!', viva='¡VIVA!',
            full='¡VIVA LA INDEPENDENCIA DE COREA!', all='PROTESTAS EN TODA COREA', place='MERCADO DE AUNAE · 1 DE ABRIL',
            caps=[(4.65, 6.98, 'Los coreanos | exigen | su independencia.'), (8.62, 9.95, '3000 personas.')]))


def flt(x, f, k, o=2): return sosfilt(butter(o, f, k, fs=SR, output='sos'), x, axis=0)


def parse(tg):
    """'crowd:girl!chant=shout!flash#AUNAE MARKET' -> kind, args, mods, label"""
    tg, _, label = tg.partition('#'); spec, *mods = tg.split('!'); kind, _, args = spec.partition(':')
    return kind, args.split('|') if args else [], dict((m.partition('=')[0], m.partition('=')[2] or True) for m in mods), label


class Reel:
    def __init__(self, mod, lang, n):
        self.e = e = hfreel.Episode(mod, lang, n); self.lang, self.n, self.ep = lang, n, e.ep; self.dir = os.path.join(OUT, e.tag); os.makedirs(self.dir, exist_ok=True)
        self.o = OPEN + .66 if self.ep.get('opening') else 0.0
        for l in e.lines:
            for k in ('start', 'end', 'v0', 'v1'): l[k] += self.o
            l['segs'] = [(a + self.o, b + self.o) for a, b in l['segs']]
        e.speech_end += self.o; self.total = round(e.speech_end + e.black + hfreel.END_DUR, 3)

    def shots(self):
        S, self.sound, self.beats, titles, caps = [], [], [], [], []; x = TXT[self.lang]
        if self.ep.get('opening'):
            S += [dict(k='flag', a=[], s=0, e=3), dict(k='crowd', a=['near'], s=3, e=4.5), dict(k='crowd', a=['wide'], s=4.5, e=7), dict(k='march', a=['2.25'], s=7, e=8.5, tag=x['all']), dict(k='crowd', a=['girl'], s=8.5, e=OPEN, tag=x['place'])]
            titles += [dict(k='press', t=x['rule'], y=372, size=36, ls=5, font='Archivo', s=.10, e=1.54), dict(k='press', t=x['day'], y=560, size=184, ls=2, s=.16, e=1.54), dict(k='press', t=x['year'], y=764, size=236, ls=6, s=.46, e=1.54),
                       dict(k='press', t=x['date'], y=372, size=40, ls=5, font='Archivo', s=1.56, e=3, out=False), dict(k='cry', t=x['indep'], w=[['대한', 0], ['독립', .76]], s=1.56, e=3),
                       dict(k='shout', t=x['viva'], w=[['만세', .02]], y=384, size=220, at=.2, s=3, e=4.5), dict(k='shout', t=x['full'], w=[['대한', .06], ['독립', .46], ['만세', 1.24]], at=.6, s=4.5, e=7)]
            self.beats += [[3.03, 1.6], [4.55, 1.2], [6.0, 1.5], [8.5, 1.6], [9.3, 2]]; self.sound.append((0, 'opening', 1.0))
            for a, b, t in x['caps']:
                g = [p.strip().split() for p in t.split('|')]; L = [sum(len(w) + 1 for w in p) for p in g]; c = a
                for p, m in zip(g, L):
                    d = (b - a) * m / sum(L); ws, q = [], c
                    for w in p: k = d * (len(w) + 1) / m; ws.append(dict(t=w, s=q, e=q + k)); q += k
                    caps.append(dict(s=c, e=c + d, words=ws)); c += d
        first = True
        for l in self.e.lines:
            T = self.e.cut_times(l, len(l['tags'])) if len(l['tags']) > 1 else [0.0]; n0 = len(S)
            ws = hfreel.words_with_times(l['cap'], l['segs']); norm = lambda w: re.sub(r'[^0-9a-záéíóúüñ-]', '', w.lower())
            for j, tg in enumerate(l['tags']):   # !w=Word: the shot starts when that word is said
                w = parse(tg)[2].get('w')
                if w:
                    m = [q['start'] for q in ws if norm(q['text']) == norm(w)]
                    if not m: raise SystemExit(f'!w={w}: that word is not in the caption "{l["cap"]}"')
                    T[j] = max(m[0] - l['start'] - .08, (T[j - 1] if j else 0) + .7)
            for j in range(len(T) - 1):   # shots without a word share the time left before the next fixed one
                if T[j + 1] <= T[j] + .69: k = next((q for q in range(j + 2, len(T)) if T[q] > T[j] + .7 * (q - j)), None); T[j + 1] = T[j] + ((T[k] if k else l['end'] - l['start']) - T[j]) / ((k or len(T)) - j)
            for j, (tg, a) in enumerate(zip(l['tags'], T)):
                k, args, mods, label = parse(tg)
                if 'or' in mods and not self.photo(args[0]): k, args = parse(str(mods['or']))[:2]   # print:key!or=shot: the drawn shot while the photo is not there
                s0 = l['start'] + a; s1 = l['start'] + T[j + 1] if j + 1 < len(T) else l['end']
                if 'at' in mods: s0 = S[-1]['e'] = max(S[-1]['s'] + .7, l['end'] - float(mods['at']))   # this shot starts so long before the line ends
                d = dict(k=k, a=args, s=s0, e=s1)
                if label: d['tag'] = label
                if first and self.o: d['s'] = OPEN; d['flash'] = 1; first = False
                elif 'flash' in mods: d['flash'] = 1
                S.append(d)
                if 'chant' in mods: self.sound.append((d['s'] + float(mods.get('late', .1)), mods['chant'], float(mods.get('gain', .8)))); b0 = d['s'] + float(mods.get('late', .1)); self.beats += [[b0 + .1, 1.2], [b0 + 1.35, 1.8]]
                if 'cry' in mods: b0 = d['s'] + float(mods.get('late', .1)); titles.append(dict(k='shout', t=x['full'], w=[['대한', .05], ['독립', .45], ['만세', 1.23]], at=.6, s=b0, e=min(d['e'], b0 + 3.4))); d.pop('tag', None)
                self.fx(d)
            if self.o == 0 and first: first = False
        if self.e.black: S.append(dict(k='black', a=[], s=self.e.speech_end, e=self.e.speech_end + self.e.black))
        S.append(dict(k='end', a=[], s=S[-1]['e'], e=self.total))
        for a, b in zip(S, S[1:]): b['s'] = a['e']
        self.hook = self.first3(S)
        for g in self.e.caption_groups(): caps.append(dict(s=round(g['start'], 3), e=round(g['end'], 3), words=[dict(t=w['text'], s=max(g['start'], w['start'] - .03), e=w['end']) for w in g['words']]))
        for ln in self.e.lines:   # the hook line has captions here too
            if ln['hook']:
                ws = hfreel.words_with_times(ln['cap'], ln['segs']); cur = []
                for i, w in enumerate(ws):
                    cur.append(w)
                    if i == len(ws) - 1 or re.search(r'[.!?,;:]$', w['text']) or (len(cur) >= 4 and w['text'].lower() not in hfreel.WEAK[self.lang]): caps.append(dict(s=cur[0]['start'] - .05, e=(ws[i + 1]['start'] - .05) if i + 1 < len(ws) else min(ln['end'] - .03, w['end'] + .35), words=[dict(t=q['text'], s=q['start'] - .03, e=q['end']) for q in cur])); cur = []
        caps.sort(key=lambda c: c['s']); return S, titles, caps

    def photo(self, key): return next((p for d in hfreel.PHOTO_DIRS for p in [os.path.join(d, key + '.jpg')] if os.path.exists(p)), None)

    def first3(self, S):
        """The first three seconds (the user, 2026-12-31): the cover's headline stays on the picture, a new picture about every second, each landing with a push."""
        if self.ep.get('opening') or self.ep.get('old_hook'): return None
        i = 0
        while i < len(S) and S[i]['s'] < 2.9:   # a picture that stays longer than 1.45 s is cut in two: the second half jumps nearer
            s = S[i]; d = s['e'] - s['s']
            if min(s['e'], 3.6) - s['s'] > 1.45 and 'u0' not in s and s['k'] != 'end':
                m = s['s'] + min(d / 2, 1.2); q = dict(s, s=m, u0=m - s['s'], d0=d, nr=1); q.pop('flash', None); s.update(e=m, d0=d); S.insert(i + 1, q); print(f"first 3 s: {s['k']} stayed {d:.1f} s, cut in two with a jump nearer (a second picture is better: one more tag with !w=word)")
            i += 1
        cut = [s['s'] for s in S if 2.2 <= s['s'] <= 3.4]; e = min(cut, key=lambda x: abs(x - 2.8)) if cut else 2.8
        for s in S:
            if s['s'] < 3 and s['k'] != 'end': s['hk'] = 1; self.beats.append([s['s'], 1.1]); self.sound.append((s['s'] + .01, '@slam' if s['s'] < .1 else '@thump', .5))
        a, ep = thumb.arc_of(self.e.modname, self.n); c = thumb.spec(a, ep, self.n, self.lang); return dict({k: c[k] for k in ('head', 'place', 'y', 'w', 'maxH', 'tilt', 'accent', 'accentInk', 'seed') if c.get(k) is not None}, e=round(e, 3))

    def fx(self, d):
        s, k, a, F = d['s'], d['k'], d['a'], self.sound
        if d.get('flash'): F.append((s, '@flash', .5))
        if k == 'door': F += [(s + .02, '@creak', .5), (s + .58, '@slam', .55)]
        if k == 'gate' and a[:1] == ['shut']: F += [(s + .2, '@creak', .5), (s + .8, '@clang', .5), (s + 1.02, '@thump', .5)]
        if k == 'rifles' and a[:1] == ['fire']: F += [(s + t + i * .045, '@shot', .62) for i, t in ((0, .52), (1, .12), (2, .98), (3, .52), (4, .12), (5, .98)) if s + t < d['e'] + .3]
        if k == 'rifles' and a[:1] == ['aim']: F += [(s + .5, '@rattle', .5)]
        if k == 'street': F += [(s + .35, '@bell', .30), (s + .62, '@bell', .30), (s + .1, '@tram', .4)]
        if k in ('march', 'road', 'stairs'):
            t = .1
            while s + t < d['e']: F.append((s + t, '@step' if k != 'march' else '@steps', .42 if k == 'stairs' else .30)); t += .49 if k == 'march' else .54
        if k in ('paper', 'card'): F.append((s + .15, '@paper', .4))
        if k == 'card': F.append((s + .06, '@thump', .45))
        if k == 'park' and a[:1] == ['blast']: F += [(s + .12, '@shot', .7), (s + .12, '@slam', .8)]
        if k == 'meeting' and a[:1] == ['shot']: F += [(s + .27, '@shot', .6), (s + .02, '@creak', .3)]
        if k == 'phone': F += [(s + t, '@bell', .22) for t in (0, .12, .24, .36, .48, .6) if s + t < d['e']]
        if k == 'car' or k == 'plane': F.append((s, '@tram' if k == 'car' else '@wind', .35))
        if k in ('watches', 'clock'):
            t = .1
            while s + t < d['e']: F.append((s + t, '@tick', .5)); t += .5
        if k in ('hanja', 'telegram', 'records'): F.append((s + .1, '@paper', .35))
        if k in ('fallen', 'beach', 'deck', 'cargo', 'pallet', 'isle', 'sides', 'trek', 'abbey', 'raid', 'pole', 'wreck'): F.append((s, '@wind', .5))
        if k == 'blast' and a[:1] != ['after']: F += [(s + t, '@slam', .8) for t in (.10, .42, .78, 1.15, 1.5) if s + t < d['e']]
        if k == 'monk' and a[:1] == ['bell']: F += [(s + t, '@bell', .16) for t in (.3, 1.35) if s + t < d['e']]
        if k in ('trek', 'monks'): F += [(s + .1 + i * .5, '@step', .26) for i in range(8) if s + .1 + i * .5 < d['e']]
        if k == 'race' or (k == 'stadium' and a[:1] in (['run'], ['tunnel'])): F += [(s + .1 + i * .37, '@step', .30) for i in range(12) if s + .1 + i * .37 < d['e']]
        if k == 'anchor': F += [(s + .1, '@creak', .4), (s + (d['e'] - s) * .60, '@thump', .6)]
        if k == 'pows': F += [(s + .1 + i * .5, '@steps', .30) for i in range(8) if s + .1 + i * .5 < d['e']]
        if k == 'rollers' and a[:1] != ['stop']: F += [(s + .1 + i * .28, '@rattle', .28) for i in range(14) if s + .1 + i * .28 < d['e'] - .2]
        if k in ('postcard', 'erase', 'newsroom') and a[:1] != ['flag']: F.append((s + .15, '@paper', .35))
        if k in ('airfield', 'lanes', 'hung'): F.append((s, '@wind', .45))
        if k == 'tail' or (k == 'airfield' and a[:1] == ['walk']): F += [(s + .1 + i * .52, '@step', .34) for i in range(8) if s + .1 + i * .52 < d['e']]
        if k == 'reporters': F += [(s + t, '@flash', .3) for t in (.5, 1.3) if s + t < d['e']]
        if k == 'depot': F.append((s, '@tram', .3))
        if k in ('pallet', 'sides'): F.append((s + .2, '@creak', .35))

    def fxwav(self, name, r):
        T = lambda s: np.arange(int(s * SR)) / SR; nz = lambda s: r.standard_normal(int(s * SR)); bp = lambda x, a, b: flt(x, [a, b], 'band')
        if name == '@flash': u = T(.6); return bp(nz(.6), 700, 9000) * np.exp(-u * 12) * .4 + flt(nz(.6), 240, 'low') * np.exp(-u * 8)
        if name == '@creak': u = T(.58); f = 210 + 150 * (u / .58) ** 2 + 24 * np.sin(2 * np.pi * 11 * u); return bp(np.sign(np.sin(2 * np.pi * np.cumsum(f) / SR)) * (.5 + .5 * np.sin(2 * np.pi * 37 * u)), 500, 2600) * np.linspace(.2, 1, len(u)) * .25
        if name in ('@slam', '@clang', '@thump'):
            u = T(1.6); x = np.sin(2 * np.pi * np.cumsum(41 * (1 + 1.2 * np.exp(-u * 26))) / SR) * np.exp(-u * (4.2 if name != '@thump' else 9)) + (.8 if name != '@thump' else .3) * bp(nz(1.6), 120, 900) * np.exp(-u * 11)
            return x + (sum(g * np.sin(2 * np.pi * f * u) * np.exp(-u * 4) for f, g in ((187, .2), (311, .16), (523, .12), (871, .08), (1310, .05))) if name == '@clang' else 0)
        if name == '@shot': u = T(1.5); return .7 * flt(np.tanh(3 * nz(1.5) * np.exp(-u * 60)), 7000, 'low') + bp(nz(1.5), 90, 700) * np.exp(-u * 7) * 1.3 + .5 * np.roll(bp(nz(1.5), 300, 2200) * np.exp(-u * 9), int(.17 * SR))
        if name == '@rattle': x = np.zeros(int(.5 * SR)); [x.__setitem__(slice(i, i + 900), x[i:i + 900] + bp(nz(900 / SR), 1200, 6000) * np.exp(-np.arange(900) / 160)) for i in (0, 3300, 6400, 9000)]; return x
        if name == '@bell': u = T(1.1); return sum(g * np.sin(2 * np.pi * f * u) * np.exp(-u * q) for f, g, q in ((1180, .5, 4), (2380, .3, 6), (3570, .16, 9)))
        if name == '@tram': u = T(1.4); return (flt(nz(1.4), 300, 'low') * 2 + bp(nz(1.4), 2500, 4200) * .25 * (u > .5)) * np.interp(u, (0, .3, 1.0, 1.4), (0, 1, .7, 0))
        if name in ('@step', '@steps'):
            x = np.zeros(int(.4 * SR))
            for _ in range(1 if name == '@step' else 14): m = int(r.uniform(.05, .11) * SR); i = 0 if name == '@step' else int(r.uniform(0, .10) * SR); x[i:i + m] += bp(r.standard_normal(m), 180, 2200) * np.exp(-np.arange(m) / SR * 40) * (1 if name == '@step' else .35)
            return x
        if name == '@paper': u = T(.7); return bp(nz(.7), 1500, 8000) * np.interp(u, (0, .1, .22, .3, .5, .7), (0, 1, .2, .8, .3, 0)) * .5
        if name == '@tick': u = T(.06); return bp(nz(.06), 2500, 7000) * np.exp(-u * 160) + .4 * np.sin(2 * np.pi * 2100 * u) * np.exp(-u * 120)
        if name == '@wind': u = T(4.); return flt(nz(4.), 420, 'low') * np.interp(u, (0, .8, 3, 4), (0, 1, .7, 0)) * 1.5
        raise SystemExit('unknown sound ' + name)

    def mix(self):
        N = int(self.total * SR); t = np.arange(N) / SR; r = np.random.default_rng(11); X = np.zeros((N, 2)); V = np.zeros(N); load = lambda n: sf.read(os.path.join(HERE, 'sound', n + '.ogg'))[0]
        def put(D, a, at, g):
            i = int(at * SR); a = np.stack([a, a], 1) if a.ndim == 1 else a; a = a[:max(0, N - i)]; D[i:i + len(a)] += a * g
        loud = np.zeros(N)
        for at, n, g in self.sound:
            if n[0] == '@': put(X, self.fxwav(n, r), at, g)
            else: a = load(n); put(X, a, at, g); i = int(at * SR); loud[i:i + len(a)] = np.maximum(loud[i:i + len(a)], 1.0)[:max(0, min(len(a), N - i))]
        for l in self.e.lines:
            v, sr = sf.read(l['wav']); v = v.mean(1) if v.ndim > 1 else v; v = resample_poly(v, SR // math.gcd(SR, sr), sr // math.gcd(SR, sr)); v = flt(v, 85, 'high'); v = v + .28 * flt(v, [2500, 6500], 'band'); i = int(l['v0'] * SR)
            if l is self.e.lines[-1] and self.e.black: v = v[:int((l['end'] - l['v0']) * SR)]
            v = v[:N - i]; V[i:i + len(v)] += v / np.sqrt(np.mean(v[np.abs(v) > .02] ** 2)) * .20
        # music: one piece per part of the story, crossfaded; low while people shout, silent after the shots if the module says so
        M = np.zeros((N, 2)); P = self.ep['music']; ends = [self.e.lines[i]['start'] for i, _ in P[1:]] + [self.e.speech_end]
        for (i, n), e1 in zip(P, ends):
            if not n: continue
            s0 = self.o - .3 if i == 0 and self.o else self.e.lines[i]['start']; a = load('music_' + n); L = int((e1 - s0 + .5) * SR); a = np.concatenate([a[:int(28.8 * SR)] if n != 'tension' else a[:int(14.4 * SR)]] * 3)[:L].copy(); k = int(.5 * SR); a[:k] *= np.linspace(0, 1, k)[:, None]; a[-k:] *= np.linspace(1, 0, k)[:, None]; put(M, a, max(0, s0), 1.0)
        ev = np.clip(flt(np.abs(V), 7, 'low') / .06, 0, 1); lo = np.clip(flt(loud, 2, 'low'), 0, 1); lo[t < self.o] = 0
        out = X * (1 - .45 * ev)[:, None] + M * (.62 * (1 - .38 * ev) * (1 - .45 * lo))[:, None] + V[:, None]
        if self.e.black: a, b = int(self.e.speech_end * SR), int((self.e.speech_end + self.e.black) * SR); out[a:b] = 0
        u = np.arange(N - int((self.total - hfreel.END_DUR) * SR)) / SR; put(out, self.fxwav('@slam', r), self.total - hfreel.END_DUR + .02, .5); out *= np.interp(t, (0, .1, self.total - .5, self.total), (0, 1, 1, 0))[:, None]
        raw = os.path.join(self.dir, 'raw.wav'); out = np.tanh(out / 1.1) * 1.1; sf.write(raw, np.clip(out, -4, 4).astype(np.float32), SR, subtype='FLOAT'); q = subprocess.run(['ffmpeg', '-hide_banner', '-nostats', '-i', raw, '-af', 'ebur128', '-f', 'null', '-'], capture_output=True, text=True).stderr; I = float(re.findall(r'I:\s+(-?[\d.]+) LUFS', q)[-1])
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', raw, '-af', f'volume={-13.6 - I:.2f}dB,alimiter=limit=0.68:attack=2:release=90:level=disabled', '-ar', str(SR), '-c:a', 'pcm_s16le', os.path.join(self.dir, 'mix.wav')], check=True)

    def plan(self):
        thumb.need(self.e.modname, self.n); S, titles, caps = self.shots(); b, c = self.ep['next']; photo = None
        if any(s['k'] == 'photo' for s in S):
            key = next(s['a'][0] for s in S if s['k'] == 'photo'); photo = next((p for d in hfreel.PHOTO_DIRS for p in [os.path.join(d, key + '.jpg')] if os.path.exists(p)), None)
            if not photo: raise SystemExit(f'photo missing: {key}.jpg (looked in {hfreel.PHOTO_DIRS})')
        prints = {}   # print:key shots: one photo of the user per key
        for s in S:
            if s['k'] == 'print':
                key = s['a'][0]; f = next((p for d in hfreel.PHOTO_DIRS for p in [os.path.join(d, key + '.jpg')] if os.path.exists(p)), None)
                if not f: raise SystemExit(f'photo missing: {key}.jpg (looked in {hfreel.PHOTO_DIRS})')
                prints[key] = f
        P = dict(fps=FPS, total=self.total, shots=S, caps=caps, titles=titles, beats=self.beats, credits={k: CREDITS[k][self.lang] for k in prints if k in CREDITS}, hook=self.hook, photoFile=photo, printFiles=prints, end=dict(a=self.e.words.get('next', 'NEXT EPISODE'), b=b, c=c, d=self.e.cfg['series'].upper()))
        new = json.dumps(P, ensure_ascii=False); pf = os.path.join(self.dir, 'plan.json')
        open(pf, 'w').write(new)
        self.mix(); print(self.e.tag, 'total', self.total, 's, shots', len(S)); long = [(s['k'], round(s['s'], 1), round(s['e'] - s['s'], 1)) for s in S if s['e'] - s['s'] > 4.2 and s['k'] != 'end']
        for s in S: print(f"{s['s']:6.2f} {s['e'] - s['s']:5.2f}  {s['k']}:{'|'.join(map(str, s['a']))}  {s.get('tag', '')}")
        for k in prints: print(f'photo {k}:', CREDITS[k][self.lang] + '  <- add this to Sources / Fuentes of the post' if k in CREDITS else 'no source known (not in scripts/photo_credits.json): shown without a source line')
        if long: print('LONG SHOTS (over 4.2 s, add a tag to the line):', long)

    def stills(self):
        P = json.load(open(os.path.join(self.dir, 'plan.json'))); T = [round(s['s'] + (s['e'] - s['s']) * .72, 2) for s in P['shots'] if s['k'] != 'black']; [os.remove(os.path.join(self.dir, f)) for f in os.listdir(self.dir) if f.startswith(('f_', 'sheet_'))]
        subprocess.run(['node', os.path.join(HERE, 'film.js'), self.dir, 'stills', ','.join(map(str, T))], check=True); F = [os.path.join(self.dir, f'f_{t}.jpg') for t in T]
        for i in range(0, len(F), 10): o = os.path.join(self.dir, f'sheet_{i // 10}.jpg'); subprocess.run(['montage'] + F[i:i + 10] + ['-resize', '400x', '-tile', '5x', '-geometry', '+4+4', o], check=True); print('look at', o)

    def key(self, a):
        """A part is filmed again only when something seen in it (or the drawing code) changed."""
        P = json.load(open(os.path.join(self.dir, 'plan.json'))); t0, t1 = a / FPS - 1.2, (a + PART) / FPS + 1.2; near = lambda L: [x for x in L if x['s'] < t1 and x['e'] > t0]; h = hashlib.md5()
        h.update(json.dumps([near(P['shots']), near(P['caps']), near(P['titles']), P.get('credits'), [b for b in P['beats'] if t0 - 1 < b[0] < t1], P['end'] if t1 > P['total'] - 4 else 0, P['total'] if t1 > P['total'] else 0, P.get('hook') if t0 < 3.4 else 0], ensure_ascii=False).encode())
        for f in ('lib.js', 'base.js', 'more.js', 'head.js', 'player.js'): h.update(open(os.path.join(HERE, f), 'rb').read())
        return h.hexdigest()[:8]

    def film(self, budget=540):
        """Two parts at a time; stops by itself before the 10-minute limit of a command. Run it again until it prints 'final:'."""
        t0 = time.time(); n = int(round(self.total * FPS)); parts = [(a, min(n, a + PART)) for a in range(0, n, PART)]; name = lambda a: os.path.join(self.dir, f'part_{a:05d}_{self.key(a)}.mp4'); run = []; todo = [p for p in parts if not os.path.exists(name(p[0]))]; took = 0
        while todo or run:
            while todo and len(run) < 2 and time.time() - t0 + took * 1.15 < budget: a, b = todo.pop(0); run.append((a, time.time(), subprocess.Popen(['node', os.path.join(HERE, 'film.js'), self.dir, 'part', str(a), str(b), name(a)])))
            if not run: break
            time.sleep(1)
            for q in run[:]:
                if q[2].poll() is not None:
                    run.remove(q); took = max(took, time.time() - q[1]); print('part', q[0], 'ok' if q[2].returncode == 0 else 'FAILED', round(time.time() - q[1]), 's', flush=True)
                    if q[2].returncode: raise SystemExit('a part failed; see the message above')
        left = [p for p in parts if not os.path.exists(name(p[0]))]
        if left: print(f'{len(left)} of {len(parts)} parts left: run the same command again'); return
        if time.time() - t0 > 200: print('all parts are filmed: run the same command once more to make the final file'); return
        for f in os.listdir(self.dir):
            if f.startswith('part_') and os.path.join(self.dir, f) not in [name(a) for a, _ in parts]: os.remove(os.path.join(self.dir, f))
        L = os.path.join(self.dir, 'list.txt'); open(L, 'w').write(''.join(f"file '{name(a)}'\n" for a, _ in parts)); os.makedirs(FINAL, exist_ok=True); out = os.path.join(FINAL, self.e.final_name()); tmp = os.path.join(FINAL, f'.tmp_{self.e.tag}.mp4')
        # two passes: the site copies files up to 20 MB as they are, and the grain needs the bits in the crowd shots
        v = ['-c:v', 'libx264', '-preset', 'faster', '-b:v', f'{int(19.0 * 8388.608 / self.total - 165)}k', '-maxrate', '5500k', '-bufsize', '11000k', '-g', '60', '-pix_fmt', 'yuv420p', '-passlogfile', os.path.join(self.dir, 'x264')]; src = ['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', L, '-i', thumb.cover(self.e.modname, self.n, self.lang)]; put = ['-filter_complex', first_frame.PUT, '-map', '[v]']   # the cover is frame 0
        subprocess.run(src + put + ['-an'] + v + ['-pass', '1', '-f', 'mp4', '/dev/null'], check=True)
        subprocess.run(src + ['-i', os.path.join(self.dir, 'mix.wav')] + put + ['-map', '2:a'] + v + ['-pass', '2', '-c:a', 'aac', '-b:a', '160k', '-t', str(self.total), '-movflags', '+faststart', tmp], check=True); os.replace(tmp, out); print('final:', out, round(os.path.getsize(out) / 1e6, 1), 'MB')


if __name__ == '__main__':
    R = Reel(sys.argv[1], sys.argv[2], int(sys.argv[3])); step = sys.argv[4] if len(sys.argv) > 4 else 'plan'
    if step == 'plan' or not os.path.exists(os.path.join(R.dir, 'plan.json')): R.plan()
    if step == 'stills': R.stills()
    if step == 'film': R.film()
