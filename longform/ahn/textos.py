"""Subtitles, place labels and chapter titles -> textos.ass (burnt in) and subtitulos.srt (for YouTube)."""
import json, re, numpy as np, soundfile as sf
from guion import L
from voz import clip
J = json.load(open('tiempos.json')); TM, CH = J['lines'], J['chapters']; TOTAL = J['total']
def when(s):
    m = re.fullmatch(r'C(\d+)([+-][\d.]+)?', s)
    if m: return CH[int(m[1])]['t'] + float(m[2] or 0)
    m = re.fullmatch(r'([a-z]\d+)(>)?([+-][\d.]+)?', s); return TM[m[1]][1 if m[2] else 0] + float(m[3] or 0)
SENT = re.compile(r'(?<=[.?!:])\s+(?=[¿¡«A-ZÁÉÍÓÚ])|(?<=[.?!]»)\s+')
def silences(a, sr, lo=.24):   # quiet stretches inside a clip: (start, end)
    h = int(.01 * sr); e = np.sqrt(np.array([np.mean(a[i:i + h] ** 2) for i in range(0, len(a) - h, h)])); q = e < max(.004, .03 * np.percentile(e, 95)); R = []; i = 0
    while i < len(q):
        if q[i]:
            j = i
            while j < len(q) and q[j]: j += 1
            if (j - i) * .01 >= lo and i > 5 and j < len(q) - 5: R.append((i * .01, j * .01))
            i = j
        else: i += 1
    return R
NAMES = ('Ahn Jung-geun', 'Woo Deok-sun', 'Hirobumi Itō', 'Toshichi Chiba', 'Osa Mayor', 'siete estrellas', 'Puerto Arturo', 'uno por uno', 'Independencia de Corea', 'banco común', 'consejo común')
def tie(t):   # names stay on one line
    for n in NAMES: t = t.replace(n, n.replace(' ', '~'))
    return t
def split2(t, mx=84): return [q.replace('~', ' ') for q in split2_(tie(t), mx)]
def lines2(t, mx=46): return lines2_(tie(t), mx).replace('~', ' ')
def split2_(t, mx=84):   # one sentence -> pieces of at most mx letters, cut at commas or before small words
    if len(t) <= mx: return [t]
    W = t.split(); best = None
    for i in range(3, len(W) - 2):
        a = ' '.join(W[:i]); b = ' '.join(W[i:]); s = abs(len(a) - len(b)) - (34 if W[i - 1][-1] in ',;:' else 0) - (10 if W[i].lower() in ('y', 'que', 'con', 'en', 'para', 'por', 'sin', 'cuando', 'como', 'pero', 'de', 'a') else 0)
        if W[i - 1].lower() in ('el', 'la', 'los', 'las', 'un', 'una', 'de', 'del', 'a', 'en', 'y', 'que', 'su', 'sus', 'con', 'por', 'para', 'al', 'se', 'no', 'lo', 'le'): s += 40
        if best is None or s < best[0]: best = (s, a, b)
    return split2_(best[1], mx) + split2_(best[2], mx)
def lines2_(t, mx=46):
    if len(t) <= mx: return t
    W = t.split(); best = min(range(1, len(W)), key=lambda i: max(len(' '.join(W[:i])), len(' '.join(W[i:]))) + (12 if W[i - 1].lower() in ('el', 'la', 'los', 'las', 'un', 'una', 'de', 'del', 'a', 'en', 'y', 'que', 'su', 'con', 'por', 'al', 'no', 'lo', 'le', 'se', 'para', 'sobre', 'más', 'muy') else 0) - (5 if W[i - 1][-1] in ',;:' else 0)); return ' '.join(W[:best]) + '\\N' + ' '.join(W[best:])
