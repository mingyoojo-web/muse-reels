"""8-slot script check for the reels (from 2026-12-19; the user's prompt is ../SCRIPT_PROMPT.md).

Every episode lists one slot number per line in `slots`, in order, using all eight:
  1 hook (the event itself, from the first word)  2 tease (a question the episode answers)
  3 body 1 (background; from EP 2 the recap line)  4 turn ("but the real reason was something else")
  5 body 2 (what happened)                         6 second turn (raise the tension once more)
  7 body 3 (the strongest fact; answers slot 2)    8 close (one ask only: the next-episode tease)

Usage:
  python3 script8.py hf_<slug> <en|es> <n>                      check, then print the labelled and the final script
  python3 script8.py hf_<slug> <en|es> <n> --rows <post date>   JSON rows for the sheet tab 대본
hfreel.py runs the same check before narration and stops on an error.

Slot 1 since 2026-12-31 (approved by the user): the first sentence starts with what happens, not with the place and the date.
Those took 2.4 to 3.8 s before anything happened. They are small type on the screen now (`place` of the cover, `#LABEL` of a shot).
"""
import importlib, json, os, re, sys, unicodedata

SLOT_NAMES = {1: '후킹', 2: '예고', 3: '본문 1', 4: '떡밥', 5: '본문 2', 6: '떡밥 한 번 더', 7: '본문 3', 8: '마무리'}
WORDS = (130, 160)          # per language, from the caption text
SENT_WARN, SENT_MAX = 14, 18  # "about 12 words a sentence"
FILM = re.compile(r"\b(movie|movies|film|films|k-movie|pel[ií]cula|pel[ií]culas|filme|cine)\b", re.I)
YEAR = re.compile(r"\b(1[0-9]{3}|20[0-9]{2})\b")
MONTH = re.compile(r"\b(january|february|april|june|july|august|september|october|november|december|(?:march|may) [0-9]+|enero|febrero|marzo|abril|mayo|junio|julio|agosto|septiembre|octubre|noviembre|diciembre)\b", re.I)
PLACE_FIRST = re.compile(r"^(?:In|En|At)?\s*[A-ZÁÉÍÓÚÑ][\wÀ-ž'-]*(?: [A-ZÁÉÍÓÚÑ][\wÀ-ž'-]*)?,")   # "Shanghai, ...", "En Seúl, ..."
HOOK = dict(en=(9, 17), es=(10, 19))   # most words in the first sentence, and in the whole of slot 1
# Spanish diminutives: these are always wrong in our stories (death, war, prison); other words ending in -ito/-ita/-illo
# are only listed for a look, since most are ordinary words (ejército, grito, necesita, castillo, gatillo).
DIMINUTIVES = set('''hoyito hoyitos cuerdita cuerditas poquito poquita poquitos chiquito chiquita chiquitos chiquillo chiquilla
pequeñito pequeñita cajita cajitas casita casitas cosita cositas abuelito abuelita hijito hijita niñito niñita florecita ratito
momentito ahorita cuerpecito pobrecito pobrecita solito solita cerquita despacito todito igualito pajarito perrito gatito
cabecita manita manitas ojitos ojito cartita papelito papelitos cuartito camita bracito piececito dedito deditos hermanito
hermanita mamita papito viejito viejita amiguito amiguita juguito cafecito pancito tacita botellita bolsita llavecita
regalito vestidito zapatito zapatitos ropita sillita mesita puertita ventanita caballito barquito arbolito palito palitos
piedrita piedritas gotita gotitas ranita'''.split())
LOOK = re.compile(r"^[a-zñáéíóúü]+(?:ito|ita|itos|itas|illo|illa|illos|illas)$")


def plain(text):
    return re.sub(r'[\[\]]', '', text)


def words(text):
    return re.findall(r"[0-9A-Za-zÀ-ÖØ-öø-ÿĀ-ž’'-]*[0-9A-Za-zÀ-ÖØ-öø-ÿĀ-ž]", text)


def sentences(text):
    return [s for s in re.split(r'(?<=[.!?…])\s+|—', text) if words(s)]


