FROM mcr.microsoft.com/devcontainers/base:ubuntu-24.04
USER root
RUN apt-get update && apt-get install -y --no-install-recommends \
    xvfb fluxbox x11vnc novnc websockify \
    fonts-liberation fonts-dejavu fonts-noto-color-emoji \
    python3 python3-pip curl jq ca-certificates \
    libnss3 libatk1.0-0 libatk-bridge2.0-0 libcups2 libdrm2 libxkbcommon0 \
    libxcomposite1 libxdamage1 libxfixes3 libxrandr2 libgbm1 libasound2t64 \
    libpango-1.0-0 libcairo2 libgtk-3-0 \
 && rm -rf /var/lib/apt/lists/*
# Playwright library only. NEVER run `playwright install chromium` here:
# the fingerprint browser provides its own kernel.
RUN pip3 install --break-system-packages --no-cache-dir playwright
COPY install-roxy.sh /usr/local/bin/install-roxy.sh
RUN chmod +x /usr/local/bin/install-roxy.sh && /usr/local/bin/install-roxy.sh || true
USER vscode
