"""Build the HyperFrames project for Prince Sado EP 2 in one language.
Usage: python3 build.py en|es   -> /home/claude/hf/proj_<lang>/ (index.html, compositions/, assets/)"""
import html, json, os, re, shutil, subprocess, sys
import numpy as np
import soundfile as sf
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import audio
from ep_sado2 import EN, ES

LANG = sys.argv[1]
EP = EN if LANG == 'en' else ES
W, H = 1080, 1920
HERE = os.path.dirname(os.path.abspath(__file__))
PROJ = f'/home/claude/hf/proj_{LANG}'
YELLOW, RED, GOLD, INK = '#ffd400', '#b3261e', '#c9a227', '#07080b'
HOLD = dict(lock=0.35, count=1.3, dead=0.6, name=0.7, tease=0.35)
END_DUR = 2.8

man = json.load(open(os.path.join(HERE, f'out_{LANG}', 'voice.json')))
LEAD, TAIL, MINL = man['lead'], man['tail'], man['min_line']


def speech_segments(path, sr_gap=0.12):
    """Speech parts of one narration clip: [(start, end)] in seconds, split at gaps >= sr_gap."""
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


# ---- timing: one slot per line, plus visual holds -------------------------------------------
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
    """Caption words (with highlight flags) timed over the speech parts of the line."""
    toks, hi = [], False
    for raw in re.findall(r'\[|\]|[^\s\[\]]+', ln['cap']):
        if raw == '[':
            hi = True; continue
        if raw == ']':
            hi = False; continue
        toks.append([raw, hi])
    # glue tokens that were split by a bracket inside a word (e.g. "[Eight]." -> "Eight" + ".")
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

    def at(x):  # x in speech-only seconds -> real time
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


WEAK_EN = {'the', 'a', 'an', 'of', 'to', 'and', 'with', 'his', 'is', 'are', 'him', 'her', 'own', 'for', 'in', 'on', 'at', 'this', 'was', 'he', 'it'}
WEAK_ES = {'el', 'la', 'los', 'las', 'de', 'del', 'a', 'al', 'y', 'con', 'su', 'en', 'que', 'un', 'una', 'lo', 'le', 'se', 'es', 'por', 'para', 'él', 'mismo'}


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
            full = len(cur) >= 5 or text_len > 26
            weak_end = w['text'].lower().strip('«»"') in weak
            if last or stop or (full and not (weak_end and len(cur) < 7)):
                groups.append(cur); cur = []
    # each group shows from its first word until the next group (or line end)
    out = []
    for gi, g in enumerate(groups):
        s = max(0.0, g[0]['start'] - 0.06)
        nxt = groups[gi + 1][0]['start'] - 0.06 if gi + 1 < len(groups) else SPEECH_END
        line_end = next(l['end'] for l in lines if l['start'] <= g[0]['start'] < l['end'])
        e = min(nxt, max(g[-1]['end'] + 0.35, s + 0.6), line_end - 0.05)
        out.append(dict(words=g, start=s, end=max(e, s + 0.3)))
    return out


# ---- audio: narration + effects, normalised to -14 LUFS --------------------------------------
def scene_span(names):
    ls = [l for l in lines if l['scene'] in names]
    return ls[0]['start'], ls[-1]['end']


def L(scene):
    return next(l for l in lines if l['scene'] == scene)


EV = {}  # named event times shared by sound and picture


def plan_events():
    o, r, p = L('order'), L('recap'), L('plea')
    en, lk, nl = L('enter'), L('lock'), L('nail')
    ht, ct, dd = L('heat'), L('count'), L('dead')
    nm, fu, ts = L('name'), L('funeral'), L('tease')
    EV['hook_slam'] = o['segs'][-1][0] - 0.05            # the highlighted order lands
    EV['tag1'] = r['v0'] + 0.5
    EV['tag2'] = r['v0'] + 1.3
    EV['enter_down'] = en['v0'] + 0.2
    EV['lid_shut'] = lk['segs'][0][0] + 0.55
    EV['lock_snap'] = lk['segs'][-1][0] + 0.25
    nails = [nl['segs'][0][0] + 0.35, nl['segs'][0][0] + 0.75, nl['segs'][0][0] + 1.15]
    EV['nails'] = nails
    EV['rope'] = nails[-1] + 0.35
    # day flips: "One day. Two. Five. Eight." -> one speech part per word if the voice paused
    segs = ct['segs']
    if len(segs) >= 4:
        marks = [segs[0][0], segs[1][0], segs[2][0], segs[3][0]]
    else:
        d = ct['v1'] - ct['v0']
        marks = [ct['v0'] + d * k for k in (0.0, 0.35, 0.6, 0.85)]
    EV['day_marks'] = marks  # days 1, 2, 5, 8
    EV['dead_hit'] = dd['v0'] + 0.15
    EV['ink_done'] = nm['v0'] + 1.0
    EV['year_flash'] = ts['v0'] + 0.2


