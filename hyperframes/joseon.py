"""Joseon court drawing set (flat colour SVG) for the HyperFrames reels.
Every function returns an SVG fragment string. Figures stand on (150, 600) in a 300x600 box."""

SKIN, SKIN_D, INK = '#e7c09a', '#c99a72', '#1c1410'

ROBES = dict(
    king=('#a3141c', '#7a0d14'), prince=('#22346e', '#17244e'), teen=('#22346e', '#17244e'),
    red=('#8e1b1b', '#6a1212'), blue=('#1f3f7a', '#15305e'), green=('#2e5b3a', '#204229'),
    white=('#ece6d8', '#c9c1b0'), lady=('#3f7a4c', '#2c5a37'),
    uncle=('#4a2f66', '#2f1c45'), servant=('#3a3a42', '#24242a'),
)


def _hat(kind):
    if kind == 'ikseon':
        return ('<ellipse cx="150" cy="86" rx="47" ry="34" fill="#111"/>'
                '<rect x="98" y="40" width="22" height="42" rx="9" fill="#111" transform="rotate(-16 109 61)"/>'
                '<rect x="180" y="40" width="22" height="42" rx="9" fill="#111" transform="rotate(16 191 61)"/>')
    if kind == 'samo':
        return ('<ellipse cx="150" cy="86" rx="45" ry="32" fill="#111"/>'
                '<ellipse cx="84" cy="98" rx="34" ry="9" fill="#111"/><ellipse cx="216" cy="98" rx="34" ry="9" fill="#111"/>')
    if kind == 'gat':
        return ('<rect x="118" y="34" width="64" height="58" rx="10" fill="#111" opacity=".9"/>'
                '<ellipse cx="150" cy="92" rx="86" ry="11" fill="#111" opacity=".85"/>')
    if kind == 'child':
        return '<ellipse cx="150" cy="92" rx="44" ry="26" fill="#111"/>'
    if kind == 'lady':
        return ('<path d="M104 112 Q100 60 150 52 Q200 60 196 112 Q176 86 150 86 Q124 86 104 112 Z" fill="#141010"/>'
                '<ellipse cx="150" cy="44" rx="84" ry="30" fill="#141010"/><ellipse cx="150" cy="40" rx="60" ry="16" fill="#2a2020"/>'
                '<rect x="60" y="40" width="180" height="8" rx="4" fill="#c9a227"/>')
    return ''


def _face(beard=False, look=0, cx=150, cy=124, r=40, mood='calm'):
    ex = 13 + look * 4
    brow = {'calm': 0, 'angry': 6, 'sad': -5}[mood]
    s = (f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="{SKIN}"/>'
         f'<circle cx="{cx - ex + look * 6}" cy="{cy - 2}" r="3.6" fill="{INK}"/><circle cx="{cx + ex + look * 6}" cy="{cy - 2}" r="3.6" fill="{INK}"/>'
         f'<path d="M{cx - ex - 8 + look * 6} {cy - 13 - brow / 2} L{cx - ex + 6 + look * 6} {cy - 13 + brow / 2}" stroke="{INK}" stroke-width="3" stroke-linecap="round"/>'
         f'<path d="M{cx + ex - 6 + look * 6} {cy - 13 + brow / 2} L{cx + ex + 8 + look * 6} {cy - 13 - brow / 2}" stroke="{INK}" stroke-width="3" stroke-linecap="round"/>')
    if mood == 'angry':
        s += f'<path d="M{cx - 9 + look * 6} {cy + 18} Q{cx + look * 6} {cy + 12} {cx + 9 + look * 6} {cy + 18}" stroke="{INK}" stroke-width="3" fill="none"/>'
    elif mood == 'sad':
        s += f'<path d="M{cx - 8 + look * 6} {cy + 19} Q{cx + look * 6} {cy + 14} {cx + 8 + look * 6} {cy + 19}" stroke="{INK}" stroke-width="2.5" fill="none"/>'
    else:
        s += f'<path d="M{cx - 7 + look * 6} {cy + 16} L{cx + 7 + look * 6} {cy + 16}" stroke="{INK}" stroke-width="2.5"/>'
    if beard:
        s += (f'<path d="M{cx - 22} {cy + 20} Q{cx} {cy + 74} {cx + 22} {cy + 20} Q{cx} {cy + 34} {cx - 22} {cy + 20} Z" fill="#141010"/>'
              f'<path d="M{cx - 16} {cy + 12} Q{cx} {cy + 6} {cx + 16} {cy + 12}" stroke="#141010" stroke-width="5" fill="none"/>')
    return s


