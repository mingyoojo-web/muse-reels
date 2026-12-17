"""Build the HyperFrames project for Prince Sado EP 3 in one language.
Faster cuts (2-4 shots per line), HyperFrames registry effects (organic light leak, editorial flash),
paper grain, karaoke captions and the Joseon drawing set in joseon.py.
Usage: python3 build3.py en|es   -> /home/claude/hf/proj3_<lang>/"""
import html, json, os, re, shutil, subprocess, sys
import numpy as np
import soundfile as sf
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import audio
import joseon as J
from svgparts import CHEST, ROOF
from ep_sado3 import EN, ES

LANG = sys.argv[1]
EP = EN if LANG == 'en' else ES
W, H = 1080, 1920
PROJ = f'/home/claude/hf/proj3_{LANG}'
HOLD = dict(birth=0.3, scold=0.15, thunder=0.3, regency=0.15, tease=0.5)
END_DUR = 2.8
WD = EP['words']

man = json.load(open(os.path.join(HERE, f'out3_{LANG}', 'voice.json')))
LEAD, TAIL, MINL = man['lead'], man['tail'], man['min_line']


def speech_segments(path, sr_gap=0.12):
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
        elif cur is not None and t - cur[1] >= sr_gap:
            segs.append(tuple(cur)); cur = None
    if cur:
        segs.append(tuple(cur))
    return segs or [(0.0, len(a) / sr)]


lines = []
t = 0.0
for i, (ln, item) in enumerate(zip(EP['lines'], man['lines'])):
    cap, facts, scene, hook = ln[0], ln[1], ln[2], ln[3]
    slot = max(MINL, LEAD + item['dur'] + TAIL) + HOLD.get(scene, 0.0)
    v0 = t + LEAD
    segs = [(v0 + a, v0 + b) for a, b in speech_segments(item['file'])]
    lines.append(dict(i=i, cap=cap, scene=scene, hook=hook, start=t, end=t + slot, v0=v0,
                      v1=v0 + item['dur'], segs=segs, wav=item['file']))
    t += slot
SPEECH_END = t
TOTAL = round(SPEECH_END + END_DUR, 3)


def words_with_times(ln):
    toks, hi = [], False
    for raw in re.findall(r'\[|\]|[^\s\[\]]+', ln['cap']):
        if raw == '[':
            hi = True; continue
        if raw == ']':
            hi = False; continue
        toks.append([raw, hi])
    merged = []
    for w, h in toks:
        if merged and re.fullmatch(r'[.,:;!?»”…]+', w):
            merged[-1][0] += w
        else:
            merged.append([w, h])
    speech = sum(b - a for a, b in ln['segs'])
    chars = [len(w) + 1 for w, _ in merged]
    total = sum(chars)
    out, acc = [], 0.0

    def at(x):
        for a, b in ln['segs']:
            if x <= b - a:
                return a + x
            x -= b - a
        return ln['segs'][-1][1]
    for (w, h), c in zip(merged, chars):
        s = at(acc / total * speech)
        acc += c
        out.append(dict(text=w, hi=h, start=s, end=at(acc / total * speech)))
    return out


def word_time(ln, keys, nth=0):
    """Global time of the nth caption word that contains one of keys (lowercase)."""
    hits = [w['start'] for w in words_with_times(ln) if any(k in w['text'].lower() for k in keys)]
    return hits[min(nth, len(hits) - 1)] if hits else ln['v0'] + 0.5


WEAK_EN = {'the', 'a', 'an', 'of', 'to', 'and', 'with', 'his', 'is', 'are', 'him', 'her', 'own', 'for', 'in', 'on', 'at', 'this', 'was', 'he', 'it', 'who'}
WEAK_ES = {'el', 'la', 'los', 'las', 'de', 'del', 'a', 'al', 'y', 'con', 'su', 'en', 'que', 'un', 'una', 'lo', 'le', 'se', 'es', 'por', 'para', 'él', 'mismo', 'sus'}


def caption_groups():
    groups = []
    for ln in lines:
        if ln['hook']:
            continue
        ws = words_with_times(ln)
        weak = WEAK_EN if LANG == 'en' else WEAK_ES
        cur = []
        for k, w in enumerate(ws):
            cur.append(w)
            text_len = sum(len(x['text']) + 1 for x in cur)
            last = k == len(ws) - 1
            stop = re.search(r'[.!?:;»,]$', w['text'])
            full = len(cur) >= 4 or text_len > 24
            weak_end = w['text'].lower().strip('«»"') in weak
            if last or stop or (full and not (weak_end and len(cur) < 6)):
                groups.append(cur); cur = []
    out = []
    for gi, g in enumerate(groups):
        s = max(0.0, g[0]['start'] - 0.06)
        nxt = groups[gi + 1][0]['start'] - 0.06 if gi + 1 < len(groups) else SPEECH_END
        line_end = next(l['end'] for l in lines if l['start'] <= g[0]['start'] < l['end'])
        e = min(nxt, max(g[-1]['end'] + 0.35, s + 0.6), line_end - 0.05)
        out.append(dict(words=g, start=s, end=max(e, s + 0.3)))
    return out


def L(scene):
    return next(l for l in lines if l['scene'] == scene)


def esc(s):
    return html.escape(s, quote=True)


SFX = []  # (global time, kind, *args)

# ---- shared look: HyperFrames registry effects + paper grain ------------------------------------
# organic-light-leak-overlay and editorial-flash-overlay from the HyperFrames registry (hyperframes add),
# re-timed per instance so one scene can hold several.
FX_CSS = '''
.lk{position:absolute;inset:-16%;opacity:0;overflow:hidden;pointer-events:none;mix-blend-mode:screen;z-index:40}
.lk-l{position:absolute;inset:-20%}
.lk-a{background:radial-gradient(ellipse 52% 110% at 10% 58%,rgb(255 241 197 / 92%),transparent 45%),radial-gradient(ellipse 72% 120% at 24% 54%,rgb(255 126 57 / 78%),transparent 66%);filter:blur(2.8vmin)}
.lk-r{background:radial-gradient(ellipse 58% 105% at 78% 34%,rgb(255 79 61 / 72%),rgb(255 44 92 / 28%) 48%,transparent 76%);filter:blur(4vmin)}
.lk-g{background:linear-gradient(104deg,transparent 24%,rgb(255 144 62 / 30%) 40%,rgb(255 247 205 / 72%) 51%,rgb(255 124 48 / 22%) 62%,transparent 78%);filter:blur(2vmin)}
.ef{position:absolute;inset:-12%;overflow:hidden;pointer-events:none;z-index:41}
.ef-l{position:absolute;inset:0;opacity:0}
.ef-w{background:rgb(255 253 250)}
.ef-c{inset:-18%;background:radial-gradient(ellipse 68% 92% at 37% 47%,#fff 0%,rgb(255 255 255 / 98%) 20%,rgb(255 253 250 / 86%) 45%,rgb(255 174 105 / 32%) 67%,transparent 86%);mix-blend-mode:screen;transform-origin:38% 48%}
.ef-s{inset:-28%;background:linear-gradient(108deg,transparent 21%,rgb(255 174 105 / 10%) 38%,rgb(255 253 250 / 90%) 49%,rgb(255 255 255 / 98%) 53%,rgb(183 218 255 / 24%) 62%,transparent 79%);mix-blend-mode:screen}
.grain{position:absolute;inset:0;background:url("assets/paper.jpg") center/cover;mix-blend-mode:multiply;opacity:.6;pointer-events:none;z-index:50}
.vig{position:absolute;inset:0;background:radial-gradient(ellipse 80% 70% at 50% 45%,rgba(0,0,0,0) 55%,rgba(0,0,0,.6) 100%);pointer-events:none;z-index:51}
.shot{position:absolute;inset:0;overflow:hidden;visibility:hidden}
.cam,.shk{position:absolute;inset:0}
.fg{position:absolute}.fgs{width:100%;height:auto;display:block;overflow:visible}
.tag{position:absolute;transform-origin:50% 100%;background:#ffd400;color:#111;border-radius:28px;padding:10px 26px 12px;text-align:center;box-shadow:0 8px 24px rgba(0,0,0,.55);white-space:nowrap;z-index:30}
.tg-name{display:block;font:900 40px/1.05 Inter,sans-serif;letter-spacing:.01em}
.tg-role{display:block;font:700 30px/1.2 Inter,sans-serif;margin-top:2px}
.stamp{position:absolute;left:120px;right:192px;text-align:center;z-index:30}
.stamp span{display:inline-block;border:8px solid currentColor;border-radius:14px;padding:6px 26px 2px;font:400 96px/1 Oswald,sans-serif;text-transform:uppercase}
.pill{position:absolute;left:120px;right:192px;text-align:center;z-index:30}
.pill span{display:inline-block;background:rgba(10,10,14,.72);border:3px solid #c9a227;color:#fff;border-radius:40px;padding:12px 30px;font:800 34px/1.15 Inter,sans-serif;letter-spacing:.06em}
@font-face{font-family:"HanjaEP3";src:url("assets/fonts/hanja-ep3.otf") format("opentype")}
'''


