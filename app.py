"""rembg-studio - Flask backend.

Serves the single-page UI and a background-removal API backed by rembg.
Every setting comes from environment variables (see .env.example).
"""
import io
import json
import logging
import os
import threading
import time

from dotenv import load_dotenv

# Must run before rembg is imported so U2NET_HOME is honoured.
load_dotenv()

logging.basicConfig(
    level=os.getenv("LOG_LEVEL", "INFO").upper(),
    format="%(asctime)s %(levelname)s %(message)s",
)

from flask import Flask, abort, jsonify, request, send_file, send_from_directory  # noqa: E402
from PIL import Image, ImageOps  # noqa: E402
from rembg import new_session, remove  # noqa: E402
from werkzeug.exceptions import HTTPException  # noqa: E402

BASE_DIR = os.path.dirname(os.path.abspath(__file__))


def env_list(name, default=""):
    return [item.strip() for item in os.getenv(name, default).split(",") if item.strip()]


MAX_UPLOAD_MB = int(os.getenv("MAX_UPLOAD_MB", "15"))
MAX_IMAGE_PIXELS = int(os.getenv("MAX_IMAGE_PIXELS", "40000000"))
REMBG_MODELS = env_list("REMBG_MODELS")
DEFAULT_METHOD = os.getenv("DEFAULT_METHOD", "browser")
BROWSER_REMOVER_URL = os.getenv("BROWSER_REMOVER_URL", "")
EXPORT_DPI = [int(value) for value in env_list("EXPORT_DPI", "300,600")]

SPECS_FILE = os.path.join(BASE_DIR, os.getenv("SPECS_FILE", "specs.json"))
with open(SPECS_FILE, encoding="utf-8") as handle:
    SPECS = json.load(handle)

app = Flask(__name__, static_folder=os.path.join(BASE_DIR, "static"), static_url_path="")
app.config["MAX_CONTENT_LENGTH"] = MAX_UPLOAD_MB * 1024 * 1024

_sessions = {}
_lock = threading.Lock()


def get_session(model):
    if model not in _sessions:
        _sessions[model] = new_session(model)
    return _sessions[model]


@app.errorhandler(HTTPException)
def handle_http_error(err):
    return jsonify({"error": err.description}), err.code


@app.get("/")
def index():
    return send_from_directory(app.static_folder, "index.html")


@app.get("/api/health")
def health():
    return jsonify({"status": "ok"})


@app.get("/api/config")
def config():
    return jsonify({
        "specs": SPECS,
        "rembgModels": REMBG_MODELS,
        "defaultMethod": DEFAULT_METHOD,
        "browserRemoverUrl": BROWSER_REMOVER_URL,
        "exportDpi": EXPORT_DPI,
    })


@app.post("/api/remove-bg")
def remove_bg():
    upload = request.files.get("file")
    if upload is None or not upload.filename:
        abort(400, "No file uploaded")

    model = request.form.get("model", "")
    app.logger.info("remove-bg request: model=%s file=%s", model, upload.filename)
    if model not in REMBG_MODELS:
        abort(400, "Unknown background model")

    try:
        img = Image.open(upload.stream)
        img.load()
    except Exception:
        abort(400, "File is not a valid image")

    img = ImageOps.exif_transpose(img).convert("RGB")
    if img.width * img.height > MAX_IMAGE_PIXELS:
        abort(413, "Image is too large")

    started = time.time()
    try:
        with _lock:
            cutout = remove(img, session=get_session(model))
    except Exception:
        app.logger.exception("Background removal failed")
        abort(500, "Background removal failed on the server")

    app.logger.info("remove-bg done: model=%s size=%dx%d took=%.1fs",
                    model, img.width, img.height, time.time() - started)
    buf = io.BytesIO()
    cutout.save(buf, format="PNG")
    buf.seek(0)
    return send_file(buf, mimetype="image/png")


if __name__ == "__main__":
    app.run(host=os.getenv("HOST", "127.0.0.1"), port=int(os.getenv("PORT", "8000")))
