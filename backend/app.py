from flask import Flask, jsonify, request, send_from_directory, Response
from flask_cors import CORS
from PIL import Image
import cv2
import pytesseract
import threading
import time
import random
import webbrowser
import os
import re
import io
import base64
import math
import unicodedata
import asyncio
import requests
import numpy as np
# Heavy AI libraries are imported only when an AI feature is requested.
torch = None
YOLO = None
_TORCH_DEVICE = "cpu"
_TORCH_READY = False
from langdetect import detect as _langdetect_detect, DetectorFactory as _LangDetectorFactory, LangDetectException
from deep_translator import GoogleTranslator


try:
    import edge_tts
    _EDGE_TTS_AVAILABLE = True
except ImportError:
    edge_tts = None
    _EDGE_TTS_AVAILABLE = False

import config
# Lazy AI library initialization
torch = None
YOLO = None


BlipProcessor = None
BlipForConditionalGeneration = None
TrOCRProcessor = None
VisionEncoderDecoderModel = None

# Transformers models are imported only when first needed.
_BLIP_AVAILABLE = True
_TROCR_AVAILABLE = True
_TRANSFORMERS_READY = False
_TRANSFORMERS_LOCK = threading.Lock()


def _ensure_transformers_loaded():
    global BlipProcessor, BlipForConditionalGeneration
    global TrOCRProcessor, VisionEncoderDecoderModel
    global _BLIP_AVAILABLE, _TROCR_AVAILABLE
    global _TRANSFORMERS_READY

    if _TRANSFORMERS_READY:
        return True

    with _TRANSFORMERS_LOCK:
        if _TRANSFORMERS_READY:
            return True

        try:
            from transformers import (
                BlipProcessor as _BlipProcessor,
                BlipForConditionalGeneration as _BlipForConditionalGeneration,
                TrOCRProcessor as _TrOCRProcessor,
                VisionEncoderDecoderModel as _VisionEncoderDecoderModel
            )

            BlipProcessor = _BlipProcessor
            BlipForConditionalGeneration = _BlipForConditionalGeneration
            TrOCRProcessor = _TrOCRProcessor
            VisionEncoderDecoderModel = _VisionEncoderDecoderModel

            _TRANSFORMERS_READY = True
            return True

        except Exception as e:
            _BLIP_AVAILABLE = False
            _TROCR_AVAILABLE = False
            print(f"[Transformers] Initialization failed: {e}")
            return False


_TORCH_DEVICE = "cpu"
_TORCH_READY = False

_TORCH_LOCK = threading.Lock()


def _ensure_torch_loaded():
    global torch, _TORCH_DEVICE, _TORCH_READY

    if _TORCH_READY:
        return True

    with _TORCH_LOCK:
        if _TORCH_READY:
            return True

        try:
            import torch as _torch

            _torch.set_num_threads(
                max(1, int(os.getenv("TORCH_NUM_THREADS", "4" if os.name == "nt" else "1")))
            )
            torch = _torch

            _TORCH_DEVICE = (
                "cuda" if torch.cuda.is_available() else "cpu"
            )

            _TORCH_READY = True
            print(f"[Device] Running inference on: {_TORCH_DEVICE}")
            return True

        except Exception as e:
            print(f"[Torch] Initialization failed: {e}")
            return False


def _ensure_yolo_loaded():
    global YOLO

    if YOLO is not None:
        return True

    if not _ensure_torch_loaded():
        return False

    try:
        from ultralytics import YOLO as _YOLO
        YOLO = _YOLO
        return True

    except Exception as e:
        print(f"[YOLO] Initialization failed: {e}")
        return False
_LangDetectorFactory.seed = 0  

# PyTorch is loaded only when an AI feature needs it.
# This keeps startup memory usage lower on Render Free.
_CPU_COUNT = os.cpu_count() or 2
_TORCH_DEVICE = "cpu"
print("[Device] PyTorch will initialize lazily when required.")

BACKEND_DIR  = config.BACKEND_DIR
FRONTEND_DIR = config.FRONTEND_DIR

app = Flask(__name__)
CORS(app)

if config.TESSERACT_CMD:
    pytesseract.pytesseract.tesseract_cmd = config.TESSERACT_CMD

# ---------------------------------------------------------------------------
# Lazy YOLO model loading
# ---------------------------------------------------------------------------
# Loading + warming up 7 YOLO models used to happen here, at import time,
# before Flask ever started listening. That's why the frontend's "Backend:
# checking..." indicator could sit red for 10-30+ seconds after launch: the
# process hadn't reached app.run() yet, so nothing was answering /ping.
#
# Instead we load each model lazily (on first actual use) and cache it,
# exactly like _ensure_trocr_loaded()/_ensure_blip_loaded() already do below.
# This lets app.run() happen almost immediately, so /ping responds right
# away and the frontend shows "connected" within a second or two. We also
# kick off a background thread that warms every model up right after
# startup, so the first real detection request isn't the one paying the
# loading cost.
_MODEL_CACHE = {}
_MODEL_LOCK = threading.Lock()


def _load_yolo(key, path, warmup_shape=(480, 480, 3)):
    """Load and cache a YOLO model only when first required."""

    if key in _MODEL_CACHE:
        return _MODEL_CACHE[key]

    with _MODEL_LOCK:
        if key in _MODEL_CACHE:
            return _MODEL_CACHE[key]

        try:
            if not _ensure_yolo_loaded():
                print(f"[Models] YOLO unavailable. Skipping '{key}'.")
                return None

            print(f"[Models] Loading '{key}' model (first use)...")

            m = YOLO(path)

            m(
                np.zeros(warmup_shape, dtype="uint8"),
                device=_TORCH_DEVICE,
                verbose=False
            )

            print(f"[Models] '{key}' model ready.")

        except Exception as e:
            print(f"[Models] Could not load '{key}' model: {e}")
            m = None

        _MODEL_CACHE[key] = m
        return m


def get_model():
    return _load_yolo("general", config.MODEL_PATHS["general"])

def get_model_signs():
    return _load_yolo("signs", config.MODEL_PATHS["signs"])

def get_model_doors_trees():
    return _load_yolo("doors_trees", config.MODEL_PATHS["doors_trees"])

def get_model_stairs_crossing():
    return _load_yolo("stairs_crossing", config.MODEL_PATHS["stairs_crossing"])

def get_model_potholes():
    return _load_yolo("potholes", config.MODEL_PATHS["potholes"], warmup_shape=(640, 640, 3))

def get_model_currency():
    return _load_yolo("currency", config.MODEL_PATHS["currency"])

def get_model_coins():
    return _load_yolo("coins", config.MODEL_PATHS["coins"])


def _warm_all_models_background():
    """Load every YOLO model in the background right after startup, so
    Flask is already accepting connections (and /ping already responds)
    while this runs."""
    for fn in (get_model, get_model_signs, get_model_doors_trees,
               get_model_stairs_crossing, get_model_potholes,
               get_model_currency, get_model_coins):
        fn()
    print("[Models] All YOLO models warmed up.")

YOLO_CONF                = config.YOLO_CONF
SIGNS_CONF                = config.SIGNS_CONF
DOORS_TREES_CONF          = config.DOORS_TREES_CONF
CURRENCY_CONF             = config.CURRENCY_CONF
COIN_CONF                 = config.COIN_CONF
STAIRS_CROSSING_CONF      = config.STAIRS_CROSSING_CONF
POTHOLE_CONF              = config.POTHOLE_CONF
POTHOLE_MIN_GROUND_FRAC   = config.POTHOLE_MIN_GROUND_FRAC


# OCR configuration
GEMINI_API_KEY = config.GEMINI_API_KEY
GEMINI_MODEL = config.GEMINI_MODEL

print("[OCR] Gemini:", "enabled" if GEMINI_API_KEY else "DISABLED — set GEMINI_API_KEY in backend/.env")

SUPPORTED_LANGS = config.SUPPORTED_LANGS
_app_language = config.DEFAULT_APP_LANGUAGE
TESSERACT_LANGS = config.TESSERACT_LANGS
_DEVANAGARI_RE = re.compile(r'[\u0900-\u097F]')


def detect_ocr_language(text):
    if not text or not str(text).strip():
        return "en"
    t = str(text)
    deva = sum(1 for c in t if "\u0900" <= c <= "\u097F")
    latin = sum(1 for c in t if ("A" <= c <= "Z") or ("a" <= c <= "z"))
    if deva == 0:
        return "en"
    # Mostly English with a few Hindi words — speak in English.
    if latin > max(deva * 2, 12):
        return "en"
    try:
        detected = _langdetect_detect(t)
    except LangDetectException:
        return "hi"
    return detected if detected in ("hi", "mr") else "hi"


def translate_text(text, source_lang, target_lang):
    if not text or source_lang == target_lang:
        return text, False
    try:
        translated = GoogleTranslator(source=source_lang, target=target_lang).translate(text)
        return translated, True
    except Exception as e:
        print(f"[Translate] {source_lang}->{target_lang} failed: {e}")
        return text, False


LABEL_TRANSLATIONS = {
    "en": {
        "car": "car", "truck": "truck", "bus": "bus", "motorcycle": "motorcycle",
        "bicycle": "bicycle", "person": "person", "door": "door", "window": "window",
        "Tree": "tree", "road-signs": "road sign", "Stair": "stair",
        "zebra-crossing": "zebra crossing",
        "pothole": "pothole", "longitudinal_crack": "longitudinal crack",
        "transverse_crack": "transverse crack", "alligator_crack": "alligator crack",
        "utility_hole": "utility hole",
    },
    "hi": {
        "car": "कार", "truck": "ट्रक", "bus": "बस", "motorcycle": "मोटरसाइकिल",
        "bicycle": "साइकिल", "person": "व्यक्ति", "door": "दरवाज़ा", "window": "खिड़की",
        "Tree": "पेड़", "road-signs": "सड़क संकेत", "Stair": "सीढ़ी",
        "zebra-crossing": "ज़ेबरा क्रॉसिंग",
        "pothole": "गड्ढा", "longitudinal_crack": "लंबवत दरार",
        "transverse_crack": "आड़ी दरार", "alligator_crack": "मगरमच्छ दरार",
        "utility_hole": "मेनहोल",
    },
    "mr": {
        "car": "कार", "truck": "ट्रक", "bus": "बस", "motorcycle": "मोटरसायकल",
        "bicycle": "सायकल", "person": "व्यक्ती", "door": "दरवाजा", "window": "खिडकी",
        "Tree": "झाड", "road-signs": "रस्ता चिन्ह", "Stair": "पायरी",
        "zebra-crossing": "झेब्रा क्रॉसिंग",
        "pothole": "खड्डा", "longitudinal_crack": "लांब भेग",
        "transverse_crack": "आडवी भेग", "alligator_crack": "मगर भेग",
        "utility_hole": "मॅनहोल",
    },
}

POSITION_TRANSLATIONS = {
    "en": {"on your left": "on your left", "on your right": "on your right", "ahead": "ahead"},
    "hi": {"on your left": "आपके बाईं ओर", "on your right": "आपके दाईं ओर", "ahead": "आगे"},
    "mr": {"on your left": "तुमच्या डावीकडे", "on your right": "तुमच्या उजवीकडे", "ahead": "पुढे"},
}

DISTANCE_UNIT_TRANSLATIONS = {
    "en": "meters away",
    "hi": "मीटर दूर",
    "mr": "मीटर अंतरावर",
}

# NOTE: currency message tables now live in the CURRENCY section below.

COLOR_REFERENCE_RGB = {
    "red":          (200, 30, 30),
    "dark red":     (120, 15, 15),
    "maroon":       (110, 20, 35),
    "pink":         (240, 130, 170),
    "light pink":   (250, 190, 205),
    "hot pink":     (255, 60, 140),
    "orange":       (255, 140, 0),
    "peach":        (255, 190, 150),
    "brown":        (120, 70, 40),
    "dark brown":   (70, 40, 20),
    "tan":          (200, 165, 120),
    "beige":        (225, 200, 165),
    "yellow":       (255, 220, 30),
    "light yellow": (255, 245, 150),
    "gold":         (210, 170, 30),
    "olive":        (110, 110, 20),
    "green":        (30, 150, 40),
    "dark green":   (0, 90, 30),
    "light green":  (150, 220, 130),
    "lime green":   (150, 230, 30),
    "mint green":   (150, 230, 190),
    "teal":         (0, 120, 120),
    "turquoise":    (40, 200, 190),
    "cyan":         (40, 200, 210),
    "sky blue":     (110, 180, 240),
    "light blue":   (150, 200, 240),
    "blue":         (30, 90, 220),
    "dark blue":    (10, 40, 130),
    "navy blue":    (10, 30, 100),
    "purple":       (130, 40, 160),
    "dark purple":  (75, 20, 100),
    "lavender":     (190, 160, 230),
    "violet":       (150, 80, 200),
    "magenta":      (200, 30, 140),
    "black":        (20, 20, 20),
    "dark gray":    (80, 80, 80),
    "gray":         (130, 130, 130),
    "light gray":   (190, 190, 190),
    "silver":       (200, 200, 200),
    "white":        (245, 245, 245),
    "off white":    (235, 230, 220),
    "cream":        (255, 240, 210),
}

COLOR_NAME_TRANSLATIONS = {
    "en": {name: name for name in COLOR_REFERENCE_RGB},
    "hi": {
        "red": "लाल", "dark red": "गहरा लाल", "maroon": "मैरून",
        "pink": "गुलाबी", "light pink": "हल्का गुलाबी", "hot pink": "गहरा गुलाबी",
        "orange": "नारंगी", "peach": "आड़ू रंग",
        "brown": "भूरा", "dark brown": "गहरा भूरा", "tan": "हल्का भूरा", "beige": "बेज",
        "yellow": "पीला", "light yellow": "हल्का पीला", "gold": "सुनहरा", "olive": "जैतूनी",
        "green": "हरा", "dark green": "गहरा हरा", "light green": "हल्का हरा",
        "lime green": "चमकीला हरा", "mint green": "पुदीना हरा",
        "teal": "गहरा फ़िरोज़ी", "turquoise": "फ़िरोज़ी", "cyan": "सियान",
        "sky blue": "आसमानी नीला", "light blue": "हल्का नीला", "blue": "नीला",
        "dark blue": "गहरा नीला", "navy blue": "गहरा नीला",
        "purple": "बैंगनी", "dark purple": "गहरा बैंगनी", "lavender": "हल्का बैंगनी",
        "violet": "जामुनी", "magenta": "गहरा गुलाबी",
        "black": "काला", "dark gray": "गहरा स्लेटी", "gray": "स्लेटी",
        "light gray": "हल्का स्लेटी", "silver": "सिल्वर",
        "white": "सफ़ेद", "off white": "हल्का सफ़ेद", "cream": "क्रीम रंग",
    },
    "mr": {
        "red": "लाल", "dark red": "गडद लाल", "maroon": "मरून",
        "pink": "गुलाबी", "light pink": "फिकट गुलाबी", "hot pink": "गडद गुलाबी",
        "orange": "नारिंगी", "peach": "पीच रंग",
        "brown": "तपकिरी", "dark brown": "गडद तपकिरी", "tan": "फिकट तपकिरी", "beige": "बेज",
        "yellow": "पिवळा", "light yellow": "फिकट पिवळा", "gold": "सोनेरी", "olive": "ऑलिव्ह",
        "green": "हिरवा", "dark green": "गडद हिरवा", "light green": "फिकट हिरवा",
        "lime green": "चमकदार हिरवा", "mint green": "मिंट हिरवा",
        "teal": "गडद फिरोजी", "turquoise": "फिरोजी", "cyan": "सायन",
        "sky blue": "आकाशी निळा", "light blue": "फिकट निळा", "blue": "निळा",
        "dark blue": "गडद निळा", "navy blue": "गडद निळा",
        "purple": "जांभळा", "dark purple": "गडद जांभळा", "lavender": "फिकट जांभळा",
        "violet": "जांभळट", "magenta": "गडद गुलाबी",
        "black": "काळा", "dark gray": "गडद राखाडी", "gray": "राखाडी",
        "light gray": "फिकट राखाडी", "silver": "चंदेरी",
        "white": "पांढरा", "off white": "फिकट पांढरा", "cream": "क्रीम रंग",
    },
}
PATTERN_TRANSLATIONS = {
    "en": {"striped": "striped", "checked": "checked", "patterned": "patterned"},
    "hi": {"striped": "धारीदार", "checked": "चेक वाला", "patterned": "छपाई वाला"},
    "mr": {"striped": "पट्टेदार", "checked": "चौकड़ीचा", "patterned": "नक्षीदार"},
}

COLOR_MESSAGE_TRANSLATIONS = {
    "en": "This looks like a {tone} {color}",
    "hi": "यह {tone} {color} रंग है",
    "mr": "हा {tone} {color} रंग आहे",
}

COLOR_PATTERN_MESSAGE_TRANSLATIONS = {
    "en": "This looks like a {tone} {color}, {pattern}",
    "hi": "यह {tone} {color} रंग है, {pattern}",
    "mr": "हा {tone} {color} रंग आहे, {pattern}",
}


def _rgb_to_lab(rgb):
    arr = np.uint8([[list(rgb)]])
    return cv2.cvtColor(arr, cv2.COLOR_RGB2LAB)[0][0].astype(np.float32)

COLOR_REFERENCE_LAB = {
    name: _rgb_to_lab(rgb) for name, rgb in COLOR_REFERENCE_RGB.items()
}

ACHROMATIC_NAMES = {"black", "dark gray", "gray", "light gray", "silver", "white", "off white", "cream"}
CHROMATIC_REFERENCE_LAB = {n: v for n, v in COLOR_REFERENCE_LAB.items() if n not in ACHROMATIC_NAMES}

COLOR_SATURATION_THRESHOLD = 35
# Lab chroma = sqrt((a-128)^2 + (b-128)^2). More stable than HSV S under
# uneven phone-camera lighting for deciding "is this gray vs colored".
COLOR_CHROMA_THRESHOLD = 14.0


def _classify_achromatic(lab, hsv_v=None):
    """Buckets a near-neutral pixel by brightness (Lab L) and warm tint (b)."""
    L = float(lab[0])
    warmth = float(lab[2]) - 128.0  # b channel, centered at 0
    # Prefer HSV V when available — tracks perceived brightness better on phones.
    brightness = float(hsv_v) if hsv_v is not None else (L / 255.0) * 255.0

    if brightness < 40 or L < 40:
        return "black"
    if brightness < 85 or L < 85:
        return "dark gray"
    if brightness < 140 or L < 135:
        return "gray"
    if warmth > 14 and brightness > 150:
        return "cream"
    if warmth > 6 and brightness > 170:
        return "off white"
    if brightness < 175:
        return "light gray"
    if brightness < 210:
        return "silver"
    return "white"


def _hex_to_lab(hex_str):
    hex_str = hex_str.lstrip('#')
    r, g, b = int(hex_str[0:2], 16), int(hex_str[2:4], 16), int(hex_str[4:6], 16)
    return _rgb_to_lab((r, g, b))


