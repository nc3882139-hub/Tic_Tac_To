FROM python:3.14-slim

# Install Xvfb, x11vnc, noVNC, and Tkinter dependencies
RUN apt-get update && apt-get install -y \
    python3-tk \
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

# Start virtual display, VNC server, noVNC web proxy, and your Tkinter app
CMD ["sh", "-c", "Xvfb :99 -screen 0 800x700x24 & DISPLAY=:99 uv run python -m tic_tac_to & x11vnc -display :99 -nopw -forever -shared & websockify --web=/usr/share/novnc/ 10000 localhost:5900"]