def leak(uid, t, dur=2.2):
    body = f'<div class="lk" id="{uid}"><div class="lk-l lk-a" id="{uid}-a"></div><div class="lk-l lk-r" id="{uid}-r"></div><div class="lk-l lk-g" id="{uid}-g"></div></div>'
    js = (f'tl.fromTo("#{uid}",{{opacity:0}},{{opacity:.62,duration:{dur * .24:.3f},ease:"sine.out"}},{t + dur * .08:.3f});\n'
          f'tl.to("#{uid}",{{opacity:.3,duration:{dur * .2:.3f},ease:"sine.inOut"}},{t + dur * .42:.3f});\n'
          f'tl.to("#{uid}",{{opacity:0,duration:{dur * .26:.3f},ease:"sine.in"}},{t + dur * .68:.3f});\n'
          f'tl.fromTo("#{uid}-a",{{xPercent:-20,scale:.92,rotation:-4}},{{xPercent:18,scale:1.1,rotation:2,duration:{dur:.3f},ease:"sine.inOut"}},{t:.3f});\n'
          f'tl.fromTo("#{uid}-r",{{xPercent:20,yPercent:-8,scale:1.08}},{{xPercent:-16,yPercent:8,scale:.94,duration:{dur:.3f},ease:"sine.inOut"}},{t:.3f});\n'
          f'tl.fromTo("#{uid}-g",{{xPercent:-28,rotation:-6}},{{xPercent:24,rotation:4,duration:{dur:.3f},ease:"sine.inOut"}},{t:.3f});\n')
    return body, js


def flash(uid, hit, strength=.92):
    body = f'<div class="ef"><div class="ef-l ef-w" id="{uid}-w"></div><div class="ef-l ef-c" id="{uid}-c"></div><div class="ef-l ef-s" id="{uid}-s"></div></div>'
    js = (f'tl.fromTo("#{uid}-w",{{opacity:0}},{{opacity:{strength},duration:.04,ease:"power4.in"}},{hit:.3f});\n'
          f'tl.to("#{uid}-w",{{opacity:0,duration:.18,ease:"power3.out"}},{hit + .04:.3f});\n'
          f'tl.fromTo("#{uid}-c",{{opacity:0,scale:.86,rotation:-5}},{{opacity:1,scale:1,rotation:-5,duration:.05,ease:"power4.in"}},{hit - .01:.3f});\n'
          f'tl.to("#{uid}-c",{{opacity:0,scale:1.18,duration:.34,ease:"power2.out"}},{hit + .04:.3f});\n'
          f'tl.fromTo("#{uid}-s",{{opacity:0,xPercent:-12,rotation:-2}},{{opacity:.9,xPercent:8,rotation:-2,duration:.04,ease:"power4.in"}},{hit:.3f});\n'
          f'tl.to("#{uid}-s",{{opacity:0,xPercent:28,duration:.3,ease:"power2.out"}},{hit + .04:.3f});\n')
    return body, js


def fix_ir(js):
    pat = re.compile(r'tl\.fromTo\("([^"]+)",\{[^{}]*\},\{(.*)\},\s*([-0-9.]+)\);$')
    rows = js.split('\n')
    first = {}
    for i, r in enumerate(rows):
        m = pat.match(r)
        if m:
            tgt, pos = m.group(1), float(m.group(3))
            if tgt not in first or pos < first[tgt][1]:
                first[tgt] = (i, pos)
    for i, r in enumerate(rows):
        m = pat.match(r)
        if m and first[m.group(1)][0] != i:
            k = r.index('},{', len('tl.fromTo("' + m.group(1) + '",')) + 3
            rows[i] = r[:k] + 'immediateRender:false,' + r[k:]
    return '\n'.join(rows)


def scene_file(sid, css, body, js, bg, texture=True):
    js = fix_ir(js)
    tex = '<div class="grain"></div><div class="vig"></div>' if texture else ''
    return f'''<template>
<style>
#root{{position:absolute;inset:0;overflow:hidden;background:{bg}}}
{FX_CSS if texture else ''}
{css}
</style>
<div id="root" data-composition-id="{sid}" data-width="{W}" data-height="{H}">
{body}
{tex}
</div>
<script>
const tl = gsap.timeline({{ paused: true }});
{js}
window.__timelines["{sid}"] = tl;
</script>
</template>
'''


def fig(uid, x, y, w, extra='', **kw):
    return f'<div class="fg" id="{uid}" style="left:{x}px;top:{y}px;width:{w}px;{extra}">{J.fig_svg("fgs", uid + "-svg", **kw)}</div>'


def tag(id_, name, role, x, y):
    role_html = f'<span class="tg-role">{esc(role)}</span>' if role else ''
    return f'<div class="tag" id="{id_}" style="left:{x}px;top:{y}px"><span class="tg-name">{esc(name)}</span>{role_html}</div>'


def blur_in(sel, t, dur=0.18):
    return f'tl.fromTo("{sel}",{{opacity:0,filter:"blur(8px)"}},{{opacity:1,filter:"blur(0px)",duration:{dur},ease:"power4.out"}},{t:.3f});\n'


def pop(sel, t):
    return f'tl.fromTo("{sel}",{{opacity:0,scale:.6,y:30}},{{opacity:1,scale:1,y:0,duration:.4,ease:"back.out(1.6)"}},{t:.3f});\n'


def slam(sel, t, rot=0):
    return f'tl.fromTo("{sel}",{{opacity:0,scale:2.2,rotation:{rot - 6}}},{{opacity:1,scale:1,rotation:{rot},duration:.22,ease:"power4.in"}},{t:.3f});\n'


def shake(sel, t, n=7, amp=14):
    return f'tl.fromTo("{sel}",{{x:0}},{{x:{amp},duration:.04,yoyo:true,repeat:{n},ease:"none"}},{t:.3f});\n'