# Precompute everyday palette as float arrays for vectorized matching.
_CHROMATIC_NAMES = list(CHROMATIC_REFERENCE_LAB.keys())
_CHROMATIC_LAB_ARR = np.array([CHROMATIC_REFERENCE_LAB[n] for n in _CHROMATIC_NAMES], dtype=np.float32)
_CHROMATIC_HSV = {}
for _cname, _crgb in COLOR_REFERENCE_RGB.items():
    if _cname in ACHROMATIC_NAMES:
        continue
    _bgr = np.uint8([[[_crgb[2], _crgb[1], _crgb[0]]]])
    _CHROMATIC_HSV[_cname] = cv2.cvtColor(_bgr, cv2.COLOR_BGR2HSV)[0][0].astype(np.float32)


def _center_roi(frame, frac=0.5):
    h, w = frame.shape[:2]
    ch, cw = max(1, int(h * frac)), max(1, int(w * frac))
    y0, x0 = (h - ch) // 2, (w - cw) // 2
    return frame[y0:y0 + ch, x0:x0 + cw]


def _hue_distance(h1, h2):
    """Circular distance on OpenCV hue wheel (0..179)."""
    d = abs(float(h1) - float(h2)) % 180.0
    return min(d, 180.0 - d)


def _name_from_hsv(h, s, v):
    """
    Everyday color name from HSV. Hue-first matching is far more reliable
    for camera frames than Lab nearest-neighbor alone (which confuses
    brown/orange/red and blue/purple under phone auto-WB).
    """
    h, s, v = float(h), float(s), float(v)

    if v < 38:
        return "black"
    if s < COLOR_SATURATION_THRESHOLD:
        # Map neutrals by brightness
        if v < 55:
            return "black"
        if v < 100:
            return "dark gray"
        if v < 150:
            return "gray"
        if v < 190:
            return "light gray"
        if v < 225:
            return "silver"
        return "white"

    # Chromatic — hue bands (OpenCV H is 0..179)
    # Red wraps around 0.
    if h < 8 or h >= 170:
        if v < 90:
            return "dark red" if s > 80 else "maroon"
        if s > 140 and v > 160:
            return "hot pink" if h >= 160 else "red"
        if v > 200 and s < 120:
            return "light pink" if h >= 155 else "pink"
        return "red"
    if h < 20:
        # Orange / brown — low value = brown, high = orange/peach
        if v < 125 and s > 50:
            return "dark brown" if v < 75 else "brown"
        if v > 190 and s < 140:
            return "peach"
        return "orange"
    if h < 38:
        # Yellow family (pure yellow ~25–32 on OpenCV hue)
        if v < 115 and s > 55:
            return "olive" if h >= 28 else "brown"
        if v > 210 and s < 110:
            return "light yellow"
        if 50 < s < 170 and 130 < v < 205 and h < 34:
            return "gold"
        return "yellow"
    if h < 50:
        if v < 130:
            return "olive"
        return "lime green" if s > 120 else "light green"
    if h < 85:
        if v < 90:
            return "dark green"
        if v > 190 and s < 120:
            return "light green"
        if h > 70 and v > 160:
            return "mint green"
        return "green"
    if h < 95:
        return "teal" if v < 155 else "turquoise"
    if h < 105:
        return "cyan" if v > 140 else "teal"
    if h < 125:
        if v < 90:
            return "navy blue" if v < 70 else "dark blue"
        if v > 180 and s < 130:
            return "sky blue" if h < 115 else "light blue"
        return "blue"
    if h < 140:
        if v < 100:
            return "dark blue" if h < 132 else "dark purple"
        if v > 180 and s < 120:
            return "lavender"
        return "purple" if h >= 130 else "blue"
    if h < 158:
        if v < 100:
            return "dark purple"
        if v > 180 and s < 130:
            return "lavender"
        return "violet" if h > 148 else "purple"
    # 158..170 — magenta / pink
    if v < 100:
        return "maroon"
    if s > 140:
        return "magenta" if h < 165 else "hot pink"
    return "pink"


def _dominant_color_bgr(roi):
    """
    Dominant object color from the center ROI.
    Prefers the most saturated / chromatic cluster (what the user is aiming
    at) over the largest cluster (often wall/background).
    Does NOT apply gray-world WB — that destroys true hue on solid-colored
    objects that fill the ROI.
    """
    # Inner core of the ROI — ignore edges that often include background.
    core = _center_roi(roi, frac=0.72)
    small = cv2.resize(core, (80, 80), interpolation=cv2.INTER_AREA)
    hsv = cv2.cvtColor(small, cv2.COLOR_BGR2HSV).astype(np.float32)
    h_ch, s_ch, v_ch = hsv[:, :, 0], hsv[:, :, 1], hsv[:, :, 2]

    # Drop specular glare and crushed blacks.
    usable = (v_ch > 18) & (v_ch < 250)
    data_all = small.reshape((-1, 3)).astype(np.float32)
    hsv_all = hsv.reshape((-1, 3))
    mask_flat = usable.reshape(-1)
    data = data_all[mask_flat] if int(mask_flat.sum()) >= 40 else data_all
    hsv_data = hsv_all[mask_flat] if int(mask_flat.sum()) >= 40 else hsv_all

    if len(data) < 20:
        return np.median(data_all, axis=0)

    # Fast path: if the ROI is clearly one strong hue, use saturation-weighted
    # mean of the chromatic pixels — more stable than k-means on phone noise.
    sat = hsv_data[:, 1]
    chromatic = sat >= COLOR_SATURATION_THRESHOLD
    chroma_frac = float(chromatic.mean()) if len(chromatic) else 0.0

    if chroma_frac >= 0.22:
        chroma_px = data[chromatic]
        chroma_hsv = hsv_data[chromatic]
        weights = np.clip(chroma_hsv[:, 1] / 255.0, 0.15, 1.0) ** 1.5
        weights = weights / weights.sum()
        # Hue is circular — average via unit vectors on the OpenCV hue wheel.
        hue_rad = chroma_hsv[:, 0] * (2.0 * math.pi / 180.0)
        mean_h = (math.atan2(
            float(np.sum(np.sin(hue_rad) * weights)),
            float(np.sum(np.cos(hue_rad) * weights)),
        ) * 180.0 / (2.0 * math.pi)) % 180.0
        mean_s = float(np.sum(chroma_hsv[:, 1] * weights))
        mean_v = float(np.sum(chroma_hsv[:, 2] * weights))
        hsv_pix = np.uint8([[[int(mean_h), int(mean_s), int(mean_v)]]])
        return cv2.cvtColor(hsv_pix, cv2.COLOR_HSV2BGR)[0][0].astype(np.float32)

    # Mostly neutral surface — median of usable pixels.
    return np.median(data, axis=0).astype(np.float32)


LOW_LIGHT_L_THRESHOLD = 70


def _lab_chroma(lab):
    da = float(lab[1]) - 128.0
    db = float(lab[2]) - 128.0
    return math.sqrt(da * da + db * db)


def nearest_color_name(bgr_pixel):
    """Returns (name, distance) — HSV hue-first, Lab refinement for ties."""
    b, g, r = [float(c) for c in bgr_pixel]
    b_i, g_i, r_i = [int(np.clip(c, 0, 255)) for c in (b, g, r)]
    hsv = cv2.cvtColor(np.uint8([[[b_i, g_i, r_i]]]), cv2.COLOR_BGR2HSV)[0][0]
    h, s, v = int(hsv[0]), int(hsv[1]), int(hsv[2])
    lab = _rgb_to_lab((r_i, g_i, b_i))
    chroma = _lab_chroma(lab)

    # Neutrals / very dark
    if v < 38 or (chroma < COLOR_CHROMA_THRESHOLD and s < COLOR_SATURATION_THRESHOLD):
        return _classify_achromatic(lab, hsv_v=v), 0.0
    if lab[0] < LOW_LIGHT_L_THRESHOLD and s < 50:
        return _classify_achromatic(lab, hsv_v=v), 0.0

    hsv_name = _name_from_hsv(h, s, v)

    # Lab nearest neighbor among palette entries close in hue — picks better
    # shade (e.g. navy vs blue) without jumping to a wrong family.
    best_name, best_dist = hsv_name, float("inf")
    for name, ref_hsv in _CHROMATIC_HSV.items():
        if _hue_distance(h, ref_hsv[0]) > 18:
            continue
        ref_lab = CHROMATIC_REFERENCE_LAB[name]
        dl = lab[0] - ref_lab[0]
        da = lab[1] - ref_lab[1]
        db = lab[2] - ref_lab[2]
        dist = float(np.sqrt(0.25 * dl * dl + da * da + db * db))
        if dist < best_dist:
            best_name, best_dist = name, dist

    # If no Lab neighbor in-hue, keep the HSV band name.
    if best_dist == float("inf"):
        return hsv_name, 0.0

    # Trust HSV band when Lab picks a conflicting hue family.
    if _hue_distance(h, _CHROMATIC_HSV.get(best_name, hsv)[0]) > 22:
        return hsv_name, best_dist

    return best_name, best_dist


def describe_color_quality(bgr_pixel):
    pixel = np.clip(np.asarray(bgr_pixel, dtype=np.float32), 0, 255).astype(np.uint8)
    hsv = cv2.cvtColor(pixel.reshape(1, 1, 3), cv2.COLOR_BGR2HSV)[0][0]
    s, v = int(hsv[1]), int(hsv[2])

    if v < 55:
        return "dark"
    if v > 205 and s < 55:
        return "light"
    if s > 170:
        return "bright, vivid"
    if s < 55:
        return "dull, muted"
    return "medium"


TONE_TRANSLATIONS = {
    "en": {"dark": "dark", "light": "light", "bright, vivid": "bright, vivid",
           "dull, muted": "dull, muted", "medium": "medium"},
    "hi": {"dark": "गहरा", "light": "हल्का", "bright, vivid": "चमकीला",
           "dull, muted": "फीका", "medium": "सामान्य"},
    "mr": {"dark": "गडद", "light": "फिकट", "bright, vivid": "चमकदार",
           "dull, muted": "मंद", "medium": "मध्यम"},
}


def classify_pattern(gray_roi):
    """
    Fabric-aware pattern guess. Old Canny+Hough path called almost every
    wrinkled shirt "striped" because clothing folds look like parallel lines.
    Require a clear repeating stripe/check signal in projection profiles.
    """
    gray = cv2.resize(gray_roi, (160, 160), interpolation=cv2.INTER_AREA)
    gray = cv2.GaussianBlur(gray, (3, 3), 0)
    edges = cv2.Canny(gray, 60, 160)
    edge_density = float(np.count_nonzero(edges)) / edges.size

    if edge_density < 0.025:
        return "solid", edge_density

    # Projection profiles: real stripes create strong periodic peaks.
    row_var = float(np.var(gray.mean(axis=1)))
    col_var = float(np.var(gray.mean(axis=0)))
    # Normalize roughly by intensity scale
    intensity = max(float(gray.mean()), 1.0)
    row_score = row_var / (intensity * intensity)
    col_score = col_var / (intensity * intensity)

    lines = cv2.HoughLinesP(
        edges, 1, np.pi / 180, threshold=40, minLineLength=40, maxLineGap=6
    )
    if lines is None or len(lines) < 6:
        # Some texture but no strong geometry → patterned only if busy edges
        if edge_density > 0.08 and max(row_score, col_score) > 0.002:
            return "patterned", edge_density
        return "solid", edge_density

    lines = lines.reshape(-1, 4)
    angles = np.array([
        math.degrees(math.atan2(y2 - y1, x2 - x1)) % 180
        for (x1, y1, x2, y2) in lines
    ])
    hist, _ = np.histogram(angles, bins=18, range=(0, 180))
    total = float(hist.sum()) or 1.0
    order = np.argsort(hist)[::-1]
    top1_share = hist[order[0]] / total
    top2_share = hist[order[1]] / total if len(order) > 1 else 0.0
    peak1_angle = order[0] * 10 + 5
    peak2_angle = order[1] * 10 + 5
    angle_gap = abs(peak1_angle - peak2_angle)
    angle_gap = min(angle_gap, 180 - angle_gap)

    # Checked: two strong perpendicular families + high edge density
    if (
        top1_share > 0.32 and top2_share > 0.22
        and 70 <= angle_gap <= 110
        and edge_density > 0.06
        and row_score > 0.0015 and col_score > 0.0015
    ):
        return "checked", edge_density

    # Striped: one dominant angle family AND strong 1D projection variance
    stripe_proj = max(row_score, col_score)
    if top1_share > 0.55 and stripe_proj > 0.0035 and edge_density > 0.05 and len(lines) >= 8:
        return "striped", edge_density

    if edge_density > 0.09:
        return "patterned", edge_density
    return "solid", edge_density


def _person_torso_roi(frame):
    """
    Find the largest 'person' box and return a torso crop (dress/shirt area).
    Falls back to None if YOLO isn't ready or nobody is in frame.
    """
    try:
        model = get_model()
    except Exception:
        return None

    try:
        results = model(
            frame, conf=0.35, imgsz=416, device=_TORCH_DEVICE,
            verbose=False, half=(_TORCH_DEVICE == "cuda"), classes=[0],
        )
    except Exception as e:
        print(f"[Color] person detect failed: {e}")
        return None

    best = None
    best_area = 0
    h, w = frame.shape[:2]
    for result in results:
        names = result.names if hasattr(result, "names") else model.names
        for box in result.boxes:
            cls_id = int(box.cls)
            label = names.get(cls_id, names[cls_id] if isinstance(names, (list, dict)) else "person")
            if str(label).lower() != "person":
                continue
            x1, y1, x2, y2 = [int(v) for v in box.xyxy[0].tolist()]
            area = max(0, x2 - x1) * max(0, y2 - y1)
            if area > best_area:
                best_area = area
                best = (x1, y1, x2, y2)

    if best is None or best_area < (h * w) * 0.008:
        return None

    x1, y1, x2, y2 = best
    bw, bh = x2 - x1, y2 - y1
    # Torso / dress band: skip head (~top 22%), skip legs (~bottom 25%)
    ty1 = y1 + int(bh * 0.22)
    ty2 = y1 + int(bh * 0.78)
    tx1 = x1 + int(bw * 0.18)
    tx2 = x2 - int(bw * 0.18)
    tx1, ty1 = max(0, tx1), max(0, ty1)
    tx2, ty2 = min(w, tx2), min(h, ty2)
    if tx2 - tx1 < 20 or ty2 - ty1 < 20:
        return None
    return frame[ty1:ty2, tx1:tx2].copy()


def _boost_low_light_bgr(roi):
    """Lift underexposed clothing so hue/saturation become readable."""
    hsv = cv2.cvtColor(roi, cv2.COLOR_BGR2HSV).astype(np.float32)
    v_mean = float(hsv[:, :, 2].mean())
    if v_mean >= 70:
        return roi
    # Scale V toward a usable mid range without blowing highlights.
    target = 110.0
    scale = min(2.8, target / max(v_mean, 1.0))
    hsv[:, :, 2] = np.clip(hsv[:, :, 2] * scale, 0, 255)
    # Slight saturation recovery after lift
    hsv[:, :, 1] = np.clip(hsv[:, :, 1] * min(1.35, 0.85 + scale * 0.15), 0, 255)
    return cv2.cvtColor(hsv.astype(np.uint8), cv2.COLOR_HSV2BGR)


def _clothing_blip_analysis(crop_bgr):
    """
    AI clothing/color description — this is the authoritative Color result.
    Tries a few short prompts and returns the clearest caption.
    """
    if not _ensure_blip_loaded():
        return None
    try:
        h, w = crop_bgr.shape[:2]
        max_side = 448
        if max(h, w) > max_side:
            scale = max_side / max(h, w)
            crop_bgr = cv2.resize(
                crop_bgr, (int(w * scale), int(h * scale)), interpolation=cv2.INTER_AREA
            )
        rgb = cv2.cvtColor(crop_bgr, cv2.COLOR_BGR2RGB)
        image = Image.fromarray(rgb)

        prompts = (
            "a photo of clothing that is",
            "the person is wearing",
            "the fabric color is",
        )
        best = None
        for prompt in prompts:
            inputs = _blip_processor(images=image, text=prompt, return_tensors="pt").to(_TORCH_DEVICE)
            with torch.inference_mode():
                out = _blip_model.generate(
                    **inputs,
                    max_new_tokens=32,
                    num_beams=3 if _TORCH_DEVICE == "cuda" else 2,
                    do_sample=False,
                    early_stopping=True,
                    repetition_penalty=1.2,
                )
            text = _blip_processor.decode(out[0], skip_special_tokens=True).strip()
            low = text.lower().strip()
            for prefix in (prompt.lower(), "a photo of", "the person is wearing", "the fabric color is"):
                if low.startswith(prefix):
                    text = text[len(prefix):].lstrip(" :-,").strip()
                    low = text.lower().strip()
                    break
            text = re.sub(r"\s+", " ", text).strip(" .")
            if len(text) < 3:
                continue
            # Prefer captions that mention a color word
            color_hit = any(
                c in low for c in (
                    "red", "blue", "green", "yellow", "orange", "pink", "purple",
                    "black", "white", "gray", "grey", "brown", "beige", "cream",
                    "maroon", "navy", "teal", "gold", "silver", "violet", "cyan",
                )
            )
            score = len(text) + (40 if color_hit else 0)
            if best is None or score > best[0]:
                best = (score, text)
            if color_hit and len(text) >= 8:
                break

        if not best:
            return None
        return best[1][0].upper() + best[1][1:] if best[1] else None
    except Exception as e:
        print(f"[Color] BLIP clothing analysis failed: {e}")
        return None


def _color_name_from_ai_text(ai_text):
    """Pull a palette color name out of an AI caption when possible."""
    if not ai_text:
        return None
    low = ai_text.lower()
    # Longer / more specific names first
    candidates = sorted(COLOR_REFERENCE_RGB.keys(), key=len, reverse=True)
    for name in candidates:
        if name in low:
            return name
    # Common aliases
    aliases = {
        "grey": "gray", "navy": "navy blue", "sky": "sky blue",
        "floral": None, "striped": None, "checked": None,
    }
    for alias, mapped in aliases.items():
        if alias in low and mapped:
            return mapped
    return None


COLOR_CLOTHING_MESSAGE = {
    "en": "{ai}",
    "hi": "{ai}",
    "mr": "{ai}",
}


LABEL_PLURAL_EN_OVERRIDES = {
    "bus": "buses",
}


def build_message(label, position, dist, lang=None, count=1):
    if lang is None:
        lang = _app_language
    if lang not in SUPPORTED_LANGS:
        lang = "en"

    localized_label    = LABEL_TRANSLATIONS.get(lang, {}).get(label, LABEL_TRANSLATIONS["en"].get(label, label))
    localized_position = POSITION_TRANSLATIONS.get(lang, {}).get(position, position)

    if count and count > 1:
        if lang == "en":
            plural_label = LABEL_PLURAL_EN_OVERRIDES.get(
                label,
                localized_label if localized_label.endswith("s") else localized_label + "s"
            )
        else:
            plural_label = localized_label
        message = f"{count} {plural_label} {localized_position}"
    else:
        message = f"{localized_label} {localized_position}"

    if dist:
        message += f", {dist} {DISTANCE_UNIT_TRANSLATIONS.get(lang, DISTANCE_UNIT_TRANSLATIONS['en'])}"
    return message


