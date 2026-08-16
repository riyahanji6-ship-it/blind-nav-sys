from flask import Flask, jsonify, request, send_from_directory, Response
from flask_cors import CORS
from PIL import Image
import cv2
import pytesseract
import pyttsx3
import threading
import time
import random
import webbrowser
import os
import re
import io
import base64
import math
import asyncio
import requests
import numpy as np
from ultralytics import YOLO
import torch
from langdetect import detect as _langdetect_detect, DetectorFactory as _LangDetectorFactory, LangDetectException
from deep_translator import GoogleTranslator
import edge_tts
from matplotlib.colors import XKCD_COLORS
try:
    import edge_tts
    _EDGE_TTS_AVAILABLE = True
except ImportError:
    _EDGE_TTS_AVAILABLE = False    
try:
    from transformers import BlipProcessor, BlipForConditionalGeneration
    _BLIP_AVAILABLE = True
except ImportError:
    _BLIP_AVAILABLE = False

from PIL import Image

_LangDetectorFactory.seed = 0  

_CPU_COUNT = os.cpu_count() or 4
torch.set_num_threads(max(1, _CPU_COUNT - 2))

_TORCH_DEVICE = "cuda" if torch.cuda.is_available() else "cpu"
print(f"[Device] Running inference on: {_TORCH_DEVICE}")

BACKEND_DIR  = r"C:\Users\hp 840 g7\OneDrive\Desktop\vs\backend"
FRONTEND_DIR = r"C:\Users\hp 840 g7\OneDrive\Desktop\vs\frontend1"

app = Flask(__name__)
CORS(app)

pytesseract.pytesseract.tesseract_cmd = r'C:\Program Files\Tesseract-OCR\tesseract.exe'

model = YOLO(os.path.join(BACKEND_DIR, "yolov8n.pt"))
model(np.zeros((480, 480, 3), dtype="uint8"), device=_TORCH_DEVICE, verbose=False)

model_signs = YOLO(os.path.join(BACKEND_DIR, "best_signs_v1.pt"))
model_signs(np.zeros((480, 480, 3), dtype="uint8"), device=_TORCH_DEVICE, verbose=False)

model_doors_trees = YOLO(os.path.join(BACKEND_DIR, "tree-door.pt"))
model_doors_trees(np.zeros((480, 480, 3), dtype="uint8"), device=_TORCH_DEVICE, verbose=False)

model_stairs_crossing = YOLO(os.path.join(BACKEND_DIR, "best_v3.pt"))
model_stairs_crossing(np.zeros((480, 480, 3), dtype="uint8"), device=_TORCH_DEVICE, verbose=False)

model_potholes = YOLO(os.path.join(BACKEND_DIR, "road_damage_best.pt"))
model_potholes(np.zeros((640, 640, 3), dtype="uint8"), device=_TORCH_DEVICE, verbose=False)

model_currency = YOLO(os.path.join(BACKEND_DIR, "currency.pt"))
model_currency(np.zeros((480, 480, 3), dtype="uint8"), device=_TORCH_DEVICE, verbose=False)

model_coins = YOLO(os.path.join(BACKEND_DIR, "best_1.pt"))
model_coins(np.zeros((480, 480, 3), dtype="uint8"), device=_TORCH_DEVICE, verbose=False)

YOLO_CONF    = 0.55
SIGNS_CONF   = 0.45
DOORS_TREES_CONF = 0.80
CURRENCY_CONF     = 0.60
COIN_CONF         = 0.60
STAIRS_CROSSING_CONF = 0.55
POTHOLE_CONF = 0.65
POTHOLE_MIN_GROUND_FRAC = 0.45

# Google Cloud Vision is used as a fallback OCR engine for handwriting and
# other text Tesseract struggles with. Get a free API key at
# https://console.cloud.google.com/apis/credentials (enable the "Cloud
# Vision API" first) and set it as an environment variable, e.g.:
#   setx GOOGLE_VISION_API_KEY "your-key-here"   (Windows, new terminal after)
#   export GOOGLE_VISION_API_KEY="your-key-here" (macOS/Linux)
# The free tier covers 1,000 requests/month. If the key isn't set, the
# fallback is simply skipped and Tesseract's result (even if weak) is used.
GOOGLE_VISION_API_KEY = os.environ.get("GOOGLE_VISION_API_KEY", "")
GOOGLE_VISION_URL = "https://vision.googleapis.com/v1/images:annotate"

