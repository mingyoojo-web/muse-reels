"""Shot library for hfreel.py.

A line lists shot tags like 'king:shout|angry' or 'photo:ahn|AHN JUNG-GEUN|1879 – 1910!leak'.
Each tag is one shot; the engine adds close-up inserts when a line is long. Arguments are split by '|'.
An argument with '~' is a name tag 'NAME~ROLE'; '@key' takes the tag from the episode's cast.
Modifiers after '!': flash, leak, shake, recap (sepia + LAST TIME stamp), sepia, close.
Every function gets a context c (uid, t0, d, var, words, cast, hit, segs, photo()) and returns a dict:
html, css, js (scene-local times), sfx [(time, kind, *args)], focus [close-up points], fx [(kind, time, ...)].
"""
from hfcore import *
from svgparts import CHEST, ROOF

TAGS = {}


def tag(name):
    def deco(fn):
        TAGS[name] = fn
        return fn
    return deco


def R(html, css='', js='', sfx=None, focus=('50% 45%',), fx=None, bgc='#000'):
    return dict(html=html, css=css, js=js, sfx=sfx or [], focus=list(focus), fx=fx or [], bg=bgc)


def tg(c, arg):
    if not arg:
        return None
    if arg.startswith('@'):
        return c.cast.get(arg[1:])
    if '~' in arg:
        n, r = arg.split('~', 1)
        return (n, r)
    return None


def nametag(c, k, arg, x=None, top=0, right=None, at=None):
    """Name tag NAME~ROLE; x from the left, or right= distance from the right edge of the safe zone."""
    t = tg(c, arg)
    if not t or c.var > 0:   # close-up inserts would crop or enlarge the tag
        return '', ''
    pos = f'left:{x}px' if right is None else f'right:{192 + right}px'
    uid = f'{c.uid}-tg{k}'
    h = (f'<div class="tag" id="{uid}" style="{pos};top:{top}px;max-width:620px;white-space:normal"><span class="tg-name">{esc(t[0])}</span>'
         + (f'<span class="tg-role">{esc(t[1])}</span>' if t[1] else '') + '</div>')
    js = pop(f'#{uid}', at if at is not None else c.t0 + 0.25)
    c.sfx.append((at if at is not None else c.t0 + 0.25, 'clack'))
    return h, js


def arm_wobble(sel, t, n=5, a=10, dur=.12, origin='205 205'):
    return f'tl.fromTo("{sel}",{{rotation:{-a},svgOrigin:"{origin}"}},{{rotation:{a},svgOrigin:"{origin}",duration:{dur},yoyo:true,repeat:{n},ease:"sine.inOut"}},{t:.3f});\n'


def hit_time(c, frac=0.45):
    return c.hit if c.hit is not None else c.t0 + min(c.d * frac, 1.2)


def chest_svg(uid, state='closed'):
    s = CHEST.format(cls='chs', id=uid)
    if state in ('open', 'enter'):
        s = s.replace(f'<g id="{uid}-lid">', f'<g id="{uid}-lid" transform="rotate(-105 30 121)">')
        s = s.replace(f'<g id="{uid}-lock">', f'<g id="{uid}-lock" opacity="0">').replace(f'<g id="{uid}-nails" ', f'<g id="{uid}-nails" opacity="0" ')
    if state == 'lock':
        s = s.replace(f'<g id="{uid}-nails" ', f'<g id="{uid}-nails" opacity="0" ')
    if state in ('rope', 'closed', 'heat', 'days', 'dark'):
        pass
    if state in ('heat', 'days', 'dark', 'closed'):
        s = s.replace('stroke-dashoffset="380"', 'stroke-dashoffset="0"')
    return s


CSS_COMMON = '.chs{width:100%;height:auto;display:block;overflow:visible}'


# ---- Joseon court ---------------------------------------------------------------------------------
@tag('king')
def s_king(c, a):
    pose = (a + [''])[0] or 'stand'
    mood = (a + ['', ''])[1] or ('angry' if pose in ('shout', 'point') else 'calm')
    u = c.uid
    h = screen_bg(.15) + fig(f'{u}-k', 300, 600, 480, role='king', hat='ikseon', beard=True, mood=mood,
                              pose='stand' if pose == 'baby' else pose, baby=pose == 'baby')
    js = ''
    if pose in ('shout', 'point'):
        js += arm_wobble(f'#{u}-k-svg-arm', c.t0 + 0.1, 5, 9)
    th, tj = nametag(c, 0, (a + ['', '', ''])[2], x=120, top=440)
    return R(h + th, js=js + tj, focus=('50% 39%', '50% 55%'), bgc='#20304f')


@tag('prince')
def s_prince(c, a):
    age, pose, mood = ((a + ['', '', ''])[:3])
    age, pose, mood = age or 'adult', pose or 'stand', mood or 'calm'
    w = dict(child=300, teen=380, adult=420)[age]
    hgt = w * 610 / 380
    top = (1270 - 0.55 * hgt) if pose == 'kneel' else (760 - 0.2 * hgt) if age != 'child' else (1160 - 0.2 * hgt)
    u = c.uid
    kind = 'dark' if mood in ('sad', 'angry') else 'warm'
    h = (bg(kind) + '<div class="spot"></div>' +
         fig(f'{u}-p', int(540 - w / 2), int(top), w, role='prince', hat='child' if age == 'child' else 'ikseon',
             pose=pose, mood=mood, hol=pose == 'hol'))
    js = ''
    if mood == 'sad':
        js += f'tl.fromTo("#{u}-p",{{x:0}},{{x:5,duration:.06,yoyo:true,repeat:9,ease:"none"}},{c.t0 + 0.3:.3f});\n'
    th, tj = nametag(c, 0, (a + ['', '', '', ''])[3], x=120, top=440 if pose != 'kneel' else 820)
    fy = (top + (0.55 if pose == 'kneel' else 0.2) * hgt) / 1920 * 100
    css = '.spot{position:absolute;left:190px;top:600px;width:700px;height:1100px;background:radial-gradient(ellipse at 50% 60%,rgba(255,230,180,.35),rgba(255,230,180,0) 65%)}'
    return R(h + th, css=css, js=js + tj, focus=(f'50% {fy:.0f}%',), bgc='#0c0e16')


@tag('throne')
def s_throne(c, a):
    act = (a + [''])[0] or 'order'
    u = c.uid
    pose = 'point' if act in ('order', 'point') else ('shout' if act == 'shout' else 'stand')
    h = (screen_bg(.1) + fig(f'{u}-k', 20, 560, 460, role='king', hat='ikseon', beard=True, mood='angry', pose=pose)
         + fig(f'{u}-p', 560, 900, 420, role='prince', hat='ikseon', pose='kneel', mood='sad'))
    js = arm_wobble(f'#{u}-k-svg-arm', c.t0 + 0.15, 4, 6) if pose != 'stand' else ''
    js += f'tl.fromTo("#{u}-p",{{x:0}},{{x:4,duration:.07,yoyo:true,repeat:11,ease:"none"}},{c.t0 + 0.2:.3f});\n'
    t1, j1 = nametag(c, 0, (a + ['', ''])[1], x=120, top=420)
    t2, j2 = nametag(c, 1, (a + ['', '', ''])[2], right=0, top=820, at=c.t0 + 0.6)
    return R(h + t1 + t2, js=js + j1 + j2, focus=('24% 37%', '74% 70%'), bgc='#20304f')


@tag('officials')
def s_officials(c, a):
    pose, center = ((a + ['', ''])[:2])
    pose = pose or 'bow'
    u = c.uid
    h = screen_bg(.3)
    if center == 'king':
        h += fig(f'{u}-c', 330, 620, 420, role='king', hat='ikseon', beard=True)
    elif center == 'child':
        h += fig(f'{u}-c', 420, 1250, 240, role='prince', hat='child')
    elif center in ('prince', 'teen'):
        h += fig(f'{u}-c', 340, 700, 400, role='prince', hat='ikseon')
    looks = (1, 1, -1, -1)
    h += officials_row(u, 1170, 300, pose='bow' if pose == 'bow' else 'point' if pose == 'point' else 'stand', looks=looks)
    js = ''
    for k in range(4):
        js += f'tl.fromTo("#{u}-of{k}",{{y:-30}},{{y:0,duration:.5,ease:"power2.out"}},{c.t0 + 0.05 * k:.3f});\n'
    th, tj = nametag(c, 0, (a + ['', '', ''])[2], x=120, top=440)
    return R(h + th, js=js + tj, focus=('50% 40%', '20% 72%'), bgc='#20304f')


@tag('hold')
def s_hold(c, a):
    u = c.uid
    h = (bg('hall') + fig(f'{u}-p', 330, 880, 420, role='prince', hat='ikseon', pose='kneel', mood='sad')
         + fig(f'{u}-l', 60, 960, 400, role='blue', hat='samo', pose='bow', look=1, beard=True)
         + fig(f'{u}-r', 620, 960, 400, role='green', hat='samo', pose='bow', look=-1))
    js = f'tl.fromTo("#{u}-l",{{x:0}},{{x:50,duration:.3,yoyo:true,repeat:5,ease:"sine.inOut"}},{c.t0:.3f});\n'
    js += f'tl.fromTo("#{u}-r",{{x:0}},{{x:-50,duration:.3,yoyo:true,repeat:5,ease:"sine.inOut"}},{c.t0 + .1:.3f});\n'
    js += f'tl.fromTo("#{u}-p",{{x:-6}},{{x:6,duration:.08,yoyo:true,repeat:15,ease:"none"}},{c.t0:.3f});\n'
    th, tj = nametag(c, 0, (a + [''])[0], x=120, top=600)
    c.sfx.append((c.t0 + 0.3, 'crackle', 0.6))
    return R(h + th, js=js + tj, focus=('50% 68%',), bgc='#3a120a')


@tag('bleed')
def s_bleed(c, a):
    u = c.uid
    drops = ''.join(f'<circle id="{u}-d{k}" cx="{480 + k * 40 - (k % 2) * 70}" cy="{1560 + (k % 3) * 18}" r="{14 + (k % 3) * 8}" fill="#9a0a0a"/>' for k in range(5))
    h = (bg('dark') + '<div style="position:absolute;left:0;top:1450px;width:1080px;height:500px;background:linear-gradient(#5a5a60,#2a2a30)"></div>'
         + fig(f'{u}-o', 330, 900, 440, role='blue', hat='samo', pose='kneel', mood='sad', beard=True)
         + f'<svg viewBox="0 0 1080 1920" style="position:absolute;inset:0">{drops}</svg>')
    js = ''
    t = c.t0 + 0.2
    for k in range(3):
        js += f'tl.fromTo("#{u}-o-svg",{{rotation:0,svgOrigin:"150 600"}},{{rotation:18,svgOrigin:"150 600",duration:.16,yoyo:true,repeat:1,ease:"power2.in"}},{t + k * 0.5:.3f});\n'
        c.sfx.append((t + k * 0.5 + 0.16, 'thump'))
    for k in range(5):
        js += f'tl.fromTo("#{u}-d{k}",{{scale:0,transformOrigin:"50% 50%"}},{{scale:1,duration:.2,ease:"back.out(2)"}},{t + 0.3 + k * 0.25:.3f});\n'
    return R(h, js=js, focus=('50% 58%', '50% 80%'), fx=[('flash', t + 1.16, .35)], bgc='#0c0e16')


@tag('boy')
def s_boy(c, a):
    u = c.uid
    h = (bg('dark') + '<div class="spot"></div>' + fig(f'{u}-b', 400, 1040, 280, role='green', hat='child', pose='kneel', mood='sad'))
    js = f'tl.fromTo("#{u}-b",{{x:0}},{{x:6,duration:.06,yoyo:true,repeat:13,ease:"none"}},{c.t0 + 0.2:.3f});\n'
    th, tj = nametag(c, 0, (a + [''])[0], x=330, top=820)
    css = '.spot{position:absolute;left:190px;top:600px;width:700px;height:1100px;background:radial-gradient(ellipse at 50% 60%,rgba(255,230,180,.35),rgba(255,230,180,0) 65%)}'
    return R(h + th, css=css, js=js + tj, focus=('50% 70%',), bgc='#0c0e16')


@tag('drag')
def s_drag(c, a):
    u = c.uid
    grp = (fig(f'{u}-g1', 160, 860, 380, role='red', hat='gat') + fig(f'{u}-b', 420, 1100, 240, role='green', hat='child', mood='sad')
           + fig(f'{u}-g2', 560, 860, 380, role='red', hat='gat'))
    h = bg('hall') + f'<div id="{u}-grp" style="position:absolute;inset:0">{grp}</div>'
    js = f'tl.fromTo("#{u}-grp",{{x:120}},{{x:-520,duration:{c.d:.3f},ease:"power1.in"}},{c.t0:.3f});\n'
    js += f'tl.fromTo("#{u}-b-svg",{{rotation:-6,svgOrigin:"150 600"}},{{rotation:6,svgOrigin:"150 600",duration:.18,yoyo:true,repeat:7,ease:"sine.inOut"}},{c.t0:.3f});\n'
    c.sfx.append((c.t0 + 0.2, 'whoosh'))
    return R(h, js=js, focus=('45% 66%',), bgc='#3a120a')


@tag('chest')
def s_chest(c, a):
    state = (a + [''])[0] or 'closed'
    u = c.uid
    cid = f'{u}-ch'
    sky = dict(heat='dawn', dark='dark').get(state, 'hall')
    h = bg(sky) + f'<div style="position:absolute;left:190px;top:700px;width:700px">{chest_svg(cid, state)}</div>'
    js = ''
    if state == 'enter':
        h = (bg('hall') + f'<div style="position:absolute;left:190px;top:200px;width:700px;height:740px;overflow:hidden">'
             + fig(f'{u}-p', 220, 40, 260, role='prince', hat='ikseon', mood='sad') + '</div>'
             + f'<div style="position:absolute;left:190px;top:700px;width:700px">{chest_svg(cid, "enter")}</div>')
        js += f'tl.fromTo("#{u}-p",{{y:0}},{{y:600,duration:1.2,ease:"power2.in"}},{c.t0 + 0.25:.3f});\n'
        c.sfx.append((c.t0 + 1.4, 'thump'))
    if state == 'lock':
        t = hit_time(c, .3)
        js += f'tl.fromTo("#{cid}-lid",{{rotation:-105,svgOrigin:"30 121"}},{{rotation:0,svgOrigin:"30 121",duration:.4,ease:"power3.in"}},{t - 0.4:.3f});\n'
        js += f'tl.fromTo("#{cid}-lock",{{opacity:0,y:-120}},{{opacity:1,y:0,duration:.22,ease:"power4.in"}},{t + 0.35:.3f});\n'
        c.sfx += [(t, 'impact'), (t + 0.57, 'clack')]
        return R(h, css=CSS_COMMON, js=js, focus=('50% 45%',), fx=[('shake', t, 6, 14)], bgc='#3a120a')
    if state == 'nails':
        js += f'tl.fromTo("#{cid}-nails",{{opacity:0}},{{opacity:0,duration:.01}},{c.t0:.3f});\n'
        h += f'<div class="hm" id="{u}-hm"></div>'
        t = c.t0 + 0.3
        for k in range(3):
            js += f'tl.fromTo("#{u}-hm",{{rotation:-40}},{{rotation:10,duration:.14,ease:"power4.in"}},{t + k * 0.4:.3f});\n'
            c.sfx.append((t + k * 0.4 + 0.14, 'hit'))
        js += f'tl.to("#{cid}-nails",{{opacity:1,duration:.02}},{t + 0.14:.3f});\n'
        js += f'tl.to("#{cid}-rope1",{{strokeDashoffset:0,duration:.5,ease:"power2.out"}},{t + 1.3:.3f});\n'
        js += f'tl.to("#{cid}-rope2",{{strokeDashoffset:0,duration:.5,ease:"power2.out"}},{t + 1.45:.3f});\n'
        c.sfx.append((t + 1.3, 'crackle', 0.7))
        css = CSS_COMMON + '.hm{position:absolute;left:600px;top:520px;width:40px;height:220px;background:#5a3a1a;border-radius:8px;transform-origin:50% 100%}.hm::before{content:"";position:absolute;left:-40px;top:-20px;width:120px;height:56px;background:#3a3a40;border-radius:10px}'
        return R(h, css=css, js=js, focus=('50% 42%',), fx=[('shake', t + 0.14, 3, 10)], bgc='#3a120a')
    if state == 'heat':
        h = (bg('dawn', 'filter:saturate(1.4) brightness(1.1)') + f'<div class="sun" id="{u}-sun"></div>'
             + f'<div style="position:absolute;left:190px;top:760px;width:700px" id="{u}-cw">{chest_svg(cid, "heat")}</div>')
        js += f'tl.fromTo("#{u}-sun",{{scale:.9}},{{scale:1.15,duration:.5,yoyo:true,repeat:{max(1, int(c.d / .5))},ease:"sine.inOut"}},{c.t0:.3f});\n'
        js += f'tl.fromTo("#{u}-cw",{{scaleY:1,transformOrigin:"50% 100%"}},{{scaleY:1.03,duration:.25,yoyo:true,repeat:{max(1, int(c.d / .25))},ease:"sine.inOut"}},{c.t0:.3f});\n'
        css = CSS_COMMON + '.sun{position:absolute;left:390px;top:330px;width:300px;height:300px;border-radius:50%;background:radial-gradient(circle,#fffbe0,#ffd36a 55%,rgba(255,180,60,0) 72%)}'
        return R(h, css=css, js=js, focus=('50% 30%', '50% 50%'), bgc='#e8a970')
    if state == 'in':
        h = bg('hall') + f'<div id="{u}-cw" style="position:absolute;left:190px;top:700px;width:700px">{chest_svg(cid, "closed").replace('stroke-dashoffset="0"', 'stroke-dashoffset="380"')}</div>'
        js += f'tl.fromTo("#{u}-cw",{{x:900,rotation:4}},{{x:0,rotation:0,duration:.7,ease:"power3.out"}},{c.t0 + .1:.3f});\n'
        c.sfx += [(c.t0 + .1, 'whoosh'), (c.t0 + .8, 'thump')]
    if state == 'dark':
        h = bg('dark') + f'<div style="position:absolute;left:190px;top:760px;width:700px;filter:brightness(.45)">{chest_svg(cid, "dark")}</div>'
    return R(h, css=CSS_COMMON, js=js, focus=('50% 45%',), bgc='#3a120a')


