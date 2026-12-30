# Tic-Tac-To

A desktop Tic-Tac-To game built with Python and Tkinter.

## Requirements

- Python 3.14 or newer
- [uv](https://docs.astral.sh/uv/)

## Run

```powershell
uv run python -m tic_tac_to
```

Or install the project and run the console entry point:

```powershell
uv run tic-tac-to
```

## Project structure

```text
.
├── src/
│   └── tic_tac_to/
│       ├── __init__.py
│       ├── __main__.py
│       └── game.py
├── tests/
├── pyproject.toml
├── uv.lock
└── README.md
```

## Docker / noVNC deployment

The container exposes noVNC on Render's `${PORT}`. The root URL redirects to
noVNC's automatically connected client page, with Xvfb and x11vnc providing
the Tkinter display.

Render Web Service settings:

- Runtime: Docker
- Port: the value exposed by `${PORT}` (normally `10000`)
- Health Check Path: `/`
- Environment variables: `PORT=10000`

The container starts Xvfb, waits for display readiness, starts a lightweight
window manager and x11vnc, respawns the Tkinter app after a closed window, and
keeps websockify running in the foreground.