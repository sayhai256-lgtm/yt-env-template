#!/bin/bash
set -u
# Fallback: install RoxyBrowser from this private repo's Release asset.
if [ ! -x /opt/RoxyBrowser/roxybrowser ]; then
  if command -v gh >/dev/null 2>&1; then
    gh release download --pattern '*.deb' --dir /tmp --clobber 2>/dev/null || true
    if ls assets/roxy.deb.part* >/dev/null 2>&1; then cat assets/roxy.deb.part* > /tmp/roxy.deb; fi
    deb=$(ls /tmp/*.deb 2>/dev/null | head -1)
    if [ -n "${deb:-}" ]; then
      sudo apt-get update -qq && sudo apt-get install -y "$deb" && rm -f "$deb"
    fi
  fi
fi
mkdir -p /tmp/videos && ln -sfn /tmp/videos "$HOME/videos"
echo "post-create done; roxy: $(ls /opt/RoxyBrowser/roxybrowser 2>/dev/null || echo MISSING)"
df -h / | tail -1