def figure(role='red', pose='stand', hat='samo', beard=False, look=0, mood='calm', hol=False, baby=False, uid='f'):
    main, dark = ROBES[role]
    parts = []
    if pose == 'kneel':
        robe = f'<path d="M95 330 L205 330 Q275 460 285 600 L15 600 Q25 460 95 330 Z" fill="{main}"/>'
        sleeves = (f'<path d="M98 336 L50 470 L92 500 L130 400 Z" fill="{dark}"/>'
                   f'<path d="M202 336 L250 470 L208 500 L170 400 Z" fill="{dark}"/>')
        head_dy = 210
    else:
        robe = f'<path d="M98 172 L202 172 L246 592 L54 592 Z" fill="{main}"/>'
        if role == 'lady':
            robe = '<path d="M78 300 L222 300 L266 592 L34 592 Z" fill="#7a1f3a"/>' + f'<path d="M100 172 L200 172 L210 318 L90 318 Z" fill="{main}"/>'
        sleeves = (f'<path d="M100 180 L58 300 L52 420 L104 424 L118 300 Z" fill="{dark}"/>'
                   f'<path d="M200 180 L242 300 L248 420 L196 424 L182 300 Z" fill="{dark}"/>')
        head_dy = 0
    parts.append('<ellipse cx="118" cy="596" rx="26" ry="7" fill="#111"/><ellipse cx="182" cy="596" rx="26" ry="7" fill="#111"/>')
    parts.append(robe)
    upper = []
    if pose != 'kneel':
        upper.append(f'<path d="M126 172 L150 222 L174 172 Z" fill="#f2ede2"/>')
        belt = '#2f5a45' if role == 'king' else '#1a1a1a'
        upper.append(f'<rect x="80" y="300" width="140" height="14" rx="5" fill="{belt}"/>')
        if role in ('king', 'prince', 'teen'):
            upper.append('<circle cx="150" cy="252" r="26" fill="#d4a12a"/><circle cx="150" cy="252" r="17" fill="none" stroke="#7a5a10" stroke-width="3"/>'
                         '<circle cx="104" cy="200" r="14" fill="#d4a12a"/><circle cx="196" cy="200" r="14" fill="#d4a12a"/>')
        elif role in ('red', 'blue', 'green'):
            upper.append('<rect x="122" y="222" width="56" height="52" fill="#e9d9a6"/><path d="M132 260 Q150 232 168 260" stroke="#8a6a2a" stroke-width="3" fill="none"/>')
    upper.append(sleeves)
    if hol and pose != 'kneel':
        upper.append('<rect x="138" y="215" width="24" height="120" rx="6" fill="#efe6cf" transform="rotate(-8 150 270)"/>')
    if baby:
        upper.append('<ellipse cx="150" cy="300" rx="62" ry="42" fill="#f3ecdc"/><circle cx="125" cy="288" r="22" fill="#f0cfae"/>'
                     '<circle cx="119" cy="286" r="2.4" fill="#2a1a10"/><circle cx="130" cy="286" r="2.4" fill="#2a1a10"/>')
    head = _hat(hat) + _face(beard, look, mood=mood)
    if hat in ('ikseon', 'samo', 'child', 'gat', 'lady'):
        head = _face(beard, look, mood=mood) + _hat(hat)
    if pose == 'bow':
        # lower robe stays, upper body (robe top, sleeves, head) bends forward from the hips
        parts[-1] = f'<path d="M84 320 L216 320 L246 592 L54 592 Z" fill="{"#7a1f3a" if role == "lady" else main}"/>'
        top = f'<path d="M98 172 L202 172 L218 330 L82 330 Z" fill="{main}"/>'
        sgn = 1 if look >= 0 else -1
        parts.append(f'<g transform="rotate({30 * sgn} 150 330)">' + top + ''.join(upper) + head + '</g>')
    elif pose == 'kneel':
        parts.append(f'<g transform="translate(0 {head_dy})">{head}</g>' + sleeves)
    else:
        parts.append(''.join(upper) + head)
    if pose == 'point':
        parts.append(f'<g id="{uid}-arm"><path d="M196 196 L300 236 L300 262 L192 236 Z" fill="{dark}"/><circle cx="302" cy="249" r="12" fill="{SKIN}"/></g>')
    if pose == 'shout':
        parts.append(f'<g id="{uid}-arm"><path d="M196 196 L262 92 L286 104 L214 214 Z" fill="{dark}"/><circle cx="276" cy="90" r="13" fill="{SKIN}"/></g>')
    return ''.join(parts)


def fig_svg(cls, uid, **kw):
    return f'<svg viewBox="-40 0 380 610" class="{cls}" id="{uid}">{figure(uid=uid, **kw)}</svg>'


