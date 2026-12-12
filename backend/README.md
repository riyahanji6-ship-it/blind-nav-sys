# Drishti — Backend Structure

## What changed

```
backend/
├── app.py               Flask app + all routes/logic (was app.py + app1.py)
├── config.py              Paths, model list, thresholds, API keys — all env-driven
├── requirements.txt
├── .env.example            Copy to .env and fill in what you use
├── .gitignore              Fixed — see "Security fix" below
└── models/
    └── README.md           Which .pt files are actually used vs. dead weight
```

### 1. `app.py` + `app1.py` → one `app.py`

They were **not** two different features — a `diff` showed the entire
difference was which OCR engine `/read-text` tries first (Google Vision
vs. Tesseract). That's now one setting instead of two files to keep in
sync:

```
# .env
OCR_STRATEGY=vision_first      # or tesseract_first
```

`vision_first` (the default) matches what `app1.py` did — it's the more
recently edited of the two and reasons correctly that Tesseract's
confidence score isn't a reliable signal for handwriting. Delete
`app1.py` once you've moved over.

### 2. Hardcoded Windows paths → `config.py`

The original had:
```python
BACKEND_DIR  = r"C:\Users\hp 840 g7\OneDrive\Desktop\vs\backend"
FRONTEND_DIR = r"C:\Users\hp 840 g7\OneDrive\Desktop\vs\frontend1"
pytesseract.pytesseract.tesseract_cmd = r'C:\Program Files\Tesseract-OCR\tesseract.exe'
```
This only ever worked on that one laptop. `config.py` now derives
`BACKEND_DIR` from the file's own location, so it works unmodified on
any machine/OS. `TESSERACT_CMD` is blank by default (uses PATH) and only
needs setting in `.env` on Windows.

### 3. Security fix: `.gitignore`

**`service_account.json` was not in `.gitignore`.** If this repo has
ever been pushed to GitHub (even a private one, even briefly), treat
those credentials as compromised — rotate/regenerate the service account
key in Firebase/Google Cloud console. Going forward the new
`.gitignore` excludes it, along with `*.pt` model weights and the
`ocr_debug/` scratch folder that also weren't being ignored before.

### 4. Model files

7 of the 15 `.pt` files in your original `backend/` folder aren't
referenced anywhere in the code — see `models/README.md` for the exact
breakdown of which to keep, which look like dead duplicate versions, and
one (`best_v4.pt`) that looks like it might be a newer version the code
never got switched over to.

## Setting up

```bash
cd backend
python -m venv venv
venv\Scripts\activate          # Windows
# source venv/bin/activate     # macOS/Linux
pip install -r requirements.txt
cp .env.example .env           # then fill in GOOGLE_VISION_API_KEY etc.
# move your .pt files into models/ — see models/README.md
python app.py
```

## Not changed

The route logic, detection pipeline, OCR/translation/currency/color/TTS
code, and navigation endpoints are otherwise byte-for-byte what you had
— this pass fixed structure, portability, and the security gap without
touching business logic, since none of that was tested against your
actual model weights or a running Tesseract/CUDA install. If you'd like
it broken further into modules (e.g. `services/ocr.py`,
`services/detection.py`, `routes/`), that's a bigger follow-up — say the
word and I'll take a pass at it.
