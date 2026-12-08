
import threading
import time
import urllib.request

import webview
from waitress import serve

from app import app


HOST = "127.0.0.1"
PORT = 5000
URL = f"http://{HOST}:{PORT}"


def start_server():
    serve(
        app,
        host=HOST,
        port=PORT,
        threads=8
    )


def wait_for_server():
    for _ in range(30):
        try:
            with urllib.request.urlopen(
                f"{URL}/api/health",
                timeout=2
            ) as response:
                if response.status == 200:
                    return True
        except Exception:
            time.sleep(1)

    return False


if __name__ == "__main__":

    server_thread = threading.Thread(
        target=start_server,
        daemon=True
    )
    server_thread.start()

    if not wait_for_server():
        raise RuntimeError(
            "Phone Download Station server failed to start."
        )

    webview.create_window(
        title="Phone Download Station",
        url=URL,
        width=1280,
        height=820,
        min_size=(900, 600),
        background_color="#10131a"
    )

    webview.start()
