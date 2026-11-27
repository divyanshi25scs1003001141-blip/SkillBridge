"""
desktop_app.py - Launch SkillBridge as a standalone desktop application window.

Starts the Flask app on a free localhost port and opens it in a clean,
chromeless app window (Edge or Chrome --app mode) with its own isolated
profile directory so closing the SkillBridge window cleanly shuts down the
local server.
"""
import os
import shutil
import socket
import subprocess
import threading
import time
import webbrowser
from pathlib import Path

from werkzeug.serving import make_server

from app import create_app
from config import Config


def find_free_port(preferred=5050):
    """Return `preferred` if available, otherwise an ephemeral free port."""
    for port in (preferred, 0):
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
            try:
                sock.bind(("127.0.0.1", port))
                return sock.getsockname()[1]
            except OSError:
                continue
    return 5050


def find_app_browser():
    """Return path to Edge or Chrome for standalone --app window mode."""
    candidates = [
        r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
        r"C:\Program Files\Microsoft\Edge\Application\msedge.exe",
        r"C:\Program Files\Google\Chrome\Application\chrome.exe",
        r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe",
        shutil.which("msedge"),
        shutil.which("chrome"),
        shutil.which("chromium"),
    ]
    for candidate in candidates:
        if candidate and Path(candidate).exists():
            return str(candidate)
    return None


def main():
    app = create_app()
    port = find_free_port(5050)
    url = f"http://127.0.0.1:{port}/"

    server = make_server("127.0.0.1", port, app, threaded=True)
    server_thread = threading.Thread(target=server.serve_forever, daemon=True)
    server_thread.start()

    # Wait briefly until the socket accepts connections.
    for _ in range(30):
        try:
            with socket.create_connection(("127.0.0.1", port), timeout=0.2):
                break
        except OSError:
            time.sleep(0.1)

    if os.environ.get("SKILLBRIDGE_HEADLESS_TEST") == "1":
        import urllib.request
        status = urllib.request.urlopen(url).status
        print(f"EXE_SELF_TEST_OK {port} {status}")
        server.shutdown()
        return

    browser = find_app_browser()
    profile_dir = Config.DATA_DIR / "instance" / "desktop_profile"
    profile_dir.mkdir(parents=True, exist_ok=True)

    if browser:
        proc = subprocess.Popen(
            [
                browser,
                f"--app={url}",
                f"--user-data-dir={profile_dir}",
                "--no-first-run",
                "--no-default-browser-check",
                "--window-size=1320,860",
            ]
        )
        try:
            proc.wait()
        except KeyboardInterrupt:
            proc.terminate()
    else:
        webbrowser.open(url)
        print(f"SkillBridge is running at {url}. Press Ctrl+C to stop.")
        try:
            while server_thread.is_alive():
                time.sleep(0.5)
        except KeyboardInterrupt:
            pass

    server.shutdown()


if __name__ == "__main__":
    main()
