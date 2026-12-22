#!/bin/bash
set -u
if [ ! -x /opt/RoxyBrowser/roxybrowser ]; then
  if ls assets/roxy.deb.part* >/dev/null 2>&1; then cat assets/roxy.deb.part* > /tmp/roxy.deb; fi
  if [ -s /tmp/roxy.deb ]; then
    sudo apt-get update -qq && sudo apt-get install -y /tmp/roxy.deb && rm -f /tmp/roxy.deb
  fi
fi
mkdir -p /tmp/videos && ln -sfn /tmp/videos "$HOME/videos"
echo "post-create done; roxy: $(ls /opt/RoxyBrowser/roxybrowser 2>/dev/null || echo MISSING)"
df -h / | tail -1
