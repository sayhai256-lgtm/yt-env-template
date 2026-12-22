#!/bin/bash
# Try to fetch the latest official RoxyBrowser Linux 64 .deb.
# The official download page is parsed for the current version; no expiring
# signed OSS URL is hard-coded. If the official object store refuses the
# direct fetch (signed-link only), postCreate falls back to the private
# repo Release asset via `gh release download`.
set -u
if command -v roxybrowser >/dev/null 2>&1 || [ -x /opt/RoxyBrowser/roxybrowser ]; then
  echo "RoxyBrowser already installed"; exit 0
fi
VER=$(curl -s https://roxybrowser.com/zh/download | grep -oE 'RoxyBrowser_x64_[0-9]+\.[0-9]+\.[0-9]+\.exe' | head -1 | grep -oE '[0-9]+\.[0-9]+\.[0-9]+')
echo "Latest official version detected: ${VER:-unknown}"
for url in \
  "https://lumibrowser.oss-cn-shenzhen.aliyuncs.com/private/package/app/Linux/64/${VER}/RoxyBrowser_x64_${VER}.deb" \
  "https://lumibrowser.oss-cn-shenzhen.aliyuncs.com/private/package/app/Linux/${VER}/RoxyBrowser_x64_${VER}.deb"; do
  echo "Trying $url"
  if curl -fsL -e https://roxybrowser.com/zh/download -o /tmp/roxy.deb "$url" && [ -s /tmp/roxy.deb ]; then
    apt-get update && apt-get install -y /tmp/roxy.deb && rm -f /tmp/roxy.deb && exit 0
  fi
done
echo "Official direct fetch unavailable; will fall back to repo Release asset on first boot."
exit 1
