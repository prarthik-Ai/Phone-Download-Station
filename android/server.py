import os
import re
import threading
import uuid
from pathlib import Path
from urllib.parse import urlparse, unquote
from urllib.request import Request, urlopen

from flask import Flask, jsonify, request

app = Flask(__name__)
DOWNLOAD_FOLDER = Path.home() / "storage" / "shared" / "Download" / "PhoneStation"
DOWNLOAD_FOLDER.mkdir(parents=True, exist_ok=True)
downloads = {}
downloads_lock = threading.Lock()


def update_download(download_id, **changes):
    with downloads_lock:
        if download_id in downloads:
            downloads[download_id].update(changes)


def get_filename(url):
    filename = unquote(urlparse(url).path.rstrip("/").split("/")[-1])
    if not filename:
        filename = "download.bin"
    filename = re.sub(r'[<>:"/\\|?*\\x00-\\x1f]', "_", filename)
    return filename[:180]


def download_file(download_id, url):
    filename = get_filename(url)
    destination = DOWNLOAD_FOLDER / filename
    temporary_file = DOWNLOAD_FOLDER / f"{download_id}.part"
    counter = 1
    while destination.exists():
        destination = DOWNLOAD_FOLDER / f"{Path(filename).stem}_{counter}{Path(filename).suffix}"
        counter += 1
    try:
        update_download(download_id, status="downloading", filename=destination.name)
        req = Request(url, headers={"User-Agent": "PhoneDownloadStation/0.1"})
        with urlopen(req, timeout=30) as response:
            total_bytes = int(response.headers.get("Content-Length", 0))
            downloaded_bytes = 0
            update_download(download_id, total_bytes=total_bytes)
            with open(temporary_file, "wb") as file:
                while True:
                    chunk = response.read(1024 * 1024)
                    if not chunk:
                        break
                    file.write(chunk)
                    downloaded_bytes += len(chunk)
                    update_download(download_id, downloaded_bytes=downloaded_bytes)
        os.replace(temporary_file, destination)
        update_download(
            download_id, status="completed", downloaded_bytes=downloaded_bytes,
            filename=destination.name, saved_path=str(destination)
        )
    except Exception as error:
        if temporary_file.exists():
            temporary_file.unlink()
        update_download(download_id, status="failed", error=str(error))


@app.route("/api/health")
def health():
    return jsonify({
        "application": "Phone Download Station Android Engine",
        "version": "0.1", "status": "online"
    })


@app.route("/api/downloads", methods=["GET"])
def list_downloads():
    with downloads_lock:
        items = [dict(item) for item in downloads.values()]
    items.sort(key=lambda item: item["id"], reverse=True)
    return jsonify({"success": True, "count": len(items), "downloads": items})


@app.route("/api/downloads", methods=["POST"])
def add_download():
    data = request.get_json(silent=True)
    if not isinstance(data, dict):
        return jsonify({"success": False, "error": "JSON request body required."}), 400
    url = data.get("url")
    if not isinstance(url, str) or not url.strip():
        return jsonify({"success": False, "error": "A download URL is required."}), 400
    url = url.strip()
    parsed = urlparse(url)
    if parsed.scheme not in ("http", "https") or not parsed.hostname:
        return jsonify({"success": False, "error": "Only valid HTTP and HTTPS URLs are supported."}), 400

    download_id = str(uuid.uuid4())
    with downloads_lock:
        downloads[download_id] = {
            "id": download_id, "url": url, "filename": get_filename(url),
            "status": "queued", "downloaded_bytes": 0, "total_bytes": 0, "error": None
        }
    threading.Thread(target=download_file, args=(download_id, url), daemon=True).start()
    return jsonify({
        "success": True, "message": "Download started on Android.", "download_id": download_id
    }), 202


@app.route("/api/downloads/<download_id>")
def download_status(download_id):
    with downloads_lock:
        item = downloads.get(download_id)
        if item is None:
            return jsonify({"success": False, "error": "Download not found."}), 404
        return jsonify({"success": True, "download": dict(item)})


if __name__ == "__main__":
    print("Phone Download Station - Android Engine v0.1")
    print("Download folder:", DOWNLOAD_FOLDER)
    app.run(host="0.0.0.0", port=8765, debug=False, threaded=True)