def subs():
    O = []
    for x in L:
        if 'id' not in x: continue
        t0, t1 = TM[x['id']]; a, sr = sf.read(clip(x), dtype='float32'); C = SENT.split(x['cap']); S = SENT.split(x['say']); G = silences(a, sr)
        if len(C) != len(S): S = C
        k = len(C) - 1; seg = [(0, t1 - t0)] if not k else None
        if k and len(G) >= k: # the k longest pauses are the ends of the sentences, unless a proportional guess says otherwise
            g = sorted(sorted(G, key=lambda q: q[0] - q[1])[:k]); e = [0] + [q for p in g for q in p] + [t1 - t0]; seg = [(e[2 * i], e[2 * i + 1]) for i in range(k + 1)]
        if seg is None or any(b - a < .25 for a, b in seg): w = np.cumsum([0] + [len(s) for s in S]) / sum(len(s) for s in S) * (t1 - t0); seg = list(zip(w[:-1], w[1:]))
        for c, s, (b0, b1) in zip(C, S, seg):
            P = split2(c); w = np.cumsum([0] + [len(p) for p in P]) / sum(len(p) for p in P) * (b1 - b0)
            for p, u, v in zip(P, w[:-1], w[1:]): O.append([t0 + b0 + u, t0 + b0 + v, p])
    # very short sentences share one subtitle with the next; nothing flickers, and each stays a moment after the voice
    M = []
    for o in O:
        if M and (M[-1][1] - M[-1][0] < 1.25 or o[1] - o[0] < .95) and o[0] - M[-1][1] < .75 and len(M[-1][2]) + len(o[2]) < 80: M[-1][1] = o[1]; M[-1][2] += ' ' + o[2]
        else: M.append(list(o))
    for o in M: o[0] = max(0, o[0] - .06)
    for i, o in enumerate(M): nx = M[i + 1][0] if i + 1 < len(M) else TOTAL; o[1] = min(nx - .04, max(o[1] + .35, o[0] + 1.1))
    return M
# labels: when, seconds, place, date
LAB = [('a1-.5', 3.9, 'HARBIN, MANCHURIA', '26 DE OCTUBRE DE 1909'), ('b2+3.8', 3.4, 'HAEJU, COREA', '1879'),
       ('c1+3.2', 3.6, 'PALACIO REAL, SEÚL', '8 DE OCTUBRE DE 1895'), ('c4+2.4', 4.6, 'HIROBUMI ITŌ', 'CUATRO VECES PRIMER MINISTRO'), ('c6+.2', 3.8, 'SEÚL', '17 DE NOVIEMBRE DE 1905'), ('c9+.3', 3.4, 'COREA', '1907'),
       ('d5+2.9', 3.8, 'EXTREMO ORIENTE RUSO', '1907-1908'), ('d6+.4', 3.6, 'FRONTERA DE COREA', 'VERANO DE 1908'), ('e1+3.3', 3.8, 'EXTREMO ORIENTE RUSO', 'PRINCIPIOS DE 1909'), ('e6+.7', 5.4, 'HUELLA REAL DE AHN JUNG-GEUN', 'PRISIÓN DE LÜSHUN, 1910'),
       ('f1+3.4', 3.6, 'VLADIVOSTOK, RUSIA', 'OCTUBRE DE 1909'), ('f7+.2', 3.8, 'ESTACIÓN DE CAIJIAGOU', '26 DE OCTUBRE DE 1909'), ('g1+3.4', 3.4, 'ESTACIÓN DE HARBIN', '26 DE OCTUBRE DE 1909, 7:00'),
       ('h1+4.0', 3.8, 'PRISIÓN DE LÜSHUN', '1909-1910'), ('h4+.2', 3.6, 'TRIBUNAL DE LÜSHUN', 'FEBRERO DE 1910'), ('C11+3.5', 3.4, 'PRISIÓN DE LÜSHUN', '26 DE MARZO DE 1910'), ('m10+.3', 3.8, 'COREA', 'AGOSTO DE 1910'), ('n5+.3', 3.8, 'PARQUE HYOCHANG, SEÚL', 'TUMBA VACÍA DE AHN JUNG-GEUN'), ('n7+.4', 4.2, 'TEMPLO DAIRINJI, JAPÓN', 'AHN JUNG-GEUN Y TOSHICHI CHIBA')]
f = lambda t: f'{int(t // 3600)}:{int(t % 3600 // 60):02d}:{t % 60:05.2f}'
def wide(t):   # width in px of a chapter title as it is drawn (AbrilL, size 118)
    from fontTools.ttLib import TTFont
    F = TTFont('ttf/AbrilL.ttf'); c, h = F.getBestCmap(), F['hmtx']; return int(sum(h[c.get(ord(q), 'o')][0] for q in t) / F['head'].unitsPerEm * EM + .6 * len(t))