MOVES = dict(
    push=('{scale:1}', '{scale:1.1,ease:"none"}'),
    punch=('{scale:1.32}', '{scale:1.04,ease:"expo.out"}'),
    pull=('{scale:1.18}', '{scale:1.0,ease:"power1.out"}'),
    panL=('{scale:1.12,x:80}', '{scale:1.12,x:-80,ease:"none"}'),
    panR=('{scale:1.12,x:-80}', '{scale:1.12,x:80,ease:"none"}'),
    up=('{scale:1.1,y:90}', '{scale:1.1,y:-70,ease:"none"}'),
    tilt=('{scale:1.12,rotation:-2.5}', '{scale:1.12,rotation:2.5,ease:"none"}'),
)


def cut_times(ln, n, weights=None):
    """Local start times of n shots in one line, snapped to the narration's pauses when close."""
    D = ln['end'] - ln['start']
    w = weights or [1] * n
    ideal = [sum(w[:k]) / sum(w) * D for k in range(1, n)]
    cands = [a - ln['start'] - 0.08 for a, b in ln['segs'][1:]]
    out = [0.0]
    for x in ideal:
        c = min(cands, key=lambda c: abs(c - x)) if cands else x
        if abs(c - x) > 0.45:
            c = x
        out.append(max(c, out[-1] + 0.75))
    while len(out) > 1 and D - out[-1] < 0.7:
        out[-1] = (out[-2] + D) / 2
    return out


def shots(p, ln, contents, moves, origins=None, weights=None, times=None):
    """contents: inner html of each shot. Returns (body, js, times)."""
    D = ln['end'] - ln['start']
    times = times or cut_times(ln, len(contents), weights)
    body, js = '', ''
    for k, inner in enumerate(contents):
        org = (origins or {}).get(k, '50% 45%')
        body += (f'<div class="shot" id="{p}-s{k}"{" style=\"visibility:visible\"" if k == 0 else ""}>'
                 f'<div class="cam" id="{p}-c{k}" style="transform-origin:{org}"><div class="shk" id="{p}-k{k}">{inner}</div></div></div>\n')
        t0 = times[k]
        t1 = times[k + 1] if k + 1 < len(times) else D
        a, b = MOVES[moves[k]]
        js += f'tl.fromTo("#{p}-c{k}",{a},{b[:-1]},duration:{t1 - t0 + .02:.3f}}},{t0:.3f});\n'
        if k > 0:
            js += f'tl.set("#{p}-s{k - 1}",{{visibility:"hidden"}},{t0:.3f});\n'
            js += f'tl.set("#{p}-s{k}",{{visibility:"visible"}},{t0:.3f});\n'
            SFX.append((ln['start'] + t0, 'tick'))
    return body, js, times


def whip_in(p, ln):
    """Scene entry: fast whip with motion blur."""
    if ln['i'] == 0:
        return ''
    SFX.append((ln['start'] - 0.08, 'whoosh'))
    d = 1 if ln['i'] % 2 else -1
    return f'tl.fromTo("#{p}-wrap",{{x:{160 * d},filter:"blur(18px)"}},{{x:0,filter:"blur(0px)",duration:.22,ease:"power3.out"}},0);\n'


def wrap(p, inner):
    return f'<div id="{p}-wrap" style="position:absolute;inset:0">{inner}</div>'


SKY = dict(
    night='linear-gradient(#060a1c 0%,#14214a 55%,#2a2050 100%)',
    dawn='linear-gradient(#f7d9a0 0%,#e8a970 38%,#8fb0d0 100%)',
    warm='radial-gradient(ellipse at 50% 45%,#ffd890 0%,#c06a28 45%,#3a1408 100%)',
    sepia='radial-gradient(ellipse at 50% 45%,#7a5a3a 0%,#3a2616 60%,#160c06 100%)',
    blood='radial-gradient(ellipse at 50% 40%,#c0201a 0%,#5a0806 55%,#120202 100%)',
    dark='radial-gradient(ellipse at 50% 50%,#24283a 0%,#0c0e16 70%,#050608 100%)',
    hall='radial-gradient(ellipse at 50% 35%,#7a2a1a 0%,#3a120a 60%,#140604 100%)',
    paper='radial-gradient(ellipse at 50% 45%,#efe0bc 0%,#c9b088 70%,#8a6e48 100%)',
    teal='radial-gradient(ellipse at 50% 40%,#2a4a48 0%,#11201f 65%,#060a0a 100%)',
)


def bg(kind, extra=''):
    return f'<div style="position:absolute;inset:-6%;background:{SKY[kind]};{extra}"></div>'


def screen_bg(dim=0.0):
    return (f'<div style="position:absolute;left:-60px;top:240px;width:1200px">{J.irworobongdo(1200, 1000)}</div>'
            f'<div style="position:absolute;left:0;top:1180px;width:1080px;height:800px;background:linear-gradient(#5a2a14,#1a0a04)"></div>'
            + (f'<div style="position:absolute;inset:0;background:rgba(0,0,0,{dim})"></div>' if dim else ''))


def lanterns(p, n, D, y0=1950, seed=1):
    rng = np.random.default_rng(seed)
    body, js = '', ''
    for k in range(n):
        x = int(40 + rng.random() * 960)
        s = 0.6 + rng.random() * 0.8
        top = y0 - int(rng.random() * 900)
        body += (f'<div id="{p}-ln{k}" style="position:absolute;left:{x}px;top:{top}px;width:{int(70 * s)}px;height:{int(90 * s)}px;border-radius:42%;'
                 f'background:radial-gradient(circle at 50% 40%,#fff3c0,#ff8a2a 70%);box-shadow:0 0 {int(50 * s)}px #ffa040"></div>')
        js += f'tl.fromTo("#{p}-ln{k}",{{y:0,x:0}},{{y:{-int(700 + 500 * s)},x:{int(rng.integers(-60, 60))},duration:{D:.3f},ease:"none"}},0);\n'
    return body, js


def hook_layer(p, ln, t_slam):
    m = re.match(r'(.*?)\[(.*?)\](.*)', ln['cap'])
    pre, hi, post = m.group(1).strip(), m.group(2), m.group(3)
    body = (f'<div class="hk" id="{p}-hook"><div class="hk-pre" id="{p}-pre">{esc(pre)}</div>'
            f'<div class="hk-hi" id="{p}-hi">{esc(hi)}{esc(post)}</div></div>')
    css = ('.hk{position:absolute;left:120px;right:192px;top:380px;text-align:center;z-index:35}'
           '.hk-pre{font:800 48px/1.15 Inter,sans-serif;color:#fff;text-shadow:0 4px 18px #000,0 0 6px #000}'
           '.hk-hi{font:400 104px/1.0 Oswald,sans-serif;color:#ffd400;text-transform:uppercase;margin-top:18px;text-shadow:0 6px 24px #000}')
    js = blur_in(f'#{p}-pre', 0.0, 0.2)
    js += f'tl.fromTo("#{p}-hi",{{opacity:0,scale:1.4,filter:"blur(10px)"}},{{opacity:1,scale:1,filter:"blur(0px)",duration:.26,ease:"expo.out"}},{t_slam:.3f});\n'
    return css, body, js


