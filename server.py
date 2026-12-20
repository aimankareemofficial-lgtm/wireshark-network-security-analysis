from http.server import BaseHTTPRequestHandler, HTTPServer
from http.cookies import SimpleCookie
from urllib.parse import parse_qs
import secrets
import html

HOST = "127.0.0.1"
PORT = 8081
SESSIONS = {}

class Handler(BaseHTTPRequestHandler):
    def send_page(self, status, body, headers=None):
        body_bytes = body.encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Content-Length", str(len(body_bytes)))
        for key, value in (headers or {}).items():
            self.send_header(key, value)
        self.end_headers()
        self.wfile.write(body_bytes)

    def do_GET(self):
        if self.path == "/":
            self.send_page(200, """<!doctype html><html><head><title>Local MITM Lab</title></head>
<body><h1>Local Security Lab</h1><p>Use only dummy credentials.</p>
<form method="POST" action="/login">
<label>Username <input name="username" value="demo_user"></label><br>
<label>Password <input name="password" type="password" value="demo_pass_123"></label><br>
<button type="submit">Log in</button></form></body></html>""")
            return

        if self.path == "/dashboard":
            cookie = SimpleCookie()
            cookie.load(self.headers.get("Cookie", ""))
            sid = cookie["SID"].value if "SID" in cookie else ""
            if sid in SESSIONS:
                user = html.escape(SESSIONS[sid])
                self.send_page(200, f"""<!doctype html><html><head><title>Dashboard</title></head>
<body><h1>Dashboard</h1><p>Logged in as: {user}</p>
<p id="session-status">Valid local demo session.</p>
<p>This page is for an isolated educational demonstration.</p>
<a href="/logout">Log out</a></body></html>""")
            else:
                self.send_page(401, """<!doctype html><html><body><h1>Not logged in</h1>
<p>Please log in first.</p><a href="/">Login</a></body></html>""")
            return

        if self.path == "/logout":
            cookie = SimpleCookie()
            cookie.load(self.headers.get("Cookie", ""))
            sid = cookie["SID"].value if "SID" in cookie else ""
            SESSIONS.pop(sid, None)
            self.send_page(200, "<html><body><h1>Logged out</h1><a href='/'>Login again</a></body></html>",
                           {"Set-Cookie": "SID=; Path=/; Max-Age=0; HttpOnly; SameSite=Lax"})
            return

        self.send_page(404, "<html><body><h1>404 Not Found</h1></body></html>")

    def do_POST(self):
        if self.path != "/login":
            self.send_page(404, "<html><body><h1>404 Not Found</h1></body></html>")
            return
        length = int(self.headers.get("Content-Length", "0"))
        raw = self.rfile.read(length).decode("utf-8", errors="replace")
        fields = parse_qs(raw)
        username = fields.get("username", ["demo_user"])[0]
        # Deliberately use dummy local credentials only. Password is not stored.
        sid = secrets.token_hex(8)
        SESSIONS[sid] = username
        self.send_response(303)
        self.send_header("Location", "/dashboard")
        self.send_header("Set-Cookie", f"SID={sid}; Path=/; HttpOnly; SameSite=Lax")
        self.send_header("Content-Length", "0")
        self.end_headers()

    def log_message(self, fmt, *args):
        print("[SERVER]", fmt % args)

if __name__ == "__main__":
    print(f"Local demo server running at http://{HOST}:{PORT}")
    HTTPServer((HOST, PORT), Handler).serve_forever()
