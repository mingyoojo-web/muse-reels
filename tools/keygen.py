"""One-time: make the RSA key pair and the passcode vault for the muse site.
Writes site/vault.json (private key locked by the passcode) and engine/pubkey.pem.
Prints the passcode once. Never stores the passcode or the bare private key."""
import base64, json, os, secrets, sys
from cryptography.hazmat.primitives.asymmetric import rsa
from cryptography.hazmat.primitives import serialization, hashes
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC
from cryptography.hazmat.primitives.ciphers.aead import AESGCM

ITER = 600_000
b64 = lambda b: base64.b64encode(b).decode()

def main(site_dir, pub_path, passcode=None):
    passcode = passcode or ('muse-' + secrets.token_urlsafe(18))
    key = rsa.generate_private_key(public_exponent=65537, key_size=3072)
    der = key.private_bytes(serialization.Encoding.DER, serialization.PrivateFormat.PKCS8,
                            serialization.NoEncryption())
    salt, iv = os.urandom(16), os.urandom(12)
    kek = PBKDF2HMAC(hashes.SHA256(), 32, salt, ITER).derive(passcode.encode())
    ct = AESGCM(kek).encrypt(iv, der, None)
    vault = dict(v=1, kdf='PBKDF2-SHA256', iter=ITER, salt=b64(salt), iv=b64(iv), ct=b64(ct))
    with open(os.path.join(site_dir, 'vault.json'), 'w') as f:
        json.dump(vault, f)
    with open(pub_path, 'wb') as f:
        f.write(key.public_key().public_bytes(serialization.Encoding.PEM,
                                              serialization.PublicFormat.SubjectPublicKeyInfo))
    print(passcode)

if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2])