# ---- scenes -----------------------------------------------------------------------------------
def sc_birth(p, ln):
    D = ln['end'] - ln['start']
    lo = lambda x: x - ln['start']
    slam_t = lo(ln['segs'][-1][0]) - 0.05
    lb, lj = lanterns(p, 9, D)
    s0 = (bg('night') + f'<div style="position:absolute;left:0;top:1060px;width:1080px">{J.hall(1080)}</div>'
          f'<div class="bi-year" id="{p}-year">{WD["year1"]}</div>')
    s1 = (bg('warm') + fig(f'{p}-kb', 230, 880, 620, role='king', hat='ikseon', beard=True, baby=True))
    s2 = (bg('night') + f'<div style="position:absolute;left:0;top:1260px;width:1080px">{J.crowd(11, 400, 1.25, "", True)}</div>')
    sb, sj, times = shots(p, ln, [s0, s1, s2], ['push', 'punch', 'up'], origins={1: '50% 62%'})
    hc, hb, hj = hook_layer(p, ln, slam_t)
    l1b, l1j = leak(f'{p}-lk1', 0.0, 2.4)
    l2b, l2j = leak(f'{p}-lk2', times[1] - 0.2, 2.0)
    fb, fj = flash(f'{p}-fl', slam_t + 0.05, .55)
    body = wrap(p, sb) + lb + hb + l1b + l2b + fb
    css = hc + '.bi-year{position:absolute;left:120px;right:192px;top:960px;text-align:center;font:400 230px/1 Oswald,sans-serif;color:#ffd27a;text-shadow:0 0 40px rgba(255,190,90,.6)}'
    js = sj + lj + hj + l1j + l2j + fj
    js += f'tl.fromTo("#{p}-year",{{opacity:0,scale:1.6,filter:"blur(14px)"}},{{opacity:1,scale:1,filter:"blur(0px)",duration:.35,ease:"expo.out"}},0.15);\n'
    js += f'tl.fromTo("#{p}-kb-svg",{{rotation:-1.5,svgOrigin:"150 600"}},{{rotation:1.5,svgOrigin:"150 600",duration:.9,yoyo:true,repeat:3,ease:"sine.inOut"}},{times[1]:.3f});\n'
    SFX.extend([(ln['start'] + 0.15, 'impact'), (ln['start'] + slam_t, 'impact'), (ln['start'] + slam_t, 'crackle', 1.2),
                (ln['start'] + times[1], 'flash')])
    return css, body, js, '#060a1c'


def sc_recap(p, ln):
    kt, pt = EP['tags']['king'], EP['tags']['prince']
    prince = (bg('sepia') + fig(f'{p}-pr', 120, 640, 460, role='prince', hat='ikseon', mood='sad')
              + tag(f'{p}-tp', pt[0], pt[1], 470, 760))
    chest = (bg('sepia') + f'<div style="position:absolute;left:220px;top:760px;width:640px">'
             f'{CHEST.format(cls="rc-chest", id=p + "-ch")}</div>' + f'<div class="pill" style="top:640px"><span>{esc(WD["chest"])}</span></div>')
    king = (bg('sepia') + fig(f'{p}-kg', 500, 600, 480, role='king', hat='ikseon', beard=True, mood='angry')
            + tag(f'{p}-tk', kt[0], kt[1], 130, 760))
    order = [prince, chest, king] if LANG == 'en' else [prince, king, chest]
    names = ['prince', 'chest', 'king'] if LANG == 'en' else ['prince', 'king', 'chest']
    sb, sj, times = shots(p, ln, order, ['pull', 'push', 'punch'], origins={0: '35% 45%', 2: '60% 45%'})
    st = f'<div class="stamp" id="{p}-st" style="top:420px;color:#e0342a"><span>{esc(WD["recap"])}</span></div>'
    l1b, l1j = leak(f'{p}-lk', 0.0, 2.2)
    css = '.rc-chest{width:100%;height:auto;display:block}#' + p + '-wrap .cam{filter:sepia(.75) saturate(.8) contrast(1.05)}'
    js = sj + l1j + slam(f'#{p}-st', 0.12, -6)
    js += f'tl.to("#{p}-st",{{opacity:0,duration:.2}},{times[1] - 0.2:.3f});\n'
    js += pop(f'#{p}-tp', times[names.index('prince')] + 0.35)
    js += pop(f'#{p}-tk', times[names.index('king')] + 0.15)
    SFX.extend([(ln['start'] + 0.12, 'thump'), (ln['start'] + 0.12, 'flash'),
                (ln['start'] + times[names.index('prince')] + 0.35, 'clack'), (ln['start'] + times[names.index('king')] + 0.15, 'clack')])
    return css, wrap(p, sb) + st + l1b, whip_in(p, ln) + js, '#160c06'


def sc_palace(p, ln):
    s0 = (bg('dawn') + f'<div style="position:absolute;left:-40px;top:700px;width:1160px">{J.hall(1160)}</div>'
          f'<div class="pill" id="{p}-loc" style="top:560px"><span>{esc(WD["palace"])}</span></div>')
    s1 = (bg('warm') + f'<div style="position:absolute;left:300px;top:640px;width:480px">{J.paper_door(480, 640, True)}</div>'
          f'<div id="{p}-glow" style="position:absolute;left:190px;top:560px;width:700px;height:800px;border-radius:50%;background:radial-gradient(circle,rgba(255,230,150,.55),rgba(255,200,100,0) 65%)"></div>')
    sb, sj, times = shots(p, ln, [s0, s1], ['panR', 'push'])
    lb, lj = leak(f'{p}-lk', times[1] - 0.1, 2.0)
    js = sj + lj + pop(f'#{p}-loc', 0.3)
    js += f'tl.fromTo("#{p}-glow",{{opacity:.5,scale:.9}},{{opacity:1,scale:1.08,duration:.7,yoyo:true,repeat:3,ease:"sine.inOut"}},{times[1]:.3f});\n'
    SFX.extend([(ln['start'] + 0.3, 'clack'), (ln['start'] + times[1], 'flash')])
    return '', wrap(p, sb) + lb, whip_in(p, ln) + js, '#8fb0d0'


def officials_row(p, y, w, center_gap=260, pose='bow', looks=(1, 1, -1, -1), roles=('red', 'blue', 'green', 'red')):
    left = [-40, 130] if center_gap >= 260 else [-20, 180]
    xs = left + [1080 - left[1] - w, 1080 - left[0] - w]
    out = ''
    for k, (x, lk, r) in enumerate(zip(xs, looks, roles)):
        out += fig(f'{p}-of{k}', x, y, w, role=r, hat='samo', pose=pose, look=lk, beard=(k % 2 == 0))
    return out


def sc_invest(p, ln):
    s0 = screen_bg() + fig(f'{p}-kg', 330, 640, 430, role='king', hat='ikseon', beard=True)
    s1 = (screen_bg(.35) + officials_row(p, 1170, 300) + fig(f'{p}-cp', 420, 1250, 240, role='prince', hat='child')
          + f'<div class="stamp" id="{p}-st" style="top:560px;color:#ffd400"><span>{esc(EP["tags"]["cp"])}</span></div>')
    sb, sj, times = shots(p, ln, [s0, s1], ['punch', 'push'], origins={0: '50% 40%', 1: '50% 60%'})
    t_st = max(times[1] + 0.3, ln['v1'] - ln['start'] - 0.9)
    fb, fj = flash(f'{p}-fl', t_st + 0.2, .5)
    js = sj + fj + slam(f'#{p}-st', t_st, -5)
    for k in range(4):
        js += f'tl.fromTo("#{p}-of{k}",{{y:-30}},{{y:0,duration:.5,ease:"power2.out"}},{times[1] + 0.05 * k:.3f});\n'
    SFX.extend([(ln['start'] + t_st + 0.2, 'thump'), (ln['start'] + t_st + 0.2, 'impact')])
    return '', wrap(p, sb) + fb, whip_in(p, ln) + js, '#20304f'


