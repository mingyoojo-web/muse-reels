"""Cover pictures (thumbnails) for the reels, 1080x1920, English and Spanish.

  python3 thumb.py hf_kimgu 6            the covers of one episode -> OUT/<slug>_<n>_<en|es>.jpg, and look.jpg to look at
  python3 thumb.py all [ahn sado3 ...]   the covers of topics.py (all, one arc, one episode)
  python3 thumb.py wide SPEC.json        YouTube covers, 1280x720: [{"bg": picture 16:9, "out": file, "lines": [...]}, ...]
  python3 thumb.py sheet FILE...         a contact sheet as the Instagram grid shows them (3:4 cut, small)
Options: --out DIR (default /home/claude/hf/final/thumbs). How to write a cover: README.md."""
import importlib, json, os, re, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, os.path.join(HERE, '..', 'hyperframes'), os.path.join(HERE, '..', 'scripts')]
OUT = '/home/claude/hf/final/thumbs'; PHOTOS = [os.path.join(HERE, 'pics'), os.path.join(HERE, '..', 'scripts', 'photos')] + [d for d in os.environ.get('THUMB_PHOTOS', '').split(':') if d]


def find(f):
    if os.path.isabs(f): return f
    p = next((os.path.join(d, f) for d in PHOTOS if os.path.exists(os.path.join(d, f))), None)
    if not p: raise SystemExit(f'picture missing: {f} (looked in {PHOTOS})')
    return p


def spec(arc, ep, n, lang):
    """The full description of one cover from an arc (accent, who) and an episode dict (en, es, place, pic)."""
    i = 0 if lang == 'en' else 1; p = json.loads(json.dumps((ep.get('pic_es') if i else None) or ep['pic'])); who = arc['who'][i]
    s = dict(p, head=ep[lang], place=ep['place'][i], who=f"{who} · EP {n}", accent=ep.get('accent', arc['accent']), accentInk=ep.get('accentInk', arc.get('accentInk', '#fff6e4')), seed=n * 5 + i * 31)
    for k in ('img', 'photo'):
        if s.get(k): s[k] = find(s[k])
    for q in s.get('prints', []): q['src'] = find(q['src'])
    return s


def draw(items, out=OUT):
    """items: [(spec, file name)]. Colour drawings (hf=...) are photographed first, once each."""
    import hfstill
    os.makedirs(out, exist_ok=True); tmp = os.path.join(out, '.tmp'); os.makedirs(tmp, exist_ok=True); H = sorted({s['hf'] for s, _ in items if s.get('hf')})
    if H:
        F = dict(zip(H, hfstill.stills(H, tmp)))
        for s, _ in items:
            if s.get('hf'): s['img'] = F[s.pop('hf')]
    J = os.path.join(tmp, 'jobs_thumb.json'); L = [os.path.join(out, f) for _, f in items]; json.dump([dict(spec=s, out=f) for (s, _), f in zip(items, L)], open(J, 'w'), ensure_ascii=False)
    subprocess.run(['node', os.path.join(HERE, 'film_thumb.js'), J], check=True); return L


def sheet(files, dst, cols=6, w=300):
    import cv2, numpy as np
    h = w * 4 // 3; C = []
    for f in files:
        im = cv2.imread(f); im = im[240:1680]; C.append(cv2.copyMakeBorder(cv2.resize(im, (w, h), interpolation=cv2.INTER_AREA), 2, 2, 2, 2, cv2.BORDER_CONSTANT, value=(255, 255, 255)))
    C += [np.full_like(C[0], 255)] * (-len(C) % cols); cv2.imwrite(dst, np.vstack([np.hstack(C[i:i + cols]) for i in range(0, len(C), cols)]), [1, 90]); print('look at', dst)