def build_audio():
    sr = audio.SR
    events = []
    scene_starts = [s['start'] for s in SCENES[1:]]
    for s in scene_starts:
        events.append((s, 'whoosh'))
    events += [(EV['hook_slam'], 'impact'), (EV['tag1'], 'clack'), (EV['tag2'], 'clack'),
               (EV['enter_down'] - 0.2, 'crackle', 1.0), (EV['lid_shut'], 'impact'), (EV['lock_snap'], 'clack'),
               (EV['rope'], 'crackle', 0.8), (EV['dead_hit'], 'impact'), (EV['ink_done'], 'flash'),
               (EV['year_flash'], 'flash'), (TOTAL - END_DUR, 'thump')]
    events += [(x, 'hit') for x in EV['nails']]
    events += [(x, 'tick') for x in EV['day_marks']]
    # heartbeat under the eight days and the death
    hb0, hb1 = L('heat')['start'], L('dead')['end']
    x = hb0 + 0.3
    while x < hb1:
        events += [(x, 'thump'), (x + 0.22, 'thump')]
        x += 1.05
    tz = L('tease')
    events.append((tz['start'] - 0.1, 'riser', 1.0))
    fx = audio.synth(TOTAL, events, 7, 55.0) * 0.55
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
    os.makedirs(os.path.join(PROJ, 'assets'), exist_ok=True)
    raw = '/tmp/mix_raw_%s.wav' % LANG
    audio.write_wav(raw, mix / max(1.0, np.abs(mix).max() / 0.95))
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', raw, '-af', 'loudnorm=I=-14:TP=-1.5:LRA=11',
                    '-ar', '48000', '-ac', '2', os.path.join(PROJ, 'assets', 'mix.wav')], check=True)


# ---- drawing helpers --------------------------------------------------------------------------
def esc(s):
    return html.escape(s, quote=True)


KING = '''<svg viewBox="0 0 400 720" class="{cls}" id="{id}"><g fill="{fill}">
 <path d="M150 70 Q200 20 250 70 L252 108 L148 108 Z"/>
 <rect x="128" y="62" width="26" height="40" rx="8" transform="rotate(-18 141 82)"/>
 <rect x="246" y="62" width="26" height="40" rx="8" transform="rotate(18 259 82)"/>
 <ellipse cx="200" cy="140" rx="44" ry="50"/>
 <path d="M150 190 L250 190 L330 420 L360 700 L40 700 L70 420 Z"/>
 <path d="M150 200 L60 330 L40 470 L100 480 L120 360 L165 270 Z"/>
</g><g fill="{fill}" id="{id}-arm"><path d="M240 205 L380 250 L388 278 L245 262 Z"/></g></svg>'''

PRINCE = '''<svg viewBox="0 0 400 720" class="{cls}" id="{id}"><g fill="{fill}">
 <path d="M160 92 Q200 52 240 92 L242 120 L158 120 Z"/>
 <ellipse cx="200" cy="150" rx="40" ry="46"/>
 <path d="M155 195 L245 195 L300 410 L320 700 L80 700 L100 410 Z"/>
 <path d="M160 205 L110 360 L120 470 L170 470 L172 360 L190 260 Z"/>
 <path d="M240 205 L290 360 L280 470 L230 470 L228 360 L210 260 Z"/>
</g></svg>'''

KNEEL = '''<svg viewBox="0 0 520 420" class="{cls}" id="{id}"><g fill="{fill}">
 <path d="M300 70 Q338 36 376 70 L378 96 L298 96 Z"/>
 <ellipse cx="338" cy="122" rx="36" ry="40" transform="rotate(18 338 122)"/>
 <path d="M300 150 Q230 150 170 240 Q120 320 60 400 L470 400 Q440 300 380 190 Z"/>
 <path d="M320 180 L410 300 L455 330 L440 352 L380 320 L300 230 Z"/>
</g></svg>'''

CHEST = '''<svg viewBox="0 0 600 520" class="{cls}" id="{id}">
 <defs><linearGradient id="{id}-wood" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#7a4a22"/><stop offset="1" stop-color="#3b2210"/></linearGradient></defs>
 <g id="{id}-body">
  <rect x="40" y="130" width="520" height="330" rx="6" fill="url(#{id}-wood)" stroke="#1d1008" stroke-width="6"/>
  <g stroke="#2a170a" stroke-width="4" opacity=".8"><line x1="40" y1="240" x2="560" y2="240"/><line x1="40" y1="350" x2="560" y2="350"/>
   <line x1="170" y1="130" x2="170" y2="460"/><line x1="300" y1="130" x2="300" y2="460"/><line x1="430" y1="130" x2="430" y2="460"/></g>
  <g fill="#b08a3a"><rect x="40" y="130" width="40" height="40"/><rect x="520" y="130" width="40" height="40"/>
   <rect x="40" y="420" width="40" height="40"/><rect x="520" y="420" width="40" height="40"/></g>
  <rect x="60" y="460" width="40" height="50" fill="#2a170a"/><rect x="500" y="460" width="40" height="50" fill="#2a170a"/>
 </g>
 <g id="{id}-lid"><rect x="30" y="104" width="540" height="34" rx="5" fill="#5a3418" stroke="#1d1008" stroke-width="6"/></g>
 <g id="{id}-lock"><path d="M282 118 v-26 a18 18 0 0 1 36 0 v26" fill="none" stroke="#c9b27a" stroke-width="9"/>
  <rect x="270" y="116" width="60" height="50" rx="6" fill="#b08a3a" stroke="#4a3510" stroke-width="4"/><circle cx="300" cy="140" r="6" fill="#2a1c06"/></g>
 <g id="{id}-nails" fill="#d8d2c4"><circle cx="110" cy="121" r="9"/><circle cx="300" cy="185" r="0"/><circle cx="490" cy="121" r="9"/><circle cx="200" cy="121" r="9"/></g>
 <g id="{id}-rope" fill="none" stroke="#c8a86a" stroke-width="16" stroke-linecap="round">
  <path id="{id}-rope1" d="M150 96 L150 470" stroke-dasharray="380" stroke-dashoffset="380"/>
  <path id="{id}-rope2" d="M450 96 L450 470" stroke-dasharray="380" stroke-dashoffset="380"/>
 </g>
</svg>'''

