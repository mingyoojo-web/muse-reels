"""Change the muse site passcode without touching any video: re-locks the same private key.
Usage: python3 change_passcode.py SITE_DIR OLD_PASSCODE [NEW_PASSCODE]  (prints the new passcode)"""
import base64, json, os, secrets, sys
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
d = lambda s: base64.b64decode(s)
e = lambda b: base64.b64encode(b).decode()
site, old = sys.argv[1], sys.argv[2]
new = sys.argv[3] if len(sys.argv) > 3 else 'muse-' + secrets.token_urlsafe(18)
v = json.load(open(os.path.join(site, 'vault.json')))
kek = PBKDF2HMAC(hashes.SHA256(), 32, d(v['salt']), v['iter']).derive(old.encode())
der = AESGCM(kek).decrypt(d(v['iv']), d(v['ct']), None)
salt, iv = os.urandom(16), os.urandom(12)
kek = PBKDF2HMAC(hashes.SHA256(), 32, salt, v['iter']).derive(new.encode())
v.update(salt=e(salt), iv=e(iv), ct=e(AESGCM(kek).encrypt(iv, der, None)))
json.dump(v, open(os.path.join(site, 'vault.json'), 'w'))
print(new)