def arc_of(mod, n):
    """(arc, episode) of a module: EN['thumb'] = dict(accent, ink, who), ES['thumb'] = dict(who), and thumb=dict(head, place, pic) in the
    episode, EN and ES (ES may leave out pic). What the module does not have is taken from topics.py."""
    import topics
    m = importlib.import_module(mod); old = topics.ARCS.get(mod.replace('hf_', ''), {}); a, b = m.EN.get('thumb'), m.ES.get('thumb') or {}
    arc = dict(accent=a['accent'], accentInk=a.get('ink', '#fff6e4'), who=(a['who'], b.get('who', a['who']))) if a else old
    x, y = (L['episodes'].get(n, {}).get('thumb') for L in (m.EN, m.ES))
    if x and y: ep = dict(en=x['head'], es=y['head'], place=(x['place'], y['place']), pic=x['pic'], pic_es=y.get('pic'))
    else: ep = old.get('eps', {}).get(n)
    if not arc or not ep: raise SystemExit(f"NO COVER for {mod} EP {n}: every episode needs thumb=dict(head=[...], place=..., pic=dict(...)) in EN and ES, and the arc needs EN['thumb']. See thumbs/README.md")
    return arc, ep


def need(mod, n): arc_of(mod, n)


def cover(mod, n, lang, out=OUT):
    """The finished cover of one episode; drawn now if it is missing or older than its description."""
    f = os.path.join(out, f"{mod.replace('hf_', '')}_{n}_{lang}.jpg"); src = [os.path.join(HERE, x) for x in ('thumb.js', 'topics.py')] + [importlib.import_module(mod).__file__]
    if not os.path.exists(f) or os.path.getmtime(f) < max(map(os.path.getmtime, src)): arc, ep = arc_of(mod, n); draw([(spec(arc, ep, n, lang), os.path.basename(f))], out)
    return f


def look(files, dst):
    """The covers full size side by side, and under them the way the profile grid shows them."""
    import cv2, numpy as np
    I = [cv2.imread(f) for f in files]; a = np.hstack([cv2.resize(i, (540, 960), interpolation=cv2.INTER_AREA) for i in I]); g = np.full((330, a.shape[1], 3), 255, np.uint8)
    for k, i in enumerate(I): g[15:315, 15 + k * 240:240 + k * 240] = cv2.resize(i[240:1680], (225, 300), interpolation=cv2.INTER_AREA)
    cv2.imwrite(dst, np.vstack([a, g]), [1, 90]); print('look at', dst)


def main():
    a = sys.argv[1:]; out = OUT
    if '--out' in a: i = a.index('--out'); out = a[i + 1]; del a[i:i + 2]
    if a[0] == 'sheet': return sheet(a[1:], os.path.join(out, 'sheet.jpg'))
    if a[0] == 'wide':
        import cv2
        J = [dict(spec={k: v for k, v in s.items() if k != 'out'}, out=s['out']) for s in json.load(open(a[1]))]; f = a[1] + '.jobs'; json.dump(J, open(f, 'w'), ensure_ascii=False); subprocess.run(['node', os.path.join(HERE, 'film_thumb.js'), f], check=True); os.remove(f)
        for j in J: im = cv2.resize(cv2.imread(j['out']), (1280, 720), interpolation=cv2.INTER_AREA); open(j['out'], 'wb').write(cv2.imencode('.jpg', im, [1, 93])[1].tobytes()); print(j['out'], os.path.getsize(j['out']) // 1000, 'KB')
        return
    if a[0] == 'all':
        import topics
        want = a[1:]; items = [(spec(A, e, n, l), f'{k}_{n}_{l}.jpg') for k, A in topics.ARCS.items() for n, e in A['eps'].items() for l in ('en', 'es') if not want or k in want or f'{k}{n}' in want]
    else:
        n = int(a[1]); A, e = arc_of(a[0], n); items = [(spec(A, e, n, l), f"{a[0].replace('hf_', '')}_{n}_{l}.jpg") for l in ('en', 'es')]
    F = draw(items, out); print(len(F), 'covers in', out)
    if len(F) == 2: look(F, os.path.join(out, 'look.jpg'))
    return F


if __name__ == '__main__': main()
