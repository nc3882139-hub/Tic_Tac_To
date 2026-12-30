FROM python:3.14-slim

# Install Xvfb, x11vnc, noVNC, and Tkinter dependencies
RUN apt-get update && apt-get install -y \
    python3-tk \
    x11-utils \
    xvfb \
    x11vnc \
    novnc \
    websockify \
    fluxbox \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /app

# Cache dependency metadata separately from source changes.
COPY pyproject.toml uv.lock .python-version README.md ./
RUN pip install --no-cache-dir uv && uv sync --frozen --no-install-project

COPY src ./src
RUN uv sync --frozen

# Redirect the root page to noVNC's automatic, scaled client.
RUN printf '%s\n' '<meta http-equiv="refresh" content="0; url=vnc.html?autoconnect=true&resize=scale&reconnect=true">' \
    > /usr/share/novnc/index.html

# Expose Render's default port
EXPOSE 10000

COPY entrypoint.sh /usr/local/bin/nexus-entrypoint
RUN sed -i 's/\r$//' /usr/local/bin/nexus-entrypoint \
    && chmod +x /usr/local/bin/nexus-entrypoint

ENTRYPOINT ["/usr/local/bin/nexus-entrypoint"]