ROOF = '''<svg viewBox="0 0 1080 520" class="{cls}" data-layout-ignore><g fill="{fill}">
 <path d="M0 300 Q120 250 260 230 L820 230 Q960 250 1080 300 L1080 340 L0 340 Z"/>
 <rect x="150" y="340" width="34" height="200"/><rect x="420" y="340" width="34" height="200"/>
 <rect x="626" y="340" width="34" height="200"/><rect x="896" y="340" width="34" height="200"/>
 <path d="M220 228 Q540 150 860 228 Z"/></g></svg>'''


def person_row(n, fill, x0, step, y, scale, cls):
    out = []
    for k in range(n):
        x = x0 + k * step
        out.append(f'<g transform="translate({x} {y}) scale({scale})"><ellipse cx="0" cy="-150" rx="22" ry="26" fill="{fill}"/>'
                   f'<path d="M-30 -122 L30 -122 L48 0 L-48 0 Z" fill="{fill}"/></g>')
    return f'<svg viewBox="0 0 1080 400" class="{cls}">' + ''.join(out) + '</svg>'


def tag(id_, name, role, x, y):
    role_html = f'<span class="tg-role">{esc(role)}</span>' if role else ''
    return (f'<div class="tag" id="{id_}" style="left:{x}px;top:{y}px"><span class="tg-name">{esc(name)}</span>{role_html}</div>')


TAG_CSS = '''
.tag{position:absolute;transform-origin:50% 100%;background:#ffd400;color:#111;border-radius:28px;padding:10px 26px 12px;
 text-align:center;box-shadow:0 8px 24px rgba(0,0,0,.55);white-space:nowrap}
.tg-name{display:block;font:900 40px/1.05 Inter,sans-serif;letter-spacing:.01em}
.tg-role{display:block;font:700 30px/1.2 Inter,sans-serif;margin-top:2px}
'''


def fix_ir(js):
    """Every fromTo on a target except its earliest-positioned one gets immediateRender:false."""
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


def scene_file(sid, css, body, js, bg):
    js = fix_ir(js)
    return f'''<template>
<style>
#root{{position:absolute;inset:0;overflow:hidden;background:{bg}}}
{TAG_CSS}
{css}
</style>
<div id="root" data-composition-id="{sid}" data-width="{W}" data-height="{H}">
{body}
</div>
<script>
const tl = gsap.timeline({{ paused: true }});
{js}
window.__timelines["{sid}"] = tl;
</script>
</template>
'''


def blur_in(sel, t, dur=0.18):
    return f'tl.fromTo("{sel}",{{opacity:0,filter:"blur(8px)"}},{{opacity:1,filter:"blur(0px)",duration:{dur},ease:"power4.out"}},{t:.3f});\n'


def pop_tag(sel, t):
    return (f'tl.fromTo("{sel}",{{opacity:0,scale:.6,y:30}},{{opacity:1,scale:1,y:0,duration:.45,ease:"back.out(1.6)"}},{t:.3f});\n')


# ---- scenes ---------------------------------------------------------------------------------
def throne(s0, s1):
    o, r = L('order'), L('recap')
    lo = lambda x: x - s0
    hook = o['cap']
    m = re.match(r'(.*?)\[(.*?)\](.*)', hook)
    pre, hi, post = m.group(1).strip(), m.group(2), m.group(3)
    kt, pt = EP['tags']['king'], EP['tags']['prince']
    body = f'''
<div class="th-sky"></div><div class="th-glow" id="th-glow"></div>
{ROOF.format(cls="th-roof", fill="#050608")}
<div class="th-floor"></div>
<div class="th-cam" id="th-cam">
 <div class="th-king">{KING.format(cls="th-king-svg", id="th-king", fill="#050608")}</div>
 <div class="th-prince">{KNEEL.format(cls="th-prince-svg", id="th-prince", fill="#050608")}</div>
 <div class="th-chest">{CHEST.format(cls="th-chest-svg", id="th-chest")}</div>
</div>
<div class="th-hook" id="th-hook"><div class="th-pre" id="th-pre">{esc(pre)}</div>
 <div class="th-hi" id="th-hi">{esc(hi)}{esc(post)}</div></div>
{tag("th-tag-k", kt[0], kt[1], 100, 380)}
{tag("th-tag-p", pt[0], pt[1], 600, 740)}
'''
    css = '''
.th-sky{position:absolute;inset:0;background:linear-gradient(#1a0f0c 0%,#4a1d12 45%,#8a3a1a 70%,#2a120b 100%)}
.th-glow{position:absolute;left:140px;top:420px;width:800px;height:800px;border-radius:50%;background:radial-gradient(circle,rgba(255,170,80,.55),rgba(255,120,40,0) 70%)}
.th-roof{position:absolute;left:0;top:300px;width:1080px}
.th-floor{position:absolute;left:0;top:1080px;width:1080px;height:840px;background:linear-gradient(#2a120b,#090404)}
.th-cam{position:absolute;inset:0}
.th-king{position:absolute;left:90px;top:520px;width:330px}
.th-king-svg,.th-prince-svg,.th-chest-svg{width:100%;height:auto;display:block}
.th-prince{position:absolute;left:560px;top:860px;width:400px}
.th-chest{position:absolute;left:360px;top:760px;width:300px}
.th-hook{position:absolute;left:120px;right:192px;top:420px;text-align:center}
.th-pre{font:800 50px/1.15 Inter,sans-serif;color:#fff;text-shadow:0 4px 18px #000}
.th-hi{font:400 118px/1.0 Oswald,sans-serif;color:#ffd400;text-transform:uppercase;margin-top:18px;text-shadow:0 6px 24px #000}
'''
    js = blur_in('#th-pre', 0.0, 0.2)
    js += (f'tl.fromTo("#th-hi",{{opacity:0,scale:1.35,filter:"blur(10px)"}},{{opacity:1,scale:1,filter:"blur(0px)",duration:.28,ease:"expo.out"}},{lo(EV["hook_slam"]):.3f});\n')
    js += f'tl.fromTo("#th-cam",{{scale:1.0}},{{scale:1.08,duration:{lo(o["end"]):.3f},ease:"none"}},0);\n'
    js += f'tl.fromTo("#th-king-arm",{{rotation:-25,svgOrigin:"245 230"}},{{rotation:0,duration:.5,ease:"power3.out"}},{lo(EV["hook_slam"]) - 0.2:.3f});\n'
    js += f'tl.fromTo("#th-glow",{{opacity:.6}},{{opacity:1,duration:.4,ease:"power2.out"}},{lo(EV["hook_slam"]):.3f});\n'
    js += f'tl.to("#th-hook",{{opacity:0,filter:"blur(8px)",duration:.2,ease:"power3.in"}},{lo(r["start"]) - 0.05:.3f});\n'
    js += f'tl.to("#th-cam",{{scale:1.0,y:-60,duration:.6,ease:"power2.inOut"}},{lo(r["start"]):.3f});\n'
    js += pop_tag('#th-tag-k', lo(EV['tag1']))
    js += pop_tag('#th-tag-p', lo(EV['tag2']))
    return css, body, js, '#120806'


