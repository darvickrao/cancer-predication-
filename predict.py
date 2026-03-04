"""
Cancer vs Cyst - Model Inference Helper
Loads the saved Keras model and runs predictions on uploaded images.
"""

import os
import numpy as np
from PIL import Image
import tensorflow as tf

IMG_SIZE = 224
CLASSES = ["Cancer", "Cyst"]

# Global model variable (loaded once)
_model = None


def load_model():
    """Load the trained model (lazy loading, cached after first call)."""
    global _model
    if _model is None:
        model_path = os.path.join(os.path.dirname(__file__), "cancer_model.h5")
        if not os.path.exists(model_path):
            raise FileNotFoundError(
                f"Model not found at {model_path}. "
                "Please run: python model/train_model.py"
            )
        print("Loading model...")
        _model = tf.keras.models.load_model(model_path)
        print("✅ Model loaded successfully.")
    return _model


def preprocess_image(image_path):
    """Load and preprocess an image for model inference."""
    img = Image.open(image_path).convert("RGB")
    img = img.resize((IMG_SIZE, IMG_SIZE))
    img_array = np.array(img, dtype=np.float32) / 255.0  # Normalize to [0, 1]
    img_array = np.expand_dims(img_array, axis=0)  # Add batch dimension
    return img_array


def predict(image_path):
    """
    Run prediction on an image.

    Returns:
        dict with keys:
          - label (str): "Cancer" or "Cyst"
          - confidence (float): confidence percentage (0–100)
          - probabilities (dict): per-class probabilities
    """
    model = load_model()
    img_array = preprocess_image(image_path)

    probs = model.predict(img_array, verbose=0)[0]  # shape: (2,)
    predicted_idx = int(np.argmax(probs))
    label = CLASSES[predicted_idx]
    confidence = float(probs[predicted_idx]) * 100

    return {
        "label": label,
        "confidence": round(confidence, 2),
        "probabilities": {
            CLASSES[i]: round(float(probs[i]) * 100, 2)
            for i in range(len(CLASSES))
        }
    }
