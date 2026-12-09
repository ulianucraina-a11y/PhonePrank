
import os
import hmac
import time
from threading import Lock

from flask import (
    Flask,
    render_template_string,
    jsonify,
    request,
    session,
    redirect,
    url_for
)

app = Flask(__name__)

# Render Environment Variables
app.secret_key = os.environ.get("SECRET_KEY")
PANEL_PASSWORD = os.environ.get("PANEL_PASSWORD")

if not app.secret_key or not PANEL_PASSWORD:
    raise RuntimeError(
        "Не заданы SECRET_KEY и PANEL_PASSWORD в Render"
    )

app.config.update(
    SESSION_COOKIE_HTTPONLY=True,
    SESSION_COOKIE_SECURE=True,
    SESSION_COOKIE_SAMESITE="Lax",
    PERMANENT_SESSION_LIFETIME=3600
)

# Общая информация о демонстрации
state = {
    "connected": False,
    "event_id": 0,
    "updated_at": 0
}

lock = Lock()


FRIEND_PAGE = """
<!DOCTYPE html>
<html lang="ru">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>TikTok</title>

<style>
* { box-sizing: border-box; }

body {
    margin: 0;
    background: #000;
    color: #00ff41;
    font-family: Consolas, monospace;
    overflow: hidden;
}

#startPage {
    height: 100vh;
    display: flex;
    flex-direction: column;
    align-items: center;
    justify-content: center;
    background: #080808;
    color: white;
    font-family: Arial;
    padding: 20px;
    text-align: center;
}

.logo {
    font-size: 42px;
    font-weight: bold;
}

.preview {
    width: 100%;
    max-width: 350px;
    height: 250px;
    background: #171717;
    display: flex;
    align-items: center;
    justify-content: center;
    margin: 25px 0;
    border-radius: 12px;
}

button {
    padding: 17px;
    width: 100%;
    max-width: 350px;
    background: #fe2c55;
    border: 0;
    border-radius: 8px;
    color: white;
    font-size: 17px;
    cursor: pointer;
}

#terminal {
    display: none;
    height: 100vh;
    padding: 18px;
    background: #000;
    overflow: hidden;
    position: relative;
}

.header {
    border-bottom: 1px solid #00ff41;
    padding-bottom: 12px;
    margin-bottom: 15px;
    display: flex;
    justify-content: space-between;
    font-size: 13px;
}

#logs {
    font-size: 13px;
    line-height: 1.65;
    overflow: hidden;
    overflow-wrap: anywhere;
}

.line {
    animation: appear .25s ease;
    text-shadow: 0 0 7px #00ff41;
}

@keyframes appear {
    from {
        opacity: 0;
        transform: translateY(8px);
    }
    to {
        opacity: 1;
        transform: translateY(0);
    }
}

.status {
    position: absolute;
    bottom: 15px;
    left: 18px;
    right: 18px;
    border-top: 1px solid #006b20;
    padding-top: 10px;
    font-size: 12px;
    background: #000;
}

#screamer {
    display: none;
    position: fixed;
    inset: 0;
    background: black;
    z-index: 100;
    align-items: center;
    justify-content: center;
}

#screamer img {
    width: 100%;
    height: 100%;
    object-fit: contain;
}

#finish {
    display: none;
    position: fixed;
    inset: 0;
    z-index: 110;
    background: #000;
    color: #00ff41;
    align-items: center;
    justify-content: center;
    flex-direction: column;
    text-align: center;
    font-family: Consolas, monospace;
    padding: 25px;
}

#finish button {
    background: #006b20;
    margin-top: 20px;
}
</style>
</head>

<body>

<div id="startPage">
    <div class="logo">TikTok</div>

    <div class="preview">
        VIDEO PREVIEW
    </div>

    <p>Нажми ниже, чтобы открыть видео</p>

    <button onclick="startTerminal()">
        Открыть в TikTok
    </button>
</div>

<div id="terminal">

    <div class="header">
        <span>ROOT TERMINAL</span>
        <span>SYSTEM ONLINE</span>
    </div>

    <div id="logs"></div>

    <div class="status">
        CONNECTION: ACTIVE<br>
        MODE: VISUAL DEMONSTRATION<br>
        WAITING FOR COMMAND...
    </div>

</div>

<div id="screamer">
    <img src="/static/screamer.png" alt="Скример">
</div>

<div id="finish">
    <h1>PROCESS FINISHED</h1>
    <p>Это был розыгрыш.</p>
    <p>Никакого доступа к телефону не было.</p>
    <button onclick="location.reload()">ЗАКРЫТЬ</button>
</div>

<audio id="scareSound"
       src="/static/screamer.mp3"
       preload="auto"></audio>

<script>
let connected = false;
let lastEvent = 0;
let logTimer = null;
let commandTimer = null;
let heartbeatTimer = null;
let finished = false;

const logs = document.getElementById("logs");

const fakeLogs = [
    "[SYSTEM] Initializing visual terminal...",
    "[NETWORK] Preparing demonstration...",
    "[SYSTEM] Loading interface modules...",
    "[CHECK] Browser session detected.",
    "[CHECK] Display connection active.",
    "[SYSTEM] Starting diagnostic sequence...",
    "[ACCESS] Visual session initialized.",
    "[NETWORK] Connection status: ACTIVE",
    "[SYSTEM] Loading encrypted interface...",
    "[PROCESS] Running visual simulation...",
    "[SYSTEM] Waiting for remote command...",
    "[STATUS] Everything is ready."
];

function addLog(text) {
    const line = document.createElement("div");
    line.className = "line";
    line.innerText = "> " + text;

    logs.appendChild(line);

    while (logs.children.length > 45) {
        logs.removeChild(logs.firstChild);
    }
}

async function startTerminal() {
    if (connected) return;

    connected = true;

    document.getElementById("startPage").style.display = "none";
    document.getElementById("terminal").style.display = "block";

    addLog("BOOTING SYSTEM...");
    addLog("VISUAL DEMONSTRATION STARTED");

    let i = 0;

    logTimer = setInterval(() => {
        if (finished) return;

        addLog(fakeLogs[i % fakeLogs.length]);
        i++;
    }, 1100);

    try {
        // Подключаем страницу телефона к серверу.
        const response = await fetch("/api/connect", {
            method: "POST"
        });

        if (!response.ok) {
            throw new Error("Connection failed");
        }

        const data = await response.json();

        // Запоминаем номер последней команды,
        // чтобы не запускать старый эффект.
        lastEvent = data.event_id;

        addLog("CONNECTION ESTABLISHED");
        addLog("WAITING FOR COMMAND...");

        // Проверяем новые команды.
        commandTimer = setInterval(checkCommand, 700);

        // Обновляем время активности подключения.
        heartbeatTimer = setInterval(sendHeartbeat, 10000);

    } catch (error) {
        addLog("SERVER CONNECTION ERROR");
        console.log(error);
    }
}

async function sendHeartbeat() {
    if (!connected || finished) return;

    try {
        await fetch("/api/connect", {
            method: "POST"
        });
    } catch (error) {
        console.log("Heartbeat retry...");
    }
}

async function checkCommand() {
    if (!connected || finished) return;

    try {
        const response = await fetch("/api/status", {
            cache: "no-store"
        });

        if (!response.ok) {
            throw new Error("Status request failed");
        }

        const data = await response.json();

        if (data.event_id > lastEvent) {
            lastEvent = data.event_id;
            playScreamer();
        }

    } catch (error) {
        console.log("Connection retry...");
    }
}

function playScreamer() {
    if (finished) return;

    finished = true;

    clearInterval(logTimer);
    clearInterval(commandTimer);
    clearInterval(heartbeatTimer);

    document.getElementById("terminal").style.display = "none";

    const screen = document.getElementById("screamer");
    const audio = document.getElementById("scareSound");

    screen.style.display = "flex";

    audio.currentTime = 0;
    audio.muted = false;

    audio.play().catch(error => {
        console.log("Audio playback blocked:", error);
    });

    setTimeout(() => {
        audio.pause();
        audio.currentTime = 0;

        screen.style.display = "none";

        document.getElementById("finish").style.display = "flex";
    }, 3500);
}

</script>

</body>
</html>
"""


