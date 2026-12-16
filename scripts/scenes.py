import math
import numpy as np
from PIL import Image, ImageDraw
from core import *

GROUND = 1480
REG = {}
# words drawn inside scenes; render.py overrides these from the episodes file's UI dict (English or Korean)
UI = {
    'next': '다음 화',
    'nodes': ['서울', '도쿄', '뉴욕'],
    'stamp': '기밀',
    'numbers': ['숨진 사람', '불탄 민가', '명', '채'],
}


def reg(name):
    def deco(cls):
        REG[name] = cls
        return cls
    return deco


# ---------------- helpers ----------------
def mountains(d, base_y, color, seed, amp=150):
    rng = np.random.default_rng(seed)
    ph = rng.uniform(0, 6, 3)
    pts = [(0, CH), (0, base_y)]
    for x in np.linspace(0, CW, 60):
        y = base_y - amp * (0.5 + 0.3 * math.sin(x / 170 + ph[0]) + 0.2 * math.sin(x / 63 + ph[1]) + 0.1 * math.sin(x / 29 + ph[2]))
        pts.append((x, y))
    pts += [(CW, base_y), (CW, CH)]
    d.polygon(pts, fill=color)


def house_windows(cx, gy, s):
    out = []
    for row, (y0, y1) in enumerate([(gy - 410 * s, gy - 262 * s), (gy - 200 * s, gy - 40 * s)]):
        for col in range(-2, 3):
            if row == 1 and col == 0:
                continue
            out.append((cx + col * 118 * s, y0, y1))
    return out


def window_shape(d, wx, y0, y1, s, fill, trim=None):
    w2 = 30 * s
    if trim:
        d.rectangle((wx - w2 - 6 * s, y0 - 6 * s + w2, wx + w2 + 6 * s, y1 + 6 * s), fill=trim)
        d.pieslice((wx - w2 - 6 * s, y0 - 6 * s, wx + w2 + 6 * s, y0 + 2 * w2 + 6 * s), 180, 360, fill=trim)
    d.rectangle((wx - w2, y0 + w2, wx + w2, y1), fill=fill)
    d.pieslice((wx - w2, y0, wx + w2, y0 + 2 * w2), 180, 360, fill=fill)


def house(d, cx, gy, s, mode='day', lit=None):
    if mode == 'day':
        body, trim, glass, roof = (132, 58, 44), (222, 205, 170), (48, 52, 60), (70, 40, 34)
    elif mode == 'dusk':
        body, trim, glass, roof = (96, 44, 38), (170, 140, 110), (40, 36, 44), (50, 30, 28)
    else:
        body, trim, glass, roof = (30, 26, 36), (44, 40, 52), (20, 18, 28), (24, 20, 28)
    L, R, T = cx - 310 * s, cx + 310 * s, gy - 440 * s
    d.polygon([(L - 10 * s, T), (cx - 150 * s, gy - 610 * s), (cx + 10 * s, T)], fill=body)
    d.rectangle((cx + 170 * s, gy - 560 * s, cx + 225 * s, T), fill=body)
    d.rectangle((L, T, R, gy), fill=body)
    d.rectangle((L - 14 * s, T - 26 * s, R + 14 * s, T), fill=roof)
    d.rectangle((L, gy - 235 * s, R, gy - 222 * s), fill=trim)
    if mode != 'night':
        lc = tuple(max(0, c - 18) for c in body)
        yy = T + 14 * s
        while yy < gy:
            d.line([(L, yy), (R, yy)], fill=lc, width=1)
            yy += 16 * s
    for k, (wx, y0, y1) in enumerate(house_windows(cx, gy, s)):
        f = lit.get(k, glass) if lit else glass
        window_shape(d, wx, y0, y1, s, f, trim)
    door = (40, 26, 20) if mode != 'night' else (14, 12, 18)
    d.rectangle((cx - 52 * s, gy - 170 * s, cx + 52 * s, gy), fill=trim)
    d.rectangle((cx - 40 * s, gy - 110 * s, cx + 40 * s, gy), fill=door)
    d.pieslice((cx - 40 * s, gy - 150 * s, cx + 40 * s, gy - 70 * s), 180, 360, fill=door)


def ginkgo(d, cx, gy, s, rng, dark=False):
    trunk = (70, 52, 40) if not dark else (20, 18, 24)
    d.polygon([(cx - 38 * s, gy), (cx + 38 * s, gy), (cx + 20 * s, gy - 420 * s), (cx - 20 * s, gy - 420 * s)], fill=trunk)
    for (a, l) in [(-0.9, 220), (0.8, 240), (-0.3, 200), (0.35, 210)]:
        x0, y0 = cx, gy - 380 * s
        d.line([(x0, y0), (x0 + math.sin(a) * l * s, y0 - math.cos(a) * l * s)], fill=trunk, width=max(2, int(22 * s)))
    cols = [(226, 176, 52), (242, 198, 70), (205, 150, 40), (250, 214, 100)] if not dark else [(26, 24, 34), (32, 30, 40), (22, 20, 30)]
    for i in range(70):
        ang = rng.uniform(0, 2 * math.pi)
        rr = math.sqrt(rng.uniform(0, 1))
        x = cx + math.cos(ang) * rr * 330 * s
        y = gy - 600 * s + math.sin(ang) * rr * 250 * s
        r = rng.uniform(55, 120) * s
        d.ellipse((x - r, y - r, x + r, y + r), fill=cols[i % len(cols)])


def thatched(d, x, gy, s, dark=False):
    wall = (22, 18, 20) if dark else (150, 118, 80)
    roof = (16, 12, 14) if dark else (176, 146, 86)
    d.rectangle((x - 120 * s, gy - 130 * s, x + 120 * s, gy), fill=wall)
    d.pieslice((x - 175 * s, gy - 270 * s, x + 175 * s, gy - 60 * s), 180, 360, fill=roof)
    d.rectangle((x - 175 * s, gy - 170 * s, x + 175 * s, gy - 125 * s), fill=roof)
    if not dark:
        d.rectangle((x - 30 * s, gy - 100 * s, x + 30 * s, gy), fill=(70, 50, 36))
        d.rectangle((x + 50 * s, gy - 100 * s, x + 95 * s, gy - 60 * s), fill=(210, 190, 150))


def church_building(d, cx, gy, s, dark=False):
    wall = (20, 16, 18) if dark else (160, 128, 90)
    roof = (14, 10, 12) if dark else (110, 92, 66)
    trim = (30, 24, 24) if dark else (90, 66, 44)
    d.rectangle((cx - 290 * s, gy - 200 * s, cx + 290 * s, gy), fill=wall)
    d.polygon([(cx - 345 * s, gy - 190 * s), (cx - 250 * s, gy - 320 * s), (cx + 250 * s, gy - 320 * s), (cx + 345 * s, gy - 190 * s)], fill=roof)
    for k in range(-3, 4):
        d.rectangle((cx + k * 90 * s - 8 * s, gy - 200 * s, cx + k * 90 * s + 8 * s, gy), fill=trim)
    d.rectangle((cx - 62 * s, gy - 175 * s, cx + 62 * s, gy), fill=(10, 8, 8))
    if not dark:
        for k in (-2, 2):
            x = cx + k * 120 * s
            d.rectangle((x - 40 * s, gy - 160 * s, x + 40 * s, gy - 70 * s), fill=(214, 200, 168))
            for j in range(1, 4):
                d.line([(x - 40 * s + j * 20 * s, gy - 160 * s), (x - 40 * s + j * 20 * s, gy - 70 * s)], fill=trim, width=2)
            d.line([(x - 40 * s, gy - 115 * s), (x + 40 * s, gy - 115 * s)], fill=trim, width=2)


def person(d, x, y, s, color, pose='stand', ph=0.0, hat='fedora', t=0.0):
    leg = 170 * s
    hip = (x, y - leg)
    a = math.sin(t * 7 + ph) * 0.45 if pose == 'walk' else 0.08
    lw = max(2, int(30 * s))
    for sg in (1, -1):
        ang = a * sg
        fx = hip[0] + math.sin(ang) * leg
        fy = hip[1] + math.cos(ang) * leg
        d.line([hip, (fx, fy)], fill=color, width=lw)
        d.ellipse((fx - 18 * s, fy - 10 * s, fx + 24 * s, fy + 6 * s), fill=color)
    top = y - leg - 190 * s
    d.polygon([(x - 48 * s, top + 20 * s), (x + 48 * s, top + 20 * s), (x + 62 * s, hip[1] + 30 * s), (x - 62 * s, hip[1] + 30 * s)], fill=color)
    aw = max(2, int(22 * s))
    if pose == 'manse':
        k = 0.5 + 0.5 * math.sin(t * 5 + ph)
        for sg in (1, -1):
            sx, sy = x + sg * 44 * s, top + 40 * s
            ex, ey = sx + sg * 34 * s, sy - (120 + 50 * k) * s
            d.line([(sx, sy), (ex, ey)], fill=color, width=aw)
            d.ellipse((ex - 13 * s, ey - 13 * s, ex + 13 * s, ey + 13 * s), fill=color)
    else:
        sw = math.sin(t * 7 + ph) * 0.35 if pose == 'walk' else 0.05
        for sg in (1, -1):
            sx, sy = x + sg * 46 * s, top + 40 * s
            ang = sw * (-sg)
            ex, ey = sx + math.sin(ang) * 150 * s + sg * 6 * s, sy + math.cos(ang) * 150 * s
            d.line([(sx, sy), (ex, ey)], fill=color, width=aw)
    hr = 34 * s
    hy = top - hr + 6 * s
    d.ellipse((x - hr, hy - hr, x + hr, hy + hr), fill=color)
    if hat == 'fedora':
        d.rectangle((x - 58 * s, hy - hr + 8 * s, x + 58 * s, hy - hr + 18 * s), fill=color)
        d.rounded_rectangle((x - 36 * s, hy - hr - 34 * s, x + 36 * s, hy - hr + 12 * s), radius=max(1, int(10 * s)), fill=color)
    elif hat == 'cap':
        d.pieslice((x - hr - 6 * s, hy - hr - 14 * s, x + hr + 6 * s, hy + hr - 6 * s), 180, 360, fill=color)
        d.rectangle((x, hy - hr + 6 * s, x + 56 * s, hy - hr + 14 * s), fill=color)
    elif hat == 'gat':
        d.ellipse((x - 74 * s, hy - hr + 2 * s, x + 74 * s, hy - hr + 20 * s), fill=color)
        d.rectangle((x - 26 * s, hy - hr - 40 * s, x + 26 * s, hy - hr + 10 * s), fill=color)


def envelope(d, x, y, s=1.0, fill=(236, 226, 200)):
    w, h = 120 * s, 80 * s
    lw = max(1, int(4 * s))
    d.rectangle((x - w / 2, y - h / 2, x + w / 2, y + h / 2), fill=fill, outline=(60, 50, 40), width=lw)
    d.line([(x - w / 2, y - h / 2), (x, y + h * 0.1), (x + w / 2, y - h / 2)], fill=(60, 50, 40), width=lw)


