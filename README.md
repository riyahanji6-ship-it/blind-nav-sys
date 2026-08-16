# Blind Navigation System

A system to help visually impaired users navigate using object detection, currency recognition, and OCR.

## Features
- Object detection for obstacles and signs
- Indian currency note/coin recognition
- Text-to-speech and translation support

## Setup

### Backend
1. Navigate to the `backend/` folder
2. Install dependencies: `pip install -r requirements.txt`
3. Add your `.env` file with required API keys (see `.env.example`)
4. Add your Firebase `service_account.json` (not included in repo for security)
5. Download model weights (`.pt` files) separately — not included due to size
6. Run: `python app.py`

### Frontend
1. Navigate to the `frontend1/` folder
2. Open `index.html` in a browser, or serve with a local server

## Notes
Model weight files and credentials are excluded from this repo. See `.gitignore` for details.