def sc_recite(p, ln):
    book = (bg('hall') + f'<div class="bk" id="{p}-bk"><div class="bk-h">孝經</div><div class="bk-t">{esc(WD["book"])}</div></div>'
            '')
    boy = bg('warm') + fig(f'{p}-boy', 360, 1170, 360, role='prince', hat='child', hol=True)
    hall = (bg('hall') + fig(f'{p}-kg', 400, 640, 300, role='king', hat='ikseon', beard=True)
            + officials_row(p, 1160, 280, center_gap=200, pose='stand', looks=(1, 1, -1, -1), roles=('red', 'blue', 'green', 'blue')))
    sb, sj, times = shots(p, ln, [book, boy, hall], ['punch', 'push', 'panL'], origins={0: '50% 50%'})
    css = ('.bk{position:absolute;left:290px;top:430px;width:500px;height:590px;background:#efe3c4;border:10px solid #5a2a14;border-radius:8px;'
           'box-shadow:0 30px 60px rgba(0,0,0,.6);text-align:center}'
           '.bk-h{font:400 190px/1.05 HanjaEP3,serif;color:#1a1210;margin-top:36px;writing-mode:vertical-rl;display:inline-block;height:400px}'
           '.bk-t{font:italic 700 36px/1.15 "EB Garamond",serif;color:#5a2a14;margin:14px 34px 0}')
    js = sj + f'tl.fromTo("#{p}-bk",{{rotation:-6,y:60}},{{rotation:0,y:0,duration:.5,ease:"back.out(1.4)"}},0.05);\n'
    js += f'tl.fromTo("#{p}-boy",{{y:0}},{{y:-10,duration:.25,yoyo:true,repeat:5,ease:"sine.inOut"}},{times[1]:.3f});\n'
    for k in range(4):
        js += f'tl.fromTo("#{p}-of{k}-svg",{{rotation:0,svgOrigin:"150 600"}},{{rotation:{3 if k < 2 else -3},svgOrigin:"150 600",duration:.5,ease:"power2.out"}},{times[2] + 0.1 * k:.3f});\n'
    SFX.extend([(ln['start'] + 0.1, 'thump')])
    return css, wrap(p, sb), whip_in(p, ln) + js, '#3a120a'


def sc_scold(p, ln):
    k1 = bg('blood') + fig(f'{p}-kA', 150, 560, 760, role='king', hat='ikseon', beard=True, mood='angry', pose='shout')
    b1 = bg('dark') + f'<div id="{p}-spot1" class="spot"></div>' + fig(f'{p}-b1', 380, 1000, 320, role='prince', hat='child', pose='kneel', mood='sad')
    k2 = bg('blood') + fig(f'{p}-kB', 40, 420, 1000, role='king', hat='ikseon', beard=True, mood='angry', pose='shout')
    b2 = bg('dark') + f'<div class="spot" style="opacity:.6"></div>' + fig(f'{p}-b2', 420, 1060, 240, role='prince', hat='child', pose='kneel', mood='sad')
    sb, sj, times = shots(p, ln, [k1, b1, k2, b2], ['punch', 'pull', 'punch', 'push'], origins={0: '50% 42%', 2: '48% 36%'})
    hits = [times[0] + 0.45, times[2] + 0.15]
    f1b, f1j = flash(f'{p}-f1', hits[0], .7)
    f2b, f2j = flash(f'{p}-f2', hits[1], .8)
    css = '.spot{position:absolute;left:190px;top:700px;width:700px;height:1000px;background:radial-gradient(ellipse at 50% 60%,rgba(255,230,180,.35),rgba(255,230,180,0) 65%)}'
    js = sj + f1j + f2j + shake(f'#{p}-k0', hits[0]) + shake(f'#{p}-k2', hits[1], 9, 20)
    js += f'tl.fromTo("#{p}-kA-svg-arm",{{rotation:-10,svgOrigin:"205 205"}},{{rotation:8,svgOrigin:"205 205",duration:.12,yoyo:true,repeat:5,ease:"sine.inOut"}},{times[0] + 0.2:.3f});\n'
    js += f'tl.fromTo("#{p}-kB-svg-arm",{{rotation:-10,svgOrigin:"205 205"}},{{rotation:8,svgOrigin:"205 205",duration:.1,yoyo:true,repeat:5,ease:"sine.inOut"}},{times[2]:.3f});\n'
    js += f'tl.fromTo("#{p}-b1",{{x:0}},{{x:5,duration:.06,yoyo:true,repeat:9,ease:"none"}},{times[1] + 0.2:.3f});\n'
    SFX.extend([(ln['start'] + h, 'impact') for h in hits] + [(ln['start'] + h, 'hit') for h in hits])
    return css, wrap(p, sb) + f1b + f2b, whip_in(p, ln) + js, '#120202'


def bolt(uid, x, scale=1.0):
    pts = '60,0 20,220 70,230 0,520 120,180 66,172 120,0'
    return (f'<svg id="{uid}" viewBox="0 0 130 530" style="position:absolute;left:{x}px;top:250px;width:{int(170 * scale)}px;opacity:0;'
            f'filter:drop-shadow(0 0 20px #bfe0ff) drop-shadow(0 0 50px #8fc0ff)"><polygon points="{pts}" fill="#f4fbff"/></svg>')


