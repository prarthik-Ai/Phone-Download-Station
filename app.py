
import json
from database.db import init_db
from urllib.request import Request, urlopen
from urllib.error import HTTPError, URLError

from flask import Flask, jsonify, render_template, request

from routes.download_routes import download_bp


app = Flask(__name__)

init_db()

PHONE_SERVER = "http://192.168.31.233:8765"

app.register_blueprint(download_bp)


@app.route("/")
def home():
    return render_template("index.html")


@app.route("/api/health")
def health():
    return jsonify({
        "application": "Phone Download Station",
        "version": "0.1",
        "status": "online"
    })


# ==========================================
# CHECK ANDROID CONNECTION
# ==========================================

@app.route("/api/phone/health", methods=["GET"])
def phone_health():
    try:
        with urlopen(
            f"{PHONE_SERVER}/api/health",
            timeout=5
        ) as response:
            data = json.loads(response.read().decode("utf-8"))

        return jsonify({
            "success": True,
            "phone": data
        })

    except (URLError, TimeoutError) as error:
        return jsonify({
            "success": False,
            "error": f"Could not connect to Android: {error}"
        }), 502


# ==========================================
# SEND DOWNLOAD REQUEST TO ANDROID
# ==========================================

@app.route("/api/phone/downloads", methods=["POST"])
def send_download_to_phone():
    data = request.get_json(silent=True)

    if not isinstance(data, dict):
        return jsonify({
            "success": False,
            "error": "JSON request body required."
        }), 400

    url = data.get("url")

    if not isinstance(url, str) or not url.strip():
        return jsonify({
            "success": False,
            "error": "A download URL is required."
        }), 400

    url = url.strip()

    if not url.startswith(("http://", "https://")):
        return jsonify({
            "success": False,
            "error": "Only HTTP and HTTPS URLs are supported."
        }), 400

    payload = json.dumps({
        "url": url
    }).encode("utf-8")

    android_request = Request(
        f"{PHONE_SERVER}/api/downloads",
        data=payload,
        headers={
            "Content-Type": "application/json"
        },
        method="POST"
    )

    try:
        with urlopen(android_request, timeout=30) as response:
            result = json.loads(
                response.read().decode("utf-8")
            )

            return jsonify(result), response.status

    except HTTPError as error:
        try:
            result = json.loads(
                error.read().decode("utf-8")
            )
        except (ValueError, UnicodeDecodeError):
            result = {
                "success": False,
                "error": "Android returned an invalid response."
            }

        return jsonify(result), error.code

    except (URLError, TimeoutError) as error:
        return jsonify({
            "success": False,
            "error": f"Could not reach Android: {error}"
        }), 502


# ==========================================
# GET DOWNLOAD HISTORY FROM ANDROID
# ==========================================

@app.route("/api/phone/downloads", methods=["GET"])
def get_phone_downloads():
    try:
        with urlopen(
            f"{PHONE_SERVER}/api/downloads",
            timeout=10
        ) as response:
            data = json.loads(
                response.read().decode("utf-8")
            )

        return jsonify(data)

    except HTTPError as error:
        return jsonify({
            "success": False,
            "error": f"Android returned HTTP {error.code}."
        }), 502

    except (URLError, TimeoutError) as error:
        return jsonify({
            "success": False,
            "error": f"Could not retrieve Android downloads: {error}"
        }), 502


if __name__ == "__main__":
    app.run(
        host="0.0.0.0",
        port=5000,
        debug=True
    )
