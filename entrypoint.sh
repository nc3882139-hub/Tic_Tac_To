#!/usr/bin/env sh
set -eu

export DISPLAY=:99

cleanup() {
    trap - TERM INT
    kill -TERM "${APP_PID:-0}" "${VNC_PID:-0}" "${WM_PID:-0}" "${XVFB_PID:-0}" 2>/dev/null || true
    wait "${APP_PID:-0}" "${VNC_PID:-0}" "${WM_PID:-0}" "${XVFB_PID:-0}" 2>/dev/null || true
}
trap cleanup TERM INT

Xvfb :99 -screen 0 1200x850x24 -ac &
XVFB_PID=$!

for attempt in $(seq 1 50); do
    if xdpyinfo -display :99 >/dev/null 2>&1; then
        break
    fi
    if [ "$attempt" -eq 50 ]; then
        echo "Xvfb did not become ready" >&2
        exit 1
    fi
    sleep 0.1
done

fluxbox >/tmp/nexus-fluxbox.log 2>&1 &
WM_PID=$!

x11vnc -display :99 -localhost -nopw -forever -shared -rfbport 5900 &
VNC_PID=$!

while true; do
    uv run python -m tic_tac_to &
    APP_PID=$!
    wait "$APP_PID" || true
    sleep 1
done &
APP_SUPERVISOR_PID=$!

exec websockify --web=/usr/share/novnc/ "${PORT:-10000}" localhost:5900
