# yt-env-template

Codespaces template: RoxyBrowser (Windows fingerprint) + residential proxy exit
+ whitelist agent (18082, no /exec) + Private noVNC desktop (6080).

## New account, zero manual parameter entry
1. Use this template -> create codespace (2-core). Wait for build; RoxyBrowser
   installs automatically (official latest, fallback: repo Release asset).
2. Save proxy: hidden-input paste into `~/.ur_proxy` (chmod 600).
3. `bash scripts/start_desktop.sh`, open Private noVNC 6080, log in to
   RoxyBrowser free account, enable Local API (50000), save key to
   `~/.roxy_api_key` (chmod 600) via hidden input.
4. `python3 scripts/roxy_setup.py` — auto-creates Windows 11 profile with
   residential proxy (WebRTC anti-leak, IP timezone, en-US, 1920x1080).
5. Open the profile, log in to YouTube once. Verify: `python3 scripts/check_env.py`.

Secrets live only in `~/` dotfiles (600), never in this repo.
