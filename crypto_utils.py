import os, base64
from cryptography.hazmat.primitives.ciphers.aead import AESGCM

KEY_FILE = "secret.key"

# 🔑 Load the secret key, or make one if it doesn't exist
def load_key():
    if os.path.exists(KEY_FILE):
        with open(KEY_FILE, "rb") as f:
            return f.read()
    key = AESGCM.generate_key(bit_length=256)   # ← AES-256!
    with open(KEY_FILE, "wb") as f:
        f.write(key)
    return key

KEY = load_key()

# 🔒 Scramble text
def encrypt(text):
    aesgcm = AESGCM(KEY)
    nonce = os.urandom(12)                       # random "number used once"
    ciphertext = aesgcm.encrypt(nonce, text.encode(), None)
    return base64.b64encode(nonce + ciphertext).decode()

# 🔓 Unscramble text (needs the same key)
def decrypt(token):
    raw = base64.b64decode(token)
    nonce, ciphertext = raw[:12], raw[12:]
    aesgcm = AESGCM(KEY)
    return aesgcm.decrypt(nonce, ciphertext, None).decode()