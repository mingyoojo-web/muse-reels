"""Stills of the colour drawings of ../hyperframes/shots.py, without captions, name tags or narration.

  python3 hfstill.py OUT_DIR 'throne:order@1.4' 'chest:closed@1' ...   one PNG per shot, 1080x1920 (name: <n>.png); @ = seconds into the shot
Used by thumb.py for the covers of the older arcs (Sado, Danjong, Park Yeol, Yi Sun-sin)."""
import json, os, re, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__)); HF = os.path.join(HERE, '..', 'hyperframes'); sys.path[:0] = [HF, os.path.join(HERE, '..', 'scripts')]
import hfcore as C, shots as S
NPM = os.environ.get('HF_NPM', '/home/claude/hf')


class Ctx: pass


def page(spec, d=3.0, words=None, photo=None):
    spec = spec.split('!')[0]; kind = re.match(r'[a-z_]*', spec).group(); args = spec[len(kind) + 1:]
    c = Ctx(); c.uid, c.t0, c.d, c.var, c.words, c.cast, c.lang, c.sfx, c.hit, c.segs = 'x', 0.0, d, 0, words or {}, {}, 'en', [], None, [0.0]
    c.photo = photo or (lambda k: 'file://' + os.path.join(HERE, '..', 'scripts', 'photos', k + '.jpg'))
    args = [a for a in args.split('|')] if args else []
    r = S.TAGS[kind](c, ['' if a.startswith('@') or '~' in a else a for a in args])
    body = re.sub(r'<div class="(?:tag|stamp|pill)"[^>]*>.*?</div>', '', r['html'], flags=re.S)
    css = C.FX_CSS.replace('assets/paper.jpg', 'file://' + os.path.join(HF, 'paper.jpg')).replace('url("assets/fonts/hanja.otf")', 'url("file://%s")' % os.path.join(HF, 'hanja-ep3.otf'))
    return (f'<!doctype html><meta charset=utf-8><style>html,body{{margin:0;background:#000}}#root{{position:relative;width:1080px;height:1920px;overflow:hidden;background:{r["bg"]}}}{css}{r["css"]}'
            f'.shot{{visibility:visible}}</style><div id=root><div class=shot><div class=cam><div class=shk>{body}</div></div></div></div>'
            f'<script src="file://{NPM}/node_modules/gsap/dist/gsap.min.js"></script><script>const tl=gsap.timeline({{paused:true}});try{{{C.fix_ir(r["js"])}}}catch(e){{console.log("JS",e.message)}}window.tl=tl</script>')


def stills(specs, out):
    os.makedirs(out, exist_ok=True); jobs = []
    for i, s in enumerate(specs):
        spec, _, t = s.partition('@@') if '@@' in s else (re.sub(r'@[\d.]+$', '', s), '', (re.findall(r'@([\d.]+)$', s) or ['1.2'])[0])
        f = os.path.join(out, f'{i}.html')
        try: open(f, 'w').write(page(spec)); jobs.append(dict(html=f, png=os.path.join(out, f'{i}.png'), t=float(t)))
        except Exception as e: print('SKIP', s, repr(e)[:120])
    json.dump(jobs, open(os.path.join(out, 'jobs.json'), 'w'))
    subprocess.run(['node', os.path.join(HERE, 'hfstill.js'), os.path.join(out, 'jobs.json')], check=True)
    return [os.path.join(out, f'{i}.png') for i in range(len(specs))]


if __name__ == '__main__': stills(sys.argv[2:], sys.argv[1])