def plea(s0, s1):
    p = L('plea')
    lo = lambda x: x - s0
    q = re.search(r'\[(.*?)\]', p['cap']).group(1).strip('«»')
    note = 'as the story goes' if LANG == 'en' else 'según se cuenta'
    body = f'''
<div class="pl-bg"></div><div class="pl-beam" id="pl-beam"></div>
<div class="pl-man" id="pl-man">{KNEEL.format(cls="pl-svg", id="pl-kneel", fill="#030305")}</div>
<div class="pl-quote" id="pl-quote">“{esc(q)}”</div><div class="pl-note" id="pl-note">{esc(note)}</div>
'''
    css = '''
.pl-bg{position:absolute;inset:0;background:radial-gradient(ellipse at 50% 40%,#3a1a10 0%,#120806 60%,#050303 100%)}
.pl-beam{position:absolute;left:300px;top:0;width:480px;height:1920px;background:linear-gradient(rgba(255,200,120,.28),rgba(255,200,120,0) 75%);transform-origin:50% 0}
.pl-man{position:absolute;left:250px;top:640px;width:520px}
.pl-svg{width:100%;height:auto;display:block}
.pl-quote{position:absolute;left:120px;right:192px;top:330px;text-align:center;font:italic 700 92px/1.05 "EB Garamond",serif;color:#fff2d0;text-shadow:0 6px 30px #000}
.pl-note{position:absolute;left:120px;right:192px;top:580px;text-align:center;font:700 34px/1 Inter,sans-serif;color:#ffd400;letter-spacing:.04em}
'''
    t0 = p['segs'][-1][0] if len(p['segs']) > 1 else p['v0'] + 1.2
    js = f'tl.fromTo("#pl-man",{{scale:1.06,y:20}},{{scale:1,y:0,duration:{lo(s1):.3f},ease:"power2.out"}},0);\n'
    js += f'tl.fromTo("#pl-beam",{{opacity:.3,scaleX:.7}},{{opacity:1,scaleX:1,duration:1.2,ease:"power2.inOut"}},0);\n'
    js += blur_in('#pl-note', lo(p['v0']) + 0.2)
    js += (f'tl.fromTo("#pl-quote",{{opacity:0,filter:"blur(10px)",scale:.96}},{{opacity:1,filter:"blur(0px)",scale:1,duration:.3,ease:"expo.out"}},{lo(t0):.3f});\n')
    return css, body, js, '#050303'