@tag('days')
def s_days(c, a):
    nums = [x for x in (a + [''])[0].split(',') if x] or ['1', '2', '5', '8']
    word = c.words.get('day', 'DAY')
    u = c.uid
    spans = ''.join(f'<b id="{u}-n{k}" class="dn">{esc(n)}</b>' for k, n in enumerate(nums))
    h = (f'<div id="{u}-sky" style="position:absolute;inset:0;background:#e98a2c"></div><div class="sun" id="{u}-sun"></div>'
         '<div style="position:absolute;left:0;top:1060px;width:1080px;height:860px;background:linear-gradient(#a0582a,#3a1a0a)"></div>'
         f'<div style="position:absolute;left:340px;top:800px;width:400px">{chest_svg(u + "-ch", "days")}</div>'
         f'<div class="dc"><span class="dw">{esc(word)}</span> <span class="dns">{spans}</span></div>')
    marks = [s for s in c.segs if c.t0 <= s < c.t0 + c.d][:len(nums)]
    if len(marks) < len(nums):
        marks = [c.t0 + 0.15 + k * (c.d - 0.5) / len(nums) for k in range(len(nums))]
    js = ''
    for k, m in enumerate(marks):
        js += f'tl.set("#{u}-n{k}",{{opacity:1}},{m:.3f});\n'
        if k:
            js += f'tl.set("#{u}-n{k - 1}",{{opacity:0}},{m:.3f});\n'
        sky = ['#e98a2c', '#24305a', '#e0a040', '#3a1a10'][k % 4]
        js += f'tl.to("#{u}-sky",{{backgroundColor:"{sky}",duration:.2}},{m:.3f});\n'
        c.sfx.append((m, 'tick'))
    js += f'tl.fromTo("#{u}-sun",{{rotation:0,transformOrigin:"50% 300%"}},{{rotation:-200,duration:{c.d:.3f},ease:"none"}},{c.t0:.3f});\n'
    css = (CSS_COMMON + '.sun{position:absolute;left:440px;top:380px;width:200px;height:200px;border-radius:50%;background:radial-gradient(circle,#fff6c8,#ffd36a 50%,rgba(255,180,60,0) 70%)}'
           '.dc{position:absolute;left:120px;right:192px;top:420px;text-align:center;font:400 150px/1 Oswald,sans-serif;color:#fff;text-shadow:0 8px 30px rgba(0,0,0,.6)}'
           '.dw{font-size:90px;color:#ffd400}.dns{position:relative;display:inline-block;width:150px;height:150px;vertical-align:bottom}'
           '.dn{position:absolute;left:0;top:0;width:150px;text-align:center;font-weight:400;opacity:0}')
    return R(h, css=css, js=js, focus=('50% 25%', '50% 50%'), bgc='#e98a2c')


@tag('dead')
def s_dead(c, a):
    text = (a + [''])[0]
    u = c.uid
    h = (bg('dark') + f'<div style="position:absolute;left:190px;top:820px;width:700px;filter:brightness(.4)">{chest_svg(u + "-ch", "dark")}</div>'
         + stamp_html(f'{u}-st', text, 460, '#e0342a'))
    t = c.t0 + 0.2
    js = slam(f'#{u}-st', t, -4)
    c.sfx += [(t + .2, 'impact')]
    return R(h, css=CSS_COMMON, js=js, focus=('50% 30%',), fx=[('flash', t + 0.2, .6)], bgc='#0c0e16')


@tag('hanja')
def s_hanja(c, a):
    ch, l1, l2 = ((a + ['', '', ''])[:3])
    u = c.uid
    h = (bg('ink') + f'<div class="hj" id="{u}-hj">{esc(ch)}</div>'
         + f'<div class="hm1" id="{u}-m1">{esc(l1)}</div><div class="hm2" id="{u}-m2">{esc(l2)}</div>')
    css = ('.hj{position:absolute;left:120px;right:192px;top:380px;text-align:center;font:400 300px/1.05 HanjaEP,serif;color:#f3ead2;text-shadow:0 0 40px rgba(255,220,150,.3)}'
           '.hm1,.hm2{position:absolute;left:120px;right:192px;text-align:center;font:700 52px/1.1 "EB Garamond",serif;color:#ffd27a}'
           '.hm1{top:760px}.hm2{top:840px}')
    js = f'tl.fromTo("#{u}-hj",{{opacity:0,scale:1.25,filter:"blur(16px)"}},{{opacity:1,scale:1,filter:"blur(0px)",duration:.8,ease:"power2.out"}},{c.t0 + .05:.3f});\n'
    js += blur_in(f'#{u}-m1', c.t0 + 0.6) + blur_in(f'#{u}-m2', c.t0 + 0.9)
    c.sfx.append((c.t0 + 0.1, 'flash'))
    return R(h, css=css, js=js, focus=('50% 30%',), bgc='#101014')


@tag('funeral')
def s_funeral(c, a):
    u = c.uid
    banners = ''.join(f'<div class="bn" style="left:{120 + k * 230}px;top:{620 + (k % 2) * 40}px"></div>' for k in range(5))
    h = (bg('dawn', 'filter:grayscale(.6) brightness(.8)') + f'<div id="{u}-pr" style="position:absolute;left:0;top:0;width:1600px;height:1920px">'
         + banners + f'<div style="position:absolute;left:0;top:1100px;width:1600px">{J.crowd(14, 400, 1.25, "", False).replace("width=\"1080\"", "width=\"1600\"")}</div></div>')
    css = '.bn{position:absolute;width:70px;height:420px;background:#f1ede4;border-top:20px solid #3a3a40;box-shadow:0 10px 20px rgba(0,0,0,.4)}'
    js = f'tl.fromTo("#{u}-pr",{{x:0}},{{x:-420,duration:{c.d:.3f},ease:"none"}},{c.t0:.3f});\n'
    return R(h, css=css, js=js, focus=('50% 60%',), bgc='#8fb0d0')


@tag('screen')
def s_screen(c, a):
    u = c.uid
    h = (screen_bg(.25) + fig(f'{u}-k', 40, 620, 440, role='king', hat='ikseon', beard=True, mood='sad')
         + fig(f'{u}-l', 580, 780, 400, role='lady', hat='lady', pose='bow', look=-1))
    js = f'tl.fromTo("#{u}-l",{{x:60}},{{x:0,duration:.8,ease:"power2.out"}},{c.t0:.3f});\n'
    t1, j1 = nametag(c, 0, (a + ['', ''])[0], right=0, top=600, at=c.t0 + 0.3)
    t2, j2 = nametag(c, 1, (a + ['', ''])[1], x=120, top=420, at=c.t0 + 0.7)
    return R(h + t1 + t2, js=js + j1 + j2, focus=('76% 48%', '24% 38%'), bgc='#20304f')


@tag('palace')
def s_palace(c, a):
    tod, label, extra = ((a + ['', '', ''])[:3])
    tod = tod if tod in ('day', 'night', 'dawn', 'hot') else 'dawn'
    u = c.uid
    sky = dict(day='dawn', dawn='dawn', night='night', hot='dawn')[tod]
    h = bg(sky, 'filter:saturate(1.5) brightness(1.15)' if tod == 'hot' else '') + f'<div id="{u}-hl" style="position:absolute;left:-40px;top:700px;width:1160px">{J.hall(1160)}</div>'
    js = ''
    if tod == 'hot':
        h += f'<div id="{u}-sun" style="position:absolute;left:390px;top:330px;width:300px;height:300px;border-radius:50%;background:radial-gradient(circle,#fffbe0,#ffd36a 55%,rgba(255,180,60,0) 72%)"></div>'
        js += f'tl.fromTo("#{u}-sun",{{scale:.9}},{{scale:1.15,duration:.5,yoyo:true,repeat:{max(1, int(c.d / .5))},ease:"sine.inOut"}},{c.t0:.3f});\n'
        js += f'tl.fromTo("#{u}-hl",{{scaleY:1,transformOrigin:"50% 100%"}},{{scaleY:1.02,duration:.25,yoyo:true,repeat:{max(1, int(c.d / .25))},ease:"sine.inOut"}},{c.t0:.3f});\n'
    if label:
        h += pill_html(f'{u}-loc', label, 560)
        js += pop(f'#{u}-loc', c.t0 + 0.3)
        c.sfx.append((c.t0 + 0.3, 'clack'))
    if extra == 'lanterns':
        lb, lj = lanterns(u, 7, c.d)
        h += lb
        js += lj.replace(',0);\n', f',{c.t0:.3f});\n')
    return R(h, js=js, focus=('50% 50%',), bgc='#8fb0d0')


@tag('door')
def s_door(c, a):
    mode = (a + [''])[0] or 'lit'
    u = c.uid
    if mode == 'lit':
        h = (bg('warm') + f'<div style="position:absolute;left:300px;top:640px;width:480px">{J.paper_door(480, 640, True)}</div>'
             f'<div id="{u}-glow" style="position:absolute;left:190px;top:560px;width:700px;height:800px;border-radius:50%;background:radial-gradient(circle,rgba(255,230,150,.55),rgba(255,200,100,0) 65%)"></div>')
        js = f'tl.fromTo("#{u}-glow",{{opacity:.5,scale:.9}},{{opacity:1,scale:1.08,duration:.7,yoyo:true,repeat:3,ease:"sine.inOut"}},{c.t0:.3f});\n'
        return R(h, js=js, focus=('50% 50%',), bgc='#c06a28')
    h = (bg('dark') + f'<div class="dr">{J.paper_door(520, 700, False)}'
         f'<div class="dr-boy" id="{u}-boy">{J.fig_svg("fgs", u + "-bs", role="prince", hat="child", pose="kneel")}</div>'
         f'<div class="dr-lit" id="{u}-lit"></div></div><div class="rain" id="{u}-rain" style="opacity:.35"></div>')
    t = hit_time(c, .3)
    css = ('.dr{position:absolute;left:280px;top:600px;width:520px;height:700px;overflow:hidden;box-shadow:0 0 60px rgba(0,0,0,.8)}'
           '.dr-boy{position:absolute;left:110px;top:200px;width:300px;filter:brightness(0) blur(2px);opacity:.75}'
           '.dr-lit{position:absolute;inset:0;background:#e8f2ff;mix-blend-mode:screen;opacity:0}'
           '.rain{position:absolute;inset:-200px;background:repeating-linear-gradient(100deg,rgba(190,210,255,0) 0 22px,rgba(190,210,255,.35) 22px 24px)}')
    js = f'tl.fromTo("#{u}-lit",{{opacity:0}},{{opacity:.85,duration:.04}},{t:.3f});\n'
    js += f'tl.to("#{u}-lit",{{opacity:0,duration:.4,ease:"power2.out"}},{t + 0.06:.3f});\n'
    js += f'tl.fromTo("#{u}-boy",{{x:0}},{{x:6,duration:.05,yoyo:true,repeat:15,ease:"none"}},{c.t0 + 0.2:.3f});\n'
    js += f'tl.fromTo("#{u}-rain",{{y:0}},{{y:200,duration:{c.d:.3f},ease:"none"}},{c.t0:.3f});\n'
    c.sfx += [(t, 'crackle', 1.0), (t, 'thump')]
    return R(h, css=css, js=js, focus=('50% 50%',), fx=[('flash', t, .7)], bgc='#0c0e16')


@tag('storm')
def s_storm(c, a):
    u = c.uid
    h = (bg('night', 'filter:brightness(.7)') + f'<div class="rain" id="{u}-rain"></div>' + bolt(f'{u}-bolt', 560)
         + f'<div style="position:absolute;left:0;top:1080px;width:1080px">{ROOF.format(cls="th-roof", fill="#03040a")}</div>'
         + '<div style="position:absolute;left:0;top:1560px;width:1080px;height:400px;background:#03040a"></div>')
    t = hit_time(c, .35)
    css = '.rain{position:absolute;inset:-200px;background:repeating-linear-gradient(100deg,rgba(190,210,255,0) 0 22px,rgba(190,210,255,.35) 22px 24px)}.th-roof{width:1080px}'
    js = f'tl.fromTo("#{u}-rain",{{y:0}},{{y:260,duration:{c.d:.3f},ease:"none"}},{c.t0:.3f});\n'
    js += f'tl.fromTo("#{u}-bolt",{{opacity:0}},{{opacity:1,duration:.03}},{t - 0.02:.3f});\n'
    js += f'tl.to("#{u}-bolt",{{opacity:0,duration:.35,ease:"power2.in"}},{t + 0.2:.3f});\n'
    c.sfx += [(t, 'impact'), (t, 'crackle', 1.6)]
    return R(h, css=css, js=js, focus=('55% 30%',), fx=[('flash', t, .95), ('shake', t, 9, 16)], bgc='#060a1c')


@tag('memoir')
def s_memoir(c, a):
    title = (a + [''])[0] or c.words.get('memoir', '')
    u = c.uid
    h = (bg('paper') + fig(f'{u}-lady', 110, 760, 380, role='lady', hat='lady')
         + f'<div class="mm" id="{u}-mm"><div class="mm-t">{esc(title)}</div><div class="mm-l"></div><div class="mm-l"></div><div class="mm-l s"></div></div>')
    css = ('.mm{position:absolute;left:500px;top:620px;width:400px;height:560px;background:#f3e6c6;border:6px solid #7a5a3a;padding:36px 30px;box-shadow:0 24px 50px rgba(0,0,0,.5)}'
           '.mm-t{font:italic 700 40px/1.15 "EB Garamond",serif;color:#3a2214}'
           '.mm-l{height:8px;background:#7a6a58;opacity:.5;margin-top:30px;border-radius:4px}.mm-l.s{width:60%}')
    js = f'tl.fromTo("#{u}-mm",{{rotation:4,y:40}},{{rotation:-2,y:0,duration:.6,ease:"power2.out"}},{c.t0 + .05:.3f});\n'
    return R(h, css=css, js=js, focus=('62% 42%', '27% 50%'), bgc='#c9b088')


