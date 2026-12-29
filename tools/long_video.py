"""Put a long YouTube film on the site (tab "유튜브 (YouTube)").

Usage: python3 long_video.py SITE_DIR LONG_DIR PUBKEY.pem META.json
SITE_DIR is a clone of branch main, LONG_DIR a clone (or worktree) of branch `long`. The film itself is too big for GitHub Pages
(1 GB for the whole site, 100 MB per file), so it is cut into encrypted parts of PART_MB on branch `long`; the page loads them from
raw.githubusercontent.com and joins them in the browser. Thumbnails, subtitles and all texts go on main in y/*.bin, encrypted too.
META.json: {"id","story","lang","date","title","other_titles":[],"description","tags","comment","settings":[["label","value"],...],
  "videos":[{"label","note","file","light":false}], "thumbs":["a.jpg",...], "srt":"x.srt"}   the first thumbnail is the recommended one
Same id again = the film is replaced. Commit and push both branches afterwards, `long` first."""
import base64, datetime as dt, hashlib, json, os, secrets, subprocess, sys
from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from insights import seal

PART_MB = 48
RAW = 'https://raw.githubusercontent.com/mingyoojo-web/muse-reels/long/'
b64 = lambda b: base64.b64encode(b).decode()


def put(folder, data):
    key, iv, name = AESGCM.generate_key(256), os.urandom(12), f'y/{secrets.token_hex(16)}.bin'
    os.makedirs(os.path.join(folder, 'y'), exist_ok=True)
    with open(os.path.join(folder, name), 'wb') as f:
        f.write(AESGCM(key).encrypt(iv, data, None))
    return dict(f=name, k=b64(key), iv=b64(iv), size=len(data))


def main():
    site, long, pub, meta = sys.argv[1:5]
    pub = serialization.load_pem_public_key(open(pub, 'rb').read()); m = json.load(open(meta, encoding='utf-8'))
    path = os.path.join(site, 'index.json'); index = json.load(open(path))
    assert len(m['title']) <= 100 and len(m['description']) <= 5000 and '<' not in m['description'] + m['title'], 'YouTube: title 100, description 5000 characters, no < >'
    assert len(m['tags']) <= 500, 'YouTube: 500 characters of tags'
    old = next((x for x in index.get('long', []) if x['id'] == m['id']), None)
    rec = {k: m[k] for k in ('id', 'story', 'lang', 'date', 'title', 'other_titles', 'description', 'tags', 'comment', 'settings')}
    rec['videos'], mine, theirs = [], [], []
    for v in m['videos']:
        p = json.loads(subprocess.check_output(['ffprobe', '-v', 'error', '-show_entries', 'format=duration:stream=width,height', '-of', 'json', v['file']]))
        parts, h = [], hashlib.sha256()
        with open(v['file'], 'rb') as f:
            while data := f.read(PART_MB << 20):
                h.update(data); x = put(long, data); theirs.append(x['f']); x['f'] = RAW + x['f']; parts.append(x)
        rec['videos'].append(dict(label=v['label'], note=v.get('note', ''), light=bool(v.get('light')), name=os.path.basename(v['file']), size=sum(x['size'] for x in parts),
                                  dur=round(float(p['format']['duration']), 1), sha256=h.hexdigest(), parts=parts))
        print(v['label'], len(parts), 'parts', rec['videos'][-1]['size'])
    rec['thumbs'] = []
    for t in m['thumbs']:
        data = open(t, 'rb').read(); assert data[:2] == b'\xff\xd8' and len(data) < 2e6, 'YouTube: a thumbnail is a JPEG under 2 MB'
        rec['thumbs'].append(dict(put(site, data), name=os.path.basename(t))); mine.append(rec['thumbs'][-1]['f'])
    rec['srt'] = dict(put(site, open(m['srt'], 'rb').read()), name=os.path.basename(m['srt'])); mine.append(rec['srt']['f'])
    s = seal(site, pub, 'y', rec); mine.append(s['h'])
    index['long'] = [x for x in index.get('long', []) if x is not old] + [dict(id=m['id'], d=m['date'], **s, main=mine, long=theirs)]
    for folder, k in ((site, 'main'), (long, 'long')):
        for f in (old or {}).get(k, []):
            if os.path.exists(os.path.join(folder, f)):
                os.remove(os.path.join(folder, f))
    index['updated'] = dt.datetime.now(dt.timezone.utc).isoformat(timespec='seconds')
    json.dump(index, open(path, 'w'), indent=0)


if __name__ == '__main__':
    main()
