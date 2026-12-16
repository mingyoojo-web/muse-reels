# scenes_people.py - crowd-heavy scenes for person-centered episodes, plus the photo slot and the movie card.
# Imported by render.py; registers into the same REG as scenes.py.
import os
import math
from PIL import Image, ImageDraw, ImageOps, ImageFilter
from core import *
import scenes as S
from scenes import reg, Scene, person, taegukgi, Motes, mountains, CX

S.UI.setdefault('watch', '영화로 보기')
PHOTO_DIR = os.environ.get('REELS_PHOTOS', 'photos')
INK = (24, 20, 20)
S.UI.setdefault('violence', 'full')   # 'full': people fall, blood shows | 'mild': flashes and smoke only
BLOOD = (138, 8, 14)
BLOOD_DARK = (92, 4, 8)


def violent():
    return S.UI.get('violence', 'full') != 'mild'


def figure_layer(s, color, kind, t, ph, pose='stand'):
    wl, hl = int(760 * s) + 60, int(900 * s) + 80
    lay = Image.new('RGBA', (wl, hl), (0, 0, 0, 0))
    fx, fy = wl / 2, hl - 40
    figure(ImageDraw.Draw(lay), fx, fy, s, tuple(color) + (255,), kind, t, ph, pose)
    return lay, fx, fy


def paste_figure(img, x, y, s, color, kind, t, ph, angle, pose='stand'):
    # draws a figure rotated about its feet; negative angle falls to the right
    lay, fx, fy = figure_layer(s, color, kind, t, ph, pose)
    if abs(angle) > 0.01:
        lay = lay.rotate(angle, resample=Image.Resampling.BICUBIC, center=(fx, fy))
    img.paste(lay, (int(x - fx), int(y - fy)), lay)


def blood_pool(d, cx, cy, r):
    if r <= 2:
        return
    d.ellipse((cx - r, cy - r * 0.26, cx + r, cy + r * 0.26), fill=BLOOD_DARK)
    d.ellipse((cx - r * 0.72, cy - r * 0.17, cx + r * 0.68, cy + r * 0.15), fill=BLOOD)


def spray(d, drops, t0, t, ox, oy, life=0.7, g=1100):
    age = t - t0
    if age < 0 or age > life:
        return
    for (vx, vy, r) in drops:
        x = ox + vx * age
        y = oy + vy * age + 0.5 * g * age * age
        rr = r * (1 - 0.4 * age / life)
        d.ellipse((x - rr, y - rr, x + rr, y + rr), fill=BLOOD)


def head_of(y, s):
    # head centre of person(d, x, y, s, ...) (same geometry as scenes.person)
    leg = 170 * s
    top = y - leg - 190 * s
    hr = 34 * s
    return top - hr + 6 * s, hr, top


def top_hat(d, x, y, s, color):
    hy, hr, _ = head_of(y, s)
    d.ellipse((x - 54 * s, hy - hr + 2 * s, x + 54 * s, hy - hr + 16 * s), fill=color)
    d.rectangle((x - 30 * s, hy - hr - 62 * s, x + 30 * s, hy - hr + 8 * s), fill=color)


def figure(d, x, y, s, color, kind, t, ph, pose='stand'):
    # kind: top (top hat), cap, fedora, soldier (cap + rifle), bare
    hat = {'top': None, 'cap': 'cap', 'fedora': 'fedora', 'soldier': 'cap', 'bare': None}.get(kind, None)
    person(d, x, y, s, color, pose, ph, hat, t)
    if kind == 'top':
        top_hat(d, x, y, s, color)
    if kind == 'soldier':
        _, _, top = head_of(y, s)
        d.line([(x + 50 * s, top + 60 * s), (x + 66 * s, top - 150 * s)], fill=color, width=max(2, int(9 * s)))


def kneel(d, x, y, s, color, bow=0.0):
    # kneeling figure seen from behind: folded legs, torso, bowed head
    d.ellipse((x - 70 * s, y - 50 * s, x + 70 * s, y + 10 * s), fill=color)
    d.polygon([(x - 56 * s, y - 30 * s), (x + 56 * s, y - 30 * s), (x + 46 * s, y - 210 * s), (x - 46 * s, y - 210 * s)], fill=color)
    hr = 36 * s
    hy = y - 210 * s - hr + 10 * s + bow * 26 * s
    d.ellipse((x - hr, hy - hr, x + hr, hy + hr), fill=color)


def locomotive(d, lx, gy, t, moving, color=(34, 32, 32)):
    d.rounded_rectangle((lx, gy - 230, lx + 430, gy - 70), radius=40, fill=color)
    d.rectangle((lx - 20, gy - 300, lx + 130, gy - 70), fill=color)
    d.rectangle((lx - 34, gy - 316, lx + 144, gy - 296), fill=color)
    d.rectangle((lx + 330, gy - 330, lx + 372, gy - 226), fill=color)
    d.polygon([(lx + 318, gy - 352), (lx + 384, gy - 352), (lx + 372, gy - 326), (lx + 330, gy - 326)], fill=color)
    d.polygon([(lx + 430, gy - 120), (lx + 500, gy - 20), (lx + 430, gy - 20)], fill=color)
    d.rectangle((lx + 20, gy - 270, lx + 100, gy - 210), fill=(222, 190, 120))
    d.ellipse((lx + 400, gy - 210, lx + 446, gy - 164), fill=(250, 236, 180))
    rot = t * 9 if moving else 0.0
    for wx in (lx + 70, lx + 210, lx + 350):
        d.ellipse((wx - 58, gy - 116, wx + 58, gy), fill=(20, 18, 18))
        for k in range(4):
            a = rot + k * math.pi / 4
            d.line([(wx - 48 * math.cos(a), gy - 58 - 48 * math.sin(a)), (wx + 48 * math.cos(a), gy - 58 + 48 * math.sin(a))],
                   fill=(70, 66, 62), width=6)
    return lx + 352, gy - 352


def steam(img, cx, cy, t, n=9, life=3.2, drift=-70, color=(214, 214, 218)):
    for k in range(n):
        age = (t + k * life / n) % life
        kk = age / life
        r = int(lerp(50, 230, kk)) // 8 * 8 + 8
        al = int(160 * (1 - kk) * min(1.0, kk * 6)) // 20 * 20
        if al > 0:
            paste_c(img, puff(r, color, al), cx + drift * age, cy - 95 * age)


def station_bg(d, with_train_gap=True):
    d.rectangle((330, 640, CW + 40, 1185), fill=(132, 98, 80))
    d.polygon([(300, 650), (812, 520), (CW + 80, 650)], fill=(98, 72, 60))
    for i in range(5):
        x = 400 + i * 180
        d.rounded_rectangle((x, 770, x + 96, 980), radius=46, fill=(70, 54, 48))
        d.rounded_rectangle((x + 10, 780, x + 86, 970), radius=38, fill=(198, 182, 150) if i % 2 else (176, 160, 130))
    d.ellipse((766, 560, 858, 652), fill=(236, 230, 214), outline=(60, 46, 40), width=6)
    d.rectangle((0, 1185, CW, 1265), fill=(96, 92, 88))
    d.rectangle((0, 1265, CW, CH), fill=(74, 70, 66))
    for x in range(-40, CW, 160):
        d.line([(x, 1265), (x - 260, CH)], fill=(84, 80, 76), width=4)