CONTROL_PAGE = """
<!DOCTYPE html>
<html lang="ru">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1">

<title>Root Control</title>

<style>
body {
    margin: 0;
    background: #000;
    color: #00ff41;
    font-family: Consolas, monospace;
    padding: 20px;
}

.container {
    max-width: 500px;
    margin: 60px auto;
    padding: 25px;
    border: 1px solid #00ff41;
    background: #050b05;
    box-shadow: 0 0 20px #003b10;
}

h1 {
    text-shadow: 0 0 10px #00ff41;
}

#status {
    padding: 15px;
    border: 1px solid #006b20;
    margin: 25px 0;
}

button {
    width: 100%;
    padding: 18px;
    background: #003b10;
    border: 1px solid #00ff41;
    color: #00ff41;
    font-family: Consolas;
    font-size: 17px;
    cursor: pointer;
}

button:hover {
    background: #006b20;
}

.logout {
    display: block;
    color: #00ff41;
    margin-top: 20px;
}
</style>
</head>

<body>

<div class="container">

<h1>ROOT CONTROL PANEL</h1>

<p>REMOTE VISUAL TERMINAL</p>

<div id="status">
    STATUS: WAITING...
</div>

<button onclick="launch()">
    EXECUTE SCREAMER
</button>

<a class="logout" href="/logout">LOGOUT</a>

</div>

<script>

async function updateStatus() {
    try {
        const response = await fetch("/api/admin-status", {
            cache: "no-store"
        });

        if (response.status === 401) {
            location.href = "/control";
            return;
        }

        const data = await response.json();

        document.getElementById("status").innerText =
            data.connected
            ? "STATUS: TERMINAL CONNECTED"
            : "STATUS: WAITING FOR CONNECTION";

    } catch (error) {
        document.getElementById("status").innerText =
            "STATUS: CONNECTION ERROR";
    }
}

async function launch() {
    try {
        const response = await fetch("/api/screamer", {
            method: "POST"
        });

        const data = await response.json();

        if (!response.ok) {
            alert(data.error || "Command failed");
            return;
        }

        alert("COMMAND SENT");

    } catch (error) {
        alert("Connection error");
    }
}

setInterval(updateStatus, 1500);
updateStatus();

</script>

</body>
</html>
"""


