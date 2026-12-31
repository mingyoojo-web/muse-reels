"""Add finished episodes to the muse site and drop old ones.

Usage: python3 publish_site.py SITE_DIR PUBKEY.pem ITEMS.json [--keep-days 5]
ITEMS.json: [{"date":"2026-12-16","series":"True Story Korea","arc":"Ahn Jung-geun","ep":4,"lang":"EN",
  "title":"...","caption":"...","hashtags":"#...","next":"Next: ...","video":"/path/x.mp4"}, ...]
  The post text is caption, hashtags and next, in that order, each after a blank line.
Only the public key is needed: each video and each entry gets its own random AES key,
which is wrapped with RSA-OAEP. index.json keeps only dates and file names in the clear.
Every run also adds one encrypted history record (h/*.bin: date, series, arc, story, ep, lang, title per video, no video),
which retention never drops: the site's dashboard counts what was made per day, language and story from these.
An item may carry "story" (the person's Korean name, e.g. 박열); without it the story comes from STORY_OF[arc].
--history-only adds only the history record (items without "video"), e.g. to backfill.
Each video also gets a small watch copy (432x768, about 2 to 3 MB) and a cover picture in w/*.bin, encrypted the same
way, with their keys inside the history record. The dashboard's person stickers open these, so an episode can still be
watched after the full file has left the site. index.small lists the copies that exist.
Every video has a cover (thumbnail): "thumb" in the item is a 1080x1920 JPEG made by ../thumbs/thumb.py. The full picture
goes to t/*.bin (the page's "Download cover" button), a 432x768 copy is the picture shown on the page; both stay for good.
--thumbs-only adds or replaces only the covers of episodes that are already on the site (items: date, story, ep, lang, thumb).
Space: GitHub Pages allows 1 GB. Above SITE_MB the oldest full files go first (never those of the last 2 days or
later), then the oldest watch copies (their covers stay)."""
import argparse, base64, datetime as dt, hashlib, json, os, secrets, subprocess, sys, tempfile
from cryptography.hazmat.primitives import serialization, hashes
from cryptography.hazmat.primitives.asymmetric import padding
from cryptography.hazmat.primitives.ciphers.aead import AESGCM

b64 = lambda b: base64.b64encode(b).decode()
OAEP = padding.OAEP(mgf=padding.MGF1(hashes.SHA256()), algorithm=hashes.SHA256(), label=None)
TARGET_MB = 20  # well under GitHub's 100 MB file limit and quick to download
SITE_MB = 900    # everything on the site together; GitHub Pages stops at 1 GB
COVER_AT = 4.0   # seconds: the hook's text is on screen by then
STORY_OF = {'the fallen dome': '조선총독부', 'la cúpula caída': '조선총독부', 'la cupula caida': '조선총독부', 'yun bong-gil': '윤봉길', 'ahn jung-geun': '안중근', 'prince sado': '사도세자', 'principe sado': '사도세자', 'príncipe sado': '사도세자',
            'king danjong': '단종', 'rey danjong': '단종', 'park yeol': '박열',
            'admiral yi': '이순신', 'almirante yi': '이순신', 'yu gwan-sun': '유관순', 'kim gu': '김구', 'hungnam': '흥남철수', 'jangsari': '장사상륙작전'}


def story_of(it):
    return it.get('story') or STORY_OF.get(it.get('arc', '').strip().lower()) or it.get('arc', '')


def add_history(site, pub, index, records):
    """One encrypted history record per run; never removed by retention."""
    if not records:
        return
    os.makedirs(os.path.join(site, 'h'), exist_ok=True)
    key, iv = AESGCM.generate_key(256), os.urandom(12)
    name = 'h/' + secrets.token_hex(16) + '.bin'
    body = dict(v=1, made=dt.datetime.now(dt.timezone.utc).isoformat(timespec='seconds'), items=records)
    with open(os.path.join(site, name), 'wb') as f:
        f.write(iv + AESGCM(key).encrypt(iv, json.dumps(body, ensure_ascii=False).encode(), None))
    index.setdefault('history', []).append(dict(d=max(r['date'] for r in records), h=name, k=b64(pub.encrypt(key, OAEP))))
    print(f'history: {len(records)} videos in {name}')

