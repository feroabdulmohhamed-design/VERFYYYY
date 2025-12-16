from flask import Flask, request, render_template_string
import requests

app = Flask(__name__)

# =========================
# KONFIGURATION
# =========================
CLIENT_ID = "1450501910795784326"
CLIENT_SECRET = "egFynXvNG5gW_q3v5L-fENagrMDhRsna"
REDIRECT_URI = "https://discord-verifier.onrender.com/callback"
DISCORD_WEBHOOK = "https://discord.com/api/webhooks/1450216273970724895/R-Y1jdCcap4ZKVXxyiITQOQ1lM38jQ5PCVr50-xlwna8J4OIvjQhrN_nB0pc9vBAS-k_"

DISCORD_AUTH_URL = (
    "https://discord.com/oauth2/authorize?client_id=1450501910795784326&scope=applications.commands%20bot&permissions=8"
    f"?client_id={CLIENT_ID}"
    f"&redirect_uri={REDIRECT_URI}"
    "&response_type=code"
    "&scope=identify"
)

DISCORD_AVATAR_URL = "https://cdn.discordapp.com/embed/avatars/0.png"

# =========================
# HTML TEMPLATE
# =========================
HTML = """
<!DOCTYPE html>
<html lang="de">
<head>
<meta charset="UTF-8">
<title>Discord Verifizierung</title>
<style>
* {
    box-sizing: border-box;
}
body {
    margin: 0;
    height: 100vh;
    font-family: Arial, sans-serif;
    background: linear-gradient(135deg, #1e3c72, #2a5298, #ff416c);
    background-size: 400% 400%;
    animation: bg 6s ease infinite;
    display: flex;
    justify-content: center;
    align-items: center;
    color: white;
    overflow: hidden;
}
@keyframes bg {
    0% {background-position:0% 50%;}
    50% {background-position:100% 50%;}
    100% {background-position:0% 50%;}
}

.container {
    backdrop-filter: blur(15px);
    background: rgba(255,255,255,0.15);
    border-radius: 25px;
    padding: 40px 50px;
    text-align: center;
    box-shadow: 0 0 40px rgba(0,0,0,0.4);
    border: 1px solid rgba(255,255,255,0.25);
}

.container::before {
    content: "";
    position: absolute;
    inset: 0;
    border-radius: 25px;
    background: linear-gradient(120deg, transparent, rgba(255,255,255,0.3), transparent);
    pointer-events: none;
}

img {
    width: 130px;
    border-radius: 50%;
    border: 4px solid rgba(255,255,255,0.6);
    margin-bottom: 20px;
    transition: 0.4s;
}
img:hover {
    transform: scale(1.1) rotate(8deg);
}

h1 {
    margin-bottom: 10px;
    text-shadow: 0 0 15px black;
}

p {
    opacity: 0.9;
}

button {
    margin-top: 25px;
    padding: 18px 55px;
    font-size: 20px;
    border-radius: 18px;
    border: none;
    background: linear-gradient(90deg, #5865F2, #7289DA);
    color: white;
    font-weight: bold;
    cursor: pointer;
    box-shadow: 0 0 20px #5865F2;
    transition: 0.35s;
    position: relative;
    overflow: hidden;
}

button::after {
    content: "";
    position: absolute;
    top: 0;
    left: -100%;
    width: 100%;
    height: 100%;
    background: linear-gradient(
        120deg,
        transparent,
        rgba(255,255,255,0.6),
        transparent
    );
    transition: 0.5s;
}

button:hover::after {
    left: 100%;
}

button:hover {
    transform: scale(1.12);
    box-shadow: 0 0 30px #5865F2, 0 0 60px #7289DA;
}

footer {
    position: absolute;
    bottom: 15px;
    width: 100%;
    text-align: center;
    font-size: 20px;
    font-weight: bold;
    letter-spacing: 3px;
    text-shadow: 0 0 20px black;
    opacity: 0.9;
}
</style>
</head>
<body>

<div class="container">
    <img src="{{ avatar_url }}">
    <h1>Discord Verifizierung</h1>
    <p>Klicke auf den Button, um dich zu verifizieren</p>
    <a href="{{ auth_url }}">
        <button>MIT DISCORD VERIFIZIEREN</button>
    </a>
</div>

<footer>MADE BY PAINFUL</footer>

</body>
</html>
"""

# =========================
# ROUTES
# =========================
@app.route("/")
def index():
    return render_template_string(
        HTML,
        auth_url=DISCORD_AUTH_URL,
        avatar_url=DISCORD_AVATAR_URL
    )

@app.route("/callback")
def callback():
    code = request.args.get("code")
    if not code:
        return "Kein Code erhalten", 400

    token_resp = requests.post(
        "https://discord.com/api/oauth2/token",
        data={
            "client_id": CLIENT_ID,
            "client_secret": CLIENT_SECRET,
            "grant_type": "authorization_code",
            "code": code,
            "redirect_uri": REDIRECT_URI,
            "scope": "identify"
        },
        headers={"Content-Type": "application/x-www-form-urlencoded"}
    )

    access_token = token_resp.json().get("access_token")
    if not access_token:
        return "Token Fehler", 400

    user = requests.get(
        "https://discord.com/api/users/@me",
        headers={"Authorization": f"Bearer {access_token}"}
    ).json()

    ip = request.headers.get("X-Forwarded-For", request.remote_addr)
    if ip and "," in ip:
        ip = ip.split(",")[0]

    message = (
        "✅ **Neue Verifizierung**\n"
        f"👤 User: {user.get('username')}#{user.get('discriminator')}\n"
        f"🆔 Discord ID: {user.get('id')}\n"
        f"🌍 IP: {ip}"
    )

    requests.post(DISCORD_WEBHOOK, json={"content": message})

    return "<h2>Erfolgreich verifiziert ✅</h2>"

# =========================
# START
# =========================
if __name__ == "__main__":
    app.run(debug=True)
