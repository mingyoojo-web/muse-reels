import math
import re
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

W, H, FPS = 1080, 1920, 30
CW, CH = 1296, 2304
CX, CY = CW // 2, CH // 2

FONT_FILES = {
    'black': ('/usr/share/fonts/opentype/noto/NotoSansCJK-Black.ttc', 1),
    'bold': ('/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc', 1),
    'medium': ('/usr/share/fonts/opentype/noto/NotoSansCJK-Medium.ttc', 1),
    'sblack': ('/usr/share/fonts/opentype/noto/NotoSerifCJK-Black.ttc', 1),
    'sbold': ('/usr/share/fonts/opentype/noto/NotoSerifCJK-Bold.ttc', 1),
    'serif': ('/usr/share/fonts/opentype/noto/NotoSerifCJK-Regular.ttc', 1),
    'mono': ('/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc', 6),
}

_fonts = {}


def font(name, size):
    key = (name, int(size))
    if key not in _fonts:
        path, idx = FONT_FILES[name]
        _fonts[key] = ImageFont.truetype(path, int(size), index=idx)
    return _fonts[key]


def clamp(x, a=0.0, b=1.0):
    return a if x < a else b if x > b else x


def lerp(a, b, u):
    return a + (b - a) * u


def lerp2(p, q, u):
    return (lerp(p[0], q[0], u), lerp(p[1], q[1], u))


def smooth(u):
    u = clamp(u)
    return u * u * (3 - 2 * u)


def ease_out(u):
    u = clamp(u)
    return 1 - (1 - u) ** 3


def ease_in(u):
    u = clamp(u)
    return u ** 3


def ease_out_back(u, s=1.7):
    u = clamp(u) - 1
    return u * u * ((s + 1) * u + s) + 1


def seg(u, a, b):
    if b <= a:
        return 1.0 if u >= b else 0.0
    return clamp((u - a) / (b - a))


def mix(c1, c2, u):
    return tuple(int(lerp(a, b, u)) for a, b in zip(c1, c2))


_cache = {}


def cached(key, fn):
    v = _cache.get(key)
    if v is None:
        v = fn()
        _cache[key] = v
    return v


def vgrad(w, h, top, bot):
    def mk():
        t = np.linspace(0, 1, h, dtype=np.float32)[:, None, None]
        a = np.array(top, np.float32)[None, None, :] * (1 - t) + np.array(bot, np.float32)[None, None, :] * t
        a = np.repeat(a, w, axis=1)
        return Image.fromarray(a.astype(np.uint8), 'RGB')
    return cached(('vg', w, h, tuple(top), tuple(bot)), mk)


def noise_tex(w, h, base, amp, blur, seed):
    def mk():
        rng = np.random.default_rng(seed)
        n = rng.normal(0, 1, (h // 6 + 2, w // 6 + 2)).astype(np.float32)
        im = Image.fromarray(np.clip(128 + n * 40, 0, 255).astype(np.uint8), 'L').resize((w, h), Image.Resampling.BICUBIC)
        if blur:
            im = im.filter(ImageFilter.GaussianBlur(blur))
        f = (np.asarray(im, np.float32) - 128) / 40.0
        f = f + rng.normal(0, 0.35, (h, w)).astype(np.float32)
        a = np.array(base, np.float32)[None, None, :] + (f * amp)[:, :, None]
        return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8), 'RGB')
    return cached(('nt', w, h, tuple(base), amp, blur, seed), mk)


def glow(r, color, alpha=255, power=2.0):
    r = max(4, int(r))
    alpha = int(clamp(alpha, 0, 255))

    def mk():
        y, x = np.mgrid[-r:r, -r:r].astype(np.float32)
        dd = np.sqrt(x * x + y * y) / r
        a = np.clip(1 - dd, 0, 1) ** power * alpha
        arr = np.zeros((2 * r, 2 * r, 4), np.uint8)
        arr[..., 0], arr[..., 1], arr[..., 2] = color
        arr[..., 3] = a.astype(np.uint8)
        return Image.fromarray(arr, 'RGBA')
    return cached(('glow', r, tuple(color), alpha, power), mk)


