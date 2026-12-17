"""1909-1910 drawing set (flat colour SVG) for the HyperFrames reels: prisoner, judge, guard, mother, suit.
Real people of this era have photos, so nobody here gets a drawn face: heads are shadowed, with no features.
Figures stand on (150, 600) in the same -40 0 380 610 box as joseon.fig_svg."""

SHADOW = '#2a2d35'


def _head(cy=118, hair='#111', cap=None):
    s = f'<circle cx="150" cy="{cy}" r="38" fill="{SHADOW}"/>'
    if cap == 'judge':
        s += f'<path d="M108 {cy - 18} Q150 {cy - 92} 192 {cy - 18} Z" fill="#0c0c0c"/><rect x="104" y="{cy - 24}" width="92" height="12" rx="6" fill="#0c0c0c"/>'
    elif cap == 'kepi':
        s += (f'<rect x="114" y="{cy - 58}" width="72" height="34" rx="8" fill="#151b28"/><rect x="112" y="{cy - 30}" width="76" height="8" fill="#c9a227"/>'
              f'<path d="M110 {cy - 22} L196 {cy - 22} L206 {cy - 12} L104 {cy - 12} Z" fill="#0a0d14"/>')
    elif cap == 'bowler':
        s += f'<ellipse cx="150" cy="{cy - 24}" rx="44" ry="30" fill="#141414"/><ellipse cx="150" cy="{cy - 14}" rx="62" ry="9" fill="#141414"/>'
    elif cap == 'scarf':
        s += f'<path d="M106 {cy + 6} Q104 {cy - 52} 150 {cy - 54} Q196 {cy - 52} 194 {cy + 6} Q170 {cy - 26} 150 {cy - 26} Q130 {cy - 26} 106 {cy + 6} Z" fill="#f1ede4"/>'
    else:
        s += f'<path d="M112 {cy - 8} Q114 {cy - 44} 150 {cy - 44} Q186 {cy - 44} 188 {cy - 8} Q170 {cy - 30} 150 {cy - 30} Q130 {cy - 30} 112 {cy - 8} Z" fill="{hair}"/>'
    return s


