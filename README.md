# 🔐 Secure User Authentication System — Internee.pk Internship

**Author:** Hooria Noor
**Task:** Build a secure user authentication system to protect sensitive user data using modern security practices.

> ⚠️ Built and tested locally with **fake user data** generated from [Mockaroo](https://www.mockaroo.com). No real user data was used — the "staging database" is simulated, which is the safe, standard way to prototype an auth system.

---

## 🎯 Objective
Strengthen user authentication and data security by combining four industry-standard layers of protection, so a user stays safe even if one layer fails.

## 🛡️ The security layers

| Layer | What it does | Why it matters |
|---|---|---|
| **Password Hashing** 🌀 | Passwords stored as one-way `scrypt` hashes (with salt) | Even if the database leaks, real passwords can't be recovered |
| **AES-256 Encryption** 🔒 | Sensitive data (phone numbers) encrypted with AES-256-GCM | Stolen data is unreadable without the secret key |
| **2FA (Google Authenticator)** 🔢 | A 6-digit time-based code (TOTP) after the password | A stolen password alone isn't enough to log in |
| **OAuth 2.0 (Login with Google)** 🌐 | "Sign in with Google" — Google verifies the user | Fewer passwords stored = fewer passwords to leak |

## 🔑 Hashing vs Encryption — the key design choice
- **Passwords are hashed** (one-way) because they only ever need to be *verified*, never read back. Even the system can't recover them.
- **Phone numbers are encrypted** (two-way) because they may need to be *displayed* later, so they must be reversible with a secret key.

Using the wrong one — e.g. hashing a phone number — would make it permanently unreadable. Choosing correctly is part of the security design.

## 🧰 Tech stack
- **Python + Flask** — web framework and app logic
- **Werkzeug** — password hashing (`scrypt` + salt)
- **cryptography** — AES-256-GCM encryption
- **PyOTP** — TOTP 2FA codes (Google Authenticator)
- **qrcode** — generates the QR code to enrol a device
- **Authlib + python-dotenv** — Google OAuth 2.0 + secret management
- **Mockaroo** — fake user dataset (100 users)

## 🔄 How login works

**Standard login (two guards):**
1. User enters email + password → checked against the stored **hash**
2. Redirected to the **2FA page** → scans QR / enters the 6-digit code → verified with PyOTP
3. Access granted → **dashboard** loads and **decrypts** the phone number for display

**Google login (OAuth):**
1. User clicks **Continue with Google** → redirected to Google
2. Google verifies the user and sends them back to `/auth/callback`
3. The app trusts Google's verification → dashboard (password + 2FA skipped, since Google already authenticated them)

## 📁 Project structure
```
secure-auth-internee/
├── app.py                  # Main Flask app — all routes & login logic
├── crypto_utils.py         # AES-256 encrypt / decrypt helpers
├── secure_setup.py         # One-time script: hashes passwords + encrypts phones + adds 2FA secrets
├── users.csv               # Raw fake data from Mockaroo (the insecure "before")
├── users_secure.csv        # Secured data (hashed + encrypted + 2FA secrets)
├── templates/
│   ├── login.html          # Login page (password + Google button)
│   ├── twofa.html          # 2FA page with QR code + code input
│   └── dashboard.html      # Logged-in view (shows decrypted data)
├── .env                    # Secret keys (NOT committed)
├── .gitignore              # Keeps secrets & venv out of GitHub
└── requirements.txt        # Python dependencies
```

## ▶️ How to run it
```bash
# 1. Create & activate a virtual environment
python -m venv venv
venv\Scripts\activate        # Windows
# source venv/bin/activate   # macOS/Linux

# 2. Install dependencies
pip install -r requirements.txt

# 3. Generate the secured database
python secure_setup.py

# 4. Run the app
python app.py
```
Then open **http://127.0.0.1:5000/login**

> You must add your own Google OAuth keys to a `.env` file (see `.env.example`) for the Google login to work.

## 🔒 Security notes
- Secrets (Google keys, AES key) live in `.env` and `secret.key`, both excluded from GitHub via `.gitignore` — never commit secrets.
- Passwords are **salted + hashed**, so identical passwords produce different hashes (blocks rainbow-table attacks).
- AES-256-GCM is **authenticated encryption** — it also detects if the ciphertext was tampered with.
- Each encrypted value uses a fresh random **nonce**, so encrypting the same value twice yields different output.

## 🎓 What I learned
- The difference between **hashing** (one-way, for passwords) and **encryption** (two-way, for recoverable data)
- How **TOTP 2FA** works — a shared secret + the current time generate the same code on both sides, without ever sending it over the network
- How **OAuth 2.0** lets an app delegate authentication to Google using a client ID/secret and a strict redirect URI
- Why secrets belong in environment variables, not in source code