def probe(src):
    out = json.loads(subprocess.check_output(['ffprobe', '-v', 'error', '-show_entries',
                                              'format=duration,size:stream=codec_type,codec_name,width,height',
                                              '-of', 'json', src]))
    streams = {s['codec_type']: s for s in out['streams']}
    return float(out['format']['duration']), int(out['format']['size']), streams


def shrink(src, dst):
    """Prepare a file for upload. A file that is already H.264 + AAC, 1080x1920 and at most TARGET_MB
    is only remuxed (moov moved to the front), so the picture is not encoded a second time.
    Anything else is re-encoded once: 1080x1920 H.264 + AAC, bitrate picked to land near TARGET_MB
    (capped at 4.5 Mbps). Returns a short note for the log."""
    dur, size, st = probe(src)
    v, au = st.get('video', {}), st.get('audio', {})
    if (size <= TARGET_MB * 1024 * 1024 and v.get('codec_name') == 'h264' and au.get('codec_name') == 'aac'
            and (v.get('width'), v.get('height')) == (1080, 1920)):
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', src, '-c', 'copy', '-movflags', '+faststart', dst], check=True)
        return 'copied, no re-encode'
    kbps = int(min(4500, TARGET_MB * 8 * 1024 / dur - 128))
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', src, '-c:v', 'libx264', '-preset', 'veryfast',
                    '-b:v', f'{kbps}k', '-maxrate', f'{int(kbps * 1.4)}k', '-bufsize', f'{kbps * 2}k',
                    '-vf', 'scale=1080:1920:force_original_aspect_ratio=decrease,pad=1080:1920:(ow-iw)/2:(oh-ih)/2',
                    '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '128k', '-movflags', '+faststart', dst],
                   check=True)
    return f're-encoded at {kbps} kbps'



def seal(site, sub, data):
    """Write one encrypted file; returns what the page needs to open it."""
    key, iv = AESGCM.generate_key(256), os.urandom(12)
    name = f'{sub}/{secrets.token_hex(16)}.bin'
    os.makedirs(os.path.join(site, sub), exist_ok=True)
    with open(os.path.join(site, name), 'wb') as f:
        f.write(AESGCM(key).encrypt(iv, data, None))
    return dict(f=name, k=b64(key), iv=b64(iv), size=len(data))


def ident(r):
    return hashlib.sha256(f"{r['date']}|{r['story']}|{r['ep']}|{r['lang']}".encode()).hexdigest()[:20]


def add_thumb(site, index, record, jpg, small=True):
    """The cover: the full picture for Instagram, and (small) the copy the page shows in place of a frame of the video."""
    data = open(jpg, 'rb').read(); w, h = map(int, subprocess.check_output(
        ['ffprobe', '-v', 'error', '-show_entries', 'stream=width,height', '-of', 'csv=p=0', jpg], text=True).strip().split(',')[:2])
    if data[:2] != b'\xff\xd8' or (w, h) != (1080, 1920) or len(data) > 8e6:   # Instagram: JPEG, 9:16, at most 8 MB
        raise SystemExit(f'cover {jpg}: needs a JPEG of 1080x1920 under 8 MB, is {w}x{h}, {len(data) / 1e6:.1f} MB')
    record['thumb'] = seal(site, 't', data); i = ident(record)
    index['thumbs'] = [x for x in index.get('thumbs', []) if x['id'] != i] + [dict(id=i, d=record['date'], f=[record['thumb']['f']])]
    if small:
        record['cover'] = seal(site, 'w', cover_copy(jpg))
        for x in index.setdefault('small', []):
            if x['id'] == i:
                x['f'] = x['f'][:-1] + [record['cover']['f']]; break   # f = [video, cover]
        else:
            index['small'].append(dict(id=i, d=record['date'], f=[record['cover']['f']]))


def cover_copy(jpg):
    return subprocess.check_output(['ffmpeg', '-v', 'error', '-i', jpg, '-frames:v', '1', '-vf', 'scale=432:768:flags=area', '-q:v', '4', '-f', 'image2pipe', '-c:v', 'mjpeg', '-'])