@tag('book')
def s_book(c, a):
    ch, title = ((a + ['', ''])[:2])
    u = c.uid
    h = bg('hall') + f'<div class="bk" id="{u}-bk"><div class="bk-h">{esc(ch)}</div><div class="bk-t">{esc(title)}</div></div>'
    css = ('.bk{position:absolute;left:290px;top:430px;width:500px;height:590px;background:#efe3c4;border:10px solid #5a2a14;border-radius:8px;'
           'box-shadow:0 30px 60px rgba(0,0,0,.6);text-align:center}'
           '.bk-h{font:400 190px/1.05 HanjaEP,serif;color:#1a1210;margin-top:36px;writing-mode:vertical-rl;display:inline-block;height:400px}'
           '.bk-t{font:italic 700 36px/1.15 "EB Garamond",serif;color:#5a2a14;margin:14px 34px 0}')
    js = f'tl.fromTo("#{u}-bk",{{rotation:-6,y:60}},{{rotation:0,y:0,duration:.5,ease:"back.out(1.4)"}},{c.t0 + .05:.3f});\n'
    c.sfx.append((c.t0 + 0.1, 'thump'))
    return R(h, css=css, js=js, focus=('50% 32%',), bgc='#3a120a')


@tag('seal')
def s_seal(c, a):
    u = c.uid
    h = (bg('hall') + '<div class="doc"><div class="doc-l"></div><div class="doc-l"></div><div class="doc-l"></div><div class="doc-l"></div><div class="doc-l"></div>'
         f'<div class="imp" id="{u}-imp"></div></div><div class="sl" id="{u}-sl"></div>')
    t = hit_time(c, .3)
    css = ('.doc{position:absolute;left:220px;top:560px;width:640px;height:760px;background:#f3e6c6;border:6px solid #8a6a48;display:flex;flex-direction:row-reverse;gap:44px;padding:60px}'
           '.doc-l{width:16px;height:520px;background:linear-gradient(#2a201a 0 12%,transparent 12% 16%,#2a201a 16% 40%,transparent 40% 44%,#2a201a 44% 80%,transparent 80%);opacity:.7}'
           '.imp{position:absolute;left:200px;top:400px;width:230px;height:230px;border:14px solid #c0201a;background:rgba(192,32,26,.15);opacity:0;transform:rotate(-4deg)}'
           '.sl{position:absolute;left:400px;top:930px;width:260px;height:300px;background:linear-gradient(#9a7a3a,#5a4220);border-radius:20px 20px 8px 8px;box-shadow:0 30px 40px rgba(0,0,0,.6)}')
    js = f'tl.fromTo("#{u}-sl",{{y:-420}},{{y:0,duration:.3,ease:"power4.in"}},{t - 0.3:.3f});\n'
    js += f'tl.to("#{u}-sl",{{y:-520,duration:.45,ease:"power2.out"}},{t + 0.15:.3f});\n'
    js += f'tl.fromTo("#{u}-imp",{{opacity:0}},{{opacity:1,duration:.03}},{t:.3f});\n'
    c.sfx += [(t, 'impact'), (t, 'hit')]
    return R(h, css=css, js=js, focus=('50% 50%',), fx=[('shake', t, 5, 10)], bgc='#3a120a')


@tag('crowd')
def s_crowd(c, a):
    u = c.uid
    lb, lj = lanterns(u, 8, c.d, seed=3)
    h = bg('night') + f'<div style="position:absolute;left:0;top:1260px;width:1080px">{J.crowd(11, 400, 1.25, "", True)}</div>' + lb
    return R(h, js=lj.replace(',0);\n', f',{c.t0:.3f});\n'), focus=('50% 75%',), bgc='#060a1c')


@tag('kill')
def s_kill(c, a):
    u = c.uid
    h = (bg('blood') + '<div class="tz-moon"></div>'
         + f'<div class="tz-fig">{J.fig_svg("fgs", u + "-fs", role="prince", hat="ikseon", pose="shout")}</div>'
         + f'<div class="tz-sw" id="{u}-sw"></div>' + splatter(f'{u}-sp')
         + f'<div class="tz-fall" id="{u}-fall">{J.fig_svg("fgs", u + "-fl", role="white", hat="gat")}</div>')
    t = hit_time(c, .4)
    css = ('.tz-moon{position:absolute;left:640px;top:330px;width:240px;height:240px;border-radius:50%;background:#f6d8c0;opacity:.85}'
           '.tz-fig{position:absolute;left:260px;top:620px;width:520px;filter:brightness(0)}'
           '.tz-sw{position:absolute;left:760px;top:420px;width:22px;height:380px;background:linear-gradient(#e9eef5,#7a8494);border-radius:6px;transform-origin:50% 100%;transform:rotate(28deg)}'
           '.tz-fall{position:absolute;left:640px;top:800px;width:300px;filter:brightness(0);opacity:.9}')
    js = f'tl.fromTo("#{u}-sw",{{rotation:28}},{{rotation:-70,duration:.16,ease:"power4.in"}},{t - 0.16:.3f});\n'
    js += f'tl.fromTo("#{u}-sp",{{scale:0,opacity:0}},{{scale:1,opacity:1,duration:.14,ease:"power4.out"}},{t:.3f});\n'
    js += f'tl.fromTo("#{u}-fall",{{y:0,rotation:0}},{{y:900,rotation:85,duration:.9,ease:"power2.in"}},{t + 0.05:.3f});\n'
    c.sfx += [(t, 'impact'), (t, 'hit'), (t, 'crackle', 0.9)]
    return R(h, css=css, js=js, focus=('62% 40%',), fx=[('flash', t, .9), ('shake', t, 7, 18)], bgc='#5a0806')


# ---- people with photos, and generic cards -----------------------------------------------------------
@tag('photo')
def s_photo(c, a):
    key, name, role = ((a + ['', '', ''])[:3])
    u = c.uid
    src = c.photo(key)
    h = bg('ink') + f'<div class="ph" id="{u}-ph"><div class="phi" style="background-image:url({src})"></div></div>'
    if c.var == 0:
        h += (f'<div class="tag" id="{u}-tn" style="left:120px;right:192px;top:380px;white-space:normal"><span class="tg-name">{esc(name)}</span>'
              + (f'<span class="tg-role">{esc(role)}</span>' if role else '') + '</div>')
    css = ('.ph{position:absolute;left:250px;top:560px;width:580px;height:720px;background:#f3eee2;padding:18px;box-shadow:0 30px 60px rgba(0,0,0,.6);transform:rotate(-2deg)}'
           '.phi{width:100%;height:100%;background-size:cover;background-position:50% 25%;filter:grayscale(1) sepia(.35) contrast(1.05)}')
    js = f'tl.fromTo("#{u}-ph",{{y:50,rotation:-5}},{{y:0,rotation:-2,duration:.5,ease:"power3.out"}},{c.t0 + 0.02:.3f});\n'
    if c.var == 0:
        js += pop(f'#{u}-tn', c.t0 + 0.25)
        c.sfx += [(c.t0 + 0.05, 'flash'), (c.t0 + 0.25, 'clack')]
    return R(h, css=css, js=js, focus=('50% 42%',), bgc='#101014')


def _panel(c, k, key, x, top, w):
    """One side of a cast card: a photo if the key has one, otherwise a drawn Joseon figure."""
    u = f'{c.uid}-c{k}'
    joseon = dict(king=dict(role='king', hat='ikseon', beard=True), prince=dict(role='prince', hat='ikseon'),
                  lady=dict(role='lady', hat='lady'), boy=dict(role='green', hat='child'))
    if key in joseon:
        return fig(u, x, top, w, **joseon[key])
    if key in CH:
        k = CH[key].get('k', 1.0)
        return chfig(u, int(x + w * (1 - k) / 2), int(top + w * 1.6 * (1 - k)), int(w * k), key)
    return (f'<div class="cph" id="{u}" style="left:{x}px;top:{top}px;width:{w}px;height:{int(w * 1.25)}px">'
            f'<div class="phi" style="background-image:url({c.photo(key)})"></div></div>')


@tag('cast')
def s_cast(c, a):
    k1, t1, k2, t2 = ((a + ['', '', '', ''])[:4])
    u = c.uid
    h = bg('ink') + _panel(c, 0, k1, 60, 700, 440) + _panel(c, 1, k2, 580, 760, 440)
    css = ('.cph{position:absolute;background:#f3eee2;padding:14px;box-shadow:0 24px 50px rgba(0,0,0,.6)}'
           '.phi{width:100%;height:100%;background-size:cover;background-position:50% 25%;filter:grayscale(1) sepia(.35)}')
    js = f'tl.fromTo("#{u}-c0",{{x:-200,opacity:0}},{{x:0,opacity:1,duration:.4,ease:"power3.out"}},{c.t0:.3f});\n'
    js += f'tl.fromTo("#{u}-c1",{{x:200,opacity:0}},{{x:0,opacity:1,duration:.4,ease:"power3.out"}},{c.t0 + 0.35:.3f});\n'
    th1, tj1 = nametag(c, 0, t1, x=120, top=440, at=c.t0 + 0.3)
    th2, tj2 = nametag(c, 1, t2, right=0, top=560, at=c.t0 + 0.7)
    return R(h + th1 + th2, css=css, js=js + tj1 + tj2, focus=('28% 50%', '72% 52%'), bgc='#101014')


@tag('year')
def s_year(c, a):
    big, sub = ((a + ['', ''])[:2])
    u = c.uid
    h = bg('blood') + f'<div class="yb" id="{u}-y">{esc(big)}</div><div class="ys" id="{u}-s">{esc(sub)}</div>'
    css = ('.yb{position:absolute;left:120px;right:192px;top:460px;text-align:center;font:400 230px/1 Oswald,sans-serif;color:#ffd27a}'
           '.ys{position:absolute;left:120px;right:192px;top:730px;text-align:center;font:400 96px/1.05 Oswald,sans-serif;color:#fff;text-transform:uppercase}')
    js = slam(f'#{u}-y', c.t0 + 0.08) + slam(f'#{u}-s', c.t0 + 0.45)
    c.sfx += [(c.t0 + 0.08, 'impact'), (c.t0 + 0.45, 'thump')]
    return R(h, css=css, js=js, focus=('50% 33%',), fx=[('flash', c.t0 + 0.3, .45)], bgc='#5a0806')


@tag('stamp')
def s_stamp(c, a):
    text = (a + [''])[0]
    u = c.uid
    h = bg('paper') + '<div class="sp-l"></div>' + stamp_html(f'{u}-st', text, 720, '#c0201a')
    css = '.sp-l{position:absolute;left:180px;top:420px;width:720px;height:900px;background:repeating-linear-gradient(#0000 0 58px,rgba(60,40,20,.25) 58px 62px)}'
    t = c.t0 + 0.25
    js = slam(f'#{u}-st', t, -6)
    c.sfx += [(t + 0.2, 'impact'), (t + 0.2, 'thump')]
    return R(h, css=css, js=js, focus=('50% 42%',), fx=[('shake', t + 0.2, 5, 12)], bgc='#c9b088')


@tag('route')
def s_route(c, a):
    p1, p2, way = ((a + ['', '', ''])[:3])
    u = c.uid
    if way == 'south':   # from the top (p1) down to p2
        h = (bg('paper') + f'<svg viewBox="0 0 1080 1920" style="position:absolute;inset:0"><path id="{u}-ln" d="M420 560 Q760 700 600 960" fill="none" stroke="#b3261e" stroke-width="12" stroke-dasharray="560" stroke-dashoffset="560" stroke-linecap="round"/>'
             '<circle cx="420" cy="560" r="22" fill="#1a1210"/><circle cx="600" cy="960" r="22" fill="#1a1210"/></svg>'
             f'<div class="rl" style="left:150px;top:460px">{esc(p1)}</div><div class="rl" style="left:250px;top:940px">{esc(p2)}</div>')
        css = '.rl{position:absolute;font:800 60px/1 Inter,sans-serif;color:#1a1210;letter-spacing:.06em}'
        js = f'tl.fromTo("#{u}-ln",{{strokeDashoffset:560}},{{strokeDashoffset:0,duration:{min(1.6, c.d - .2):.3f},ease:"power2.inOut"}},{c.t0 + .1:.3f});\n'
        return R(h, css=css, js=js, focus=('50% 42%',), bgc='#c9b088')
    if way == 'north':   # from the bottom (p1) up to p2, all above the captions
        h = (bg('paper') + f'<svg viewBox="0 0 1080 1920" style="position:absolute;inset:0"><path id="{u}-ln" d="M640 960 Q300 820 420 560" fill="none" stroke="#b3261e" stroke-width="12" stroke-dasharray="560" stroke-dashoffset="560" stroke-linecap="round"/>'
             '<circle cx="640" cy="960" r="22" fill="#1a1210"/><circle cx="420" cy="560" r="22" fill="#1a1210"/></svg>'
             f'<div class="rl" style="left:680px;top:900px">{esc(p1)}</div><div class="rl" style="left:200px;top:450px">{esc(p2)}</div>')
        css = '.rl{position:absolute;font:800 60px/1 Inter,sans-serif;color:#1a1210;letter-spacing:.04em}'
        js = f'tl.fromTo("#{u}-ln",{{strokeDashoffset:560}},{{strokeDashoffset:0,duration:{min(1.6, c.d - .2):.3f},ease:"power2.inOut"}},{c.t0 + .1:.3f});\n'
        return R(h, css=css, js=js, focus=('50% 42%',), bgc='#c9b088')
    h = (bg('paper') + f'<svg viewBox="0 0 1080 1920" style="position:absolute;inset:0"><path id="{u}-ln" d="M260 1300 Q540 700 820 560" fill="none" stroke="#b3261e" stroke-width="12" stroke-dasharray="1100" stroke-dashoffset="1100" stroke-linecap="round"/>'
         f'<circle cx="260" cy="1300" r="22" fill="#1a1210"/><circle cx="820" cy="560" r="22" fill="#1a1210"/></svg>'
         f'<div class="rl" style="left:120px;top:1340px">{esc(p1)}</div><div class="rl" style="left:560px;top:430px">{esc(p2)}</div>')
    css = '.rl{position:absolute;font:800 44px/1 Inter,sans-serif;color:#1a1210;letter-spacing:.06em}'
    js = f'tl.fromTo("#{u}-ln",{{strokeDashoffset:1100}},{{strokeDashoffset:0,duration:{min(1.6, c.d - .2):.3f},ease:"power2.inOut"}},{c.t0 + .1:.3f});\n'
    return R(h, css=css, js=js, focus=('50% 50%',), bgc='#c9b088')


@tag('movie')
def s_movie(c, a):
    title, sub, also = ((a + ['', '', ''])[:3])
    u = c.uid
    holes = ''.join(f'<i style="top:{y}px"></i>' for y in range(0, 1920, 90))
    h = (bg('ink') + f'<div class="fs l">{holes}</div><div class="fs r">{holes}</div>'
         + f'<div class="mw" id="{u}-w">{esc(c.words.get("watch", "WATCH"))}</div><div class="mt" id="{u}-t" style="font-size:{190 if len(title) < 8 else 1500 // len(title)}px">{esc(title)}</div>'
         + f'<div class="ms" id="{u}-s">{esc(sub)}</div><div class="ma" id="{u}-a">{esc(also)}</div>')
    css = ('.fs{position:absolute;top:0;width:70px;height:1920px;background:#050506}.fs.l{left:0}.fs.r{right:0}'
           '.fs i{position:absolute;left:18px;width:34px;height:50px;border-radius:6px;background:#2a2a30}'
           '.mw,.mt,.ms,.ma{position:absolute;left:120px;right:192px;text-align:center}'
           '.mw{top:440px;font:800 40px/1 Inter,sans-serif;color:#ffd400;letter-spacing:.14em}'
           '.mt{top:520px;white-space:nowrap;font:400 190px/1.1 Oswald,sans-serif;color:#fff}'
           '.ms{top:740px;font:800 52px/1.1 Inter,sans-serif;color:#fff}'
           '.ma{top:860px;font:700 38px/1.2 Inter,sans-serif;color:#c9c9d0}')
    js = blur_in(f'#{u}-w', c.t0 + .05) + slam(f'#{u}-t', c.t0 + .2) + blur_in(f'#{u}-s', c.t0 + .55) + blur_in(f'#{u}-a', c.t0 + .8)
    c.sfx += [(c.t0 + .4, 'impact')]
    return R(h, css=css, js=js, focus=('50% 33%',), bgc='#101014')