def sc_thunder(p, ln):
    memo = (bg('paper') + fig(f'{p}-lady', 110, 760, 380, role='lady', hat='lady')
            + f'<div class="mm" id="{p}-mm"><div class="mm-t">{esc(WD["memoir"])}</div><div class="mm-l"></div><div class="mm-l"></div><div class="mm-l s"></div></div>')
    storm = (bg('night', 'filter:brightness(.7)') + f'<div class="rain" id="{p}-rain"></div>' + bolt(f'{p}-bolt', 560)
             + f'<div style="position:absolute;left:0;top:1080px;width:1080px">{ROOF.format(cls="th-roof", fill="#03040a")}</div>'
             + f'<div style="position:absolute;left:0;top:1560px;width:1080px;height:400px;background:#03040a"></div>')
    door = (bg('dark') + f'<div class="dr" id="{p}-dr">{J.paper_door(520, 700, False)}'
            f'<div class="dr-boy" id="{p}-boy">{J.fig_svg("fgs", p + "-boysvg", role="prince", hat="child", pose="kneel")}</div>'
            f'<div class="dr-lit" id="{p}-lit"></div></div>' + f'<div class="rain" id="{p}-rain2" style="opacity:.35"></div>')
    sb, sj, times = shots(p, ln, [memo, storm, door], ['push', 'tilt', 'push'], weights=[1.1, 1, 1.2])
    hit1 = min(max(word_time(ln, ['thunder', 'tronaba']) - ln['start'], times[1] + 0.1), times[2] - 0.35)
    hit2 = times[2] + 0.35
    f1b, f1j = flash(f'{p}-f1', hit1, .95)
    f2b, f2j = flash(f'{p}-f2', hit2, .7)
    D = ln['end'] - ln['start']
    css = ('.mm{position:absolute;left:500px;top:620px;width:400px;height:560px;background:#f3e6c6;border:6px solid #7a5a3a;padding:36px 30px;box-shadow:0 24px 50px rgba(0,0,0,.5)}'
           '.mm-t{font:italic 700 40px/1.15 "EB Garamond",serif;color:#3a2214}'
           '.mm-l{height:8px;background:#7a6a58;opacity:.5;margin-top:30px;border-radius:4px}.mm-l.s{width:60%}'
           '.rain{position:absolute;inset:-200px;background:repeating-linear-gradient(100deg,rgba(190,210,255,0) 0 22px,rgba(190,210,255,.35) 22px 24px);}'
           '.dr{position:absolute;left:280px;top:600px;width:520px;height:700px;overflow:hidden;box-shadow:0 0 60px rgba(0,0,0,.8)}'
           '.dr-boy{position:absolute;left:110px;top:200px;width:300px;filter:brightness(0) blur(2px);opacity:.75}'
           '.dr-lit{position:absolute;inset:0;background:#e8f2ff;mix-blend-mode:screen;opacity:0}')
    js = sj + f1j + f2j
    js += f'tl.fromTo("#{p}-rain",{{y:0}},{{y:260,duration:{D:.3f},ease:"none"}},0);\n'
    js += f'tl.fromTo("#{p}-rain2",{{y:0}},{{y:200,duration:{D:.3f},ease:"none"}},0);\n'
    js += f'tl.fromTo("#{p}-bolt",{{opacity:0}},{{opacity:1,duration:.03}},{hit1 - 0.02:.3f});\n'
    js += f'tl.to("#{p}-bolt",{{opacity:0,duration:.35,ease:"power2.in"}},{hit1 + 0.2:.3f});\n'
    js += f'tl.fromTo("#{p}-lit",{{opacity:0}},{{opacity:.85,duration:.04}},{hit2:.3f});\n'
    js += f'tl.to("#{p}-lit",{{opacity:0,duration:.4,ease:"power2.out"}},{hit2 + 0.06:.3f});\n'
    js += f'tl.fromTo("#{p}-boy",{{x:0}},{{x:6,duration:.05,yoyo:true,repeat:15,ease:"none"}},{times[2] + 0.2:.3f});\n'
    js += shake(f'#{p}-k1', hit1, 9, 16)
    js += f'tl.fromTo("#{p}-mm",{{rotation:4,y:40}},{{rotation:-2,y:0,duration:.6,ease:"power2.out"}},0.05);\n'
    SFX.extend([(ln['start'] + hit1, 'impact'), (ln['start'] + hit1, 'crackle', 1.6), (ln['start'] + hit2, 'crackle', 1.0),
                (ln['start'] + hit2, 'thump')])
    return css, wrap(p, sb) + f1b + f2b, whip_in(p, ln) + js, '#060a1c'


def sc_regency(p, ln):
    nums = (bg('blood') + f'<div class="rg-y" id="{p}-y">{WD["year2"]}</div><div class="rg-a" id="{p}-a">{esc(WD["age14"])}</div>')
    court = screen_bg(.2) + officials_row(p, 1190, 280) + fig(f'{p}-tp', 340, 700, 400, role='prince', hat='ikseon')
    seal = (bg('hall') + f'<div class="doc"><div class="doc-l"></div><div class="doc-l"></div><div class="doc-l"></div><div class="doc-l"></div><div class="doc-l"></div>'
            f'<div class="imp" id="{p}-imp"></div></div><div class="sl" id="{p}-sl"></div>')
    sb, sj, times = shots(p, ln, [nums, court, seal], ['punch', 'push', 'punch'])
    t_seal = times[2] + 0.35
    css = ('.rg-y{position:absolute;left:120px;right:192px;top:460px;text-align:center;font:400 200px/1 Oswald,sans-serif;color:#ffd27a}'
           '.rg-a{position:absolute;left:120px;right:192px;top:720px;text-align:center;font:400 170px/1 Oswald,sans-serif;color:#fff}'
           '.doc{position:absolute;left:220px;top:560px;width:640px;height:760px;background:#f3e6c6;border:6px solid #8a6a48;display:flex;flex-direction:row-reverse;gap:44px;padding:60px}'
           '.doc-l{width:16px;height:520px;background:linear-gradient(#2a201a 0 12%,transparent 12% 16%,#2a201a 16% 40%,transparent 40% 44%,#2a201a 44% 80%,transparent 80%);opacity:.7}'
           '.imp{position:absolute;left:200px;top:400px;width:230px;height:230px;border:14px solid #c0201a;background:rgba(192,32,26,.15);opacity:0;transform:rotate(-4deg)}'
           '.sl{position:absolute;left:400px;top:930px;width:260px;height:300px;background:linear-gradient(#9a7a3a,#5a4220);border-radius:20px 20px 8px 8px;box-shadow:0 30px 40px rgba(0,0,0,.6)}')
    js = sj + slam(f'#{p}-y', 0.1) + slam(f'#{p}-a', 0.55)
    js += f'tl.fromTo("#{p}-sl",{{y:-420,opacity:1}},{{y:0,duration:.3,ease:"power4.in"}},{t_seal - 0.3:.3f});\n'
    js += f'tl.to("#{p}-sl",{{y:-520,duration:.45,ease:"power2.out"}},{t_seal + 0.15:.3f});\n'
    js += f'tl.fromTo("#{p}-imp",{{opacity:0}},{{opacity:1,duration:.03}},{t_seal:.3f});\n'
    js += shake(f'#{p}-k2', t_seal, 5, 10)
    js += f'tl.fromTo("#{p}-tp",{{y:30}},{{y:0,duration:.6,ease:"power2.out"}},{times[1]:.3f});\n'
    for k in range(4):
        js += f'tl.fromTo("#{p}-of{k}",{{y:-30}},{{y:0,duration:.5,ease:"power2.out"}},{times[1] + 0.2 + 0.05 * k:.3f});\n'
    SFX.extend([(ln['start'] + 0.1, 'impact'), (ln['start'] + 0.55, 'thump'), (ln['start'] + t_seal, 'impact'), (ln['start'] + t_seal, 'hit')])
    return css, wrap(p, sb), whip_in(p, ln) + js, '#5a0806'


def sc_accuse(p, ln):
    two = (bg('teal') + fig(f'{p}-o1', 20, 700, 440, role='blue', hat='samo', beard=True, mood='angry', pose='point')
           + fig(f'{p}-o2', 380, 760, 400, role='green', hat='samo', mood='angry', pose='point'))
    king = bg('blood', 'filter:saturate(.8)') + fig(f'{p}-kg', 90, 470, 900, role='king', hat='ikseon', beard=True, mood='angry')
    alone = (bg('dark') + f'<div class="hand" id="{p}-h1" style="left:-200px;top:700px"></div><div class="hand r" id="{p}-h2" style="left:800px;top:860px"></div>'
             + fig(f'{p}-pr', 400, 900, 300, role='prince', hat='ikseon', mood='sad'))
    sb, sj, times = shots(p, ln, [two, king, alone], ['panL', 'punch', 'push'], origins={1: '50% 40%'})
    css = ('.hand{position:absolute;width:480px;height:120px;border-radius:60px;background:#000;filter:blur(10px);opacity:.85}'
           '.hand.r{transform:scaleX(-1)}')
    js = sj
    js += f'tl.fromTo("#{p}-o1-svg-arm",{{rotation:6,svgOrigin:"196 210"}},{{rotation:-4,svgOrigin:"196 210",duration:.18,yoyo:true,repeat:5,ease:"sine.inOut"}},0.1);\n'
    js += f'tl.fromTo("#{p}-o2-svg-arm",{{rotation:-5,svgOrigin:"196 210"}},{{rotation:5,svgOrigin:"196 210",duration:.2,yoyo:true,repeat:5,ease:"sine.inOut"}},0.2);\n'
    js += f'tl.fromTo("#{p}-h1",{{x:-200}},{{x:120,duration:1.2,ease:"power2.out"}},{times[2]:.3f});\n'
    js += f'tl.fromTo("#{p}-h2",{{x:200}},{{x:-120,duration:1.2,ease:"power2.out"}},{times[2] + 0.1:.3f});\n'
    SFX.extend([(ln['start'] + times[1], 'thump'), (ln['start'] + times[2] + 0.1, 'crackle', 0.8)])
    return css, wrap(p, sb), whip_in(p, ln) + js, '#060a0a'