def name_tag(img, x, y, text):
    # a yellow name pill pointing down at a figure; y is where the pointer tip ends (just above the head or hat).
    # 'NAME~role' adds a smaller second line saying who the person is (e.g. 'ITŌ~LÍDER JAPONÉS').
    if not text:
        return
    name, _, role = text.partition('~')
    d = ImageDraw.Draw(img)
    f, fr = font('sbold', 46), font('bold', 30)
    w = max(f.getlength(name), fr.getlength(role) if role else 0) + 44
    h = 100 if role else 68
    x = min(max(x, CX - 390 + w / 2), CX + 390 - w / 2)
    x0, y0 = x - w / 2, y - h - 18
    d.rounded_rectangle((x0, y0, x0 + w, y0 + h), radius=30, fill=YELLOW)
    d.polygon([(x - 15, y0 + h - 2), (x + 15, y0 + h - 2), (x, y)], fill=YELLOW)
    if role:
        d.text((x, y0 + 36), name, font=f, fill=(20, 18, 18), anchor='mm')
        d.text((x, y0 + 77), role, font=fr, fill=(54, 44, 20), anchor='mm')
    else:
        d.text((x, y0 + h / 2 + 2), name, font=f, fill=(20, 18, 18), anchor='mm')

@reg('station')
class Station(Scene):
    # Harbin-style station platform, 1909. arg: arrive (train pulls in, crowd waits) | guard (honor guard, top-hat official walks the line)
    # | spot (same, a yellow ring closes on the official) | hats (four top-hat men with question marks) | wait (no train, a man in the crowd, a glint)
    move = 'pan_l'

    def setup(self):
        r = self.rng
        self.mode = (self.args[0] if self.args else '') or 'arrive'
        self.tag = self.args[1] if len(self.args) > 1 else ''
        if self.mode == 'spot':
            self.move = 'crash'
        kinds = ['top', 'cap', 'fedora', 'bare', 'soldier']
        self.back = [(360 + i * 92 + r.uniform(-18, 18), 1248, r.uniform(0.40, 0.48), r.uniform(0, 6), kinds[i % 5]) for i in range(10)]
        self.front = [(30 + i * 176 + r.uniform(-25, 25), 1960, r.uniform(1.06, 1.22), r.uniform(0, 6), ['top', 'bare', 'fedora', 'cap'][i % 4])
                      for i in range(8)]
        self.guard = [(190 + i * 128, 1305, 0.6, r.uniform(0, 6)) for i in range(8)]
        self.motes = Motes(r, 24, (236, 232, 222), area=(0, 300, CW, 1700), v=(-6, 6, -12, 4))

    def make_static(self):
        img = vgrad(CW, CH, (182, 188, 194), (132, 130, 128)).copy()
        station_bg(ImageDraw.Draw(img))
        return img

    def dyn(self, img, d, t, u):
        a = 2 * math.pi * (9.5 / 12)
        d.line([(812, 606), (812 + 26 * math.sin(a), 606 - 26 * math.cos(a))], fill=(40, 30, 26), width=6)
        d.line([(812, 606), (812, 568)], fill=(40, 30, 26), width=4)
        moving = self.mode == 'arrive'
        if self.mode != 'wait':
            lx = lerp(-520, -60, ease_out(clamp(t / 2.2))) if moving else -60
            cx, cy = locomotive(d, lx, 1190, t, moving and t < 2.2)
            steam(img, cx, cy, t)
            d = ImageDraw.Draw(img)
        for (x, y, s, ph, k) in self.back:
            wave = 'manse' if (moving and k in ('bare', 'fedora') and t > 1.0) else 'stand'
            figure(d, x + 4 * math.sin(t * 1.5 + ph), y, s, (58, 50, 46), k, t, ph, wave)
        if self.mode in ('guard', 'spot'):
            for (x, y, s, ph) in self.guard:
                figure(d, x, y, s, (40, 44, 40), 'soldier', t, ph)
            wx = lerp(260, 820, u) if self.mode == 'guard' else lerp(430, 650, u)
            figure(d, wx, 1352, 0.78, (22, 20, 20), 'top', t, 0.0, 'walk')
            if self.mode == 'spot':
                # yellow ring closing in on the small old man in the top hat
                _, _, top = head_of(1352, 0.78)
                k = ease_out(clamp((u - 0.12) / 0.45))
                r = lerp(330, 135, k) + 5 * math.sin(t * 9)
                cyy = top + 120
                d.ellipse((wx - r, cyy - r, wx + r, cyy + r), outline=YELLOW, width=10)
            _, _, wtop = head_of(1352, 0.78)
            name_tag(img, wx, wtop - (190 if self.mode == 'spot' else 60), self.tag)
            d = ImageDraw.Draw(img)
        if self.mode == 'hats':
            # several men in top hats - which one is Ito?
            fq = font('sblack', 120)
            for i in range(4):
                hx = 250 + i * 262 + 26 * math.sin(t * 0.8 + i) - 30
                figure(d, hx, 1340, 0.7, (26, 24, 24), 'top', t, i * 1.1, 'walk')
                _, _, top = head_of(1340, 0.7)
                if u > 0.15 + i * 0.13:
                    d.text((hx, top - 24), '?', font=fq, fill=YELLOW, anchor='mb')
        for (x, y, s, ph, k) in self.front:
            figure(d, x + 6 * math.sin(t * 1.2 + ph), y, s, (20, 18, 18), k, t, ph)
        if self.mode == 'wait':
            # the man in the crowd; a glint of metal at his coat
            fx, fy, fs = CX - 40, 1380, 1.0
            figure(d, fx + 3 * math.sin(t), fy, fs, (12, 10, 10), 'fedora', t, 0.4)
            _, _, top = head_of(fy, fs)
            g = clamp(1 - abs(u - 0.55) / 0.2)
            if g > 0:
                paste_c(img, glow(120, (255, 244, 210), int(230 * g) // 20 * 20 + 10), fx + 30 * fs, top + 175 * fs)
            if u > 0.12:
                name_tag(img, fx, top - 24, self.tag)
            d = ImageDraw.Draw(img)
        self.motes.draw(d, t)


@reg('shot')
class Shot(Scene):
    # A man bursts from the crowd and fires three times at a top-hat official.
    # violence full: the official is hit (blood spray), falls, and blood pools on the platform.
    # arg 'after': the aftermath - the official on the ground in a pool of blood, people bending over him.
    move = 'crash'
    SHOTS = (0.45, 0.72, 0.99)
    FALL = 1.12

    MORE = (0.32, 0.6, 0.88)

    def setup(self):
        r = self.rng
        self.mode = self.args[0] if self.args else ''
        self.tags = ((self.args[1] if len(self.args) > 1 else ''), (self.args[2] if len(self.args) > 2 else ''))
        self.after = self.mode == 'after'
        if self.after:
            self.move = 'push'
        if self.mode == 'aim':
            self.move = 'crash'
        self.crowd = [(110 + i * 135 + r.uniform(-20, 20), 1190, r.uniform(0.46, 0.52), r.uniform(0, 6), ['top', 'cap', 'fedora', 'bare'][i % 4])
                      for i in range(9)]
        self.side = [(70, 1420, 0.8, 0.4, 'cap'), (170, 1450, 0.82, 1.7, 'top'), (1150, 1430, 0.8, 2.5, 'fedora'), (1250, 1460, 0.84, 3.3, 'bare')]
        self.front = [(60 + i * 230 + r.uniform(-30, 30), 2190, r.uniform(1.25, 1.4), r.uniform(0, 6), ['bare', 'fedora', 'cap', 'top'][i % 4])
                      for i in range(6)]
        self.drops = [[(r.uniform(80, 340), r.uniform(-420, -80), r.uniform(5, 11)) for _ in range(14)] for _ in self.SHOTS]

    def make_static(self):
        img = vgrad(CW, CH, (150, 156, 162), (104, 100, 98)).copy()
        station_bg(ImageDraw.Draw(img))
        return img.filter(ImageFilter.GaussianBlur(6))

    def fired(self, t):
        return sum(1 for ts in self.SHOTS if t >= ts)

    def dyn(self, img, d, t, u):
        if self.after:
            return self.dyn_after(img, d, t, u)
        if self.mode == 'aim':
            return self.dyn_aim(img, d, t, u)
        if self.mode == 'more':
            return self.dyn_more(img, d, t, u)
        n = self.fired(t)
        recoil = min(1.0, n) * ease_out(clamp((t - self.SHOTS[0]) / 0.6))
        for (x, y, s, ph, k) in self.crowd:
            away = (-1 if x < CX else 1) * 60 * recoil
            figure(d, x + away, y, s, (66, 58, 54), k, t, ph)
        ox, oy, os_ = 760 - 20 * min(u, 0.4), 1330, 0.9
        _, _, otop = head_of(oy, os_)
        fall = ease_in(clamp((t - self.FALL) / 0.55)) if violent() else 0.0
        if violent() and t > self.FALL:
            blood_pool(d, ox + 230 * os_, oy - 6, 190 * os_ * ease_out(clamp((t - self.FALL - 0.3) / 2.2)))
        paste_figure(img, ox, oy, os_, (26, 24, 24), 'top', t, 0.0, -86 * fall, 'walk' if n == 0 else 'stand')
        d = ImageDraw.Draw(img)
        if violent():
            for i, ts in enumerate(self.SHOTS):
                spray(d, self.drops[i], ts, t, ox + 20, otop + 110 * os_ + i * 18)
        ax = lerp(200, 330, ease_out(clamp(t / 0.45)))
        ay, s = 1345, 0.95
        person(d, ax, ay, s, (14, 12, 12), 'stand', 0, None, t)
        _, _, top = head_of(ay, s)
        sx, sy = ax + 46 * s, top + 44 * s
        ex, ey = sx + 200 * s, sy + 8 * s
        d.line([(sx, sy), (ex, ey)], fill=(14, 12, 12), width=int(24 * s))
        d.rectangle((ex, ey - 16, ex + 46, ey + 6), fill=(14, 12, 12))
        for ts in self.SHOTS:
            if ts <= t < ts + 0.16:
                k = 1 - (t - ts) / 0.16
                paste_c(img, glow(260, (255, 236, 170), int(255 * k) // 20 * 20), ex + 60, ey - 6)
            if ts <= t < ts + 1.6:
                age = t - ts
                paste_c(img, puff(int(40 + 60 * age) // 8 * 8 + 8, (220, 220, 220), int(120 * (1 - age / 1.6)) // 20 * 20 + 20), ex + 60 + 40 * age, ey - 30 * age)
        d = ImageDraw.Draw(img)
        for (x, y, s2, ph, k) in self.side:
            figure(d, x + (-50 if x < CX else 50) * recoil, y, s2, (30, 28, 28), k, t, ph)
        for (x, y, s2, ph, k) in self.front:
            figure(d, x, y, s2, (16, 14, 14), k, t, ph)
        name_tag(img, ax, top - 24, self.tags[0])
        if fall < 0.05:
            name_tag(img, ox, otop - 70, self.tags[1])

    def arm(self, d, ax, ay, s, deg):
        person(d, ax, ay, s, (14, 12, 12), 'stand', 0, None, 0.0)
        _, _, top = head_of(ay, s)
        sx, sy = ax + 46 * s, top + 44 * s
        a = math.radians(deg)
        ex, ey = sx + 200 * s * math.cos(a), sy + 200 * s * math.sin(a)
        d.line([(sx, sy), (ex, ey)], fill=(14, 12, 12), width=int(24 * s))
        gx, gy = ex + 50 * math.cos(a), ey + 50 * math.sin(a)
        d.line([(ex, ey), (gx, gy)], fill=(14, 12, 12), width=20)
        d.line([(ex + 4, ey + 2), (ex + 4 - 26 * math.sin(a) * -1, ey + 26 * math.cos(a))], fill=(14, 12, 12), width=14)
        return gx, gy

    def dyn_aim(self, img, d, t, u):
        # the moment before: the old man walks on, the shooter steps out and slowly raises his arm. No shot.
        for (x, y, s, ph, k) in self.crowd:
            figure(d, x, y, s, (66, 58, 54), k, t, ph)
        ox, oy, os_ = lerp(690, 790, u), 1330, 0.9
        paste_figure(img, ox, oy, os_, (26, 24, 24), 'top', t, 0.0, 0, 'walk')
        d = ImageDraw.Draw(img)
        ax = lerp(130, 330, ease_out(clamp(u / 0.35)))
        deg = lerp(74, -4, smooth(clamp((u - 0.22) / 0.55)))
        self.arm(d, ax, 1345, 0.95, deg)
        for (x, y, s2, ph, k) in self.side:
            figure(d, x, y, s2, (30, 28, 28), k, t, ph)
        for (x, y, s2, ph, k) in self.front:
            figure(d, x, y, s2, (16, 14, 14), k, t, ph)
        _, _, top = head_of(1345, 0.95)
        _, _, otop = head_of(oy, os_)
        if u > 0.3:
            name_tag(img, ax, top - 24, self.tags[0])
        name_tag(img, ox, otop - 70, self.tags[1])

    def dyn_more(self, img, d, t, u):
        # Ito already down; the shooter turns on the officials behind him, three more shots, three men fall
        n = sum(1 for ts in self.MORE if t >= ts)
        rec = min(1.0, n) * ease_out(clamp((t - self.MORE[0]) / 0.6))
        for (x, y, s, ph, k) in self.crowd:
            figure(d, x + (-1 if x < CX else 1) * 70 * (0.6 + 0.4 * rec), y, s, (66, 58, 54), k, t, ph)
        bx, by, bs = 470, 1330, 0.9
        if violent():
            blood_pool(d, bx + 230 * bs, by - 6, 200 * bs)
        paste_figure(img, bx, by, bs, (26, 24, 24), 'top', 0.0, 0.0, -86 if violent() else 0)
        d = ImageDraw.Draw(img)
        tg = [(860, 1325, 0.84, 'top'), (985, 1340, 0.82, 'cap'), (1110, 1330, 0.8, 'fedora')]
        for i, (x, y, s, k) in enumerate(tg):
            ts = self.MORE[i]
            fall = ease_in(clamp((t - ts - 0.08) / 0.5)) if violent() else 0.0
            paste_figure(img, x, y, s, (30, 28, 28), k, t, i * 1.3, -80 * fall, 'stand')
            d = ImageDraw.Draw(img)
            if violent():
                _, _, top = head_of(y, s)
                spray(d, self.drops[i][:8], ts, t, x + 10, top + 120 * s, life=0.5)
        gx, gy = self.arm(d, 300, 1345, 0.95, -3)
        for ts in self.MORE:
            if ts <= t < ts + 0.16:
                k = 1 - (t - ts) / 0.16
                paste_c(img, glow(260, (255, 236, 170), int(255 * k) // 20 * 20), gx + 14, gy - 4)
            if ts <= t < ts + 1.4:
                age = t - ts
                paste_c(img, puff(int(40 + 60 * age) // 8 * 8 + 8, (220, 220, 220), int(120 * (1 - age / 1.4)) // 20 * 20 + 20), gx + 20 + 40 * age, gy - 30 * age)
        d = ImageDraw.Draw(img)
        for (x, y, s2, ph, k) in self.side:
            figure(d, x + (-50 if x < CX else 50) * rec, y, s2, (30, 28, 28), k, t, ph)
        for (x, y, s2, ph, k) in self.front:
            figure(d, x, y, s2, (16, 14, 14), k, t, ph)
        _, _, top = head_of(1345, 0.95)
        name_tag(img, 300, top - 24, self.tags[0])

    def dyn_after(self, img, d, t, u):
        for (x, y, s, ph, k) in self.crowd:
            figure(d, x + (40 if x > CX else -40), y, s, (66, 58, 54), k, t, ph)
        bx, by, bs = 470, 1330, 0.9
        if violent():
            blood_pool(d, bx + 230 * bs, by - 6, 200 * bs * (0.85 + 0.15 * ease_out(clamp(t / 3.0))))
            paste_figure(img, bx, by, bs, (26, 24, 24), 'top', 0.0, 0.0, -86)
        else:
            paste_figure(img, bx, by, bs, (26, 24, 24), 'top', 0.0, 0.0, 0)
        d = ImageDraw.Draw(img)
        kneel(d, bx + 170, by + 60, 0.75, (30, 28, 28), bow=0.8)
        kneel(d, bx + 420, by + 70, 0.75, (30, 28, 28), bow=0.9)
        for i, (x, ph) in enumerate([(250, 0.3), (930, 1.1), (1080, 2.0)]):
            figure(d, x + 8 * math.sin(t * 2 + ph), 1400 + i * 25, 0.82, (22, 20, 20), ['top', 'soldier', 'cap'][i], t, ph)
        for (x, y, s2, ph, k) in self.front:
            figure(d, x, y, s2, (16, 14, 14), k, t, ph)

    def shots(self):
        return self.MORE if self.mode == 'more' else self.SHOTS

    def kick(self, t):
        if self.after or self.mode == 'aim':
            return 0.0
        return sum(max(0.0, 1 - (t - ts) / 0.25) for ts in self.shots() if t >= ts) * 0.9

    def flash(self, t):
        if self.after or self.mode == 'aim':
            return 0.0
        return 0.22 if any(ts <= t < ts + 0.07 for ts in self.shots()) else 0.0

    def events(self):
        if self.after:
            return [(0.1, 'thump')]
        if self.mode == 'aim':
            # heartbeat, getting faster
            return [(x, 'thump') for x in (0.2, 0.75, 1.22, 1.62, 1.95, 2.24, 2.48, 2.68, 2.86) if x < self.dur - 0.05]
        if self.mode == 'more':
            out = [(ts, 'hit') for ts in self.MORE if ts < self.dur] + [(self.MORE[0], 'flash')]
            if violent() and self.MORE[-1] + 0.6 < self.dur:
                out.append((self.MORE[-1] + 0.6, 'thump'))
            return out
        out = [(ts, 'hit') for ts in self.SHOTS if ts < self.dur] + [(self.SHOTS[0], 'flash')]
        if violent() and self.FALL + 0.5 < self.dur:
            out.append((self.FALL + 0.5, 'thump'))
        return out


@reg('arrest')
class Arrest(Scene):
    # Soldiers close in from both sides on a man shouting with both arms raised; with violence full they tackle him to the ground.
    move = 'pull'

    def setup(self):
        r = self.rng
        self.crowd = [(120 + i * 150 + r.uniform(-20, 20), 1190, r.uniform(0.46, 0.52), r.uniform(0, 6), ['top', 'cap', 'fedora', 'bare'][i % 4])
                      for i in range(8)]
        self.left = [(-60 - i * 150, 1350 + i * 45, 0.85, r.uniform(0, 6)) for i in range(3)]
        self.right = [(CW + 60 + i * 150, 1350 + i * 45, 0.85, r.uniform(0, 6)) for i in range(3)]
        self.tf = min(2.0, 0.62 * self.dur)
        self.tag = self.args[0] if self.args else ''

    def make_static(self):
        img = vgrad(CW, CH, (160, 164, 170), (110, 106, 104)).copy()
        station_bg(ImageDraw.Draw(img))
        return img.filter(ImageFilter.GaussianBlur(5))

    def dyn(self, img, d, t, u):
        for (x, y, s, ph, k) in self.crowd:
            figure(d, x, y, s, (70, 62, 58), k, t, ph)
        k = ease_out(clamp(t / 1.8))
        tack = ease_in(clamp((t - self.tf) / 0.4)) if violent() else 0.0
        paste_figure(img, CX, 1340, 0.95, (14, 12, 12), 'bare', t, 0.0, 78 * tack, 'manse' if tack < 0.5 else 'stand')
        d = ImageDraw.Draw(img)
        for i, (x, y, s, ph) in enumerate(self.left):
            tx = 360 - i * 110 + 160 * tack
            figure(d, lerp(x, tx, k), y, s, (36, 40, 36), 'soldier', t, ph, 'walk' if k < 0.98 else 'stand')
        for i, (x, y, s, ph) in enumerate(self.right):
            tx = 940 + i * 110 - 120 * tack
            figure(d, lerp(x, tx, k), y, s, (36, 40, 36), 'soldier', t, ph, 'walk' if k < 0.98 else 'stand')
        if tack < 0.3:
            _, _, top = head_of(1340, 0.95)
            name_tag(img, CX, top - 150, self.tag)

    def kick(self, t):
        return max(0.0, 1 - (t - self.tf - 0.4) / 0.3) * 0.8 if violent() and t >= self.tf + 0.4 else 0.0

    def events(self):
        out = [(0.1, 'thump')]
        if violent() and self.tf + 0.4 < self.dur:
            out.append((self.tf + 0.4, 'impact'))
        return out


@reg('gallows')
class Gallows(Scene):
    # Prison yard at dawn, guards on both sides. violence full: a man in white stands on the trapdoor, it drops and the rope snaps taut.
    # mild: the empty gallows with the rope swinging.
    move = 'push'

    def setup(self):
        r = self.rng
        self.guards = [(150 + i * 110, 1760 + (i % 2) * 30, 0.9, r.uniform(0, 6)) for i in range(3)] + \
                      [(1150 - i * 110, 1760 + (i % 2) * 30, 0.9, r.uniform(0, 6)) for i in range(3)]
        self.td = min(1.4, 0.55 * self.dur)
        self.motes = Motes(r, 30, (230, 220, 200), area=(150, 400, 1150, 1500), v=(-6, 6, -12, 4))

    def make_static(self):
        img = vgrad(CW, CH, (78, 86, 102), (156, 142, 128)).copy()
        d = ImageDraw.Draw(img)
        for row in range(10):
            y = 420 + row * 56
            off = 0 if row % 2 else 60
            for x in range(-120 + off, CW, 120):
                d.rectangle((x + 3, y + 3, x + 117, y + 53), fill=(96 + (x * 7 + row * 13) % 12, 80, 72))
        d.rectangle((0, 980, CW, CH), fill=(92, 84, 76))
        d.rectangle((420, 700, 450, 1260), fill=(52, 38, 30))
        d.rectangle((850, 700, 880, 1260), fill=(52, 38, 30))
        d.rectangle((400, 680, 900, 720), fill=(52, 38, 30))
        d.rectangle((360, 1260, 940, 1290), fill=(62, 46, 36))
        d.rectangle((360, 1290, 940, 1500), fill=(40, 30, 24))
        for i in range(6):
            d.rectangle((250 + i * 22, 1500 - i * 40, 360, 1500 - i * 40 + 14), fill=(56, 42, 34))
        return img

    def dyn(self, img, d, t, u):
        dropped = t >= self.td
        rx = 650
        if violent():
            if not dropped:
                person(d, rx, 1260, 0.95, (226, 222, 212), 'stand', 0, None, t)
                hy, hr, _ = head_of(1260, 0.95)
                d.line([(rx, 720), (rx, hy - hr)], fill=(150, 130, 96), width=6)
            else:
                sw = 10 * math.sin((t - self.td) * 5) * math.exp(-(t - self.td) * 0.8)
                d.line([(rx, 720), (rx + sw, 1290)], fill=(150, 130, 96), width=7)
            a = ease_out(clamp((t - self.td) / 0.25)) if dropped else 0.0
            d.polygon([(560, 1260), (740, 1260), (740 - 10 * a, 1260 + 170 * a + 8), (560 + 10 * a, 1260 + 170 * a + 8)], fill=(70, 52, 40))
        else:
            sw = 26 * math.sin(t * 1.6)
            d.line([(rx, 720), (rx + sw, 1080)], fill=(150, 130, 96), width=6)
            d.ellipse((rx + sw - 40, 1080, rx + sw + 40, 1170), outline=(150, 130, 96), width=6)
        for (x, y, s, ph) in self.guards:
            figure(d, x, y, s, (26, 30, 28), 'soldier', t, ph)
        self.motes.draw(d, t)

    def kick(self, t):
        return max(0.0, 1 - (t - self.td) / 0.3) * 0.7 if violent() and t >= self.td else 0.0

    def events(self):
        return [(self.td, 'impact')] if violent() and self.td < self.dur else [(0.1, 'thump')]


@reg('prison')
class Prison(Scene):
    # Prison cell with a high barred window and a beam of light. arg: write (a man writes with a brush) | empty
    move = 'push'

    def setup(self):
        self.motes = Motes(self.rng, 40, (236, 222, 190), area=(300, 700, 1000, 1600), v=(-6, 6, -10, 6))

    def make_static(self):
        img = vgrad(CW, CH, (44, 38, 34), (24, 20, 18)).copy()
        d = ImageDraw.Draw(img)
        for row in range(0, 30):
            y = 400 + row * 56
            off = 0 if row % 2 else 60
            for x in range(-120 + off, CW, 120):
                d.rectangle((x + 3, y + 3, x + 117, y + 53), fill=(58 + (x * 7 + row * 13) % 14, 46, 40))
        d.rectangle((520, 560, 780, 760), fill=(196, 206, 214))
        for x in range(540, 780, 48):
            d.rectangle((x, 560, x + 12, 760), fill=(30, 28, 28))
        d.rectangle((0, 1560, CW, CH), fill=(36, 30, 28))
        soft_paste(img, [[(520, 760), (780, 760), (1040, 1600), (360, 1600)]], (236, 226, 200), 70, 18)
        d = ImageDraw.Draw(img)
        d.rectangle((470, 1470, 830, 1500), fill=(80, 62, 48))
        d.rectangle((490, 1500, 520, 1580), fill=(70, 54, 42))
        d.rectangle((780, 1500, 810, 1580), fill=(70, 54, 42))
        d.rectangle((560, 1440, 760, 1472), fill=(232, 226, 210))
        return img

    def dyn(self, img, d, t, u):
        if self.arg != 'empty':
            x, y = 640, 1460
            d.ellipse((x - 110, y - 30, x + 110, y + 60), fill=(16, 14, 14))
            d.polygon([(x - 80, y), (x + 80, y), (x + 62, y - 230), (x - 62, y - 230)], fill=(16, 14, 14))
            d.ellipse((x - 44, y - 320, x + 44, y - 232), fill=(16, 14, 14))
            hx = x + 70 + 30 * math.sin(t * 3.2)
            d.line([(x + 50, y - 190), (hx, y - 30)], fill=(16, 14, 14), width=26)
            d.line([(hx, y - 30), (hx + 8, y - 4)], fill=(10, 10, 10), width=6)
        self.motes.draw(d, t)


@reg('dig')
class Dig(Scene):
    # Dusk hillside, a team digging with shovels: the search for a grave.
    move = 'pan_r'

    def setup(self):
        r = self.rng
        self.diggers = [(170 + i * 190 + r.uniform(-20, 20), 1500 + (i % 2) * 70, r.uniform(0.78, 0.9), r.uniform(0, 6)) for i in range(6)]
        self.dirt = [(r.uniform(0, 1), r.uniform(0, 6)) for _ in range(40)]

    def make_static(self):
        img = vgrad(CW, CH, (226, 150, 96), (70, 50, 66)).copy()
        d = ImageDraw.Draw(img)
        mountains(d, 1150, (92, 64, 72), self.seed, 120)
        mountains(d, 1300, (64, 46, 52), self.seed + 1, 90)
        d.rectangle((0, 1380, CW, CH), fill=(58, 42, 36))
        for i in range(5):
            x = 180 + i * 230
            d.ellipse((x - 120, 1520, x + 120, 1600), fill=(40, 30, 26))
        for x in (300, 700, 1080):
            d.line([(x, 1420), (x, 1300)], fill=(200, 190, 170), width=6)
            d.polygon([(x, 1300), (x + 60, 1320), (x, 1340)], fill=(210, 60, 50))
        return img

    def dyn(self, img, d, t, u):
        col = (20, 16, 18)
        for (x, y, s, ph) in self.diggers:
            person(d, x, y, s, col, 'stand', ph, 'cap', t)
            _, _, top = head_of(y, s)
            a = 0.9 + 0.6 * math.sin(t * 4 + ph)
            hx, hy = x + 40 * s, top + 60 * s
            bx, by = hx + math.cos(a) * 190 * s, hy + math.sin(a) * 190 * s
            d.line([(hx - 60 * s * math.cos(a), hy - 60 * s * math.sin(a)), (bx, by)], fill=col, width=max(3, int(10 * s)))
            d.polygon([(bx - 20 * s, by), (bx + 20 * s, by), (bx + 10 * s, by + 40 * s), (bx - 10 * s, by + 40 * s)], fill=col)
            for (k, p2) in self.dirt[:6]:
                age = (t * 1.3 + k + ph) % 1.0
                dx = x + 60 * s + 160 * age
                dy = y - 40 * s - 220 * age * (1 - age) * 2.2
                d.ellipse((dx - 7, dy - 7, dx + 7, dy + 7), fill=(92, 70, 56))


@reg('blood_flag')
class BloodFlag(Scene):
    # Winter birch forest. Men kneel before a Korean flag while four red characters appear on it one by one.
    move = 'push'
    TEXT = '大韓獨立'

    def setup(self):
        r = self.rng
        self.inn = 'inn' in self.args
        self.oath = 'oath' in self.args
        self.trunks = [(r.uniform(0, CW), r.uniform(24, 50)) for _ in range(14)]
        if self.inn:
            self.snow = Motes(r, 40, (250, 214, 150), area=(100, 300, 1200, 1800), r=(1, 3), v=(-6, 6, -10, 6))
        else:
            self.snow = Motes(r, 70, (238, 240, 244), area=(0, 300, CW, 2000), r=(2, 5), v=(-10, 10, 50, 90))
        self.men = [(260 + i * 156, 1640 + (i % 2) * 40) for i in range(6)]

    def make_static(self):
        if self.inn:
            # a small room at an inn: plank walls, a lamp, wooden floor
            img = vgrad(CW, CH, (40, 30, 24), (66, 48, 36)).copy()
            d = ImageDraw.Draw(img)
            for x in range(0, CW, 96):
                d.line([(x, 300), (x, 1560)], fill=(30, 22, 18), width=5)
            d.rectangle((0, 1560, CW, CH), fill=(58, 42, 32))
            for y in range(1600, CH, 80):
                d.line([(0, y), (CW, y)], fill=(48, 34, 26), width=4)
            paste_c(img, glow(520, (255, 190, 110), 120), CX, 520)
            d.rectangle((CX - 26, 380, CX + 26, 470), fill=(230, 196, 120))
            d.line([(290, 630), (290, 1310)], fill=(70, 54, 42), width=10)
            d.line([(1006, 630), (1006, 1310)], fill=(70, 54, 42), width=10)
            d.rectangle((300, 650, 996, 860), fill=(240, 238, 230))
            return img
        img = vgrad(CW, CH, (60, 66, 76), (120, 124, 130)).copy()
        d = ImageDraw.Draw(img)
        for (x, w) in self.trunks:
            d.rectangle((x, 300, x + w, 1600), fill=(196, 196, 190))
            for k in range(6):
                yy = 380 + k * 190 + (int(x) % 70)
                d.rectangle((x, yy, x + w * 0.7, yy + 16), fill=(60, 58, 56))
        d.rectangle((0, 1560, CW, CH), fill=(218, 222, 226))
        d.line([(290, 630), (290, 1310)], fill=(70, 54, 42), width=10)
        d.line([(1006, 630), (1006, 1310)], fill=(70, 54, 42), width=10)
        d.rectangle((300, 650, 996, 860), fill=(240, 238, 230))
        return img

    def dyn(self, img, d, t, u):
        # the four characters go on plain cloth above the flag design so no stroke touches the trigrams
        taegukgi(d, 300, 860, 696, 440, t * 0.3, 0.0)
        f = font('serif', 140)
        n = len(self.TEXT)
        for i, ch in enumerate('' if self.oath else self.TEXT):
            k = clamp((u - 0.12 - i * 0.16) / 0.12)
            if k <= 0:
                continue
            x = 300 + 696 * (i + 0.5) / n
            col = (int(lerp(220, 150, k)), int(lerp(120, 18, k)), int(lerp(120, 24, k)))
            d.text((x, 682), ch, font=f, fill=col, anchor='mt')
        for (x, y) in self.men:
            if violent() and not self.oath:
                hx, hy = x - 96, y - 330
                rr = min(46, 10 + 14 * t)
                d.ellipse((hx - rr, y + 6 - rr * 0.3, hx + rr, y + 6 + rr * 0.3), fill=BLOOD)
                for j in range(3):
                    age = (t * 1.1 + j / 3 + x * 0.001) % 1.0
                    dy = hy + 40 + (y - hy - 40) * age * age
                    d.ellipse((hx - 6, dy - 9, hx + 6, dy + 9), fill=BLOOD)
            kneel(d, x, y, 1.0, (26, 24, 26), bow=0.5 + 0.5 * math.sin(t * 1.4 + x))
            if violent() and not self.oath:
                d.line([(x - 40, y - 190), (x - 96, y - 318)], fill=(26, 24, 26), width=24)
                d.ellipse((x - 112, y - 346, x - 80, y - 306), fill=(26, 24, 26))
                d.ellipse((x - 102, y - 322, x - 90, y - 308), fill=BLOOD)
        self.snow.draw(d, t)

    def events(self):
        out = []
        for i in range(0 if self.oath else len(self.TEXT)):
            tt = (0.12 + i * 0.16) * self.dur
            if tt < self.dur:
                out.append((tt, 'thump'))
        return out


@reg('photo')
class Photo(Scene):
    # Archival portrait slot. arg: key|NAME|years. Uses photos/<key>.jpg|png|webp when the user has supplied one;
    # otherwise draws a plain silhouette portrait so the cut still works.
    move = 'push'

    def setup(self):
        a = (self.args + ['', '', ''])[:3]
        self.key, self.name, self.years = a
        self.src = None
        for ext in ('.jpg', '.jpeg', '.png', '.webp'):
            p = os.path.join(PHOTO_DIR, self.key + ext)
            if self.key and os.path.exists(p):
                self.src = p
                break
        self.motes = Motes(self.rng, 26, (240, 226, 196), area=(150, 400, 1150, 1500), v=(-8, 8, -16, -4))

    def make_static(self):
        img = vgrad(CW, CH, (30, 26, 24), (58, 50, 44)).copy()
        cw, ch = 560, 660
        card = Image.new('RGB', (cw, ch), (228, 216, 188))
        ix0, iy0, ix1, iy1 = 34, 34, cw - 34, ch - 34
        iw, ih = ix1 - ix0, iy1 - iy0
        if self.src:
            ph = ImageOps.exif_transpose(Image.open(self.src)).convert('L')
            sc = max(iw / ph.width, ih / ph.height)
            ph = ph.resize((int(ph.width * sc) + 1, int(ph.height * sc) + 1), Image.Resampling.LANCZOS)
            left = (ph.width - iw) // 2
            top = int((ph.height - ih) * 0.2)
            ph = ImageOps.autocontrast(ph.crop((left, top, left + iw, top + ih)), cutoff=1)
            card.paste(ImageOps.colorize(ph, (28, 20, 14), (238, 226, 198)), (ix0, iy0))
        else:
            inner = vgrad(iw, ih, (150, 136, 112), (96, 84, 68)).copy()
            dd = ImageDraw.Draw(inner)
            cx = iw // 2
            dd.ellipse((cx - 110, 150, cx + 110, 410), fill=(40, 32, 26))
            dd.polygon([(cx - 70, 380), (cx + 70, 380), (cx + 260, ih), (cx - 260, ih)], fill=(40, 32, 26))
            dd.rounded_rectangle((cx - 270, 520, cx + 270, ih + 40), radius=120, fill=(40, 32, 26))
            card.paste(inner, (ix0, iy0))
        dc = ImageDraw.Draw(card)
        dc.rectangle((ix0, iy1 - 120, ix1, iy1), fill=(20, 16, 14))
        size = 56
        while size > 36 and font('sbold', size).getlength(self.name) > iw - 40:
            size -= 4
        dc.text((cw // 2, iy1 - 82), self.name, font=font('sbold', size), fill=(244, 236, 214), anchor='mm')
        size2 = 38
        while size2 > 24 and font('bold', size2).getlength(self.years) > iw - 30:
            size2 -= 2
        dc.text((cw // 2, iy1 - 30), self.years, font=font('bold', size2), fill=(206, 190, 150), anchor='mm')
        card = card.rotate(-2.0, resample=Image.Resampling.BICUBIC, expand=True, fillcolor=(0, 0, 0))
        mask = Image.new('L', (cw, ch), 255).rotate(-2.0, resample=Image.Resampling.BICUBIC, expand=True)
        x0, y0 = CX - card.width // 2, 650
        shadow = Image.new('RGBA', card.size, (0, 0, 0, 0))
        shadow.putalpha(mask.point(lambda v: v * 0.55).filter(ImageFilter.GaussianBlur(10)))
        img.paste((8, 6, 6), (x0 + 18, y0 + 22, x0 + 18 + card.width, y0 + 22 + card.height), shadow.split()[3])
        img.paste(card, (x0, y0), mask)
        return img

    def dyn(self, img, d, t, u):
        self.motes.draw(d, t)
        if t < 0.18:
            paste_c(img, glow(900, (255, 250, 236), int(200 * (1 - t / 0.18)) // 20 * 20), CX, 900)

    def flash(self, t):
        return 0.25 if t < 0.08 else 0.0

    def events(self):
        return [(0.02, 'flash')]


@reg('movie')
class Movie(Scene):
    # 'Watch it' card for an existing film: title|year · star|also. Text only (no posters or stills).
    move = 'push'

    def setup(self):
        a = (self.args + ['', '', ''])[:3]
        self.title, self.line2, self.also = a
        self.motes = Motes(self.rng, 50, (250, 240, 210), area=(100, 300, 1200, 1500), r=(1, 4), v=(-6, 6, -10, 10))

    def make_static(self):
        img = vgrad(CW, CH, (12, 12, 16), (28, 24, 26)).copy()
        soft_paste(img, [[(CX - 40, 300), (CX + 40, 300), (1180, 1500), (120, 1500)]], (250, 236, 200), 40, 24)
        d = ImageDraw.Draw(img)
        d.rectangle((230, 590, 1066, 1290), fill=(18, 16, 18))
        d.rectangle((300, 620, 996, 1260), fill=(36, 30, 30))
        return img

    def dyn(self, img, d, t, u):
        off = (t * 140) % 70
        for side in (248, 1030):
            y = 590 - off
            while y < 1290:
                if y > 584:
                    d.rectangle((side, y, side + 22, min(1290, y + 34)), fill=(210, 200, 180))
                y += 70
        fl = 0.85 + 0.15 * math.sin(t * 37) * math.sin(t * 11)
        d.text((CX, 700), S.UI['watch'], font=font('bold', 60), fill=YELLOW, anchor='mm')
        size = 170
        while size > 80 and font('sblack', size).getlength(self.title) > 640:
            size -= 6
        c = int(250 * fl)
        d.text((CX, 900), self.title, font=font('sblack', size), fill=(c, int(c * 0.96), int(c * 0.88)), anchor='mm')
        d.text((CX, 1070), self.line2, font=font('bold', 56), fill=(226, 214, 190), anchor='mm')
        if self.also:
            size2 = 44
            while size2 > 30 and font('bold', size2).getlength(self.also) > 640:
                size2 -= 2
            d.text((CX, 1175), self.also, font=font('bold', size2), fill=(170, 160, 140), anchor='mm')
        self.motes.draw(d, t)


@reg('handprint')
class HandPrint(Scene):
    # Old paper with a line of brush characters; a red left-palm print stamps down. The ring finger is short
    # (its first joint was cut off), and a yellow ring points it out. Drawn shapes only, not a copy of a real print.
    move = 'push'
    TEXT = '爲國獻身軍人本分'
    SIDE = '大韓國人安重根書'

    def setup(self):
        self.ts = min(0.55, self.dur * 0.2)
        self.px, self.py = 560, 1010
        self.layer = self.palm()

    def palm(self):
        w, h = 540, 660
        m = Image.new('L', (w, h), 0)
        dm = ImageDraw.Draw(m)
        dm.rounded_rectangle((96, 300, 420, 640), radius=130, fill=255)
        # little, ring (short: first joint missing), middle, index
        for (x0, x1, y0, rad) in ((100, 168, 190, 34), (182, 254, 205, 14), (266, 342, 70, 38), (354, 424, 115, 35)):
            dm.rounded_rectangle((x0, y0, x1, 380), radius=rad, fill=255)
        th = Image.new('L', (w, h), 0)
        ImageDraw.Draw(th).rounded_rectangle((300, 330, 520, 410), radius=40, fill=255)
        th = th.rotate(-38, center=(330, 400))
        m = Image.fromarray(np.maximum(np.asarray(m), np.asarray(th)))
        dm = ImageDraw.Draw(m)
        for (a, b) in (((130, 470), (330, 430)), ((120, 540), (300, 520)), ((330, 420), (260, 600))):
            dm.line([a, b], fill=60, width=7)
        for y in range(70, 380, 26):
            dm.line([(96, y), (430, y + 6)], fill=150, width=3)
        nz = np.asarray(noise_tex(w, h, (200, 200, 200), 55, 1, self.seed % 97)).mean(axis=2) / 255.0
        a = (np.asarray(m, np.float32) * np.clip(nz * 1.25, 0.55, 1.0)).astype(np.uint8)
        alpha = Image.fromarray(a).filter(ImageFilter.GaussianBlur(1.2))
        lay = Image.new('RGBA', (w, h), (168, 24, 30, 0))
        lay.putalpha(alpha)
        return lay

    def make_static(self):
        img = noise_tex(CW, CH, (232, 220, 190), 12, 2, 23).copy()
        d = ImageDraw.Draw(img)
        f = font('serif', 116)
        y = 430
        for ch in self.TEXT:
            d.text((930, y), ch, font=f, fill=(32, 28, 26), anchor='mt')
            y += 128
        fs = font('serif', 52)
        y = 560
        for ch in self.SIDE:
            d.text((262, y), ch, font=fs, fill=(52, 46, 40), anchor='mt')
            y += 58
        return img

    def dyn(self, img, d, t, u):
        if t < self.ts:
            return
        k = clamp((t - self.ts) / 0.1)
        sc = lerp(1.07, 1.0, ease_out(clamp((t - self.ts) / 0.14)))
        lay = self.layer
        if sc != 1.0:
            lay = lay.resize((int(lay.width * sc), int(lay.height * sc)), Image.Resampling.BILINEAR)
        if k < 1.0:
            r, g, b, a = lay.split()
            lay = Image.merge('RGBA', (r, g, b, a.point(lambda v: int(v * k))))
        img.paste(lay, (int(self.px - lay.width / 2), int(self.py - lay.height / 2)), lay)
        hk = ease_out(clamp((u - 0.5) / 0.2))
        if hk > 0:
            d = ImageDraw.Draw(img)
            cx, cy = self.px - 270 + 218, self.py - 330 + 205
            r = lerp(160, 70, hk) + 4 * math.sin(t * 9)
            d.ellipse((cx - r, cy - r, cx + r, cy + r), outline=YELLOW, width=10)

    def kick(self, t):
        return max(0.0, 1 - abs(t - self.ts) / 0.2) * 0.8 if t >= self.ts else 0.0

    def flash(self, t):
        return 0.12 if self.ts <= t < self.ts + 0.06 else 0.0

    def events(self):
        return [(self.ts, 'thump')]


@reg('blackout')
class Blackout(Scene):
    # Hard cut to black: no flash, no label, no grain, no sound. Used to end an episode mid-sentence.
    move = 'still'
    pure = True

    def make_static(self):
        return Image.new('RGB', (CW, CH), (0, 0, 0))


@reg('cast')
class Cast(Scene):
    # "Who is who" card: two archival photo cards side by side, each with a name and a one-line role.
    # args: key1|NAME1|role1|key2|NAME2|role2  (photos/<key>.jpg as for the photo scene)
    move = 'push'

    def setup(self):
        a = (self.args + [''] * 6)[:6]
        self.people = [tuple(a[0:3]), tuple(a[3:6])]
        self.motes = Motes(self.rng, 22, (240, 226, 196), area=(150, 400, 1150, 1500), v=(-8, 8, -16, -4))
        self.cards = [self.card(*p) for p in self.people]

    def card(self, key, name, role):
        cw, ch = 360, 440
        card = Image.new('RGB', (cw, ch), (228, 216, 188))
        ix0, iy0, iw, ih = 22, 22, cw - 44, ch - 44
        src = None
        for ext in ('.jpg', '.jpeg', '.png', '.webp'):
            p = os.path.join(PHOTO_DIR, key + ext)
            if key and os.path.exists(p):
                src = p
                break
        if src:
            ph = ImageOps.exif_transpose(Image.open(src)).convert('L')
            sc = max(iw / ph.width, ih / ph.height)
            ph = ph.resize((int(ph.width * sc) + 1, int(ph.height * sc) + 1), Image.Resampling.LANCZOS)
            left, top = (ph.width - iw) // 2, int((ph.height - ih) * 0.2)
            ph = ImageOps.autocontrast(ph.crop((left, top, left + iw, top + ih)), cutoff=1)
            card.paste(ImageOps.colorize(ph, (28, 20, 14), (238, 226, 198)), (ix0, iy0))
        else:
            card.paste(vgrad(iw, ih, (150, 136, 112), (96, 84, 68)).copy(), (ix0, iy0))
        return card, name, role

    def make_static(self):
        img = vgrad(CW, CH, (30, 26, 24), (58, 50, 44)).copy()
        d = ImageDraw.Draw(img)
        for i, (card, name, role) in enumerate(self.cards):
            cx = CX - 200 + i * 400
            size = 44
            while size > 30 and font('sbold', size).getlength(name) > 380:
                size -= 2
            d.text((cx, 1135), name, font=font('sbold', size), fill=(244, 236, 214), anchor='mm')
            words, lines, cur = role.split(), [], ''
            fr = font('bold', 32)
            for w in words:
                if fr.getlength((cur + ' ' + w).strip()) > 360:
                    lines.append(cur)
                    cur = w
                else:
                    cur = (cur + ' ' + w).strip()
            if cur:
                lines.append(cur)
            for j, ln in enumerate(lines[:3]):
                d.text((cx, 1186 + j * 42), ln, font=fr, fill=YELLOW, anchor='mm')
        return img

    def dyn(self, img, d, t, u):
        for i, (card, name, role) in enumerate(self.cards):
            k = ease_out(clamp((t - 0.08 * i) / 0.45))
            cx = CX - 200 + i * 400 + (1 - k) * (-260 if i == 0 else 260)
            rot = card.rotate(-2 + 4 * i, resample=Image.Resampling.BICUBIC, expand=True, fillcolor=(0, 0, 0))
            m = Image.new('L', card.size, 255).rotate(-2 + 4 * i, resample=Image.Resampling.BICUBIC, expand=True)
            img.paste(rot, (int(cx - rot.width / 2), int(868 - rot.height / 2)), m)
        self.motes.draw(ImageDraw.Draw(img), t)

    def events(self):
        return [(0.05, 'whoosh')]
