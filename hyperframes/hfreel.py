"""HyperFrames reel engine (the Prince Sado EP 3 look): fast cuts, close-up inserts, registry light leaks and flashes,
paper grain, karaoke captions, Joseon and 1909-1910 drawing sets, user photos, Kokoro narration.

Usage:
  python3 hfreel.py <episode module> <en|es> <n> [--render]
    builds /home/claude/hf/build/<module>_<lang>_<n>/ (a HyperFrames project); --render also lints, renders and writes
    the final file to $HF_FINAL (default /home/claude/hf/final): "<site series> <arc> Ep <n>.mp4", H.264/AAC, -14 LUFS.

Episode module (see hf_sado.py, hf_ahn.py): EN and ES dicts with series, site_series, arc, label, voice, words, cast and
episodes {n: dict(title, next=("EP n+1", "title"), slots=[1, 2, 3, ...], lines=[...], cut=False, heartbeat=(i, j))}.
Line: (caption with [highlight], fact ids, [shot tags], hook?, narration if different). Shot tags: see shots.py.
slots: the 8-slot script structure, one number per line (script8.py; checked before narration).
"""
import html, importlib, json, os, re, shutil, subprocess, sys
import numpy as np
import soundfile as sf

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
for extra in (os.path.join(HERE, '..', 'scripts'), HERE):
    if os.path.isdir(extra):
        sys.path.insert(0, os.path.abspath(extra))
import audio
import narrate
import hfcore as C
from hfcore import esc, W, H
import shots as S
import script8

BUILD = os.environ.get('HF_BUILD', '/home/claude/hf/build')
FINAL = os.environ.get('HF_FINAL', '/home/claude/hf/final')
VOICE_DIR = os.environ.get('HF_VOICE', '/home/claude/hf/voice')
HF_NPM = os.environ.get('HF_NPM', '/home/claude/hf')   # folder with node_modules/hyperframes and gsap
PHOTO_DIRS = [d for d in (os.environ.get('HF_PHOTOS'), os.path.join(HERE, 'photos'), os.path.join(HERE, '..', 'scripts', 'photos'),
                          '/home/claude/reels/photos') if d]
END_DUR = 2.8
WEAK = dict(en={'the', 'a', 'an', 'of', 'to', 'and', 'with', 'his', 'is', 'are', 'him', 'her', 'own', 'for', 'in', 'on', 'at', 'this',
                'was', 'he', 'it', 'who', 'that', 'by', 'from', 'as'},
            es={'el', 'la', 'los', 'las', 'de', 'del', 'a', 'al', 'y', 'con', 'su', 'en', 'que', 'un', 'una', 'lo', 'le', 'se', 'es',
                'por', 'para', 'él', 'mismo', 'sus', 'ante'})
MOVE_CYCLE = ['push', 'punch', 'panR', 'pull', 'panL', 'tilt', 'up']
C.MOVES.update(close=('{scale:1.78}', '{scale:1.62,ease:"power2.out"}'), hookc=('{scale:1.38}', '{scale:1.3,ease:"power2.out"}'), close2=('{scale:1.6}', '{scale:1.48,ease:"none"}'))


class Ctx:
    pass


# ---- narration and timing --------------------------------------------------------------------------
def speech_segments(path, gap=0.12):
    a, sr = sf.read(path)
    if a.ndim > 1:
        a = a.mean(1)
    win = int(0.01 * sr)
    n = len(a) // win
    env = np.sqrt((a[:n * win].reshape(n, win) ** 2).mean(1))
    on = env > max(env.max() * 0.04, 1e-4)
    segs, cur = [], None
    for i, v in enumerate(on):
        t = i * 0.01
        if v and cur is None:
            cur = [t, t + 0.01]
        elif v:
            cur[1] = t + 0.01
        elif cur is not None and t - cur[1] >= gap:
            segs.append(tuple(cur)); cur = None
    if cur:
        segs.append(tuple(cur))
    return segs or [(0.0, len(a) / sr)]