def dashed(d, a, b, color=YELLOW, w=9, dash=30, gap=18):
    L = math.dist(a, b)
    if L < 1:
        return
    ux, uy = (b[0] - a[0]) / L, (b[1] - a[1]) / L
    s = 0.0
    while s < L:
        e = min(L, s + dash)
        d.line([(a[0] + ux * s, a[1] + uy * s), (a[0] + ux * e, a[1] + uy * e)], fill=color, width=w)
        s += dash + gap


def taegukgi(d, x0, y0, w, h, t, ph):
    n = 10
    top = [(x0 + i * w / n, y0 + 9 * math.sin(t * 6 + i * 0.7 + ph) * i / n) for i in range(n + 1)]
    bot = [(x0 + i * w / n, y0 + h + 9 * math.sin(t * 6 + i * 0.7 + ph) * i / n) for i in range(n, -1, -1)]
    d.polygon(top + bot, fill=(240, 238, 230))
    cx = x0 + w / 2
    cy = y0 + h / 2 + 9 * math.sin(t * 6 + 5 * 0.7 + ph) * 0.5
    r = h / 4
    d.pieslice((cx - r, cy - r, cx + r, cy + r), 180, 360, fill=(200, 30, 40))
    d.pieslice((cx - r, cy - r, cx + r, cy + r), 0, 180, fill=(20, 60, 150))
    d.ellipse((cx - r, cy - r / 2, cx, cy + r / 2), fill=(200, 30, 40))
    d.ellipse((cx, cy - r / 2, cx + r, cy + r / 2), fill=(20, 60, 150))
    bw, bh = w * 0.16, max(2, h * 0.04)
    for (gx, gy, pat) in [(x0 + w * 0.08, y0 + h * 0.12, '111'), (x0 + w * 0.76, y0 + h * 0.12, '010'),
                          (x0 + w * 0.08, y0 + h * 0.66, '101'), (x0 + w * 0.76, y0 + h * 0.66, '000')]:
        for j, c in enumerate(pat):
            yy = gy + j * bh * 2.2
            if c == '1':
                d.rectangle((gx, yy, gx + bw, yy + bh), fill=(10, 10, 10))
            else:
                d.rectangle((gx, yy, gx + bw * 0.42, yy + bh), fill=(10, 10, 10))
                d.rectangle((gx + bw * 0.58, yy, gx + bw, yy + bh), fill=(10, 10, 10))


def sheet_sprite():
    def mk():
        im = Image.new('RGBA', (240, 320), (0, 0, 0, 0))
        d = ImageDraw.Draw(im)
        d.rectangle((0, 0, 239, 319), fill=(234, 224, 198, 255), outline=(150, 130, 100, 255), width=3)
        d.text((120, 54), '宣言書', font=font('sblack', 42), fill=(30, 26, 24, 255), anchor='mm')
        for j in range(7):
            d.line([(24, 104 + j * 30), (216, 104 + j * 30)], fill=(140, 120, 96, 255), width=4)
        return im
    return cached('sheet', mk)


def stamp_sprite(text, color=(190, 30, 36), faded=False):
    def mk():
        f = font('black', 150)
        tl = f.getlength(text)
        if tl > 770:
            f = font('black', max(70, int(150 * 770 / tl)))
        w = int(f.getlength(text) + 130)
        h = max(170, int(f.size * 1.8))
        im = Image.new('RGBA', (w, h), (0, 0, 0, 0))
        d = ImageDraw.Draw(im)
        d.rounded_rectangle((8, 8, w - 8, h - 8), radius=18, outline=color + (255,), width=14)
        d.text((w / 2, h / 2), text, font=f, fill=color + (255,), anchor='mm')
        arr = np.array(im)
        rng = np.random.default_rng(len(text) * 7)
        holes = rng.random(arr.shape[:2]) < 0.12
        a = arr[..., 3]
        a[holes] = (a[holes] * 0.25).astype(np.uint8)
        if faded:
            arr[..., 3] = (arr[..., 3] * 0.35).astype(np.uint8)
        return Image.fromarray(arr, 'RGBA').rotate(-8, expand=True, resample=Image.Resampling.BICUBIC)
    return cached(('stamp', text, color, faded), mk)


class Leaves:
    def __init__(self, rng, n, x0, x1, y0, y1, colors, size=(14, 26), vy=(120, 260), vx=(-60, 60)):
        self.items = [(rng.uniform(x0, x1), rng.uniform(y0, y1), rng.uniform(*vx), rng.uniform(*vy), rng.uniform(*size),
                       rng.uniform(0, 6.28), colors[int(rng.integers(0, len(colors)))]) for _ in range(n)]
        self.x0, self.x1, self.y0, self.y1 = x0, x1, y0, y1

    def draw(self, d, t):
        span = self.y1 - self.y0
        wspan = self.x1 - self.x0 + 200
        for (x, y, vx, vy, sz, ph, c) in self.items:
            yy = self.y0 + ((y - self.y0 + vy * t) % span)
            xx = self.x0 - 100 + ((x - self.x0 + 100 + vx * t + 40 * math.sin(t * 1.5 + ph)) % wspan)
            a = t * 3 + ph
            p = [(xx + math.cos(a) * sz, yy + math.sin(a) * sz), (xx + math.cos(a + 2.4) * sz * 0.8, yy + math.sin(a + 2.4) * sz * 0.8),
                 (xx + math.cos(a - 2.4) * sz * 0.8, yy + math.sin(a - 2.4) * sz * 0.8)]
            d.polygon(p, fill=c)


class Motes:
    def __init__(self, rng, n=40, color=(235, 220, 190), area=(150, 350, 1150, 1950), r=(2, 5), v=(-20, 20, -30, 10)):
        x0, y0, x1, y1 = area
        self.area = area
        self.p = [(rng.uniform(x0, x1), rng.uniform(y0, y1), rng.uniform(v[0], v[1]), rng.uniform(v[2], v[3]),
                   rng.uniform(*r), rng.uniform(0, 6.28)) for _ in range(n)]
        self.color = color

    def draw(self, d, t):
        x0, y0, x1, y1 = self.area
        w, h = x1 - x0, y1 - y0
        for (x, y, vx, vy, r, ph) in self.p:
            xx = x0 + ((x - x0 + vx * t + 12 * math.sin(t + ph)) % w)
            yy = y0 + ((y - y0 + vy * t) % h)
            rr = r * (0.7 + 0.3 * math.sin(t * 3 + ph))
            d.ellipse((xx - rr, yy - rr, xx + rr, yy + rr), fill=self.color)


class Embers:
    def __init__(self, rng, n, area, colors=((255, 170, 60), (255, 220, 120), (255, 110, 40))):
        x0, y0, x1, y1 = area
        self.area = area
        self.p = [(rng.uniform(x0, x1), rng.uniform(y0, y1), rng.uniform(-30, 30), rng.uniform(80, 220), rng.uniform(2, 6),
                   rng.uniform(0, 6.28), colors[int(rng.integers(0, len(colors)))]) for _ in range(n)]

    def draw(self, d, t):
        x0, y0, x1, y1 = self.area
        h = y1 - y0
        for (x, y, vx, vy, r, ph, c) in self.p:
            yy = y1 - ((y1 - y + vy * t) % h)
            xx = x + vx * t + 20 * math.sin(t * 2 + ph)
            rr = r * (0.6 + 0.4 * math.sin(t * 12 + ph))
            d.ellipse((xx - rr, yy - rr, xx + rr, yy + rr), fill=c)


class Smoke:
    def __init__(self, rng, sources, n_per=5, color=(70, 64, 60), rise=(70, 130), r0=40, r1=170, life=4.0, alpha=140, drift=40):
        self.items = [(sx, sy, rng.uniform(*rise), rng.uniform(0, life), rng.uniform(-drift, drift)) for (sx, sy) in sources for _ in range(n_per)]
        self.color, self.r0, self.r1, self.life, self.alpha = color, r0, r1, life, alpha

    def draw(self, img, t):
        for (sx, sy, vr, off, dx) in self.items:
            age = (t + off) % self.life
            k = age / self.life
            r = int(lerp(self.r0, self.r1, k)) // 8 * 8 + 8
            al = int(self.alpha * (1 - k) * min(1.0, k * 5)) // 20 * 20
            if al <= 0:
                continue
            paste_c(img, puff(r, self.color, al), sx + dx * k * 3, sy - vr * age)


# ---------------- base ----------------
class Scene:
    move = 'push'

    def __init__(self, arg, dur, seed):
        self.arg = arg or ''
        self.args = self.arg.split('|') if self.arg else []
        self.dur = dur
        self.seed = seed
        self.rng = np.random.default_rng(seed)
        self.setup()
        self.static = self.make_static()

    def setup(self):
        pass

    def make_static(self):
        return Image.new('RGB', (CW, CH), (24, 20, 18))

    def dyn(self, img, d, t, u):
        pass

    def render(self, t, u):
        img = self.static.copy()
        d = ImageDraw.Draw(img)
        self.dyn(img, d, t, u)
        return img

    def kick(self, t):
        return 0.0

    def flash(self, t):
        return 0.0

    def events(self):
        return []


# ---------------- scenes ----------------
@reg('drama_film')
class DramaFilm(Scene):
    move = 'push'

    def setup(self):
        self.motes = Motes(self.rng, 50, (235, 220, 190))

    def make_static(self):
        img = Image.new('RGB', (CW, CH), (10, 9, 8))
        d = ImageDraw.Draw(img)
        fx0, fy0, fx1, fy1 = 260, 470, 1036, 1560
        img.paste(vgrad(CW, CH, (58, 40, 52), (196, 128, 78)).crop((fx0, fy0, fx1, fy1)), (fx0, fy0))
        mountains(d, 1300, (70, 50, 56), 3, 160)
        ginkgo(d, 960, 1500, 0.9, self.rng)
        house(d, 600, 1500, 0.95, 'dusk', lit={2: (255, 196, 110), 6: (255, 180, 90)})
        d.rectangle((0, 1500, CW, CH), fill=(40, 30, 26))
        for box in [(0, 0, CW, fy0), (0, fy1, CW, CH), (0, 0, fx0, CH), (fx1, 0, CW, CH)]:
            d.rectangle(box, fill=(10, 9, 8))
        d.rectangle((fx0, fy0, fx1, fy1), outline=(60, 50, 44), width=6)
        d.text((fx1 - 30, fy1 - 100), self.arg or '1932 · 京城', font=font('sbold', 50), fill=(236, 220, 190), anchor='rs')
        for x in (120, 1076):
            d.rectangle((x, 0, x + 100, CH), fill=(28, 24, 22))
        return img

    def dyn(self, img, d, t, u):
        off = (t * 420) % 140
        for y in range(-140, CH + 140, 140):
            yy = y + off
            for x in (150, 1106):
                d.rounded_rectangle((x, yy, x + 40, yy + 62), radius=8, fill=(205, 196, 176))
        paste_c(img, glow(300, (255, 150, 60), 110), lerp(220, 1080, u), 800 + 160 * math.sin(t * 1.3))
        self.motes.draw(d, t)