LOGIN_PAGE = """
<!DOCTYPE html>
<html lang="ru">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Authorization</title>

<style>
body {
    background: #000;
    color: #00ff41;
    font-family: Consolas, monospace;
    display: flex;
    justify-content: center;
    align-items: center;
    min-height: 100vh;
    margin: 0;
}

form {
    border: 1px solid #00ff41;
    padding: 30px;
    width: 280px;
}

input, button {
    box-sizing: border-box;
    width: 100%;
    padding: 13px;
    margin-top: 15px;
    background: #050b05;
    border: 1px solid #00ff41;
    color: #00ff41;
}

button {
    cursor: pointer;
}
</style>
</head>

<body>

<form method="POST">
    <h2>ROOT LOGIN</h2>

    <input
        type="password"
        name="password"
        placeholder="Enter password"
        required
    >

    <button type="submit">AUTHORIZE</button>

    {% if error %}
    <p>ACCESS DENIED</p>
    {% endif %}
</form>

</body>
</html>
"""


@app.after_request
def add_no_cache_headers(response):
    response.headers["Cache-Control"] = "no-store"
    return response


@app.route("/")
def home():
    return render_template_string(FRIEND_PAGE)


@app.route("/control", methods=["GET", "POST"])
def control():
    if session.get("authorized"):
        return render_template_string(CONTROL_PAGE)

    if request.method == "POST":
        password = request.form.get("password", "")

        if hmac.compare_digest(password, PANEL_PASSWORD):
            session["authorized"] = True
            session.permanent = True
            return redirect(url_for("control"))

        return render_template_string(LOGIN_PAGE, error=True)

    return render_template_string(LOGIN_PAGE, error=False)


@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("control"))


# Телефон подключается к демонстрации.
# Возвращаем текущий номер события для синхронизации.
@app.route("/api/connect", methods=["POST"])
def connect():
    with lock:
        state["connected"] = True
        state["updated_at"] = time.time()

        current_event = state["event_id"]

    return jsonify({
        "success": True,
        "event_id": current_event
    })


# Публичный маршрут для телефона.
# Возвращает только номер команды и статус подключения.
@app.route("/api/status")
def status():
    with lock:
        connected_now = (
            state["connected"]
            and time.time() - state["updated_at"] < 30
        )

        return jsonify({
            "connected": connected_now,
            "event_id": state["event_id"]
        })


# Приватный статус панели управления.
@app.route("/api/admin-status")
def admin_status():
    if not session.get("authorized"):
        return jsonify({"error": "Unauthorized"}), 401

    with lock:
        connected_now = (
            state["connected"]
            and time.time() - state["updated_at"] < 30
        )

        return jsonify({
            "connected": connected_now,
            "event_id": state["event_id"]
        })


# Только авторизованный пользователь может запустить эффект.
@app.route("/api/screamer", methods=["POST"])
def screamer():
    if not session.get("authorized"):
        return jsonify({"error": "Unauthorized"}), 401

    with lock:
        connected_now = (
            state["connected"]
            and time.time() - state["updated_at"] < 30
        )

        if not connected_now:
            return jsonify({
                "error": "Телефон не подключен к демонстрации"
            }), 400

        state["event_id"] += 1

    return jsonify({
        "success": True,
        "event_id": state["event_id"]
    })


if __name__ == "__main__":
    print("ROOT TERMINAL STARTED")
    app.run(
        host="0.0.0.0",
        port=5000,
        debug=False
    )