def chest(s0, s1):
    en, lk, nl = L('enter'), L('lock'), L('nail')
    lo = lambda x: x - s0
    body = f'''
<div class="ch-bg"></div><div class="ch-shadow" id="ch-shadow">{KING.format(cls="ch-king-svg", id="ch-king", fill="#000")}</div>
<div class="ch-cam" id="ch-cam">
 <div class="ch-in" id="ch-in"><div class="ch-prince" id="ch-prince">{PRINCE.format(cls="ch-p-svg", id="ch-p", fill="#050608")}</div></div>
 <div class="ch-box">{CHEST.format(cls="ch-svg", id="ch-c")}</div>
 <div class="ch-flash" id="ch-flash"></div>
</div>
'''
    css = '''
.ch-bg{position:absolute;inset:0;background:radial-gradient(ellipse at 50% 55%,#5a2a14 0%,#24100a 55%,#0a0504 100%)}
.ch-shadow{position:absolute;left:-60px;top:260px;width:520px;opacity:.55;filter:blur(3px)}
.ch-king-svg{width:100%;height:auto}
.ch-cam{position:absolute;inset:0}
.ch-in{position:absolute;left:240px;top:64px;width:600px;height:640px;overflow:hidden}
.ch-prince{position:absolute;left:170px;top:40px;width:260px}
.ch-p-svg{width:100%;height:auto;display:block}
.ch-box{position:absolute;left:240px;top:600px;width:600px}
.ch-svg{width:100%;height:auto;display:block;overflow:visible}
.ch-flash{position:absolute;left:340px;top:560px;width:400px;height:400px;border-radius:50%;background:radial-gradient(circle,rgba(255,255,230,.9),rgba(255,230,160,0) 60%);opacity:0}
'''
    lid_open = lo(en['start'])
    js = f'tl.fromTo("#ch-c-lid",{{rotation:-105,svgOrigin:"30 121"}},{{rotation:-105,svgOrigin:"30 121",duration:.01}},0);\n'
    js += f'tl.fromTo("#ch-c-lock",{{opacity:0}},{{opacity:0,duration:.01}},0);\n'
    js += f'tl.fromTo("#ch-c-nails",{{opacity:0}},{{opacity:0,duration:.01}},0);\n'
    js += (f'tl.fromTo("#ch-prince",{{y:0}},{{y:560,duration:1.3,ease:"power2.in"}},{lo(EV["enter_down"]):.3f});\n')
    js += f'tl.fromTo("#ch-cam",{{scale:1}},{{scale:1.12,y:-90,duration:{lo(lk["start"]):.3f},ease:"power1.inOut"}},0);\n'
    js += (f'tl.to("#ch-c-lid",{{rotation:0,svgOrigin:"30 121",duration:.42,ease:"power3.in"}},{lo(EV["lid_shut"]) - 0.42:.3f});\n')
    js += f'tl.fromTo("#ch-cam",{{x:0}},{{x:14,duration:.05,yoyo:true,repeat:5,ease:"none"}},{lo(EV["lid_shut"]):.3f});\n'
    js += (f'tl.fromTo("#ch-c-lock",{{opacity:0,y:-120}},{{opacity:1,y:0,duration:.25,ease:"power4.in"}},{lo(EV["lock_snap"]) - 0.25:.3f});\n')
    js += f'tl.fromTo("#ch-shadow",{{x:0}},{{x:60,duration:{lo(s1):.3f},ease:"none"}},0);\n'
    for k, tn in enumerate(EV['nails']):
        js += f'tl.fromTo("#ch-c-nails",{{opacity:{0 if k == 0 else 1}}},{{opacity:1,duration:.02}},{lo(tn) - 0.02:.3f});\n'
        js += f'tl.fromTo("#ch-flash",{{opacity:0,scale:.4}},{{opacity:1,scale:1.1,duration:.06,ease:"power4.out"}},{lo(tn):.3f});\n'
        js += f'tl.to("#ch-flash",{{opacity:0,duration:.18,ease:"power2.in"}},{lo(tn) + 0.07:.3f});\n'
        js += f'tl.fromTo("#ch-cam",{{y:-90}},{{y:-78,duration:.05,yoyo:true,repeat:1,ease:"none"}},{lo(tn):.3f});\n'
    js += f'tl.to("#ch-c-rope1",{{strokeDashoffset:0,duration:.6,ease:"power2.out"}},{lo(EV["rope"]):.3f});\n'
    js += f'tl.to("#ch-c-rope2",{{strokeDashoffset:0,duration:.6,ease:"power2.out"}},{lo(EV["rope"]) + 0.15:.3f});\n'
    return css, body, js, '#0a0504'


def days(s0, s1):
    ht, ct = L('heat'), L('count')
    lo = lambda x: x - s0
    word = EP['days']
    body = f'''
<div class="dy-sky" id="dy-sky"></div><div class="dy-sun" id="dy-sun"></div>
<div class="dy-ground"></div>
<div class="dy-wave" id="dy-wave"><svg viewBox="0 0 1080 600" width="1080" height="600"><g fill="none" stroke="rgba(255,230,180,.35)" stroke-width="6">
 <path d="M100 500 Q160 440 100 380 Q40 320 100 260"/><path d="M540 520 Q600 460 540 400 Q480 340 540 280"/><path d="M960 500 Q1020 440 960 380 Q900 320 960 260"/></g></svg></div>
<div class="dy-chest">{CHEST.format(cls="dy-svg", id="dy-c")}</div>
<div class="dy-count" id="dy-count"><span class="dy-word">{esc(word)}</span> <span class="dy-nums">{''.join(f'<b id="dy-n{k}" class="dy-n">{k}</b>' for k in range(1, 9))}</span></div>
'''
    css = '''
.dy-sky{position:absolute;inset:0;background:#e98a2c}
.dy-sun{position:absolute;left:440px;top:380px;width:200px;height:200px;border-radius:50%;background:radial-gradient(circle,#fff6c8,#ffd36a 50%,rgba(255,180,60,0) 70%)}
.dy-ground{position:absolute;left:0;top:1060px;width:1080px;height:860px;background:linear-gradient(#a0582a,#3a1a0a)}
.dy-wave{position:absolute;left:0;top:640px;width:1080px;height:600px}
.dy-chest{position:absolute;left:340px;top:800px;width:400px}
.dy-svg{width:100%;height:auto;display:block}
.dy-count{position:absolute;left:120px;right:192px;top:330px;text-align:center;font:400 150px/1 Oswald,sans-serif;color:#fff;text-shadow:0 8px 30px rgba(0,0,0,.6)}
.dy-word{font-size:90px;color:#ffd400}
.dy-nums{position:relative;display:inline-block;width:110px;height:150px;vertical-align:bottom}
.dy-n{position:absolute;left:0;top:0;width:110px;text-align:center;font-weight:400;opacity:0}
'''
    js = 'tl.fromTo("#dy-c-lock",{opacity:1},{opacity:1,duration:.01},0);\n'
    js += 'tl.fromTo("#dy-c-rope1",{strokeDashoffset:0},{strokeDashoffset:0,duration:.01},0);\n'
    js += 'tl.fromTo("#dy-c-rope2",{strokeDashoffset:0},{strokeDashoffset:0,duration:.01},0);\n'
    js += 'tl.fromTo("#dy-c-nails",{opacity:1},{opacity:1,duration:.01},0);\n'
    js += 'tl.fromTo("#dy-count",{opacity:0},{opacity:0,duration:.01},0);\n'
    for k in range(6):
        js += f'tl.fromTo("#dy-wave",{{y:0,opacity:.9}},{{y:-60,opacity:.2,duration:.55,ease:"none"}},{k * 0.55:.2f});\n'
    # day / night flicker: from the count start, eight quick cycles
    marks = EV['day_marks']
    c0 = lo(marks[0]) - 0.15
    span = lo(ct['end']) - c0 - 0.6
    step = span / 8
    for d in range(8):
        tt = c0 + d * step
        js += f'tl.fromTo("#dy-sky",{{backgroundColor:"#e98a2c"}},{{backgroundColor:"#120a18",duration:{step * 0.49:.3f},ease:"power2.inOut"}},{tt:.3f});\n'
        js += f'tl.to("#dy-sky",{{backgroundColor:"#e98a2c",duration:{step * 0.49:.3f},ease:"power2.inOut"}},{tt + step * 0.5:.3f});\n'
        js += f'tl.fromTo("#dy-sun",{{x:-420,y:120}},{{x:420,y:120,duration:{step:.3f},ease:"none"}},{tt:.3f});\n'
    js += f'tl.fromTo("#dy-count",{{opacity:0,scale:1.3}},{{opacity:1,scale:1,duration:.25,ease:"expo.out"}},{lo(marks[0]):.3f});\n'
    # numbers: 1 at "one", 2 at "two", 3-4 flick then 5 at "five", 6-7 flick then 8 at "eight"
    seq = [(lo(marks[0]), 1), (lo(marks[1]), 2), (lo(marks[2]) - 0.24, 3), (lo(marks[2]) - 0.12, 4), (lo(marks[2]), 5),
           (lo(marks[3]) - 0.24, 6), (lo(marks[3]) - 0.12, 7), (lo(marks[3]), 8)]
    prev = None
    for tt, n in seq:
        if prev:
            js += f'tl.set("#dy-n{prev}",{{opacity:0}},{tt:.3f});\n'
        js += f'tl.set("#dy-n{n}",{{opacity:1}},{tt:.3f});\n'
        js += f'tl.fromTo("#dy-n{n}",{{scale:1.25}},{{scale:1,duration:.12,ease:"power2.out"}},{tt:.3f});\n'
        prev = n
    js += f'tl.to("#dy-n8",{{color:"#ff3b2f",duration:.2}},{lo(marks[3]):.3f});\n'
    return css, body, js, '#e98a2c'


