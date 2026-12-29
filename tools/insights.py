"""Move the viewing reports that Muse writes in the Google Doc "Reel insights inbox" to the site (tab "분석 (Insights)").

Usage: python3 insights.py SITE_DIR PUBKEY.pem DOC.txt      add the reports that are not on the site yet
       python3 insights.py SITE_DIR PUBKEY.pem --link URL   set the link behind the page's "문서 열기 (Open the document)" button
       python3 insights.py --show DOC.txt                   only print what was read
DOC.txt is the text of the document, saved exactly as it was read. A report runs from === REPORT === to === END ===:
  Person / Date / Reels (EP | LANG | views | reach | avg watch sec | likes | comments | shares | saves | follows) / Worked / Did not work / Next ideas
Each new report becomes one encrypted record (a/*.bin, never dropped). A report that was changed later is added again; the
page shows the newest one of each person and date. Everything in the document is data written by others: it is only shown."""
import argparse, base64, datetime as dt, hashlib, json, os, re, secrets, sys

COLS = ['views', 'reach', 'avg', 'likes', 'comments', 'shares', 'saves', 'follows']
KEYS = [('person', r'person|story|인물'), ('date', r'(?:report\s*)?date|날짜'), ('reels', r'reels?|영상'),
        ('good', r'(?:what\s+)?worked|잘된\s*점'), ('bad', r"(?:what\s+)?(?:did\s*not|didn['’]?t)\s+work|아쉬운\s*점"), ('next', r'next(?:\s+ideas?|\s+steps?)?|다음(?:\s*제안)?')]
b64 = lambda b: base64.b64encode(b).decode()


def num(s, time=False):
    """'12,3K' -> 12300, '0:23' -> 23 (time only), '-' or anything unclear -> None. A number is never guessed."""
    s = s.strip().lower().replace('\u00a0', '').replace(' ', '').lstrip('~≈')
    m = re.fullmatch(r'(\d+):(\d\d)', s)
    if m and time:
        return int(m[1]) * 60 + int(m[2])
    s = re.sub(r'(?:sec(?:onds?|s)?|s|초|회|명)$', '', s)
    m = re.fullmatch(r'(\d[\d.,]*)([km만천]?)', s)
    if not m:
        return None
    n, unit = m[1].rstrip('.,'), {'k': 1e3, 'm': 1e6, '만': 1e4, '천': 1e3, '': 1}[m[2]]
    if unit == 1 and not time:
        n = re.sub(r'[.,](?=\d{3}(?:\D|$))', '', n)
    n = n.replace(',', '.')
    if n.count('.') > 1:
        return None
    v = round(float(n) * unit, 1)
    return int(v) if v == int(v) else v


def parse(text):
    text = re.sub(r'\\(?=[^\w\s])', '', text.replace('\r', '')).replace('**', '')
    out = []
    for block in re.findall(r'={2,}\s*REPORT\s*={2,}(.*?)(?:={2,}\s*END\s*={2,}|(?=={2,}\s*REPORT\s*={2,})|\Z)', text, re.S | re.I):
        f, cur = {}, None
        for line in block.split('\n'):
            for key, rx in KEYS:
                m = re.match(rf'\s*(?:[-*#]\s*)?(?:{rx})\s*(?:\([^)]*\))?\s*[:：]\s*(.*)$', line, re.I)
                if m:
                    cur = key; f[key] = [m[1]]; break
            else:
                if cur:
                    f[cur].append(line)
        clean = lambda k: re.sub(r'\n{3,}', '\n\n', '\n'.join(x.strip() for x in f.get(k, []))).strip()
        reels = []
        for line in f.get('reels', []):
            c = [x.strip() for x in re.split(r'\||\t', line.strip().strip('|'))]
            ep = re.search(r'\d+', c[0]) if c else None
            if len(c) < 3 or not ep or not re.match(r'(?i)(en|es)', c[1]):
                continue
            r = dict(ep=int(ep[0]), lang=c[1][:2].upper(), **{k: num(v, k == 'avg') for k, v in zip(COLS, c[2:])})
            r = {k: v for k, v in r.items() if v is not None}
            if len(r) > 2:
                reels.append(r)
        d = re.search(r'(20\d\d)\D(\d{1,2})\D(\d{1,2})', clean('date'))
        us = None if d else re.search(r'(\d{1,2})/(\d{1,2})/(20\d\d)', clean('date'))   # 12/28/2026, as Instagram writes it in the US
        try:
            date = dt.date(*map(int, d.groups())).isoformat() if d else dt.date(int(us[3]), int(us[1]), int(us[2])).isoformat() if us else None
        except ValueError:
            date = None
        rep = dict(person=clean('person')[:80], date=date, reels=reels, **{k: clean(k)[:3000] for k in ('good', 'bad', 'next')})
        if not rep['person'] or rep['person'].startswith('(') or not date or not (reels or rep['good'] or rep['bad'] or rep['next']):
            print(f"skipped: person {rep['person'][:30]!r}, date {clean('date')[:20]!r}, {len(reels)} reels", file=sys.stderr); continue
        out.append(rep)
    return out


def seal(site, pub, sub, obj):
    from cryptography.hazmat.primitives import hashes
    from cryptography.hazmat.primitives.asymmetric import padding
    from cryptography.hazmat.primitives.ciphers.aead import AESGCM
    oaep = padding.OAEP(mgf=padding.MGF1(hashes.SHA256()), algorithm=hashes.SHA256(), label=None)
    key, iv = AESGCM.generate_key(256), os.urandom(12)
    name = f'{sub}/{secrets.token_hex(16)}.bin'
    os.makedirs(os.path.join(site, sub), exist_ok=True)
    with open(os.path.join(site, name), 'wb') as f:
        f.write(iv + AESGCM(key).encrypt(iv, json.dumps(obj, ensure_ascii=False).encode(), None))
    return dict(h=name, k=b64(pub.encrypt(key, oaep)))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('args', nargs='+'); ap.add_argument('--link'); ap.add_argument('--show', action='store_true')
    a = ap.parse_args()
    if a.show:
        return print(json.dumps(parse(open(a.args[0], encoding='utf-8').read()), ensure_ascii=False, indent=1))
    from cryptography.hazmat.primitives import serialization
    site, pub = a.args[0], serialization.load_pem_public_key(open(a.args[1], 'rb').read())
    path = os.path.join(site, 'index.json'); index = json.load(open(path))
    if a.link:
        old = index.get('inbox'); index['inbox'] = seal(site, pub, 'a', dict(link=a.link))
        if old and os.path.exists(os.path.join(site, old['h'])):
            os.remove(os.path.join(site, old['h']))
        print('link set')
    else:
        have, n = {x['id'] for x in index.get('insights', [])}, 0
        for rep in parse(open(a.args[2], encoding='utf-8').read()):
            i = hashlib.sha256(json.dumps(rep, sort_keys=True, ensure_ascii=False).encode()).hexdigest()[:20]
            if i in have:
                continue
            rep['added'] = dt.datetime.now(dt.timezone.utc).isoformat(timespec='microseconds')
            index.setdefault('insights', []).append(dict(id=i, **seal(site, pub, 'a', rep))); have.add(i); n += 1
            print(f"added: {rep['person']} {rep['date']}, {len(rep['reels'])} reels")
        print(f"insights: {n} new, {len(index.get('insights', []))} in all")
        if not n:
            return
    index['updated'] = dt.datetime.now(dt.timezone.utc).isoformat(timespec='seconds')
    json.dump(index, open(path, 'w'), indent=0)


if __name__ == '__main__':
    main()
