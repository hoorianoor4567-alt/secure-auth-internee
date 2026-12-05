from flask import Flask, render_template, request, session, redirect, url_for
import csv, io, base64, os
import pyotp, qrcode
from werkzeug.security import check_password_hash
from crypto_utils import decrypt
from authlib.integrations.flask_client import OAuth
from dotenv import load_dotenv

load_dotenv()

app = Flask(__name__)
app.secret_key = os.getenv("FLASK_SECRET_KEY", "fallback-dev-key")

oauth = OAuth(app)
google = oauth.register(
    name="google",
    client_id=os.getenv("GOOGLE_CLIENT_ID"),
    client_secret=os.getenv("GOOGLE_CLIENT_SECRET"),
    server_metadata_url="https://accounts.google.com/.well-known/openid-configuration",
    client_kwargs={"scope": "openid email profile"},
)

def load_users():
    users = []
    with open("users_secure.csv", newline="", encoding="utf-8") as file:
        for row in csv.DictReader(file):
            users.append(row)
    return users

users = load_users()

def find_user(email):
    for user in users:
        if user["email"] == email:
            return user
    return None

def make_qr(email, secret):
    uri = pyotp.TOTP(secret).provisioning_uri(name=email, issuer_name="Secure Auth - Internee")
    img = qrcode.make(uri)
    buf = io.BytesIO()
    img.save(buf, format="PNG")
    return base64.b64encode(buf.getvalue()).decode()

@app.route("/")
def home():
    return f"<h1>🔐 Secure Auth</h1><p>Loaded {len(users)} users ✅</p><a href='/login'>Go to Login →</a>"

@app.route("/login", methods=["GET", "POST"])
def login():
    message = ""
    if request.method == "POST":
        email = request.form["email"]
        password = request.form["password"]
        user = find_user(email)
        if user and check_password_hash(user["password"], password):
            session["pending_email"] = email
            return redirect(url_for("two_factor"))
        message = "❌ Wrong email or password."
    return render_template("login.html", message=message)

@app.route("/2fa", methods=["GET", "POST"])
def two_factor():
    email = session.get("pending_email")
    if not email:
        return redirect(url_for("login"))
    user = find_user(email)
    secret = user["totp_secret"]
    if request.method == "POST":
        code = request.form["code"]
        if pyotp.TOTP(secret).verify(code):
            phone = decrypt(user["phone"])
            session.pop("pending_email", None)
            return render_template("dashboard.html", user=user, phone=phone)
        qr = make_qr(email, secret)
        return render_template("twofa.html", qr=qr, error="❌ Invalid code, try again.")
    qr = make_qr(email, secret)
    return render_template("twofa.html", qr=qr, error="")

@app.route("/login/google")
def login_google():
    redirect_uri = url_for("auth_callback", _external=True)
    return google.authorize_redirect(redirect_uri)

@app.route("/auth/callback")
def auth_callback():
    # If the user cancelled or denied on Google's screen, send them back to login
    if "error" in request.args:
        return redirect(url_for("login"))
    token = google.authorize_access_token()
    info = token.get("userinfo")
    guser = {
        "first_name": info.get("given_name", ""),
        "last_name": info.get("family_name", ""),
        "email": info.get("email", ""),
        "password": "(signed in with Google — no password stored)",
    }
    return render_template("dashboard.html", user=guser, phone="(not shared via Google)")
if __name__ == "__main__":
    app.run(debug=True)