# ---- 1909-1910: court, prison, the mother's gift ------------------------------------------------------
BARS = ''.join(f'<div class="bar" style="left:{x}px"></div>' for x in range(-20, 1100, 150))
BAR_CSS = '.bar{position:absolute;top:0;width:34px;height:1920px;background:linear-gradient(90deg,#0b0c10,#3a3f4c 45%,#0b0c10);box-shadow:8px 0 20px rgba(0,0,0,.6)}'


@tag('court')
def s_court(c, a):
    mode = (a + [''])[0] or 'stand'
    u = c.uid
    judges = ''.join(mfig(f'{u}-j{k}', 100 + k * 300, 470, 280, 'judge') for k in range(3))
    h = (bg('wood') + judges + '<div class="bench"></div>'
         + mfig(f'{u}-d', 360, 1180, 360, 'prisoner', 'raise' if mode == 'speak' else 'stand'))
    css = ('.bench{position:absolute;left:40px;top:760px;width:1000px;height:200px;background:linear-gradient(#6a4224,#3a2412);border-top:14px solid #2a1808;box-shadow:0 20px 40px rgba(0,0,0,.6)}')
    js = ''
    fx = []
    if mode == 'speak':
        js += f'tl.fromTo("#{u}-d-svg-arm",{{rotation:60,svgOrigin:"205 190"}},{{rotation:0,svgOrigin:"205 190",duration:.35,ease:"power3.out"}},{c.t0 + .3:.3f});\n'
        js += f'tl.fromTo("#{u}-j1",{{y:0}},{{y:-14,duration:.3,ease:"power2.out"}},{c.t0 + .6:.3f});\n'
    if mode == 'sentence':
        h += '<div class="gv" id="' + u + '-gv"></div>'
        t = hit_time(c, .5)
        css += '.gv{position:absolute;left:520px;top:620px;width:150px;height:60px;background:#3a2412;border-radius:10px;transform-origin:100% 50%}'
        js += f'tl.fromTo("#{u}-gv",{{rotation:-50,y:-60}},{{rotation:0,y:120,duration:.18,ease:"power4.in"}},{t - 0.18:.3f});\n'
        c.sfx += [(t, 'impact'), (t, 'hit')]
        fx = [('flash', t, .85), ('shake', t, 7, 16)]
        h += f'<div id="{u}-red" style="position:absolute;inset:0;background:radial-gradient(ellipse at 50% 40%,rgba(180,20,20,0),rgba(150,0,0,.55));opacity:0"></div>'
        js += f'tl.fromTo("#{u}-red",{{opacity:0}},{{opacity:1,duration:.3}},{t:.3f});\n'
    th, tj = nametag(c, 0, (a + ['', ''])[1], right=0, top=980 - 120, at=c.t0 + 0.4)
    return R(h + th, css=css, js=js + tj, focus=('50% 33%', '50% 72%'), fx=fx, bgc='#3a2414')


@tag('prison')
def s_prison(c, a):
    mode = (a + [''])[0] or 'write'
    u = c.uid
    h = bg('cell') + '<div class="win"><i></i></div><div class="floor"></div><div class="beam"></div>'
    js = ''
    if mode == 'write':
        h += mfig(f'{u}-p', 330, 800, 420, 'prisoner', 'sit')
        js += f'tl.fromTo("#{u}-p-svg-arm",{{rotation:-6,svgOrigin:"200 210"}},{{rotation:6,svgOrigin:"200 210",duration:.3,yoyo:true,repeat:{max(1, int(c.d / .3))},ease:"sine.inOut"}},{c.t0:.3f});\n'
    h += '<div class="desk"></div><div class="paper"></div>'
    h += f'<div class="bars" id="{u}-bars">{BARS}</div>'
    css = (BAR_CSS + '.bars{position:absolute;left:-60px;top:0;width:1200px;height:1920px;opacity:.85}'
           '.win{position:absolute;left:640px;top:380px;width:200px;height:240px;background:#0d1a33;border:14px solid #2a2d35}'
           '.win i{position:absolute;left:70px;top:40px;width:80px;height:80px;border-radius:50%;background:#e8eef8;box-shadow:0 0 40px #9fb8e0}'
           '.beam{position:absolute;left:380px;top:560px;width:520px;height:1100px;background:linear-gradient(160deg,rgba(200,220,255,.22),rgba(200,220,255,0) 70%);transform:skewX(-14deg)}'
           '.floor{position:absolute;left:0;top:1400px;width:1080px;height:520px;background:linear-gradient(#2a2d35,#121318)}'
           '.desk{position:absolute;left:230px;top:1290px;width:620px;height:180px;background:linear-gradient(#5a3820 0 22%,#3a2412 22%);box-shadow:0 20px 30px rgba(0,0,0,.5)}'
           '.paper{position:absolute;left:400px;top:1270px;width:260px;height:24px;background:#efe6cf;transform:skewX(-30deg)}')
    js += f'tl.fromTo("#{u}-bars",{{x:-40}},{{x:40,duration:{c.d:.3f},ease:"none"}},{c.t0:.3f});\n'
    th, tj = nametag(c, 0, (a + ['', ''])[1], x=120, top=440)
    return R(h + th, css=css, js=js + tj, focus=('50% 62%', '72% 26%'), bgc='#1a1d26')


@tag('visitors')
def s_visitors(c, a):
    u = c.uid
    h = (bg('cell') + mfig(f'{u}-p', 40, 760, 400, 'prisoner') + '<div class="wall"></div>'
         + f'<div class="bars2">{BARS}</div>'
         + f'<div id="{u}-gs" style="position:absolute;inset:0">' + mfig(f'{u}-g1', 520, 720, 400, 'guard', 'hand') + mfig(f'{u}-g2', 760, 800, 360, 'guard') + '</div>')
    css = BAR_CSS + '.bars2{position:absolute;left:470px;top:0;width:150px;height:1920px;overflow:hidden}.bars2 .bar{left:40px !important}.bars2 .bar~.bar{display:none}.wall{position:absolute;left:0;top:1340px;width:1080px;height:600px;background:#121318}'
    js = f'tl.fromTo("#{u}-gs",{{x:300}},{{x:0,duration:.7,ease:"power3.out"}},{c.t0 + .05:.3f});\n'
    js += f'tl.fromTo("#{u}-g1-svg-arm",{{rotation:20,svgOrigin:"200 190"}},{{rotation:0,svgOrigin:"200 190",duration:.4,ease:"power2.out"}},{c.t0 + .6:.3f});\n'
    th, tj = nametag(c, 0, (a + [''])[0], x=120, top=520)
    c.sfx.append((c.t0 + .1, 'whoosh'))
    return R(h + th, css=css, js=js + tj, focus=('70% 46%', '25% 46%'), bgc='#1a1d26')


@tag('handprint')
def s_handprint(c, a):
    """Ahn Jung-geun's left palm print (大韓國人), the photo the user gave (photo key ahn_hand). The ring finger is short:
    he cut off its top joint in the 1909 pact. `handprint:ring` circles that finger. Without the photo, a drawn palm."""
    u = c.uid
    try:
        src = c.photo('ahn_hand')
    except SystemExit:
        src = None
    if src is None:
        strokes = ('<svg viewBox="0 0 1080 1920" style="position:absolute;inset:0"><g fill="none" stroke="#141010" stroke-linecap="round">'
                   f'<path id="{u}-b1" d="M260 470 Q300 620 250 820" stroke-width="34" stroke-dasharray="420" stroke-dashoffset="420"/>'
                   f'<path id="{u}-b2" d="M200 560 L330 540" stroke-width="26" stroke-dasharray="160" stroke-dashoffset="160"/>'
                   f'<path id="{u}-b3" d="M210 700 Q270 690 330 720" stroke-width="26" stroke-dasharray="160" stroke-dashoffset="160"/></g></svg>')
        h = bg('paper') + '<div class="hp-paper"></div>' + strokes + M.palm(f'{u}-palm')
        css = '.hp-paper{position:absolute;left:150px;top:380px;width:780px;height:1180px;background:#f3e9cf;box-shadow:0 30px 60px rgba(0,0,0,.4)}'
        t = c.t0 + min(1.0, c.d * .5)
        js = ''
        for k, (dl, du) in enumerate(((0.05, .45), (.4, .25), (.6, .25))):
            js += f'tl.to("#{u}-b{k + 1}",{{strokeDashoffset:0,duration:{du},ease:"power2.out"}},{c.t0 + dl:.3f});\n'
        js += f'tl.fromTo("#{u}-palm",{{opacity:0,scale:1.35}},{{opacity:1,scale:1,duration:.16,ease:"power4.in"}},{t:.3f});\n'
        c.sfx += [(c.t0 + .05, 'crackle', 0.5), (t + .16, 'thump'), (t + .16, 'impact')]
        return R(h, css=css, js=js, focus=('50% 45%',), fx=[('shake', t + .16, 4, 8)], bgc='#c9b088')
    # photo: 750x1282, ring fingertip at 36.8% / 32% of the print
    L, T, W = 150, 300, 780
    H = round(W * 1282 / 750)
    rx, ry = L + 0.368 * W, T + 0.32 * H
    ring = 'ring' in a
    h = (bg('paper') + f'<div class="hp-card" id="{u}-card"><div class="hp-img" style="background-image:url({src})"></div></div>')
    if ring:
        h += (f'<svg viewBox="0 0 1080 1920" style="position:absolute;inset:0"><ellipse id="{u}-ring" cx="{rx:.0f}" cy="{ry + 10:.0f}" rx="74" ry="96" '
              f'fill="none" stroke="#c8102e" stroke-width="10" stroke-dasharray="560" stroke-dashoffset="560" '
              f'transform="rotate(-8 {rx:.0f} {ry:.0f})"/></svg>')
    css = (f'.hp-card{{position:absolute;left:{L}px;top:{T}px;width:{W}px;height:{H}px;background:#f1e8d0;'
           'box-shadow:0 30px 60px rgba(0,0,0,.45)}'
           '.hp-img{position:absolute;inset:0;background-size:100% 100%;mix-blend-mode:multiply;filter:grayscale(1) contrast(1.08)}')
    t = c.t0 + min(0.25, c.d * .15)
    js = f'tl.fromTo("#{u}-card",{{opacity:0,scale:1.22}},{{opacity:1,scale:1,duration:.18,ease:"power4.in"}},{t:.3f});\n'
    c.sfx += [(t + .18, 'thump'), (t + .18, 'impact')]
    if ring:
        js += f'tl.to("#{u}-ring",{{strokeDashoffset:0,duration:.45,ease:"power2.out"}},{t + .55:.3f});\n'
        c.sfx.append((t + .55, 'whoosh'))
    focus = (f'{rx / 10.8:.0f}% {ry / 19.2:.0f}%', '50% 40%')
    return R(h, css=css, js=js, focus=focus, fx=[('shake', t + .18, 4, 8)], bgc='#c9b088')


@tag('doc')
def s_doc(c, a):
    title, mode = ((a + ['', ''])[:2])
    u = c.uid
    cjk = any(ord(ch) > 0x2E80 for ch in title)
    if cjk:
        cols = ''.join(f'<div class="vl" id="{u}-v{k}" style="height:{[520, 520, 520, 360, 140][k]}px"></div>' for k in range(5))
        h = bg('hall') + f'<div class="ms"><div class="mh">{esc(title)}</div>{cols}<div class="brush" id="{u}-br"></div></div>'
        css = ('.ms{position:absolute;left:200px;top:440px;width:680px;height:880px;background:#f3e6c6;border:6px solid #8a6a48;display:flex;flex-direction:row-reverse;gap:46px;padding:50px 60px;box-shadow:0 30px 60px rgba(0,0,0,.6)}'
               '.mh{font:400 110px/1.1 HanjaEP,serif;writing-mode:vertical-rl;color:#1a1210}'
               '.vl{width:14px;background:repeating-linear-gradient(#2a201a 0 34px,transparent 34px 46px);opacity:.75;transform-origin:50% 0}'
               '.brush{position:absolute;left:300px;top:610px;width:16px;height:220px;background:#3a2a1a;border-radius:8px;transform:rotate(18deg)}')
        js = ''
        for k in range(5):
            js += f'tl.fromTo("#{u}-v{k}",{{scaleY:0}},{{scaleY:1,duration:.35,ease:"power1.out"}},{c.t0 + .15 + k * .3:.3f});\n'
        js += f'tl.fromTo("#{u}-br",{{y:-300,opacity:1}},{{y:0,opacity:1,duration:{0.15 + 5 * .3:.3f},ease:"none"}},{c.t0 + .15:.3f});\n'
        return R(h, css=css, js=js, focus=('62% 33%', '40% 50%'), bgc='#3a120a')
    rows = 15 if mode == 'list' else 10 if mode == 'list10' else 8
    items = ''.join(f'<div class="dl" id="{u}-r{k}"><b>{k + 1}.</b><i style="width:{220 + (k * 137) % 300}px"></i></div>' for k in range(rows))
    h = bg('paper') + f'<div class="dp"><div class="dt" id="{u}-t">{esc(title)}</div>{items}</div>'
    css = ('.dp{position:absolute;left:170px;top:400px;width:740px;height:1300px;background:#f6f0e0;box-shadow:0 30px 60px rgba(0,0,0,.4);padding:50px 60px;font:700 30px/1 "Courier New",monospace;color:#2a2420}'
           '.dt{font:400 84px/1 Oswald,sans-serif;color:#b3261e;margin-bottom:30px}'
           '.dl{height:44px;display:flex;align-items:center;gap:20px}.dl i{display:block;height:12px;background:#4a4440;opacity:.55}')
    js = slam(f'#{u}-t', c.t0 + .05)
    step = min(.14, (c.d - .6) / rows)
    for k in range(rows):
        js += f'tl.fromTo("#{u}-r{k}",{{opacity:0,x:-20}},{{opacity:1,x:0,duration:.06}},{c.t0 + .35 + k * step:.3f});\n'
        c.sfx.append((c.t0 + .35 + k * step, 'tick'))
    return R(h, css=css, js=js, focus=('40% 30%', '45% 55%'), bgc='#c9b088')


@tag('robe')
def s_robe(c, a):
    mode = (a + [''])[0] or 'sew'
    u = c.uid
    if mode == 'sew':
        h = (bg('lamp') + '<div class="lampg"></div>' + mfig(f'{u}-m', 300, 760, 520, 'mother', 'sit')
             + '<div class="cloth"></div>')
        css = ('.lampg{position:absolute;left:640px;top:420px;width:300px;height:300px;border-radius:50%;background:radial-gradient(circle,#fff3c0,rgba(255,200,100,0) 70%)}'
               '.cloth{position:absolute;left:330px;top:1290px;width:460px;height:150px;background:#f6f2ea;border-radius:18px;transform:skewX(-10deg);box-shadow:0 10px 20px rgba(0,0,0,.3)}')
        js = f'tl.fromTo("#{u}-m-svg-arm",{{rotation:-10,svgOrigin:"200 200"}},{{rotation:10,svgOrigin:"200 200",duration:.32,yoyo:true,repeat:{max(1, int(c.d / .32))},ease:"sine.inOut"}},{c.t0:.3f});\n'
        th, tj = nametag(c, 0, (a + ['', ''])[1], x=120, top=440)
        return R(h + th, css=css, js=js + tj, focus=('56% 58%', '50% 40%'), bgc='#a8621f')
    h = (bg('lamp') + '<div class="tray" id="' + u + '-tr"><div class="fold f1"></div><div class="fold f2"></div><div class="fold f3"></div><div class="git"></div><div class="dj"></div><div class="gr g1"></div><div class="gr g2"></div></div>')
    css = ('.tray{position:absolute;left:190px;top:700px;width:700px;height:460px;background:#4a2e18;border-radius:14px;box-shadow:0 40px 60px rgba(0,0,0,.6)}'
           '.fold{position:absolute;left:70px;width:560px;background:#f6f2ea;border-radius:8px;box-shadow:0 6px 0 #d8d2c6}'
           '.f1{top:60px;height:110px}.f2{top:170px;height:110px}.f3{top:280px;height:110px}'
           '.git{position:absolute;left:180px;top:40px;width:70px;height:330px;background:#e4ddd0;border:3px solid #c9c1b2;transform:rotate(-28deg);transform-origin:50% 0}'
           '.dj{position:absolute;left:180px;top:40px;width:22px;height:330px;background:#fff;transform:rotate(-28deg);transform-origin:50% 0}'
           '.gr{position:absolute;top:220px;width:26px;height:230px;background:#f6f2ea;border:2px solid #d8d2c6;border-radius:6px}.g1{left:330px;transform:rotate(6deg)}.g2{left:370px;height:190px;transform:rotate(-4deg)}')
    js = f'tl.fromTo("#{u}-tr",{{y:160,opacity:0}},{{y:0,opacity:1,duration:.6,ease:"power3.out"}},{c.t0 + .05:.3f});\n'
    th, tj = nametag(c, 0, (a + ['', ''])[1], x=120, top=440)
    return R(h + th, css=css, js=js + tj, focus=('50% 48%',), fx=[('leak', c.t0, min(2.2, c.d))], bgc='#a8621f')


