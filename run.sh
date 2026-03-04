#!/bin/bash
# ══════════════════════════════════════════════════════════
#  OncoDiagnose — One-Click Setup & Launch
#  Double-click this file OR run:  bash run.sh
# ══════════════════════════════════════════════════════════

set -e
cd "$(dirname "$0")"   # Always run from the project root

echo ""
echo "╔══════════════════════════════════════════╗"
echo "║   🔬 OncoDiagnose Setup & Launch         ║"
echo "╚══════════════════════════════════════════╝"

# ── 1. Create virtual env (only once)
if [ ! -d "venv" ]; then
  echo ""
  echo "📦 Creating Python virtual environment..."
  python3 -m venv venv
fi

# ── 2. Activate venv
source venv/bin/activate

# ── 3. Install dependencies
echo ""
echo "📥 Installing dependencies..."
pip install --quiet --upgrade pip
pip install --quiet flask flask-cors werkzeug Pillow numpy

# ── 4. Install TensorFlow
echo "📥 Installing TensorFlow (this may take 2-5 minutes the first time)..."
pip install --quiet tensorflow

# ── 5. Train demo model if not already trained
if [ ! -f "model/cancer_model.h5" ]; then
  echo ""
  echo "🤖 Training demo CNN model..."
  python model/train_model.py
else
  echo "✅ Existing model found — skipping training."
fi

# ── 6. Launch Flask server
echo ""
echo "╔══════════════════════════════════════════╗"
echo "║  ✅ Server starting...                   ║"
echo "║                                          ║"
echo "║  → http://localhost:5000                 ║"
echo "║  → http://localhost:5000/predict         ║"
echo "╚══════════════════════════════════════════╝"
echo ""
python app.py
