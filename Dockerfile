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

# Make noVNC's automatic client page the root page instead of the directory index.
RUN ln -sf /usr/share/novnc/vnc_auto.html /usr/share/novnc/index.html

# Expose Render's default port
EXPOSE 10000

# Start Xvfb, VNC, the Tkinter app, and noVNC in the required order.
CMD ["sh", "-c", "Xvfb :99 -screen 0 800x700x24 & \
    sleep 1; \
    DISPLAY=:99 x11vnc -display :99 -nopw -forever -shared & \
    (while true; do DISPLAY=:99 uv run python -m tic_tac_to; sleep 1; done) & \
    exec websockify --web=/usr/share/novnc/ ${PORT:-10000} localhost:5900"]