@tag('gallows')
def s_gallows(c, a):
    u = c.uid
    h = (bg('cell', 'filter:brightness(.7)') + '<div class="beamw"></div>'
         + f'<svg id="{u}-rope" viewBox="0 0 200 900" style="position:absolute;left:440px;top:380px;width:200px;height:900px;transform-origin:50% 0">'
         + '<line x1="100" y1="0" x2="100" y2="620" stroke="#a88a5a" stroke-width="14"/><ellipse cx="100" cy="700" rx="70" ry="90" fill="none" stroke="#a88a5a" stroke-width="14"/></svg>'
         + f'<div class="trap l" id="{u}-tl"></div><div class="trap r" id="{u}-tr"></div>')
    t = hit_time(c, .55)
    css = ('.beamw{position:absolute;left:120px;top:340px;width:840px;height:60px;background:#3a2412;box-shadow:0 20px 30px rgba(0,0,0,.6)}'
           '.trap{position:absolute;top:1420px;width:300px;height:40px;background:#4a2e18}.trap.l{left:240px;transform-origin:0 50%}.trap.r{left:540px;transform-origin:100% 50%}')
    js = f'tl.fromTo("#{u}-rope",{{rotation:-4}},{{rotation:4,duration:.6,yoyo:true,repeat:{max(1, int((t - c.t0) / .6))},ease:"sine.inOut"}},{c.t0:.3f});\n'
    js += f'tl.fromTo("#{u}-tl",{{rotation:0}},{{rotation:80,duration:.2,ease:"power3.in"}},{t:.3f});\n'
    js += f'tl.fromTo("#{u}-tr",{{rotation:0}},{{rotation:-80,duration:.2,ease:"power3.in"}},{t:.3f});\n'
    c.sfx += [(t, 'impact'), (t + .05, 'hit')]
    return R(h, css=css, js=js, focus=('50% 40%',), fx=[('flash', t, .8), ('shake', t, 8, 18)], bgc='#1a1d26')


@tag('banquet')
def s_banquet(c, a):
    u = c.uid
    men = ''.join(mfig(f'{u}-m{k}', 20 + k * 210, 820 + (k % 2) * 30, 300, 'suit', 'toast') for k in range(5))
    h = bg('lamp') + '<div class="lamps"><i></i><i></i><i></i></div>' + men + '<div class="table"></div>'
    css = ('.lamps i{position:absolute;top:400px;width:120px;height:120px;border-radius:50%;background:radial-gradient(circle,#fff3c0,rgba(255,200,100,0) 70%)}'
           '.lamps i:nth-child(1){left:140px}.lamps i:nth-child(2){left:480px}.lamps i:nth-child(3){left:820px}'
           '.table{position:absolute;left:0;top:1230px;width:1080px;height:120px;background:#f3ead8;box-shadow:0 40px 0 #4a2e18}')
    t = c.t0 + min(.8, c.d * .4)
    js = ''
    for k in range(5):
        js += f'tl.fromTo("#{u}-m{k}-svg-arm",{{rotation:50,svgOrigin:"205 190"}},{{rotation:0,svgOrigin:"205 190",duration:.3,ease:"back.out(2)"}},{t + k * .05:.3f});\n'
    c.sfx += [(t + .3, 'tick'), (t + .36, 'tick'), (t + .42, 'tick')]
    return R(h, css=css, js=js, focus=('50% 50%',), bgc='#a8621f')


@tag('dig')
def s_dig(c, a):
    u = c.uid
    dirt = ''.join(f'<i id="{u}-d{k}" style="left:{560 + k * 26}px;top:1300px"></i>' for k in range(8))
    h = (bg('night') + '<div class="gr"></div>' + f'<div class="pit" id="{u}-pit"></div>'
         + f'<div class="shv" id="{u}-sh"><div class="hd"></div><div class="bl"></div></div><div class="dirt">{dirt}</div>')
    css = ('.gr{position:absolute;left:0;top:1260px;width:1080px;height:660px;background:linear-gradient(#3a2a1a,#140c06)}'
           '.pit{position:absolute;left:300px;top:1290px;width:480px;height:160px;border-radius:50%;background:#050302;transform-origin:50% 50%}'
           '.shv{position:absolute;left:640px;top:640px;width:30px;height:700px;transform-origin:50% 100%}'
           '.shv .hd{position:absolute;left:0;top:0;width:30px;height:560px;background:#6a4a2a;border-radius:10px}'
           '.shv .bl{position:absolute;left:-50px;top:540px;width:130px;height:170px;background:#7a8090;border-radius:0 0 60px 60px}'
           '.dirt i{position:absolute;width:26px;height:26px;border-radius:50%;background:#5a3a1a}')
    js = f'tl.fromTo("#{u}-pit",{{scale:.3}},{{scale:1,duration:{c.d:.3f},ease:"power1.out"}},{c.t0:.3f});\n'
    n = max(1, int(c.d / .7))
    js += f'tl.fromTo("#{u}-sh",{{rotation:-20}},{{rotation:15,duration:.35,yoyo:true,repeat:{2 * n - 1},ease:"power2.inOut"}},{c.t0:.3f});\n'
    for k in range(8):
        js += f'tl.fromTo("#{u}-d{k}",{{x:0,y:0,opacity:1}},{{x:{80 + k * 30},y:{-300 - (k % 3) * 80},opacity:0,duration:.6,ease:"power2.out"}},{c.t0 + .35 + (k % 4) * .1:.3f});\n'
        if k % 3 == 0:
            c.sfx.append((c.t0 + .35 + (k % 4) * .1, 'crackle', 0.3))
    return R(h, css=css, js=js, focus=('50% 70%',), bgc='#060a1c')


# ---- more Joseon people and places (Prince Sado EP 4-5, King Danjong) ---------------------------------
CH = dict(
    boyking=dict(role='king', hat='ikseon', k=.72), jeongjo=dict(role='king', hat='ikseon'),
    uncle=dict(role='uncle', hat='gat', beard=True), minister=dict(role='red', hat='samo', beard=True, white=True),
    servant=dict(role='servant', hat='gat'), maid=dict(role='lady', hat='lady'), nain=dict(role='lady', hat='child'), eunuch=dict(role='green', hat='samo'),
    oldking=dict(role='king', hat='ikseon', beard=True), prince2=dict(role='prince', hat='ikseon'),
    admiral=dict(role='blue', hat='gat', beard=True), chenlin=dict(role='red', hat='samo', beard=True),
    nephew=dict(role='green', hat='gat'), sailor=dict(role='servant', hat='gat'),
    rival=dict(role='green', hat='gat', beard=True), spy=dict(role='uncle', hat='gat'),
)


def chfig(uid, x, y, w, key, extra='', **kw):
    d = {k: v for k, v in CH[key].items() if k not in ('k', 'white')}
    d.update(kw)
    s = fig(uid, x, y, w, extra, **d)
    return s.replace('#141010', '#d9d4ca') if CH[key].get('white') else s


def backdrop(name):
    """hall, dark, night, warm ... or throne (screen and a red royal seat), room (paper doors, lamp light), gate (night, a house door)."""
    if name == 'throne':
        return (screen_bg(.2) + '<div style="position:absolute;left:250px;top:700px;width:580px;height:760px;background:#7a1612;border:16px solid #c9a227;border-radius:40px 40px 0 0"></div>'
                '<div style="position:absolute;left:190px;top:1400px;width:700px;height:120px;background:#5a0f0c;border-top:14px solid #c9a227"></div>')
    if name == 'room':
        return (bg('lamp') + ''.join(f'<div style="position:absolute;left:{x}px;top:420px;width:340px;opacity:.75">{J.paper_door(340, 900, True)}</div>' for x in (-20, 370, 760))
                + '<div style="position:absolute;left:0;top:1320px;width:1080px;height:600px;background:linear-gradient(#6a4224,#1a0c04)"></div>')
    if name == 'gate':
        return (bg('night') + '<div style="position:absolute;left:760px;top:330px;width:170px;height:170px;border-radius:50%;background:#e8eef8;box-shadow:0 0 70px #9fb8e0"></div>'
                '<div style="position:absolute;left:170px;top:700px;width:740px;height:760px;background:#3a2614"></div>'
                f'<div style="position:absolute;left:300px;top:780px;width:480px">{J.paper_door(480, 680, True)}</div>'
                f'<div style="position:absolute;left:-60px;top:520px;width:1200px">{ROOF.format(cls="gt-roof", fill="#0a0d18")}</div>'
                '<div style="position:absolute;left:0;top:1440px;width:1080px;height:500px;background:#0a0d18"></div>')
    if name in ('deck', 'deckdawn'):
        return (bg('dawn' if name == 'deckdawn' else 'dark') + '<div style="position:absolute;left:-60px;top:980px;width:1200px;height:300px;background:linear-gradient(#24486a,#0c1c2c)"></div>'
                + ''.join(f'<div style="position:absolute;left:{x}px;top:{300 + (x * 7) % 200}px;width:{160 + x % 90}px;height:{160 + x % 90}px;border-radius:50%;'
                          'background:radial-gradient(circle,rgba(60,50,50,.55),rgba(60,50,50,0) 70%)"></div>' for x in (40, 380, 700))
                + '<div style="position:absolute;left:0;top:1260px;width:1080px;height:700px;background:linear-gradient(#5a3a1e,#22140a)"></div>'
                '<div style="position:absolute;left:0;top:1240px;width:1080px;height:34px;background:#3a2410"></div>')
    return bg(name or 'dark')


