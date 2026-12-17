import html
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

