from http.server import BaseHTTPRequestHandler, HTTPServer
from urllib.request import Request, urlopen, build_opener, HTTPErrorProcessor
from urllib.error import HTTPError, URLError
from urllib.parse import urlsplit
import re

PROXY_HOST = "127.0.0.1"
PROXY_PORT = 9000
UPSTREAM = "http://127.0.0.1:8081"


class NoRedirectHandler(HTTPErrorProcessor):
    """Pass 3xx responses straight through instead of following them.

    The default urlopen() opener auto-follows redirects and does not carry
    Set-Cookie headers into the redirected request, which silently breaks
    the login flow. This handler disables that behavior so the proxy can
    forward the original 303 + Set-Cookie + Location to the browser intact.
    """
    def http_response(self, request, response):
        return response

    https_response = http_response


NO_REDIRECT_OPENER = build_opener(NoRedirectHandler)


class ProxyHandler(BaseHTTPRequestHandler):
    def do_GET(self):
        self.forward()

    def do_POST(self):
        self.forward()

    def forward(self):
        length = int(self.headers.get("Content-Length", "0"))
        body = self.rfile.read(length) if length else None
        path = self.path
        target = UPSTREAM + path

        print("\\n========== LOCAL MITM DEMO: REQUEST OBSERVED ==========")
        print(f"{self.command} {path}")
        print(f"Host: {self.headers.get('Host', '')}")
        cookie = self.headers.get("Cookie", "")
        if cookie:
            print(f"Cookie header observed: {cookie}")
            match = re.search(r"(?:^|;\s*)SID=([^;]+)", cookie)
            if match and match.group(1):
                print(f"[DEMO] Session ID observed: {match.group(1)}")
        if body:
            # This local educational demo intentionally logs only the dummy login fields.
            text = body.decode("utf-8", errors="replace")
            if path == "/login":
                print(f"Dummy HTTP form body: {text}")
        print("======================================================")

        headers = {}
        for key in ("Content-Type", "Cookie", "Accept", "User-Agent"):
            if self.headers.get(key):
                headers[key] = self.headers[key]
        request = Request(target, data=body, headers=headers, method=self.command)
        try:
            response = NO_REDIRECT_OPENER.open(request, timeout=5)
            status = response.status
            response_body = response.read()
            response_headers = response.headers
        except HTTPError as err:
            status = err.code
            response_body = err.read()
            response_headers = err.headers
        except URLError as err:
            msg = f"Upstream server error: {err}".encode()
            self.send_response(502)
            self.send_header("Content-Type", "text/plain; charset=utf-8")
            self.send_header("Content-Length", str(len(msg)))
            self.end_headers()
            self.wfile.write(msg)
            return

        content_type = response_headers.get("Content-Type", "")
        # Demonstrate response tampering only on this local demo dashboard.
        if path == "/dashboard" and "text/html" in content_type:
            html_text = response_body.decode("utf-8", errors="replace")
            marker = '<div style="border:3px solid #b91c1c;padding:12px;margin:12px 0;background:#fee2e2;color:#7f1d1d"><strong>DEMO NOTICE:</strong> This dashboard response was modified by the local proxy.</div>'
            if "</body>" in html_text:
                html_text = html_text.replace("</body>", marker + "</body>", 1)
            else:
                html_text += marker
            response_body = html_text.encode("utf-8")
            print("[DEMO] Modified the dashboard HTML response before sending it to the browser.")

        self.send_response(status)
        for key in ("Content-Type", "Location", "Set-Cookie", "Cache-Control"):
            value = response_headers.get(key)
            if value:
                self.send_header(key, value)
        self.send_header("Content-Length", str(len(response_body)))
        self.end_headers()
        if response_body:
            self.wfile.write(response_body)

    def log_message(self, fmt, *args):
        print("[PROXY]", fmt % args)


if __name__ == "__main__":
    print(f"Loopback-only local MITM demo proxy: http://{PROXY_HOST}:{PROXY_PORT}")
    print(f"Forwards only to {UPSTREAM}")
    print("Use dummy credentials only. Press Ctrl+C to stop.")
    HTTPServer((PROXY_HOST, PROXY_PORT), ProxyHandler).serve_forever()
