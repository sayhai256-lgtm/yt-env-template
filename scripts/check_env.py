#!/usr/bin/env python3
"""One-shot health check via RoxyBrowser local API + CDP. Prints JSON."""
import json, pathlib, shutil, urllib.request
HOME = pathlib.Path.home(); API = "http://127.0.0.1:50000"
def req(method, path, body=None):
    tok = (HOME / ".roxy_api_key").read_text().strip()
    r = urllib.request.Request(API + path, method=method,
        data=json.dumps(body).encode() if body is not None else None,
        headers={"token": tok, "Content-Type": "application/json"})
    with urllib.request.urlopen(r, timeout=60) as resp: return json.loads(resp.read())

out = {"disk_free_gb": round(shutil.disk_usage("/").free / 1e9, 2)}
ws = req("GET", "/workspace/list")["data"]["rows"][0]["id"]
rows = req("GET", f"/browser/list_v3?workspaceId={ws}&page_index=1&page_size=50")["data"]["rows"]
prof = next((r for r in rows if r["proxyInfo"]["protocol"] != "noproxy"), rows[0])
out["profile"] = {"name": prof["windowName"], "os": prof["os"], "protocol": prof["proxyInfo"]["protocol"]}
o = req("POST", "/browser/open", {"workspaceId": ws, "dirId": prof["dirId"]})
out["api_open"] = o.get("code")
from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    b = p.chromium.connect_over_cdp("http://" + o["data"]["http"])
    ctx = b.contexts[0]; page = ctx.pages[0] if ctx.pages else ctx.new_page()
    out["env"] = page.evaluate("""()=>({webdriver:navigator.webdriver,ua:navigator.userAgent,
        platform:navigator.platform,lang:navigator.language,
        tz:Intl.DateTimeFormat().resolvedOptions().timeZone,screen:[screen.width,screen.height]})""")
    for i in range(3):
        try:
            page.goto("https://api.ipify.org?format=json", timeout=45000, wait_until="domcontentloaded")
            out["exit"] = page.inner_text("body")[:100]; break
        except Exception: out["exit"] = "timeout"
    page.goto("https://browserleaks.com/webrtc", timeout=60000); page.wait_for_timeout(6000)
    t = page.inner_text("body")
    out["webrtc"] = [l for l in t.splitlines() if "IP Address" in l][:4]
    page.goto("https://www.google.com/search?q=weather", timeout=60000); page.wait_for_timeout(3000)
    out["google_captcha"] = "unusual traffic" in page.inner_text("body").lower()
    page.goto("https://accounts.google.com/", timeout=60000); page.wait_for_timeout(3000)
    out["accounts_insecure"] = "may not be secure" in page.inner_text("body").lower()
    b.close()
req("POST", "/browser/close", {"workspaceId": ws, "dirId": prof["dirId"]})
print(json.dumps(out, indent=2))