def get_voice(cfg, n, ep, tag):
    out = os.path.join(VOICE_DIR, tag)
    lines = [(l[0], l[1], [], l[3]) + ((l[4],) if len(l) > 4 else ()) for l in ep['lines']]
    want = [narrate.spoken(l) for l in lines]
    mp = os.path.join(out, 'voice.json')
    key = json.dumps(cfg['voice'], sort_keys=True, ensure_ascii=False)
    if os.path.exists(mp):
        man = json.load(open(mp))
        if ([x['text'] for x in man['lines']] == want and man.get('cfg') == key
                and all(os.path.exists(x['file']) for x in man['lines'])):
            return man
    man = narrate.narrate(n, {n: dict(lines=lines)}, cfg['voice'], out)
    man['cfg'] = key   # a new voice setting means a new narration
    json.dump(man, open(mp, 'w'), ensure_ascii=False, indent=1)
    return man


def words_with_times(cap, segs):
    toks, hi = [], False
    for raw in re.findall(r'\[|\]|[^\s\[\]]+', cap):
        if raw == '[':
            hi = True; continue
        if raw == ']':
            hi = False; continue
        toks.append([raw, hi])
    merged = []
    for w, h in toks:
        if merged and re.fullmatch(r'[.,:;!?»”…—]+', w):
            merged[-1][0] += w
        else:
            merged.append([w, h])
    speech = sum(b - a for a, b in segs)
    chars = [len(w) + 1 for w, _ in merged]
    total = sum(chars)
    out, acc = [], 0.0

    def at(x):
        for a, b in segs:
            if x <= b - a:
                return a + x
            x -= b - a
        return segs[-1][1]
    for (w, h), c in zip(merged, chars):
        s = at(acc / total * speech)
        acc += c
        out.append(dict(text=w, hi=h, start=s, end=at(acc / total * speech)))
    return out