def dead(s0, s1):
    dd = L('dead')
    lo = lambda x: x - s0
    body = f'''
<div class="dd-bg"></div><div class="dd-glow" id="dd-glow"></div>
<div class="dd-chest">{CHEST.format(cls="dd-svg", id="dd-c")}</div>
<div class="dd-flame" id="dd-flame"></div><div class="dd-candle"></div>
<div class="dd-text" id="dd-text">{esc(EP['dead'])}</div>
'''
    css = '''
.dd-bg{position:absolute;inset:0;background:#030203}
.dd-glow{position:absolute;left:190px;top:560px;width:700px;height:700px;border-radius:50%;background:radial-gradient(circle,rgba(255,150,60,.35),rgba(0,0,0,0) 65%)}
.dd-chest{position:absolute;left:290px;top:720px;width:500px;filter:brightness(.45)}
.dd-svg{width:100%;height:auto;display:block}
.dd-candle{position:absolute;left:820px;top:900px;width:26px;height:120px;background:#d8cfb8;border-radius:4px}
.dd-flame{position:absolute;left:818px;top:850px;width:30px;height:52px;border-radius:50% 50% 45% 45%;background:radial-gradient(circle at 50% 70%,#fff3b0,#ff9a2a 60%,rgba(255,120,0,0) 75%);transform-origin:50% 100%}
.dd-text{position:absolute;left:120px;right:192px;top:360px;text-align:center;font:400 128px/1.0 Oswald,sans-serif;color:#e8e0d0;letter-spacing:.02em;text-shadow:0 0 40px rgba(180,30,20,.7)}
'''
    js = 'tl.fromTo("#dd-c-lock",{opacity:1},{opacity:1,duration:.01},0);\n'
    js += 'tl.fromTo("#dd-c-rope1",{strokeDashoffset:0},{strokeDashoffset:0,duration:.01},0);\n'
    js += 'tl.fromTo("#dd-c-rope2",{strokeDashoffset:0},{strokeDashoffset:0,duration:.01},0);\n'
    js += 'tl.fromTo("#dd-c-nails",{opacity:1},{opacity:1,duration:.01},0);\n'
    dur = lo(s1)
    k, tt = 0, 0.0
    while tt < dur - 0.8:
        js += f'tl.fromTo("#dd-flame",{{scaleY:1,scaleX:1}},{{scaleY:{1.15 if k % 2 else 0.9},scaleX:{0.92 if k % 2 else 1.05},duration:.18,ease:"sine.inOut"}},{tt:.2f});\n'
        k += 1; tt += 0.18
    js += (f'tl.fromTo("#dd-text",{{opacity:0,scale:1.25,filter:"blur(10px)"}},{{opacity:1,scale:1,filter:"blur(0px)",duration:.45,ease:"expo.out"}},{lo(EV["dead_hit"]):.3f});\n')
    js += f'tl.to("#dd-flame",{{opacity:0,scaleY:.2,duration:.3,ease:"power3.in"}},{dur - 0.55:.3f});\n'
    js += f'tl.to("#dd-glow",{{opacity:0,duration:.4,ease:"power2.in"}},{dur - 0.5:.3f});\n'
    return css, body, js, '#030203'


