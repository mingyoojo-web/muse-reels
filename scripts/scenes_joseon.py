# scenes_joseon.py - Joseon palace scenes (18th century) plus courtroom / robe / banquet / cell-visitor scenes.
# Imported by render.py; registers into the same REG as scenes.py. Silhouettes only, no drawn faces of real people.
import math
from PIL import Image, ImageDraw, ImageFilter
from core import *
from scenes import reg, REG, Scene, person, Motes, CX
from scenes_people import figure, kneel, name_tag, head_of, blood_pool, violent, BLOOD

DARK = (22, 18, 20)


def robed(d, x, y, s, color, hat='samo', arm=None, trim=None, sway=0.0):
    # standing figure in a long robe. hat: samo (winged official's cap), king (upright wings), gat, knot (bare topknot), lady
    # arm = angle in degrees of a raised right/left arm (0 = right, 180 = left, -90 = up)
    h = 400 * s
    w = 150 * s if hat == 'lady' else 108 * s
    top = y - h
    d.polygon([(x - 50 * s + sway, top), (x + 50 * s + sway, top), (x + w, y), (x - w, y)], fill=color)
    for sg in (1, -1):   # wide sleeves joined in front
        if arm is not None and sg == (1 if abs(arm) < 90 else -1):
            continue
        d.polygon([(x + sg * 40 * s + sway, top + 10 * s), (x + sg * 92 * s, top + 150 * s), (x + sg * 60 * s, top + 215 * s),
                   (x, top + 170 * s)], fill=color)
    if arm is not None:
        a = math.radians(arm)
        sg = 1 if abs(arm) < 90 else -1
        sx, sy = x + sg * 34 * s + sway, top + 34 * s
        ex, ey = sx + 185 * s * math.cos(a), sy + 185 * s * math.sin(a)
        d.line([(sx, sy), (ex, ey)], fill=color, width=max(3, int(34 * s)))
        d.polygon([(sx + (ex - sx) * 0.45, sy + (ey - sy) * 0.45), (ex, ey), (ex - sg * 12 * s, ey + 78 * s)], fill=color)
        d.line([(ex, ey), (ex + 34 * s * math.cos(a), ey + 34 * s * math.sin(a))], fill=color, width=max(2, int(12 * s)))
    if trim:
        d.line([(x - 62 * s + sway, top + 120 * s), (x + 62 * s + sway, top + 120 * s)], fill=trim, width=max(2, int(10 * s)))
    headwear(d, x + sway, top - 30 * s, s, color, hat)
    return top - 100 * s


def headwear(d, x, hy, s, color, hat):
    hr = 36 * s
    d.ellipse((x - hr, hy - hr, x + hr, hy + hr), fill=color)
    if hat in ('samo', 'king'):
        d.rounded_rectangle((x - 36 * s, hy - 52 * s, x + 36 * s, hy - 8 * s), radius=max(1, int(8 * s)), fill=color)
        d.rounded_rectangle((x - 26 * s, hy - 84 * s, x + 26 * s, hy - 30 * s), radius=max(1, int(14 * s)), fill=color)
        if hat == 'samo':
            for sg in (1, -1):
                a, b = sorted((x + sg * 34 * s, x + sg * 96 * s))
                d.ellipse((a, hy - 34 * s, b, hy - 12 * s), fill=color)
        else:
            for sg in (1, -1):
                d.ellipse((x + sg * 20 * s - 11 * s, hy - 118 * s, x + sg * 20 * s + 11 * s, hy - 50 * s), fill=color)
    elif hat == 'gat':
        d.ellipse((x - 84 * s, hy - 34 * s, x + 84 * s, hy - 12 * s), fill=color)
        d.rectangle((x - 28 * s, hy - 78 * s, x + 28 * s, hy - 20 * s), fill=color)
    elif hat == 'lady':
        d.ellipse((x - 62 * s, hy - 62 * s, x + 62 * s, hy - 4 * s), fill=color)
        d.line([(x - 78 * s, hy - 10 * s), (x + 78 * s, hy - 10 * s)], fill=color, width=max(2, int(8 * s)))
    elif hat == 'knot':
        d.ellipse((x - 13 * s, hy - hr - 24 * s, x + 13 * s, hy - hr + 8 * s), fill=color)