SUPPORTED_LANGS = {"en", "hi", "mr"}
_app_language = "en"
TESSERACT_LANGS = "eng+hin+mar"
_DEVANAGARI_RE = re.compile(r'[\u0900-\u097F]')


def detect_ocr_language(text):
    if not _DEVANAGARI_RE.search(text):
        return "en"
    try:
        detected = _langdetect_detect(text)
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

COLOR_SATURATION_THRESHOLD = 30


def _classify_achromatic(lab):
    """Buckets a near-neutral pixel by brightness (Lab L) and warm tint (b).
    Warmth is checked before the brightness bucket, so a warm cream/off-white
    surface isn't misread as plain gray just because it's moderately lit."""
    L = lab[0]
    warmth = lab[2] - 128.0  # b channel, centered at 0

    if L < 55:
        return "black"
    if L < 100:
        return "dark gray"
    if L < 150:
        return "gray"
    if warmth > 18:
        return "cream"
    if warmth > 8:
        return "off white"
    if L < 185:
        return "light gray"
    if L < 215:
        return "silver"
    return "white"

# XKCD 949-color crowd-sourced survey — used for accurate, descriptive
# English color naming (e.g. "dusty rose" instead of just "pink").
def _hex_to_lab(hex_str):
    hex_str = hex_str.lstrip('#')
    r, g, b = int(hex_str[0:2], 16), int(hex_str[2:4], 16), int(hex_str[4:6], 16)
    return _rgb_to_lab((r, g, b))

XKCD_LAB = {
    name.replace('xkcd:', ''): _hex_to_lab(hexcode)
    for name, hexcode in XKCD_COLORS.items()
}


def _center_roi(frame, frac=0.5):
    h, w = frame.shape[:2]
    ch, cw = max(1, int(h * frac)), max(1, int(w * frac))
    y0, x0 = (h - ch) // 2, (w - cw) // 2
    return frame[y0:y0 + ch, x0:x0 + cw]


def _dominant_color_bgr(roi):
    small = cv2.resize(roi, (48, 48), interpolation=cv2.INTER_AREA)
    hsv = cv2.cvtColor(small, cv2.COLOR_BGR2HSV).astype(np.float32)
    v = hsv[:, :, 2]

    # Only strip true glare/near-black pixels here — NOT low-saturation
    # pixels. Filtering on saturation used to throw out the object itself
    # whenever the object was white/gray/cream (since those are naturally
    # low-saturation), leaving only stray background pixels to average —
    # that was the actual cause of white/cream reading back as gray.
    mask = (v > 25) & (v < 250)

    data_all = small.reshape((-1, 3)).astype(np.float32)
    mask_flat = mask.reshape(-1)
    data = data_all[mask_flat] if mask_flat.sum() >= 20 else data_all

    # Median is robust to the remaining minority of background/shadow
    # pixels without needing iterative clustering — faster than k-means
    # and doesn't need a cluster count picked in advance.
    return np.median(data, axis=0)
# HSV saturation is unreliable at low brightness: S = (max-min)/max, so at
# low V even tiny sensor noise (a couple of RGB units apart) inflates S past
# the threshold and sends genuine black/near-black pixels into the chromatic
# pool, where they'd wrongly match something like "dark brown". Below this
# lightness, skip the saturation check and go straight to brightness-based
# classification instead.
LOW_LIGHT_L_THRESHOLD = 90


