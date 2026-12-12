
"""
Central configuration for the Drishti backend.

Everything that used to be hardcoded inline in app.py (Windows-only
absolute paths, API keys, confidence thresholds) lives here instead, and
is overridable via environment variables / a .env file. This is what
makes the backend runnable on a machine other than the original dev's
laptop, and keeps secrets out of source control.

Copy .env.example to .env and fill in the values that matter to you —
python-dotenv (see requirements.txt) loads it automatically on import.
"""

import os
from dotenv import load_dotenv

# Always load backend/.env even if the process was started from another cwd.
load_dotenv(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".env"))

# ---------------------------------------------------------------------------
# Paths
# ---------------------------------------------------------------------------

# BACKEND_DIR defaults to "wherever this file lives" so the app runs the same
# on any machine/OS without editing code. Override with BACKEND_DIR /
# FRONTEND_DIR env vars only if you need something different.

BACKEND_DIR = os.environ.get(
    "BACKEND_DIR",
    os.path.dirname(os.path.abspath(__file__))
)

FRONTEND_DIR = os.environ.get(
    "FRONTEND_DIR",
    os.path.normpath(os.path.join(BACKEND_DIR, "..", "frontend1"))
)

MODELS_DIR = os.environ.get(
    "MODELS_DIR",
    os.path.join(BACKEND_DIR, "models")
)

# Tesseract binary location.
# On Windows this usually needs to be set explicitly.
# On macOS/Linux it is normally already available on PATH.

TESSERACT_CMD = os.environ.get("TESSERACT_CMD", "")

# ---------------------------------------------------------------------------
# Model files (all resolved relative to MODELS_DIR)
# ---------------------------------------------------------------------------

MODEL_PATHS = {
    "general": os.path.join(MODELS_DIR, "yolov8n.pt"),
    "signs": os.path.join(MODELS_DIR, "best_signs_v1.pt"),
    "doors_trees": os.path.join(MODELS_DIR, "tree-door.pt"),
    "stairs_crossing": os.path.join(MODELS_DIR, "best_v3.pt"),
    "potholes": os.path.join(MODELS_DIR, "road_damage_best.pt"),
    "currency": os.path.join(MODELS_DIR, "currency.pt"),
    "coins": os.path.join(MODELS_DIR, "best_1.pt"),
}

# ---------------------------------------------------------------------------
# Confidence thresholds
# ---------------------------------------------------------------------------

YOLO_CONF = 0.55
SIGNS_CONF = 0.45
DOORS_TREES_CONF = 0.80
CURRENCY_CONF = 0.60
COIN_CONF = 0.60
STAIRS_CROSSING_CONF = 0.55
POTHOLE_CONF = 0.65
POTHOLE_MIN_GROUND_FRAC = 0.45

# ---------------------------------------------------------------------------
# OCR
# ---------------------------------------------------------------------------

# Google AI Studio Gemini API
# Get your API key from:
# https://aistudio.google.com/apikey

GEMINI_API_KEY = os.environ.get("GEMINI_API_KEY", "")
GEMINI_MODEL = os.environ.get("GEMINI_MODEL", "gemini-2.5-flash")

# OCR strategy
# Tesseract runs locally.
# TrOCR is used as an additional local handwriting recognition engine.

OCR_STRATEGY = os.environ.get("OCR_STRATEGY", "tesseract_first")

TESSERACT_LANGS = "eng+hin+mar"
SUPPORTED_LANGS = {"en", "hi", "mr"}
DEFAULT_APP_LANGUAGE = "en"

# ---------------------------------------------------------------------------
# Navigation / routing
# ---------------------------------------------------------------------------

# Optional OpenRouteService key.
# Without it, routing falls back to the free public OSRM demo server.

ORS_API_KEY = os.environ.get("ORS_API_KEY", "")

# ---------------------------------------------------------------------------
# Debugging
# ---------------------------------------------------------------------------

# /detect and /describe-scene poll several times a second.
# Frame-quality debug logging is off by default.
# Set DEBUG_FRAME_QUALITY=1 to enable it.

DEBUG_FRAME_QUALITY = os.environ.get("DEBUG_FRAME_QUALITY", "0") == "1"