def kneeling(d, x, y, s, color, bow=0.0, hat='knot'):
    # kneeling, seen from the front three-quarter; bow 0 = upright, 1 = forehead on the ground (to the right)
    a = bow * math.radians(88)
    d.ellipse((x - 96 * s, y - 72 * s, x + 84 * s, y + 10 * s), fill=color)
    hx, hy = x - 10 * s, y - 40 * s
    L = 200 * s
    tx, ty = hx + L * math.sin(a), hy - L * math.cos(a)
    nx, ny = math.cos(a), math.sin(a)
    d.polygon([(hx - 66 * s * nx, hy - 66 * s * ny), (hx + 66 * s * nx, hy + 66 * s * ny),
               (tx + 44 * s * nx, ty + 44 * s * ny), (tx - 44 * s * nx, ty - 44 * s * ny)], fill=color)
    headx, heady = tx + 36 * s * math.sin(a), min(y - 22 * s, ty - 36 * s * math.cos(a) + 10 * s * bow)
    headwear(d, headx, heady, s, color, hat)
    d.line([(tx, ty + 24 * s), (headx + 30 * s, y - 8 * s)] if bow > 0.4 else [(tx + 30 * s, ty + 40 * s), (x + 60 * s, y - 60 * s)],
           fill=color, width=max(3, int(26 * s)))
    return headx, heady - 80 * s


def tiled_roof(d, cx, y, half, h, color, ridge):
    pts = []
    for i in range(21):
        k = i / 20 * 2 - 1
        pts.append((cx + k * half, y - 46 * abs(k) ** 3))
    d.polygon([(cx - half * 0.66, y - h), (cx + half * 0.66, y - h)] + pts[::-1], fill=color)
    for i in range(-14, 15):
        d.line([(cx + i * half * 0.046, y - h + 8), (cx + i * half * 0.069, y - 10 - 40 * abs(i / 14.5) ** 3)], fill=ridge, width=4)
    d.rounded_rectangle((cx - half * 0.69, y - h - 22, cx + half * 0.69, y - h + 12), radius=10, fill=ridge)


def rice_chest(d, x, y, s, lid=0.0, lock=False):
    # plain wooden rice chest standing on short legs; lid = how far it is lifted (0 closed)
    w, h = 210 * s, 230 * s
    for sg in (1, -1):
        d.rectangle((x + sg * (w - 30 * s) - 20 * s, y - 40 * s, x + sg * (w - 30 * s) + 20 * s, y), fill=(52, 32, 20))
    d.rectangle((x - w, y - 30 * s - h, x + w, y - 30 * s), fill=(112, 72, 42))
    d.rectangle((x - w + 24 * s, y - h - 6 * s, x + w - 24 * s, y - 54 * s), fill=(94, 58, 34))
    for k in (-0.34, 0.34):
        d.rectangle((x + k * w - 8 * s, y - h - 28 * s, x + k * w + 8 * s, y - 30 * s), fill=(72, 44, 26))
    yl = y - 30 * s - h
    if lid > 0.01:
        d.rectangle((x - w + 12 * s, yl - 4 * s, x + w - 12 * s, yl + 22 * s), fill=(14, 10, 8))
    d.polygon([(x - w - 22 * s, yl - 120 * s * lid), (x + w + 22 * s, yl - 34 * s * lid), (x + w + 22 * s, yl - 34 * s * lid - 36 * s),
               (x - w - 22 * s, yl - 120 * s * lid - 36 * s)], fill=(134, 88, 52))
    if lock:
        d.rectangle((x - 30 * s, yl - 4 * s, x + 30 * s, yl + 66 * s), fill=(196, 160, 80))
        d.ellipse((x - 9 * s, yl + 20 * s, x + 9 * s, yl + 40 * s), fill=(50, 36, 18))


