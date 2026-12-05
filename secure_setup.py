import csv
from werkzeug.security import generate_password_hash
from crypto_utils import encrypt
import pyotp

users = []
with open("users.csv", newline="", encoding="utf-8") as f:
    for row in csv.DictReader(f):
        users.append(row)

for user in users:
    user["password"] = generate_password_hash(user["password"])  # hash password
    user["phone"] = encrypt(user["phone"])                       # AES-256 encrypt phone
    user["totp_secret"] = pyotp.random_base32()                  # 🔢 2FA secret

with open("users_secure.csv", "w", newline="", encoding="utf-8") as f:
    writer = csv.DictWriter(f, fieldnames=["id","first_name","last_name","email","password","phone","totp_secret"])
    writer.writeheader()
    writer.writerows(users)

print(f"✅ Secured {len(users)} users → hashed + encrypted + 2FA secrets added")