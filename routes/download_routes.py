
from flask import Blueprint, jsonify, request

from services.download_service import (
    get_all_downloads,
    get_download_by_id,
    create_download,
    delete_download
)


download_bp = Blueprint(
    "downloads",
    __name__,
    url_prefix="/api/downloads"
)


@download_bp.route("", methods=["GET"])
def list_downloads():
    """Return the complete download queue."""

    downloads = get_all_downloads()

    return jsonify({
        "success": True,
        "count": len(downloads),
        "downloads": downloads
    })


@download_bp.route("", methods=["POST"])
def add_download():
    """Add a download request to the queue."""

    data = request.get_json(silent=True)

    if not isinstance(data, dict):
        return jsonify({
            "success": False,
            "error": "A JSON request body is required."
        }), 400

    url = data.get("url")

    if not isinstance(url, str) or not url.strip():
        return jsonify({
            "success": False,
            "error": "A valid URL is required."
        }), 400

    url = url.strip()

    if not url.startswith(("http://", "https://")):
        return jsonify({
            "success": False,
            "error": "Only HTTP and HTTPS URLs are supported."
        }), 400

    filename = data.get("filename")

    if filename is not None and not isinstance(filename, str):
        return jsonify({
            "success": False,
            "error": "Filename must be text."
        }), 400

    download_id = create_download(url, filename)

    return jsonify({
        "success": True,
        "message": "Download added to queue.",
        "download_id": download_id,
        "status": "queued"
    }), 201


@download_bp.route("/<download_id>", methods=["GET"])
def get_download(download_id):
    """Return one download."""

    download = get_download_by_id(download_id)

    if download is None:
        return jsonify({
            "success": False,
            "error": "Download not found."
        }), 404

    return jsonify({
        "success": True,
        "download": download
    })


@download_bp.route("/<download_id>", methods=["DELETE"])
def remove_download(download_id):
    """Delete a queued, failed or cancelled download."""

    download = get_download_by_id(download_id)

    if download is None:
        return jsonify({
            "success": False,
            "error": "Download not found."
        }), 404

    allowed_statuses = ("queued", "failed", "cancelled")

    if download["status"] not in allowed_statuses:
        return jsonify({
            "success": False,
            "error": "Only queued, failed or cancelled downloads can be deleted."
        }), 409

    delete_download(download_id)

    return jsonify({
        "success": True,
        "message": "Download record deleted.",
        "download_id": download_id
    })