@reg('palace')
class Palace(Scene):
    # Joseon palace courtyard in summer heat: hall, terrace, officials in two lines, the king on the steps, the prince kneeling.
    # arg: mode|king tag|prince tag. modes: court | order (king points, prince bows) | stop (tutors hold the prince back)
    # | bleed (an official beats his forehead on the stones) | boy (a child kneels behind the prince) | drag (guards pull the child away)
    # | chest (men carry in a rice chest) | point (the king points at the chest, heartbeat)
    move = 'push'
    KY = 985

    def setup(self):
        r = self.rng
        self.mode = (self.args[0] if self.args else '') or 'court'
        self.ktag = self.args[1] if len(self.args) > 1 else ''
        self.ptag = self.args[2] if len(self.args) > 2 else ''
        self.move = {'order': 'crash', 'court': 'push', 'drag': 'pan_r', 'chest': 'pan_l', 'point': 'crash', 'bleed': 'push'}.get(self.mode, 'drift')
        self.rows = []
        for i in range(5):
            for sg in (-1, 1):
                self.rows.append((CX + sg * (262 + i * 62), 1130 + i * 92, 0.46 + i * 0.085, r.uniform(0, 6)))
        self.motes = Motes(r, 46, (255, 238, 196), area=(80, 400, 1220, 1800), v=(-10, 10, -30, -8))

    def make_static(self):
        img = vgrad(CW, CH, (232, 176, 104), (214, 190, 150)).copy()
        paste_c(img, glow(460, (255, 246, 206), 200), 960, 500)
        d = ImageDraw.Draw(img)
        d.polygon([(0, 800), (260, 640), (520, 760), (800, 610), (1080, 730), (CW, 650), (CW, 1000), (0, 1000)], fill=(176, 132, 96))
        tiled_roof(d, CX, 770, 560, 170, (62, 58, 64), (44, 40, 46))
        d.rectangle((CX - 440, 766, CX + 440, 800), fill=(60, 96, 84))
        d.rectangle((CX - 420, 800, CX + 420, 990), fill=(54, 34, 30))
        for i in range(8):
            x = CX - 420 + i * 120
            d.rectangle((x - 15, 790, x + 15, 990), fill=(140, 48, 36))
            if i < 7 and i != 3:
                d.rectangle((x + 24, 830, x + 96, 980), fill=(206, 180, 130))
                for j in range(1, 4):
                    d.line([(x + 24 + j * 18, 830), (x + 24 + j * 18, 980)], fill=(96, 66, 44), width=3)
        d.rectangle((0, 985, CW, 1060), fill=(170, 158, 140))
        d.rectangle((0, 985, CW, 998), fill=(206, 194, 172))
        for i in range(3):
            d.rectangle((CX - 190 - i * 14, 1010 + i * 22, CX + 190 + i * 14, 1032 + i * 22), fill=(196 - i * 12, 184 - i * 12, 162 - i * 12))
        d.rectangle((0, 1076, CW, CH), fill=(198, 176, 138))
        for j in range(12):
            y = 1076 + int(1.5 * j * j * 6) + j * 14
            d.line([(0, y), (CW, y)], fill=(182, 160, 124), width=3)
        for i in range(-9, 10):
            d.line([(CX + i * 70, 1076), (CX + i * 240, CH)], fill=(182, 160, 124), width=3)
        return img

    def dyn(self, img, d, t, u):
        m = self.mode
        for (x, y, s, ph) in self.rows:
            robed(d, x, y, s, (74, 46, 50) if y < 1300 else (48, 32, 38), 'samo', sway=2.5 * math.sin(t * 1.3 + ph))
        # the king on the terrace
        kx, ky, ks = CX, self.KY + 10, 0.62
        arm = None
        if m in ('order', 'point', 'drag'):
            k = ease_out(clamp((u - 0.1) / (0.75 if m == 'point' else 0.25)))
            arm = lerp(100, 148 if m == 'order' else 28, k) if m == 'order' else lerp(80, 32, k)
        ktop = robed(d, kx, ky, ks, (120, 18, 22), 'king', arm=arm, trim=(214, 170, 70))
        col = (26, 24, 44)
        px, py, ps = CX - 10, 1390, 0.92
        ptop = None
        if m == 'court':
            _, ptop = kneeling(d, px, py, ps, col, 0.12 + 0.05 * math.sin(t * 1.6))
        elif m == 'order':
            _, ptop = kneeling(d, px, py, ps, col, 0.15 + 0.8 * ease_out(clamp((u - 0.3) / 0.35)))
        elif m == 'stop':
            px += 8 * math.sin(t * 9)
            _, ptop = kneeling(d, px, py, ps, col, 0.12)
            for sg, off in ((-1, 0.0), (1, 0.12)):
                k = ease_out(clamp((u - off) / 0.35))
                robed(d, lerp(px + sg * 560, px + sg * 165, k), py + 14, 0.84, DARK, 'samo', arm=(12 if sg < 0 else 168) + 5 * math.sin(t * 8 + sg))
        elif m == 'bleed':
            kneeling(d, 860, 1200, 0.58, col, 0.15)
            beat = abs(math.sin(t * 2.6))
            hx, hy = 480 + 330 * 0.95, 1345
            if violent():
                blood_pool(d, hx - 40, hy + 2, 30 + 95 * u)
            kneeling(d, 480, 1350, 1.25, DARK, 0.55 + 0.45 * beat, 'samo')
            if violent() and beat > 0.9:
                for j in range(5):
                    d.ellipse((hx - 60 + j * 34, hy - 30 - (j % 3) * 22, hx - 46 + j * 34, hy - 16 - (j % 3) * 22), fill=BLOOD)
        elif m in ('boy', 'drag'):
            kneeling(d, 820, 1360, 0.9, col, 0.2)
            if m == 'boy':
                bx = lerp(250, 470, ease_out(clamp(u / 0.4)))
                kneeling(d, bx, 1395, 0.58, DARK, 0.35 + 0.35 * abs(math.sin(t * 2.2)))
                _, ptop = None, None
                name_tag(img, bx, 1190, self.ptag)
            else:
                bx = lerp(470, 120, ease_in(clamp((u - 0.1) / 0.9)))
                person(d, bx + 6 * math.sin(t * 14), 1400, 0.56, DARK, 'manse', 0, None, t * 2)
                robed(d, bx - 95, 1405, 0.85, (40, 44, 40), 'gat', arm=18)
                robed(d, bx + 120, 1410, 0.85, (40, 44, 40), 'gat', arm=164)
            d = ImageDraw.Draw(img)
        elif m == 'chest':
            kneeling(d, 930, 1330, 0.8, col, 0.2)
            cx = lerp(-260, 500, ease_out(clamp(u / 0.8)))
            bob = 6 * math.sin(t * 7)
            for dx in (-300, 290):
                person(d, cx + dx, 1425, 0.95, DARK, 'walk' if u < 0.75 else 'stand', dx, 'gat', t)
            d.line([(cx - 330, 1215 + bob), (cx + 330, 1215 + bob)], fill=(60, 42, 26), width=18)
            rice_chest(d, cx, 1400 + bob, 0.95)
        elif m == 'point':
            kneeling(d, 420, 1370, 0.92, col, 0.1 + 0.03 * math.sin(t * 5))
            rice_chest(d, 830, 1400, 0.95, lid=0.9)
            ptop = None
            name_tag(img, 420, 1065, self.ptag)
        name_tag(img, kx + 195, ktop + 190, self.ktag)   # beside him: the series label sits above his head
        if ptop is not None and m in ('court', 'order', 'stop'):
            name_tag(img, px + (110 if m == 'order' else 0), min(ptop, 1180) - 10, self.ptag)
        d = ImageDraw.Draw(img)
        self.motes.draw(d, t)

    def kick(self, t):
        if self.mode == 'bleed':
            return 0.6 * max(0.0, abs(math.sin(t * 2.6)) - 0.9) * 10
        return 0.0

    def events(self):
        if self.mode == 'point':
            return [(x, 'thump') for x in (0.2, 0.75, 1.22, 1.62, 1.95, 2.24, 2.48, 2.68, 2.86, 3.02) if x < self.dur - 0.05]
        if self.mode == 'bleed':
            return [(x, 'thump') for x in (0.6, 1.81, 3.02, 4.23) if x < self.dur]
        if self.mode == 'chest':
            return [(0.8 * self.dur, 'impact')]
        return [(0.1, 'thump')]


