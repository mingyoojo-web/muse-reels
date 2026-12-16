"""Add finished episodes to the muse site and drop old ones.

Usage: python3 publish_site.py SITE_DIR PUBKEY.pem ITEMS.json [--keep-days 5]
ITEMS.json: [{"date":"2026-12-16","series":"True Story Korea","arc":"Ahn Jung-geun","ep":4,"lang":"EN",
  "title":"...","caption":"...","hashtags":"#...","video":"/path/x.mp4"}, ...]
Only the public key is needed: each video and each entry gets its own random AES key,
which is wrapped with RSA-OAEP. index.json keeps only dates and file names in the clear."""
import argparse, base64, datetime as dt, hashlib, json, os, secrets, subprocess, sys, tempfile
from cryptography.hazmat.primitives import serialization, hashes
from cryptography.hazmat.primitives.asymmetric import padding
from cryptography.hazmat.primitives.ciphers.aead import AESGCM

b64 = lambda b: base64.b64encode(b).decode()
OAEP = padding.OAEP(mgf=padding.MGF1(hashes.SHA256()), algorithm=hashes.SHA256(), label=None)
TARGET_MB = 20  # well under GitHub's 100 MB file limit and quick to download

def shrink(src, dst):
    """Re-encode for upload in one pass: 1080x1920 30fps H.264 + AAC, moov at front,
    bitrate picked so the file lands near TARGET_MB (capped at 4.5 Mbps)."""
    dur = float(subprocess.check_output(['ffprobe', '-v', 'error', '-show_entries', 'format=duration',
                                         '-of', 'csv=p=0', src]).decode())
    kbps = int(min(4500, TARGET_MB * 8 * 1024 / dur - 128))
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', src, '-c:v', 'libx264', '-preset', 'veryfast',
                    '-b:v', f'{kbps}k', '-maxrate', f'{int(kbps * 1.4)}k', '-bufsize', f'{kbps * 2}k',
                    '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '128k', '-movflags', '+faststart', dst],
                   check=True)
    return kbps

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('site'); ap.add_argument('pubkey'); ap.add_argument('items')
    ap.add_argument('--keep-days', type=int, default=5)
    a = ap.parse_args()
    pub = serialization.load_pem_public_key(open(a.pubkey, 'rb').read())
    os.makedirs(os.path.join(a.site, 'v'), exist_ok=True)
    os.makedirs(os.path.join(a.site, 'e'), exist_ok=True)
    idx_path = os.path.join(a.site, 'index.json')
    index = json.load(open(idx_path)) if os.path.exists(idx_path) else {'v': 1, 'entries': []}
    items = json.load(open(a.items))
    tmp = tempfile.mkdtemp()
    for it in items:
        small = os.path.join(tmp, 'small.mp4')
        kbps = shrink(it['video'], small)
        data = open(small, 'rb').read()
        vkey, viv = AESGCM.generate_key(256), os.urandom(12)
        vname = 'v/' + secrets.token_hex(16) + '.bin'
        with open(os.path.join(a.site, vname), 'wb') as f:
            f.write(AESGCM(vkey).encrypt(viv, data, None))
        arc = it.get('arc', '')
        fname = f"{it['series']}{' ' + arc if arc else ''} Ep {it['ep']} {it['lang']}.mp4"
        entry = dict(date=it['date'], series=it['series'], arc=arc, ep=it['ep'], lang=it['lang'],
                     title=it.get('title', ''), caption=it.get('caption', ''),
                     hashtags=it.get('hashtags', ''), filename=fname,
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
        print(f"added {fname}: {len(data)/1e6:.1f} MB ({kbps} kbps)")
    # retention: drop entries older than keep-days, and any file no entry uses
    cutoff = (dt.date.today() - dt.timedelta(days=a.keep_days)).isoformat()
    index['entries'] = [x for x in index['entries'] if x['d'] >= cutoff]
    used = {x['e'] for x in index['entries']} | {x['v'] for x in index['entries']}
    for sub in ('v', 'e'):
        for n in os.listdir(os.path.join(a.site, sub)):
            if f'{sub}/{n}' not in used:
                os.remove(os.path.join(a.site, sub, n)); print('removed', f'{sub}/{n}')
    index['updated'] = dt.datetime.now(dt.timezone.utc).isoformat(timespec='seconds')
    json.dump(index, open(idx_path, 'w'), indent=0)
    print('entries', len(index['entries']))

if __name__ == '__main__':
    main()