EM = 118 * 1000 / (lambda o: o.usWinAscent + o.usWinDescent)(__import__('fontTools.ttLib', fromlist=['TTFont']).TTFont('ttf/AbrilL.ttf')['OS/2'])
def ass():
    H = '''[Script Info]
ScriptType: v4.00+
PlayResX: 1920
PlayResY: 1080
WrapStyle: 2
ScaledBorderAndShadow: yes
YCbCr Matrix: TV.709

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Sub,ArchivoL600,66,&H00EEF8FF,&H00FFFFFF,&H00100C0A,&H96000000,0,0,0,0,100,100,0.4,0,1,4.2,2.6,2,140,140,58,1
Style: Lug,ArchivoL800,50,&H00EAF6FF,&H00FFFFFF,&H00100C0A,&H96000000,0,0,0,0,100,100,3.4,0,1,2.4,1.6,7,0,0,0,1
Style: Fec,ArchivoL600,37,&H00BFD6E4,&H00FFFFFF,&H00100C0A,&H96000000,0,0,0,0,100,100,3.2,0,1,2.2,1.4,7,0,0,0,1
Style: Num,AbrilL,230,&H001A28C8,&H00FFFFFF,&H00100C0A,&H96000000,0,0,0,0,100,100,0,0,1,0,0,7,0,0,0,1
Style: Cap,AbrilL,118,&H00E2F2FA,&H00FFFFFF,&H00100C0A,&H96000000,0,0,0,0,100,100,0.6,0,1,0,3,7,0,0,0,1
Style: Dib,ArchivoL600,20,&H001A28C8,&H00FFFFFF,&H00100C0A,&H96000000,0,0,0,0,100,100,0,0,1,0,0,7,0,0,0,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
'''; E = []; add = lambda ly, a, b, st, t: E.append(f'Dialogue: {ly},{f(a)},{f(b)},{st},,0,0,0,,{t}')
    glow = lambda bord, blur: f'\\1c&H060504&\\3c&H060504&\\1a&H48&\\3a&H48&\\bord{bord}\\blur{blur}\\shad0'
    for a, b, t in subs()[:-1]: add(4, a, b, 'Sub', '{\\fad(90,90)' + glow(13, 11).replace('H48', 'H3C') + '}' + lines2(t)); add(5, a, b, 'Sub', '{\\fad(90,90)}' + lines2(t))   # the last line stands on the end card already
    for w, d, p, q in LAB:
        a = when(w); b = a + d
        add(3, a, b, 'Lug', '{\\an7\\fad(260,260)\\move(98,76,122,76,0,340)' + glow(20, 17) + '}' + p); add(3, a + .12, b, 'Fec', '{\\an7\\fad(260,260)\\move(98,142,122,142,0,340)' + glow(17, 15) + '}' + q)
        add(4, a, b, 'Dib', '{\\an7\\pos(0,0)\\fad(200,260)\\p1}m 88 80 l 97 80 97 192 88 192{\\p0}'); add(4, a, b, 'Lug', '{\\an7\\fad(260,260)\\move(98,76,122,76,0,340)}' + p); add(4, a + .12, b, 'Fec', '{\\an7\\fad(260,260)\\move(98,142,122,142,0,340)}' + q)
    for c in CH[1:]:
        a = c['t'] + .05; b = a + 3.3; n = str(c['n']); x = 270 if len(n) == 1 else 380; wd = x + len(c['title']) * 58 + 70
        add(3, a, b, 'Num', '{\\an7\\fad(240,360)\\move(104,84,116,84,0,420)' + glow(26, 24) + '}' + n); add(3, a + .10, b, 'Cap', f'{{\\an7\\fad(300,360)\\move({x - 30},136,{x},136,0,460)' + glow(30, 26) + '}' + c['title'])
        add(4, a, b, 'Num', '{\\an7\\fad(240,360)\\move(104,84,116,84,0,420)}' + n); add(4, a + .10, b, 'Cap', f'{{\\an7\\fad(300,360)\\move({x - 30},136,{x},136,0,460)}}' + c['title']); add(4, a + .25, b, 'Dib', f'{{\\an7\\pos({x + 2},286)\\fad(260,360)\\fscx0\\t(0,520,\\fscx100)\\p1}}m 0 0 l {wide(c["title"])} 0 {wide(c["title"])} 7 0 7{{\\p0}}')
    open('textos.ass', 'w').write(H + '\n'.join(E) + '\n'); g = lambda t: f'{int(t // 3600):02d}:{int(t % 3600 // 60):02d}:{int(t % 60):02d},{int(round(t % 1 * 1000)) % 1000:03d}'
    open('subtitulos.srt', 'w').write('\n'.join(f'{i}\n{g(a)} --> {g(b)}\n' + lines2(t).replace('\\N', '\n') + '\n' for i, (a, b, t) in enumerate(subs(), 1))); return len(E)
if __name__ == '__main__':
    print(ass(), 'text events'); S = subs(); print(len(S), 'subtitles; fastest (letters/s):', sorted(((round(len(t) / (b - a), 1), t) for a, b, t in S), reverse=True)[:4])
    for a, b, t in S[:26]: print(f'{a:6.2f} {b:6.2f} {t}')