def add_small(site, index, record, src, thumb=None):
    """The watch copy and the cover picture for the dashboard's person tabs. The cover is the thumbnail; without one, a frame of the video."""
    with tempfile.TemporaryDirectory() as tmp:
        mp4, jpg = os.path.join(tmp, 's.mp4'), os.path.join(tmp, 's.jpg')
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', src, '-vf', 'scale=432:768:flags=area,hqdn3d=2:1.5:5:5',
                        '-c:v', 'libx264', '-preset', 'medium', '-crf', '29', '-maxrate', '250k', '-bufsize', '1500k',
                        '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-ac', '1', '-b:a', '48k', '-movflags', '+faststart', mp4], check=True)
        dur = probe(mp4)[0]
        if thumb:
            open(jpg, 'wb').write(cover_copy(thumb))
        else:
            subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', str(min(COVER_AT, dur / 2)), '-i', src, '-frames:v', '1',
                            '-vf', 'scale=432:768:flags=area', '-q:v', '6', jpg], check=True)
        record['small'] = dict(seal(site, 'w', open(mp4, 'rb').read()), dur=round(dur, 1))
        record['cover'] = seal(site, 'w', open(jpg, 'rb').read())
    index['small'] = [x for x in index.get('small', []) if x['id'] != ident(record)]
    index['small'].append(dict(id=ident(record), d=record['date'], f=[record['small']['f'], record['cover']['f']]))
    return record['small']['size']