def name(s0, s1):
    nm, fu = L('name'), L('funeral')
    lo = lambda x: x - s0
    m1, m2 = EP['meaning']
    mourners = person_row(9, '#efe9dc', 80, 115, 330, 1.0, 'nm-row')
    body = f'''
<div class="nm-bg"></div>
<div class="nm-hanja" id="nm-hanja"><span>思</span><span>悼</span></div>
<div class="nm-seal" id="nm-seal">SADO</div>
<div class="nm-mean" id="nm-mean"><div>{esc(m1)}</div><div>{esc(m2)}</div></div>
<div class="nm-proc" id="nm-proc">{mourners}</div>
'''
    css = '''
@font-face{font-family:"HanjaSado";src:url("assets/fonts/hanja-sado.otf") format("opentype")}
.nm-bg{position:absolute;inset:0;background:radial-gradient(ellipse at 50% 35%,#2b2016 0%,#120d09 65%,#050403 100%)}
.nm-hanja{position:absolute;left:120px;right:192px;top:350px;text-align:center;font:400 250px/1 "HanjaSado",serif;color:#f3ead6;display:flex;justify-content:center;gap:30px;clip-path:inset(0 0 100% 0)}
.nm-seal{position:absolute;left:700px;top:560px;width:150px;height:150px;border:6px solid #c0392b;color:#c0392b;font:400 40px/138px Oswald,sans-serif;text-align:center;transform:rotate(-6deg);opacity:0}
.nm-mean{position:absolute;left:120px;right:192px;top:660px;text-align:center;font:800 52px/1.35 Inter,sans-serif;color:#ffd400}
.nm-proc{position:absolute;left:0;top:780px;width:1080px}
.nm-row{width:1080px;height:400px}
'''
    js = f'tl.fromTo("#nm-hanja",{{clipPath:"inset(0% 0% 100% 0%)"}},{{clipPath:"inset(0% 0% 0% 0%)",duration:.9,ease:"power2.inOut"}},{lo(nm["v0"]):.3f});\n'
    js += f'tl.fromTo("#nm-seal",{{opacity:0,scale:1.6}},{{opacity:1,scale:1,duration:.22,ease:"power4.in"}},{lo(EV["ink_done"]):.3f});\n'
    js += f'tl.fromTo("#nm-mean",{{opacity:0}},{{opacity:0,duration:.01}},0);\n'
    js += blur_in('#nm-mean', lo(EV['ink_done']) + 0.35, 0.2)
    js += f'tl.fromTo("#nm-proc",{{x:1100,opacity:1}},{{x:-260,duration:{max(2.0, lo(s1) - lo(fu["start"]) + 0.4):.3f},ease:"none"}},{lo(fu["start"]) - 0.4:.3f});\n'
    js += f'tl.to("#nm-mean",{{opacity:0,duration:.2}},{lo(fu["start"]) - 0.2:.3f});\n'
    js += f'tl.to("#nm-hanja",{{y:-40,scale:.8,duration:.6,ease:"power2.inOut"}},{lo(fu["start"]) - 0.3:.3f});\n'
    return css, body, js, '#050403'


def tease(s0, s1):
    ts = L('tease')
    lo = lambda x: x - s0
    crowd = person_row(10, '#2a1606', 40, 112, 380, 1.15, 'tz-row')
    body = f'''
<div class="tz-bg"></div><div class="tz-rays" id="tz-rays"></div>
<div class="tz-year" id="tz-year">{EP['year']}</div>
<div class="tz-crowd" id="tz-crowd">{crowd}</div>
<div class="tz-lanterns" id="tz-lan"><i></i><i></i><i></i><i></i><i></i></div>
'''
    css = '''
.tz-bg{position:absolute;inset:0;background:radial-gradient(ellipse at 50% 40%,#ffe6a0 0%,#e0a040 40%,#7a3a10 100%)}
.tz-rays{position:absolute;left:-460px;top:-300px;width:2000px;height:2000px;background:repeating-conic-gradient(from 0deg at 50% 50%,rgba(255,255,255,.16) 0deg 8deg,rgba(255,255,255,0) 8deg 20deg);transform-origin:50% 50%}
.tz-year{position:absolute;left:120px;right:192px;top:360px;text-align:center;font:400 260px/1 Oswald,sans-serif;color:#3a1a06;letter-spacing:.02em}
.tz-crowd{position:absolute;left:0;top:640px;width:1080px}
.tz-row{width:1080px;height:400px}
.tz-lanterns{position:absolute;left:0;right:0;top:120px;height:10px}
.tz-lanterns i{position:absolute;top:0;width:60px;height:80px;border-radius:40%;background:radial-gradient(circle,#fff1b0,#ff7a2a 70%);box-shadow:0 0 40px #ffb040}
.tz-lanterns i:nth-child(1){left:90px}.tz-lanterns i:nth-child(2){left:290px;top:60px}.tz-lanterns i:nth-child(3){left:510px;top:-20px}
.tz-lanterns i:nth-child(4){left:720px;top:50px}.tz-lanterns i:nth-child(5){left:920px}
'''
    d = lo(s1)
    js = f'tl.fromTo("#tz-rays",{{rotation:0}},{{rotation:24,duration:{d:.3f},ease:"none"}},0);\n'
    js += f'tl.fromTo("#tz-year",{{opacity:0,scale:1.5,filter:"blur(12px)"}},{{opacity:1,scale:1,filter:"blur(0px)",duration:.35,ease:"expo.out"}},{lo(EV["year_flash"]):.3f});\n'
    js += f'tl.fromTo("#tz-crowd",{{y:120}},{{y:0,duration:.7,ease:"expo.out"}},{lo(EV["year_flash"]) + 0.2:.3f});\n'
    js += f'tl.fromTo("#tz-lan",{{y:-200,opacity:0}},{{y:0,opacity:1,duration:.8,ease:"power3.out"}},0.1);\n'
    return css, body, js, '#e0a040'