# ---- one episode -------------------------------------------------------------------------------------
class Episode:
    def __init__(self, modname, lang, n):
        mod = importlib.import_module(modname)
        self.cfg = getattr(mod, lang.upper())
        self.lang, self.n, self.modname = lang, n, modname
        self.ep = self.cfg['episodes'][n]
        self.tag = f'{modname}_{lang}_{n}'
        self.proj = os.path.join(BUILD, self.tag)
        self.words = self.cfg.get('words', {})
        self.cast = dict(self.cfg.get('cast', {}), **self.ep.get('cast', {}))
        script8.enforce(self.cfg, self.ep, lang, n, self.tag)   # the 8-slot script rules (../SCRIPT_PROMPT.md)
        man = get_voice(self.cfg, n, self.ep, self.tag)
        lead, tail, minl = man['lead'], man['tail'], man['min_line']
        self.lines, t = [], 0.0
        cut = self.ep.get('cut')
        for i, (ln, item) in enumerate(zip(self.ep['lines'], man['lines'])):
            last = i == len(self.ep['lines']) - 1
            slot = max(minl, lead + item['dur'] + tail) + self.ep.get('hold', {}).get(i, 0.0)
            if last and cut:
                slot = lead + item['dur'] + 0.02
            elif last:
                slot += 0.5
            v0 = t + lead
            segs = [(v0 + a, v0 + b) for a, b in speech_segments(item['file'])]
            self.lines.append(dict(i=i, cap=ln[0], tags=list(ln[2]), hook=ln[3], start=t, end=t + slot, v0=v0,
                                   v1=v0 + item['dur'], segs=segs, wav=item['file']))
            t += slot
        self.speech_end = t
        self.black = 0.9 if cut else 0.0
        self.total = round(t + self.black + END_DUR, 3)
        self.sfx = []
        self.photos = {}

    # -- photos and fonts
    def photo(self, key):
        if key not in self.photos:
            for d in PHOTO_DIRS:
                for ext in ('jpg', 'jpeg', 'png'):
                    p = os.path.join(d, f'{key}.{ext}')
                    if os.path.exists(p):
                        os.makedirs(os.path.join(self.proj, 'assets', 'photos'), exist_ok=True)
                        shutil.copy(p, os.path.join(self.proj, 'assets', 'photos', f'{key}.{ext}'))
                        self.photos[key] = f'assets/photos/{key}.{ext}'
                        break
                if key in self.photos:
                    break
            else:
                raise SystemExit(f'photo missing: {key}.jpg (looked in {PHOTO_DIRS})')
        return self.photos[key]

    def make_font(self):
        chars = ''.join(sorted({ch for l in self.lines for tg in l['tags'] for ch in tg if ord(ch) > 0x2E80}))
        if not chars:
            return
        dst = os.path.join(self.proj, 'assets', 'fonts', 'hanja.otf')
        for src, num in (('/usr/share/fonts/opentype/noto/NotoSerifCJK-Bold.ttc', 1), ('/usr/share/fonts/opentype/noto/NotoSerifCJK-Regular.ttc', 1)):
            if os.path.exists(src):
                r = subprocess.run(['pyftsubset', src, f'--font-number={num}', f'--text={chars}', f'--output-file={dst}'], capture_output=True)
                if r.returncode == 0:
                    return
        print('warning: no CJK font subset; falling back to system fonts')

    # -- shots
    def expand(self, ln):
        D = ln['end'] - ln['start']
        tags = ln['tags']
        n = max(len(tags), min(4, int(round(D / 1.9))))
        out, extra = [], n - len(tags)
        nocl = ('year', 'stamp', 'movie', 'route', 'doc', 'hanja', 'dead', 'days')
        add = set()
        for i in reversed(range(len(tags))):      # close-ups go to the later shots first: they hold the subject
            if extra > 0 and not tags[i].split('!')[0].startswith(nocl):
                add.add(i); extra -= 1
        for i, t in enumerate(tags):
            out.append((t, 0))
            if i in add:
                out.append((t, 1))
        ok = [t for t in tags if not t.split('!')[0].startswith(nocl)]
        k = 0
        while extra > 0 and ok:
            out.append((ok[k % len(ok)], 2)); extra -= 1; k += 1
        return out

    def cut_times(self, ln, n):
        D = ln['end'] - ln['start']
        ideal = [k / n * D for k in range(1, n)]
        cands = [a - ln['start'] - 0.08 for a, b in ln['segs'][1:]]
        out = [0.0]
        for x in ideal:
            c = min(cands, key=lambda c: abs(c - x)) if cands else x
            if abs(c - x) > 0.45:
                c = x
            out.append(max(c, out[-1] + 0.7))
        while len(out) > 1 and D - out[-1] < 0.65:
            out[-1] = (out[-2] + D) / 2
        return out

    def scene(self, ln):
        p = f'l{ln["i"]}'
        D = ln['end'] - ln['start']
        shots = self.expand(ln)
        times = self.cut_times(ln, len(shots))
        ws = words_with_times(ln['cap'], ln['segs'])
        his = [w['start'] - ln['start'] for w in ws if w['hi']]
        recap_line = any('!recap' in t for t in ln['tags'])
        body, css, js, fxb = '', '', '', ''
        prev_move = None
        for k, ((tg, var), t0) in enumerate(zip(shots, times)):
            t1 = times[k + 1] if k + 1 < len(times) else D
            spec, *mods = tg.split('!')
            kind = re.match(r'[a-z_]*', spec).group()
            args = spec[len(kind):][1:] if spec[len(kind):len(kind) + 1] in (':', '|') else ''
            if kind not in S.TAGS:
                raise SystemExit(f'unknown shot tag "{kind}" in line {ln["i"]}: {tg}')
            if 'close' in mods and var == 0:
                var = 1
            c = Ctx()
            c.uid, c.t0, c.d, c.var = f'{p}s{k}', t0, t1 - t0, var
            c.words, c.cast, c.lang, c.sfx = self.words, self.cast, self.lang, []
            hits = [h for h in his if t0 <= h < t1]
            c.hit = hits[0] if hits else None
            c.segs = [a - ln['start'] for a, b in ln['segs']]
            c.photo = self.photo
            r = S.TAGS[kind](c, [x for x in args.split('|')] if args else [])
            css += r['css']
            js += r['js']
            for e in c.sfx:
                self.sfx.append((ln['start'] + e[0],) + tuple(e[1:]))
            # camera
            if var == 1:
                move, org = 'close', r['focus'][0]
                if ln['hook']:      # keep the head under the two-line hook text
                    move, org = 'hookc', '50% 12%'
            elif var == 2:
                move, org = ('close2', r['focus'][1]) if len(r['focus']) > 1 else ('panL' if prev_move != 'panL' else 'panR', '50% 45%')
            else:
                move = MOVE_CYCLE[(ln['i'] + k) % len(MOVE_CYCLE)]
                if move == prev_move:
                    move = MOVE_CYCLE[(ln['i'] + k + 1) % len(MOVE_CYCLE)]
                org = '50% 45%'
            prev_move = move
            sep = ' style="filter:sepia(.75) saturate(.8) contrast(1.05)"' if (recap_line or 'sepia' in mods) else ''
            # name tags, stamps and labels stay outside the camera, so moves and close-ups never push them out of the safe zone
            over = re.findall(r'<div class="(?:tag|stamp|pill)"[^>]*>.*?</div>', r['html'])
            inner = r['html']
            for o in over:
                inner = inner.replace(o, '', 1)
            body += (f'<div class="shot" id="{p}-s{k}"{" style=\"visibility:visible\"" if k == 0 else ""}>'
                     f'<div class="cam" id="{p}-c{k}" style="transform-origin:{org}"><div class="shk" id="{p}-k{k}"{sep}>{inner}</div></div>'
                     f'{"".join(over)}</div>\n')
            a, b = C.MOVES[move]
            js += f'tl.fromTo("#{p}-c{k}",{a},{b[:-1]},duration:{t1 - t0 + .02:.3f}}},{t0:.3f});\n'
            if k > 0:
                js += f'tl.set("#{p}-s{k - 1}",{{visibility:"hidden"}},{t0:.3f});\n'
                js += f'tl.set("#{p}-s{k}",{{visibility:"visible"}},{t0:.3f});\n'
                self.sfx.append((ln['start'] + t0, 'tick'))
            # effects
            fx = list(r['fx']) if var == 0 else [f for f in r['fx'] if f[0] != 'flash']   # one flash per action, not per angle
            ht = c.hit if c.hit is not None else t0 + min(0.35, c.d * 0.3)
            if 'flash' in mods:
                fx.append(('flash', ht, .8))
            if 'shake' in mods:
                fx.append(('shake', ht, 7, 14))
            if 'leak' in mods or ('recap' in mods):
                fx.append(('leak', t0, min(2.2, c.d + .4)))
            if 'recap' in mods:
                st = f'{p}s{k}-rc'
                fxb += C.stamp_html(st, self.words.get('recap', 'LAST TIME'), 420, '#e0342a')
                js += C.slam(f'#{st}', t0 + 0.12, -6) + f'tl.to("#{st}",{{opacity:0,duration:.2}},{t1 - 0.2:.3f});\n'
                self.sfx += [(ln['start'] + t0 + 0.12, 'thump'), (ln['start'] + t0 + 0.12, 'flash')]
            shaken = False
            for j, f in enumerate(fx):
                if f[0] == 'flash':
                    b2, j2 = C.flash(f'{p}s{k}f{j}', f[1], f[2])
                    fxb += b2; js += j2
                elif f[0] == 'leak':
                    b2, j2 = C.leak(f'{p}s{k}l{j}', f[1], f[2])
                    fxb += b2; js += j2
                elif f[0] == 'shake' and not shaken:
                    js += C.shake(f'#{p}-k{k}', f[1], f[2], f[3]); shaken = True
        if ln['i'] > 0:
            dirn = 1 if ln['i'] % 2 else -1
            js += f'tl.fromTo("#{p}-wrap",{{x:{160 * dirn},filter:"blur(18px)"}},{{x:0,filter:"blur(0px)",duration:.22,ease:"power3.out"}},0);\n'
            self.sfx.append((ln['start'] - 0.08, 'whoosh'))
        body = f'<div id="{p}-wrap" style="position:absolute;inset:0">{body}</div>' + fxb
        if ln['hook']:
            hc, hb, hj = self.hook_layer(p, ln)
            css += hc; body += hb; js += hj
        css += '.cam,.shk{position:absolute;inset:0}.spot{pointer-events:none}'
        return css, body, js

    def hook_layer(self, p, ln):
        m = re.match(r'(.*?)\[(.*?)\](.*)', ln['cap'])
        pre, hi, post = (m.group(1).strip(), m.group(2), m.group(3)) if m else (ln['cap'], '', '')
        slam_t = (ln['segs'][-1][0] if len(ln['segs']) > 1 else ln['v0'] + 0.8) - ln['start'] - 0.05
        body = (f'<div class="hk" id="{p}-hook"><div class="hk-pre" id="{p}-pre">{esc(pre)}</div>'
                f'<div class="hk-hi" id="{p}-hi">{esc(hi)}{esc(post)}</div></div>')
        css = ('.hk{position:absolute;left:120px;right:192px;top:380px;text-align:center;z-index:35}'
               '.hk-pre{font:800 48px/1.15 Inter,sans-serif;color:#fff;text-shadow:0 4px 18px #000,0 0 6px #000}'
               '.hk-hi{font:400 100px/1.0 Oswald,sans-serif;color:#ffd400;text-transform:uppercase;margin-top:18px;text-shadow:0 6px 24px #000}')
        js = C.blur_in(f'#{p}-pre', 0.0, 0.2)
        js += f'tl.fromTo("#{p}-hi",{{opacity:0,scale:1.4,filter:"blur(10px)"}},{{opacity:1,scale:1,filter:"blur(0px)",duration:.26,ease:"expo.out"}},{slam_t:.3f});\n'
        self.sfx += [(ln['start'] + slam_t, 'impact'), (ln['start'] + 0.1, 'flash')]
        b2, j2 = C.flash(f'{p}-hf', slam_t + 0.05, .5)
        return css, body + b2, js + j2

    # -- captions, label, end card
    def caption_groups(self):
        groups = []
        for ln in self.lines:
            if ln['hook']:
                continue
            ws = words_with_times(ln['cap'], ln['segs'])
            cur = []
            for k, w in enumerate(ws):
                cur.append(w)
                text_len = sum(len(x['text']) + 1 for x in cur)
                last = k == len(ws) - 1
                stop = re.search(r'[.!?:;»,—]$', w['text'])
                full = len(cur) >= 4 or text_len > 24
                weak_end = w['text'].lower().strip('«»"¿¡') in WEAK[self.lang]
                if last or stop or (full and not (weak_end and len(cur) < 6)):
                    groups.append((ln, cur)); cur = []
        out = []
        for gi, (ln, g) in enumerate(groups):
            s = max(0.0, g[0]['start'] - 0.06)
            nxt = groups[gi + 1][1][0]['start'] - 0.06 if gi + 1 < len(groups) else self.speech_end
            e = min(nxt, max(g[-1]['end'] + 0.35, s + 0.6), ln['end'] - 0.05)
            out.append(dict(words=g, start=s, end=max(e, s + 0.3)))
        return out

    def captions(self):
        divs, js = [], ''
        on = '0px 0px 6px rgba(0,0,0,1),0px 4px 0px rgba(0,0,0,1),0px 6px 18px rgba(0,0,0,0.9)'
        off = '0px 0px 0px rgba(0,0,0,0),0px 0px 0px rgba(0,0,0,0),0px 0px 0px rgba(0,0,0,0)'
        for gi, g in enumerate(self.caption_groups()):
            spans = ''
            for k, w in enumerate(g['words']):
                wid = f'w{gi}_{k}'
                spans += f'<span class="cw{" hi" if w["hi"] else ""}" id="{wid}">{esc(w["text"])}</span> '
                ws = max(g['start'], w['start'] - 0.03)
                we = max(ws + 0.12, min(w['end'], g['end'] - 0.12))
                if w['hi']:
                    js += f'tl.fromTo("#{wid}",{{backgroundColor:"rgba(214,35,28,0)",color:"#ffd400"}},{{backgroundColor:"rgba(214,35,28,1)",color:"#ffffff",duration:.06}},{ws:.3f});\n'
                    js += f'tl.to("#{wid}",{{backgroundColor:"rgba(214,35,28,0)",color:"#ffd400",duration:.08}},{we:.3f});\n'
                else:
                    js += f'tl.fromTo("#{wid}",{{backgroundColor:"rgba(255,212,0,0)",color:"#ffffff",textShadow:"{on}"}},{{backgroundColor:"rgba(255,212,0,1)",color:"#111111",textShadow:"{off}",duration:.06}},{ws:.3f});\n'
                    js += f'tl.to("#{wid}",{{backgroundColor:"rgba(255,212,0,0)",color:"#ffffff",textShadow:"{on}",duration:.08}},{we:.3f});\n'
            divs.append(f'<div class="cg" id="cg{gi}">{spans.strip()}</div>')
            js += f'tl.fromTo("#cg{gi}",{{opacity:0,y:18,scale:.92}},{{opacity:1,y:0,scale:1,duration:.12,ease:"back.out(2)"}},{g["start"]:.3f});\n'
            js += f'tl.to("#cg{gi}",{{opacity:0,duration:.1,ease:"power2.in"}},{g["end"] - 0.1:.3f});\n'
            js += f'tl.set("#cg{gi}",{{opacity:0,visibility:"hidden"}},{g["end"]:.3f});\n'
        css = ('.cg{position:absolute;left:120px;right:192px;top:1050px;height:190px;display:flex;align-items:center;justify-content:center;flex-wrap:wrap;'
               'text-align:center;font:900 66px/1.18 Inter,sans-serif;color:#fff;opacity:0;overflow:visible}'
               f'.cw{{margin:0 .04em;padding:0 .14em .04em;border-radius:14px;color:#fff;text-shadow:{on}}}.cw.hi{{color:#ffd400}}')
        return css, '\n'.join(divs), js

    def endcard(self):
        a = self.words.get('next', 'NEXT EPISODE')
        b, cc = self.ep['next']
        body = (f'<div class="ec-wrap"><div class="ec-a" id="ec-a">{esc(a)}</div><div class="ec-b" id="ec-b">{esc(b)}</div>'
                f'<div class="ec-c" id="ec-c">{esc(cc)}</div></div>')
        css = ('.ec-wrap{position:absolute;left:120px;right:192px;top:560px;text-align:center}'
               '.ec-a{font:800 44px/1 Inter,sans-serif;color:#fff;letter-spacing:.12em}'
               '.ec-b{font:400 220px/1 Oswald,sans-serif;color:#ffd400;margin-top:20px}'
               '.ec-c{font:800 68px/1.1 Inter,sans-serif;color:#fff;margin-top:14px}')
        js = C.blur_in('#ec-a', 0.1) + C.blur_in('#ec-b', 0.25, 0.22) + C.blur_in('#ec-c', 0.45, 0.22)
        return css, body, js

    # -- sound
    def build_audio(self):
        sr = audio.SR
        ev = [e for e in self.sfx if 0 <= e[0] < self.total]
        ev.append((self.total - END_DUR, 'thump'))
        if len(self.lines) > 2:
            ev.append((self.lines[-1]['start'] - 0.1, 'riser', 1.0))
        hb = self.ep.get('heartbeat')
        if hb:
            x = self.lines[hb[0]]['start'] + 0.2
            while x < self.lines[hb[1]]['end']:
                ev += [(x, 'thump'), (x + 0.22, 'thump')]
                x += 1.1
        if self.black:
            ev.append((self.speech_end, 'impact'))
        mix = (audio.synth(self.total, ev, 11 + self.n, 55.0) * 0.5).astype(np.float64)
        for ln in self.lines:
            v, vsr = sf.read(ln['wav'])
            if v.ndim > 1:
                v = v.mean(1)
            n_out = int(len(v) * sr / vsr)
            v48 = np.interp(np.arange(n_out) * vsr / sr, np.arange(len(v)), v)
            if ln is self.lines[-1] and self.black:
                n_keep = int((ln['end'] - ln['v0']) * sr)
                v48 = v48[:n_keep]
            i0 = int(ln['v0'] * sr)
            n = min(len(v48), len(mix) - i0)
            mix[i0:i0 + n, 0] += v48[:n] * 0.9
            mix[i0:i0 + n, 1] += v48[:n] * 0.9
        if self.black:
            mix[int(self.speech_end * sr):int((self.speech_end + self.black) * sr)] *= 0.0
        raw = f'/tmp/{self.tag}_raw.wav'
        audio.write_wav(raw, mix / max(1.0, np.abs(mix).max() / 0.95))
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', raw, '-af', 'loudnorm=I=-14:TP=-1.5:LRA=11',
                        '-ar', '48000', '-ac', '2', os.path.join(self.proj, 'assets', 'mix.wav')], check=True)

    # -- project
    def build(self):
        if os.path.exists(self.proj):
            shutil.rmtree(self.proj)
        os.makedirs(os.path.join(self.proj, 'compositions'))
        os.makedirs(os.path.join(self.proj, 'assets', 'fonts'))
        shutil.copy(os.path.join(HF_NPM, 'node_modules', 'gsap', 'dist', 'gsap.min.js'), os.path.join(self.proj, 'assets'))
        for f in ('hyperframes.json', 'meta.json', 'package.json'):
            shutil.copy(os.path.join(HERE, 'scaffold', f), self.proj)
        shutil.copy(os.path.join(HERE, 'paper.jpg'), os.path.join(self.proj, 'assets'))
        self.make_font()
        hosts = []
        for ln in self.lines:
            css, body, js = self.scene(ln)
            sid = f'line{ln["i"]:02d}'
            open(os.path.join(self.proj, 'compositions', f'{sid}.html'), 'w').write(C.scene_file(sid, css, body, js, '#000'))
            hosts.append((sid, ln['start'], ln['end']))
        if self.black:
            open(os.path.join(self.proj, 'compositions', 'black.html'), 'w').write(C.scene_file('black', '', '', '', '#000', texture=False))
            hosts.append(('black', self.speech_end, self.speech_end + self.black))
        css, body, js = self.endcard()
        open(os.path.join(self.proj, 'compositions', 'endcard.html'), 'w').write(C.scene_file('endcard', css, body, js, '#0b0c10'))
        hosts.append(('endcard', self.speech_end + self.black, self.total))
        css, body, js = self.captions()
        open(os.path.join(self.proj, 'compositions', 'captions.html'), 'w').write(C.scene_file('captions', css, body, js, 'transparent', texture=False))
        label = self.cfg['label'].format(n=self.n)
        lcss = '.lb{position:absolute;left:120px;right:192px;top:300px;text-align:center;font:800 30px/1 Inter,sans-serif;color:rgba(255,255,255,.9);letter-spacing:.1em;text-shadow:0 2px 10px #000}'
        open(os.path.join(self.proj, 'compositions', 'label.html'), 'w').write(C.scene_file(
            'label', lcss, f'<div class="lb" id="lb">{esc(label)}</div>', 'tl.fromTo("#lb",{opacity:0},{opacity:1,duration:.3,ease:"power2.out"},0.2);\n',
            'transparent', texture=False))
        self.build_audio()
        divs = [f'<div id="{sid}" data-composition-id="{sid}" data-composition-src="compositions/{sid}.html" data-start="{a:.3f}" '
                f'data-duration="{b - a:.3f}" data-track-index="1" data-track-kind="graphics" data-width="{W}" data-height="{H}"></div>'
                for sid, a, b in hosts]
        divs.append(f'<div id="label" data-composition-id="label" data-composition-src="compositions/label.html" data-start="0" '
                    f'data-duration="{self.speech_end:.3f}" data-track-index="2" data-track-kind="graphics" data-width="{W}" data-height="{H}"></div>')
        divs.append(f'<div id="captions" data-composition-id="captions" data-composition-src="compositions/captions.html" data-start="0" '
                    f'data-duration="{self.speech_end:.3f}" data-track-index="3" data-track-kind="captions" data-width="{W}" data-height="{H}"></div>')
        divs.append(f'<audio id="mix" class="clip" src="assets/mix.wav" data-start="0" data-duration="{self.total:.3f}" data-track-index="4" data-volume="1"></audio>')
        nl = '\n'
        index = f'''<!doctype html>
<html lang="{self.lang}">
<head>
<meta charset="UTF-8" />
<meta name="viewport" content="width={W}, height={H}" />
<title>{esc(self.cfg["series"])} EP {self.n}</title>
<script src="assets/gsap.min.js"></script>
<style>
*{{margin:0;padding:0;box-sizing:border-box}}
html,body{{width:{W}px;height:{H}px;overflow:hidden;background:#000}}
#root{{position:relative;width:{W}px;height:{H}px;overflow:hidden;background:#000}}
#label{{z-index:5}}#captions{{z-index:6}}
</style>
</head>
<body>
<div id="root" data-composition-id="main" data-start="0" data-duration="{self.total:.3f}" data-width="{W}" data-height="{H}">
{nl.join(divs)}
</div>
<script>
window.__timelines = window.__timelines || {{}};
window.__timelines["main"] = gsap.timeline({{ paused: true }});
</script>
</body>
</html>
'''
        open(os.path.join(self.proj, 'index.html'), 'w').write(index)
        json.dump(dict(total=self.total, lines=[(l['i'], round(l['start'], 2), round(l['end'], 2)) for l in self.lines]),
                  open(os.path.join(self.proj, 'plan.json'), 'w'), indent=1)
        print(self.tag, 'total', self.total, 'shots', sum(len(self.expand(l)) for l in self.lines))

    def final_name(self):
        return f"{self.cfg['site_series']} {self.site_arc()} Ep {self.n}.mp4"

    def site_arc(self):
        return self.ep.get('site_arc', self.cfg['arc'])

    def render(self):
        sys.path.insert(0, os.path.join(HERE, '..', 'thumbs'))
        import thumb, first_frame   # the cover becomes the first frame (../thumbs/README.md); made now, so a missing one stops here
        cover = thumb.cover(self.modname, self.n, self.lang)
        npx = ['npx', '--prefix', HF_NPM, 'hyperframes']
        r = subprocess.run(npx + ['lint'], cwd=self.proj, capture_output=True, text=True)
        tail = (r.stdout + r.stderr).strip().splitlines()[-1:]
        print('lint:', tail)
        if re.search(r'[1-9]\d* error', r.stdout + r.stderr):
            print(r.stdout[-3000:]); raise SystemExit('lint errors')
        raw = f'/tmp/{self.tag}.mp4'
        subprocess.run(npx + ['render', '--quality', 'delivery', '-o', raw], cwd=self.proj, check=True,
                       stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        os.makedirs(FINAL, exist_ok=True)
        out = os.path.join(FINAL, self.final_name())
        tmp = os.path.join(FINAL, f'.tmp_{self.tag}.mp4')
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', raw, '-i', cover, '-filter_complex',
                        first_frame.PUT + ';[0:a]loudnorm=I=-14:TP=-1.5:LRA=11[s]', '-map', '[v]', '-map', '[s]', '-c:v', 'libx264',
                        '-preset', 'veryfast', '-crf', '21', '-maxrate', '4M', '-bufsize', '8M', '-pix_fmt', 'yuv420p', '-movflags', '+faststart',
                        '-ar', '48000', '-c:a', 'aac', '-b:a', '160k', tmp], check=True)
        os.replace(tmp, out)
        os.remove(raw)
        print('final:', out, round(os.path.getsize(out) / 1e6, 1), 'MB')
        return out


if __name__ == '__main__':
    mod, lang, n = sys.argv[1], sys.argv[2], int(sys.argv[3])
    e = Episode(mod, lang, n)
    e.build()
    if '--render' in sys.argv:
        e.render()