@tag('who')
def s_who(c, a):
    """who:key|pose|mood|tag|backdrop - one person from CH."""
    key, pose, mood, tagarg, bd = ((a + [''] * 5)[:5])
    pose, mood = pose or 'stand', mood or 'calm'
    w = int(460 * CH[key].get('k', 1.0))
    u = c.uid
    hgt = w * 610 / 380
    top = int(1300 - .62 * hgt) if pose == 'kneel' else int(790 - .2 * hgt + (120 if w < 400 else 0))
    h = backdrop(bd) + chfig(f'{u}-w', 540 - w // 2, top, w, key, pose=pose, mood=mood)
    js = f'tl.fromTo("#{u}-w",{{y:40}},{{y:0,duration:.5,ease:"power3.out"}},{c.t0:.3f});\n'
    if pose in ('shout', 'point'):
        js += arm_wobble(f'#{u}-w-svg-arm', c.t0 + .1, 5, 8)
    th, tj = nametag(c, 0, tagarg, x=120, top=440)
    fy = (top + (.55 if pose == 'kneel' else .22) * hgt) / 19.2
    css = '.gt-roof{width:1200px}'
    return R(h + th, css=css, js=js + tj, focus=(f'50% {fy:.0f}%',), bgc='#140a08')


@tag('duo')
def s_duo(c, a):
    """duo:key1|key2|tag1|tag2|backdrop|mode - two people facing each other. mode letter: key1 hands key2 a letter."""
    k1, k2, t1, t2, bd, mode = ((a + [''] * 6)[:6])
    u = c.uid
    w1, w2 = int(430 * CH[k1].get('k', 1.0)), int(430 * CH[k2].get('k', 1.0))
    y1, y2 = int(740 + (430 - w1) * 1.6), int(740 + (430 - w2) * 1.6)
    h = backdrop(bd) + chfig(f'{u}-a', 60 + (430 - w1) // 2, y1, w1, k1, look=1) + chfig(f'{u}-b', 590 + (430 - w2) // 2, y2, w2, k2, look=-1)
    js = f'tl.fromTo("#{u}-a",{{x:-160}},{{x:0,duration:.5,ease:"power3.out"}},{c.t0:.3f});\n'
    js += f'tl.fromTo("#{u}-b",{{x:160}},{{x:0,duration:.5,ease:"power3.out"}},{c.t0 + .1:.3f});\n'
    if mode == 'letter':
        h += (f'<div id="{u}-lt" style="position:absolute;left:350px;top:930px;width:190px;height:120px;background:#f3e6c6;border:4px solid #8a6a48;box-shadow:0 12px 24px rgba(0,0,0,.5)">'
              '<div style="position:absolute;left:80px;top:0;width:26px;height:112px;background:#c0201a"></div></div>')
        js += f'tl.fromTo("#{u}-lt",{{x:-60,rotation:-10}},{{x:130,rotation:4,duration:{min(1.2, c.d * .7):.3f},ease:"power2.inOut"}},{c.t0 + .25:.3f});\n'
        c.sfx.append((c.t0 + .3, 'whoosh'))
    h1, j1 = nametag(c, 0, t1, x=120, top=430, at=c.t0 + .25)
    h2, j2 = nametag(c, 1, t2, right=0, top=560, at=c.t0 + .6)
    foc = ('50% 51%',) if mode == 'letter' else ('26% 47%', '74% 47%')
    return R(h + h1 + h2, css='.gt-roof{width:1200px}', js=js + j1 + j2, focus=foc, bgc='#140a08')


@tag('burn')
def s_burn(c, a):
    """A pile of silk robes on fire."""
    u = c.uid
    robes = ''.join(f'<path d="M{330 + k * 70} {800 - k * 46} l150 -30 l150 30 l70 130 l-60 30 l-40 -60 l0 130 l-240 0 l0 -130 l-40 60 l-60 -30 z" fill="{col}" stroke="#0008" stroke-width="6" transform="rotate({-12 + k * 11} 520 850)"/>'
                    for k, col in enumerate(('#22346e', '#8e1b1b', '#ece6d8', '#2f5f8a')))
    fl = ''
    js = ''
    for k in range(9):
        x, s = 230 + k * 72, .8 + (k * 37 % 50) / 60
        fl += (f'<svg id="{u}-f{k}" viewBox="0 0 100 200" style="position:absolute;left:{x - 40}px;top:{int(1235 - 230 * s)}px;width:{int(115 * s)}px;transform-origin:50% 100%">'
               '<path d="M50 0 Q92 80 88 140 Q84 198 50 198 Q16 198 12 140 Q10 90 34 66 Q40 92 50 0 Z" fill="#ff7a1a"/><path d="M50 70 Q74 120 70 160 Q66 196 50 196 Q34 196 30 160 Q30 124 50 70 Z" fill="#ffe08a"/></svg>')
        js += f'tl.fromTo("#{u}-f{k}",{{scaleY:.75,skewX:{-6 + k % 3 * 4}}},{{scaleY:1.2,skewX:{6 - k % 3 * 4},duration:{.22 + (k % 4) * .05:.2f},yoyo:true,repeat:{max(1, int(c.d / .24))},ease:"sine.inOut"}},{c.t0:.3f});\n'
    h = (bg('night', 'filter:brightness(.6)') + f'<div id="{u}-gl" style="position:absolute;left:40px;top:560px;width:1000px;height:900px;border-radius:50%;background:radial-gradient(circle,rgba(255,150,40,.75),rgba(255,90,0,0) 68%)"></div>'
         '<div style="position:absolute;left:0;top:1230px;width:1080px;height:700px;background:linear-gradient(#3a1a0a,#0a0402)"></div>'
         f'<svg viewBox="0 0 1080 1920" style="position:absolute;inset:0">{robes}</svg>{fl}')
    js += f'tl.fromTo("#{u}-gl",{{scale:.92}},{{scale:1.08,duration:.3,yoyo:true,repeat:{max(1, int(c.d / .3))},ease:"sine.inOut"}},{c.t0:.3f});\n'
    c.sfx += [(c.t0 + .05, 'crackle', 1.2), (c.t0 + .9, 'crackle', 1.0)]
    return R(h, js=js, focus=('50% 55%',), bgc='#1a0a04')


@tag('split')
def s_split(c, a):
    """The same prince cut in two: calm on the left, angry on the right."""
    u = c.uid
    f1 = fig(f'{u}-a', 290, 600, 500, role='prince', hat='ikseon', mood='calm')
    f2 = fig(f'{u}-b', 290, 600, 500, role='prince', hat='ikseon', mood='angry', extra='filter:saturate(.6) brightness(.75) hue-rotate(120deg)')
    h = (f'<div style="position:absolute;inset:0;clip-path:inset(0 50% 0 0)">{bg("warm")}<div id="{u}-ha" style="position:absolute;inset:0">{f1}</div></div>'
         f'<div style="position:absolute;inset:0;clip-path:inset(0 0 0 50%)">{bg("blood")}<div id="{u}-hb" style="position:absolute;inset:0">{f2}</div></div>'
         f'<div id="{u}-ln" style="position:absolute;left:534px;top:0;width:12px;height:1920px;background:#fff;box-shadow:0 0 40px #fff"></div>')
    t = hit_time(c, .3)
    js = f'tl.fromTo("#{u}-ha",{{y:0}},{{y:-46,duration:.25,ease:"power4.out"}},{t:.3f});\n'
    js += f'tl.fromTo("#{u}-hb",{{y:0}},{{y:46,duration:.25,ease:"power4.out"}},{t:.3f});\n'
    js += f'tl.fromTo("#{u}-ln",{{scaleY:0,transformOrigin:"50% 0%"}},{{scaleY:1,duration:.16,ease:"power4.in"}},{t - .16:.3f});\n'
    c.sfx += [(t, 'impact'), (t, 'crackle', .8)]
    return R(h, js=js, focus=('50% 41%',), fx=[('flash', t, .6)], bgc='#5a0806')


def mound(uid, x, y, w, white=False):
    return (f'<svg id="{uid}" viewBox="0 0 600 340" style="position:absolute;left:{x}px;top:{y}px;width:{w}px"><path d="M40 300 Q70 40 300 30 Q530 40 560 300 Z" fill="#4f7d3c"/>'
            '<path d="M300 30 Q530 40 560 300 L400 300 Q420 120 300 30 Z" fill="#3c632e"/>'
            '<rect x="30" y="290" width="540" height="34" rx="6" fill="#b9b2a3"/><rect x="230" y="270" width="140" height="48" fill="#d8d2c4" stroke="#8f897b" stroke-width="5"/></svg>')


@tag('tomb')
def s_tomb(c, a):
    """A royal grave mound; tag 0 = label, figures bow in front. tomb:label|lone (no people)."""
    label, mode = ((a + ['', ''])[:2])
    u = c.uid
    h = (bg('dawn') + '<svg viewBox="0 0 1080 1920" style="position:absolute;inset:0"><path d="M-60 900 Q200 620 480 820 Q760 560 1140 880 L1140 1300 L-60 1300 Z" fill="#6f8f9a"/></svg>'
         '<div style="position:absolute;left:0;top:1080px;width:1080px;height:860px;background:linear-gradient(#7fa05a,#2f4a22)"></div>' + mound(f'{u}-m', 190, 720, 700))
    js = f'tl.fromTo("#{u}-m",{{y:40}},{{y:0,duration:.6,ease:"power2.out"}},{c.t0:.3f});\n'
    if mode != 'lone':
        h += chfig(f'{u}-k', 370, 1060, 340, 'jeongjo', pose='kneel', mood='sad')
    if label:
        h += pill_html(f'{u}-lb', label, 540)
        js += pop(f'#{u}-lb', c.t0 + .3)
        c.sfx.append((c.t0 + .3, 'clack'))
    return R(h, js=js, focus=('50% 46%',), bgc='#8fb0d0')


@tag('fortress')
def s_fortress(c, a):
    """Suwon Hwaseong: a long stone wall with a two-storey gate. fortress:label"""
    label = (a + [''])[0]
    u = c.uid
    stones = ''.join(f'<rect x="{(k * 92) % 1300 - 40 + (46 if (k // 14) % 2 else 0)}" y="{960 + (k // 14) * 52}" width="86" height="46" rx="6" fill="{("#b3a78f", "#a3967d", "#beb39c")[k * 7 % 3]}"/>' for k in range(98))
    mer = ''.join(f'<rect x="{x}" y="905" width="96" height="58" rx="6" fill="#8f836c"/>' for x in range(-30, 1120, 128))
    gate = ('<path d="M330 1330 L330 860 L750 860 L750 1330 Z" fill="#9a8d74"/><path d="M450 1330 L450 1090 Q540 980 630 1090 L630 1330 Z" fill="#17100a"/>'
            '<rect x="370" y="740" width="340" height="120" fill="#a5281e"/><rect x="370" y="800" width="340" height="22" fill="#2f7a6a"/>'
            '<path d="M280 750 Q360 700 420 680 L660 680 Q720 700 800 750 Z" fill="#2c3340"/><rect x="420" y="610" width="240" height="72" fill="#a5281e"/>'
            '<path d="M340 622 Q410 570 460 545 L620 545 Q670 570 740 622 Z" fill="#3a4252"/>')
    flags = ''.join(f'<g id="{u}-fg{k}"><rect x="{x}" y="770" width="8" height="140" fill="#3a2412"/><path d="M{x + 8} 775 L{x + 96} 800 L{x + 8} 832 Z" fill="{col}"/></g>'
                    for k, (x, col) in enumerate(((60, '#c0201a'), (200, '#ffd27a'), (860, '#22346e'), (980, '#c0201a'))))
    h = (bg('dawn') + f'<svg viewBox="0 0 1080 1920" style="position:absolute;inset:0"><path d="M-60 900 Q260 640 560 820 Q820 660 1140 900 L1140 1300 L-60 1300 Z" fill="#7f9a8a"/>'
         f'<g id="{u}-w">{stones}{mer}{flags}</g><g id="{u}-g">{gate}</g><rect x="-40" y="1324" width="1160" height="640" fill="#5d7a3e"/></svg>')
    js = f'tl.fromTo("#{u}-w",{{y:420}},{{y:0,duration:.7,ease:"power3.out"}},{c.t0:.3f});\n'
    js += f'tl.fromTo("#{u}-g",{{y:620}},{{y:0,duration:.8,ease:"back.out(1.2)"}},{c.t0 + .2:.3f});\n'
    c.sfx += [(c.t0 + .7, 'thump'), (c.t0 + .2, 'whoosh')]
    if label:
        h += pill_html(f'{u}-lb', label, 440)
        js += pop(f'#{u}-lb', c.t0 + .6)
    return R(h, js=js, focus=('50% 40%', '50% 60%'), bgc='#8fb0d0')


@tag('march')
def s_march(c, a):
    """A royal procession with coloured banners and a palanquin. march:label"""
    label = (a + [''])[0]
    u = c.uid
    flags = ''.join(f'<div style="position:absolute;left:{40 + k * 170}px;top:{620 + (k % 2) * 50}px;width:96px;height:250px;background:{("#c0201a", "#22346e", "#ffd27a", "#2e5b3a")[k % 4]};border:6px solid #f3ead2"></div>'
                    f'<div style="position:absolute;left:{30 + k * 170}px;top:{600 + (k % 2) * 50}px;width:10px;height:560px;background:#3a2412"></div>' for k in range(10))
    men = ''.join(fig(f'{u}-m{k}', 10 + k * 175, 930 + (k % 2) * 40, 230, role=('red', 'blue', 'green')[k % 3], hat='gat') for k in range(10) if k not in (4, 5))
    pal = ('<svg viewBox="0 0 400 420" style="position:absolute;left:690px;top:810px;width:370px"><path d="M10 110 Q200 -20 390 110 Z" fill="#1c1410"/><circle cx="200" cy="34" r="16" fill="#ffd27a"/>'
           '<rect x="50" y="110" width="300" height="200" fill="#8e1b1b" stroke="#c9a227" stroke-width="10"/><rect x="120" y="140" width="160" height="150" fill="#f6dc9a"/>'
           '<rect x="-20" y="310" width="440" height="20" fill="#c9a227"/></svg>')
    h = (bg('dawn') + '<div style="position:absolute;left:0;top:1180px;width:1080px;height:760px;background:linear-gradient(#b79a68,#4a3418)"></div>'
         f'<div id="{u}-pr" style="position:absolute;left:0;top:0;width:1800px;height:1920px">{flags}{pal}{men}</div>')
    js = f'tl.fromTo("#{u}-pr",{{x:0}},{{x:-520,duration:{c.d:.3f},ease:"none"}},{c.t0:.3f});\n'
    n = max(1, int(c.d / .3))
    for k in range(10):
        if k not in (4, 5):
            js += f'tl.fromTo("#{u}-m{k}",{{y:0}},{{y:-12,duration:.3,yoyo:true,repeat:{n},ease:"sine.inOut"}},{c.t0 + (k % 2) * .1:.3f});\n'
    for k in range(int(c.d / .6)):
        c.sfx.append((c.t0 + .1 + k * .6, 'thump'))
    if label:
        h += pill_html(f'{u}-lb', label, 440)
        js += pop(f'#{u}-lb', c.t0 + .3)
    return R(h, js=js, focus=('50% 55%',), bgc='#8fb0d0')


@tag('bed')
def s_bed(c, a):
    """A deathbed: bed:lady (a queen, a newborn beside her) or bed:king, with a boy mourning."""
    who = (a + [''])[0] or 'king'
    u = c.uid
    hair = '<ellipse cx="250" cy="250" rx="72" ry="62" fill="#141010"/>' if who == 'lady' else '<ellipse cx="236" cy="236" rx="52" ry="50" fill="#141010"/>'
    beard = '' if who == 'lady' else '<path d="M286 296 Q300 350 250 330 Z" fill="#141010"/>'
    baby = ('<ellipse cx="520" cy="236" rx="70" ry="40" fill="#f3ecdc"/><circle cx="470" cy="226" r="28" fill="#f0cfae"/>' if who == 'lady' else '')
    s = (f'<svg viewBox="0 0 900 520" style="position:absolute;left:90px;top:540px;width:900px"><rect x="60" y="300" width="800" height="90" rx="20" fill="#7a1612"/>'
         f'<rect x="130" y="262" width="220" height="56" rx="26" fill="#efe6cf"/>{hair}<circle cx="262" cy="262" r="46" fill="#e7d3bd"/>'
         f'<path d="M240 262 h14 M272 262 h14" stroke="#1c1410" stroke-width="4"/>{beard}<path d="M300 320 Q340 220 560 236 Q800 240 850 320 L850 380 L300 380 Z" fill="{"#e9e2d4" if who == "lady" else "#22346e"}"/>'
         f'<path d="M330 300 Q560 250 830 310" stroke="#c9a227" stroke-width="10" fill="none"/>{baby}</svg>')
    h = backdrop('room') + '<div style="position:absolute;inset:0;background:rgba(8,10,30,.5)"></div>' + s
    js = ''
    if who == 'king':
        h += chfig(f'{u}-b', 640, 590, 280, 'prince2', pose='kneel', mood='sad')
        js += f'tl.fromTo("#{u}-b",{{x:0}},{{x:5,duration:.07,yoyo:true,repeat:11,ease:"none"}},{c.t0 + .2:.3f});\n'
    h += f'<div id="{u}-cd" style="position:absolute;left:130px;top:500px;width:120px;height:120px;border-radius:50%;background:radial-gradient(circle,#fff3c0,rgba(255,180,60,0) 70%)"></div>'
    js += f'tl.fromTo("#{u}-cd",{{opacity:1,scale:1.4}},{{opacity:0,scale:.4,duration:{c.d * .8:.3f},ease:"power2.in"}},{c.t0:.3f});\n'
    return R(h, js=js, focus=('38% 42%',), bgc='#14100c')


@tag('mace')
def s_mace(c, a):
    """The old minister bends over the letter; behind the prince a servant slowly lifts an iron mace."""
    u = c.uid
    h = (backdrop('gate') + chfig(f'{u}-m', 90, 900, 400, 'minister', pose='bow', look=1)
         + '<div style="position:absolute;left:420px;top:1010px;width:130px;height:90px;background:#f3e6c6;border:4px solid #8a6a48;transform:rotate(-8deg)"></div>'
         + chfig(f'{u}-u', 660, 760, 400, 'uncle', look=-1, mood='angry')
         + f'<div id="{u}-sg" style="position:absolute;inset:0">' + chfig(f'{u}-s', 430, 640, 380, 'servant', mood='angry', extra='transform:scaleX(-1)', pose='shout')
         + f'<div id="{u}-mc" style="position:absolute;left:452px;top:400px;width:30px;height:330px;transform-origin:50% 100%">'
         '<div style="position:absolute;left:4px;top:60px;width:22px;height:270px;background:#4a3018;border-radius:8px"></div>'
         '<div style="position:absolute;left:-38px;top:-20px;width:106px;height:120px;border-radius:40px;background:radial-gradient(circle at 35% 30%,#b8bec8,#3a3e48 70%);box-shadow:0 0 30px rgba(200,220,255,.5)"></div></div></div>')
    js = f'tl.fromTo("#{u}-sg",{{y:260}},{{y:0,duration:{c.d * .8:.3f},ease:"power1.out"}},{c.t0:.3f});\n'
    js += f'tl.fromTo("#{u}-mc",{{rotation:50}},{{rotation:-14,duration:{c.d * .85:.3f},ease:"power2.inOut"}},{c.t0:.3f});\n'
    js += f'tl.fromTo("#{u}-s-svg-arm",{{rotation:60,svgOrigin:"205 205"}},{{rotation:0,svgOrigin:"205 205",duration:{c.d * .8:.3f},ease:"power2.out"}},{c.t0:.3f});\n'
    return R(h, css='.gt-roof{width:1200px}', js=js, focus=('46% 30%', '28% 52%'), bgc='#060a1c')


# ---- 1919-1926 (Park Yeol and Kaneko Fumiko arc) ------------------------------------------------------
@tag('quake')
def s_quake(c, a):
    """Tokyo skyline at night: the ground shakes, two buildings fall, smoke rises over the fire glow. quake:label."""
    label = (a + [''])[0]
    u = c.uid
    blds = ''
    for k in range(9):
        x, w, hgt = -40 + k * 128, 112 + (k * 37) % 60, 300 + (k * 97) % 330
        roof = ('<i class="qr"></i>' if k % 3 == 1 else '')
        blds += f'<div class="qb" id="{u}-b{k}" style="left:{x}px;top:{1320 - hgt}px;width:{w}px;height:{hgt}px">{roof}</div>'
    smoke = ''.join(f'<div class="qs" id="{u}-s{k}" style="left:{60 + k * 150}px;top:{900 + (k % 3) * 60}px;width:{220 + (k % 2) * 80}px;height:{220 + (k % 2) * 80}px"></div>'
                    for k in range(7))
    h = ('<div style="position:absolute;inset:-6%;background:linear-gradient(#0a0204 0%,#3a0c06 45%,#a8380e 78%,#f07a1a 100%)"></div>'
         f'<div class="qg" id="{u}-g"></div>{smoke}<div class="qk" id="{u}-k">{blds}</div><div class="qf"></div>')
    if label:
        h += pill_html(f'{u}-lb', label, 420)
    t = hit_time(c, .3)
    css = ('.qb{position:absolute;background:#07070a;transform-origin:50% 100%;'
           'background-image:repeating-linear-gradient(transparent 0 26px,#07070a 26px 52px),'
           'repeating-linear-gradient(90deg,transparent 0 18px,rgba(255,190,90,.55) 18px 30px,transparent 30px 40px)}'
           '.qr{position:absolute;left:-26px;top:-46px;width:calc(100% + 52px);height:50px;background:#07070a;clip-path:polygon(0 100%,18% 0,82% 0,100% 100%)}'
           '.qs{position:absolute;border-radius:50%;background:radial-gradient(circle,rgba(40,30,30,.85),rgba(40,30,30,0) 70%);filter:blur(6px)}'
           '.qg{position:absolute;left:-100px;top:1100px;width:1280px;height:500px;background:radial-gradient(ellipse at 50% 60%,rgba(255,150,40,.9),rgba(255,90,20,0) 70%)}'
           '.qf{position:absolute;left:0;top:1310px;width:1080px;height:700px;background:#050506}')
    js = f'tl.fromTo("#{u}-k",{{x:-14}},{{x:14,duration:.05,yoyo:true,repeat:{max(6, int((c.d - (t - c.t0)) / .05) // 2 * 2 + 1)},ease:"none"}},{t:.3f});\n'
    for k, rot in ((2, -16), (6, 19)):
        js += f'tl.fromTo("#{u}-b{k}",{{rotation:0,y:0}},{{rotation:{rot},y:260,duration:1.1,ease:"power2.in"}},{t + .15 + k * .05:.3f});\n'
    for k in range(7):
        js += f'tl.fromTo("#{u}-s{k}",{{y:0,scale:.6,opacity:0}},{{y:-520,scale:1.8,opacity:.9,duration:{max(1.2, c.d):.3f},ease:"power1.out"}},{c.t0 + k * .08:.3f});\n'
    js += f'tl.fromTo("#{u}-g",{{opacity:.55}},{{opacity:1,duration:.18,yoyo:true,repeat:{max(3, int(c.d / .18))},ease:"sine.inOut"}},{c.t0:.3f});\n'
    if label:
        js += pop(f'#{u}-lb', c.t0 + .25)
    c.sfx += [(t, 'impact'), (t, 'crackle', 1.8), (t + .3, 'thump')]
    return R(h, css=css, js=js, focus=('50% 55%', '30% 60%'), fx=[('shake', t, 12, 20), ('flash', t, .5)], bgc='#3a0c06')


@tag('arrest')
def s_arrest(c, a):
    """Night street: two policemen lead away a man and a woman. arrest:tag man|tag woman."""
    t1, t2 = ((a + ['', ''])[:2])
    u = c.uid
    h = (bg('night') + '<div class="ar-post"></div><div class="ar-lamp"></div><div class="ar-gr"></div>'
         + f'<div id="{u}-grp" style="position:absolute;inset:0">'
         + mfig(f'{u}-g0', 0, 760, 300, 'guard') + mfig(f'{u}-m', 250, 780, 300, 'prisoner')
         + mfig(f'{u}-w', 480, 800, 290, 'mother') + mfig(f'{u}-g1', 740, 760, 300, 'guard') + '</div>')
    css = ('.ar-post{position:absolute;left:900px;top:420px;width:16px;height:900px;background:#0a0a0e}'
           '.ar-lamp{position:absolute;left:850px;top:380px;width:120px;height:120px;border-radius:50%;background:radial-gradient(circle,#fff3c0,rgba(255,210,120,0) 70%)}'
           '.ar-gr{position:absolute;left:0;top:1340px;width:1080px;height:600px;background:#08090e}')
    js = f'tl.fromTo("#{u}-grp",{{x:90}},{{x:-90,duration:{c.d:.3f},ease:"none"}},{c.t0:.3f});\n'
    for k, sel in enumerate(('g0', 'm', 'w', 'g1')):
        js += f'tl.fromTo("#{u}-{sel}",{{y:0}},{{y:-10,duration:.28,yoyo:true,repeat:{max(1, int(c.d / .28))},ease:"sine.inOut"}},{c.t0 + k * .07:.3f});\n'
    th1, tj1 = nametag(c, 0, t1, x=120, top=440, at=c.t0 + 0.3)
    th2, tj2 = nametag(c, 1, t2, right=0, top=560, at=c.t0 + 0.6)
    c.sfx.append((c.t0 + .1, 'thump'))
    return R(h + th1 + th2, css=css, js=js + tj1 + tj2, focus=('38% 55%', '58% 58%'), bgc='#060a1c')


def _taegukgi(x, y, s=1.0):
    return (f'<g transform="translate({x} {y}) scale({s})"><rect x="0" y="0" width="90" height="60" fill="#f4f1ea" stroke="#999" stroke-width="1"/>'
            '<path d="M30 30 A15 15 0 0 1 60 30 A7.5 7.5 0 0 1 45 30 A7.5 7.5 0 0 0 30 30 Z" fill="#c8102e"/>'
            '<path d="M30 30 A15 15 0 0 0 60 30 A7.5 7.5 0 0 0 45 30 A7.5 7.5 0 0 1 30 30 Z" fill="#003478"/>'
            '<g fill="#111"><rect x="8" y="8" width="14" height="3" transform="rotate(33 15 10)"/><rect x="68" y="8" width="14" height="3" transform="rotate(-33 75 10)"/>'
            '<rect x="8" y="49" width="14" height="3" transform="rotate(-33 15 50)"/><rect x="68" y="49" width="14" height="3" transform="rotate(33 75 50)"/></g>'
            f'<rect x="-6" y="0" width="6" height="200" fill="#5a3a1a"/></g>')


@tag('protest')
def s_protest(c, a):
    """1919 protest: a crowd in white raises Korean flags and arms (manse). protest:label."""
    label = (a + [''])[0]
    u = c.uid
    flags = ''.join(f'<svg id="{u}-f{k}" viewBox="-10 0 110 210" style="position:absolute;left:{70 + k * 190}px;top:{760 + (k % 2) * 70}px;width:150px;transform-origin:0% 100%">'
                    f'{_taegukgi(4, 0)}</svg>' for k in range(5))
    h = (bg('dawn') + flags
         + f'<div id="{u}-c1" style="position:absolute;left:-40px;top:1060px;width:1160px">{J.crowd(12, 400, 1.15, "", False)}</div>'
         + f'<div id="{u}-c2" style="position:absolute;left:0;top:1230px;width:1080px">{J.crowd(10, 400, 1.35, "", False)}</div>')
    if label:
        h += pill_html(f'{u}-lb', label, 420)
    js = ''
    for k in range(5):
        js += f'tl.fromTo("#{u}-f{k}",{{rotation:-7}},{{rotation:7,duration:.32,yoyo:true,repeat:{max(1, int(c.d / .32))},ease:"sine.inOut"}},{c.t0 + k * .06:.3f});\n'
    js += f'tl.fromTo("#{u}-c1",{{y:0}},{{y:-22,duration:.3,yoyo:true,repeat:{max(1, int(c.d / .3))},ease:"sine.inOut"}},{c.t0:.3f});\n'
    js += f'tl.fromTo("#{u}-c2",{{y:0}},{{y:-30,duration:.34,yoyo:true,repeat:{max(1, int(c.d / .34))},ease:"sine.inOut"}},{c.t0 + .1:.3f});\n'
    if label:
        js += pop(f'#{u}-lb', c.t0 + .25)
    c.sfx.append((c.t0 + .15, 'thump'))
    return R(h, css='', js=js, focus=('50% 55%', '35% 70%'), bgc='#8fb0d0')


@tag('room')
def s_room(c, a):
    """A lamp-lit Tokyo room: a man and a woman with stacks of printed pages. room:tag man|tag woman."""
    t1, t2 = ((a + ['', ''])[:2])
    u = c.uid
    pages = ''.join(f'<div class="rp" id="{u}-p{k}" style="left:{300 + k * 70}px;top:{1040 - k * 8}px;transform:rotate({(k * 7) % 15 - 7}deg)"><i></i><i></i><i></i></div>' for k in range(5))
    h = (bg('lamp') + '<div class="rw"></div>' + mfig(f'{u}-m', 60, 720, 320, 'suit') + mfig(f'{u}-w', 700, 740, 300, 'mother')
         + '<div class="rd"></div>' + pages)
    css = ('.rw{position:absolute;left:400px;top:400px;width:280px;height:360px;background:#1a2440;border:16px solid #3a2412}'
           '.rd{position:absolute;left:220px;top:1110px;width:640px;height:60px;background:#5a3a1e;box-shadow:0 160px 0 #2a1808}'
           '.rp{position:absolute;width:170px;height:220px;background:#f3ead2;box-shadow:0 8px 16px rgba(0,0,0,.4);padding:30px 18px}'
           '.rp i{display:block;height:12px;margin:14px 0;background:#4a4440;opacity:.5}')
    js = ''
    for k in range(5):
        js += f'tl.fromTo("#{u}-p{k}",{{y:-500,opacity:0}},{{y:0,opacity:1,duration:.3,ease:"power3.out"}},{c.t0 + .1 + k * .12:.3f});\n'
        c.sfx.append((c.t0 + .35 + k * .12, 'tick'))
    th1, tj1 = nametag(c, 0, t1, x=120, top=440, at=c.t0 + 0.3)
    th2, tj2 = nametag(c, 1, t2, right=0, top=560, at=c.t0 + 0.6)
    return R(h + th1 + th2, css=css, js=js + tj1 + tj2, focus=('30% 55%', '75% 58%'), bgc='#a8621f')


@tag('bomb')
def s_bomb(c, a):
    """A round bomb on a table, its fuse sparking (no blast)."""
    u = c.uid
    sparks = ''.join(f'<i class="bs" id="{u}-k{k}" style="left:{690 + (k * 23) % 60}px;top:{500 + (k * 41) % 50}px"></i>' for k in range(8))
    h = (bg('ink') + '<div class="bt"></div><div class="bb"><i></i></div><div class="bf"></div>' + sparks
         + f'<div class="bgw" id="{u}-gw"></div>')
    css = ('.bt{position:absolute;left:0;top:1120px;width:1080px;height:900px;background:linear-gradient(#3a2414,#140a04)}'
           '.bb{position:absolute;left:330px;top:640px;width:420px;height:420px;border-radius:50%;background:radial-gradient(circle at 35% 30%,#5a5a64,#141418 55%,#050506)}'
           '.bb i{position:absolute;left:150px;top:-40px;width:120px;height:70px;background:#26262c;border-radius:10px}'
           '.bf{position:absolute;left:560px;top:520px;width:170px;height:120px;border:10px solid #c9a46a;border-color:#c9a46a transparent transparent transparent;border-radius:50% 50% 0 0;transform:rotate(18deg)}'
           '.bs{position:absolute;width:16px;height:16px;border-radius:50%;background:#fff3a0;box-shadow:0 0 18px #ffb030}'
           '.bgw{position:absolute;left:600px;top:420px;width:240px;height:240px;border-radius:50%;background:radial-gradient(circle,rgba(255,200,80,.8),rgba(255,140,40,0) 70%)}')
    js = f'tl.fromTo("#{u}-gw",{{opacity:.4,scale:.8}},{{opacity:1,scale:1.15,duration:.12,yoyo:true,repeat:{max(3, int(c.d / .12))},ease:"none"}},{c.t0:.3f});\n'
    for k in range(8):
        dx, dy = (k * 53) % 120 - 60, -((k * 37) % 90) - 40
        js += (f'tl.fromTo("#{u}-k{k}",{{x:0,y:0,opacity:1}},{{x:{dx},y:{dy},opacity:0,duration:.35,repeat:{max(1, int(c.d / .35))},ease:"power2.out"}},'
               f'{c.t0 + k * .04:.3f});\n')
    c.sfx.append((c.t0 + .05, 'crackle', min(2.5, c.d)))
    return R(h, css=css, js=js, focus=('52% 40%',), bgc='#101014')


# ---- 1592-1598 sea war (Admiral Yi Sun-sin arc) ---------------------------------------------------------
def _ship(uid, x, y, w, side='k', fire=False):
    """A wooden warship in profile. side k: Joseon panokseon (red and blue flags); j: Japanese ship with one square sail."""
    if side == 'k':
        body = ('<path d="M10 150 L290 150 L260 200 L40 200 Z" fill="#4a2c14"/><rect x="40" y="110" width="220" height="42" fill="#6a4020"/>'
                '<rect x="90" y="70" width="120" height="42" fill="#7a4a24"/><path d="M80 70 L150 46 L220 70 Z" fill="#2a1a0c"/>'
                '<rect x="148" y="-10" width="6" height="60" fill="#2a1a0c"/><path d="M154 -10 L200 4 L154 18 Z" fill="#c0201a"/>'
                '<rect x="66" y="40" width="5" height="72" fill="#2a1a0c"/><path d="M71 40 L104 50 L71 60 Z" fill="#1f3f7a"/>'
                + ''.join(f'<circle cx="{70 + k * 40}" cy="131" r="7" fill="#1a0e06"/>' for k in range(5)))
    else:
        body = ('<path d="M20 160 L280 160 L250 200 L50 200 Z" fill="#2a1a10"/><rect x="60" y="126" width="180" height="36" fill="#3a2618"/>'
                '<rect x="147" y="-20" width="7" height="150" fill="#1a100a"/><rect x="95" y="0" width="112" height="104" fill="#e8e0cc" stroke="#1a100a" stroke-width="4"/>'
                '<circle cx="151" cy="52" r="20" fill="none" stroke="#1a100a" stroke-width="5"/>')
    flames = ''
    if fire:
        flames = ''.join(f'<path class="fl" d="M{x0} 160 Q{x0 - 22} 100 {x0 + 4} 60 Q{x0 + 30} 110 {x0 + 24} 160 Z" fill="#ff8a1a"/>'
                         f'<path class="fl" d="M{x0 + 6} 160 Q{x0 - 6} 120 {x0 + 8} 92 Q{x0 + 22} 124 {x0 + 18} 160 Z" fill="#ffe07a"/>' for x0 in (80, 150, 220))
    return f'<svg id="{uid}" viewBox="0 -30 300 240" style="position:absolute;left:{x}px;top:{y}px;width:{w}px;overflow:visible">{body}{flames}</svg>'


@tag('sea')
def s_sea(c, a):
    """sea:mode|label - ships on the sea. night (two fleets meet in the dark), fire (cannons, burning enemy ships),
    chase (enemy ships flee right, Joseon ships follow), calm (Joseon fleet at sea, day),
    loss (the Joseon ships burn, the enemy ships do not)."""
    mode, label = ((a + ['', ''])[:2])
    mode = mode or 'night'
    u = c.uid
    sky = {'night': 'night', 'fire': 'blood', 'loss': 'blood', 'chase': 'dawn', 'calm': 'dawn'}.get(mode, 'night')
    h = bg(sky) + (f'<div class="sm" id="{u}-mo"></div>' if mode == 'night' else '')
    smoke = ''.join(f'<div class="ssk" id="{u}-k{k}" style="left:{40 + k * 170}px;top:{480 + (k % 3) * 60}px"></div>' for k in range(6)) if mode in ('fire', 'loss', 'chase') else ''
    h += smoke + f'<div class="sw" id="{u}-w"></div>'
    ships = ''
    if mode == 'calm':
        for k in range(5):
            ships += _ship(f'{u}-s{k}', -40 + k * 230, 690 + (k % 2) * 90, 300)
    elif mode == 'chase':
        ships += f'<div id="{u}-jg" style="position:absolute;inset:0">' + ''.join(_ship(f'{u}-j{k}', 600 + k * 160, 650 + (k % 2) * 80, 250, 'j') for k in range(3)) + '</div>'
        ships += f'<div id="{u}-kg" style="position:absolute;inset:0">' + ''.join(_ship(f'{u}-s{k}', -60 + k * 200, 720 + (k % 2) * 90, 300) for k in range(3)) + '</div>'
    else:
        fire = mode == 'fire'
        ships += ''.join(_ship(f'{u}-j{k}', 560 + k * 180, 640 + (k % 2) * 70, 250, 'j', fire) for k in range(3))
        ships += ''.join(_ship(f'{u}-s{k}', (60 if mode == 'loss' else -80) + k * 220, 720 + (k % 2) * 80, 300, 'k', mode == 'loss') for k in range(3))
    flashes = ''.join(f'<div class="sfl" id="{u}-f{k}" style="left:{220 + k * 200}px;top:{830 + (k % 2) * 80}px"></div>' for k in range(3)) if mode in ('fire', 'loss', 'night', 'chase') else ''
    h += ships + flashes + '<div class="sw2"></div>'
    if label:
        h += pill_html(f'{u}-lb', label, 420)
    css = ('.sm{position:absolute;left:720px;top:330px;width:150px;height:150px;border-radius:50%;background:#e8eef8;box-shadow:0 0 70px #9fb8e0}'
           '.sw{position:absolute;left:-200px;top:830px;width:1480px;height:950px;background:repeating-linear-gradient(170deg,#1c3a5a 0 30px,#16304c 30px 60px)}'
           '.sw2{position:absolute;left:0;top:1250px;width:1080px;height:700px;background:linear-gradient(rgba(10,24,40,.2),#081420)}'
           '.ssk{position:absolute;width:280px;height:280px;border-radius:50%;background:radial-gradient(circle,rgba(50,40,40,.8),rgba(50,40,40,0) 70%);filter:blur(4px)}'
           '.sfl{position:absolute;width:150px;height:150px;border-radius:50%;opacity:0;background:radial-gradient(circle,#fff6c0,#ffb030 40%,rgba(255,120,20,0) 70%)}')
    js = f'tl.fromTo("#{u}-w",{{x:0}},{{x:-160,duration:{c.d:.3f},ease:"none"}},{c.t0:.3f});\n'
    for k in range(6):
        js += f'tl.fromTo("#{u}-s{k}",{{y:0}},{{y:-14,duration:.7,yoyo:true,repeat:{max(1, int(c.d / .7))},ease:"sine.inOut"}},{c.t0 + k * .15:.3f});\n' if f'{u}-s{k}"' in h else ''
        js += f'tl.fromTo("#{u}-j{k}",{{y:0}},{{y:-12,duration:.8,yoyo:true,repeat:{max(1, int(c.d / .8))},ease:"sine.inOut"}},{c.t0 + k * .2:.3f});\n' if f'{u}-j{k}"' in h else ''
        if smoke:
            js += f'tl.fromTo("#{u}-k{k}",{{y:0,scale:.7,opacity:.3}},{{y:-360,scale:1.7,opacity:.9,duration:{max(1.2, c.d):.3f},ease:"power1.out"}},{c.t0 + k * .1:.3f});\n'
    if mode == 'chase':
        js += f'tl.fromTo("#{u}-jg",{{x:0}},{{x:260,duration:{c.d:.3f},ease:"none"}},{c.t0:.3f});\n'
        js += f'tl.fromTo("#{u}-kg",{{x:-120}},{{x:220,duration:{c.d:.3f},ease:"none"}},{c.t0:.3f});\n'
    if mode in ('fire', 'loss'):
        js += f'tl.fromTo("[id^=\'{u}-{"s" if mode == "loss" else "j"}\'] .fl",{{scaleY:.8,transformOrigin:"50% 100%"}},{{scaleY:1.2,duration:.12,yoyo:true,repeat:{max(3, int(c.d / .12))},ease:"none"}},{c.t0:.3f});\n'
    t = hit_time(c, .3)
    if flashes:
        for k in range(3):
            tk = c.t0 + .2 + k * max(.3, c.d / 4)
            js += f'tl.fromTo("#{u}-f{k}",{{opacity:1,scale:.4}},{{opacity:0,scale:1.6,duration:.35,ease:"power2.out"}},{tk:.3f});\n'
            c.sfx.append((tk, 'thump'))
    if label:
        js += pop(f'#{u}-lb', c.t0 + .25)
    fx = [('flash', t, .5), ('shake', t, 7, 12)] if mode in ('fire', 'loss') else []
    if mode in ('fire', 'loss'):
        c.sfx += [(t, 'impact'), (t, 'crackle', 1.5)]
    return R(h, css=css, js=js, focus=('70% 50%', '25% 55%'), fx=fx, bgc='#0c1c2c')


@tag('turtle')
def s_turtle(c, a):
    """turtle:mode|label - the turtle ship in profile: spiked roof, dragon head, oars. mode fire: its cannons fire."""
    mode, label = ((a + ['', ''])[:2])
    u = c.uid
    spikes = ''.join(f'<path d="M{x} {178 - int(60 * (1 - ((x - 300) / 210) ** 2))} l8 -22 l8 22 Z" fill="#c8ccd4"/>' for x in range(110, 500, 26))
    hexes = ''.join(f'<path d="M{x} {y} l18 -10 l18 10 l0 20 l-18 10 l-18 -10 Z" fill="none" stroke="#1a2a1a" stroke-width="3"/>'
                    for y in (150, 182) for x in range(120 + (y % 2) * 18, 480, 36))
    oars = ''.join(f'<rect class="oar" x="{x}" y="232" width="8" height="90" fill="#3a2410"/>' for x in range(130, 480, 40))
    ports = ''.join(f'<circle cx="{x}" cy="214" r="9" fill="#0c0806"/>' for x in range(150, 480, 55))
    svg = (f'<svg id="{u}-t" viewBox="0 0 640 340" style="position:absolute;left:30px;top:540px;width:1020px;overflow:visible">'
           f'{oars}<path d="M60 200 L560 200 L520 250 L100 250 Z" fill="#4a2c14"/>'
           '<path d="M90 200 Q300 70 510 200 Z" fill="#3a5a3a"/>' + hexes + spikes + ports
           + '<path d="M540 196 L600 150 L628 160 L612 178 L630 186 L600 196 Z" fill="#c0201a"/><circle cx="604" cy="162" r="5" fill="#ffd27a"/>'
           '<path d="M40 205 L80 180 L80 205 Z" fill="#4a2c14"/></svg>')
    puffs = ''.join(f'<div class="tpf" id="{u}-p{k}" style="left:{960 + k * 10}px;top:{640 - k * 40}px"></div>' for k in range(4))
    flashes = ''.join(f'<div class="sfl" id="{u}-f{k}" style="left:{230 + k * 260}px;top:{820}px"></div>' for k in range(3)) if mode == 'fire' else ''
    h = bg('dawn') + f'<div class="sw" id="{u}-w"></div>' + svg + puffs + flashes + '<div class="sw2"></div>'
    if label:
        h += pill_html(f'{u}-lb', label, 420)
    css = ('.sw{position:absolute;left:-200px;top:830px;width:1480px;height:950px;background:repeating-linear-gradient(170deg,#1c3a5a 0 30px,#16304c 30px 60px)}'
           '.sw2{position:absolute;left:0;top:1250px;width:1080px;height:700px;background:linear-gradient(rgba(10,24,40,.2),#081420)}'
           '.tpf{position:absolute;width:120px;height:120px;border-radius:50%;background:radial-gradient(circle,rgba(220,220,220,.8),rgba(220,220,220,0) 70%)}'
           '.sfl{position:absolute;width:170px;height:170px;border-radius:50%;opacity:0;background:radial-gradient(circle,#fff6c0,#ffb030 40%,rgba(255,120,20,0) 70%)}')
    js = f'tl.fromTo("#{u}-w",{{x:0}},{{x:-200,duration:{c.d:.3f},ease:"none"}},{c.t0:.3f});\n'
    js += f'tl.fromTo("#{u}-t",{{x:-60,y:0}},{{x:40,y:-10,duration:{c.d:.3f},ease:"none"}},{c.t0:.3f});\n'
    js += f'tl.fromTo("#{u}-t .oar",{{rotation:20,transformOrigin:"50% 0%"}},{{rotation:-5,duration:.45,yoyo:true,repeat:{max(1, int(c.d / .45))},ease:"sine.inOut"}},{c.t0:.3f});\n'
    for k in range(4):
        js += f'tl.fromTo("#{u}-p{k}",{{opacity:0,scale:.5,x:0}},{{opacity:.9,scale:1.8,x:120,y:-120,duration:1,repeat:{max(0, int(c.d))},ease:"power1.out"}},{c.t0 + k * .25:.3f});\n'
    if flashes:
        for k in range(3):
            tk = c.t0 + .25 + k * max(.3, c.d / 4)
            js += f'tl.fromTo("#{u}-f{k}",{{opacity:1,scale:.4}},{{opacity:0,scale:1.7,duration:.35,ease:"power2.out"}},{tk:.3f});\n'
            c.sfx.append((tk, 'thump'))
    if label:
        js += pop(f'#{u}-lb', c.t0 + .25)
    return R(h, css=css, js=js, focus=('50% 52%', '85% 48%'), bgc='#8fb0d0')


@tag('hit')
def s_hit(c, a):
    """hit:tag - the admiral on the deck of his ship at dawn; a shot flashes from the right and he falls."""
    tagarg = (a + [''])[0]
    u = c.uid
    h = (backdrop('deck') + _ship(f'{u}-j', 760, 860, 300, 'j')
         + f'<div class="hm" id="{u}-m"></div>' + chfig(f'{u}-a', 240, 700, 440, 'admiral', pose='point', mood='angry', look=1))
    t = hit_time(c, .45)
    css = '.hm{position:absolute;left:880px;top:880px;width:140px;height:140px;border-radius:50%;opacity:0;background:radial-gradient(circle,#fff6c0,#ffb030 40%,rgba(255,120,20,0) 70%)}'
    js = f'tl.fromTo("#{u}-m",{{opacity:1,scale:.4}},{{opacity:0,scale:1.6,duration:.25,ease:"power2.out"}},{t - .08:.3f});\n'
    js += f'tl.fromTo("#{u}-a",{{rotation:0,y:0,transformOrigin:"50% 100%"}},{{rotation:-62,y:120,duration:.9,ease:"power2.in"}},{t + .05:.3f});\n'
    th, tj = nametag(c, 0, tagarg, x=120, top=440)
    c.sfx += [(t - .08, 'impact'), (t, 'hit'), (t + .9, 'thump')]
    return R(h + th, css=css, js=js + tj, focus=('42% 50%',), fx=[('flash', t, .8), ('shake', t, 7, 16)], bgc='#0c1c2c')


@tag('drum')
def s_drum(c, a):
    """drum:key|tag - a man beats the big war drum on deck; the drum shakes on every beat."""
    key, tagarg = ((a + ['', ''])[:2])
    key = key or 'nephew'
    u = c.uid
    h = (backdrop('deckdawn') + chfig(f'{u}-p', 80, 740, 420, key, pose='shout', mood='angry', look=1)
         + f'<div class="dr" id="{u}-d"><i></i></div>')
    css = ('.dr{position:absolute;left:540px;top:600px;width:420px;height:420px;border-radius:50%;background:radial-gradient(circle,#efe0bc 0 52%,#a3141c 53% 60%,#5a2a14 61%);'
           'box-shadow:0 30px 60px rgba(0,0,0,.6)}'
           '.dr i{position:absolute;left:150px;top:150px;width:120px;height:120px;border-radius:50%;background:conic-gradient(#c0201a 0 33%,#1f3f7a 0 66%,#c9a227 0)}')
    n = max(2, int(c.d / .45))
    js = f'tl.fromTo("#{u}-d",{{scale:1}},{{scale:1.06,duration:.08,yoyo:true,repeat:{n * 2 - 1},repeatDelay:.29,ease:"power2.out"}},{c.t0 + .1:.3f});\n'
    js += arm_wobble(f'#{u}-p-svg-arm', c.t0 + .05, n, 14, .22)
    for k in range(n):
        c.sfx.append((c.t0 + .1 + k * .45, 'thump'))
    th, tj = nametag(c, 0, tagarg, x=120, top=440)
    return R(h + th, css=css, js=js + tj, focus=('70% 52%', '28% 50%'), bgc='#8fb0d0')


@tag('jail')
def s_jail(c, a):
    """jail:key|tag - a Joseon person (from CH) kneeling in a cell behind wooden bars."""
    key, tagarg = ((a + ['', ''])[:2])
    key = key or 'admiral'
    u = c.uid
    w = int(460 * CH[key].get('k', 1.0))
    top = int(840 - .62 * w * 610 / 380) + 60
    bars = ''.join(f'<i style="left:{x}px"></i>' for x in range(-40, 1200, 170))
    h = (bg('cell') + '<div class="jw"></div><div class="jf"></div>' + chfig(f'{u}-p', 540 - w // 2, top, w, key, pose='kneel', mood='sad')
         + f'<div class="jb" id="{u}-b">{bars}<b style="top:330px"></b><b style="top:1290px"></b></div>')
    css = ('.jw{position:absolute;left:690px;top:380px;width:190px;height:170px;background:#8fb0d0;border:16px solid #2a1a0c;box-shadow:0 0 90px rgba(160,190,230,.45)}'
           '.jf{position:absolute;left:0;top:930px;width:1080px;height:990px;background:linear-gradient(#5a4426,#1a1208)}'
           '.jb{position:absolute;left:0;top:0;width:1080px;height:1920px}'
           '.jb i{position:absolute;top:0;width:34px;height:1920px;background:linear-gradient(90deg,#4a2c14,#7a4a24 45%,#2a180a)}'
           '.jb b{position:absolute;left:-60px;width:1200px;height:40px;background:linear-gradient(#7a4a24,#3a2210)}')
    js = f'tl.fromTo("#{u}-b",{{x:-30}},{{x:30,duration:{c.d:.3f},ease:"none"}},{c.t0:.3f});\n'
    th, tj = nametag(c, 0, tagarg, x=120, top=400)
    c.sfx.append((c.t0 + .05, 'thump'))
    return R(h + th, css=css, js=js + tj, focus=('50% 42%',), bgc='#1a1d26')


@tag('strait')
def s_strait(c, a):
    """strait:mode|label - Myeongnyang from above: a narrow channel between two shores. flow (only the fast current),
    face (exactly 13 Korean ships below, exactly 133 Japanese ships above; without a label they sit lower, clear of the hook text), turn (the current turns, the big fleet breaks up)."""
    mode, label = ((a + ['', ''])[:2])
    mode = mode or 'flow'
    u = c.uid
    down = -1 if mode == 'turn' else 1
    lines = ''.join(f'<path d="M{x} -400 q26 60 0 120 t0 120 t0 120 t0 120 t0 120 t0 120 t0 120 t0 120 t0 120 t0 120 t0 120 t0 120 t0 120 t0 120 t0 120 t0 120 t0 120 t0 120 t0 120 t0 120" '
                    f'fill="none" stroke="#cfe6f4" stroke-opacity="{.34 if (x // 44) % 2 else .18}" stroke-width="{7 if (x // 44) % 2 else 4}" stroke-dasharray="150 {70 + x % 90}"/>' for x in range(210, 900, 44))
    boat = lambda col, fl: f'<path d="M0 -17 Q9 -4 7 15 L-7 15 Q-9 -4 0 -17 Z" fill="{col}" stroke="#0c0806" stroke-width="2"/><rect x="-6" y="-4" width="12" height="8" fill="{fl}"/>'
    js_ships = ''.join(f'<g transform="translate({252 + (k % 19) * 32} {470 + (k // 19) * 47})"><g class="jj" id="{u}-j{k}"><g transform="rotate(180)">{boat("#1c120c", "#e8e0cc")}</g></g></g>' for k in range(133))
    ks = ''.join(f'<g transform="translate({246 + k * 49} {900 + abs(k - 6) * 5}) scale(1.5)">{boat("#8a5a2c", "#d8281e")}</g>' for k in range(13))
    fleet = '' if mode == 'flow' else (f'<g transform="translate(0 {330 if mode == "face" and not label else 0})">'
                                       f'<g id="{u}-jg">{js_ships}</g><g id="{u}-kg">{ks}</g></g>')
    h = ('<div style="position:absolute;inset:0;background:linear-gradient(#1f4c6e,#123048)"></div>'
         f'<svg viewBox="0 0 1080 1920" style="position:absolute;inset:0;overflow:visible"><g id="{u}-fl">{lines}</g>'
         '<path d="M-200 -200 L130 -200 Q250 200 190 480 Q150 760 215 1000 Q250 1300 130 1600 L110 2100 L-200 2100 Z" fill="#33472c" stroke="#d9c79a" stroke-width="12"/>'
         '<path d="M1280 -200 L960 -200 Q850 160 890 470 Q935 780 880 1010 Q850 1320 970 1620 L990 2100 L1280 2100 Z" fill="#3b4f30" stroke="#d9c79a" stroke-width="12"/>'
         f'{fleet}</svg>')
    js = f'tl.fromTo("#{u}-fl",{{y:0}},{{y:{down * 330},duration:{c.d:.3f},ease:"none"}},{c.t0:.3f});\n'
    if mode == 'face':
        js += f'tl.fromTo("#{u}-jg",{{y:-130}},{{y:0,duration:{c.d:.3f},ease:"power1.out"}},{c.t0:.3f});\n'
        c.sfx.append((c.t0 + .1, 'thump'))
    if mode == 'turn':
        for k in range(133):
            dx, dy, r = (k * 37) % 61 - 30, -((k * 53) % 90) - 20, (k * 71) % 220 - 110
            js += f'tl.fromTo("#{u}-j{k}",{{x:0,y:0,rotation:0}},{{x:{dx},y:{dy},rotation:{r},duration:{max(.8, c.d - .1):.3f},ease:"power1.in"}},{c.t0:.3f});\n'
        c.sfx.append((c.t0 + .1, 'whoosh'))
    if label:
        h += pill_html(f'{u}-lb', label, 340)
        js += pop(f'#{u}-lb', c.t0 + .25)
    return R(h, js=js, focus=('50% 38%',), bgc='#123048')