MERGE_ACROSS_POSITIONS = {"person"}


def _group_and_build(raw_boxes, lang=None):
    groups = {}
    order = []
    for b in raw_boxes:
        key = (b["label"],) if b["label"] in MERGE_ACROSS_POSITIONS else (b["label"], b["position"])
        if key not in groups:
            groups[key] = []
            order.append(key)
        groups[key].append(b)

    grouped = []
    for key in order:
        items = groups[key]
        label = items[0]["label"]
        count = len(items)
        valid_dists = [i["distance_m"] for i in items if i.get("distance_m") is not None]
        dist = min(valid_dists) if valid_dists else None
        if valid_dists:
            nearest = min(items, key=lambda i: i["distance_m"])
            position = nearest["position"]
        else:
            position = items[0]["position"]
        best_conf = max(i["confidence"] for i in items)
        grouped.append({
            "label":      label,
            "confidence": best_conf,
            "distance_m": dist,
            "position":   position,
            "count":      count,
            "message":    build_message(label, position, dist, lang=lang, count=count),
            "source":     items[0]["source"],
            "bbox":       items[0]["bbox"],
        })
    return grouped


FRAME_SKIP_INTERVAL = 4
# Rotate secondary YOLO models one-at-a-time instead of running all four on
# the same tick. Cuts peak /detect latency ~3-4× on CPU while still refreshing
# each specialty model every FRAME_SKIP_INTERVAL × 4 frames.
_SECONDARY_MODEL_KEYS = ("signs", "doors_trees", "stairs_crossing", "potholes")
YOLO_IMGSZ_GENERAL = 480
YOLO_IMGSZ_SECONDARY = 416
YOLO_IMGSZ_POTHOLE = 480



FOCAL_LENGTH_PX = 600
# Client detect frames are typically ~480px tall; scale focal so distances
# stay consistent after resize (was systematically too far/near).
FOCAL_CALIB_FRAME_H = 480.0

KNOWN_HEIGHTS_M = {
    "person":     1.70,
    "car":        1.45,
    "truck":      2.40,
    "bus":        3.00,
    "motorcycle": 1.20,
    "bicycle":    1.10,
    "dog":        0.50,
    "cat":        0.30,
}

KNOWN_HEIGHTS_SIGNS = {
    "road-signs":     1.50,
}

KNOWN_HEIGHTS_DOORS_TREES = {
    "door":   1.50,
    "window": 1.20,
    "Tree":   3.00,
}

KNOWN_HEIGHTS_STAIRS_CROSSING = {
    "Stair":          1.00,
    "zebra-crossing": 0.50,
}

KNOWN_HEIGHTS_POTHOLE = {
    "pothole":            0.30,
    "longitudinal_crack": 0.15,
    "transverse_crack":   0.15,
    "alligator_crack":    0.30,
    "utility_hole":       0.30,
}

DEFAULT_HEIGHT_M = 1.0
BOX_COLOR         = (0, 255, 0)
BOX_COLOR_SIGNS   = (255, 165, 0)
BOX_COLOR_DOORS_TREES = (255, 0, 255)
BOX_COLOR_STAIRS_CROSSING = (0, 200, 255)
BOX_COLOR_POTHOLE = (0, 0, 255)

MAX_PLAUSIBLE_DISTANCE_M = 15.0

# Temporal smoothing for distance per (label, position)
_distance_history = {}
_DISTANCE_HISTORY_LEN = 5

MIN_BOX_SIZE_PX = 50
MIN_BOX_SIZE_PX_OVERRIDES = {
    "person": 30,
}

LABEL_PRIORITY = {
    "car":        5,
    "truck":      5,
    "bus":        5,
    "motorcycle": 5,
    "bicycle":    4,
    "person":     3,
    "door":       2,
    "Tree":       2,
    "window":     1,
    "road-signs": 1,
    "Stair":      4,   
    "zebra-crossing": 2,
    "pothole":            5,
    "alligator_crack":    3,
    "utility_hole":       3,
    "longitudinal_crack": 2,
    "transverse_crack":   2,
}
DEFAULT_PRIORITY = 1

URGENT_DISTANCE_M = 3.0


def _danger_score(det):
    label_weight = LABEL_PRIORITY.get(det["label"], DEFAULT_PRIORITY)
    dist = det.get("distance_m")
    if dist is None or dist <= 0:
        distance_weight = 1.0
    else:
        distance_weight = max(0.1, (URGENT_DISTANCE_M * 3) - dist)
    return label_weight * distance_weight


def rank_detections(detections):
    return sorted(detections, key=_danger_score, reverse=True)


def estimate_distance_m(label, bbox_height_px, heights=None, frame_h=None, position=None):
    if bbox_height_px <= 0:
        return None
    if heights is None:
        heights = KNOWN_HEIGHTS_M
    real_h = heights.get(label, DEFAULT_HEIGHT_M)
    f = FOCAL_LENGTH_PX
    if frame_h and frame_h > 0:
        f = FOCAL_LENGTH_PX * (float(frame_h) / FOCAL_CALIB_FRAME_H)
    raw = (real_h * f) / float(bbox_height_px)
    if raw <= 0 or raw > MAX_PLAUSIBLE_DISTANCE_M * 1.5:
        return None

    key = (label, position or "ahead")
    hist = _distance_history.setdefault(key, [])
    hist.append(raw)
    while len(hist) > _DISTANCE_HISTORY_LEN:
        hist.pop(0)
    return round(float(np.median(hist)), 2)


def get_position(center_x, frame_width):
    if center_x < frame_width / 3:
        return "on your left"
    if center_x > 2 * frame_width / 3:
        return "on your right"
    return "ahead"


def preprocess_frame(frame):
    # Light blur only — full Lab-CLAHE on every detect poll was a measurable
    # CPU cost for little gain on already-decent phone camera frames.
    return cv2.GaussianBlur(frame, (3, 3), 0)


def draw_box(frame, x1, y1, x2, y2, label, conf, color):
    cv2.rectangle(frame, (int(x1), int(y1)), (int(x2), int(y2)), color, 2)
    text = f"{label} {conf:.0%}" if conf is not None else label
    (tw, th), _ = cv2.getTextSize(text, cv2.FONT_HERSHEY_SIMPLEX, 0.55, 1)
    cv2.rectangle(frame,
                  (int(x1), int(y1) - th - 6),
                  (int(x1) + tw, int(y1)), color, -1)
    cv2.putText(frame, text, (int(x1), int(y1) - 4),
                cv2.FONT_HERSHEY_SIMPLEX, 0.55, (255, 255, 255), 1, cv2.LINE_AA)


# =============================================================================
# CURRENCY
# =============================================================================
KNOWN_DENOMINATIONS_INR = [2000, 500, 200, 100, 50, 20, 10]

INR_NOTE_VALUES = {10, 20, 50, 100, 200, 500, 2000}
INR_COIN_VALUES = {1, 2, 5, 10, 20}

# Labels from a model trained on mixed-currency datasets (e.g. "1 dollar")
# must never be read as rupees.
_NON_INR_WORDS = (
    "dollar", "usd", "euro", "eur", "pound", "gbp", "yen", "jpy", "yuan",
    "cny", "dirham", "aed", "peso", "cent", "franc", "ringgit", "baht",
    "rand", "taka", "riyal", "won",
)

# Most specific phrase first: "one hundred" must win over "one".
_NUMBER_PHRASES = [
    ("two thousand", 2000), ("five hundred", 500), ("two hundred", 200),
    ("one hundred", 100), ("hundred", 100), ("fifty", 50), ("twenty", 20),
    ("ten", 10), ("five", 5), ("two", 2), ("one", 1),
]


def _extract_value_from_label(label):
    low = re.sub(r"[_\-]+", " ", str(label).strip().lower())

    if any(re.search(rf"\b{w}s?\b", low) for w in _NON_INR_WORDS):
        return None

    digits = re.findall(r"\d+", low)
    if digits:
        return int(digits[0])

    for phrase, value in _NUMBER_PHRASES:
        if re.search(rf"\b{phrase}\b", low):
            return value
    return None


def _bbox_iou(a, b):
    ax1, ay1, ax2, ay2 = a
    bx1, by1, bx2, by2 = b
    ix1, iy1 = max(ax1, bx1), max(ay1, by1)
    ix2, iy2 = min(ax2, bx2), min(ay2, by2)
    iw, ih = max(0, ix2 - ix1), max(0, iy2 - iy1)
    inter = iw * ih
    if inter <= 0:
        return 0.0
    area_a = max(0, ax2 - ax1) * max(0, ay2 - ay1)
    area_b = max(0, bx2 - bx1) * max(0, by2 - by1)
    union = area_a + area_b - inter
    return inter / union if union > 0 else 0.0


_currency_names_logged = set()


def _log_model_names_once(key, model):
    if key in _currency_names_logged:
        return
    _currency_names_logged.add(key)
    try:
        print(f"[Currency] '{key}' model classes: {dict(model.names)}")
    except Exception:
        pass


def _box_geometry(x1, y1, x2, y2, frame):
    fh, fw = frame.shape[:2]
    bw, bh = max(0.0, x2 - x1), max(0.0, y2 - y1)
    area_frac = (bw * bh) / float(fw * fh)
    aspect = bw / bh if bh else 0.0
    return bw, bh, area_frac, aspect


def _collect_currency_yolo(frame):
    """
    Run note + coin models, validate every box, then resolve note/coin
    conflicts. Returns a list of detection dicts.
    """
    from concurrent.futures import ThreadPoolExecutor

    def _run_notes():
        out = []
        model = get_model_currency()
        if model is None:
            return out
        _log_model_names_once("notes", model)
        results = model(frame, conf=0.12, imgsz=480, device=_TORCH_DEVICE, verbose=False,
                        half=(_TORCH_DEVICE == "cuda"))
        for result in results:
            for box in result.boxes:
                conf = float(box.conf)
                if conf < CURRENCY_CONF * 0.75:
                    continue
                label = model.names[int(box.cls)]
                value = _extract_value_from_label(label)
                if value is None:
                    print(f"[Currency] notes: ignored label {label!r} (not an INR value)")
                    continue
                x1, y1, x2, y2 = [float(v) for v in box.xyxy[0].tolist()]
                _bw, _bh, area_frac, _aspect = _box_geometry(x1, y1, x2, y2, frame)

                ctype = "coin" if "coin" in str(label).lower() else "note"
                if ctype == "note":
                    if value not in INR_NOTE_VALUES:
                        print(f"[Currency] notes: rejected {label!r} -> {value} is not an INR note value")
                        continue
                    # only drop tiny boxes; folded or tilted notes can look square
                    if area_frac < 0.015:
                        print(f"[Currency] notes: rejected {label!r} too small area={area_frac:.3f}")
                        continue
                elif value not in INR_COIN_VALUES:
                    continue

                out.append({
                    "value": value,
                    "confidence": round(conf, 2),
                    "type": ctype,
                    "source": "currency-model",
                    "bbox": (x1, y1, x2, y2),
                    "label": str(label),
                })
        return out

    def _run_coins():
        out = []
        model = get_model_coins()
        if model is None:
            return out
        _log_model_names_once("coins", model)
        results = model(frame, conf=0.12, imgsz=480, device=_TORCH_DEVICE, verbose=False,
                        half=(_TORCH_DEVICE == "cuda"))
        for result in results:
            for box in result.boxes:
                conf = float(box.conf)
                if conf < COIN_CONF * 0.75:
                    continue
                label = model.names[int(box.cls)]
                value = _extract_value_from_label(label)
                if value is None:
                    print(f"[Currency] coins: ignored label {label!r} (not an INR value)")
                    continue
                if value not in INR_COIN_VALUES:
                    print(f"[Currency] coins: rejected {label!r} -> {value} is not an INR coin value")
                    continue
                x1, y1, x2, y2 = [float(v) for v in box.xyxy[0].tolist()]
                _bw, _bh, area_frac, aspect = _box_geometry(x1, y1, x2, y2, frame)
                # coins are round and small: roughly square, never huge
                if not (0.6 <= aspect <= 1.6) or area_frac > 0.25:
                    print(f"[Currency] coins: rejected {label!r} bad shape aspect={aspect:.2f} area={area_frac:.3f}")
                    continue
                out.append({
                    "value": value,
                    "confidence": round(conf, 2),
                    "type": "coin",
                    "source": "coin-model",
                    "bbox": (x1, y1, x2, y2),
                    "label": str(label),
                })
        return out

    with ThreadPoolExecutor(max_workers=2) as pool:
        f_notes = pool.submit(_run_notes)
        f_coins = pool.submit(_run_coins)
        notes, coins = f_notes.result(), f_coins.result()

    return _resolve_note_coin_conflicts(notes, coins)


def _resolve_note_coin_conflicts(notes, coins):
    """
    The coin model often fires on round emblems / portraits printed on a
    note and calls it a coin. A real coin is small next to a note.
      - coin that is large relative to a note it sits inside -> dropped
      - coin that merely sits inside a confident note        -> kept but 'suspect'
    """
    kept_coins = []
    for c in coins:
        cx1, cy1, cx2, cy2 = c["bbox"]
        c_area = max(1.0, (cx2 - cx1) * (cy2 - cy1))
        ccx, ccy = (cx1 + cx2) / 2.0, (cy1 + cy2) / 2.0
        drop = False
        for n in notes:
            nx1, ny1, nx2, ny2 = n["bbox"]
            n_area = max(1.0, (nx2 - nx1) * (ny2 - ny1))
            inside = nx1 <= ccx <= nx2 and ny1 <= ccy <= ny2
            if not inside:
                continue
            if c_area / n_area > 0.35 or _bbox_iou(c["bbox"], n["bbox"]) > 0.3:
                print(f"[Currency] dropped coin {c['label']!r} ({c['confidence']}) overlapping note "
                      f"{n['label']!r} ({n['confidence']})")
                drop = True
                break
            if n["confidence"] >= 0.5:
                c["suspect"] = True
        if not drop:
            kept_coins.append(c)
    return notes + kept_coins


def _dedupe_currency_detections(detections):
    """Keep high-conf boxes; merge near-duplicates by IoU."""
    detections = sorted(detections, key=lambda d: d["confidence"], reverse=True)
    kept = []
    for det in detections:
        if any(_bbox_iou(det["bbox"], k["bbox"]) > 0.45 for k in kept):
            continue
        kept.append(det)
    return kept


# ---------------------------------------------------------------------------
# Certainty model
#   confirmed : safe to speak as fact and to add to the total
#   uncertain : spoken with "not sure ... may be ..." and never added to total
# ---------------------------------------------------------------------------
CERT_CONFIRMED = "confirmed"
CERT_UNCERTAIN = "uncertain"

CURRENCY_CONFIRMED_CONF = 0.60   # YOLO conf at/above this = confirmed on its own
CURRENCY_MIN_CONF       = 0.35   # between this and CONFIRMED needs colour agreement

# ---------------------------------------------------------------------------
# Colour bands for the current Mahatma Gandhi New Series notes (OpenCV H 0..179)
#   10   chocolate brown        200  bright yellow
#   20   greenish yellow        500  stone grey (LOW saturation, no hue)
#   50   fluorescent blue       2000 magenta (withdrawn 2023, still legal tender)
#   100  lavender
# Colour is only a hint: 20 vs 200 overlap, and 500 matches any grey object.
# So colour can confirm or reject a YOLO guess, but never confirms by itself.
# ---------------------------------------------------------------------------
# (value, h_lo, h_hi, s_lo, s_hi, v_lo, v_hi)
NOTE_COLOR_BANDS = [
    (10,    5,  20,  70, 255,  50, 190),
    (20,   30,  50,  60, 255, 100, 255),
    (200,  18,  34, 110, 255, 170, 255),
    (50,   85, 110,  70, 255, 100, 255),
    (100, 110, 145,  25, 110, 100, 255),
    (500,   0, 179,   0,  45,  90, 200),   # hue ignored, grey only
    (2000, 150, 179,  70, 255,  90, 255),
    (2000,   0,   4,  70, 255,  90, 255),
]


def _note_color_candidates(roi_bgr, max_candidates=2):
    """Return [(value, score), ...] best first. Empty when nothing fits."""
    if roi_bgr is None or roi_bgr.size == 0:
        return []
    small = cv2.resize(roi_bgr, (64, 64), interpolation=cv2.INTER_AREA)
    hsv = cv2.cvtColor(small, cv2.COLOR_BGR2HSV).reshape(-1, 3)
    px = hsv[(hsv[:, 2] > 40) & (hsv[:, 2] < 245)]
    if len(px) < 30:
        return []
    h = float(np.median(px[:, 0]))
    s = float(np.median(px[:, 1]))
    v = float(np.median(px[:, 2]))

    scores = {}
    for value, h_lo, h_hi, s_lo, s_hi, v_lo, v_hi in NOTE_COLOR_BANDS:
        if not (s_lo <= s <= s_hi and v_lo <= v <= v_hi):
            continue
        if value == 500:
            score = 0.35                      # grey is weak evidence
        else:
            if not (h_lo <= h <= h_hi):
                continue
            center = (h_lo + h_hi) / 2.0
            half = max(1.0, (h_hi - h_lo) / 2.0)
            score = 1.0 - 0.5 * abs(h - center) / half   # 0.5 .. 1.0
        scores[value] = max(scores.get(value, 0.0), score)

    ranked = sorted(scores.items(), key=lambda kv: kv[1], reverse=True)
    return ranked[:max_candidates]


def _crop_bbox(frame, bbox, pad=0.05):
    h, w = frame.shape[:2]
    x1, y1, x2, y2 = bbox
    px, py = (x2 - x1) * pad, (y2 - y1) * pad
    x1, y1 = max(0, int(x1 - px)), max(0, int(y1 - py))
    x2, y2 = min(w, int(x2 + px)), min(h, int(y2 + py))
    if x2 - x1 < 8 or y2 - y1 < 8:
        return None
    return frame[y1:y2, x1:x2]


def _assign_certainty(frame, detections):
    """
    Annotate detections in place with 'certainty', 'candidates', 'conflict'.

    The note model is a closed-set classifier: shown a US dollar (or any other
    banknote) it will still answer with the nearest rupee class. So a NOTE is
    only 'confirmed' when its colour also fits the predicted denomination.
    A colour mismatch, or no usable colour, is reported as 'conflict'.
    Coins have no such check and rely on confidence alone.
    """
    for d in detections:
        d["candidates"] = [d["value"]]
        d["conflict"] = False
        conf = d["confidence"]

        if d.get("suspect") or conf < CURRENCY_MIN_CONF:
            d["certainty"] = CERT_UNCERTAIN
            continue

        if d["type"] == "coin":
            d["certainty"] = CERT_CONFIRMED if conf >= CURRENCY_CONFIRMED_CONF else CERT_UNCERTAIN
            continue

        roi = _crop_bbox(frame, d["bbox"], pad=-0.1)
        cands = [v for v, _ in _note_color_candidates(roi)]
        d["color_candidates"] = cands
        # grey (500) or no match means colour is unreadable, not that it disagrees
        other_hues = [v for v in cands if v != 500]

        if d["value"] in cands:
            d["certainty"] = CERT_CONFIRMED
            d["source"] += "+color"
        elif conf >= 0.75 and not other_hues:
            d["certainty"] = CERT_CONFIRMED
        else:
            d["certainty"] = CERT_UNCERTAIN
            d["conflict"] = bool(other_hues)
    return detections


