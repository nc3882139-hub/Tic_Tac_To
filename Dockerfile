FROM python:3.14-slim

# Install Xvfb, x11vnc, noVNC, and Tkinter dependencies
RUN apt-get update && apt-get install -y \
    python3-tk \
    x11-utils \
    xvfb \
    x11vnc \
    novnc \
    websockify \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /app
COPY . .

# Install uv and project dependencies
RUN pip install --no-cache-dir uv && uv sync --frozen

# Expose Render's default port
EXPOSE 10000

# Start virtual display, VNC server, noVNC web proxy, and the Tkinter app.
# Wait for Xvfb before starting the application or VNC.
CMD ["sh", "-c", "Xvfb :99 -screen 0 800x700x24 -nolisten tcp & \
    for i in $(seq 1 50); do xdpyinfo -display :99 >/dev/null 2>&1 && break; sleep 0.1; done; \
    DISPLAY=:99 uv run python -m tic_tac_to & \
    x11vnc -display :99 -nopw -forever -shared -rfbport 5900 & \
    exec websockify --web=/usr/share/novnc/ 0.0.0.0:10000 localhost:5900"]