def endcard(s0, s1):
    a, b, c = EP['next']
    body = f'''
<div class="ec-bg"></div>
<div class="ec-wrap"><div class="ec-a" id="ec-a">{esc(a)}</div><div class="ec-b" id="ec-b">{esc(b)}</div><div class="ec-c" id="ec-c">{esc(c)}</div></div>
'''
    css = '''
.ec-bg{position:absolute;inset:0;background:#0b0c10}
.ec-wrap{position:absolute;left:120px;right:192px;top:560px;text-align:center}
.ec-a{font:800 44px/1 Inter,sans-serif;color:#fff;letter-spacing:.12em}
.ec-b{font:400 220px/1 Oswald,sans-serif;color:#ffd400;margin-top:20px}
.ec-c{font:800 68px/1.1 Inter,sans-serif;color:#fff;margin-top:14px}
'''
    js = blur_in('#ec-a', 0.1) + blur_in('#ec-b', 0.25, 0.22) + blur_in('#ec-c', 0.45, 0.22)
    return css, body, js, '#0b0c10'


def captions_comp(groups):
    divs, js = [], ''
    for gi, g in enumerate(groups):
        spans = ''.join(f'<span class="cw{" hi" if w["hi"] else ""}">{esc(w["text"])}</span> ' for w in g['words'])
        divs.append(f'<div class="cg" id="cg{gi}">{spans.strip()}</div>')
        js += f'tl.fromTo("#cg{gi}",{{opacity:0,y:18}},{{opacity:1,y:0,duration:.12,ease:"power3.out"}},{g["start"]:.3f});\n'
        js += f'tl.to("#cg{gi}",{{opacity:0,duration:.1,ease:"power2.in"}},{g["end"] - 0.1:.3f});\n'
        js += f'tl.set("#cg{gi}",{{opacity:0,visibility:"hidden"}},{g["end"]:.3f});\n'
    css = '''
.cg{position:absolute;left:120px;right:192px;top:1040px;height:200px;display:flex;align-items:center;justify-content:center;flex-wrap:wrap;
 text-align:center;font:900 64px/1.12 Inter,sans-serif;color:#fff;opacity:0;overflow:visible;
 text-shadow:0 0 6px #000,0 4px 0 #000,0 6px 18px rgba(0,0,0,.9)}
.cw{margin:0 .13em}.hi{color:#ffd400}
'''
    return css, '\n'.join(divs), js, 'transparent'


def label_comp():
    body = f'<div class="lb" id="lb">{esc(EP["label"])}</div>'
    css = '.lb{position:absolute;left:120px;right:192px;top:300px;text-align:center;font:800 30px/1 Inter,sans-serif;color:rgba(255,255,255,.88);letter-spacing:.1em;text-shadow:0 2px 10px #000}'
    js = 'tl.fromTo("#lb",{opacity:0},{opacity:1,duration:.3,ease:"power2.out"},0.2);\n'
    return css, body, js, 'transparent'


SCENES = []


def main():
    global SCENES
    if os.path.exists(PROJ):
        shutil.rmtree(PROJ)
    os.makedirs(os.path.join(PROJ, 'compositions'))
    os.makedirs(os.path.join(PROJ, 'assets', 'fonts'))
    shutil.copy('/home/claude/hf/proj/assets/gsap.min.js', os.path.join(PROJ, 'assets'))
    for f in ('hyperframes.json', 'meta.json', 'package.json'):
        shutil.copy(os.path.join('/home/claude/hf/scaffold', f), PROJ)
    shutil.copy('/home/claude/hf/proj/assets/fonts/hanja-sado.otf', os.path.join(PROJ, 'assets', 'fonts'))
    plan_events()
    groups = [('throne', ['order', 'recap'], throne), ('plea', ['plea'], plea), ('chest', ['enter', 'lock', 'nail'], chest),
              ('days', ['heat', 'count'], days), ('dead', ['dead'], dead), ('name', ['name', 'funeral'], name),
              ('tease', ['tease'], tease)]
    SCENES = []
    for sid, names, fn in groups:
        s0, s1 = scene_span(names)
        SCENES.append(dict(id=sid, start=s0, end=s1, fn=fn))
    SCENES.append(dict(id='endcard', start=SPEECH_END, end=TOTAL, fn=endcard))
    for sc in SCENES:
        css, body, js, bg = sc['fn'](sc['start'], sc['end'])
        open(os.path.join(PROJ, 'compositions', f'{sc["id"]}.html'), 'w').write(scene_file(sc['id'], css, body, js, bg))
    css, body, js, bg = captions_comp(caption_groups())
    open(os.path.join(PROJ, 'compositions', 'captions.html'), 'w').write(scene_file('captions', css, body, js, bg))
    css, body, js, bg = label_comp()
    open(os.path.join(PROJ, 'compositions', 'label.html'), 'w').write(scene_file('label', css, body, js, bg))
    build_audio()
    hosts = []
    for sc in SCENES:
        hosts.append(f'<div id="{sc["id"]}" data-composition-id="{sc["id"]}" data-composition-src="compositions/{sc["id"]}.html" '
                     f'data-start="{sc["start"]:.3f}" data-duration="{sc["end"] - sc["start"]:.3f}" data-track-index="1" '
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
<title>{esc(EP["series"])} EP 2</title>
<script src="assets/gsap.min.js"></script>
<style>
*{{margin:0;padding:0;box-sizing:border-box}}
html,body{{width:{W}px;height:{H}px;overflow:hidden;background:#000}}
#root{{position:relative;width:{W}px;height:{H}px;overflow:hidden;background:#000}}
#label,#captions{{z-index:5}}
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
    json.dump(dict(total=TOTAL, speech_end=SPEECH_END, scenes=[(s['id'], round(s['start'], 2), round(s['end'], 2)) for s in SCENES],
                   events={k: v for k, v in EV.items()}), open(os.path.join(PROJ, 'plan.json'), 'w'), indent=1, default=float)
    print(LANG, 'total', TOTAL, [(s['id'], round(s['start'], 2)) for s in SCENES])


if __name__ == '__main__':
    main()