def _color_fallback(frame):
    """
    Last-resort guess when YOLO found nothing usable. Picks ONE region (the
    largest note-shaped rectangle, else the centre of the frame) and returns
    at most one UNCERTAIN item carrying up to two candidate values.
    """
    h, w = frame.shape[:2]
    gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
    edges = cv2.Canny(cv2.GaussianBlur(gray, (5, 5), 0), 40, 120)
    edges = cv2.dilate(edges, np.ones((5, 5), np.uint8), iterations=2)
    contours, _ = cv2.findContours(edges, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)

    best_bbox, best_area = None, 0
    for c in contours:
        x, y, bw, bh = cv2.boundingRect(c)
        area = bw * bh
        if area < h * w * 0.04 or area > h * w * 0.85:
            continue
        aspect = bw / float(bh) if bh else 0
        if not ((1.25 <= aspect <= 3.5) or (0.28 <= aspect <= 0.80)):
            continue
        if area > best_area:
            best_area, best_bbox = area, (float(x), float(y), float(x + bw), float(y + bh))

    if best_bbox is not None:
        roi = _crop_bbox(frame, best_bbox, pad=0.0)
        bbox = best_bbox
    else:
        roi = _center_roi(frame, frac=0.7)
        bbox = (0.0, 0.0, float(w), float(h))

    cands = _note_color_candidates(roi)
    if not cands:
        return []
    return [{
        "value": cands[0][0],
        "candidates": [v for v, _ in cands],
        "confidence": round(min(0.40, cands[0][1] * 0.4), 2),
        "type": "note",
        "source": "color-fallback",
        "certainty": CERT_UNCERTAIN,
        "bbox": bbox,
        "label": f"note-{cands[0][0]}",
    }]


def _ocr_currency_fallback(frame):
    """
    Returns an UNCERTAIN item only if the text contains exactly ONE distinct
    denomination. Two or more distinct numbers (e.g. a price list, a phone
    screen) is ambiguous, so we return nothing rather than guess.
    """
    text, _conf = _ocr_extract_text(frame, min_confidence=35)
    print(f"[Currency OCR] extracted text: {text!r}")
    found = set()
    for token in re.findall(r'\d+', text):
        v = int(token)
        if v in KNOWN_DENOMINATIONS_INR:
            found.add(v)
    if len(found) != 1:
        return []
    v = found.pop()
    h, w = frame.shape[:2]
    return [{
        "value": v,
        "candidates": [v],
        "confidence": 0.30,
        "type": "note",
        "source": "ocr-fallback",
        "certainty": CERT_UNCERTAIN,
        "bbox": (0.0, 0.0, float(w), float(h)),
        "label": f"ocr-{v}",
    }]


def recognize_currency(frame):
    """
    1. Run note + coin models, annotate each with a certainty level.
    2. If at least one item is confirmed, return everything (confirmed first).
    3. Otherwise keep the weak YOLO items; only if there are none, try the
       colour guess, then OCR. Fallback results are ALWAYS uncertain.
    """
    dets = _dedupe_currency_detections(_collect_currency_yolo(frame))
    _assign_certainty(frame, dets)
    print(f"[Currency] YOLO items="
          f"{[(d['value'], d['type'], d['confidence'], d['certainty']) for d in dets]}")

    if not any(d["certainty"] == CERT_CONFIRMED for d in dets) and not dets:
        dets = _color_fallback(frame) or _ocr_currency_fallback(frame)
        if dets:
            print(f"[Currency] fallback={[(d['source'], d['candidates']) for d in dets]}")

    dets.sort(key=lambda d: (d["certainty"] != CERT_CONFIRMED, -d["confidence"]))
    return dets


# ---------------------------------------------------------------------------
# Messages (en / hi / mr)
# ---------------------------------------------------------------------------
CURRENCY_MESSAGE_TRANSLATIONS = {
    "en": "{value} rupee note detected",
    "hi": "{value} रुपये का नोट मिला",
    "mr": "{value} रुपयांची नोट सापडली",
}
CURRENCY_COIN_MESSAGE_TRANSLATIONS = {
    "en": "{value} rupee coin detected",
    "hi": "{value} रुपये का सिक्का मिला",
    "mr": "{value} रुपयांचे नाणे सापडले",
}
CURRENCY_MULTI_MESSAGE_TRANSLATIONS = {
    "en": "Detected {summary}. Total {total} rupees.",
    "hi": "मिले: {summary}. कुल {total} रुपये।",
    "mr": "सापडले: {summary}. एकूण {total} रुपये.",
}
CURRENCY_UNSURE_NOTE = {
    "en": "Not sure. It may be a {value} rupee note. Please hold it steady and try again.",
    "hi": "पक्का नहीं है। यह {value} रुपये का नोट हो सकता है। कृपया नोट स्थिर पकड़कर दोबारा कोशिश करें।",
    "mr": "खात्री नाही. ही {value} रुपयांची नोट असू शकते. कृपया नोट स्थिर धरून पुन्हा प्रयत्न करा.",
}
CURRENCY_UNSURE_COIN = {
    "en": "Not sure. It may be a {value} rupee coin. Please hold it steady and try again.",
    "hi": "पक्का नहीं है। यह {value} रुपये का सिक्का हो सकता है। कृपया इसे स्थिर पकड़कर दोबारा कोशिश करें।",
    "mr": "खात्री नाही. हे {value} रुपयांचे नाणे असू शकते. कृपया ते स्थिर धरून पुन्हा प्रयत्न करा.",
}
CURRENCY_UNSURE_TWO = {
    "en": "Not sure. It could be a {a} or {b} rupee note. Please hold it steady and try again.",
    "hi": "पक्का नहीं है। यह {a} या {b} रुपये का नोट हो सकता है। कृपया नोट स्थिर पकड़कर दोबारा कोशिश करें।",
    "mr": "खात्री नाही. ही {a} किंवा {b} रुपयांची नोट असू शकते. कृपया नोट स्थिर धरून पुन्हा प्रयत्न करा.",
}
CURRENCY_UNSURE_OTHER = {
    "en": "I can't tell what this is. It may not be an Indian note. Please hold it flat and try again.",
    "hi": "मैं पहचान नहीं पा रहा। यह भारतीय नोट नहीं हो सकता। कृपया इसे सीधा पकड़कर दोबारा कोशिश करें।",
    "mr": "मला ओळखता येत नाही. ही भारतीय नोट नसू शकते. कृपया ती सरळ धरून पुन्हा प्रयत्न करा.",
}
CURRENCY_PARTIAL_NOTE = {
    "en": "Another item was unclear, so the total may be incomplete.",
    "hi": "एक और चीज़ साफ़ नहीं दिखी, इसलिए कुल अधूरा हो सकता है।",
    "mr": "आणखी एक वस्तू स्पष्ट दिसली नाही, त्यामुळे एकूण अपूर्ण असू शकतो.",
}
CURRENCY_NOT_FOUND = {
    "en": "No currency found. Hold the note flat in front of the camera.",
    "hi": "कोई नोट नहीं मिला। नोट को कैमरे के सामने सीधा पकड़ें।",
    "mr": "नोट सापडली नाही. नोट कॅमेऱ्यासमोर सरळ धरा.",
}


def _pick(table, lang):
    return table.get(lang, table["en"])


def _unsure_message(item, lang):
    if item.get("conflict"):
        return _pick(CURRENCY_UNSURE_OTHER, lang)
    cands = item.get("candidates") or [item["value"]]
    if len(cands) >= 2:
        return _pick(CURRENCY_UNSURE_TWO, lang).format(a=cands[0], b=cands[1])
    table = CURRENCY_UNSURE_COIN if item["type"] == "coin" else CURRENCY_UNSURE_NOTE
    return _pick(table, lang).format(value=cands[0])


@app.route('/currency-debug', methods=['POST'])
def currency_debug():
    """
    Raw output of the note and coin models on one frame, BEFORE any filtering.
    Use it to see which model/class is producing a wrong value:
      curl -X POST -F "frame=@note100.jpg" http://127.0.0.1:5000/currency-debug
    """
    frame = _decode_uploaded_frame(request)
    if frame is None:
        return jsonify({"error": "No frame uploaded."}), 400

    out = {"notes_model": {"classes": None, "detections": []},
           "coins_model": {"classes": None, "detections": []},
           "frame_size": [int(frame.shape[1]), int(frame.shape[0])]}

    for key, getter in (("notes_model", get_model_currency), ("coins_model", get_model_coins)):
        model = getter()
        if model is None:
            out[key]["error"] = "model failed to load"
            continue
        out[key]["classes"] = {int(k): str(v) for k, v in dict(model.names).items()}
        results = model(frame, conf=0.10, imgsz=480, device=_TORCH_DEVICE, verbose=False,
                        half=(_TORCH_DEVICE == "cuda"))
        for result in results:
            for box in result.boxes:
                x1, y1, x2, y2 = [round(float(v)) for v in box.xyxy[0].tolist()]
                label = model.names[int(box.cls)]
                out[key]["detections"].append({
                    "class_id": int(box.cls),
                    "label": str(label),
                    "parsed_value": _extract_value_from_label(label),
                    "confidence": round(float(box.conf), 3),
                    "bbox": [x1, y1, x2, y2],
                    "aspect": round((x2 - x1) / max(1, (y2 - y1)), 2),
                })
        out[key]["detections"].sort(key=lambda d: d["confidence"], reverse=True)
    return jsonify(out)


@app.route('/recognize-currency', methods=['POST'])
def recognize_currency_route():
    frame = _decode_uploaded_frame(request)
    if frame is None:
        return jsonify({"error": "No frame uploaded. Expected multipart/form-data with a 'frame' file."}), 400

    lang = _app_language
    items = recognize_currency(frame)
    if not items:
        return jsonify({
            "status": "not_found", "items": [], "count": 0,
            "needs_retake": True, "message": _pick(CURRENCY_NOT_FOUND, lang),
        })

    confirmed = [i for i in items if i["certainty"] == CERT_CONFIRMED]
    unsure = [i for i in items if i["certainty"] != CERT_CONFIRMED]

    # ---- build the spoken message ------------------------------------------
    if confirmed:
        if len(confirmed) == 1:
            it = confirmed[0]
            table = CURRENCY_COIN_MESSAGE_TRANSLATIONS if it["type"] == "coin" else CURRENCY_MESSAGE_TRANSLATIONS
            message = _pick(table, lang).format(value=it["value"])
        else:
            summary = ", ".join(f"₹{i['value']} {i['type']}" for i in confirmed)
            total_c = sum(int(i["value"]) for i in confirmed)
            message = _pick(CURRENCY_MULTI_MESSAGE_TRANSLATIONS, lang).format(summary=summary, total=total_c)
        if unsure:
            message += " " + _pick(CURRENCY_PARTIAL_NOTE, lang)
        status = "found"
    else:
        message = _unsure_message(unsure[0], lang)
        status = "uncertain"

    total = sum(int(i["value"]) for i in confirmed)
    top = confirmed[0] if confirmed else unsure[0]

    return jsonify({
        "status":       status,                       # found | uncertain | not_found
        "needs_retake": status != "found",
        "value":        top["value"],                 # kept for old frontend code
        "currency":     "INR",
        "type":         top["type"],
        "confidence":   top["confidence"],
        "certainty":    top["certainty"],
        "source":       top["source"],
        "items": [{
            "value":      i["value"],
            "type":       i["type"],
            "confidence": i["confidence"],
            "source":     i["source"],
            "certainty":  i["certainty"],
            "label":      i.get("label", ""),
            "conflict":   i.get("conflict", False),
            "candidates": i.get("candidates", [i["value"]]),
        } for i in items],
        "total":          total,                      # confirmed items only
        "total_complete": not unsure,
        "count":          len(items),
        "message":        message,
    })



import queue as _queue
import platform

_speech_queue = _queue.Queue()

_VOICE_ID_BY_LANG = {}
_warned_missing_voice_for = set()

_LOCAL_TTS_AVAILABLE = False


def _discover_voice_ids():
    global _LOCAL_TTS_AVAILABLE

    if platform.system() != "Windows":
        print("[TTS] Local pyttsx3 disabled on non-Windows platform.")
        return {}

    try:
        import pyttsx3
        probe = pyttsx3.init("sapi5")
        voices = probe.getProperty("voices")

        result = {}

        for voice in voices:
            name = (voice.name or "").lower()

            if "hindi" in name:
                result["hi"] = voice.id
            elif "marathi" in name:
                result["mr"] = voice.id

        probe.stop()
        _LOCAL_TTS_AVAILABLE = True

        return result

    except Exception as e:
        print(f"[TTS] Local voice discovery failed: {e}")
        return {}


_VOICE_ID_BY_LANG = _discover_voice_ids()


def _tts_worker():
    try:
        import pyttsx3
        engine = pyttsx3.init("sapi5")
        default_voice = engine.getProperty("voice")

        while True:
            item = _speech_queue.get()

            if item is None:
                continue

            text, lang = item

            voice_id = _VOICE_ID_BY_LANG.get(lang)

            engine.setProperty(
                "voice",
                voice_id or default_voice
            )

            engine.say(text)
            engine.runAndWait()

    except Exception as e:
        print(f"[TTS] Local speech worker stopped: {e}")


if _LOCAL_TTS_AVAILABLE:
    threading.Thread(
        target=_tts_worker,
        daemon=True
    ).start()


def queue_speech(text, lang=None):
    if not _LOCAL_TTS_AVAILABLE:
        return

    if lang is None:
        lang = _app_language

    if text:
        _speech_queue.put((text, lang))

def queue_detection_messages(detections, max_items=3):
    while not _speech_queue.empty():
        try:
            _speech_queue.get_nowait()
        except _queue.Empty:
            break

    ranked = rank_detections(detections)[:max_items]
    if not ranked:
        return

    combined_message = ". ".join(det["message"] for det in ranked)
    queue_speech(combined_message, lang=_app_language)


def _decode_uploaded_frame(req, max_side=960):
    file = req.files.get('frame')
    if file is None:
        return None
    data = np.frombuffer(file.read(), np.uint8)
    if data.size == 0:
        return None
    frame = cv2.imdecode(data, cv2.IMREAD_COLOR)
    if frame is None:
        return None

    h, w = frame.shape[:2]
    if max(h, w) > max_side:
        scale = max_side / max(h, w)
        frame = cv2.resize(frame, (int(w * scale), int(h * scale)), interpolation=cv2.INTER_AREA)

    return frame


_latest_detections = []
_detections_lock   = threading.Lock()

_frame_counter = 0
_cached_signs_detections = []
_cached_doors_trees_detections = []
_cached_stairs_crossing_detections = []
_cached_pothole_detections = []

REQUIRED_STREAK = 2
STRICTER_STREAK = 4
STRICTER_LABELS = {
    "Tree", "door", "window", "road-signs", "Stair", "zebra-crossing",
    "pothole", "longitudinal_crack", "transverse_crack", "alligator_crack", "utility_hole",
}

_label_streaks  = {}
_streaks_lock   = threading.Lock()


def update_streaks_and_filter(detections):
    current_labels = {d["label"] for d in detections}

    with _streaks_lock:
        for label in current_labels:
            _label_streaks[label] = _label_streaks.get(label, 0) + 1
        for label in list(_label_streaks.keys()):
            if label not in current_labels:
                _label_streaks[label] = max(0, _label_streaks[label] - 1)
                if _label_streaks[label] == 0:
                    del _label_streaks[label]

        stable_labels = set()
        for label, streak in _label_streaks.items():
            required = STRICTER_STREAK if label in STRICTER_LABELS else REQUIRED_STREAK
            if streak >= required:
                stable_labels.add(label)

    return [d for d in detections if d["label"] in stable_labels]