def splatter(uid, seed=7, cx=780, cy=640):
    rng = np.random.default_rng(seed)
    blobs = [f'<circle cx="{cx}" cy="{cy}" r="95" fill="#a3080a"/>']
    for k in range(26):
        a = rng.random() * 6.283
        d = 90 + rng.random() * 300
        r = 6 + rng.random() * 36
        blobs.append(f'<circle cx="{cx + np.cos(a) * d:.0f}" cy="{cy + np.sin(a) * d * 0.8:.0f}" r="{r:.0f}" fill="#b00c0c"/>')
    for k in range(6):
        x = cx - 160 + rng.random() * 300
        h = 140 + rng.random() * 320
        blobs.append(f'<rect x="{x:.0f}" y="{cy + 30}" width="{10 + rng.random() * 18:.0f}" height="{h:.0f}" rx="9" fill="#8a0606"/>')
    return f'<svg id="{uid}" viewBox="0 0 1080 1100" style="position:absolute;left:0;top:220px;width:1080px;z-index:20;transform-origin:72% 58%">{"".join(blobs)}</svg>'


def sc_tease(p, ln):
    year = bg('dark') + f'<div class="tz-y" id="{p}-y">{WD["year3"]}</div>'
    sword = (bg('blood') + f'<div class="tz-moon"></div>'
             + f'<div class="tz-fig" id="{p}-fig">{J.fig_svg("fgs", p + "-figsvg", role="prince", hat="ikseon", pose="shout")}</div>'
             + f'<div class="tz-sw" id="{p}-sw"></div>' + splatter(f'{p}-sp')
             + f'<div class="tz-fall" id="{p}-fall">{J.fig_svg("fgs", p + "-fallsvg", role="white", hat="gat")}</div>')
    D = ln['end'] - ln['start']
    tc = min(max(word_time(ln, ['prince', 'príncipe']) - ln['start'] - 0.12, 1.2), D - 1.4)
    sb, sj, times = shots(p, ln, [year, sword], ['punch', 'push'], times=[0.0, tc])
    hit = max(word_time(ln, ['kill', 'matar']) - ln['start'] - 0.05, times[1] + 0.25)
    f1b, f1j = flash(f'{p}-f1', 0.18, .6)
    f2b, f2j = flash(f'{p}-f2', hit, .9)
    css = ('.tz-y{position:absolute;left:120px;right:192px;top:600px;text-align:center;font:400 280px/1 Oswald,sans-serif;color:#e0241c;text-shadow:0 0 60px rgba(224,36,28,.6)}'
           '.tz-moon{position:absolute;left:640px;top:330px;width:240px;height:240px;border-radius:50%;background:#f6d8c0;opacity:.85}'
           '.tz-fig{position:absolute;left:260px;top:620px;width:520px;filter:brightness(0)}'
           '.tz-sw{position:absolute;left:760px;top:420px;width:22px;height:380px;background:linear-gradient(#e9eef5,#7a8494);border-radius:6px;transform-origin:50% 100%;transform:rotate(28deg)}'
           '.tz-fall{position:absolute;left:640px;top:800px;width:300px;filter:brightness(0);opacity:.9}')
    js = sj + f1j + f2j
    js += f'tl.fromTo("#{p}-y",{{opacity:0,scale:2.4,filter:"blur(16px)"}},{{opacity:1,scale:1,filter:"blur(0px)",duration:.3,ease:"expo.out"}},0.12);\n'
    js += f'tl.fromTo("#{p}-sw",{{rotation:28}},{{rotation:-70,duration:.16,ease:"power4.in"}},{hit - 0.16:.3f});\n'
    js += f'tl.fromTo("#{p}-sp",{{scale:0,opacity:0}},{{scale:1,opacity:1,duration:.14,ease:"power4.out"}},{hit:.3f});\n'
    js += f'tl.fromTo("#{p}-fall",{{y:0,rotation:0,opacity:.9}},{{y:900,rotation:85,duration:.9,ease:"power2.in"}},{hit + 0.05:.3f});\n'
    js += shake(f'#{p}-k1', hit, 7, 18)
    SFX.extend([(ln['start'] + 0.12, 'impact'), (ln['start'] + hit, 'impact'), (ln['start'] + hit, 'hit'), (ln['start'] + hit, 'crackle', 0.9),
                (ln['start'] - 0.1, 'riser', 1.0)])
    return css, wrap(p, sb) + f1b + f2b, whip_in(p, ln) + js, '#120202'


def sc_endcard(p, s0, s1):
    a, b, c = EP['next']
    body = (f'<div class="ec-wrap"><div class="ec-a" id="ec-a">{esc(a)}</div><div class="ec-b" id="ec-b">{esc(b)}</div>'
            f'<div class="ec-c" id="ec-c">{esc(c)}</div></div>')
    css = ('.ec-wrap{position:absolute;left:120px;right:192px;top:560px;text-align:center}'
           '.ec-a{font:800 44px/1 Inter,sans-serif;color:#fff;letter-spacing:.12em}'
           '.ec-b{font:400 220px/1 Oswald,sans-serif;color:#ffd400;margin-top:20px}'
           '.ec-c{font:800 68px/1.1 Inter,sans-serif;color:#fff;margin-top:14px}')
    js = blur_in('#ec-a', 0.1) + blur_in('#ec-b', 0.25, 0.22) + blur_in('#ec-c', 0.45, 0.22)
    return css, body, js, '#0b0c10'


def captions_comp(groups):
    """Karaoke captions: the spoken word gets a pill (yellow, or red for highlighted words)."""
    divs, js = [], ''
    sh_on = '0px 0px 6px rgba(0,0,0,1),0px 4px 0px rgba(0,0,0,1),0px 6px 18px rgba(0,0,0,0.9)'
    sh_off = '0px 0px 0px rgba(0,0,0,0),0px 0px 0px rgba(0,0,0,0),0px 0px 0px rgba(0,0,0,0)'
    for gi, g in enumerate(groups):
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
                js += f'tl.fromTo("#{wid}",{{backgroundColor:"rgba(255,212,0,0)",color:"#ffffff",textShadow:"{sh_on}"}},{{backgroundColor:"rgba(255,212,0,1)",color:"#111111",textShadow:"{sh_off}",duration:.06}},{ws:.3f});\n'
                js += f'tl.to("#{wid}",{{backgroundColor:"rgba(255,212,0,0)",color:"#ffffff",textShadow:"{sh_on}",duration:.08}},{we:.3f});\n'
        divs.append(f'<div class="cg" id="cg{gi}">{spans.strip()}</div>')
        js += f'tl.fromTo("#cg{gi}",{{opacity:0,y:18,scale:.92}},{{opacity:1,y:0,scale:1,duration:.12,ease:"back.out(2)"}},{g["start"]:.3f});\n'
        js += f'tl.to("#cg{gi}",{{opacity:0,duration:.1,ease:"power2.in"}},{g["end"] - 0.1:.3f});\n'
        js += f'tl.set("#cg{gi}",{{opacity:0,visibility:"hidden"}},{g["end"]:.3f});\n'
    css = '''
.cg{position:absolute;left:120px;right:192px;top:1050px;height:190px;display:flex;align-items:center;justify-content:center;flex-wrap:wrap;
 text-align:center;font:900 66px/1.18 Inter,sans-serif;color:#fff;opacity:0;overflow:visible}
.cw{margin:0 .04em;padding:0 .14em .04em;border-radius:14px;color:#fff;
 text-shadow:0px 0px 6px rgba(0,0,0,1),0px 4px 0px rgba(0,0,0,1),0px 6px 18px rgba(0,0,0,0.9)}
.cw.hi{color:#ffd400}
'''
    return css, '\n'.join(divs), js, 'transparent'