@reg('house_reveal')
class HouseReveal(Scene):
    move = 'crash'

    def setup(self):
        self.leaves = Leaves(self.rng, 45, 100, 1200, 250, 1700, [(236, 186, 60), (250, 210, 90), (214, 160, 48)])

    def make_static(self):
        img = vgrad(CW, CH, (52, 38, 58), (214, 140, 82)).copy()
        d = ImageDraw.Draw(img)
        mountains(d, 1250, (96, 64, 70), 5, 170)
        ginkgo(d, 1010, GROUND, 1.1, self.rng)
        house(d, 600, GROUND, 1.15, 'dusk', lit={1: (255, 196, 110), 6: (255, 180, 90)})
        d.rectangle((0, GROUND, CW, CH), fill=(44, 34, 30))
        return img

    def dyn(self, img, d, t, u):
        soft_paste(img, rays((1250, 300), [148, 160, 172, 184], 4, 1900, rot=3 * math.sin(t * 0.6)), (255, 220, 150), alpha=55, blur=6)
        self.leaves.draw(d, t)


@reg('ghost')
class Ghost(Scene):
    move = 'push'

    def setup(self):
        r = self.rng
        self.fogs = [(r.uniform(0, CW), r.uniform(1260, 1580), r.uniform(30, 70) * (1 if r.random() < 0.5 else -1), int(r.integers(700, 1100))) for _ in range(5)]
        self.q = [(r.uniform(200, 1100), r.uniform(700, 1900), r.uniform(90, 220), r.uniform(0, 6)) for _ in range(10)]
        self.leaves = Leaves(r, 26, 0, CW, 900, 1700, [(60, 55, 50), (80, 70, 55)], vx=(80, 200), vy=(20, 80))

    def make_static(self):
        img = vgrad(CW, CH, (10, 12, 26), (46, 46, 66)).copy()
        d = ImageDraw.Draw(img)
        for i in range(140):
            x, y, r = self.rng.uniform(0, CW), self.rng.uniform(0, 1250), self.rng.uniform(0.8, 2.4)
            d.ellipse((x - r, y - r, x + r, y + r), fill=(200, 200, 220))
        paste_c(img, glow(230, (200, 210, 255), 90), 960, 560)
        d.ellipse((900, 500, 1020, 620), fill=(232, 232, 220))
        ginkgo(d, 1080, GROUND, 1.0, self.rng, dark=True)
        house(d, 590, GROUND, 1.1, 'night')
        d.rectangle((0, GROUND, CW, CH), fill=(14, 14, 20))
        return img

    def dyn(self, img, d, t, u):
        s = 1.1
        wins = house_windows(590, GROUND, s)
        if self.arg != 'empty':
            k = clamp(0.5 + 0.5 * math.sin(t * 9) * (0.6 + 0.4 * math.sin(t * 23)))
            wx, y0, y1 = wins[3]
            window_shape(d, wx, y0, y1, s, mix((40, 30, 30), (255, 190, 100), k))
        else:
            g = 18 + 16 * math.sin(t * 2.2)
            d.rectangle((590 - 40 * s, GROUND - 110 * s, 590 - 40 * s + g, GROUND), fill=(60, 50, 40))
            self.leaves.draw(d, t)
        for (x, y, vx, w) in self.fogs:
            xx = (x + vx * t) % (CW + w) - w / 2
            paste_c(img, fog_sprite(w, 190, 60), xx, y)
        if self.arg == 'question':
            for (x, y, sz, ph) in self.q:
                yy = y - 90 * t
                if yy < 300:
                    continue
                d.text((x + 20 * math.sin(t * 2 + ph), yy), '?', font=font('sblack', int(sz)), fill=(160, 160, 180), anchor='mm')


@reg('house_title')
class HouseTitle(Scene):
    move = 'pull'

    def setup(self):
        self.leaves = Leaves(self.rng, 50, 0, CW, 300, 1700, [(236, 186, 60), (250, 210, 90), (214, 160, 48)])

    def make_static(self):
        img = vgrad(CW, CH, (198, 194, 180), (238, 224, 192)).copy()
        d = ImageDraw.Draw(img)
        mountains(d, 1290, (176, 164, 140), 7, 150)
        ginkgo(d, 1040, GROUND, 1.05, self.rng)
        house(d, 590, GROUND, 1.12, 'day')
        d.rectangle((0, GROUND, CW, CH), fill=(122, 100, 76))
        return img

    def dyn(self, img, d, t, u):
        word = self.arg or 'DILKUSHA'
        f = font('sblack', 138 if len(word) <= 8 else int(138 * 8 / len(word)))
        x = CX - f.getlength(word) / 2
        for i, ch in enumerate(word):
            k = (t - 0.05 - i * 0.08) / 0.25
            cw = f.getlength(ch)
            if k > 0:
                dy = (1 - ease_out_back(min(k, 1.0))) * 70
                d.text((x, 610 + dy), ch, font=f, fill=(46, 28, 20), stroke_width=7, stroke_fill=(250, 222, 120))
            x += cw
        self.leaves.draw(d, t)


@reg('year')
class Year(Scene):
    move = 'push'

    def make_static(self):
        img = noise_tex(CW, CH, (226, 210, 178), 14, 2, 11).copy()
        d = ImageDraw.Draw(img)
        for i in range(7):
            paste_c(img, glow(int(self.rng.uniform(120, 300)), (150, 110, 60), 45), self.rng.uniform(100, CW - 100), self.rng.uniform(300, CH - 300))
        d.rectangle((150, 430, CW - 150, 1700), outline=(120, 90, 60), width=4)
        d.rectangle((172, 452, CW - 172, 1678), outline=(120, 90, 60), width=2)
        return img

    def dyn(self, img, d, t, u):
        s = self.args[0] if self.args else '1919'
        size = 300 if len(s) <= 4 else (205 if len(s) <= 8 else 172)
        f = font('sblack', size)
        tw = f.getlength(s)
        x = CX - tw / 2
        y = 760
        for i, ch in enumerate(s):
            cw = f.getlength(ch)
            ts = 0.12 + 0.08 * i
            if ch.isdigit() and t < ts:
                r = int((t * 30 + i * 3) % 10)
                frac = (t * 30) % 1
                d.text((x, y - frac * size * 0.4), str(r), font=f, fill=(90, 66, 52))
            else:
                k = clamp((t - ts) / 0.2)
                dy = -(1 - ease_out_back(k)) * 30 if ch.isdigit() else 0
                d.text((x, y + dy), ch, font=f, fill=(40, 24, 18))
            x += cw
        k = seg(t, 0.55, 1.05)
        if k > 0:
            yl = y + size * 1.32
            d.line([(CX - tw / 2, yl), (CX - tw / 2 + tw * k, yl)], fill=(176, 32, 36), width=14)
        if len(self.args) > 1 and t > 0.4:
            fs = 72
            while fs > 44 and font('sbold', fs).getlength(self.args[1]) > 780:
                fs -= 4
            d.text((CX, y + size * 1.32 + 120), self.args[1], font=font('sbold', fs), fill=(70, 46, 34), anchor='mm')


@reg('bricks')
class Bricks(Scene):
    move = 'tilt_up'

    def make_static(self):
        img = vgrad(CW, CH, (60, 46, 40), (120, 86, 60)).copy()
        d = ImageDraw.Draw(img)
        d.rectangle((0, 1700, CW, CH), fill=(50, 40, 34))
        return img

    def dyn(self, img, d, t, u):
        bw, bh, gap = 150, 62, 8
        cols, rows = 8, 15
        N = cols * rows
        T = self.dur * 0.85
        x0 = CX - (cols * (bw + gap)) / 2
        for k in range(N):
            r, c = divmod(k, cols)
            tk = k * T / N
            if t < tk:
                break
            off = (bw + gap) / 2 if r % 2 else 0
            x = x0 + c * (bw + gap) + off - (bw + gap) / 4
            y = 1700 - (r + 1) * (bh + gap)
            fall = 1 - ease_out(clamp((t - tk) / 0.18))
            yy = y - fall * 260
            col = (128 + (k * 37 % 24), 56 + (k * 13 % 14), 42)
            d.rectangle((x, yy, x + bw, yy + bh), fill=col)
            d.line([(x, yy + bh), (x + bw, yy + bh)], fill=(90, 40, 30), width=3)


@reg('ginkgo')
class GinkgoScene(Scene):
    move = 'tilt_down'

    def setup(self):
        self.leaves = Leaves(self.rng, 95, 0, CW, 200, 1800, [(236, 186, 60), (250, 210, 90), (214, 160, 48), (255, 228, 120)], vy=(140, 320))

    def make_static(self):
        img = vgrad(CW, CH, (212, 198, 168), (240, 226, 196)).copy()
        d = ImageDraw.Draw(img)
        house(d, 360, GROUND, 0.7, 'day')
        ginkgo(d, 770, GROUND + 40, 1.55, self.rng)
        d.rectangle((0, GROUND, CW, CH), fill=(150, 122, 80))
        for i in range(170):
            x, y = self.rng.uniform(0, CW), self.rng.uniform(GROUND, GROUND + 420)
            r = self.rng.uniform(6, 12)
            d.ellipse((x - r, y - r * 0.6, x + r, y + r * 0.6), fill=(230, 180, 60) if i % 2 else (246, 206, 90))
        return img

    def dyn(self, img, d, t, u):
        self.leaves.draw(d, t)