def process_frame_for_detections(frame):
    global _latest_detections
    global _frame_counter, _cached_signs_detections, _cached_doors_trees_detections, _cached_stairs_crossing_detections, _cached_pothole_detections

    processed = preprocess_frame(frame)
    annotated = processed.copy()

    detections  = []
    seen_keys   = set()

    _frame_counter += 1
    run_secondary = (_frame_counter % FRAME_SKIP_INTERVAL == 0)
    secondary_key = None
    if run_secondary:
        secondary_key = _SECONDARY_MODEL_KEYS[
            (_frame_counter // FRAME_SKIP_INTERVAL) % len(_SECONDARY_MODEL_KEYS)
        ]

    model = get_model()
    results_general = model(
        processed, conf=YOLO_CONF, imgsz=YOLO_IMGSZ_GENERAL,
        device=_TORCH_DEVICE, verbose=False, half=(_TORCH_DEVICE == "cuda"),
    )

    general_raw_boxes = []
    for result in results_general:
        for box in result.boxes:
            cls_id     = int(box.cls)
            confidence = float(box.conf)
            label      = model.names[cls_id]

            x1, y1, x2, y2 = box.xyxy[0].tolist()

            box_width  = x2 - x1
            box_height = y2 - y1
            min_box_size = MIN_BOX_SIZE_PX_OVERRIDES.get(label, MIN_BOX_SIZE_PX)
            if box_width < min_box_size or box_height < min_box_size:
                continue

            center_x = (x1 + x2) / 2
            position = get_position(center_x, frame.shape[1])
            dist     = estimate_distance_m(
                label, y2 - y1, KNOWN_HEIGHTS_M,
                frame_h=frame.shape[0], position=position,
            )
            if dist is not None and dist > MAX_PLAUSIBLE_DISTANCE_M:
                continue

            draw_box(annotated, x1, y1, x2, y2, label, confidence, BOX_COLOR)

            general_raw_boxes.append({
                "label":      label,
                "confidence": round(confidence, 2),
                "distance_m": dist,
                "position":   position,
                "source":     "yolov8n",
                "bbox":       (x1, y1, x2, y2),
            })

    for grouped_det in _group_and_build(general_raw_boxes):
        dedup_key = (grouped_det["label"], grouped_det["position"])
        if dedup_key in seen_keys:
            continue
        seen_keys.add(dedup_key)
        detections.append(grouped_det)

    if secondary_key == "signs":
        new_signs_detections = []
        model_signs = get_model_signs()
        results_signs = model_signs(
            processed, conf=SIGNS_CONF, imgsz=YOLO_IMGSZ_SECONDARY,
            device=_TORCH_DEVICE, verbose=False, half=(_TORCH_DEVICE == "cuda"),
        )

        for result in results_signs:
            for box in result.boxes:
                cls_id     = int(box.cls)
                confidence = float(box.conf)
                label      = model_signs.names[cls_id]

                x1, y1, x2, y2 = box.xyxy[0].tolist()

                box_width  = x2 - x1
                box_height = y2 - y1
                if box_width < 50 or box_height < 50:
                    continue

                frame_area = frame.shape[0] * frame.shape[1]
                box_area   = box_width * box_height
                if box_area > frame_area * 0.8:
                    continue

                center_x = (x1 + x2) / 2
                position = get_position(center_x, frame.shape[1])
                dist     = estimate_distance_m(
                    label, box_height, KNOWN_HEIGHTS_SIGNS,
                    frame_h=frame.shape[0], position=position,
                )
                if dist is not None and dist > MAX_PLAUSIBLE_DISTANCE_M:
                    continue
                message  = build_message(label, position, dist)

                new_signs_detections.append({
                    "label":      label,
                    "confidence": round(confidence, 2),
                    "distance_m": dist,
                    "position":   position,
                    "message":    message,
                    "source":     "best_signs_v1",
                    "bbox":       (x1, y1, x2, y2),
                })

        _cached_signs_detections = new_signs_detections

    for d in _cached_signs_detections:
        x1, y1, x2, y2 = d["bbox"]
        draw_box(annotated, x1, y1, x2, y2, d["label"], d["confidence"], BOX_COLOR_SIGNS)

    for grouped_det in _group_and_build(_cached_signs_detections):
        dedup_key = (grouped_det["label"], grouped_det["position"])
        if dedup_key in seen_keys:
            continue
        seen_keys.add(dedup_key)
        detections.append(grouped_det)

    if secondary_key == "doors_trees":
        new_doors_trees_detections = []
        model_doors_trees = get_model_doors_trees()
        results_doors_trees = model_doors_trees(
            processed, conf=DOORS_TREES_CONF, imgsz=YOLO_IMGSZ_SECONDARY,
            device=_TORCH_DEVICE, verbose=False, half=(_TORCH_DEVICE == "cuda"),
        )

        for result in results_doors_trees:
            for box in result.boxes:
                cls_id     = int(box.cls)
                confidence = float(box.conf)
                label      = model_doors_trees.names[cls_id]

                x1, y1, x2, y2 = box.xyxy[0].tolist()

                box_width  = x2 - x1
                box_height = y2 - y1
                if box_width < 50 or box_height < 50:
                    continue

                frame_area = frame.shape[0] * frame.shape[1]
                box_area   = box_width * box_height
                if box_area > frame_area * 0.8:
                    continue

                center_x = (x1 + x2) / 2
                position = get_position(center_x, frame.shape[1])
                dist     = estimate_distance_m(
                    label, box_height, KNOWN_HEIGHTS_DOORS_TREES,
                    frame_h=frame.shape[0], position=position,
                )
                if dist is not None and dist > MAX_PLAUSIBLE_DISTANCE_M:
                    continue
                message  = build_message(label, position, dist)

                new_doors_trees_detections.append({
                    "label":      label,
                    "confidence": round(confidence, 2),
                    "distance_m": dist,
                    "position":   position,
                    "message":    message,
                    "source":     "tree-door",
                    "bbox":       (x1, y1, x2, y2),
                })

        _cached_doors_trees_detections = new_doors_trees_detections

    for d in _cached_doors_trees_detections:
        x1, y1, x2, y2 = d["bbox"]
        draw_box(annotated, x1, y1, x2, y2, d["label"], d["confidence"], BOX_COLOR_DOORS_TREES)

    for grouped_det in _group_and_build(_cached_doors_trees_detections):
        dedup_key = (grouped_det["label"], grouped_det["position"])
        if dedup_key in seen_keys:
            continue
        seen_keys.add(dedup_key)
        detections.append(grouped_det)

    if secondary_key == "stairs_crossing":
        new_stairs_crossing_detections = []
        model_stairs_crossing = get_model_stairs_crossing()
        results_stairs_crossing = model_stairs_crossing(
            processed, conf=STAIRS_CROSSING_CONF, imgsz=YOLO_IMGSZ_SECONDARY,
            device=_TORCH_DEVICE, verbose=False, half=(_TORCH_DEVICE == "cuda"),
        )

        for result in results_stairs_crossing:
            for box in result.boxes:
                cls_id     = int(box.cls)
                confidence = float(box.conf)
                label      = model_stairs_crossing.names[cls_id]

                if label == "road-signs":
                    continue

                x1, y1, x2, y2 = box.xyxy[0].tolist()

                box_width  = x2 - x1
                box_height = y2 - y1
                if box_width < 50 or box_height < 50:
                    continue

                frame_area = frame.shape[0] * frame.shape[1]
                box_area   = box_width * box_height
                if box_area > frame_area * 0.8:
                    continue

                center_x = (x1 + x2) / 2
                position = get_position(center_x, frame.shape[1])
                dist     = estimate_distance_m(
                    label, box_height, KNOWN_HEIGHTS_STAIRS_CROSSING,
                    frame_h=frame.shape[0], position=position,
                )
                if dist is not None and dist > MAX_PLAUSIBLE_DISTANCE_M:
                    continue
                message  = build_message(label, position, dist)

                new_stairs_crossing_detections.append({
                    "label":      label,
                    "confidence": round(confidence, 2),
                    "distance_m": dist,
                    "position":   position,
                    "message":    message,
                    "source":     "best_v3",
                    "bbox":       (x1, y1, x2, y2),
                })

        _cached_stairs_crossing_detections = new_stairs_crossing_detections

    for d in _cached_stairs_crossing_detections:
        x1, y1, x2, y2 = d["bbox"]
        draw_box(annotated, x1, y1, x2, y2, d["label"], d["confidence"], BOX_COLOR_STAIRS_CROSSING)

    for grouped_det in _group_and_build(_cached_stairs_crossing_detections):
        dedup_key = (grouped_det["label"], grouped_det["position"])
        if dedup_key in seen_keys:
            continue
        seen_keys.add(dedup_key)
        detections.append(grouped_det)

    model_potholes = get_model_potholes()
    if secondary_key == "potholes" and model_potholes is not None:
        new_pothole_detections = []
        results_potholes = model_potholes(
            processed, conf=POTHOLE_CONF, imgsz=YOLO_IMGSZ_POTHOLE,
            device=_TORCH_DEVICE, verbose=False, half=(_TORCH_DEVICE == "cuda"),
        )

        for result in results_potholes:
            for box in result.boxes:
                cls_id     = int(box.cls)
                confidence = float(box.conf)
                label      = model_potholes.names[cls_id]

                x1, y1, x2, y2 = box.xyxy[0].tolist()

                box_width  = x2 - x1
                box_height = y2 - y1
                if box_width < 20 or box_height < 20:
                    continue

                frame_area = frame.shape[0] * frame.shape[1]
                box_area   = box_width * box_height
                if box_area > frame_area * 0.8:
                    continue

                frame_height = frame.shape[0]
                if (y2 / frame_height) < POTHOLE_MIN_GROUND_FRAC:
                    continue

                center_x = (x1 + x2) / 2
                position = get_position(center_x, frame.shape[1])
                dist     = estimate_distance_m(
                    label, box_height, KNOWN_HEIGHTS_POTHOLE,
                    frame_h=frame.shape[0], position=position,
                )
                if dist is not None and dist > MAX_PLAUSIBLE_DISTANCE_M:
                    continue
                message  = build_message(label, position, dist)

                new_pothole_detections.append({
                    "label":      label,
                    "confidence": round(confidence, 2),
                    "distance_m": dist,
                    "position":   position,
                    "message":    message,
                    "source":     "road_damage_best",
                    "bbox":       (x1, y1, x2, y2),
                })

        _cached_pothole_detections = new_pothole_detections

    for d in _cached_pothole_detections:
        x1, y1, x2, y2 = d["bbox"]
        draw_box(annotated, x1, y1, x2, y2, d["label"], d["confidence"], BOX_COLOR_POTHOLE)

    for grouped_det in _group_and_build(_cached_pothole_detections):
        dedup_key = (grouped_det["label"], grouped_det["position"])
        if dedup_key in seen_keys:
            continue
        seen_keys.add(dedup_key)
        detections.append(grouped_det)

    stable_detections = update_streaks_and_filter(detections)

    with _detections_lock:
        _latest_detections = stable_detections

    return stable_detections, annotated


@app.route('/')
def home():
    return send_from_directory(FRONTEND_DIR, 'index.html')

@app.route('/<path:filename>')
def static_files(filename):
    return send_from_directory(FRONTEND_DIR, filename)

@app.route('/ping')
def ping():
    # Flask itself is up as soon as this responds. models_ready tells the
    # frontend whether the YOLO models have finished warming up in the
    # background yet — detection requests before that will just be a little
    # slower on their first call (or, for optional models, may 503).
    all_model_keys = {"general", "signs", "doors_trees", "stairs_crossing",
                       "potholes", "currency", "coins"}
    models_ready = all_model_keys.issubset(_MODEL_CACHE.keys())
    return jsonify({"status": "ok", "models_ready": models_ready})

@app.route('/detect', methods=['POST'])
def detect():
    frame = _decode_uploaded_frame(request)
    if frame is None:
        return jsonify({"error": "No frame uploaded. Expected multipart/form-data with a 'frame' file."}), 400

    if _frame_is_degenerate(frame, _last_detect_frame_hash):
        return jsonify({"detections": [], "status": "no_camera_view"})

    stable_detections, _annotated = process_frame_for_detections(frame)
    ranked = rank_detections(stable_detections)
    return jsonify({"detections": ranked})

def _prepare_for_ocr(frame, upscale=True):
    h, w = frame.shape[:2]
    if upscale and max(h, w) < 1600:
        scale = 1600 / max(h, w)
        frame = cv2.resize(frame, (int(w * scale), int(h * scale)), interpolation=cv2.INTER_CUBIC)
    if _is_dark_ui(frame):
        frame = cv2.bitwise_not(frame)
    gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
    return gray


def _prepare_ocr_variants(frame):
    """Several enhanced versions so at least one is readable."""
    base = _prepare_for_ocr(frame, upscale=True)
    _, otsu = cv2.threshold(base, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
    adaptive = cv2.adaptiveThreshold(
        base, 255, cv2.ADAPTIVE_THRESH_GAUSSIAN_C, cv2.THRESH_BINARY, 31, 11
    )
    # Sharpened gray
    blur = cv2.GaussianBlur(base, (0, 0), 1.2)
    sharp = cv2.addWeighted(base, 1.6, blur, -0.6, 0)
    return [base, otsu, adaptive, sharp]


_JUNK_CHARS = '?!=+*#@%^&<>[]{}|~`_\\/'
_SYMBOL_ONLY_RE = re.compile(r'^[' + re.escape(_JUNK_CHARS) + r']+$')


def _clean_ocr_word(word):
    if _SYMBOL_ONLY_RE.match(word):
        return None
    cleaned = word.strip(_JUNK_CHARS)
    return cleaned if cleaned else None


# Prefer combined pack when installed; fall back to separate groups.
TESSERACT_LANG_GROUPS = ["eng+hin+mar", "eng", "hin+mar"]

_OCR_GOOD_ENOUGH_SCORE = 8.0


def _run_tesseract(image, psm, lang_group, min_confidence):
    try:
        data = pytesseract.image_to_data(
            image,
            config=f'--oem 1 --psm {psm} -l {lang_group}',
            output_type=pytesseract.Output.DICT
        )
    except Exception as e:
        # Missing traineddata for eng+hin+mar is common — try next group.
        print(f"[Tesseract] image_to_data failed (psm={psm}, lang={lang_group}): {e}")
        return None

    words, confs = [], []
    for word, conf in zip(data['text'], data['conf']):
        word = word.strip()
        try:
            conf = float(conf)
        except (TypeError, ValueError):
            conf = -1
        if not word or conf < min_confidence:
            continue
        cleaned = _clean_ocr_word(word)
        if cleaned is None:
            continue
        words.append(cleaned)
        confs.append(conf)

    if not words:
        return None

    joined   = ' '.join(words).strip()
    avg_conf = sum(confs) / len(confs)
    length_bonus = min(len(joined), 40) / 40.0
    score = avg_conf * (1.0 + 0.3 * length_bonus)
    return (score, joined, avg_conf, lang_group)


def _ordered_lang_groups():
    preferred = "hin+mar" if _app_language in ("hi", "mr") else "eng"
    groups = ["eng+hin+mar", preferred]
    for g in TESSERACT_LANG_GROUPS:
        if g not in groups:
            groups.append(g)
    return groups


def _ocr_extract_text(frame, min_confidence=40):
    lang_groups = _ordered_lang_groups()
    fast_gray = _prepare_for_ocr(frame, upscale=False)

    candidates = []
    for lang_group in lang_groups:
        for psm in (6, 3, 11):
            result = _run_tesseract(fast_gray, psm=psm, lang_group=lang_group, min_confidence=min_confidence)
            if result:
                candidates.append(result)
                if result[0] >= _OCR_GOOD_ENOUGH_SCORE and result[2] >= 72:
                    return result[1], result[2]

    if candidates:
        candidates.sort(key=lambda c: c[0], reverse=True)
        if candidates[0][0] >= _OCR_GOOD_ENOUGH_SCORE:
            best = candidates[0]
            return best[1], best[2]

    for image in _prepare_ocr_variants(frame):
        for psm in (6, 4, 11, 3):
            for lang_group in lang_groups:
                result = _run_tesseract(image, psm=psm, lang_group=lang_group, min_confidence=min_confidence)
                if result:
                    candidates.append(result)

    if not candidates:
        return "", 0.0
    candidates.sort(key=lambda c: c[0], reverse=True)
    best = candidates[0]
    return best[1], best[2]


# Tesseract is a printed-text engine — it does not reliably read handwriting
# no matter how the image is preprocessed. Google Cloud Vision's
# DOCUMENT_TEXT_DETECTION is trained on handwritten samples too, so /read-text
# can use it either as the primary engine or as a fallback — see
# config.OCR_STRATEGY and read_text() below.


def _upscale_if_small(frame, min_side=1600):
    h, w = frame.shape[:2]
    if max(h, w) >= min_side:
        return frame
    scale = min_side / max(h, w)
    return cv2.resize(frame, (int(w * scale), int(h * scale)), interpolation=cv2.INTER_CUBIC)


def _is_dark_ui(frame):
    """True for phone/laptop screens (light text on a dark background)."""
    gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
    mean = float(gray.mean())
    bright_frac = float((gray > 180).mean())
    return mean < 95 and bright_frac < 0.35


def _encode_jpeg_bytes(img, quality=95):
    ok, buf = cv2.imencode(".jpg", img, [cv2.IMWRITE_JPEG_QUALITY, int(quality)])
    return buf.tobytes() if ok else None


_HTTPS_VERIFY = True
_GEMINI_DISABLED_REASON = None
_GEMINI_MODELS = [
    GEMINI_MODEL,
    "gemini-2.5-flash",
    "gemini-2.0-flash",
    "gemini-flash-latest",
    "gemini-1.5-flash",
]


def _https_post(url, **kwargs):
    """POST with SSL-verify fallback (this PC's antivirus can intercept HTTPS)."""
    global _HTTPS_VERIFY
    kwargs.setdefault("timeout", 30)
    kwargs["verify"] = _HTTPS_VERIFY
    try:
        return requests.post(url, **kwargs)
    except requests.exceptions.SSLError:
        if _HTTPS_VERIFY:
            print("[HTTPS] SSL verify failed (proxy/antivirus). Retrying without verify.")
            _HTTPS_VERIFY = False
            try:
                import urllib3
                urllib3.disable_warnings()
            except Exception:
                pass
            kwargs["verify"] = False
            return requests.post(url, **kwargs)
        raise


def _plain_words_only(text):
    """Keep letters, digits, and marks from any script. Drop punctuation."""
    if not text:
        return ""
    kept = []
    for ch in str(text):
        cat = unicodedata.category(ch)
        if ch.isspace() or ch.isalnum() or cat in ("Mn", "Mc", "Lm", "Lo", "Nd"):
            kept.append(ch)
        else:
            kept.append(" ")
    t = "".join(kept)
    t = re.sub(r"[ \t]+", " ", t)
    t = re.sub(r" *\n *", "\n", t)
    t = re.sub(r"\n{2,}", "\n", t)
    return t.strip()


def _gemini_parse_text(resp_json):
    cands = (resp_json or {}).get("candidates") or []
    if not cands:
        return ""
    parts = ((cands[0].get("content") or {}).get("parts")) or []
    return "".join((p.get("text") or "") for p in parts).strip()


def _gemini_ocr(frame):
    """
    Read printed / handwritten / on-screen text with Gemini.
    Returns plain words only (no punctuation), or None on failure.
    """
    global _GEMINI_DISABLED_REASON
    if not GEMINI_API_KEY or _GEMINI_DISABLED_REASON:
        return None

    natural = _upscale_if_small(frame, 1280)
    jpeg = _encode_jpeg_bytes(natural, 90)
    if not jpeg:
        return None

    prompt = (
        "Transcribe every word visible in this photo exactly as written. "
        "This includes printed text, handwriting, books, signs, posters, "
        "and phone or laptop screens.\n"
        "Languages: keep the ORIGINAL language and script. "
        "Hindi must stay in Devanagari. Marathi must stay in Devanagari. "
        "English must stay in English letters. If the page mixes languages, "
        "keep each word in its original script.\n"
        "Do NOT translate. Do NOT romanize. Do NOT describe the photo.\n"
        "Do not add commas, question marks, exclamation marks, periods, "
        "quotes, or other punctuation.\n"
        "Keep spaces between words and a new line between lines.\n"
        "If there is no readable text, output exactly NONE"
    )
    body = {
        "contents": [{
            "parts": [
                {"text": prompt},
                {
                    "inlineData": {
                        "mimeType": "image/jpeg",
                        "data": base64.b64encode(jpeg).decode("ascii"),
                    }
                },
            ]
        }],
        "generationConfig": {
            "temperature": 0.0,
            "maxOutputTokens": 1024,
        },
    }

    tried = []
    for model in _GEMINI_MODELS:
        if not model or model in tried:
            continue
        tried.append(model)
        url = f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent"
        try:
            resp = _https_post(url, params={"key": GEMINI_API_KEY}, json=body, timeout=30)
        except Exception as e:
            print(f"[Gemini] {model} request failed: {type(e).__name__}")
            continue
        if resp.status_code == 404:
            print(f"[Gemini] model {model} not found, trying next")
            continue
        if resp.status_code == 403:
            _GEMINI_DISABLED_REASON = "forbidden"
            print("[Gemini] API key was rejected. Put a Google AI Studio key in backend/.env as GEMINI_API_KEY.")
            return None
        if resp.status_code == 429:
            print("[Gemini] rate limited")
            return None
        if resp.status_code == 503:
            print(f"[Gemini] {model} busy, retrying once")
            time.sleep(1.2)
            try:
                resp = _https_post(url, params={"key": GEMINI_API_KEY}, json=body, timeout=30)
            except Exception as e:
                print(f"[Gemini] {model} retry failed: {type(e).__name__}")
                continue
        if resp.status_code != 200:
            print(f"[Gemini] {model} HTTP {resp.status_code}: {resp.text[:220]}")
            continue
        raw = _gemini_parse_text(resp.json())
        if not raw:
            continue
        if raw.strip().upper() in ("NONE", "N/A", "NO TEXT") or (
            "no readable text" in raw.lower() and len(raw) < 48
        ):
            print("[Gemini] no text in image")
            return ""
        text = _plain_words_only(raw)
        if text:
            print(f"[Gemini] {model} chars={len(text)}")
            return text

    return None


def _normalize_ocr_text(text):
    if not text:
        return ""
    text = text.replace("\r\n", "\n").replace("\r", "\n")
    text = re.sub(r"[ \t]+", " ", text)
    text = re.sub(r" *\n *", "\n", text)
    text = re.sub(r"\n{3,}", "\n\n", text)
    return text.strip()


_LATIN_WORD_RE = re.compile(r"[A-Za-z]{3,}")
_DEVA_WORD_RE = re.compile(r"[\u0900-\u097F]{3,}")
_OCR_REPEAT_RE = re.compile(r"(.{3,12})\1{2,}", re.IGNORECASE)


def _line_is_readable(line):
    """Keep lines that contain real English/Hindi words, not OCR soup."""
    line = (line or "").strip(" \t-_|~=*")
    if len(line) < 3:
        return False
    if _OCR_REPEAT_RE.search(line.replace(" ", "")):
        return False
    latin = _LATIN_WORD_RE.findall(line)
    deva = _DEVA_WORD_RE.findall(line)
    junk = sum(1 for c in line if c in r"?!=+*#@%^&<>[]{}|~`_\\/")
    if junk / max(len(line), 1) > 0.28:
        return False
    if latin or deva:
        return True
    return bool(re.search(r"\d{4,}", line))


def _analyze_ocr_text(text):
    """
    Turn raw OCR into the actual readable content, dropping symbol noise,
    stray single letters, and TrOCR repetition hallucinations.
    """
    if not text or not str(text).strip():
        return ""
    t = _OCR_REPEAT_RE.sub(r"\1", str(text))
    t = _normalize_ocr_text(t)
    kept = []
    for line in t.split("\n"):
        line = re.sub(r"[ \t]+", " ", line).strip(" \t-_|")
        if _line_is_readable(line):
            kept.append(line)
    return _normalize_ocr_text("\n".join(kept))


def _ocr_text_quality(text):
    """Score real words only — isolated Devanagari/symbol soup must not win."""
    analyzed = _analyze_ocr_text(text)
    if not analyzed:
        return 0.0
    latin = _LATIN_WORD_RE.findall(analyzed)
    deva = _DEVA_WORD_RE.findall(analyzed)
    digits = sum(1 for c in analyzed if c.isdigit())
    junk = sum(1 for c in analyzed if c in "?!=+*#@%^&<>[]{}|~`")
    word_chars = sum(len(w) for w in latin) + sum(len(w) for w in deva)
    score = word_chars * 1.6 + digits * 0.6 - junk * 2.0
    score *= 1.0 + min(len(analyzed), 180) / 180.0
    if not latin and not deva:
        score *= 0.2
    return float(max(score, 0.0))


def _looks_like_real_text(text):
    return bool(_analyze_ocr_text(text))



# TrOCR (Microsoft) is trained specifically on handwritten text, unlike
# Tesseract which is a printed-text engine. It's fully local/offline and
# free — no API key, no billing, no request limits. Loads lazily on first
# use, same pattern as BLIP below. English only.
TROCR_MODEL_NAME = "microsoft/trocr-base-handwritten"
_trocr_processor = None
_trocr_model = None
_trocr_load_error = None


def _ensure_trocr_loaded():
    global _trocr_processor, _trocr_model, _trocr_load_error

    if _trocr_model is not None:
        return True
    if _trocr_load_error is not None:
        return False
    if not _ensure_torch_loaded():
        _trocr_load_error = "PyTorch could not be initialized."
        print(f"[TrOCR] {_trocr_load_error}")
        return False
    if not _ensure_transformers_loaded():
        _trocr_load_error = "Transformers could not be initialized."
        print(f"[TrOCR] {_trocr_load_error}")
        return False
    if not _TROCR_AVAILABLE:
        _trocr_load_error = (
            "Handwriting OCR needs the 'transformers' package. "
            "Install with: pip install transformers"
        )
        print(f"[TrOCR] {_trocr_load_error}")
        return False

    try:
        print("[TrOCR] Loading handwriting OCR model (first use only, this can take a minute)...")
        try:
            # Try the local cache first so we never touch the network if the
            # model has already been downloaded once. Without this,
            # huggingface_hub still does an online "is there a newer
            # revision?" check before falling back to cache, which can hang
            # for 40-60+ seconds (or fail outright) if there's no internet.
            _trocr_processor = TrOCRProcessor.from_pretrained(TROCR_MODEL_NAME, local_files_only=True)
            _trocr_model = VisionEncoderDecoderModel.from_pretrained(TROCR_MODEL_NAME, local_files_only=True)
            print("[TrOCR] Loaded from local cache (offline).")
        except Exception:
            _trocr_processor = TrOCRProcessor.from_pretrained(TROCR_MODEL_NAME)
            _trocr_model = VisionEncoderDecoderModel.from_pretrained(TROCR_MODEL_NAME)
        _trocr_model.to(_TORCH_DEVICE)
        _trocr_model.eval()
        print(f"[TrOCR] Model ready on {_TORCH_DEVICE}.")
        return True
    except Exception as e:
        _trocr_load_error = f"Could not load the handwriting OCR model: {e}"
        print(f"[TrOCR] {_trocr_load_error}")
        return False


# ---- Text region localization for TrOCR (prevents hallucination on full scenes) ----
#
# IMPORTANT: this does NOT rely on Tesseract successfully recognizing text.
# TrOCR exists specifically because Tesseract fails on handwriting — so
# gating TrOCR behind "did Tesseract find word-shaped boxes" was backwards;
# handwritten strokes frequently produce nothing Tesseract considers
# text-like, even at a very low confidence floor, and that was rejecting
# genuine handwriting photos, not just empty scenes.
#
# Instead we use two independent, non-OCR signals and OR them together:
#   1) Tesseract's low-confidence word boxes, IF any exist (cheap win when
#      the handwriting happens to be Tesseract-legible, e.g. print-like).
#   2) A generic "paper/document" detector: the largest sufficiently large,
#      reasonably rectangular, high-contrast-edge region in the frame. Most
#      handwritten-note photos are dominated by a light paper/notebook page
#      against a background, and this catches that even when Tesseract
#      finds zero words.
# If a frame has neither, it's genuinely unlikely to contain readable text,
# and we skip TrOCR rather than let it hallucinate on a bare scene.

TROCR_MIN_REGION_CONFIDENCE = 0        # take any word Tesseract reports at all, however weak
TROCR_MIN_REGION_AREA_FRAC = 0.015     # candidate region must cover at least 1.5% of frame area
TROCR_CROP_PADDING_FRAC = 0.10         # padding around the detected region
TROCR_DEBUG = False                    # set True only while debugging region localization
TROCR_MAX_LINES = 8                    # cap sequential line reads (latency + quality)
TROCR_HANDWRITING_CONF_CEILING = 48.0  # try TrOCR when Tesseract conf is at/below this
OCR_STRATEGY = config.OCR_STRATEGY


def _tesseract_word_region(frame):
    """Low-confidence Tesseract word boxes -> bounding region, or None."""
    gray = _prepare_for_ocr(frame, upscale=False)

    boxes = []
    for psm in (11, 6):
        try:
            data = pytesseract.image_to_data(
                gray,
                config=f'--oem 1 --psm {psm}',
                output_type=pytesseract.Output.DICT
            )
        except Exception:
            continue

        for i, word in enumerate(data['text']):
            word = word.strip()
            if not word:
                continue
            try:
                conf = float(data['conf'][i])
            except (TypeError, ValueError):
                continue
            if conf < TROCR_MIN_REGION_CONFIDENCE:
                continue
            x, y, w, h = data['left'][i], data['top'][i], data['width'][i], data['height'][i]
            if w <= 0 or h <= 0:
                continue
            boxes.append((x, y, x + w, y + h))

        if boxes:
            break  # psm 11 already found something, no need to also try psm 6

    if TROCR_DEBUG:
        print(f"[TrOCR][debug] tesseract low-conf word boxes found: {len(boxes)}")

    if not boxes:
        return None

    x1 = min(b[0] for b in boxes)
    y1 = min(b[1] for b in boxes)
    x2 = max(b[2] for b in boxes)
    y2 = max(b[3] for b in boxes)
    return (x1, y1, x2, y2)


def _paper_region(frame):
    """
    Finds the largest reasonably-sized, roughly-rectangular high-contrast
    region in the frame — a stand-in for "there's a page/note/card here",
    without needing OCR to succeed at all. Returns a bbox or None.

    If the best contour found is small relative to the frame, it's more
    likely a stray cluster of strokes/edges (e.g. when the paper fills the
    whole frame and its physical edges are off-screen, so there's no
    rectangle to detect) than the actual note. In that case we prefer a
    generous center-crop of the frame over trusting the small cluster,
    since cropping too tight risks cutting off real text that TrOCR could
    otherwise have read via line segmentation.
    """
    gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
    frame_h, frame_w = gray.shape[:2]
    frame_area = frame_h * frame_w

    blurred = cv2.GaussianBlur(gray, (5, 5), 0)
    edges = cv2.Canny(blurred, 40, 120)
    edges = cv2.dilate(edges, np.ones((5, 5), np.uint8), iterations=2)

    contours, _ = cv2.findContours(edges, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)

    best_bbox, best_area = None, 0
    if contours:
        for c in contours:
            x, y, w, h = cv2.boundingRect(c)
            area = w * h
            if area < frame_area * TROCR_MIN_REGION_AREA_FRAC:
                continue
            if area > frame_area * 0.95:
                continue  # basically the whole frame — not a distinct region
            aspect = w / float(h) if h else 0
            if aspect < 0.15 or aspect > 8:
                continue  # implausible sliver, unlikely to be a page/card
            if area > best_area:
                best_area = area
                best_bbox = (x, y, x + w, y + h)

    if TROCR_DEBUG:
        print(f"[TrOCR][debug] paper-region: best contour area_frac="
              f"{(best_area / frame_area) if best_bbox else 0:.3f} bbox={best_bbox}")

    # Small/no contour -> assume the paper likely fills most of the frame
    # (edges off-screen) and use a generous center crop instead, so line
    # segmentation downstream gets a fair shot at the real text.
    if best_bbox is None or best_area < frame_area * 0.15:
        margin_x = int(frame_w * 0.05)
        margin_y = int(frame_h * 0.05)
        fallback_bbox = (margin_x, margin_y, frame_w - margin_x, frame_h - margin_y)
        if TROCR_DEBUG:
            print(f"[TrOCR][debug] paper-region: falling back to center crop {fallback_bbox}")
        return fallback_bbox

    return best_bbox


TROCR_DEBUG_SAVE_DIR = os.path.join(BACKEND_DIR, "debug_frames")


def _dump_debug_frame(frame, tag):
    """
    Saves the exact frame handed to the text-region localizer, plus basic
    brightness/contrast/sharpness stats. Purely a diagnostic aid — if the
    localizer keeps finding nothing, this lets you actually look at what
    the backend received instead of guessing (e.g. is the camera pointed
    at the note at all, is it in focus, is it too dark).
    """
    if not TROCR_DEBUG:
        return
    try:
        os.makedirs(TROCR_DEBUG_SAVE_DIR, exist_ok=True)
        path = os.path.join(TROCR_DEBUG_SAVE_DIR, f"{tag}_{int(time.time()*1000)}.jpg")
        cv2.imwrite(path, frame)
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        mean = gray.mean()
        std = gray.std()
        blur_var = cv2.Laplacian(gray, cv2.CV_64F).var()
        h, w = frame.shape[:2]
        print(f"[TrOCR][debug] saved frame -> {path} | size={w}x{h} "
              f"mean={mean:.1f} std={std:.1f} blur_var={blur_var:.1f}")
    except Exception as e:
        print(f"[TrOCR][debug] failed to save debug frame: {e}")


def _find_text_region_bbox(frame):
    """
    Returns a padded bounding box most likely to contain the text/handwriting
    in the frame, combining a Tesseract-based signal (works when text is at
    least somewhat print-like) with a non-OCR paper/document-region detector
    (works for handwriting Tesseract can't see at all). Returns None only
    when neither signal finds anything plausible, in which case we skip
    TrOCR rather than risk hallucination on a bare scene.
    """
    _dump_debug_frame(frame, "trocr_input")

    frame_h, frame_w = frame.shape[:2]
    frame_area = frame_h * frame_w

    bbox = _tesseract_word_region(frame)
    if bbox is not None:
        x1, y1, x2, y2 = bbox
        region_area = (x2 - x1) * (y2 - y1)
        if region_area >= frame_area * TROCR_MIN_REGION_AREA_FRAC:
            source = "tesseract-words"
        else:
            bbox = None  # too small to trust on its own, fall through

    if bbox is None:
        bbox = _paper_region(frame)
        source = "paper-region"

    if bbox is None:
        if TROCR_DEBUG:
            print("[TrOCR][debug] no region from either signal -> skipping TrOCR")
        return None

    x1, y1, x2, y2 = bbox
    pad_x = int((x2 - x1) * TROCR_CROP_PADDING_FRAC) + 10
    pad_y = int((y2 - y1) * TROCR_CROP_PADDING_FRAC) + 10
    x1 = max(0, x1 - pad_x)
    y1 = max(0, y1 - pad_y)
    x2 = min(frame_w, x2 + pad_x)
    y2 = min(frame_h, y2 + pad_y)

    if TROCR_DEBUG:
        print(f"[TrOCR][debug] using region from {source}: ({x1},{y1})-({x2},{y2})")

    return (x1, y1, x2, y2)


def _segment_text_lines(crop_gray):
    """
    Splits a crop into individual horizontal text-line images using a
    row-wise ink-density profile. TrOCR (trocr-base-handwritten) is trained
    on single cropped lines (IAM dataset) — handing it a multi-line page
    produces fluent-looking but wrong output regardless of how accurate the
    outer crop is. This is what actually fixes that, independent of how
    good the paper/region localization is.
    Returns a list of (y1, y2) row ranges, each one text line, in top-to-
    bottom order. Empty list if no clear line structure is found.
    """
    h, w = crop_gray.shape[:2]
    # Adaptive + Otsu ink masks: handwriting strokes vary a lot in weight.
    _, otsu = cv2.threshold(crop_gray, 0, 255, cv2.THRESH_BINARY_INV + cv2.THRESH_OTSU)
    adaptive = cv2.adaptiveThreshold(
        crop_gray, 255, cv2.ADAPTIVE_THRESH_GAUSSIAN_C, cv2.THRESH_BINARY_INV, 31, 11
    )
    binary = cv2.bitwise_or(otsu, adaptive)

    # Ink density per row, lightly smoothed so single-pixel noise doesn't
    # fragment one line into several.
    row_ink = binary.sum(axis=1).astype(np.float32)
    kernel_size = max(3, h // 80 * 2 + 1)
    kernel = np.ones(kernel_size, dtype=np.float32) / kernel_size
    row_ink_smooth = np.convolve(row_ink, kernel, mode='same')

    threshold = row_ink_smooth.max() * 0.06 if row_ink_smooth.max() > 0 else 0
    is_ink_row = row_ink_smooth > threshold

    lines = []
    in_line = False
    start = 0
    min_line_height = max(6, h // 70)
    for y in range(h):
        if is_ink_row[y] and not in_line:
            in_line = True
            start = y
        elif not is_ink_row[y] and in_line:
            in_line = False
            if y - start >= min_line_height:
                lines.append((start, y))
    if in_line and h - start >= min_line_height:
        lines.append((start, h))

    return lines


def _prepare_trocr_line(line_bgr):
    """Boost contrast on a single handwriting line before TrOCR."""
    gray = cv2.cvtColor(line_bgr, cv2.COLOR_BGR2GRAY)
    clahe = cv2.createCLAHE(clipLimit=2.0, tileGridSize=(8, 8))
    enhanced = clahe.apply(gray)
    # Keep as 3-channel RGB-like for the processor (repeats gray).
    rgb = cv2.cvtColor(enhanced, cv2.COLOR_GRAY2RGB)
    return rgb


def _trocr_read_text(frame):
    """
    Runs TrOCR on a cropped, line-segmented region of the frame rather than
    the whole scene. TrOCR has no built-in text detector and is trained on
    single cropped lines — fed a full scene or a multi-line block it doesn't
    say "no text" or "multiple lines here", it hallucinates plausible but
    wrong output. _find_text_region_bbox locates a candidate text region
    first (bailing out if nothing plausible is found at all), and
    _segment_text_lines further splits that region into individual lines
    which are read one at a time and joined.
    """
    if not _ensure_trocr_loaded():
        return None

    bbox = _find_text_region_bbox(frame)
    if bbox is None:
        print("[TrOCR] no plausible text region found, skipping to avoid hallucination")
        return None

    x1, y1, x2, y2 = bbox
    crop = frame[y1:y2, x1:x2]
    if crop.size == 0:
        return None

    crop_gray = cv2.cvtColor(crop, cv2.COLOR_BGR2GRAY)
    line_ranges = _segment_text_lines(crop_gray)

    if TROCR_DEBUG:
        print(f"[TrOCR][debug] segmented {len(line_ranges)} line(s) from region")

    # Fall back to reading the whole region as one block if segmentation
    # didn't find clear line structure (e.g. a single short line/word).
    if not line_ranges:
        line_ranges = [(0, crop.shape[0])]

    # Cap lines so a dense page doesn't burn 20+ sequential generates.
    if len(line_ranges) > TROCR_MAX_LINES:
        line_ranges = line_ranges[:TROCR_MAX_LINES]

    line_texts = []
    for (ly1, ly2) in line_ranges:
        pad = max(4, int((ly2 - ly1) * 0.18))
        cy1 = max(0, ly1 - pad)
        cy2 = min(crop.shape[0], ly2 + pad)
        line_crop = crop[cy1:cy2, :]
        if line_crop.size == 0:
            continue

        ch, cw = line_crop.shape[:2]
        if max(ch, cw) < 384:
            scale = 384 / max(ch, cw)
            line_crop = cv2.resize(
                line_crop, (int(cw * scale), int(ch * scale)), interpolation=cv2.INTER_CUBIC
            )

        rgb_line = _prepare_trocr_line(line_crop)
        image = Image.fromarray(rgb_line)

        try:
            pixel_values = _trocr_processor(images=image, return_tensors="pt").pixel_values.to(_TORCH_DEVICE)
            with torch.inference_mode():
                generated_ids = _trocr_model.generate(
                    pixel_values,
                    max_new_tokens=48,
                    num_beams=3 if _TORCH_DEVICE == "cuda" else 2,
                    do_sample=False,
                    early_stopping=True,
                    repetition_penalty=1.4,
                    no_repeat_ngram_size=3,
                )
            line_text = _trocr_processor.batch_decode(generated_ids, skip_special_tokens=True)[0].strip()
            if TROCR_DEBUG:
                print(f"[TrOCR][debug] line ({ly1}-{ly2}) -> {line_text!r}")
            # Drop obvious empty / single-junk hallucinations.
            if (
                line_text
                and not _SYMBOL_ONLY_RE.match(line_text)
                and len(line_text.split()) >= 3
            ):
                line_texts.append(line_text)
        except Exception as e:
            print(f"[TrOCR] inference failed on line ({ly1}-{ly2}): {e}")

    return "\n".join(line_texts).strip() or None


def _ocr_looks_unreliable(text, conf):
    """True when OCR is empty or has almost no real words after analysis."""
    analyzed = _analyze_ocr_text(text)
    if not analyzed:
        return True
    latin = _LATIN_WORD_RE.findall(analyzed)
    deva = _DEVA_WORD_RE.findall(analyzed)
    if len(latin) + len(deva) < 1:
        return True
    if conf is not None and conf <= 35.0:
        return True
    return False


def _prefer_handwriting_text(tesseract_text, tesseract_conf, handwriting_text):
    """Pick TrOCR when it looks more like real words than Tesseract garbage."""
    if not handwriting_text:
        return tesseract_text or "", "tesseract"
    if _ocr_looks_unreliable(tesseract_text, tesseract_conf):
        return handwriting_text, "trocr"
    return tesseract_text, "tesseract"


@app.route('/settings/language', methods=['POST'])
def set_app_language():
    global _app_language
    lang = (request.json or {}).get('language', 'en')
    if lang not in SUPPORTED_LANGS:
        return jsonify({"error": f"unsupported language '{lang}', expected one of {sorted(SUPPORTED_LANGS)}"}), 400
    _app_language = lang
    return jsonify({"status": "ok", "language": _app_language})


SCENE_CAPTION_MODEL_NAME = "Salesforce/blip-image-captioning-base"
_blip_processor  = None
_blip_model      = None
_blip_load_error = None


def _ensure_blip_loaded():
    global _blip_processor, _blip_model, _blip_load_error

    if _blip_model is not None:
        return True
    if _blip_load_error is not None:
        return False
    if not _ensure_torch_loaded():
        _blip_load_error = "PyTorch could not be initialized."
        print(f"[Scene] {_blip_load_error}")
        return False

    if not _ensure_transformers_loaded():
        _blip_load_error = "Transformers could not be initialized."
        print(f"[Scene] {_blip_load_error}")
        return False
    
    if not _BLIP_AVAILABLE:
        _blip_load_error = (
            "Scene description needs the 'transformers' and 'pillow' packages. "
            "Install with: pip install transformers pillow"
        )
        print(f"[Scene] {_blip_load_error}")
        return False

    try:
        print("[Scene] Loading BLIP captioning model (first use only, this can take a minute)...")
        try:
            # Same local-cache-first approach as TrOCR above — avoids the
            # network "check for updates" round-trip that hangs when
            # there's no internet, even though the model is already cached.
            _blip_processor = BlipProcessor.from_pretrained(SCENE_CAPTION_MODEL_NAME, local_files_only=True)
            _blip_model = BlipForConditionalGeneration.from_pretrained(SCENE_CAPTION_MODEL_NAME, local_files_only=True)
            print("[Scene] Loaded BLIP from local cache (offline).")
        except Exception:
            _blip_processor = BlipProcessor.from_pretrained(SCENE_CAPTION_MODEL_NAME)
            _blip_model = BlipForConditionalGeneration.from_pretrained(SCENE_CAPTION_MODEL_NAME)
        _blip_model.to(_TORCH_DEVICE)
        _blip_model.eval()
        print(f"[Scene] BLIP model ready on {_TORCH_DEVICE}.")
        return True
    except Exception as e:
        _blip_load_error = f"Could not load the scene description model: {e}"
        print(f"[Scene] {_blip_load_error}")
        return False


SCENE_BLANK_STD_THRESHOLD  = 12.0
SCENE_BLACK_MEAN_THRESHOLD = 18.0
SCENE_WHITE_MEAN_THRESHOLD = 245.0
SCENE_BLUR_VAR_THRESHOLD   = 60.0
_last_scene_frame_hash  = [None]
_last_detect_frame_hash = [None]

# Frame-quality debug logging runs on every /detect and /describe-scene poll
# (several times a second), so it's off by default to keep the terminal
# readable. Turn it on only when you're specifically debugging camera/blur
# issues: set DEBUG_FRAME_QUALITY=1 as an environment variable before running.
DEBUG_FRAME_QUALITY = config.DEBUG_FRAME_QUALITY


def _frame_is_degenerate(frame, last_hash_ref):
    gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
    mean = gray.mean()
    std = gray.std()
    blur_var = cv2.Laplacian(gray, cv2.CV_64F).var()
    if DEBUG_FRAME_QUALITY:
        print(f"[Scene][debug] mean={mean:.1f} std={std:.1f} blur_var={blur_var:.1f}")

    if mean < SCENE_BLACK_MEAN_THRESHOLD or mean > SCENE_WHITE_MEAN_THRESHOLD:
        if DEBUG_FRAME_QUALITY:
            print("[Scene][debug] -> degenerate: mean out of range")
        return True
    if std < SCENE_BLANK_STD_THRESHOLD:
        if DEBUG_FRAME_QUALITY:
            print("[Scene][debug] -> degenerate: std too low (blank)")
        return True
    if blur_var < SCENE_BLUR_VAR_THRESHOLD:
        if DEBUG_FRAME_QUALITY:
            print("[Scene][debug] -> degenerate: blur_var too low (blurry)")
        return True

    small = cv2.resize(gray, (16, 16))
    frame_hash = hash(small.tobytes())
    if frame_hash == last_hash_ref[0]:
        if DEBUG_FRAME_QUALITY:
            print("[Scene][debug] -> degenerate: identical to last frame")
        return True
    last_hash_ref[0] = frame_hash
    return False


def _generate_scene_caption(frame, max_new_tokens=32):
    if not _ensure_blip_loaded():
        return None

    if _frame_is_degenerate(frame, _last_scene_frame_hash):
        return "__no_camera_view__"

    h, w = frame.shape[:2]
    max_side = 384
    if max(h, w) > max_side:
        scale = max_side / max(h, w)
        frame = cv2.resize(frame, (int(w * scale), int(h * scale)), interpolation=cv2.INTER_AREA)

    rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
    image = Image.fromarray(rgb_frame)

    # Conditional captioning gives clearer, more useful scene sentences.
    prompt ="A scene showing"
    inputs = _blip_processor(images=image, text=prompt, return_tensors="pt").to(_TORCH_DEVICE)
    num_beams = 2 if _TORCH_DEVICE == "cuda" else 2
    with torch.inference_mode():
        output_ids = _blip_model.generate(
            **inputs,
            max_new_tokens=min(max_new_tokens, 45),
            num_beams=num_beams,
            do_sample=False,
            repetition_penalty=1.35,
            no_repeat_ngram_size=3,
            early_stopping=True,
        )
    caption = _blip_processor.decode(output_ids[0], skip_special_tokens=True).strip()
    low = caption.lower()
    for prefix in ("a clear photo showing", "a photo of", "a clear photo of"):
        if low.startswith(prefix):
            caption = caption[len(prefix):].lstrip(" :-,").strip()
            break

    caption = re.sub(r'\b(\w+)(\s+\1){1,}\b', r'\1', caption, flags=re.IGNORECASE)
    caption = re.sub(r'\s+', ' ', caption).strip(" .")
    if caption:
        caption = caption[0].upper() + caption[1:]
        if not caption.endswith(('.', '!', '?')):
            caption += '.'

    return caption or None


def _tesseract_page_text(frame):
    """
    Full-page Tesseract using image_to_string (keeps line breaks).
    Raw upscaled gray first — CLAHE/sharpening hurts books and screens.
    Invert dark UIs (phone/laptop) so light-on-dark code still reads.
    """
    h, w = frame.shape[:2]
    src = frame
    if max(h, w) < 1600:
        scale = 1600 / max(h, w)
        src = cv2.resize(frame, (int(w * scale), int(h * scale)), interpolation=cv2.INTER_CUBIC)

    grays = [cv2.cvtColor(src, cv2.COLOR_BGR2GRAY)]
    if _is_dark_ui(frame):
        grays.insert(0, cv2.cvtColor(cv2.bitwise_not(src), cv2.COLOR_BGR2GRAY))

    langs = ["eng+hin+mar"]
    for g in _ordered_lang_groups():
        if g not in langs:
            langs.append(g)

    best_text, best_score = "", 0.0
    for gray in grays:
        for lang in langs[:2]:  # combined pack, then preferred script
            for psm in (6, 3, 4):
                try:
                    raw = pytesseract.image_to_string(
                        gray,
                        config=f"--oem 1 --psm {psm} -l {lang}",
                    )
                except Exception as e:
                    print(f"[Tesseract] image_to_string failed (psm={psm}, lang={lang}): {e}")
                    continue
                text = _normalize_ocr_text(raw)
                score = _ocr_text_quality(text)
                if score > best_score:
                    best_score, best_text = score, text
                if score >= 14:
                    return text, score
    return best_text, best_score


def _ocr_response(text, source, target_lang):
    if source != "gemini":
        text = _analyze_ocr_text(text) or text
    text = _plain_words_only(text)
    detected_lang = detect_ocr_language(text) if text else None
    speak_lang = detected_lang or target_lang
    return {
        "text":            text,
        "original_text":   text,
        "translated_text": "",
        "detected_lang":   detected_lang,
        "target_lang":     target_lang,
        "speak_lang":      speak_lang,
        "translated":      False,
        "source":          source if text else "none",
    }


@app.route('/read-text', methods=['POST'])
def read_text():
    print("[ReadText] request received")
    frame = _decode_uploaded_frame(request, max_side=1920)
    if frame is None:
        print("[ReadText] no frame in request (camera not ready on client?)")
        return jsonify({"error": "No frame uploaded. Expected multipart/form-data with a 'frame' file."}), 400

    target_lang = request.args.get('target_lang', _app_language)
    if target_lang not in SUPPORTED_LANGS:
        target_lang = _app_language

    h, w = frame.shape[:2]
    print(f"[ReadText] frame={w}x{h} dark_ui={_is_dark_ui(frame)}")

    # 1) Gemini — best at printed, handwritten, and screen text.
    if GEMINI_API_KEY and not _GEMINI_DISABLED_REASON:
        print("[ReadText] Gemini…")
        gemini_text = _gemini_ocr(frame)
        if gemini_text:
            print(f"[ReadText] using Gemini chars={len(gemini_text)}")
            return jsonify(_ocr_response(gemini_text, "gemini", target_lang))
        print("[ReadText] Gemini returned nothing usable")
        if _GEMINI_DISABLED_REASON:
            print(f"[ReadText] Gemini disabled ({_GEMINI_DISABLED_REASON})")


    candidates = []

    # 2) Tesseract page read (offline). Keep line breaks.
    tess_page, tess_page_score = _tesseract_page_text(frame)
    if tess_page:
        candidates.append((tess_page_score, tess_page, "tesseract"))
        print(f"[ReadText] tesseract-page score={tess_page_score:.1f} text={tess_page[:120]!r}")

    if tess_page_score < 10:
        tess_words, tess_conf = _ocr_extract_text(frame, min_confidence=30)
        if tess_words:
            candidates.append((_ocr_text_quality(tess_words), tess_words, "tesseract"))
            print(f"[ReadText] tesseract-words conf={tess_conf:.1f} text={tess_words[:120]!r}")

    # 3) TrOCR is English-handwriting only. Never use it on screens
    #    or when Tesseract already read a real printed page.
    best_so_far = max(candidates, key=lambda c: c[0]) if candidates else (0, "", "none")
    tess_unreliable = (not best_so_far[1]) or _ocr_looks_unreliable(best_so_far[1], None)
    if tess_unreliable and not _is_dark_ui(frame):
        print("[ReadText] trying TrOCR handwriting…")
        trocr_text = _trocr_read_text(frame)
        if trocr_text and _looks_like_real_text(trocr_text):
            if tess_unreliable:
                candidates = [(_ocr_text_quality(trocr_text), trocr_text, "trocr")]
            else:
                candidates.append((_ocr_text_quality(trocr_text), trocr_text, "trocr"))

    analyzed_candidates = []
    for _raw_score, raw_text, source in candidates:
        analyzed = _analyze_ocr_text(raw_text)
        if not analyzed:
            continue
        analyzed_candidates.append((_ocr_text_quality(analyzed), analyzed, source))

    if not analyzed_candidates:
        print("[ReadText] no readable words after analysis")
        return jsonify(_ocr_response("", "none", target_lang))

    analyzed_candidates.sort(key=lambda c: c[0], reverse=True)
    score, text, source = analyzed_candidates[0]
    print(f"[ReadText] final source={source} score={score:.1f} text={text[:160]!r}")
    return jsonify(_ocr_response(text, source, target_lang))

@app.route('/describe-scene', methods=['POST'])
def describe_scene():
    frame = _decode_uploaded_frame(request)
    if frame is None:
        return jsonify({"error": "No frame uploaded. Expected multipart/form-data with a 'frame' file."}), 400

    caption = _generate_scene_caption(frame)

    if caption is None:
        return jsonify({
            "error": _blip_load_error or "Scene description model is not available.",
        }), 503

    if caption == "__no_camera_view__":
        return jsonify({
            "status": "no_camera_view",
            "description": "",
            "original_description": "",
            "error": "No clear camera view — the camera may be off, covered, or frozen.",
        }), 200

    target_lang = request.args.get('target_lang', _app_language)
    if target_lang not in SUPPORTED_LANGS:
        target_lang = _app_language

    final_caption, was_translated = translate_text(caption, "en", target_lang)

    # Frontend already speaks scene captions; skip backend TTS to save CPU
    # and avoid double announcements.

    return jsonify({
        "description":          final_caption,
        "original_description": caption,
        "target_lang":           target_lang,
        "translated":            was_translated,
    })


@app.route('/recognize-color', methods=['POST'])
def recognize_color():
    frame = _decode_uploaded_frame(request)
    if frame is None:
        return jsonify({"error": "No frame uploaded. Expected multipart/form-data with a 'frame' file."}), 400

    # Prefer person torso/dress; else center crop of what the user is aiming at.
    roi_source = "person-torso"
    roi = _person_torso_roi(frame)
    if roi is None:
        roi_source = "center"
        roi = _center_roi(frame, frac=0.45)
    if roi is None or roi.size == 0:
        return jsonify({"error": "Empty region of interest."}), 400

    roi_boosted = _boost_low_light_bgr(roi)

    # AI is the final spoken/shown color result.
    ai_analysis = _clothing_blip_analysis(roi_boosted)
    if ai_analysis:
        print(f"[Color] AI final: {ai_analysis!r} (roi={roi_source})")

    # CV color only for swatch hex + soft fallback if AI fails.
    dominant_bgr = _dominant_color_bgr(roi_boosted)
    cv_color_en, color_dist = nearest_color_name(dominant_bgr)
    tone_en = describe_color_quality(dominant_bgr)
    gray_roi = cv2.cvtColor(roi_boosted, cv2.COLOR_BGR2GRAY)
    pattern_en, edge_density = classify_pattern(gray_roi)

    target_lang = request.args.get('target_lang', _app_language)
    if target_lang not in SUPPORTED_LANGS:
        target_lang = _app_language

    ai_localized = ai_analysis
    if ai_analysis and target_lang != "en":
        ai_localized, _ = translate_text(ai_analysis, "en", target_lang)

    # Prefer color name mentioned in AI text for consistency with the caption.
    ai_color = _color_name_from_ai_text(ai_analysis)
    color_name_en = ai_color or cv_color_en
    color_table = COLOR_NAME_TRANSLATIONS.get(target_lang, COLOR_NAME_TRANSLATIONS["en"])
    color_name = color_table.get(color_name_en, color_name_en)

    tone_table = TONE_TRANSLATIONS.get(target_lang, TONE_TRANSLATIONS["en"])
    tone_localized = tone_table.get(tone_en, tone_en)
    pattern_table = PATTERN_TRANSLATIONS.get(target_lang, PATTERN_TRANSLATIONS["en"])
    pattern_name = None if pattern_en == "solid" else pattern_table.get(pattern_en, pattern_en)

    if ai_localized:
        message = ai_localized
        display_text = ai_localized
    else:
        # Fallback only if BLIP unavailable
        if pattern_en == "solid":
            message = COLOR_MESSAGE_TRANSLATIONS.get(target_lang, COLOR_MESSAGE_TRANSLATIONS["en"]).format(
                tone=tone_localized, color=color_name
            )
        else:
            message = COLOR_PATTERN_MESSAGE_TRANSLATIONS.get(
                target_lang, COLOR_PATTERN_MESSAGE_TRANSLATIONS["en"]
            ).format(tone=tone_localized, color=color_name, pattern=pattern_name)
        display_text = message

    # If AI named a color, tint the swatch toward that palette entry.
    if ai_color and ai_color in COLOR_REFERENCE_RGB:
        r, g, b = COLOR_REFERENCE_RGB[ai_color]
    else:
        b, g, r = [int(c) for c in dominant_bgr]

    return jsonify({
        "status":             "found",
        "color":              color_name_en,
        "color_translated":   color_name,
        "tone":               tone_en,
        "tone_translated":    tone_localized,
        "rgb":                {"r": int(r), "g": int(g), "b": int(b)},
        "hex":                '#{:02x}{:02x}{:02x}'.format(int(r), int(g), int(b)),
        "color_match_distance": round(color_dist, 1),
        "pattern":            pattern_en,
        "pattern_translated": pattern_name,
        "edge_density":       round(edge_density, 4),
        "roi_source":         roi_source,
        "ai_analysis":        ai_localized or "",
        "ai_analysis_en":     ai_analysis or "",
        "display_text":       display_text,
        "source":             "ai" if ai_localized else "cv-fallback",
        "target_lang":        target_lang,
        "message":            message,
    })

EDGE_TTS_VOICE_BY_LANG = {
    "en": "en-IN-NeerjaNeural",
    "hi": "hi-IN-SwaraNeural",
    "mr": "mr-IN-AarohiNeural",
}

_TTS_CACHE = {}
_TTS_CACHE_TTL = 3600
_TTS_CACHE_MAX = 300
_TTS_TIMEOUT_SECONDS = 8

_TTS_CIRCUIT_OPEN_UNTIL = 0
_TTS_CIRCUIT_COOLDOWN_SECONDS = 30


def _tts_circuit_is_open():
    return time.time() < _TTS_CIRCUIT_OPEN_UNTIL


def _tts_circuit_trip():
    global _TTS_CIRCUIT_OPEN_UNTIL
    _TTS_CIRCUIT_OPEN_UNTIL = time.time() + _TTS_CIRCUIT_COOLDOWN_SECONDS


def _tts_circuit_reset():
    global _TTS_CIRCUIT_OPEN_UNTIL
    _TTS_CIRCUIT_OPEN_UNTIL = 0


def _get_cached_tts(key):
    entry = _TTS_CACHE.get(key)
    if entry and (time.time() - entry[0]) < _TTS_CACHE_TTL:
        return entry[1]
    return None


def _set_cached_tts(key, audio_bytes):
    if len(_TTS_CACHE) >= _TTS_CACHE_MAX:
        _TTS_CACHE.pop(next(iter(_TTS_CACHE)), None)
    _TTS_CACHE[key] = (time.time(), audio_bytes)


async def _edge_tts_bytes(text, voice):
    communicate = edge_tts.Communicate(text, voice)
    buf = io.BytesIO()
    async for chunk in communicate.stream():
        if chunk["type"] == "audio":
            buf.write(chunk["data"])
    return buf.getvalue()


async def _edge_tts_bytes_with_timeout(text, voice):
    return await asyncio.wait_for(_edge_tts_bytes(text, voice), timeout=_TTS_TIMEOUT_SECONDS)


_TTS_MIN_BYTES_PER_CHAR = 60
_TTS_MIN_BYTES_FLOOR = 1200


def _tts_audio_looks_truncated(text, audio_bytes):
    if not audio_bytes:
        return True
    expected_min = max(_TTS_MIN_BYTES_FLOOR, len(text) * _TTS_MIN_BYTES_PER_CHAR)
    return len(audio_bytes) < expected_min


async def _synthesize_tts(text, voice, attempts=2):
    last_audio = b""
    for attempt in range(attempts):
        audio_bytes = await _edge_tts_bytes_with_timeout(text, voice)
        if not _tts_audio_looks_truncated(text, audio_bytes):
            return audio_bytes
        last_audio = audio_bytes
        print(f"[edge-tts] got suspiciously short audio ({len(audio_bytes)} bytes for {len(text)} chars) — "
              f"{'retrying' if attempt < attempts - 1 else 'giving up'}")
    raise RuntimeError(f"edge-tts kept returning truncated audio ({len(last_audio)} bytes for {len(text)} chars)")


@app.route('/tts', methods=['POST'])
def tts_route():
    if not _EDGE_TTS_AVAILABLE:
        return jsonify({
            "error": "edge-tts is not installed on the backend. Run: pip install edge-tts"
        }), 500

    data = request.json or {}
    text = (data.get('text') or '').strip()
    lang = data.get('lang', _app_language)
    if lang not in SUPPORTED_LANGS:
        lang = 'en'
    if not text:
        return jsonify({"error": "no text provided"}), 400

    voice = EDGE_TTS_VOICE_BY_LANG.get(lang, EDGE_TTS_VOICE_BY_LANG["en"])
    cache_key = (text, voice)
    cached = _get_cached_tts(cache_key)
    if cached is not None:
        return Response(cached, mimetype="audio/mpeg")

    if _tts_circuit_is_open():
        return jsonify({"error": "tts temporarily unavailable (recent failures), using local fallback"}), 502

    try:
        audio_bytes = asyncio.run(_synthesize_tts(text, voice))
    except Exception as e:
        print(
            f"[edge-tts] failed for lang={lang!r} | "
            f"type={type(e).__name__} | details={repr(e)}"
        )
        _tts_circuit_trip()
        return jsonify({"error": f"tts generation failed: {e}"}), 502

    _tts_circuit_reset()
    _set_cached_tts(cache_key, audio_bytes)
    return Response(audio_bytes, mimetype="audio/mpeg")


@app.route('/speak', methods=['POST'])
def speak_text():
    data = request.json or {}
    text = data.get('text', '')
    lang = data.get('lang', _app_language)
    queue_speech(text, lang=lang)
    return jsonify({"status": "queued"})


@app.route('/speak-detections', methods=['POST'])
def speak_detections():
    with _detections_lock:
        detections = list(_latest_detections)

    if not detections:
        return jsonify({"status": "no_detections"})

    max_items = request.json.get('max_items', 3) if request.is_json else 3
    queue_detection_messages(detections, max_items=max_items)

    ranked = rank_detections(detections)[:max_items]
    return jsonify({
        "status": "queued",
        "announced": [d["message"] for d in ranked]
    })


# ============================= MAP / NAVIGATION =============================
# Ported as-is from the other backend (Nominatim + Overpass + OSRM/ORS, free,
# no key). Same implementation as that file — no cooldown/caching/reranking
# logic from the previous version of this section.

ORS_API_KEY = config.ORS_API_KEY

OVERPASS_MIRRORS = [
    "https://overpass-api.de/api/interpreter",
    "https://overpass.kumi.systems/api/interpreter",
    "https://maps.mail.ru/osm/tools/overpass/api/interpreter",
]

CATEGORY_MAP = {
    "hospital":    [("amenity", "hospital"),   ("amenity", "clinic")],
    "pharmacy":    [("amenity", "pharmacy"), ("shop", "chemist"), ("shop", "pharmacy"), ("healthcare", "pharmacy")],
    "police":      [("amenity", "police")],
    "atm":         [("amenity", "atm")],
    "bus_stop":    [("highway", "bus_stop"),   ("amenity", "bus_station"), ("public_transport", "platform"), ("public_transport", "stop_position")],
    "train_station": [("railway", "station"),  ("railway", "halt")],
    "restaurant":  [("amenity", "restaurant"), ("amenity", "fast_food"), ("amenity", "cafe")],
    "food":        [("amenity", "restaurant"), ("amenity", "fast_food"), ("amenity", "cafe")],
    "school":      [("amenity", "school")],
    "college":     [("amenity", "college")],
    "bank":        [("amenity", "bank")],
    "fuel":        [("amenity", "fuel")],
    "supermarket": [("shop",    "supermarket")],
    "hotel":       [("tourism", "hotel"),      ("tourism", "guest_house")],
    "park":        [("leisure", "park")],
    "temple":      [("amenity", "place_of_worship")],
}

NOMINATIM_UA = "DrishtiApp/2.0 (blind navigation assistive app)"

_SETTLEMENT_TYPES = {"city", "town", "village", "hamlet", "municipality"}
_ADMIN_AREA_TYPES = {"neighbourhood", "quarter", "county", "state_district", "borough", "suburb"}


def _rerank_nominatim(data, query):
    """
    Nominatim's raw relevance order alone isn't reliable enough for a
    specific address/place lookup — without this, a same/similar-named
    place in a different city can rank ahead of the correct local match,
    since the viewbox bias below is a soft nudge, not a hard filter. This
    pushes exact/prefix name matches to the front, breaking ties by
    importance.

    Settlement points (city/town/village — class="place") are ranked above
    administrative boundary regions (taluka/district/county — class=
    "boundary") even on an exact name tie: a place can be both a town AND
    the taluka/district it sits in (e.g. "Miraj" is both), and the
    boundary's centroid is the middle of its whole polygon, which can sit
    well outside the actual town — leading to a route straight to the
    wrong spot even though the name matched perfectly.
    """
    q = query.strip().lower()

    def score(item):
        name = (item.get("namedetails") or {}).get("name", "") or item.get("display_name", "").split(",")[0]
        name = name.strip().lower()
        exact_name_match = 1 if name == q else 0
        is_settlement_point = 1 if (item.get("class") == "place" and item.get("type") in _SETTLEMENT_TYPES) else 0
        starts_with          = 1 if name.startswith(q) else 0
        importance             = float(item.get("importance", 0) or 0)
        return (exact_name_match, is_settlement_point, starts_with, importance)

    return sorted(data, key=score, reverse=True)


def build_overpass_query(tags, lat, lng, radius):
    parts = []
    for key, val in tags:
        parts.append(f'node["{key}"="{val}"](around:{radius},{lat},{lng});')
        parts.append(f'way["{key}"="{val}"](around:{radius},{lat},{lng});')
    return f'[out:json][timeout:25];({" ".join(parts)});out center 12;'


def query_overpass(overpass_q):
    last_exc = None
    for mirror in OVERPASS_MIRRORS:
        try:
            resp = requests.post(mirror, data={"data": overpass_q}, timeout=22,
                                  headers={"User-Agent": NOMINATIM_UA})
            if resp.status_code == 200:
                return resp.json()
            print(f"[Overpass] mirror {mirror} returned {resp.status_code}")
        except Exception as exc:
            print(f"[Overpass] mirror {mirror} failed: {exc}")
            last_exc = exc
    raise RuntimeError(f"All Overpass mirrors failed. Last: {last_exc}")


def _haversine_m(lat1, lon1, lat2, lon2):
    R = 6371000
    p1, p2 = math.radians(lat1), math.radians(lat2)
    dphi = math.radians(lat2 - lat1)
    dlmb = math.radians(lon2 - lon1)
    a = math.sin(dphi / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(dlmb / 2) ** 2
    return R * 2 * math.atan2(math.sqrt(a), math.sqrt(1 - a))


def _overpass_elements_to_places(elements, query, origin_lat=None, origin_lng=None):
    places = []
    for el in elements:
        elat = el.get("lat") or (el.get("center") or {}).get("lat")
        elng = el.get("lon") or (el.get("center") or {}).get("lon")
        if not elat or not elng:
            continue
        tags_el = el.get("tags", {})
        name = (tags_el.get("name") or tags_el.get("name:en") or query.title())
        addr = ", ".join(filter(None, [
            tags_el.get("addr:housenumber", ""), tags_el.get("addr:street", ""), tags_el.get("addr:city", ""),
        ]))
        entry = {
            "name": name, "formatted_address": addr, "vicinity": addr,
            "geometry": {"location": {"lat": elat, "lng": elng}},
        }
        if origin_lat is not None and origin_lng is not None:
            try:
                entry["distance_m"] = round(_haversine_m(origin_lat, origin_lng, float(elat), float(elng)))
            except (TypeError, ValueError):
                entry["distance_m"] = None
        places.append(entry)
    return places


@app.route("/search", methods=["GET"])
def search_places():
    query = request.args.get("query", "").strip()
    if not query:
        return jsonify({"places": []}), 200
    lat = request.args.get("lat", "")
    lng = request.args.get("lng", "")
    params = {"q": query, "format": "json", "limit": "8", "addressdetails": "1", "namedetails": "1"}
    if lat and lng:
        try:
            flat, flng = float(lat), float(lng)
            delta = 0.5
            params["viewbox"] = f"{flng-delta},{flat+delta},{flng+delta},{flat-delta}"
            params["bounded"] = "0"
        except ValueError:
            pass
    headers = {"User-Agent": NOMINATIM_UA}
    try:
        resp = requests.get("https://nominatim.openstreetmap.org/search", params=params, headers=headers, timeout=8)
        resp.raise_for_status()
        data = _rerank_nominatim(resp.json(), query)
    except Exception as exc:
        return jsonify({"error": str(exc)}), 502

    places = []
    for item in data:
        places.append({
            "name": item.get("display_name", ""),
            "formatted_address": item.get("display_name", ""),
            "vicinity": item.get("address", {}).get("road", ""),
            "geometry": {"location": {"lat": float(item["lat"]), "lng": float(item["lon"])}},
        })
    return jsonify({"places": places})


@app.route("/autocomplete", methods=["GET"])
def autocomplete_places():
    query = request.args.get("input", "").strip()
    if not query or len(query) < 2:
        return jsonify({"predictions": []}), 200
    lat = request.args.get("lat", "")
    lng = request.args.get("lng", "")
    params = {"q": query, "format": "json", "limit": "6", "namedetails": "1"}
    if lat and lng:
        try:
            flat, flng = float(lat), float(lng)
            delta = 0.5
            params["viewbox"] = f"{flng-delta},{flat+delta},{flng+delta},{flat-delta}"
            params["bounded"] = "0"
        except ValueError:
            pass
    headers = {"User-Agent": NOMINATIM_UA}
    try:
        resp = requests.get("https://nominatim.openstreetmap.org/search", params=params, headers=headers, timeout=6)
        resp.raise_for_status()
        data = _rerank_nominatim(resp.json(), query)
    except Exception:
        return jsonify({"predictions": []}), 200

    predictions = []
    for item in data:
        display = item.get("display_name", "")
        parts = display.split(",")
        main = parts[0].strip() if parts else display
        secondary = ", ".join(p.strip() for p in parts[1:3]) if len(parts) > 1 else ""
        predictions.append({
            "description": display, "place_id": item.get("place_id", ""),
            "structured_formatting": {"main_text": main, "secondary_text": secondary},
        })
    return jsonify({"predictions": predictions})


@app.route("/reverse-geocode", methods=["GET"])
def reverse_geocode():
    lat = request.args.get("lat", "")
    lng = request.args.get("lng", "")
    if not lat or not lng:
        return jsonify({"error": "lat, lng required"}), 400
    try:
        flat, flng = float(lat), float(lng)
    except ValueError:
        return jsonify({"error": "invalid lat/lng"}), 400
    headers = {"User-Agent": NOMINATIM_UA}
    try:
        resp = requests.get(
            "https://nominatim.openstreetmap.org/reverse",
            params={"lat": flat, "lon": flng, "format": "json", "zoom": "18", "addressdetails": "1"},
            headers=headers, timeout=8,
        )
        resp.raise_for_status()
        data = resp.json()
    except Exception as exc:
        return jsonify({"error": str(exc)}), 502

    addr = data.get("address", {})
    short = ", ".join(filter(None, [
        addr.get("road") or addr.get("suburb") or addr.get("neighbourhood"),
        addr.get("city") or addr.get("town") or addr.get("village"),
    ])) or data.get("display_name", "")

    return jsonify({
        "formatted_address": data.get("display_name", ""), "short_address": short,
        "lat": flat, "lng": flng,
    })


@app.route("/nearby", methods=["GET"])
def nearby_places():
    lat = request.args.get("lat", "").strip()
    lng = request.args.get("lng", "").strip()
    query = request.args.get("query", "").strip().lower()
    radius = request.args.get("radius", "2000")

    if not lat or not lng or not query:
        return jsonify({"error": "lat, lng, query required"}), 400
    try:
        radius = min(int(radius), 5000)
    except ValueError:
        radius = 2000

    tags = CATEGORY_MAP.get(query, [("name", query)])

    try:
        overpass_q = build_overpass_query(tags, lat, lng, radius)
        data = query_overpass(overpass_q)
        places = _overpass_elements_to_places(data.get("elements", []), query, float(lat), float(lng))

        if not places and radius < 5000:
            overpass_q = build_overpass_query(tags, lat, lng, 5000)
            data = query_overpass(overpass_q)
            places = _overpass_elements_to_places(data.get("elements", []), query, float(lat), float(lng))
    except Exception as exc:
        print(f"[Overpass] all mirrors failed: {exc}")
        return jsonify({"error": "Nearby search temporarily unavailable."}), 502

    places.sort(key=lambda p: p["distance_m"] if p.get("distance_m") is not None else float("inf"))
    return jsonify({"places": places})


@app.route("/route", methods=["GET"])
def get_route():
    try:
        start_lat = float(request.args["start_lat"])
        start_lon = float(request.args["start_lon"])
        end_lat   = float(request.args["end_lat"])
        end_lon   = float(request.args["end_lon"])
    except (KeyError, ValueError) as exc:
        return jsonify({"error": f"missing/invalid param: {exc}"}), 400

    if not (-90 <= start_lat <= 90 and -90 <= end_lat <= 90):
        return jsonify({"error": "latitude out of range"}), 400
    if not (-180 <= start_lon <= 180 and -180 <= end_lon <= 180):
        return jsonify({"error": "longitude out of range"}), 400

    if ORS_API_KEY:
        try:
            headers = {"Authorization": ORS_API_KEY, "Content-Type": "application/json"}
            body = {"coordinates": [[start_lon, start_lat], [end_lon, end_lat]]}
            resp = requests.post(
                "https://api.openrouteservice.org/v2/directions/foot-walking/geojson",
                json=body, headers=headers, timeout=10,
            )
            if resp.status_code == 200:
                return jsonify(resp.json())
        except Exception as exc:
            print(f"[ORS] failed, falling back to OSRM: {exc}")

    try:
        osrm_url = (
            f"https://router.project-osrm.org/route/v1/walking/"
            f"{start_lon},{start_lat};{end_lon},{end_lat}"
            f"?steps=true&overview=full&geometries=geojson"
        )
        resp = requests.get(osrm_url, timeout=12)
        resp.raise_for_status()
        osrm = resp.json()

        if osrm.get("code") != "Ok" or not osrm.get("routes"):
            return jsonify({"error": "No walking route found"}), 404

        route = osrm["routes"][0]
        leg = route["legs"][0]

        geojson = {
            "features": [{
                "geometry": route["geometry"],
                "properties": {
                    "segments": [{
                        "distance": route["distance"], "duration": route["duration"],
                        "steps": [
                            {
                                "distance": step["distance"], "duration": step["duration"],
                                "instruction": _osrm_instruction(step), "name": step.get("name", ""),
                                "type": _osrm_type(step),
                                "maneuver_location": step.get("maneuver", {}).get("location", [start_lon, start_lat]),
                            }
                            for step in leg.get("steps", [])
                        ],
                    }]
                },
            }]
        }
        return jsonify(geojson)
    except Exception as exc:
        print(f"[OSRM] error: {exc}")
        return jsonify({"error": f"Routing failed: {exc}"}), 502


def _osrm_instruction(step):
    maneuver = step.get("maneuver", {})
    mtype = maneuver.get("type", "")
    modifier = maneuver.get("modifier", "")
    name = step.get("name", "")
    dist = int(step.get("distance", 0))
    if mtype == "depart":
        return f"Head {modifier} on {name}" if name else "Head forward"
    if mtype == "arrive":
        return "You have arrived at your destination"
    if mtype == "turn":
        return f"Turn {modifier}" + (f" onto {name}" if name else "") + f" in {dist} m"
    if mtype in ("new name", "continue"):
        return f"Continue on {name}" if name else "Continue straight"
    if mtype == "roundabout":
        return f"At the roundabout, take exit {maneuver.get('exit', '')}"
    return f"Continue {modifier}" if modifier else "Continue"


def _osrm_type(step):
    mtype = step.get("maneuver", {}).get("type", "")
    modifier = step.get("maneuver", {}).get("modifier", "")
    if mtype == "depart":     return 11
    if mtype == "arrive":     return 10
    if mtype == "roundabout": return 7
    if mtype == "turn":
        return {"left": 0, "right": 1, "sharp left": 2, "sharp right": 3,
                "slight left": 4, "slight right": 5, "straight": 6}.get(modifier, 6)
    return 6


if __name__ == '__main__':
    print(f"\nFrontend : {FRONTEND_DIR}")
    print(f"General  : yolov8n.pt           | loads lazily, warming in background")
    print(f"Road Signs    : best_signs_v1.pt      | loads lazily, warming in background")
    print(f"DoorsTree: tree-door.pt          | loads lazily, warming in background")
    print(f"Stairs   : best_v3.pt            | loads lazily, warming in background")
    print(f"Potholes : road_damage_best.pt   | loads lazily, warming in background")
    print(f"Currency : currency.pt           | loads lazily, warming in background")
    print(f"Coins    : best_1.pt             | loads lazily, warming in background")
    print(f"Scene    : BLIP captioning       | loads lazily on first /describe-scene call")

    print(f"Open     : http://127.0.0.1:5000\n")

    # Kick off model warm-up in the background so the server can start
    # accepting connections (and answering /ping) immediately, instead of
    # blocking for 10-30+ seconds while every YOLO model loads and warms up.
    threading.Thread(target=_warm_all_models_background, daemon=True).start()

    threading.Timer(1.5, lambda: webbrowser.open("http://127.0.0.1:5000")).start()

    from waitress import serve
    print("Server   : waitress (production WSGI server)\n")
    # Extra threads so /ping stays responsive while YOLO/BLIP occupy workers.
    serve(app, host="0.0.0.0", port=5000, threads=16, channel_timeout=120)