def nearest_color_name(bgr_pixel):
    """Returns (name, distance) from the curated everyday-color list."""
    b, g, r = [float(c) for c in bgr_pixel]
    lab = _rgb_to_lab((r, g, b))

    if lab[0] < LOW_LIGHT_L_THRESHOLD:
        return _classify_achromatic(lab), 0.0

    hsv_s = int(cv2.cvtColor(np.uint8([[[b, g, r]]]), cv2.COLOR_BGR2HSV)[0][0][1])
    if hsv_s < COLOR_SATURATION_THRESHOLD:
        return _classify_achromatic(lab), 0.0

    best_name, best_dist = None, float("inf")
    for name, ref_lab in CHROMATIC_REFERENCE_LAB.items():
        dl = lab[0] - ref_lab[0]
        da = lab[1] - ref_lab[1]
        db = lab[2] - ref_lab[2]
        dist = float(np.sqrt(dl * dl + da * da + db * db))
        if dist < best_dist:
            best_name, best_dist = name, dist

    return best_name, best_dist


def describe_color_quality(bgr_pixel):
    hsv = cv2.cvtColor(np.uint8([[bgr_pixel]]), cv2.COLOR_BGR2HSV)[0][0]
    h, s, v = int(hsv[0]), int(hsv[1]), int(hsv[2])

    if v < 60:
        return "dark"
    if v > 200 and s < 60:
        return "light"
    if s > 180:
        return "bright, vivid"
    if s < 60:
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
    gray = cv2.resize(gray_roi, (150, 150))
    edges = cv2.Canny(gray, 50, 150)
    edge_density = float(np.count_nonzero(edges)) / edges.size

    if edge_density < 0.02:
        return "solid", edge_density

    lines = cv2.HoughLinesP(edges, 1, np.pi / 180, threshold=25, minLineLength=30, maxLineGap=8)
    if lines is None or len(lines) < 4:
        return "patterned", edge_density
    lines = lines.reshape(-1, 4)  # robust to both (N,1,4) and (N,4) shapes
    angles = np.array([
        math.degrees(math.atan2(y2 - y1, x2 - x1)) % 180
        for (x1, y1, x2, y2) in lines
    ])
    hist, _ = np.histogram(angles, bins=18, range=(0, 180))
    total = hist.sum()
    if total == 0:
        return "patterned", edge_density

    order = np.argsort(hist)[::-1]
    top1_share = hist[order[0]] / total
    top2_share = hist[order[1]] / total if len(order) > 1 else 0.0
    peak1_angle = order[0] * 10 + 5
    peak2_angle = order[1] * 10 + 5
    angle_gap = abs(peak1_angle - peak2_angle)
    angle_gap = min(angle_gap, 180 - angle_gap)

    if top1_share > 0.35 and top2_share > 0.2 and 70 <= angle_gap <= 110:
        return "checked", edge_density
    if top1_share > 0.45:
        return "striped", edge_density
    return "patterned", edge_density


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


FRAME_SKIP_INTERVAL = 3

_clahe = cv2.createCLAHE(clipLimit=2.0, tileGridSize=(8, 8))

FOCAL_LENGTH_PX = 600