def puff(r, color=(60, 55, 50), alpha=150):
    r = max(8, int(r))
    alpha = int(clamp(alpha, 0, 255))

    def mk():
        rng = np.random.default_rng(r + alpha)
        y, x = np.mgrid[-r:r, -r:r].astype(np.float32)
        dd = np.sqrt(x * x + y * y) / r
        n = rng.normal(0, 1, (2 * r // 10 + 2, 2 * r // 10 + 2))
        nim = Image.fromarray(np.clip(128 + n * 50, 0, 255).astype(np.uint8), 'L').resize((2 * r, 2 * r), Image.Resampling.BICUBIC)
        nn = np.asarray(nim, np.float32) / 255.0
        a = np.clip(1 - dd, 0, 1) ** 1.5 * (0.55 + 0.7 * nn) * alpha
        arr = np.zeros((2 * r, 2 * r, 4), np.uint8)
        arr[..., 0], arr[..., 1], arr[..., 2] = color
        arr[..., 3] = np.clip(a, 0, 255).astype(np.uint8)
        return Image.fromarray(arr, 'RGBA')
    return cached(('puff', r, tuple(color), alpha), mk)


def fog_sprite(w, h, alpha=70, color=(200, 205, 215)):
    def mk():
        y, x = np.mgrid[0:h, 0:w].astype(np.float32)
        nx = (x - w / 2) / (w / 2)
        ny = (y - h / 2) / (h / 2)
        a = np.clip(1 - (nx * nx + ny * ny), 0, 1) ** 1.6 * alpha
        arr = np.zeros((h, w, 4), np.uint8)
        arr[..., 0], arr[..., 1], arr[..., 2] = color
        arr[..., 3] = a.astype(np.uint8)
        return Image.fromarray(arr, 'RGBA')
    return cached(('fog', w, h, alpha, tuple(color)), mk)


def paste_c(img, spr, cx, cy):
    img.paste(spr, (int(cx - spr.width / 2), int(cy - spr.height / 2)), spr)


def soft_paste(img, polys, color, alpha=255, blur=3):
    q = 4
    m = Image.new('L', (CW // q, CH // q), 0)
    md = ImageDraw.Draw(m)
    for p in polys:
        md.polygon([(x / q, y / q) for x, y in p], fill=int(alpha))
    if blur:
        m = m.filter(ImageFilter.GaussianBlur(blur))
    m = m.resize((CW, CH), Image.Resampling.BILINEAR)
    img.paste(tuple(color), (0, 0, CW, CH), m)


def cone(o, ang, half, L):
    a0 = math.radians(ang - half)
    a1 = math.radians(ang + half)
    return [o, (o[0] + math.cos(a0) * L, o[1] + math.sin(a0) * L), (o[0] + math.cos(a1) * L, o[1] + math.sin(a1) * L)]


def rays(o, angles, half, L, rot=0.0):
    return [cone(o, a + rot, half, L) for a in angles]


# ---------------- camera ----------------
WHIP_FRAMES = 5


def cam_params(move, u, tg, seed, k_frame, kick=0.0, amp=3.5):
    e = smooth(u)
    z, cx, cy, rot = 1.10, CX, CY, 0.0
    if move == 'push':
        z = lerp(1.05, 1.22, e)
    elif move == 'pull':
        z = lerp(1.24, 1.06, e)
    elif move == 'crash':
        z = lerp(1.02, 1.34, ease_in(u) * 0.55 + e * 0.45)
    elif move == 'pan_l':
        z = 1.15
        cx = CX + lerp(80, -80, e)
    elif move == 'pan_r':
        z = 1.15
        cx = CX + lerp(-80, 80, e)
    elif move == 'tilt_up':
        z = 1.13
        cy = CY + lerp(120, -120, e)
    elif move == 'tilt_down':
        z = 1.13
        cy = CY + lerp(-120, 120, e)
    elif move == 'drift':
        z = lerp(1.11, 1.2, e)
        rot = lerp(-1.4, 1.4, e)
    elif move == 'still':
        z = lerp(1.08, 1.13, e)
    ph = seed * 1.7
    sx = amp * (math.sin(tg * 2.3 + ph) + 0.5 * math.sin(tg * 5.1 + ph * 2))
    sy = amp * (math.sin(tg * 1.9 + ph * 3) + 0.5 * math.sin(tg * 4.3 + ph))
    if kick:
        sx += kick * math.sin(tg * 61 + ph)
        sy += kick * math.cos(tg * 53 + ph)
    # whip-in at start of cut
    if k_frame < WHIP_FRAMES:
        w = (1 - k_frame / WHIP_FRAMES) ** 2
        sx += (1 if seed % 2 else -1) * 150 * w
        z *= 1 + 0.05 * w
    return z, cx + sx, cy + sy, rot + 0.15 * math.sin(tg * 1.3 + ph)


def camera(img, z, cx, cy, rot_deg):
    r = math.radians(rot_deg)
    a = math.cos(r) / z
    b = math.sin(r) / z
    A, B = a, b
    C = cx - a * W / 2 - b * H / 2
    D, E = -b, a
    F = cy + b * W / 2 - a * H / 2
    return img.transform((W, H), Image.Transform.AFFINE, (A, B, C, D, E, F), resample=Image.Resampling.BILINEAR)


# ---------------- film look ----------------
class Post:
    def __init__(self, seed=1):
        yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
        nx = (xx - W / 2) / (W / 2)
        ny = (yy - H / 2) / (H / 2)
        r = np.sqrt(nx * nx * 0.85 + ny * ny * 0.6)
        vig = 1.0 - 0.6 * np.clip(r - 0.42, 0, None) ** 1.3
        band = 1.0 - 0.32 * np.exp(-((yy - 1350) / 230.0) ** 2)
        top = 1.0 - 0.22 * np.exp(-((yy - 300) / 110.0) ** 2)
        self.mask = np.clip(vig * band * top, 0.32, 1.0).astype(np.float32)
        rng = np.random.default_rng(seed)
        self.grain = [np.repeat(np.repeat(rng.normal(0, 6.0, (H // 2, W // 2)).astype(np.int16), 2, 0), 2, 1) for _ in range(6)]
        self.rng = rng

    def apply(self, img, fi, flash=0.0):
        flick = 1.0 + 0.022 * math.sin(fi * 1.7) + self.rng.uniform(-0.016, 0.016) + flash
        m = (self.mask * (flick * 128.0)).astype(np.uint16)
        a = np.asarray(img).astype(np.uint16)
        a *= m[:, :, None]
        a >>= 7
        b = a.astype(np.int16)
        b += self.grain[fi % 6][:, :, None]
        if self.rng.random() < 0.10:
            x = int(self.rng.integers(40, W - 40))
            b[:, x:x + 2] += 26
        if self.rng.random() < 0.3:
            for _ in range(3):
                x = int(self.rng.integers(0, W - 4))
                y = int(self.rng.integers(0, H - 4))
                b[y:y + 3, x:x + 3] = 230 if self.rng.random() < 0.5 else 20
        np.clip(b, 0, 255, out=b)
        return b.astype(np.uint8)


# ---------------- captions ----------------
YELLOW = (255, 214, 64)
WHITE = (255, 250, 240)


def plain(text):
    return text.replace('[', '').replace(']', '')


def count_chars(text):
    return len(re.sub(r"[\s\.,·‘’'\"!?~\-—:;()]", '', plain(text)))


def spoken_weight(word):
    # rough spoken length of a caption word, used to time word pop-ins against the narration
    w = re.sub(r"[^\w]", '', word)
    digits = sum(ch.isdigit() for ch in w)
    if digits:
        return 4.5 * digits
    return max(2, len(w)) + 1.5


def tokens(text):
    out = []
    hl = False
    cur = ''
    curhl = False
    for ch in text:
        if ch == '[':
            hl = True
            continue
        if ch == ']':
            hl = False
            continue
        if ch == ' ':
            if cur:
                out.append((cur, curhl))
            cur = ''
            curhl = False
            continue
        cur += ch
        curhl = curhl or hl
    if cur:
        out.append((cur, curhl))
    return out


class Captions:
    def __init__(self, label):
        self.sprites = {}
        self.label = self._label(label)

    def _label(self, text):
        f = font('bold', 34)
        w = int(f.getlength(text)) + 52
        h = 64
        im = Image.new('RGBA', (w, h), (0, 0, 0, 0))
        d = ImageDraw.Draw(im)
        d.rounded_rectangle((0, 0, w - 1, h - 1), radius=32, fill=(12, 10, 8, 160))
        d.text((26, 9), text, font=f, fill=(240, 228, 200, 255))
        return im

    def word(self, text, size, color, stroke):
        key = (text, size, color, stroke)
        im = self.sprites.get(key)
        if im is None:
            f = font('black', size)
            asc, desc = f.getmetrics()
            w = int(f.getlength(text)) + 2 * stroke + 6
            h = asc + desc + 2 * stroke + 6
            im = Image.new('RGBA', (w, h), (0, 0, 0, 0))
            d = ImageDraw.Draw(im)
            d.text((stroke + 3, stroke + 3), text, font=f, fill=color + (255,), stroke_width=stroke, stroke_fill=(12, 9, 7, 255))
            self.sprites[key] = im
        return im

    def _greedy(self, toks, f, maxw):
        sp = f.getlength(' ')
        lines = []
        line = []
        lw = 0.0
        for (w, hl) in toks:
            ww = f.getlength(w)
            if line and lw + sp + ww > maxw:
                lines.append((line, lw))
                line = []
                lw = 0.0
            if line:
                lw += sp
            line.append((w, hl, lw, ww))
            lw += ww
        if line:
            lines.append((line, lw))
        return lines

    def layout(self, toks, size, maxw):
        f = font('black', size)
        lines = self._greedy(toks, f, maxw)
        n = len(lines)
        if n > 1:
            w = sum(lw for _, lw in lines) / n
            while w < maxw:
                l2 = self._greedy(toks, f, w)
                if len(l2) <= n:
                    lines = l2
                    break
                w += 16
        return lines, f

    def draw_label(self, frame):
        frame.paste(self.label, ((W - self.label.width) // 2, 262), self.label)

    def plan(self, text, big, nchars):
        # pick the largest size that fits; long lines (English) are split into pages of 2-3 lines
        key = (text, big, nchars)
        got = self._plans.get(key) if hasattr(self, '_plans') else None
        if got:
            return got
        if not hasattr(self, '_plans'):
            self._plans = {}
        toks = tokens(text)
        if big:
            sizes, stroke, maxw, maxl = (98, 90, 82, 74), 9, 960, 4
        else:
            sizes = (64, 58, 54) if nchars <= 27 else (58, 54, 50)
            stroke, maxw, maxl = 7, 950, 3
        cands = [(s,) + self.layout(toks, s, maxw) for s in sizes]
        pick = next((c for c in cands if len(c[1]) <= 2), None) or next((c for c in cands if len(c[1]) <= maxl), None) or cands[-1]
        size, lines, f = pick
        if len(lines) <= maxl:
            pages = [lines]
        else:
            pages = [lines[i:i + 2] for i in range(0, len(lines), 2)]
            if len(pages) > 1 and len(pages[-1]) == 1:
                pages[-2] = pages[-2] + pages[-1]
                pages.pop()
        firsts, idx = [], 0
        for pg in pages:
            firsts.append(idx)
            idx += sum(len(line) for line, _ in pg)
        got = (size, stroke, f, pages, firsts)
        self._plans[key] = got
        return got

    def draw(self, frame, text, tl, big, nchars, times=None):
        size, stroke, f, pages, firsts = self.plan(text, big, nchars)
        step, start = (0.06, -0.2) if big else (0.07, 0.0)

        def ta_of(i):
            return times[i] if times and i < len(times) else start + i * step
        pi = 0
        for p in range(1, len(pages)):
            if tl >= ta_of(firsts[p]) - 0.05:
                pi = p
        lines = pages[pi]
        asc, desc = f.getmetrics()
        lh = int((asc + desc) * 1.1)
        bh = lh * len(lines)
        if big:
            top = 800 - bh // 2
        else:
            top = min(1350 - bh // 2, 1462 - bh)
        idx = firsts[pi]
        for li, (line, lw) in enumerate(lines):
            x0 = (W - lw) / 2
            y = top + li * lh
            for (w, hl, off, ww) in line:
                ta = ta_of(idx)
                idx += 1
                k = (tl - ta) / 0.16
                if k <= 0:
                    continue
                spr = self.word(w, size, YELLOW if hl else WHITE, stroke)
                if k < 1:
                    s = 0.55 + 0.45 * ease_out_back(k)
                    sp2 = spr.resize((max(1, int(spr.width * s)), max(1, int(spr.height * s))), Image.Resampling.BILINEAR)
                else:
                    sp2 = spr
                cx = x0 + off + ww / 2
                cy = y + spr.height / 2 - stroke - 3
                frame.paste(sp2, (int(cx - sp2.width / 2), int(cy - sp2.height / 2)), sp2)