@reg('chest')
class ChestScene(Scene):
    # The rice chest alone in the courtyard. arg: close (the lid comes down and is locked) | wait (locked, the light swings from day to night)
    move = 'push'

    def setup(self):
        self.mode = (self.args[0] if self.args else '') or 'close'
        self.tc = min(0.9, 0.35 * self.dur)
        self.motes = Motes(self.rng, 50, (255, 236, 190), area=(80, 400, 1220, 1700), v=(-12, 12, -30, -6))
        self.crowd = [(90 + i * 160, 1160, 0.5, i * 1.1) for i in range(8)]

    def make_static(self):
        img = vgrad(CW, CH, (206, 140, 84), (120, 92, 70)).copy()
        d = ImageDraw.Draw(img)
        d.rectangle((0, 700, CW, 1160), fill=(124, 96, 76))
        for x in range(0, CW, 110):
            for y in range(720, 1160, 74):
                d.rectangle((x + (y // 74 % 2) * 50, y, x + 100 + (y // 74 % 2) * 50, y + 66), fill=(142, 112, 90))
        for i in range(17):
            d.pieslice((i * 80 - 20, 650, i * 80 + 60, 730), 180, 360, fill=(58, 54, 60))
        d.rectangle((0, 688, CW, 706), fill=(44, 40, 46))
        d.rectangle((0, 1160, CW, CH), fill=(168, 142, 106))
        return img

    def dyn(self, img, d, t, u):
        for (x, y, s, ph) in self.crowd:
            robed(d, x, y + 12, s, (54, 38, 42), 'samo', sway=3 * math.sin(t * 1.2 + ph))
        d.ellipse((CX - 420, 1350, CX + 420, 1440), fill=(112, 90, 66))
        lid = 1.0 - ease_in(clamp((t - self.tc + 0.35) / 0.35)) if self.mode == 'close' else 0.0
        sh = 5 * math.sin(t * 24) if self.mode == 'wait' and (t % 1.3) < 0.3 else 0
        rice_chest(d, CX + sh, 1400, 1.5, lid=lid, lock=lid <= 0)
        self.motes.draw(d, t)
        if self.mode == 'wait':
            k = 0.5 - 0.5 * math.cos(t * 2.2)
            img.paste(Image.blend(img, Image.new('RGB', img.size, (12, 16, 44)), 0.62 * k))

    def kick(self, t):
        return max(0.0, 1 - (t - self.tc) / 0.3) * 0.9 if self.mode == 'close' and t >= self.tc else 0.0

    def events(self):
        return [(self.tc, 'impact')] if self.mode == 'close' else [(x, 'thump') for x in (0.1, 1.4, 2.7) if x < self.dur]


@reg('screen')
class PaperScreen(Scene):
    # Night room with lit paper doors: a court lady's shadow bows before the king's shadow. arg: tag for the lady|tag for the king
    move = 'push'

    def setup(self):
        self.tags = (self.args + ['', ''])[:2]

    def make_static(self):
        img = vgrad(CW, CH, (30, 22, 24), (16, 12, 14)).copy()
        d = ImageDraw.Draw(img)
        d.rectangle((170, 560, 1126, 1420), fill=(238, 196, 124))
        paste_c(img, glow(560, (255, 232, 170), 170), CX, 980)
        return img

    def dyn(self, img, d, t, u):
        fl = 4 * math.sin(t * 11) * math.sin(t * 3)
        c = (58, 34, 26)
        top = robed(d, 860 + fl, 1410, 0.95, c, 'king')
        b = 0.12 + 0.6 * ease_out(clamp((u - 0.2) / 0.5))
        kneeling(d, 380 + fl, 1410, 1.15, c, b, 'lady')
        for x in range(170, 1127, 119):
            d.line([(x, 560), (x, 1420)], fill=(46, 28, 20), width=9)
        for y in range(560, 1421, 172):
            d.line([(170, y), (1126, y)], fill=(46, 28, 20), width=7)
        d.rectangle((150, 540, 1146, 1440), outline=(34, 20, 16), width=26)
        name_tag(img, 440, 1050, self.tags[0])
        name_tag(img, 860, top - 14, self.tags[1])

    def events(self):
        return [(0.1, 'thump')]


@reg('court')
class Court(Scene):
    # 1910 courtroom: three judges on a high bench, guards, a packed public gallery, the defendant standing in the middle.
    # arg: mode|tag. modes: stand | speak (he raises his arm) | sentence (the middle judge stands)
    move = 'push'

    def setup(self):
        r = self.rng
        self.mode = (self.args[0] if self.args else '') or 'stand'
        self.tag = self.args[1] if len(self.args) > 1 else ''
        if self.mode == 'sentence':
            self.move = 'crash'
        self.gal = [(40 + i * 172 + r.uniform(-18, 18), 2030, r.uniform(1.1, 1.25), r.uniform(0, 6), ['bare', 'cap', 'fedora', 'bare'][i % 4]) for i in range(8)]
        self.side = [(130 + i * 95, 1330 + i * 22, 0.74, r.uniform(0, 6)) for i in range(2)] + [(1166 - i * 95, 1330 + i * 22, 0.74, r.uniform(0, 6)) for i in range(2)]
        self.motes = Motes(r, 36, (250, 234, 200), area=(200, 450, 1100, 1500), v=(-6, 6, -10, 6))

    def make_static(self):
        img = vgrad(CW, CH, (150, 122, 92), (86, 66, 52)).copy()
        d = ImageDraw.Draw(img)
        for i in range(3):
            x = 250 + i * 310
            d.rounded_rectangle((x, 500, x + 180, 830), radius=80, fill=(60, 44, 36))
            d.rounded_rectangle((x + 14, 514, x + 166, 820), radius=70, fill=(232, 222, 190))
            d.line([(x + 90, 514), (x + 90, 820)], fill=(60, 44, 36), width=8)
            d.line([(x + 14, 670), (x + 166, 670)], fill=(60, 44, 36), width=8)
        d.rectangle((0, 1250, CW, CH), fill=(84, 62, 48))
        for x in range(0, CW, 120):
            d.line([(x, 1250), (x + (x - CX) * 0.7, CH)], fill=(72, 52, 40), width=4)
        soft_paste(img, [[(560, 520), (740, 520), (900, 1500), (420, 1500)]], (255, 240, 200), 70, 24)
        return img

    def dyn(self, img, d, t, u):
        for i, x in enumerate((CX - 230, CX, CX + 230)):
            rise = 90 * ease_out(clamp((u - 0.15) / 0.3)) if self.mode == 'sentence' and i == 1 else 0
            y = 1190 - rise + 3 * math.sin(t * 1.5 + i)
            d.polygon([(x - 54, y - 210), (x + 54, y - 210), (x + 92, y + 60), (x - 92, y + 60)], fill=(26, 22, 26))
            d.ellipse((x - 36, y - 280, x + 36, y - 206), fill=(26, 22, 26))
            d.rounded_rectangle((x - 34, y - 314, x + 34, y - 256), radius=12, fill=(26, 22, 26))
        d.rectangle((200, 1085, 1096, 1260), fill=(70, 42, 28))
        d.rectangle((180, 1065, 1116, 1092), fill=(96, 60, 40))
        for x in range(230, 1080, 170):
            d.rectangle((x, 1112, x + 130, 1240), outline=(50, 30, 20), width=5)
        for (x, y, s, ph) in self.side:
            figure(d, x, y, s, (36, 40, 36), 'soldier', t, ph)
        x, y, s = CX, 1440, 0.92
        person(d, x, y, s, (12, 10, 12), 'stand', 0, None, t)
        _, _, top = head_of(y, s)
        if self.mode == 'speak':
            a = math.radians(-58 + 10 * math.sin(t * 5))
            sx, sy = x + 44 * s, top + 44 * s
            d.line([(sx, sy), (sx + 190 * s * math.cos(a), sy + 190 * s * math.sin(a))], fill=(12, 10, 12), width=24)
        d.rectangle((CX - 210, 1330, CX - 160, 1450), fill=(60, 40, 28))
        d.rectangle((CX + 160, 1330, CX + 210, 1450), fill=(60, 40, 28))
        d.rectangle((CX - 230, 1310, CX + 230, 1340), fill=(84, 56, 38))
        for (gx, gy, gs, ph, k) in self.gal:
            figure(d, gx + 5 * math.sin(t * 1.4 + ph), gy, gs, (20, 16, 16), k, t, ph)
        name_tag(img, x, top - 78, self.tag)
        self.motes.draw(ImageDraw.Draw(img), t)

    def events(self):
        return [(0.2 * self.dur, 'impact')] if self.mode == 'sentence' else [(0.1, 'thump')]


@reg('visitors')
class Visitors(REG['prison']):
    # the prison cell; people hold out paper and brushes to the man writing. arg: tag
    def dyn(self, img, d, t, u):
        ink = (16, 14, 14)
        for i, (x0, x1, y, s) in enumerate([(-200, 235, 1500, 0.95), (CW + 200, 1060, 1500, 0.95), (CW + 420, 1190, 1560, 1.0)]):
            x = lerp(x0, x1, ease_out(clamp((u - i * 0.08) / 0.45)))
            figure(d, x, y, s, (26, 24, 24), ['cap', 'fedora', 'cap'][i], t, i, 'walk' if u < 0.4 else 'stand')
            if i < 2:
                sg = 1 if i == 0 else -1
                _, _, top = head_of(y, s)
                hx, hy = x + sg * 150, top + 100 + 6 * math.sin(t * 3 + i)
                d.line([(x + sg * 40, top + 46), (hx, hy)], fill=(26, 24, 24), width=22)
                a, b = sorted((hx - 10, hx + sg * 110))
                d.rectangle((a, hy - 70, b, hy + 70), fill=(238, 230, 208))
        x, y = 640, 1460
        d.ellipse((x - 110, y - 30, x + 110, y + 60), fill=ink)
        d.polygon([(x - 80, y), (x + 80, y), (x + 62, y - 230), (x - 62, y - 230)], fill=ink)
        d.ellipse((x - 44, y - 320, x + 44, y - 232), fill=ink)
        hx = x + 70 + 30 * math.sin(t * 3.2)
        d.line([(x + 50, y - 190), (hx, y - 30)], fill=ink, width=26)
        name_tag(img, x, y - 336, self.args[0] if self.args else '')
        self.motes.draw(ImageDraw.Draw(img), t)


def white_coat(d, cx, top, s, sway=0.0):
    w = (240, 238, 230)
    ln = (186, 180, 168)
    d.polygon([(cx - 90 * s, top), (cx + 90 * s, top), (cx + 190 * s + sway, top + 660 * s), (cx - 190 * s + sway, top + 660 * s)], fill=w)
    for sg in (1, -1):
        d.polygon([(cx + sg * 80 * s, top), (cx + sg * 350 * s, top + 70 * s), (cx + sg * 350 * s, top + 220 * s), (cx + sg * 100 * s, top + 190 * s)], fill=w)
        d.line([(cx + sg * 100 * s, top + 190 * s), (cx + sg * 350 * s, top + 220 * s)], fill=ln, width=5)
    d.line([(cx - 50 * s, top), (cx + 34 * s, top + 190 * s), (cx + 60 * s + sway, top + 655 * s)], fill=ln, width=6)
    d.line([(cx + 50 * s, top), (cx - 8 * s, top + 120 * s)], fill=ln, width=6)
    d.line([(cx + 30 * s, top + 185 * s), (cx + 10 * s + sway * .5, top + 400 * s)], fill=ln, width=13)
    d.line([(cx + 36 * s, top + 185 * s), (cx + 74 * s + sway * .5, top + 370 * s)], fill=ln, width=13)


@reg('robe')
class Robe(Scene):
    # The white coat a mother sewed for her son's execution. arg: sew (an old woman sews by lamplight, the coat hangs behind her) | give (guards hold it up in the cell)
    move = 'push'

    def setup(self):
        self.mode = (self.args[0] if self.args else '') or 'sew'
        self.tag = self.args[1] if len(self.args) > 1 else ''
        self.motes = Motes(self.rng, 34, (250, 220, 160), area=(150, 450, 1150, 1600), v=(-6, 6, -14, 4))

    def make_static(self):
        img = vgrad(CW, CH, (56, 42, 34), (30, 22, 20)).copy()
        d = ImageDraw.Draw(img)
        if self.mode == 'sew':
            d.rectangle((150, 470, 1146, 1440), fill=(88, 66, 48))
            for x in range(150, 1147, 166):
                d.line([(x, 470), (x, 1440)], fill=(58, 42, 32), width=8)
            d.rectangle((0, 1440, CW, CH), fill=(92, 70, 46))
            paste_c(img, glow(520, (255, 196, 110), 170), 900, 1130)
        else:
            for row in range(0, 22):
                y = 400 + row * 56
                off = 0 if row % 2 else 60
                for x in range(-120 + off, CW, 120):
                    d.rectangle((x + 3, y + 3, x + 117, y + 53), fill=(66 + (x * 7 + row * 13) % 14, 54, 46))
            d.rectangle((0, 1560, CW, CH), fill=(36, 30, 28))
            paste_c(img, glow(620, (255, 240, 206), 120), CX, 950)
        return img

    def dyn(self, img, d, t, u):
        sway = 10 * math.sin(t * 1.3)
        ink = (20, 15, 15)
        if self.mode == 'sew':
            d.line([(260, 600), (800, 600)], fill=(44, 30, 22), width=14)
            white_coat(d, 520, 600, 0.82, sway)
            x, y = 870, 1500
            kneeling(d, x, y, 1.25, ink, 0.16, 'none')
            d.ellipse((x - 46, y - 300, x - 2, y - 256), fill=ink)     # low bun
            k = 0.5 + 0.5 * math.sin(t * 4)
            hx, hy = x - 130 - 40 * k, y - 190 - 110 * k
            d.line([(x - 10, y - 230), (hx, hy)], fill=ink, width=26)
            d.line([(hx, hy), (640, 1080)], fill=(250, 246, 232), width=4)
            d.line([(hx - 4, hy - 4), (hx - 34, hy - 26)], fill=(255, 250, 220), width=6)
            d.rectangle((1030, 1330, 1046, 1500), fill=(52, 36, 26))
            fl = 5 * math.sin(t * 13)
            d.polygon([(1038, 1262 + fl), (1058, 1320), (1018, 1320)], fill=(255, 214, 120))
            name_tag(img, x + 20, y - 350, self.tag)
        else:
            for x, ph in ((250, 0.4), (1046, 1.6)):
                figure(d, x, 1560, 1.15, (30, 34, 32), 'soldier', t, ph)
            white_coat(d, CX, 720 + 40 * (1 - ease_out(clamp(t / 0.6))), 0.95, sway)
        self.motes.draw(ImageDraw.Draw(img), t)

    def events(self):
        return [(0.1, 'flash')]


@reg('banquet')
class Banquet(Scene):
    # An evening dinner party: officials behind a long table raise their glasses under hanging lamps.
    move = 'pan_l'

    def setup(self):
        r = self.rng
        self.men = [(150 + i * 142, 1290, 0.9, r.uniform(0, 6)) for i in range(8)]
        self.front = [(120 + i * 260, 1930, 1.2, r.uniform(0, 6)) for i in range(5)]

    def make_static(self):
        img = vgrad(CW, CH, (112, 46, 34), (62, 28, 24)).copy()
        d = ImageDraw.Draw(img)
        for x in range(0, CW, 162):
            d.rectangle((x + 12, 480, x + 150, 1050), outline=(140, 72, 46), width=6)
        for x in (330, 650, 970):
            paste_c(img, glow(330, (255, 206, 120), 190), x, 640)
            d.line([(x, 300), (x, 590)], fill=(40, 22, 18), width=6)
            d.ellipse((x - 46, 590, x + 46, 690), fill=(255, 232, 172))
        return img

    def dyn(self, img, d, t, u):
        ink = (26, 18, 20)
        for i, (x, y, s, ph) in enumerate(self.men):
            person(d, x + 5 * math.sin(t * 2 + ph), y, s, ink, 'stand', ph, 'cap' if i % 3 == 0 else None, t)
            _, _, top = head_of(y, s)
            k = 0.5 + 0.5 * math.sin(t * 3.4 + ph * 0.4)
            hx, hy = x + 78, top - 20 - 60 * k
            d.line([(x + 42, top + 44), (hx, hy)], fill=ink, width=20)
            d.polygon([(hx - 15, hy - 46), (hx + 15, hy - 46), (hx + 8, hy), (hx - 8, hy)], fill=(250, 214, 130))
        d.rectangle((40, 1200, CW - 40, 1300), fill=(236, 226, 206))
        d.rectangle((40, 1300, CW - 40, 1440), fill=(206, 192, 170))
        for i in range(9):
            x = 110 + i * 132
            d.ellipse((x - 44, 1208, x + 44, 1236), fill=(250, 248, 240), outline=(170, 150, 130), width=3)
            if i % 2:
                d.rounded_rectangle((x + 52, 1120, x + 80, 1222), radius=8, fill=(40, 70, 44))
        for (x, y, s, ph) in self.front:
            person(d, x + 6 * math.sin(t * 1.7 + ph), y, s, (14, 10, 12), 'stand', ph, None, t)

    def events(self):
        return [(0.3, 'clack'), (0.9, 'clack'), (1.5, 'clack')]


@reg('manuscript')
class Manuscript(Scene):
    # An unfinished handwritten book: columns of brush strokes appear from the right, then stop; the rest stays blank. arg: title (Chinese characters)
    move = 'push'

    def make_static(self):
        img = vgrad(CW, CH, (40, 30, 24), (24, 18, 16)).copy()
        paste_c(img, glow(640, (255, 206, 130), 130), CX, 900)
        img.paste(noise_tex(900, 820, (232, 220, 188), 10, 2, 51), (CX - 450, 560))
        d = ImageDraw.Draw(img)
        d.line([(CX, 560), (CX, 1380)], fill=(150, 132, 104), width=6)
        for i in range(1, 12):
            x = CX + 450 - i * 75
            d.line([(x, 590), (x, 1350)], fill=(196, 150, 130), width=2)
        y = 640
        for ch in (self.args[0] if self.args else ''):
            d.text((CX + 412, y), ch, font=font('serif', 60), fill=(26, 20, 18), anchor='mt')
            y += 84
        return img

    def dyn(self, img, d, t, u):
        k = clamp(u / 0.7) * 5.4          # columns written so far, out of 11
        for c in range(6):
            part = clamp(k - c)
            x = CX + 450 - (c + 1.5) * 75
            rr = np.random.default_rng(self.seed + c)
            for j in range(int(part * 17)):
                yy = 622 + j * 42
                for _ in range(4):
                    x0, y0 = x + rr.uniform(-18, 10), yy + rr.uniform(-14, 10)
                    if rr.random() < 0.5:
                        d.line([(x0, y0), (x0 + rr.uniform(8, 20), y0 + rr.uniform(-3, 3))], fill=(36, 30, 28), width=5)
                    else:
                        d.line([(x0 + 6, y0 - 4), (x0 + rr.uniform(0, 10), y0 + rr.uniform(10, 20))], fill=(36, 30, 28), width=5)
        c = min(5, int(k))
        bx, by = CX + 450 - (c + 1.5) * 75, 622 + clamp(k - c) * 17 * 42
        if u > 0.7:
            g = ease_in(clamp((u - 0.72) / 0.28))
            bx, by = bx - 330 * g, by + 260 * g
        d.line([(bx, by), (bx + 150, by - 330)], fill=(120, 84, 50), width=22)
        d.polygon([(bx - 6, by + 8), (bx + 4, by - 44), (bx + 34, by - 36)], fill=(16, 12, 12))