KNOWN_HEIGHTS_M = {
    "person": 1.70,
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


def estimate_distance_m(label, bbox_height_px, heights=None):
    if bbox_height_px <= 0:
        return None
    if heights is None:
        heights = KNOWN_HEIGHTS_M
    real_h = heights.get(label, DEFAULT_HEIGHT_M)
    return round((real_h * FOCAL_LENGTH_PX) / bbox_height_px, 2)


def get_position(center_x, frame_width):
    if center_x < frame_width / 3:
        return "on your left"
    if center_x > 2 * frame_width / 3:
        return "on your right"
    return "ahead"


def preprocess_frame(frame):
    blurred  = cv2.GaussianBlur(frame, (3, 3), 0)
    lab      = cv2.cvtColor(blurred, cv2.COLOR_BGR2LAB)
    l, a, b  = cv2.split(lab)
    l        = _clahe.apply(l)
    enhanced = cv2.cvtColor(cv2.merge([l, a, b]), cv2.COLOR_LAB2BGR)
    return enhanced


def draw_box(frame, x1, y1, x2, y2, label, conf, color):
    cv2.rectangle(frame, (int(x1), int(y1)), (int(x2), int(y2)), color, 2)
    text = f"{label} {conf:.0%}" if conf is not None else label
    (tw, th), _ = cv2.getTextSize(text, cv2.FONT_HERSHEY_SIMPLEX, 0.55, 1)
    cv2.rectangle(frame,
                  (int(x1), int(y1) - th - 6),
                  (int(x1) + tw, int(y1)), color, -1)
    cv2.putText(frame, text, (int(x1), int(y1) - 4),
                cv2.FONT_HERSHEY_SIMPLEX, 0.55, (255, 255, 255), 1, cv2.LINE_AA)


KNOWN_DENOMINATIONS_INR = [2000, 500, 200, 100, 50, 20, 10]

WORD_TO_VALUE = {
    "one":     1,
    "two":     2,
    "five":    5,
    "ten":     10,
    "twenty":  20,
}


def _extract_value_from_label(label):
    digits = re.findall(r'\d+', label)
    if digits:
        return int(digits[0])

    label_lower = label.strip().lower()
    if label_lower in WORD_TO_VALUE:
        return WORD_TO_VALUE[label_lower]

    for word, value in WORD_TO_VALUE.items():
        if word in label_lower.split("_") or word in label_lower.split():
            return value

    return None


COIN_ONLY_VALUES = {1, 2, 5}
NOTE_ONLY_VALUES = {50, 100, 200, 500, 2000}


def _determine_currency_type(label, value):
    label_lower = label.strip().lower()

    if "coin" in label_lower:
        return "coin"
    if "note" in label_lower:
        return "note"

    if label_lower in WORD_TO_VALUE:
        return "coin"

    if value in COIN_ONLY_VALUES:
        return "coin"
    if value in NOTE_ONLY_VALUES:
        return "note"

    return "note"


def _ocr_currency_fallback(frame):
    text, _conf = _ocr_extract_text(frame, min_confidence=35)
    print(f"[Currency OCR] extracted text: {text!r}")

    for token in re.findall(r'\d+', text):
        try:
            value = int(token)
        except ValueError:
            continue
        if value in KNOWN_DENOMINATIONS_INR:
            return value, 0.35

    return None, 0.0


def recognize_currency(frame):
    best_value, best_conf, best_source, best_type = None, 0.0, None, None

    if model_currency is not None:
        results = model_currency(frame, conf=0.05, imgsz=480, device=_TORCH_DEVICE, verbose=False)

        all_detections = []
        for result in results:
            for box in result.boxes:
                conf  = float(box.conf)
                label = model_currency.names[int(box.cls)]
                all_detections.append((label, round(conf, 3)))
                if conf >= CURRENCY_CONF and conf > best_conf:
                    value = _extract_value_from_label(label)
                    if value is not None:
                        best_conf   = conf
                        best_value  = value
                        best_type   = _determine_currency_type(label, value)
                        best_source = "currency-model"
        print(f"[Currency DEBUG] conf_threshold={CURRENCY_CONF} raw_detections={all_detections}")

    if model_coins is not None:
        results = model_coins(frame, conf=0.05, imgsz=480, device=_TORCH_DEVICE, verbose=False)

        all_coin_detections = []
        for result in results:
            for box in result.boxes:
                conf  = float(box.conf)
                label = model_coins.names[int(box.cls)]
                all_coin_detections.append((label, round(conf, 3)))
                if conf >= COIN_CONF and conf > best_conf:
                    value = _extract_value_from_label(label)
                    if value is not None:
                        best_conf   = conf
                        best_value  = value
                        best_type   = "coin"
                        best_source = "coin-model"
        print(f"[Coin DEBUG] conf_threshold={COIN_CONF} raw_detections={all_coin_detections}")

    if best_value is not None:
        return best_value, round(best_conf, 2), best_source, best_type

    value, conf = _ocr_currency_fallback(frame)
    if value is not None:
        return value, conf, "ocr-fallback", "note"

    return None, 0.0, None, None


import queue as _queue

_speech_queue = _queue.Queue()

_VOICE_ID_BY_LANG = {}
_warned_missing_voice_for = set()


def _discover_voice_ids():
    probe = pyttsx3.init('sapi5')
    try:
        voices = probe.getProperty('voices')
    finally:
        probe.stop()

    keyword_map = {
        "hi": ("hi-in", "hindi", "heera", "hemant"),
        "mr": ("mr-in", "marathi"),
    }
    found = {}
    for voice in voices:
        haystack = f"{voice.id} {getattr(voice, 'name', '')}".lower()
        for lang, keywords in keyword_map.items():
            if lang not in found and any(k in haystack for k in keywords):
                found[lang] = voice.id
    return found


_VOICE_ID_BY_LANG = _discover_voice_ids()
for _lang in ("hi", "mr"):
    if _lang in _VOICE_ID_BY_LANG:
        print(f"TTS voice found for '{_lang}': {_VOICE_ID_BY_LANG[_lang]}")
    else:
        print(f"TTS: no installed SAPI5 voice found for '{_lang}'.")


def _tts_worker():
    engine = pyttsx3.init('sapi5')
    default_voice = engine.getProperty('voice')
    while True:
        item = _speech_queue.get()
        if item is None:
            continue
        text, lang = item
        voice_id = _VOICE_ID_BY_LANG.get(lang, default_voice)
        try:
            engine.setProperty('voice', voice_id)
        except Exception:
            pass
        engine.say(text)
        engine.runAndWait()

threading.Thread(target=_tts_worker, daemon=True).start()


def queue_speech(text, lang=None):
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


def _decode_uploaded_frame(req):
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
    max_side = 960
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

    results_general = model(processed, conf=YOLO_CONF, imgsz=640, device=_TORCH_DEVICE, verbose=False)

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
            dist     = estimate_distance_m(label, y2 - y1, KNOWN_HEIGHTS_M)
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

    if run_secondary:
        new_signs_detections = []
        results_signs = model_signs(processed, conf=SIGNS_CONF, imgsz=480, device=_TORCH_DEVICE, verbose=False)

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
                dist     = estimate_distance_m(label, box_height, KNOWN_HEIGHTS_SIGNS)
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

    if run_secondary:
        new_doors_trees_detections = []
        results_doors_trees = model_doors_trees(processed, conf=DOORS_TREES_CONF, imgsz=480, device=_TORCH_DEVICE, verbose=False)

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
                dist     = estimate_distance_m(label, box_height, KNOWN_HEIGHTS_DOORS_TREES)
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

    if run_secondary:
        new_stairs_crossing_detections = []
        results_stairs_crossing = model_stairs_crossing(processed, conf=STAIRS_CROSSING_CONF, imgsz=480, device=_TORCH_DEVICE, verbose=False)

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
                dist     = estimate_distance_m(label, box_height, KNOWN_HEIGHTS_STAIRS_CROSSING)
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

    if run_secondary and model_potholes is not None:
        new_pothole_detections = []
        results_potholes = model_potholes(processed, conf=POTHOLE_CONF, imgsz=640, device=_TORCH_DEVICE, verbose=False)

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
                dist     = estimate_distance_m(label, box_height, KNOWN_HEIGHTS_POTHOLE)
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
    return jsonify({"status": "ok"})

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
    if upscale and max(h, w) < 1000:
        frame = cv2.resize(frame, (w * 2, h * 2), interpolation=cv2.INTER_CUBIC)
    gray  = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
    clahe = cv2.createCLAHE(clipLimit=2.5, tileGridSize=(8, 8))
    return clahe.apply(gray)


_JUNK_CHARS = '?!=+*#@%^&<>[]{}|~`_\\/'
_SYMBOL_ONLY_RE = re.compile(r'^[' + re.escape(_JUNK_CHARS) + r']+$')


def _clean_ocr_word(word):
    if _SYMBOL_ONLY_RE.match(word):
        return None
    cleaned = word.strip(_JUNK_CHARS)
    return cleaned if cleaned else None


TESSERACT_LANG_GROUPS = ["eng", "hin+mar"]

_OCR_GOOD_ENOUGH_SCORE = 8.0


def _run_tesseract(image, psm, lang_group, min_confidence):
    try:
        data = pytesseract.image_to_data(
            image,
            config=f'--oem 1 --psm {psm} -l {lang_group}',
            output_type=pytesseract.Output.DICT
        )
    except Exception:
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
    # Confidence-led scoring: a short, high-confidence reading should beat a
    # longer, low-confidence one. Length only nudges the score (capped),
    # so it can't outweigh confidence the way raw len(joined) did before.
    length_bonus = min(len(joined), 30) / 30.0   # 0..1
    score = avg_conf * (1.0 + 0.25 * length_bonus)
    return (score, joined, avg_conf, lang_group)


def _ordered_lang_groups():
    # Try the script that matches the app's current language first (e.g.
    # if the user is in Hindi/Marathi mode, prefer hin+mar) so a confident
    # same-script reading wins before the other script's model even gets a
    # chance to produce a competing (and possibly garbled) candidate.
    preferred = "hin+mar" if _app_language in ("hi", "mr") else "eng"
    others = [g for g in TESSERACT_LANG_GROUPS if g != preferred]
    return [preferred] + others


def _ocr_extract_text(frame, min_confidence=45):
    lang_groups = _ordered_lang_groups()
    fast_gray = _prepare_for_ocr(frame, upscale=False)

    candidates = []
    for lang_group in lang_groups:
        result = _run_tesseract(fast_gray, psm=6, lang_group=lang_group, min_confidence=min_confidence)
        if result:
            candidates.append(result)
            # A confident match in the preferred (expected) script — stop
            # here rather than letting the other script's model compete.
            if result[0] >= _OCR_GOOD_ENOUGH_SCORE and result[2] >= 70:
                return result[1], result[2]

    if candidates:
        candidates.sort(key=lambda c: c[0], reverse=True)
        if candidates[0][0] >= _OCR_GOOD_ENOUGH_SCORE:
            best = candidates[0]
            return best[1], best[2]

    gray = _prepare_for_ocr(frame, upscale=True)
    _, otsu = cv2.threshold(gray, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
    adaptive = cv2.adaptiveThreshold(gray, 255, cv2.ADAPTIVE_THRESH_GAUSSIAN_C,
                                      cv2.THRESH_BINARY, 31, 15)

    for image in (otsu, adaptive):
        for psm in (6, 11):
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
# tries it first whenever a key is configured (see route below).


def _google_vision_ocr(frame):
    if not GOOGLE_VISION_API_KEY:
        return None  # no key configured — silently skip the fallback

    ok, buf = cv2.imencode(".jpg", frame, [cv2.IMWRITE_JPEG_QUALITY, 92])
    if not ok:
        return None
    image_b64 = base64.b64encode(buf.tobytes()).decode("ascii")

    body = {
        "requests": [{
            "image": {"content": image_b64},
            "features": [{"type": "DOCUMENT_TEXT_DETECTION"}],
            # Hint both scripts we support; Vision will pick what's actually there.
            "imageContext": {"languageHints": ["en", "hi", "mr"]},
        }]
    }
    try:
        resp = requests.post(
            GOOGLE_VISION_URL,
            params={"key": GOOGLE_VISION_API_KEY},
            json=body,
            timeout=10,
        )
        resp.raise_for_status()
        data = resp.json()
    except Exception as e:
        print(f"[GoogleVision] request failed: {e}")
        return None

    result = (data.get("responses") or [{}])[0]
    if "error" in result:
        print(f"[GoogleVision] API error: {result['error']}")
        return None

    text = (result.get("fullTextAnnotation") or {}).get("text", "").strip()
    return text or None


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

    if not _BLIP_AVAILABLE:
        _blip_load_error = (
            "Scene description needs the 'transformers' and 'pillow' packages. "
            "Install with: pip install transformers pillow"
        )
        print(f"[Scene] {_blip_load_error}")
        return False

    try:
        print("[Scene] Loading BLIP captioning model (first use only, this can take a minute)...")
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
DEBUG_FRAME_QUALITY = os.environ.get("DEBUG_FRAME_QUALITY", "0") == "1"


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


def _generate_scene_caption(frame, max_new_tokens=25):
    if not _ensure_blip_loaded():
        return None

    if _frame_is_degenerate(frame, _last_scene_frame_hash):
        return "__no_camera_view__"

    h, w = frame.shape[:2]
    max_side = 640
    if max(h, w) > max_side:
        scale = max_side / max(h, w)
        frame = cv2.resize(frame, (int(w * scale), int(h * scale)), interpolation=cv2.INTER_AREA)

    rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
    image = Image.fromarray(rgb_frame)

    inputs = _blip_processor(image, return_tensors="pt").to(_TORCH_DEVICE)
    num_beams = 5 if _TORCH_DEVICE == "cuda" else 2
    with torch.no_grad():
        output_ids = _blip_model.generate(
            **inputs,
            max_new_tokens=max_new_tokens,
            num_beams=num_beams,
            repetition_penalty=1.5,
            no_repeat_ngram_size=3,
            early_stopping=True,
        )
    caption = _blip_processor.decode(output_ids[0], skip_special_tokens=True).strip()

    caption = re.sub(r'\b(\w+)(\s+\1){2,}\b', r'\1', caption, flags=re.IGNORECASE)

    return caption


@app.route('/read-text', methods=['POST'])
def read_text():
    print("[ReadText] request received")
    frame = _decode_uploaded_frame(request)
    if frame is None:
        print("[ReadText] no frame in request (camera not ready on client?)")
        return jsonify({"error": "No frame uploaded. Expected multipart/form-data with a 'frame' file."}), 400

    text = ""
    source = "none"

    # Tesseract's confidence score reflects how sure it is of each glyph
    # shape, not whether the overall reading is actually correct — on
    # handwriting it often scores "confidently" on the wrong letters. So we
    # can't reliably use that confidence to decide whether to bother with
    # Google Vision. Instead: if a Vision key is configured, try Vision
    # first (it handles both printed and handwritten text well) and only
    # fall back to Tesseract — fast, free, fully offline — if Vision fails
    # or no key is set.
    if GOOGLE_VISION_API_KEY:
        print("[ReadText] trying Google Vision first...")
        vision_text = _google_vision_ocr(frame)
        if vision_text:
            text = vision_text
            source = "google-vision"
            print(f"[ReadText] google-vision result: {text!r}")
        else:
            print("[ReadText] google-vision returned nothing, falling back to tesseract")
    else:
        print("[ReadText] GOOGLE_VISION_API_KEY not set — using tesseract only")

    if not text:
        tess_text, conf = _ocr_extract_text(frame)
        print(f"[ReadText] tesseract result: {tess_text!r} (confidence={conf:.1f})")
        if tess_text:
            text = tess_text
            source = "tesseract"

    print(f"[ReadText] final source={source} text={text!r}")

    target_lang = request.args.get('target_lang', _app_language)
    if target_lang not in SUPPORTED_LANGS:
        target_lang = _app_language

    if not text:
        return jsonify({
            "text":          "",
            "original_text": "",
            "detected_lang": None,
            "target_lang":   target_lang,
            "translated":    False,
            "source":        source,
        })

    detected_lang        = detect_ocr_language(text)
    final_text, was_translated = translate_text(text, detected_lang, target_lang)

    return jsonify({
        "text":          final_text,
        "original_text": text,
        "detected_lang": detected_lang,
        "target_lang":   target_lang,
        "translated":    was_translated,
        "source":        source,
    })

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

    # Announce the scene description the same way detections are announced,
    # via the offline pyttsx3 speech queue.
    queue_speech(final_caption, lang=target_lang)

    return jsonify({
        "description":          final_caption,
        "original_description": caption,
        "target_lang":           target_lang,
        "translated":            was_translated,
    })

@app.route('/recognize-currency', methods=['POST'])
def recognize_currency_route():
    frame = _decode_uploaded_frame(request)
    if frame is None:
        return jsonify({"error": "No frame uploaded. Expected multipart/form-data with a 'frame' file."}), 400

    value, confidence, source, currency_type = recognize_currency(frame)

    if value is None:
        return jsonify({"status": "not_found"})

    message_table = (
        CURRENCY_COIN_MESSAGE_TRANSLATIONS if currency_type == "coin"
        else CURRENCY_MESSAGE_TRANSLATIONS
    )
    message = message_table.get(_app_language, message_table["en"]).format(value=value)

    return jsonify({
        "status":     "found",
        "value":      value,
        "currency":   "INR",
        "type":       currency_type,
        "confidence": confidence,
        "source":     source,
        "message":    message
    })


@app.route('/recognize-color', methods=['POST'])
def recognize_color():
    frame = _decode_uploaded_frame(request)
    if frame is None:
        return jsonify({"error": "No frame uploaded. Expected multipart/form-data with a 'frame' file."}), 400

    roi = _center_roi(frame, frac=0.35)
    if roi.size == 0:
        return jsonify({"error": "Empty region of interest."}), 400

    dominant_bgr = _dominant_color_bgr(roi)
    color_name_en, color_dist = nearest_color_name(dominant_bgr)
    tone_en = describe_color_quality(dominant_bgr)

    gray_roi = cv2.cvtColor(roi, cv2.COLOR_BGR2GRAY)
    pattern_en, edge_density = classify_pattern(gray_roi)

    target_lang = request.args.get('target_lang', _app_language)
    if target_lang not in SUPPORTED_LANGS:
        target_lang = _app_language

    tone_table = TONE_TRANSLATIONS.get(target_lang, TONE_TRANSLATIONS["en"])
    tone_localized = tone_table.get(tone_en, tone_en)

    color_table = COLOR_NAME_TRANSLATIONS.get(target_lang, COLOR_NAME_TRANSLATIONS["en"])
    color_name = color_table.get(color_name_en, color_name_en)

    pattern_table = PATTERN_TRANSLATIONS.get(target_lang, PATTERN_TRANSLATIONS["en"])

    if pattern_en == "solid":
        message_table = COLOR_MESSAGE_TRANSLATIONS
        message = message_table.get(target_lang, message_table["en"]).format(
            tone=tone_localized, color=color_name
        )
        pattern_name = None
    else:
        pattern_name = pattern_table.get(pattern_en, pattern_en)
        message_table = COLOR_PATTERN_MESSAGE_TRANSLATIONS
        message = message_table.get(target_lang, message_table["en"]).format(
            tone=tone_localized, color=color_name, pattern=pattern_name
        )

    b, g, r = [int(c) for c in dominant_bgr]
    return jsonify({
        "status":             "found",
        "color":              color_name_en,
        "color_translated":   color_name,
        "tone":               tone_en,
        "tone_translated":    tone_localized,
        "rgb":                {"r": r, "g": g, "b": b},
        "hex":                '#{:02x}{:02x}{:02x}'.format(r, g, b),
        "color_match_distance": round(color_dist, 1),
        "pattern":            pattern_en,
        "pattern_translated": pattern_name,
        "edge_density":       round(edge_density, 4),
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
        print(f"[edge-tts] failed for lang={lang!r}: {e}")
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

ORS_API_KEY = os.environ.get("ORS_API_KEY", "")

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
    print(f"General  : yolov8n.pt       | {list(model.names.values())}")
    print(f"Road Signs    : best_signs_v1.pt  | {list(model_signs.names.values())}")
    print(f"DoorsTree: tree-door.pt      | {list(model_doors_trees.names.values())}")
    print(f"Stairs   : best_v3.pt        | {list(model_stairs_crossing.names.values())}")
    print(f"Potholes : road_damage_best.pt | {list(model_potholes.names.values())}")
    print(f"Currency : currency.pt | {list(model_currency.names.values())}")
    print(f"Coins    : best_1.pt          | {list(model_coins.names.values())}")
    print(f"Scene    : BLIP captioning    | loads lazily on first /describe-scene call")

    print(f"Open     : http://127.0.0.1:5000\n")

    threading.Timer(1.5, lambda: webbrowser.open("http://127.0.0.1:5000")).start()

    from waitress import serve
    print("Server   : waitress (production WSGI server)\n")
    serve(app, host="0.0.0.0", port=5000, threads=8)