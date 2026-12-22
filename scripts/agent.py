#!/usr/bin/env python3
"""Whitelist-only local agent on 18082. NO /exec, no arbitrary shell."""
import json, os, pathlib, secrets, shutil, subprocess
from http.server import BaseHTTPRequestHandler, HTTPServer
HOME = pathlib.Path.home()
TOKEN_FILE = HOME / ".agent_token"

def token():
    return TOKEN_FILE.read_text().strip() if TOKEN_FILE.exists() else ""

def sh(cmd, timeout=120):
    r = subprocess.run(cmd, shell=True, capture_output=True, text=True, timeout=timeout)
    return {"rc": r.returncode, "out": (r.stdout + r.stderr)[-2000:]}

class H(BaseHTTPRequestHandler):
    def log_message(self, *a): pass
    def send_json(self, code, obj):
        b = json.dumps(obj).encode()
        self.send_response(code); self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(b))); self.end_headers(); self.wfile.write(b)
    def authed(self):
        return secrets.compare_digest(self.headers.get("Authorization", ""), "Bearer " + token())
    def do_GET(self):
        if self.path == "/health": return self.send_json(200, {"ok": True})
        if not self.authed(): return self.send_json(401, {"ok": False})
        if self.path == "/disk":
            u = shutil.disk_usage("/")
            return self.send_json(200, {"free_gb": round(u.free / 1e9, 2), "total_gb": round(u.total / 1e9, 2)})
        if self.path == "/exit-ip":
            return self.send_json(200, sh("curl -s -m 20 -x \"$(cat ~/.ur_proxy)\" https://api.ipify.org?format=json"))
        if self.path == "/check-env":
            return self.send_json(200, sh("python3 scripts/check_env.py", 300))
        return self.send_json(404, {"ok": False})
    def do_POST(self):
        if not self.authed(): return self.send_json(401, {"ok": False})
        routes = {
            "/start-desktop": "bash scripts/start_desktop.sh",
            "/stop-desktop": "pkill -f roxybrowser; pkill -x x11vnc; pkill -f websockify; pkill -x fluxbox; pkill -x Xvfb; true",
            "/backup-profile": "mkdir -p ~/.state-backup && rsync -a --exclude Cache --exclude 'Code Cache' ~/.config/RoxyBrowser/ ~/.state-backup/roxy-config/ 2>/dev/null; echo done",
            "/cleanup": "rm -f ~/videos/*.mp4 /tmp/*.deb; echo done",
            "/shutdown": "gh codespace stop -c \"$CODESPACE_NAME\"",
        }
        if self.path == "/rotate-token":
            umask = os.umask(0o077)
            TOKEN_FILE.write_text(secrets.token_urlsafe(48)[:64]); TOKEN_FILE.chmod(0o600); os.umask(umask)
            return self.send_json(200, {"ok": True, "rotated": True})
        if self.path in routes:
            return self.send_json(200, sh(routes[self.path], 180))
        return self.send_json(404, {"ok": False})

if __name__ == "__main__":
    HTTPServer(("0.0.0.0", 18082), H).serve_forever()
