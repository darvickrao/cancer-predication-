"""
Cancer vs Cyst Prediction - Flask Backend
"""

import os
import uuid
from flask import Flask, request, jsonify, render_template, send_from_directory
from flask_cors import CORS
from werkzeug.utils import secure_filename

app = Flask(__name__)
CORS(app)

# Config
UPLOAD_FOLDER = os.path.join(os.path.dirname(__file__), "static", "uploads")
ALLOWED_EXTENSIONS = {"png", "jpg", "jpeg", "bmp", "webp", "tiff"}
app.config["UPLOAD_FOLDER"] = UPLOAD_FOLDER
app.config["MAX_CONTENT_LENGTH"] = 16 * 1024 * 1024  # 16 MB max upload

os.makedirs(UPLOAD_FOLDER, exist_ok=True)


def allowed_file(filename):
    return "." in filename and filename.rsplit(".", 1)[1].lower() in ALLOWED_EXTENSIONS


# ──────────────────────────────────────────────────────────────────
# Page Routes
# ──────────────────────────────────────────────────────────────────

@app.route("/")
def index():
    return render_template("index.html")


@app.route("/predict")
def predict_page():
    return render_template("predict.html")


# ──────────────────────────────────────────────────────────────────
# API Routes
# ──────────────────────────────────────────────────────────────────

@app.route("/api/predict", methods=["POST"])
def api_predict():
    """
    POST /api/predict
    Accepts: multipart/form-data with key 'image'
    Returns: JSON { label, confidence, probabilities, image_url }
    """
    if "image" not in request.files:
        return jsonify({"error": "No image file provided"}), 400

    file = request.files["image"]

    if file.filename == "":
        return jsonify({"error": "No file selected"}), 400

    if not allowed_file(file.filename):
        return jsonify({"error": "File type not allowed. Use PNG, JPG, or JPEG."}), 400

    # Save uploaded file with unique name
    ext = file.filename.rsplit(".", 1)[1].lower()
    unique_name = f"{uuid.uuid4().hex}.{ext}"
    save_path = os.path.join(app.config["UPLOAD_FOLDER"], unique_name)
    file.save(save_path)

    # Run prediction
    try:
        from model.predict import predict
        result = predict(save_path)
    except FileNotFoundError as e:
        return jsonify({"error": str(e)}), 500
    except Exception as e:
        return jsonify({"error": f"Prediction failed: {str(e)}"}), 500

    result["image_url"] = f"/static/uploads/{unique_name}"
    return jsonify(result)


@app.route("/api/health")
def health():
    return jsonify({"status": "ok", "message": "Cancer Prediction API is running"})


# ──────────────────────────────────────────────────────────────────

if __name__ == "__main__":
    print("\n🔬 Cancer vs Cyst Prediction API")
    print("=" * 40)
    print("  → http://localhost:5001")
    print("  → http://localhost:5001/predict")
    print("=" * 40)
    app.run(debug=True, host="0.0.0.0", port=5001)
