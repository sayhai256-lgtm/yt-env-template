#!/bin/bash
# 1920x1080 virtual desktop + RoxyBrowser client. noVNC stays Private (6080).
set -u
export DISPLAY=:99
export TZ=$(cat "$HOME/.env_tz" 2>/dev/null || echo America/New_York)
pgrep -x Xvfb >/dev/null || setsid Xvfb :99 -screen 0 1920x1080x24 >/tmp/xvfb.log 2>&1 &
sleep 2
pgrep -x fluxbox >/dev/null || setsid fluxbox >/tmp/fluxbox.log 2>&1 &
pgrep -x x11vnc >/dev/null || setsid x11vnc -display :99 -localhost -forever -shared -nopw -rfbport 5900 >/tmp/x11vnc.log 2>&1 &
pgrep -f websockify >/dev/null || setsid websockify --web=/usr/share/novnc 127.0.0.1:6080 127.0.0.1:5900 >/tmp/websockify.log 2>&1 &
sleep 2
pgrep -f /opt/RoxyBrowser/roxybrowser >/dev/null || \
  setsid /opt/RoxyBrowser/roxybrowser --no-sandbox --disable-gpu --disable-dev-shm-usage >/tmp/roxy.log 2>&1 &
echo "desktop up: noVNC on 127.0.0.1:6080 (Private forwarding only)"