def irworobongdo(w=1080, h=900):
    """The sun, moon and five peaks screen behind a Joseon throne."""
    return f'''<svg viewBox="0 0 1080 900" width="{w}" height="{h}" preserveAspectRatio="xMidYMid slice">
 <rect width="1080" height="900" fill="#20304f"/>
 <circle cx="250" cy="200" r="70" fill="#c8302a"/><circle cx="830" cy="200" r="70" fill="#efe9da"/>
 <path d="M0 760 L120 420 L240 760 Z" fill="#2f6b4f"/><path d="M170 760 L330 330 L490 760 Z" fill="#3b7d5c"/>
 <path d="M380 760 L540 250 L700 760 Z" fill="#2f6b4f"/><path d="M590 760 L750 330 L910 760 Z" fill="#3b7d5c"/>
 <path d="M840 760 L960 420 L1080 760 Z" fill="#2f6b4f"/>
 <g stroke="#e9e3d2" stroke-width="5" fill="none" opacity=".75">
  <path d="M0 800 Q60 770 120 800 T240 800 T360 800 T480 800 T600 800 T720 800 T840 800 T960 800 T1080 800"/>
  <path d="M0 840 Q60 810 120 840 T240 840 T360 840 T480 840 T600 840 T720 840 T840 840 T960 840 T1080 840"/></g>
 <rect x="40" y="420" width="22" height="380" fill="#8c3a22"/><rect x="1018" y="420" width="22" height="380" fill="#8c3a22"/>
 <circle cx="51" cy="420" r="60" fill="#2c6a3c"/><circle cx="1029" cy="420" r="60" fill="#2c6a3c"/>
 <rect x="0" y="0" width="1080" height="900" fill="none" stroke="#b08a3a" stroke-width="18"/>
</svg>'''


def hall(day=True, w=1080):
    roof = '#2c3340'
    sky = 'none'
    cols = ''.join(f'<rect x="{x}" y="430" width="26" height="250" fill="#a5281e"/>' for x in (210, 370, 530, 690, 850))
    band = ''.join(f'<rect x="{x}" y="396" width="40" height="34" fill="{c}"/>' for x, c in
                   zip(range(170, 920, 40), ['#2f7a6a', '#c33b2f', '#2f7a6a', '#e7e0c8', '#2f7a6a', '#c33b2f'] * 4))
    return f'''<svg viewBox="0 0 1080 900" width="{w}" preserveAspectRatio="xMidYMid meet">
 <path d="M70 680 L1010 680 L1060 760 L20 760 Z" fill="#b9b2a3"/><rect x="20" y="760" width="1040" height="40" fill="#9b9384"/>
 <rect x="440" y="680" width="200" height="120" fill="#a9a293"/>
 {cols}
 <rect x="170" y="380" width="740" height="52" fill="#2f7a6a"/>{band}
 <path d="M40 400 Q140 330 300 300 L780 300 Q940 330 1040 400 Q980 372 900 370 L180 370 Q100 372 40 400 Z" fill="{roof}"/>
 <path d="M150 300 Q540 170 930 300 Z" fill="#3a4252"/>
 <rect x="300" y="226" width="480" height="16" rx="6" fill="#1f242e"/>
 <rect x="470" y="440" width="140" height="56" fill="#1f3a6e" stroke="#d4a12a" stroke-width="4"/>
</svg>'''


def crowd(n=11, y=380, scale=1.0, cls='', lantern=True, white=True):
    out = []
    for k in range(n):
        x = 50 + k * (980 / max(1, n - 1))
        h = 1.0 - 0.08 * (k % 3)
        body = '#ece6d8' if white else '#2a1606'
        hat = '<ellipse cx="0" cy="-176" rx="44" ry="6" fill="#111" opacity=".85"/><rect x="-17" y="-206" width="34" height="30" rx="6" fill="#111" opacity=".85"/>' if k % 2 else ''
        arm = f'<path d="M14 -120 L40 -200 L54 -194 L30 -112 Z" fill="{body}"/>' if k % 3 == 0 else ''
        lan = ('<line x1="47" y1="-196" x2="47" y2="-236" stroke="#3a2a1a" stroke-width="3"/>'
               '<ellipse cx="47" cy="-252" rx="18" ry="22" fill="#ff8a3a"/><ellipse cx="47" cy="-252" rx="9" ry="12" fill="#ffe3a0"/>') if (lantern and k % 3 == 0) else ''
        out.append(f'<g transform="translate({x:.0f} {y}) scale({scale * h:.2f})">'
                   f'<path d="M-34 -128 L34 -128 L50 0 L-50 0 Z" fill="{body}"/><circle cx="0" cy="-150" r="24" fill="{SKIN}"/>{hat}{arm}{lan}</g>')
    return f'<svg viewBox="0 0 1080 400" class="{cls}" width="1080" height="400">' + ''.join(out) + '</svg>'


def paper_door(w=420, h=560, lit=True):
    grid = ''.join(f'<line x1="{x}" y1="0" x2="{x}" y2="{h}" stroke="#5a4028" stroke-width="5"/>' for x in range(0, w + 1, w // 4))
    grid += ''.join(f'<line x1="0" y1="{y}" x2="{w}" y2="{y}" stroke="#5a4028" stroke-width="5"/>' for y in range(0, h + 1, h // 6))
    fill = '#f6dc9a' if lit else '#cfc6b0'
    return f'<svg viewBox="0 0 {w} {h}" width="{w}" height="{h}"><rect width="{w}" height="{h}" fill="{fill}"/>{grid}<rect width="{w}" height="{h}" fill="none" stroke="#3a2a18" stroke-width="14"/></svg>'