def label_comp():
    body = f'<div class="lb" id="lb">{esc(EP["label"])}</div>'
    css = '.lb{position:absolute;left:120px;right:192px;top:300px;text-align:center;font:800 30px/1 Inter,sans-serif;color:rgba(255,255,255,.9);letter-spacing:.1em;text-shadow:0 2px 10px #000}'
    js = 'tl.fromTo("#lb",{opacity:0},{opacity:1,duration:.3,ease:"power2.out"},0.2);\n'
    return css, body, js, 'transparent'


def build_audio():
    sr = audio.SR
    events = [e for e in SFX if 0 <= e[0] < TOTAL]
    events.append((TOTAL - END_DUR, 'thump'))
    # low heartbeat under scolding and thunder
    hb0, hb1 = L('scold')['start'], L('thunder')['end']
    x = hb0 + 0.2
    while x < hb1:
        events += [(x, 'thump'), (x + 0.22, 'thump')]
        x += 1.1
    fx = audio.synth(TOTAL, events, 11, 55.0) * 0.5
    mix = fx.astype(np.float64).copy()
    for ln in lines:
        v, vsr = sf.read(ln['wav'])
        if v.ndim > 1:
            v = v.mean(1)
        n_out = int(len(v) * sr / vsr)
        v48 = np.interp(np.arange(n_out) * vsr / sr, np.arange(len(v)), v)
        i0 = int(ln['v0'] * sr)
        n = min(n_out, len(mix) - i0)
        mix[i0:i0 + n, 0] += v48[:n] * 0.9
        mix[i0:i0 + n, 1] += v48[:n] * 0.9
    raw = '/tmp/mix3_raw_%s.wav' % LANG
    audio.write_wav(raw, mix / max(1.0, np.abs(mix).max() / 0.95))
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', raw, '-af', 'loudnorm=I=-14:TP=-1.5:LRA=11',
                    '-ar', '48000', '-ac', '2', os.path.join(PROJ, 'assets', 'mix.wav')], check=True)


SCENE_FN = dict(birth=sc_birth, recap=sc_recap, palace=sc_palace, invest=sc_invest, recite=sc_recite,
                scold=sc_scold, thunder=sc_thunder, regency=sc_regency, accuse=sc_accuse, tease=sc_tease)


def main():
    if os.path.exists(PROJ):
        shutil.rmtree(PROJ)
    os.makedirs(os.path.join(PROJ, 'compositions'))
    os.makedirs(os.path.join(PROJ, 'assets', 'fonts'))
    shutil.copy('/home/claude/hf/proj/assets/gsap.min.js', os.path.join(PROJ, 'assets'))
    for f in ('hyperframes.json', 'meta.json', 'package.json'):
        shutil.copy(os.path.join('/home/claude/hf/scaffold', f), PROJ)
    shutil.copy(os.path.join(HERE, 'hanja-ep3.otf'), os.path.join(PROJ, 'assets', 'fonts'))
    shutil.copy(os.path.join(HERE, 'paper.jpg'), os.path.join(PROJ, 'assets'))
    scenes = []
    for ln in lines:
        sid = ln['scene']
        css, body, js, bgc = SCENE_FN[sid](sid[:3] + str(ln['i']), ln)
        open(os.path.join(PROJ, 'compositions', f'{sid}.html'), 'w').write(scene_file(sid, css, body, js, bgc))
        scenes.append((sid, ln['start'], ln['end']))
    css, body, js, bgc = sc_endcard('ec', SPEECH_END, TOTAL)
    open(os.path.join(PROJ, 'compositions', 'endcard.html'), 'w').write(scene_file('endcard', css, body, js, bgc))
    scenes.append(('endcard', SPEECH_END, TOTAL))
    css, body, js, bgc = captions_comp(caption_groups())
    open(os.path.join(PROJ, 'compositions', 'captions.html'), 'w').write(scene_file('captions', css, body, js, bgc, texture=False))
    css, body, js, bgc = label_comp()
    open(os.path.join(PROJ, 'compositions', 'label.html'), 'w').write(scene_file('label', css, body, js, bgc, texture=False))
    build_audio()
    hosts = []
    for sid, s0, s1 in scenes:
        hosts.append(f'<div id="{sid}" data-composition-id="{sid}" data-composition-src="compositions/{sid}.html" '
                     f'data-start="{s0:.3f}" data-duration="{s1 - s0:.3f}" data-track-index="1" '
                     f'data-track-kind="graphics" data-width="{W}" data-height="{H}"></div>')
    hosts.append(f'<div id="label" data-composition-id="label" data-composition-src="compositions/label.html" data-start="0" '
                 f'data-duration="{SPEECH_END:.3f}" data-track-index="2" data-track-kind="graphics" data-width="{W}" data-height="{H}"></div>')
    hosts.append(f'<div id="captions" data-composition-id="captions" data-composition-src="compositions/captions.html" data-start="0" '
                 f'data-duration="{SPEECH_END:.3f}" data-track-index="3" data-track-kind="captions" data-width="{W}" data-height="{H}"></div>')
    hosts.append(f'<audio id="mix" class="clip" src="assets/mix.wav" data-start="0" data-duration="{TOTAL:.3f}" data-track-index="4" data-volume="1"></audio>')
    index = f'''<!doctype html>
<html lang="{LANG}">
<head>
<meta charset="UTF-8" />
<meta name="viewport" content="width={W}, height={H}" />
<title>{esc(EP["series"])} EP 3</title>
<script src="assets/gsap.min.js"></script>
<style>
*{{margin:0;padding:0;box-sizing:border-box}}
html,body{{width:{W}px;height:{H}px;overflow:hidden;background:#000}}
#root{{position:relative;width:{W}px;height:{H}px;overflow:hidden;background:#000}}
#label{{z-index:5}}
#captions{{z-index:6}}
</style>
</head>
<body>
<div id="root" data-composition-id="main" data-start="0" data-duration="{TOTAL:.3f}" data-width="{W}" data-height="{H}">
{chr(10).join(hosts)}
</div>
<script>
window.__timelines = window.__timelines || {{}};
window.__timelines["main"] = gsap.timeline({{ paused: true }});
</script>
</body>
</html>
'''
    open(os.path.join(PROJ, 'index.html'), 'w').write(index)
    json.dump(dict(total=TOTAL, speech_end=SPEECH_END, scenes=[(s, round(a, 2), round(b, 2)) for s, a, b in scenes]),
              open(os.path.join(PROJ, 'plan.json'), 'w'), indent=1)
    print(LANG, 'total', TOTAL, [(s, round(a, 2)) for s, a, b in scenes])


if __name__ == '__main__':
    main()
