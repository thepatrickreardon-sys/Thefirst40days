#!/bin/sh
# Runs the app with made-up data. Never touches the real sign-ups. Needs Chrome and Python Playwright.
cd "$(dirname "$0")/.." && mkdir -p /tmp/shots
python3 -m http.server 8799 --bind 127.0.0.1 >/dev/null 2>&1 & S=$!
trap 'kill $S' EXIT; sleep 1
for t in helper family f texted alerts address opens assign daypop ivy; do python3 -B tests/$t.py http://127.0.0.1:8799/ | grep -E "PASS|FAIL"; done