def check(cfg, ep, lang, n):
    """Return (errors, warnings, info)."""
    errs, warns = [], []
    lines = ep['lines']
    slots = ep.get('slots')
    caps = [plain(l[0]) for l in lines]
    spoken = [l[4] if len(l) > 4 and l[4] else plain(l[0]) for l in lines]
    if slots is None:
        return [], [f'EP {n}: no `slots` (made before the 8-slot structure of 2026-12-19); not checked'], {}
    if len(slots) != len(lines):
        errs.append(f'`slots` has {len(slots)} numbers for {len(lines)} lines')
    elif any(s not in SLOT_NAMES for s in slots):
        errs.append('`slots` may only hold 1 to 8')
    else:
        if any(b < a for a, b in zip(slots, slots[1:])):
            errs.append('slots must run in order 1 → 8')
        miss = [k for k in SLOT_NAMES if k not in slots]
        if miss:
            errs.append('missing slots: ' + ', '.join(f'{k} {SLOT_NAMES[k]}' for k in miss))
    total = sum(len(words(c)) for c in caps)
    if not WORDS[0] <= total <= WORDS[1]:
        errs.append(f'{total} words; the script must have {WORDS[0]} to {WORDS[1]}')
    for i, c in enumerate(caps):
        for s in sentences(c):
            k = len(words(s))
            if k > SENT_MAX:
                errs.append(f'line {i + 1}: a sentence of {k} words, cut it (about 12): "{s.strip()}"')
            elif k > SENT_WARN:
                warns.append(f'line {i + 1}: {k} words in "{s.strip()}" (about 12 is the aim)')
    first = sentences(caps[0])[0].strip() if caps and sentences(caps[0]) else ''
    if not ep.get('old_hook'):   # old_hook=True: only to remake an episode from before 2026-12-31
        a, b = HOOK[lang]
        if YEAR.search(first) or MONTH.search(first) or PLACE_FIRST.search(first):
            errs.append(f'slot 1: start with what happens, not with the place or the date (they go on the screen in small type): "{first}"')
        if len(words(first)) > a:
            errs.append(f'slot 1: the first sentence has {len(words(first))} words, {a} at most, so that the strong word is heard within 2 seconds: "{first}"')
        k = sum(len(words(c)) for q, c in zip(slots, caps) if q == 1)
        if k > b:
            errs.append(f'slot 1 has {k} words, {b} at most (about 5 seconds)')
    if len(slots) == len(lines):
        by = {}
        for s, c in zip(slots, caps):
            by.setdefault(s, []).append(c)
        if not any('?' in c for c in by.get(2, [])):
            errs.append('slot 2 must ask the question this episode answers (no "?" found)')
        for i, (s, l) in enumerate(zip(slots, lines)):
            if s in (1, 3, 5, 7) and not l[1]:
                errs.append(f'line {i + 1} (slot {s}) has no fact ids; leave out a fact without a source')
    for i, (l, c, sp) in enumerate(zip(lines, caps, spoken)):
        if FILM.search(c) or FILM.search(sp) or any(str(t).startswith('movie') for t in l[2]):
            errs.append(f'line {i + 1}: a film in the script; films go in the post caption only ("Watch:"/"Para ver:")')
    if lang == 'es':
        for i, (c, sp) in enumerate(zip(caps, spoken)):
            for w in set(words(c) + words(sp)):
                if w[:1].isupper():
                    continue
                lw = w.lower()
                if lw in DIMINUTIVES:
                    errs.append(f'line {i + 1}: diminutive "{w}" makes a tragic story sound light; use the plain word')
                elif LOOK.match(lw):
                    warns.append(f'line {i + 1}: "{w}" - fine if it is an ordinary word, replace it if it is a diminutive')
    info = dict(words=total, lines=len(lines))
    return errs, warns, info


def labelled(cfg, ep, n):
    out, prev = [], None
    for s, l in zip(ep.get('slots', [0] * len(ep['lines'])), ep['lines']):
        tag = f'[{s} {SLOT_NAMES.get(s, "?")}] ' if s != prev else ' ' * (len(f'[{s} {SLOT_NAMES.get(s, "?")}] '))
        out.append(tag + plain(l[0]))
        prev = s
    return '\n'.join(out)


def final(ep):
    return ' '.join(plain(l[0]) for l in ep['lines'])


def post_title(cfg, ep, n):
    arc = ep.get('site_arc', cfg['arc'])
    return f"{cfg['site_series']} · {arc} · EP {n} · {ep['title']}"


def enforce(cfg, ep, lang, n, tag, outdir='/home/claude/hf/scripts'):
    errs, warns, info = check(cfg, ep, lang, n)
    for w in warns:
        print('8-slot warning:', w)
    if errs:
        raise SystemExit(f'8-slot check failed for {tag}:\n  - ' + '\n  - '.join(errs))
    if info:
        print(f"8-slot check OK: {info['words']} words, {info['lines']} lines")
        os.makedirs(outdir, exist_ok=True)
        with open(os.path.join(outdir, tag + '.md'), 'w') as f:
            f.write(f"# {post_title(cfg, ep, n)}\n\n## 8칸 표시\n\n{labelled(cfg, ep, n)}\n\n## 최종 대본\n\n{final(ep)}\n")


def rows(cfg, ep, lang, n, date, story):
    out = []
    for i, (s, l) in enumerate(zip(ep['slots'], ep['lines'])):
        out.append([date, story, n, lang.upper(), f'{s} {SLOT_NAMES[s]}', plain(l[0]), ', '.join(l[1])])
    out.append([date, story, n, lang.upper(), '최종 대본', final(ep), ''])
    return out


if __name__ == '__main__':
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    mod, lang, n = sys.argv[1], sys.argv[2], int(sys.argv[3])
    cfg = getattr(importlib.import_module(mod), lang.upper())
    ep = cfg['episodes'][n]
    if '--rows' in sys.argv:
        date = sys.argv[sys.argv.index('--rows') + 1]
        story = sys.argv[sys.argv.index('--story') + 1] if '--story' in sys.argv else cfg['arc']
        print(json.dumps(rows(cfg, ep, lang, n, date, story), ensure_ascii=False))
        raise SystemExit
    errs, warns, info = check(cfg, ep, lang, n)
    for w in warns:
        print('warning:', w)
    for e in errs:
        print('ERROR:', e)
    print(post_title(cfg, ep, n))
    print(labelled(cfg, ep, n))
    print('\n' + final(ep))
    print('\nOK' if not errs and info else ('\nNOT CHECKED' if not info else '\nFAILED'), info)
    raise SystemExit(1 if errs else 0)
