#!/bin/bash
set -u
mkdir -p /tmp/videos && ln -sfn /tmp/videos "$HOME/videos"
TZ_NAME=$(cat "$HOME/.env_tz" 2>/dev/null || echo America/New_York)
sudo ln -sfn "/usr/share/zoneinfo/$TZ_NAME" /etc/localtime 2>/dev/null || true
mkdir -p "$HOME/.muse-agent"
cp -f scripts/agent.py "$HOME/.muse-agent/agent.py" 2>/dev/null || true
if [ ! -s "$HOME/.agent_token" ]; then
  umask 077; head -c 48 /dev/urandom | base64 | tr -dc 'A-Za-z0-9' | head -c 64 > "$HOME/.agent_token"; chmod 600 "$HOME/.agent_token"
fi
pkill -f "muse-agent/agent.py" 2>/dev/null || true
setsid python3 "$HOME/.muse-agent/agent.py" >/tmp/agent.log 2>&1 &
# Re-assert port visibility: 18082 public, desktop ports private.
sleep 5
if command -v gh >/dev/null 2>&1 && [ -n "${CODESPACE_NAME:-}" ]; then
  gh codespace ports visibility 18082:public 5900:private 6080:private -c "$CODESPACE_NAME" 2>/dev/null || true
fi
echo "agent started"