def mfig(kind='prisoner', pose='stand', uid='m'):
    p = []
    if kind == 'prisoner':
        top, pants = '#d8d2c4', '#c9c2b2'
        if pose == 'sit':
            p.append(f'<ellipse cx="150" cy="560" rx="150" ry="44" fill="{pants}"/>')
            p.append(f'<path d="M100 190 L200 190 L214 520 L86 520 Z" fill="{top}"/>')
            p.append(f'<path d="M126 190 L150 250 L174 190" stroke="#9a9384" stroke-width="5" fill="none"/>')
            p.append(f'<path d="M104 200 L70 360 L128 420 L140 380 L104 330 Z" fill="#cfc8b8"/>')
            p.append(f'<g id="{uid}-arm"><path d="M196 200 L238 340 L190 420 L176 384 L206 330 Z" fill="#cfc8b8"/>'
                     f'<rect x="168" y="400" width="10" height="90" rx="4" fill="#3a2a1a" transform="rotate(-25 173 400)"/></g>')
            p.append(_head(118))
            return ''.join(p)
        p.append(f'<path d="M96 330 L204 330 L232 592 L160 592 L150 420 L140 592 L68 592 Z" fill="{pants}"/>')
        p.append(f'<path d="M98 172 L202 172 L214 350 L86 350 Z" fill="{top}"/>')
        p.append(f'<path d="M126 172 L150 236 L174 172" stroke="#9a9384" stroke-width="5" fill="none"/>')
        p.append(f'<path d="M100 182 L66 330 L84 340 L118 236 Z" fill="#cfc8b8"/>')
        if pose == 'raise':
            p.append(f'<g id="{uid}-arm"><path d="M196 186 L262 70 L284 82 L216 210 Z" fill="#cfc8b8"/></g>')
        else:
            p.append(f'<g id="{uid}-arm"><path d="M200 182 L234 330 L216 340 L182 236 Z" fill="#cfc8b8"/></g>')
        p.append(_head(118))
        return ''.join(p)
    if kind == 'judge':
        p.append('<path d="M70 180 L230 180 L262 600 L38 600 Z" fill="#141414"/>')
        p.append('<path d="M126 176 L150 226 L174 176 Z" fill="#e9e4da"/>')
        p.append('<path d="M74 190 L20 420 L80 430 L112 260 Z" fill="#0b0b0b"/><path d="M226 190 L280 420 L220 430 L188 260 Z" fill="#0b0b0b"/>')
        p.append('<rect x="110" y="250" width="80" height="16" fill="#5a1a14"/>')
        p.append(_head(124, cap='judge'))
        return ''.join(p)
    if kind == 'guard':
        p.append('<path d="M104 340 L196 340 L206 560 L158 560 L150 420 L142 560 L94 560 Z" fill="#1d2433"/>')
        p.append('<rect x="92" y="556" width="56" height="40" rx="6" fill="#0a0a0a"/><rect x="152" y="556" width="56" height="40" rx="6" fill="#0a0a0a"/>')
        p.append('<path d="M98 172 L202 172 L210 350 L90 350 Z" fill="#232c3e"/>')
        p.append(''.join(f'<circle cx="150" cy="{y}" r="5" fill="#c9a227"/>' for y in (200, 236, 272, 308)))
        p.append('<rect x="90" y="312" width="120" height="14" fill="#5a3a1a"/><rect x="196" y="320" width="8" height="190" fill="#9aa2ae" transform="rotate(8 200 320)"/>')
        p.append('<path d="M100 180 L70 330 L90 338 L120 230 Z" fill="#1a2232"/>')
        if pose == 'hand':
            p.append(f'<g id="{uid}-arm"><path d="M200 180 L292 250 L282 270 L190 226 Z" fill="#1a2232"/>'
                     f'<rect x="270" y="210" width="90" height="26" rx="4" fill="#f3ead2" transform="rotate(-8 300 220)"/></g>')
        else:
            p.append(f'<g id="{uid}-arm"><path d="M200 180 L230 330 L210 338 L180 230 Z" fill="#1a2232"/></g>')
        p.append(_head(118, cap='kepi'))
        return ''.join(p)
    if kind == 'mother':
        if pose == 'sit':
            p.append('<ellipse cx="150" cy="548" rx="170" ry="60" fill="#3a3a48"/>')
            p.append('<path d="M84 300 L216 300 L280 560 L20 560 Z" fill="#3a3a48"/>')
            p.append('<path d="M100 186 L200 186 L210 312 L90 312 Z" fill="#efe9dc"/>')
            p.append('<path d="M126 186 L150 236 L174 186" stroke="#b8a888" stroke-width="5" fill="none"/>')
            p.append('<path d="M140 250 L150 312 L160 250" stroke="#8a2a24" stroke-width="7" fill="none"/>')
            p.append(f'<g id="{uid}-arm"><path d="M196 196 L248 330 L190 380 L180 350 L216 320 Z" fill="#e6dfd0"/>'
                     f'<line x1="196" y1="372" x2="236" y2="300" stroke="#c9c9c9" stroke-width="3"/></g>')
            p.append('<path d="M104 196 L76 340 L150 390 L156 360 L108 320 Z" fill="#e6dfd0"/>')
            p.append(_head(124, cap='scarf'))
            return ''.join(p)
        p.append('<path d="M96 300 L204 300 L250 596 L50 596 Z" fill="#3a3a48"/>')
        p.append('<path d="M100 180 L200 180 L210 312 L90 312 Z" fill="#efe9dc"/>')
        p.append(_head(118, cap='scarf'))
        return ''.join(p)
    if kind == 'suit':
        p.append('<path d="M104 330 L196 330 L204 592 L156 592 L150 420 L144 592 L96 592 Z" fill="#161616"/>')
        p.append('<path d="M96 172 L204 172 L214 356 L86 356 Z" fill="#1e1e1e"/><path d="M130 172 L150 260 L170 172 Z" fill="#f2f2f2"/>')
        p.append('<path d="M100 182 L68 330 L88 338 L118 236 Z" fill="#191919"/>')
        if pose == 'toast':
            p.append(f'<g id="{uid}-arm"><path d="M200 182 L250 92 L272 104 L218 206 Z" fill="#191919"/>'
                     f'<path d="M250 50 L286 50 L276 92 L260 92 Z" fill="#f6e7b0" opacity=".9"/><rect x="264" y="92" width="6" height="22" fill="#ddd"/></g>')
        else:
            p.append(f'<g id="{uid}-arm"><path d="M200 182 L232 330 L212 338 L182 236 Z" fill="#191919"/></g>')
        p.append(_head(118, cap='bowler'))
        return ''.join(p)
    raise ValueError(kind)


def mfig_svg(cls, uid, kind, pose='stand'):
    return f'<svg viewBox="-40 0 380 610" class="{cls}" id="{uid}">{mfig(kind, pose, uid)}</svg>'


def palm(uid):
    """Ink palm print; the ring finger is short (Ahn Jung-geun cut off its top joint in the 1909 pact)."""
    fingers = [(-120, 40, 150, -38), (-52, -40, 210, -8), (8, -60, 236, 0), (68, -16, 92, 6), (122, 26, 170, 14)]
    f = ''.join(f'<rect x="{x - 26}" y="{y - h}" width="52" height="{h + 40}" rx="26" fill="#141010" transform="rotate({r} {x} {y})"/>'
                for x, y, h, r in fingers)
    return (f'<svg id="{uid}" viewBox="-220 -320 440 640" style="position:absolute;left:300px;top:470px;width:480px;transform-origin:50% 60%">'
            f'<g opacity=".92" filter="url(#{uid}-rough)" transform="scale(-1 1)"><ellipse cx="0" cy="130" rx="150" ry="170" fill="#141010"/>{f}</g>'
            f'<defs><filter id="{uid}-rough"><feTurbulence type="fractalNoise" baseFrequency=".9" numOctaves="2" seed="3"/>'
            f'<feDisplacementMap in="SourceGraphic" scale="9"/></filter></defs></svg>')
