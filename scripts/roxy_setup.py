#!/usr/bin/env python3
"""Auto-configure a RoxyBrowser profile: Windows 11 + residential proxy.

Reads ~/.ur_proxy (https://<auth_token>.<edge>:7161) and ~/.roxy_api_key,
derives the HTTP proxy entry (7160, username=auth_token) that RoxyBrowser
actually accepts, then creates the profile via the local API (127.0.0.1:50000).
Fingerprint defaults from RoxyBrowser: WebRTC anti-leak on, timezone follows
IP, en-US, 1920x1080. No manual UI parameter entry needed.
"""
import json, pathlib, sys, urllib.parse, urllib.request
HOME = pathlib.Path.home()
API = "http://127.0.0.1:50000"
NAME = sys.argv[1] if len(sys.argv) > 1 else "yt-win-1"

def req(method, path, body=None):
    tok = (HOME / ".roxy_api_key").read_text().strip()
    r = urllib.request.Request(API + path, method=method,
        data=json.dumps(body).encode() if body is not None else None,
        headers={"token": tok, "Content-Type": "application/json"})
    with urllib.request.urlopen(r, timeout=60) as resp:
        return json.loads(resp.read())

def main():
    u = urllib.parse.urlparse((HOME / ".ur_proxy").read_text().strip().rstrip("."))
    token = u.hostname.split(".")[0]
    edge = ".".join(u.hostname.split(".")[1:])
    # HTTPS entry host is <token>.<edge>; HTTP entry is the edge host itself.
    http_host = edge if edge.startswith("by-") else "by-us-fmt-5-edge-1.bringyour.com"
    ws = req("GET", "/workspace/list")["data"]["rows"][0]["id"]
    rows = req("GET", f"/browser/list_v3?workspaceId={ws}&page_index=1&page_size=50")["data"]["rows"]
    for r in rows:
        if r["windowName"] == NAME:
            print(json.dumps({"exists": True, "dirId": r["dirId"], "os": r["os"],
                              "protocol": r["proxyInfo"]["protocol"]})); return
    proxy = {"proxyMethod": "custom", "proxyCategory": "HTTP", "ipType": "IPV4",
             "protocol": "HTTP", "host": http_host, "port": "7160",
             "proxyUserName": token, "proxyPassword": ""}
    d = req("POST", "/browser/create",
            {"workspaceId": ws, "windowName": NAME, "os": "Windows", "proxyInfo": proxy})
    print(json.dumps({"create": d.get("code"), "msg": d.get("msg"), "data": d.get("data")}))

if __name__ == "__main__":
    main()
