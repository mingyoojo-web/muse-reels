"""Shared look and drawing helpers for the HyperFrames reels (hfreel.py, shots.py)."""
import html, re
import numpy as np
import joseon as J
import modern as M

W, H = 1080, 1920


def esc(s):
    return html.escape(s, quote=True)


SFX = []  # (scene-local time, kind, *args); the engine shifts these to global time per scene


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
@font-face{font-family:"HanjaEP";src:url("assets/fonts/hanja.otf") format("opentype")}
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



def officials_row(p, y, w, center_gap=260, pose='bow', looks=(1, 1, -1, -1), roles=('red', 'blue', 'green', 'red')):
    left = [-40, 130] if center_gap >= 260 else [-20, 180]
    xs = left + [1080 - left[1] - w, 1080 - left[0] - w]
    out = ''
    for k, (x, lk, r) in enumerate(zip(xs, looks, roles)):
        out += fig(f'{p}-of{k}', x, y, w, role=r, hat='samo', pose=pose, look=lk, beard=(k % 2 == 0))
    return out


def bolt(uid, x, scale=1.0):
    pts = '60,0 20,220 70,230 0,520 120,180 66,172 120,0'
    return (f'<svg id="{uid}" viewBox="0 0 130 530" style="position:absolute;left:{x}px;top:250px;width:{int(170 * scale)}px;opacity:0;'
            f'filter:drop-shadow(0 0 20px #bfe0ff) drop-shadow(0 0 50px #8fc0ff)"><polygon points="{pts}" fill="#f4fbff"/></svg>')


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




def mfig(uid, x, y, w, kind, pose='stand', extra=''):
    return f'<div class="fg" id="{uid}" style="left:{x}px;top:{y}px;width:{w}px;{extra}">{M.mfig_svg("fgs", uid + "-svg", kind, pose)}</div>'


SKY.update(
    wood='linear-gradient(90deg,#3a2414 0 8%,#4a2e18 8% 50%,#3a2414 50% 58%,#4a2e18 58%)',
    cell='radial-gradient(ellipse at 50% 30%,#3a3f4c 0%,#1a1d26 60%,#0a0b10 100%)',
    lamp='radial-gradient(ellipse at 60% 40%,#f2c47a 0%,#a8621f 45%,#2a1406 100%)',
    ink='radial-gradient(ellipse at 50% 45%,#2a2a30 0%,#101014 70%,#050506 100%)',
)


def stamp_html(uid, text, top, color, size=None):
    size = size or (96 if len(text) < 13 else 74 if len(text) < 19 else 60)
    return f'<div class="stamp" id="{uid}" style="top:{top}px;color:{color}"><span style="font-size:{size}px">{esc(text)}</span></div>'


def pill_html(uid, text, top):
    return f'<div class="pill" id="{uid}" style="top:{top}px"><span>{esc(text)}</span></div>'