@reg('cornerstone')
class Cornerstone(Scene):
    move = 'pan_r'

    def setup(self):
        self.motes = Motes(self.rng, 40, (240, 230, 210))
        self.lens_mask = None

    def make_static(self):
        img = Image.new('RGB', (CW, CH), (126, 56, 42))
        d = ImageDraw.Draw(img)
        for y in range(0, CH, 44):
            d.line([(0, y), (CW, y)], fill=(100, 44, 34), width=4)
            off = 0 if (y // 44) % 2 == 0 else 60
            for x in range(-off, CW, 120):
                d.line([(x, y), (x, y + 44)], fill=(100, 44, 34), width=4)
        bx0, by0, bx1, by1 = 170, 640, 1126, 1560
        img.paste(noise_tex(bx1 - bx0, by1 - by0, (168, 162, 150), 16, 1, 22), (bx0, by0))
        d.rectangle((bx0, by0, bx1, by1), outline=(96, 92, 86), width=10)
        toks = [a for a in self.args if a != 'magnifier'] or ['DILKUSHA', '1923', 'PSALM CXXVII. I']
        toks = (toks + ['', '', ''])[:3]
        for (txt, fnt, y) in [(toks[0], font('sblack', 168), 830), (toks[1], font('sblack', 168), 1070), (toks[2], font('sbold', 76), 1340)]:
            d.text((CX + 3, y + 3), txt, font=fnt, fill=(210, 205, 195), anchor='mm')
            d.text((CX, y), txt, font=fnt, fill=(72, 68, 62), anchor='mm')
        return img

    def dyn(self, img, d, t, u):
        x = lerp(-300, CW + 300, seg(u, 0.05, 0.95))
        soft_paste(img, [[(x - 120, 560), (x + 80, 560), (x - 120, 1640), (x - 320, 1640)]], (255, 244, 214), alpha=80, blur=6)
        if 'magnifier' in self.args:
            R = 250
            k = smooth(seg(u, 0.0, 0.8))
            cx = lerp(330, 960, k)
            cy = lerp(830, 1070, k) + 30 * math.sin(t * 2)
            src = self.static.crop((int(cx - R / 1.7), int(cy - R / 1.7), int(cx + R / 1.7), int(cy + R / 1.7))).resize((2 * R, 2 * R), Image.Resampling.BILINEAR)
            if self.lens_mask is None:
                m = Image.new('L', (2 * R, 2 * R), 0)
                ImageDraw.Draw(m).ellipse((0, 0, 2 * R - 1, 2 * R - 1), fill=255)
                self.lens_mask = m
            img.paste(src, (int(cx - R), int(cy - R)), self.lens_mask)
            d.ellipse((cx - R, cy - R, cx + R, cy + R), outline=(60, 40, 24), width=24)
            hx, hy = cx + R * 0.72, cy + R * 0.72
            d.line([(hx, hy), (hx + 230, hy + 230)], fill=(60, 40, 24), width=46)
        self.motes.draw(d, t)


@reg('terrace_prison')
class TerracePrison(Scene):
    move = 'pan_l'

    def setup(self):
        r = self.rng
        self.birds = [(r.uniform(0, CW), r.uniform(450, 820), r.uniform(60, 140), r.uniform(0, 6)) for _ in range(7)]

    def make_static(self):
        img = vgrad(CW, CH, (70, 60, 74), (210, 150, 100)).copy()
        d = ImageDraw.Draw(img)
        mountains(d, 1000, (92, 76, 82), 31, 130)
        wy0, wy1 = 1010, 1110
        for (x0, w, h) in [(260, 220, 90), (520, 260, 120), (820, 200, 80)]:
            d.rectangle((x0, wy0 - h, x0 + w, wy0), fill=(70, 58, 56))
            d.polygon([(x0 - 10, wy0 - h), (x0 + w / 2, wy0 - h - 50), (x0 + w + 10, wy0 - h)], fill=(58, 48, 48))
        d.rectangle((150, wy0, 1150, wy1), fill=(84, 70, 66))
        for x in range(150, 1150, 36):
            d.line([(x, wy0), (x, wy1)], fill=(74, 60, 58), width=2)
        d.rectangle((905, 800, 975, wy1), fill=(64, 52, 50))
        d.polygon([(890, 800), (940, 740), (990, 800)], fill=(52, 42, 42))
        d.rectangle((918, 820, 962, 850), fill=(230, 200, 130))
        for i in range(12):
            x = i * 115 - 30
            y = 1200 + (i % 3) * 18
            d.polygon([(x - 20, y), (x + 60, y - 50), (x + 140, y)], fill=(44, 36, 38))
            d.rectangle((x, y, x + 120, 1260), fill=(48, 40, 40))
        d.rectangle((0, 1260, CW, CH), fill=(40, 32, 30))
        return img

    def dyn(self, img, d, t, u):
        r = 120 + 18 * math.sin(t * 5)
        d.ellipse((940 - r, 800 - r, 940 + r, 800 + r), outline=(214, 40, 40), width=9)
        for (x, y, v, ph) in self.birds:
            xx = (x + v * t) % (CW + 100) - 50
            yy = y + 12 * math.sin(t * 2 + ph)
            fl = 12 * math.sin(t * 10 + ph)
            d.line([(xx - 26, yy - fl), (xx, yy), (xx + 26, yy - fl)], fill=(30, 24, 24), width=4)
        off = -(t * 110) % 150
        d.rectangle((0, 1380, CW, 1424), fill=(52, 34, 26))
        for x in range(-150, CW + 150, 150):
            xx = x + off
            d.rectangle((xx, 1424, xx + 46, 1920), fill=(46, 30, 24))
        d.rectangle((0, 1900, CW, CH), fill=(36, 24, 20))


@reg('stamp')
class Stamp(Scene):
    move = 'still'

    def make_static(self):
        img = noise_tex(CW, CH, (46, 36, 30), 10, 2, 41).copy()
        d = ImageDraw.Draw(img)
        px0, py0, px1, py1 = 210, 460, 1086, 1720
        img.paste(noise_tex(px1 - px0, py1 - py0, (228, 214, 184), 10, 2, 42), (px0, py0))
        d.rectangle((px0, py0, px1, py1), outline=(170, 150, 120), width=3)
        d.rectangle((px0 + 70, py0 + 80, px1 - 70, py0 + 96), fill=(90, 70, 60))
        y = py0 + 160
        while y < py1 - 100:
            w = self.rng.uniform(0.5, 1.0) * (px1 - px0 - 160)
            d.rectangle((px0 + 80, y, px0 + 80 + w, y + 14), fill=(140, 124, 108))
            y += 52
        return img

    def ts(self):
        return min(0.55, self.dur * 0.3)

    def dyn(self, img, d, t, u):
        txt = self.args[0] if self.args else UI['stamp']
        ts = self.ts()
        if t < ts:
            k = t / ts
            sc = lerp(1.9, 1.05, ease_in(k))
            spr = stamp_sprite(txt, faded=True)
            sp = spr.resize((int(spr.width * sc), int(spr.height * sc)), Image.Resampling.BILINEAR)
            paste_c(img, sp, CX + 30 * (1 - k), 930 - 60 * (1 - k))
        else:
            paste_c(img, stamp_sprite(txt), CX, 930)
        if len(self.args) > 1 and t > ts + 0.1:
            n = int((t - ts - 0.1) * 14)
            d.text((CX, 1250), self.args[1][:n], font=font('mono', 78), fill=(50, 40, 34), anchor='mm')

    def kick(self, t):
        ts = self.ts()
        return 26 * math.exp(-(t - ts) * 9) if t >= ts else 0.0

    def events(self):
        return [(self.ts(), 'impact')]


@reg('walker')
class Walker(Scene):
    move = 'push'

    def setup(self):
        self.motes = Motes(self.rng, 36, (250, 240, 214))

    def make_static(self):
        img = vgrad(CW, CH, (226, 206, 170), (248, 232, 200)).copy()
        d = ImageDraw.Draw(img)
        paste_c(img, glow(320, (255, 244, 210), 130), 300, 640)
        d.polygon([(0, 1500), (300, 1300), (700, 1050), (1000, 900), (CW, 860), (CW, CH), (0, CH)], fill=(140, 120, 92))
        d.polygon([(250, CH), (560, CH), (770, 1085), (712, 1072)], fill=(176, 156, 120))
        ginkgo(d, 1090, 960, 0.45, self.rng)
        house(d, 880, 960, 0.42, 'day')
        return img

    def dyn(self, img, d, t, u):
        k = smooth(u)
        x = lerp(380, 720, k)
        y = lerp(2050, 1180, k)
        s = lerp(1.3, 0.45, k)
        person(d, x, y, s, (36, 30, 28), 'walk', 0, 'fedora', t)
        self.motes.draw(d, t)


@reg('door_open')
class DoorOpen(Scene):
    move = 'push'

    def make_static(self):
        img = Image.new('RGB', (CW, CH), (126, 56, 42))
        d = ImageDraw.Draw(img)
        for y in range(0, CH, 44):
            d.line([(0, y), (CW, y)], fill=(100, 44, 34), width=4)
            off = 0 if (y // 44) % 2 == 0 else 60
            for x in range(-off, CW, 120):
                d.line([(x, y), (x, y + 44)], fill=(100, 44, 34), width=4)
        self.door = (330, 640, 830, 1560)
        x0, y0, x1, y1 = self.door
        d.rectangle((x0 - 40, y0 - 40, x1 + 40, y1), fill=(220, 204, 170))
        img.paste(vgrad(x1 - x0, y1 - y0, (255, 216, 150), (200, 130, 70)), (x0, y0))
        d.rectangle((232, 1560, 928, 1620), fill=(176, 166, 150))
        d.rectangle((172, 1620, 988, 1690), fill=(160, 150, 136))
        d.rectangle((0, 1690, CW, CH), fill=(70, 60, 54))
        if self.args:
            d.rectangle((872, 880, 1080, 1000), fill=(160, 128, 60), outline=(90, 70, 30), width=6)
            d.text((976, 940), self.args[0], font=font('sbold', 40), fill=(40, 30, 20), anchor='mm')
        return img

    def dyn(self, img, d, t, u):
        x0, y0, x1, y1 = self.door
        wp = (x1 - x0) / 2
        ang = math.radians(lerp(0, 80, ease_out(seg(u, 0.1, 0.7))))
        vis = wp * math.cos(ang)
        sk = 26 * math.sin(ang)
        dc = (84, 46, 30)
        d.polygon([(x0, y0), (x0 + vis, y0 + sk), (x0 + vis, y1 - sk), (x0, y1)], fill=dc)
        d.polygon([(x1, y0), (x1 - vis, y0 + sk), (x1 - vis, y1 - sk), (x1, y1)], fill=dc)
        k = seg(u, 0.2, 0.8)
        if k > 0:
            soft_paste(img, [[(x0 + 20, y1), (x1 - 20, y1), (x1 + 320 * k, 2150), (x0 - 320 * k, 2150)]], (255, 222, 160), alpha=int(110 * k), blur=5)


@reg('hospital_bed')
class HospitalBed(Scene):
    move = 'drift'

    def make_static(self):
        img = vgrad(CW, CH, (18, 22, 36), (34, 36, 52)).copy()
        d = ImageDraw.Draw(img)
        d.rectangle((210, 330, 560, 760), fill=(60, 74, 110))
        d.rectangle((210, 330, 560, 760), outline=(20, 20, 28), width=16)
        d.line([(385, 330), (385, 760)], fill=(20, 20, 28), width=12)
        d.line([(210, 545), (560, 545)], fill=(20, 20, 28), width=12)
        soft_paste(img, [[(210, 760), (560, 760), (900, 1600), (420, 1600)]], (120, 140, 190), alpha=55, blur=4)
        d.rectangle((1040, 520, 1240, 1380), fill=(22, 22, 30))
        d.rectangle((1040, 520, 1072, 1380), fill=(250, 220, 160))
        o = -240
        d.rectangle((180, 1250 + o, 1000, 1330 + o), fill=(80, 84, 96))
        d.line([(180, 1100 + o), (180, 1600 + o)], fill=(150, 150, 160), width=14)
        d.line([(1000, 1180 + o), (1000, 1600 + o)], fill=(150, 150, 160), width=14)
        d.line([(180, 1340 + o), (1000, 1340 + o)], fill=(150, 150, 160), width=10)
        pts = [(170, 1250 + o)] + [(170 + i * 20, 1185 + o + 18 * math.sin(i * 0.5)) for i in range(0, 43)] + [(1010, 1250 + o), (1010, 1380 + o), (170, 1380 + o)]
        d.polygon(pts, fill=(196, 200, 214))
        d.ellipse((200, 1140 + o, 340, 1230 + o), fill=(226, 226, 232))
        d.rectangle((1040, 1400 + o, 1240, 1600 + o), outline=(150, 150, 160), width=8)
        for x in range(1060, 1240, 28):
            d.line([(x, 1400 + o), (x, 1600 + o)], fill=(150, 150, 160), width=5)
        d.rectangle((0, 1600 + o, CW, CH), fill=(24, 24, 32))
        return img

    def dyn(self, img, d, t, u):
        k = 0.5 + 0.5 * math.sin(t * 2)
        for i in range(4):
            x = 520 + i * 14
            y = 1090 + i * 6
            d.polygon([(x, y), (x + 210, y - 10), (x + 214, y + 40 + 6 * k), (x + 4, y + 44)], fill=(236, 226, 200))
            d.line([(x + 30, y + 14), (x + 180, y + 8)], fill=(120, 100, 80), width=3)
        a1 = 200 + 22 * math.sin(t * 1.6)
        a2 = 215 + 28 * math.sin(t * 1.1 + 1)
        soft_paste(img, [cone((1060, 780), a1, 9, 1500), cone((1060, 820), a2, 7, 1400)], (255, 236, 190), alpha=85, blur=4)


@reg('papers_reveal')
class PapersReveal(Scene):
    move = 'push'

    def make_static(self):
        img = vgrad(CW, CH, (22, 24, 38), (40, 40, 56)).copy()
        d = ImageDraw.Draw(img)
        d.polygon([(0, 500), (CW, 440), (CW, 1150), (0, 1220)], fill=(186, 190, 206))
        for i in range(6):
            d.line([(0, 600 + i * 100), (CW, 560 + i * 100 + 30 * math.sin(i))], fill=(160, 164, 182), width=10)
        d.rectangle((0, 1220, CW, CH), fill=(30, 30, 42))
        return img

    def dyn(self, img, d, t, u):
        k = ease_out(seg(u, 0.05, 0.7))
        x = lerp(-560, 250, k)
        for i in range(3):
            dx, dy = x + i * 22, 1000 + i * 24
            d.polygon([(dx, dy), (dx + 760, dy - 40), (dx + 790, dy + 520), (dx + 20, dy + 560)], fill=(232, 222, 196))
        for j in range(5):
            d.line([(x + 80, 1320 + j * 52), (x + 700, 1290 + j * 52)], fill=(120, 104, 86), width=7)
        if k > 0.55:
            d.text((x + 420, 1170), '宣言書', font=font('sblack', 130), fill=(30, 26, 24), anchor='mm')
        soft_paste(img, [cone((1200, 300), lerp(150, 245, u), 8, 2300)], (255, 236, 190), alpha=75, blur=4)


@reg('papers_fly')
class PapersFly(Scene):
    move = 'push'

    def setup(self):
        r = self.rng
        self.sheets = [(r.uniform(-1, 1), r.uniform(0.3, 1.0), r.uniform(-220, 220), r.uniform(-0.6, 0.9), r.uniform(-3, 3)) for _ in range(14)]

    def make_static(self):
        img = vgrad(CW, CH, (16, 16, 26), (46, 36, 40)).copy()
        paste_c(img, glow(520, (255, 200, 120), 70), CX, 1300)
        return img

    def dyn(self, img, d, t, u):
        for (dirx, sp, ox, delay, rot) in self.sheets:
            k = clamp((t - delay) / 1.6)
            if k <= 0:
                continue
            x = CX + ox + dirx * 700 * k
            y = 1500 - 1200 * k * sp
            s = lerp(0.35, 1.35, k)
            spr = sheet_sprite()
            ss = spr.resize((max(1, int(spr.width * s)), max(1, int(spr.height * s))), Image.Resampling.BILINEAR).rotate(rot * 60 * k, expand=True)
            paste_c(img, ss, x, y)


@reg('declaration')
class Declaration(Scene):
    move = 'pan_l'
    TEXT = '吾等은玆에我朝鮮의獨立國임과朝鮮人의自主民임을宣言하노라'

    def make_static(self):
        base = noise_tex(CW, CH, (222, 204, 166), 14, 2, 51).copy()
        bd = ImageDraw.Draw(base)
        for i in range(6):
            paste_c(base, glow(int(self.rng.uniform(140, 300)), (160, 120, 70), 40), self.rng.uniform(100, CW - 100), self.rng.uniform(300, CH - 300))
        bd.rectangle((120, 300, CW - 120, 1980), outline=(130, 100, 70), width=4)
        self.clean = base.copy()
        txt = base.copy()
        dt = ImageDraw.Draw(txt)
        y = 400
        for ch in '宣言書':
            dt.text((1040, y), ch, font=font('sblack', 150), fill=(28, 22, 20), anchor='mt')
            y += 175
        self.cols = [(950, 380, 1130, 940)]
        f = font('sbold', 92)
        x = 840
        chars = list(self.TEXT)
        for ci in range(0, len(chars), 13):
            yy = 420
            for ch in chars[ci:ci + 13]:
                dt.text((x, yy), ch, font=f, fill=(34, 28, 24), anchor='mt')
                yy += 106
            self.cols.append((x - 62, 410, x + 62, yy + 10))
            x -= 160
        self.txt = txt
        return base

    def render(self, t, u):
        img = self.clean.copy()
        prog = seg(u, 0.0, 0.8) * len(self.cols)
        for i, (x0, y0, x1, y1) in enumerate(self.cols):
            k = clamp(prog - i)
            if k <= 0:
                break
            yy = int(y0 + (y1 - y0) * k)
            if yy > y0 + 1:
                img.paste(self.txt.crop((x0, y0, x1, yy)), (x0, y0))
        d = ImageDraw.Draw(img)
        k = seg(u, 0.72, 1.0)
        if k > 0:
            d.arc((910, 340, 1170, 960), 270 - 360 * k, 270, fill=(190, 30, 36), width=12)
        return img


@reg('typewriter')
class Typewriter(Scene):
    move = 'push'
    CPS = 9.0

    def make_static(self):
        img = vgrad(CW, CH, (34, 26, 22), (70, 50, 38)).copy()
        d = ImageDraw.Draw(img)
        d.rectangle((0, 1500, CW, CH), fill=(84, 58, 40))
        for y in range(1520, CH, 40):
            d.line([(0, y), (CW, y + 6)], fill=(74, 50, 34), width=3)
        d.rounded_rectangle((220, 1180, 1076, 1640), radius=60, fill=(30, 30, 34))
        for row in range(4):
            for c in range(10 - row % 2):
                x = 300 + c * 76 + (38 if row % 2 else 0)
                y = 1300 + row * 70
                d.ellipse((x - 26, y - 26, x + 26, y + 26), fill=(200, 196, 186))
                d.ellipse((x - 20, y - 20, x + 20, y + 20), fill=(60, 58, 60))
        return img

    def dyn(self, img, d, t, u):
        text = self.args[0] if self.args else 'SEOUL'
        n = min(len(text), int(t * self.CPS))
        f = font('mono', 90)
        cw = f.getlength('M')
        shift = -n * cw * 0.45 * min(1.0, 6 / max(1, len(text)))   # long words: move the paper less so the first letters stay in frame
        px0 = 330 + shift
        d.rectangle((px0, 380, px0 + 700, 1190), fill=(236, 230, 214))
        for j in range(5):
            d.line([(px0 + 60, 880 + j * 60), (px0 + 640, 880 + j * 60)], fill=(214, 206, 190), width=3)
        d.text((px0 + 70, 700), text[:n], font=f, fill=(24, 22, 26))
        d.rounded_rectangle((180, 1140, 1116, 1210), radius=34, fill=(20, 20, 22))
        if n < len(text) and (t * self.CPS) % 1 < 0.4:
            hx = px0 + 70 + n * cw * 0.98
            d.line([(hx + 20, 1140), (hx, 840)], fill=(110, 110, 116), width=9)

    def events(self):
        text = self.args[0] if self.args else 'SEOUL'
        return [(i / self.CPS, 'clack') for i in range(len(text)) if i / self.CPS < self.dur]


@reg('route')
class Route(Scene):
    move = 'drift'
    POS = [(420, 800), (860, 1060), (480, 1330)]

    def make_static(self):
        img = vgrad(CW, CH, (14, 22, 34), (26, 36, 52)).copy()
        d = ImageDraw.Draw(img)
        for i in range(-6, 16):
            y = 300 + i * 140
            d.arc((-600, y - 200, CW + 600, y + 400), 200, 340, fill=(40, 56, 76), width=2)
        for x in range(-200, CW + 200, 120):
            d.line([(x, 0), (x + 80, CH)], fill=(36, 50, 70), width=2)
        off = 96 if len(self.names()) == 2 else 42
        for name, (x, y) in zip(self.names(), self.positions()):
            f = font('bold', 66)
            if x + off + f.getlength(name) > CW - 260:   # would leave the visible frame: put it under the dot
                d.ellipse((x - 18, y - 18, x + 18, y + 18), fill=(220, 210, 190))
                d.text((x, y + 46), name, font=f, fill=(230, 220, 200), anchor='mt')
                continue
            d.ellipse((x - 18, y - 18, x + 18, y + 18), fill=(220, 210, 190))
            d.text((x + off, y), name, font=f, fill=(230, 220, 200), anchor='lm')
        return img

    def names(self):
        # route:wait|A|B (train coming to A) | route:fail|A|B (A crossed out, train goes on to B) | route:go|A|B (A to B)
        if self.args and self.args[0] in ('go', 'fail', 'wait'):
            return self.args[1:]
        return UI['nodes']

    def positions(self):
        return [(450, 1150), (800, 700)] if len(self.names()) == 2 else self.POS

    def dyn(self, img, d, t, u):
        if self.args and self.args[0] in ('go', 'fail', 'wait') and len(self.names()) == 2:
            S, T = self.positions()
            mode = self.args[0]
            if mode == 'wait':
                r = 64 + 12 * math.sin(t * 5)
                d.ellipse((S[0] - r, S[1] - r, S[0] + r, S[1] + r), outline=YELLOW, width=8)
                src = (S[0] - 200, S[1] + 520)
                p = lerp2(src, S, ease_out(seg(u, 0.05, 0.85)))
                dashed(d, src, p)
                paste_c(img, glow(100, (255, 214, 120), 170), p[0], p[1])
                return
            if mode == 'fail':
                k0 = ease_out(seg(u, 0.0, 0.3))
                r = 90 + 14 * math.sin(t * 6)
                d.ellipse((S[0] - r, S[1] - r, S[0] + r, S[1] + r), outline=(214, 40, 40), width=10)
                L = 70 * k0
                d.line([(S[0] - L, S[1] - L), (S[0] + L, S[1] + L)], fill=(214, 40, 40), width=14)
                d.line([(S[0] - L, S[1] + L), (S[0] + L, S[1] - L)], fill=(214, 40, 40), width=14)
            k1 = ease_out(seg(u, 0.35 if mode == 'fail' else 0.08, 0.85))
            p1 = lerp2(S, T, k1)
            dashed(d, S, p1)
            paste_c(img, glow(100, (255, 214, 120), 170), p1[0], p1[1])
            if k1 >= 1:
                rr = 34 + 6 * math.sin(t * 8)
                d.ellipse((T[0] - rr, T[1] - rr, T[0] + rr, T[1] + rr), outline=YELLOW, width=10)
            return
        S, T, N = self.POS
        if self.arg == '0':
            r = 80 + 16 * math.sin(t * 6)
            d.ellipse((S[0] - r, S[1] - r, S[0] + r, S[1] + r), outline=(214, 40, 40), width=9)
            for i in range(4):
                p = lerp2(S, T, 0.12 + i * 0.08)
                d.line([(p[0] - 22, p[1] - 22), (p[0] + 22, p[1] + 22)], fill=(214, 40, 40), width=9)
                d.line([(p[0] - 22, p[1] + 22), (p[0] + 22, p[1] - 22)], fill=(214, 40, 40), width=9)
            envelope(d, S[0] + 7 * math.sin(t * 30), S[1] - 120, 1.1)
        else:
            k1 = ease_out(seg(u, 0.05, 0.45))
            k2 = ease_out(seg(u, 0.5, 0.92))
            p1 = lerp2(S, T, k1)
            dashed(d, S, p1)
            pos = p1
            if k2 > 0:
                p2 = lerp2(T, N, k2)
                dashed(d, T, p2)
                pos = p2
            paste_c(img, glow(100, (255, 214, 120), 170), pos[0], pos[1])
            envelope(d, pos[0], pos[1] - 80, 1.0)
            for node, kk in ((T, k1), (N, k2)):
                if kk >= 1:
                    d.ellipse((node[0] - 28, node[1] - 28, node[0] + 28, node[1] + 28), outline=YELLOW, width=9)


@reg('searchlight')
class Searchlight(Scene):
    move = 'tilt_up'

    def make_static(self):
        img = vgrad(CW, CH, (10, 12, 20), (30, 30, 40)).copy()
        d = ImageDraw.Draw(img)
        for i in range(9):
            x = i * 160 - 40
            h = int(self.rng.uniform(0, 160))
            d.rectangle((x, 1320 - h, x + 150, 1760), fill=(20, 18, 24))
            d.polygon([(x - 20, 1320 - h), (x + 75, 1320 - h - 60), (x + 170, 1320 - h)], fill=(16, 14, 20))
        d.rectangle((0, 1760, CW, CH), fill=(14, 12, 18))
        return img

    def dyn(self, img, d, t, u):
        a1 = 70 + 30 * math.sin(t * 1.2)
        a2 = 110 + 30 * math.sin(t * 0.9 + 2)
        soft_paste(img, [cone((300, 300), a1, 7, 2100), cone((1000, 260), a2, 7, 2100)], (230, 230, 210), alpha=70, blur=4)
        person(d, lerp(250, 1050, u), 1900, 0.95, (6, 6, 10), 'walk', 0, 'fedora', t)


@reg('handoff')
class Handoff(Scene):
    move = 'push'

    def make_static(self):
        img = vgrad(CW, CH, (16, 16, 24), (36, 32, 36)).copy()
        d = ImageDraw.Draw(img)
        d.rectangle((640, 520, 656, 1660), fill=(24, 22, 24))
        d.polygon([(606, 520), (690, 520), (672, 466), (624, 466)], fill=(30, 28, 30))
        d.rectangle((0, 1660, CW, CH), fill=(20, 18, 20))
        return img

    def dyn(self, img, d, t, u):
        fl = 0.85 + 0.15 * math.sin(t * 13) * math.sin(t * 3.1)
        paste_c(img, glow(400, (255, 200, 120), int(130 * fl) // 10 * 10), 648, 560)
        person(d, 400, 1680, 1.6, (12, 10, 12), 'stand', 0, 'fedora', t)
        person(d, 900, 1680, 1.55, (12, 10, 12), 'stand', 1, 'cap', t)
        k = smooth(seg(u, 0.12, 0.75))
        envelope(d, lerp(520, 780, k), 1150 - 150 * math.sin(math.pi * k), 1.25)


@reg('shoe')
class Shoe(Scene):
    move = 'push'

    def make_static(self):
        img = vgrad(CW, CH, (96, 80, 66), (140, 118, 94)).copy()
        d = ImageDraw.Draw(img)
        paste_c(img, glow(520, (255, 230, 190), 90), CX, 900)
        d.rectangle((0, 1300, CW, CH), fill=(84, 68, 56))
        return img

    def dyn(self, img, d, t, u):
        dx = lerp(0, 180, ease_in(seg(u, 0.82, 1.0)))
        ox, oy = 160 + dx, 1170
        body = [(ox, oy), (ox + 40, oy - 120), (ox + 260, oy - 180), (ox + 460, oy - 250), (ox + 560, oy - 380),
                (ox + 760, oy - 390), (ox + 830, oy - 250), (ox + 850, oy - 60), (ox + 830, oy)]
        d.polygon(body, fill=(70, 38, 24), outline=(150, 100, 70))
        d.line([(ox + 300, oy - 170), (ox + 560, oy - 370)], fill=(160, 110, 76), width=8)
        d.rectangle((ox - 10, oy, ox + 580, oy + 32), fill=(34, 22, 18))
        hd = lerp(0, 150, ease_out(seg(u, 0.08, 0.28))) - lerp(0, 150, ease_in(seg(u, 0.62, 0.76)))
        if hd > 12:
            d.rectangle((ox + 630, oy + 4, ox + 800, oy + hd), fill=(14, 10, 10))
        d.rectangle((ox + 600, oy - 6 + hd, ox + 830, oy + 126 + hd), fill=(52, 32, 22), outline=(120, 80, 56), width=4)
        kp = seg(u, 0.28, 0.58)
        if 0 < kp and u < 0.66:
            py = lerp(480, oy + 30, ease_out(kp))
            d.rectangle((ox + 650, py, ox + 780, py + 74), fill=(236, 226, 200))
            d.line([(ox + 662, py + 22), (ox + 768, py + 22)], fill=(120, 100, 80), width=4)
            d.line([(ox + 662, py + 46), (ox + 740, py + 46)], fill=(120, 100, 80), width=4)

    def kick(self, t):
        tk = 0.76 * self.dur
        return 14 * math.exp(-(t - tk) * 10) if t >= tk else 0.0

    def events(self):
        return [(0.28 * self.dur, 'clack'), (0.76 * self.dur, 'clack')]


@reg('telegraph')
class Telegraph(Scene):
    move = 'tilt_up'

    def setup(self):
        self.pulses = [(int(self.rng.integers(0, 3)), self.rng.uniform(0, 1)) for _ in range(10)]

    def make_static(self):
        red = self.arg == 'red'
        sky = ((60, 24, 24), (150, 66, 46)) if red else ((40, 40, 60), (200, 150, 110))
        img = vgrad(CW, CH, *sky).copy()
        d = ImageDraw.Draw(img)
        vp = (648, 760)
        d.rectangle((0, vp[1] + 30, CW, CH), fill=(56, 44, 40) if red else (90, 80, 60))
        self.pts = []
        for i in range(11):
            z = 1 + i * 1.05
            x = vp[0] + 560 / z
            yb = vp[1] + 1350 / z
            h = 1150 / z
            pw = max(2, 34 / z)
            d.rectangle((x - pw, yb - h, x + pw, yb), fill=(30, 22, 20))
            d.rectangle((x - 130 / z, yb - h + 30 / z, x + 130 / z, yb - h + 52 / z), fill=(30, 22, 20))
            self.pts.append((x, yb - h + 30 / z, z))
        for w, o in enumerate((-110, 0, 110)):
            line = [(x + o / z, y) for (x, y, z) in self.pts]
            d.line(line, fill=(24, 18, 16), width=3)
        return img

    def wire_point(self, w, s):
        o = (-110, 0, 110)[w]
        n = len(self.pts) - 1
        f = s * n
        i = min(n - 1, int(f))
        k = f - i
        x0, y0, z0 = self.pts[i]
        x1, y1, z1 = self.pts[i + 1]
        return lerp(x0 + o / z0, x1 + o / z1, k), lerp(y0, y1, k), lerp(z0, z1, k)

    def dyn(self, img, d, t, u):
        col = (255, 90, 70) if self.arg == 'red' else (255, 214, 120)
        for (w, ph) in self.pulses:
            s = (ph + t * 0.45) % 1
            x, y, z = self.wire_point(w, s)
            r = max(8, int(70 / z) // 4 * 4)
            paste_c(img, glow(r, col, 230), x, y)
        code = '·−·· −−− ·−· · −·−'
        n = int(t * 10) % (len(code) + 8)
        d.text((CX, 420), code[:n], font=font('bold', 84), fill=(250, 236, 200), anchor='mm')


@reg('press')
class Press(Scene):
    move = 'pan_r'

    def make_static(self):
        img = vgrad(CW, CH, (22, 20, 22), (50, 44, 40)).copy()
        d = ImageDraw.Draw(img)
        d.rectangle((0, 1660, CW, CH), fill=(30, 28, 28))
        return img

    def dyn(self, img, d, t, u):
        y0, y1 = 1000, 1340
        d.rectangle((0, y0, CW, y1), fill=(232, 224, 204))
        off = -(t * 520) % 900
        label = self.args[0] if self.args else ''
        for x in range(-900, CW + 900, 900):
            xx = x + off
            d.text((xx + 40, y0 + 36), self.args[1] if len(self.args) > 1 else 'NEW YORK', font=font('sblack', 96), fill=(30, 26, 24))
            d.text((xx + 40, y0 + 170), label, font=font('sbold', 84), fill=(150, 30, 34))
            for j in range(2):
                d.line([(xx + 630, y0 + 80 + j * 70), (xx + 860, y0 + 80 + j * 70)], fill=(120, 110, 100), width=10)
        for (cx, cy, r, sp) in [(380, 840, 170, 1.0), (900, 840, 140, -1.2), (380, 1500, 170, -1.0), (900, 1500, 140, 1.2)]:
            d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=(60, 58, 60))
            d.ellipse((cx - r + 20, cy - r + 20, cx + r - 20, cy + r - 20), fill=(84, 82, 84))
            a0 = t * 4 * sp
            for k in range(6):
                a = a0 + k * math.pi / 3
                d.line([(cx, cy), (cx + math.cos(a) * (r - 24), cy + math.sin(a) * (r - 24))], fill=(40, 38, 40), width=12)

    def flash(self, t):
        return 0.12 if (t % 1.3) < 0.07 else 0.0


@reg('reporter')
class Reporter(Scene):
    move = 'push'
    FL = (0.35, 1.25, 2.2, 3.1)

    def make_static(self):
        img = vgrad(CW, CH, (14, 14, 18), (40, 36, 40)).copy()
        return img

    def dyn(self, img, d, t, u):
        d.text((CX + 40, 960), '?', font=font('sblack', int(lerp(700, 820, u))), fill=(210, 170, 50), anchor='mm')
        person(d, CX - 40, 2120, 2.6, (8, 8, 10), 'stand', 0, 'fedora', t)
        d.rectangle((CX - 200, 1190, CX + 30, 1350), fill=(18, 18, 20))
        d.ellipse((CX - 160, 1225, CX - 50, 1325), fill=(44, 44, 50))
        for tf in self.FL:
            if tf <= t < tf + 0.25:
                k = 1 - (t - tf) / 0.25
                paste_c(img, glow(720, (255, 252, 240), int(200 * k) // 20 * 20), CX - 120, 1160)

    def flash(self, t):
        for tf in self.FL:
            if tf <= t < tf + 0.12:
                return 0.18
        return 0.0

    def events(self):
        return [(tf, 'flash') for tf in self.FL if tf < self.dur]


@reg('village')
class Village(Scene):
    move = 'pan_l'

    def setup(self):
        r = self.rng
        self.crows = [(r.uniform(0, CW), r.uniform(420, 900), r.uniform(70, 150), r.uniform(0, 6)) for _ in range(9)]

    def make_static(self):
        a = self.arg
        if a == 'ominous':
            sky = ((44, 14, 16), (150, 58, 40))
        elif a == 'church':
            sky = ((40, 30, 50), (190, 110, 70))
        else:
            sky = ((60, 44, 70), (224, 150, 90))
        img = vgrad(CW, CH, *sky).copy()
        d = ImageDraw.Draw(img)
        if a == 'church':
            mountains(d, 1250, mix(sky[0], sky[1], 0.6), 41, 150)
        else:
            mountains(d, 1180, mix(sky[0], (0, 0, 0), 0.25), 41, 200)
            mountains(d, 1290, mix(sky[0], (0, 0, 0), 0.5), 42, 130)
        d.rectangle((0, 1440, CW, CH), fill=(36, 28, 26))
        dark = a in ('ominous', 'church')
        if a == 'church':
            houses = [(170, 1460, 0.8), (1120, 1450, 0.85), (250, 1620, 1.05), (1060, 1640, 1.1)]
            church_building(d, CX, 1520, 1.05, dark=True)
        else:
            houses = [(160, 1450, 0.8), (420, 1430, 0.95), (760, 1460, 0.85), (1060, 1440, 0.9), (300, 1580, 1.1), (900, 1600, 1.15)]
        for (x, y, s) in houses:
            thatched(d, x, y, s, dark=dark)
        self.smoke = Smoke(self.rng, [(x + 60 * s, y - 220 * s) for (x, y, s) in houses[:4]], n_per=4,
                           color=(80, 70, 66) if dark else (200, 190, 180), alpha=110, r0=30, r1=120, life=4.5)
        return img

    def dyn(self, img, d, t, u):
        self.smoke.draw(img, t)
        if self.arg in ('ominous', 'church'):
            for (x, y, v, ph) in self.crows:
                xx = (x + v * t) % (CW + 100) - 50
                yy = y + 14 * math.sin(t * 2 + ph)
                fl = 14 * math.sin(t * 9 + ph)
                d.line([(xx - 28, yy - fl), (xx, yy), (xx + 28, yy - fl)], fill=(16, 10, 10), width=5)


@reg('crowd_manse')
class Crowd(Scene):
    move = 'pan_r'

    def setup(self):
        r = self.rng
        self.back = [(120 + i * 150 + r.uniform(-30, 30), 1560, r.uniform(0.62, 0.75), r.uniform(0, 6), ['gat', None, 'gat'][i % 3]) for i in range(8)]
        self.front = [(60 + i * 190 + r.uniform(-30, 30), 1860, r.uniform(0.9, 1.05), r.uniform(0, 6), [None, 'gat'][i % 2]) for i in range(7)]
        self.flags = [(260, 0.2), (620, 1.3), (980, 2.1)]
        self.motes = Motes(r, 30, (240, 226, 196), v=(-10, 10, -40, -10))

    def make_static(self):
        img = vgrad(CW, CH, (214, 200, 170), (190, 160, 120)).copy()
        d = ImageDraw.Draw(img)
        for i in range(7):
            x = i * 200 - 20
            d.rectangle((x, 1160, x + 170, 1400), fill=(150, 124, 92))
            d.polygon([(x - 20, 1160), (x + 85, 1090), (x + 190, 1160)], fill=(120, 96, 70))
        d.rectangle((0, 1400, CW, CH), fill=(150, 128, 96))
        return img

    def dyn(self, img, d, t, u):
        for (x, y, s, ph, hat) in self.back:
            person(d, x, y, s, (64, 52, 46), 'manse', ph, hat, t)
        for (x, ph) in self.flags:
            top = 760 + 20 * math.sin(t * 2 + ph)
            d.line([(x, top), (x, 1500)], fill=(70, 50, 36), width=8)
            taegukgi(d, x, top, 210, 140, t, ph)
        for (x, y, s, ph, hat) in self.front:
            person(d, x, y, s, (34, 28, 26), 'manse', ph, hat, t)
        self.motes.draw(d, t)


@reg('boots')
class Boots(Scene):
    move = 'pan_r'

    def setup(self):
        self.motes = Motes(self.rng, 40, (200, 180, 150), area=(0, 1150, CW, 1500), v=(-40, 40, -30, 0))

    def make_static(self):
        img = vgrad(CW, CH, (150, 130, 110), (176, 150, 116)).copy()
        d = ImageDraw.Draw(img)
        img.paste(noise_tex(CW, CH - 1150, (122, 98, 70), 16, 2, 81), (0, 1150))
        d.line([(0, 1150), (CW, 1150)], fill=(90, 74, 56), width=4)
        return img

    def dyn(self, img, d, t, u):
        for row, (hy, fy0, sc, col, n, sp) in enumerate([(820, 1180, 0.6, (96, 90, 70), 7, 190), (860, 1340, 1.0, (60, 58, 44), 5, 300)]):
            for i in range(n):
                bx = ((i * sp + t * 230 * sc) % (CW + 500)) - 250
                ph = t * 6.5 + i * 0.9 + row
                coat = (bx - 70 * sc, hy - 120 * sc, bx + 70 * sc, hy + 30 * sc)
                d.rectangle(coat, fill=mix(col, (0, 0, 0), 0.2))
                for leg in (0, 1):
                    a = math.sin(ph + leg * math.pi) * 0.42
                    hip = (bx + (leg - 0.5) * 40 * sc, hy)
                    lift = max(0.0, math.sin(ph + leg * math.pi + 1.2)) * 50 * sc
                    L = fy0 - hy
                    foot = (hip[0] + math.sin(a) * L, fy0 - lift)
                    d.line([hip, foot], fill=col, width=int(62 * sc))
                    fx, fy = foot
                    d.rounded_rectangle((fx - 40 * sc, fy - 120 * sc, fx + 34 * sc, fy + 6 * sc), radius=int(14 * sc), fill=(16, 13, 12))
                    d.rounded_rectangle((fx - 42 * sc, fy - 24 * sc, fx + 90 * sc, fy + 22 * sc), radius=int(18 * sc), fill=(10, 8, 8))
        self.motes.draw(d, t)

    def events(self):
        return [(k * 0.48, 'thump') for k in range(int(self.dur / 0.48) + 1)]


@reg('church')
class Church(Scene):
    move = 'push'

    def make_static(self):
        still = self.arg == 'still'
        sky = ((40, 30, 44), (170, 100, 70)) if still else ((150, 146, 140), (206, 196, 176))
        img = vgrad(CW, CH, *sky).copy()
        d = ImageDraw.Draw(img)
        mountains(d, 1250, mix(sky[0], (0, 0, 0), 0.3), 51, 160)
        d.rectangle((0, 1390, CW, CH), fill=(60, 50, 42) if not still else (26, 20, 20))
        church_building(d, CX, 1400, 1.55, dark=still)
        return img

    def dyn(self, img, d, t, u):
        if self.arg == 'enter':
            for i in range(8):
                k = clamp((t - i * 0.32) / 1.9)
                if k <= 0 or k >= 1:
                    continue
                side = -1 if i % 2 == 0 else 1
                x = lerp(CX + side * 640, CX + side * 30, k)
                y = lerp(1640, 1410, k)
                s = lerp(0.8, 0.42, k)
                person(d, x, y, s, (32, 26, 24), 'walk', i, 'gat' if i % 3 == 0 else None, t)


@reg('church_doors')
class ChurchDoors(Scene):
    move = 'still'

    def setup(self):
        self.motes = Motes(self.rng, 50, (200, 180, 150), area=(150, 400, 1150, 1900), v=(-10, 10, 60, 140))

    def make_static(self):
        img = noise_tex(CW, CH, (128, 100, 70), 14, 2, 61).copy()
        d = ImageDraw.Draw(img)
        self.box = (248, 420, 1048, 1760)
        x0, y0, x1, y1 = self.box
        d.rectangle((x0 - 50, y0 - 50, x1 + 50, y1), fill=(70, 46, 30))
        d.rectangle((x0, y0, x1, y1), fill=(10, 8, 8))
        return img

    def dyn(self, img, d, t, u):
        x0, y0, x1, y1 = self.box
        mid = (x0 + x1) / 2
        g = lerp(230, 0, ease_in(seg(u, 0.1, 0.42)))
        for (a, b) in [(x0, mid - g / 2), (mid + g / 2, x1)]:
            if b - a < 2:
                continue
            d.rectangle((a, y0, b, y1), fill=(96, 64, 40))
            for x in range(int(a) + 60, int(b), 80):
                d.line([(x, y0), (x, y1)], fill=(70, 46, 30), width=6)
            for yy in (y0 + 200, y1 - 260):
                d.rectangle((a + 10, yy, b - 10, yy + 40), fill=(36, 30, 28))
        kb = ease_in(seg(u, 0.5, 0.62))
        by = lerp(y0 - 320, (y0 + y1) / 2 - 40, kb)
        d.rectangle((x0 - 80, by, x1 + 80, by + 84), fill=(54, 36, 24))
        if u > 0.62:
            self.motes.draw(d, t)

    def kick(self, t):
        k = 0.0
        t1, t2 = 0.42 * self.dur, 0.62 * self.dur
        if t >= t1:
            k += 16 * math.exp(-(t - t1) * 10)
        if t >= t2:
            k += 30 * math.exp(-(t - t2) * 9)
        return k

    def events(self):
        return [(0.42 * self.dur, 'impact'), (0.62 * self.dur, 'impact')]


@reg('church_fire')
class ChurchFire(Scene):
    move = 'drift'

    def setup(self):
        rid = 1460 - 320 * 1.5
        self.smoke = Smoke(self.rng, [(CX + x, rid) for x in (-300, -120, 60, 240)], n_per=6, color=(40, 32, 30), alpha=160,
                           r0=60, r1=230, life=3.4, rise=(150, 260))
        self.embers = Embers(self.rng, 70, (150, 300, 1150, 1500))

    def make_static(self):
        img = vgrad(CW, CH, (26, 12, 12), (96, 40, 24)).copy()
        d = ImageDraw.Draw(img)
        mountains(d, 1300, (30, 16, 16), 61, 150)
        d.rectangle((0, 1460, CW, CH), fill=(16, 10, 10))
        church_building(d, CX, 1460, 1.5, dark=True)
        return img

    def dyn(self, img, d, t, u):
        fl = 0.8 + 0.2 * math.sin(t * 11) * math.sin(t * 4.3)
        paste_c(img, glow(660, (255, 120, 40), int(150 * fl) // 15 * 15), CX, 1150)
        ridge = 1460 - 320 * 1.5
        for i in range(18):
            x = CX - 390 + i * 46
            h = 130 + 90 * math.sin(t * 8 + i * 1.3) + 60 * math.sin(t * 13 + i)
            d.polygon([(x - 36, ridge + 40), (x + 36, ridge + 40), (x + 10 * math.sin(t * 9 + i), ridge - h)], fill=(255, 150, 50))
            d.polygon([(x - 18, ridge + 40), (x + 18, ridge + 40), (x + 6 * math.sin(t * 9 + i), ridge - h * 0.6)], fill=(255, 222, 120))
        for k in (-2, 2):
            x = CX + k * 120 * 1.5
            c = mix((200, 80, 20), (255, 200, 90), 0.5 + 0.5 * math.sin(t * 15 + k))
            d.rectangle((x - 60, 1460 - 240, x + 60, 1460 - 105), fill=c)
        self.smoke.draw(img, t)
        self.embers.draw(d, t)

    def events(self):
        return [(0.0, 'crackle', self.dur)]


@reg('numbers')
class Numbers(Scene):
    move = 'push'

    def setup(self):
        self.ash = Motes(self.rng, 60, (150, 140, 130), area=(100, 300, 1200, 2000), v=(-20, 20, 40, 110))

    def make_static(self):
        img = noise_tex(CW, CH, (34, 28, 26), 14, 6, 71).copy()
        paste_c(img, glow(700, (120, 40, 20), 90), CX, 1100)
        return img

    def dyn(self, img, d, t, u):
        a = self.args[:6] + (['0', '0'] + UI['numbers'])[len(self.args):6]
        n1, n2 = int(a[0]), int(a[1])
        l1, l2, un1, un2 = a[2], a[3], a[4], a[5]
        v1 = int(round(n1 * ease_out(seg(u, 0.0, 0.35))))
        v2 = int(round(n2 * ease_out(seg(u, 0.45, 0.8))))
        f = font('sblack', 250)
        fu = font('sbold', 110)
        fl = font('bold', 56)

        def num(v, y, unit):
            if unit:
                d.text((CX + 10, y), f'{v}', font=f, fill=(210, 44, 44), anchor='rm')
                d.text((CX + 30, y + 26), unit, font=fu, fill=(240, 230, 210), anchor='lm')
            else:
                d.text((CX, y), f'{v}', font=f, fill=(210, 44, 44), anchor='mm')
        d.text((CX, 660), l1, font=fl, fill=(230, 214, 190), anchor='mm')
        num(v1, 840, un1)
        if u > 0.42:
            d.text((CX, 1030), l2, font=fl, fill=(230, 214, 190), anchor='mm')
            num(v2, 1205, un2)
        self.ash.draw(d, t)


@reg('memorial')
class Memorial(Scene):
    move = 'tilt_down'

    def setup(self):
        self.petals = Leaves(self.rng, 40, 0, CW, 300, 1900, [(250, 246, 236), (246, 230, 160)], size=(8, 14), vy=(40, 110), vx=(20, 70))

    def make_static(self):
        img = vgrad(CW, CH, (236, 214, 166), (198, 170, 130)).copy()
        d = ImageDraw.Draw(img)
        mountains(d, 1120, (176, 156, 124), 91, 150)
        d.rectangle((0, 1200, CW, CH), fill=(120, 112, 78))
        for row in range(3):
            for c in range(5):
                x = 180 + c * 240 + (120 if row % 2 else 0)
                y = 1330 + row * 180
                d.pieslice((x - 110, y - 80, x + 110, y + 80), 180, 360, fill=(96, 104, 62))
                for j in range(6):
                    fx = x + self.rng.uniform(-90, 90)
                    fy = y + self.rng.uniform(0, 30)
                    d.ellipse((fx - 9, fy - 9, fx + 9, fy + 9), fill=(250, 248, 240) if j % 2 else (244, 214, 90))
        d.rectangle((600, 1000, 696, 1250), fill=(150, 146, 140))
        d.polygon([(588, 1000), (648, 950), (708, 1000)], fill=(150, 146, 140))
        return img

    def dyn(self, img, d, t, u):
        soft_paste(img, rays((60, 160), [28, 40, 52, 64], 3.5, 2700, rot=4 * math.sin(t * 0.4)), (255, 246, 214), alpha=70, blur=6)
        self.petals.draw(d, t)


@reg('bicycle')
class Bicycle(Scene):
    move = 'push'

    def make_static(self):
        img = vgrad(CW, CH, (190, 180, 160), (232, 214, 180)).copy()
        d = ImageDraw.Draw(img)
        self.hor = 900
        mountains(d, 900, (150, 140, 120), 101, 90)
        d.rectangle((0, 900, CW, CH), fill=(118, 120, 72))
        d.polygon([(CX - 30, 900), (CX + 30, 900), (CX + 720, CH), (CX - 720, CH)], fill=(170, 146, 110))
        return img

    def cyclist(self, d, x, y, s, t):
        c = (26, 22, 20)
        r = 120 * s
        for wx in (x - 170 * s, x + 170 * s):
            d.ellipse((wx - r, y - r, wx + r, y + r), outline=c, width=max(2, int(12 * s)))
            for k in range(8):
                a = t * 9 + k * math.pi / 4
                d.line([(wx, y), (wx + math.cos(a) * r, y + math.sin(a) * r)], fill=c, width=max(1, int(4 * s)))
        d.line([(x - 170 * s, y), (x, y - 20 * s), (x + 170 * s, y), (x + 80 * s, y - 170 * s), (x - 60 * s, y - 160 * s), (x, y - 20 * s)], fill=c, width=max(2, int(12 * s)))
        hx, hy = x - 40 * s, y - 330 * s
        d.line([(x - 60 * s, y - 170 * s), (hx, hy)], fill=c, width=max(2, int(40 * s)))
        d.ellipse((hx - 34 * s, hy - 90 * s, hx + 34 * s, hy - 22 * s), fill=c)
        d.rectangle((hx - 54 * s, hy - 96 * s, hx + 54 * s, hy - 84 * s), fill=c)
        d.line([(hx + 10 * s, hy + 30 * s), (x + 80 * s, y - 170 * s)], fill=c, width=max(2, int(18 * s)))
        for sg in (1, -1):
            a = t * 9 + (0 if sg > 0 else math.pi)
            px, py = x + math.cos(a) * 40 * s, y - 20 * s + math.sin(a) * 40 * s
            d.line([(x - 60 * s, y - 170 * s), (px, py)], fill=c, width=max(2, int(22 * s)))

    def dyn(self, img, d, t, u):
        if self.arg == 'wheel':
            cx, cy, r = CX, 1180, 520
            d.rectangle((0, 1700, CW, CH), fill=(120, 100, 76))
            for i in range(14):
                yy = 1720 + i * 40
                xx = (-(t * 1400) - i * 173) % (CW + 300) - 150
                d.line([(xx, yy), (xx + 260, yy)], fill=(150, 128, 98), width=8)
            for b in range(3):
                a0 = t * 12 - b * 0.06
                col = (60, 52, 46) if b == 0 else (110, 100, 90)
                for k in range(24):
                    a = a0 + k * math.pi / 12
                    d.line([(cx, cy), (cx + math.cos(a) * r, cy + math.sin(a) * r)], fill=col, width=6 if b == 0 else 3)
            d.ellipse((cx - r, cy - r, cx + r, cy + r), outline=(30, 26, 24), width=40)
            d.ellipse((cx - 50, cy - 50, cx + 50, cy + 50), fill=(30, 26, 24))
            return
        hor = self.hor
        for i in range(14):
            z = ((i / 14) + t * 0.6) % 1
            y = hor + (CH - hor) * z ** 2
            w = 60 + 1300 * z ** 2
            for sg in (-1, 1):
                d.line([(CX + sg * w * 0.25, y), (CX + sg * (w * 0.25 + 50 * z), y + 40 * z)], fill=(140, 116, 84), width=max(1, int(12 * z)))
        k = ease_in(u)
        s = lerp(0.35, 1.7, k)
        y = lerp(1050, 1950, k)
        self.cyclist(d, CX + 40 * math.sin(t * 2), y, s, t)


@reg('hospital')
class Hospital(Scene):
    move = 'tilt_up'

    def setup(self):
        self.motes = Motes(self.rng, 40, (220, 220, 235))

    def make_static(self):
        img = vgrad(CW, CH, (14, 16, 30), (52, 50, 70)).copy()
        d = ImageDraw.Draw(img)
        paste_c(img, glow(210, (210, 220, 255), 90), 1050, 480)
        d.ellipse((1000, 430, 1100, 530), fill=(236, 236, 226))
        x0, x1, y0, gy = 200, 1096, 700, 1600
        d.rectangle((x0, y0, x1, gy), fill=(80, 40, 34))
        d.polygon([(x0 - 30, y0), (CX, y0 - 160), (x1 + 30, y0)], fill=(50, 30, 30))
        self.wins = []
        for r in range(4):
            for c in range(6):
                wx, wy = x0 + 70 + c * 140, y0 + 70 + r * 210
                d.rectangle((wx, wy, wx + 80, wy + 130), fill=(30, 28, 40))
                self.wins.append((wx, wy))
        d.rectangle((0, gy, CW, CH), fill=(24, 22, 30))
        self.order = list(self.rng.permutation(len(self.wins)))
        return img

    def dyn(self, img, d, t, u):
        n = int(seg(u, 0.0, 0.8) * len(self.wins))
        for i in range(n):
            wx, wy = self.wins[self.order[i]]
            d.rectangle((wx, wy, wx + 80, wy + 130), fill=(255, 200, 110))
        self.motes.draw(d, t)


@reg('endcard')
class EndCard(Scene):
    move = 'still'

    def make_static(self):
        return Image.new('RGB', (CW, CH), (10, 8, 8))

    def dyn(self, img, d, t, u):
        fl = 0.8 + 0.2 * math.sin(t * 7)
        for (x, y) in [(120, 420), (1180, 1900), (1150, 380), (140, 1980)]:
            paste_c(img, glow(540, (255, 110, 30), int(150 * fl) // 15 * 15), x + 30 * math.sin(t + x), y)
        ep_no, title, series = (self.args + ['', '', ''])[:3]
        d.text((CX, 740), UI['next'], font=font('bold', 72), fill=YELLOW, anchor='mm')
        d.text((CX, 960), ep_no, font=font('sblack', 250), fill=(250, 244, 230), anchor='mm')
        size = 90
        while size > 60 and font('black', size).getlength(title) > 800:
            size -= 4
        ft = font('black', size)
        if ft.getlength(title) <= 800:
            d.text((CX, 1220), title, font=ft, fill=(250, 244, 230), anchor='mm')
        else:
            words = title.split(' ')
            best = min(range(1, len(words)), key=lambda i: abs(ft.getlength(' '.join(words[:i])) - ft.getlength(' '.join(words[i:]))))
            d.text((CX, 1175), ' '.join(words[:best]), font=ft, fill=(250, 244, 230), anchor='mm')
            d.text((CX, 1270), ' '.join(words[best:]), font=ft, fill=(250, 244, 230), anchor='mm')
        d.text((CX, 1400), series, font=font('bold', 52), fill=(210, 196, 170), anchor='mm')
        d.text((CX + 40 * math.sin(t * 5), 1560), '→', font=font('black', 110), fill=YELLOW, anchor='mm')

    def events(self):
        return [(0.0, 'hit')]