def keep_space(site, index):
    """Stay under SITE_MB: oldest full files first (not the last 2 days or later), then the oldest watch copies (their covers stay)."""
    size = lambda f: os.path.getsize(os.path.join(site, f)) if os.path.exists(os.path.join(site, f)) else 0
    index.setdefault('small', [])
    total = sum(size(x['v']) + size(x['e']) for x in index['entries']) + sum(size(f) for x in index['small'] + index.get('thumbs', []) for f in x['f'])
    recent = (dt.date.today() - dt.timedelta(days=2)).isoformat()
    for old in sorted((x for x in index['entries'] if x['d'] < recent), key=lambda x: x['d']):
        if total <= SITE_MB * 1e6:
            break
        total -= size(old['v']) + size(old['e']); index['entries'].remove(old); print('space: full file dropped', old['id'])
    for old in sorted((x for x in index['small'] if len(x['f']) > 1), key=lambda x: x['d']):   # f = [video, cover]; the cover stays
        if total <= SITE_MB * 1e6:
            break
        total -= size(old['f'][0]); old['f'] = old['f'][1:]; print('space: watch copy dropped', old['d'])
    print(f"site: {total / 1e6:.0f} MB, {sum(len(x['f']) > 1 for x in index['small'])} watch copies")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('site'); ap.add_argument('pubkey'); ap.add_argument('items')
    ap.add_argument('--keep-days', type=int, default=5)
    ap.add_argument('--history-only', action='store_true', help='only add a history record (items need no video)')
    ap.add_argument('--thumbs-only', action='store_true', help='only add or replace the covers of episodes already on the site')
    a = ap.parse_args()
    pub = serialization.load_pem_public_key(open(a.pubkey, 'rb').read())
    os.makedirs(os.path.join(a.site, 'v'), exist_ok=True)
    os.makedirs(os.path.join(a.site, 'e'), exist_ok=True)
    idx_path = os.path.join(a.site, 'index.json')
    index = json.load(open(idx_path)) if os.path.exists(idx_path) else {'v': 1, 'entries': []}
    items = json.load(open(a.items))
    if a.thumbs_only:
        records = []
        for it in items:
            r = dict(date=it['date'], story=story_of(it), ep=it['ep'], lang=str(it['lang']).upper())
            if not any(x['id'] == ident(r) for x in index.get('small', [])):
                raise SystemExit(f'not on the site: {r}')
            add_thumb(a.site, index, r, it['thumb']); records.append(r)
        add_history(a.site, pub, index, records)
        return finish(a, index, idx_path)
    tmp = tempfile.mkdtemp()
    records = [dict(date=it['date'], series=it['series'], arc=it.get('arc', ''), story=story_of(it), ep=it['ep'],
                    lang=str(it['lang']).upper(), title=it.get('title', ''),
                    text='\n\n'.join(x for x in (it.get('caption', ''), it.get('hashtags', ''), it.get('next', '')) if x))
               for it in items]
    for it in items:
        it['lang'] = str(it['lang']).upper()   # one spelling, so a re-publish replaces the same entry
    for it in items:   # the post text order (2026-12-19): caption (story + Watch + Sources), hashtags, Next
        tags = it.get('hashtags', '').split()
        first = '#HistoriaRealCorea' if 'Historia' in it['series'] else '#TrueStoryKorea'
        if not (5 <= len(tags) <= 8) or (tags and tags[0] != first):
            print(f"WARNING {it['series']} Ep {it['ep']}: hashtags should be 5 to 8, {first} first: {' '.join(tags)}")
        if not it.get('next') and not a.history_only:
            print(f"WARNING {it['series']} Ep {it['ep']}: no 'next' (the Next:/Próximo: line that ends the post)")
        if not it.get('thumb') and not a.history_only:
            print(f"WARNING {it['series']} Ep {it['ep']}: no 'thumb' (every video needs its cover, see thumbs/README.md)")
    for it, rec in zip(items, records) if not a.history_only else []:
        ready = os.path.join(tmp, 'ready.mp4')
        how = shrink(it['video'], ready)
        data = open(ready, 'rb').read()
        watch = add_small(a.site, index, rec, it['video'], it.get('thumb'))
        if it.get('thumb'):
            add_thumb(a.site, index, rec, it['thumb'], small=False)
        vkey, viv = AESGCM.generate_key(256), os.urandom(12)
        vname = 'v/' + secrets.token_hex(16) + '.bin'
        with open(os.path.join(a.site, vname), 'wb') as f:
            f.write(AESGCM(vkey).encrypt(viv, data, None))
        arc = it.get('arc', '')
        fname = f"{it['series']}{' ' + arc if arc else ''} Ep {it['ep']} {it['lang']}.mp4"
        entry = dict(date=it['date'], series=it['series'], arc=arc, story=story_of(it), ep=it['ep'], lang=it['lang'],
                     title=it.get('title', ''), caption=it.get('caption', ''),
                     hashtags=it.get('hashtags', ''), next=it.get('next', ''), filename=fname,
                     video=dict(f=vname, k=b64(vkey), iv=b64(viv), size=len(data),
                                sha256=hashlib.sha256(data).hexdigest()))
        ekey, eiv = AESGCM.generate_key(256), os.urandom(12)
        ename = 'e/' + secrets.token_hex(16) + '.bin'
        with open(os.path.join(a.site, ename), 'wb') as f:
            f.write(eiv + AESGCM(ekey).encrypt(eiv, json.dumps(entry, ensure_ascii=False).encode(), None))
        key = f"{it['date']}|{it['series']}|{arc}|{it['ep']}|{it['lang']}"
        index['entries'] = [x for x in index['entries'] if x.get('id') != key]
        index['entries'].append(dict(id=key,
                                     d=it['date'], e=ename, v=vname, k=b64(pub.encrypt(ekey, OAEP))))
        print(f"added {fname}: {len(data)/1e6:.1f} MB ({how}), watch copy {watch/1e6:.1f} MB")
    add_history(a.site, pub, index, records)
    finish(a, index, idx_path)


def finish(a, index, idx_path):
    # retention: drop entries older than keep-days, and any file no entry uses
    cutoff = (dt.date.today() - dt.timedelta(days=a.keep_days)).isoformat()
    index['entries'] = [x for x in index['entries'] if x['d'] >= cutoff]
    keep_space(a.site, index)
    used = {x['e'] for x in index['entries']} | {x['v'] for x in index['entries']} | {f for x in index['small'] + index.get('thumbs', []) for f in x['f']}
    for sub in ('v', 'e', 'w', 't'):
        for n in os.listdir(os.path.join(a.site, sub)) if os.path.isdir(os.path.join(a.site, sub)) else []:
            if f'{sub}/{n}' not in used:
                os.remove(os.path.join(a.site, sub, n)); print('removed', f'{sub}/{n}')
    index['updated'] = dt.datetime.now(dt.timezone.utc).isoformat(timespec='seconds')
    json.dump(index, open(idx_path, 'w'), indent=0)
    print('entries', len(index['entries']), '| covers', len(index.get('thumbs', [])))

if __name__ == '__main__':
    main()
