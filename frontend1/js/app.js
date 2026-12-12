/* =====================================================
   TRANSLATIONS
===================================================== */

// Backend base URL. Relative paths only work when this page is served by
 // Flask on :5000. Opening via Live Server, Cursor preview, or file:// makes
 // "/ping" hit the wrong origin and shows "Backend: not reachable" forever.
var API_BASE = (function () {
  try {
    if (location.protocol === "file:") return "http://127.0.0.1:5000";
    var host = location.hostname;
    var port = String(location.port || "");
    if ((host === "localhost" || host === "127.0.0.1") && port && port !== "5000") {
      return "http://127.0.0.1:5000";
    }
  } catch (e) {}
  return "";
})();

function apiUrl(path) {
  if (!path) return API_BASE || "/";
  if (/^https?:\/\//i.test(path)) return path;
  return API_BASE + path;
}
window.apiUrl = apiUrl;
window.API_BASE = API_BASE;

const LANGS = {

  en: {
    "splash-title":          "Navigate<br>with confidence",
    "splash-sub":            "Smart camera guidance, hazard alerts<br>and voice assistance — all in one app",
    "get-started":           "Get started",
    "have-account":          "I already have an account",
    "name-q":                "What should we call you?",
    "name-sub":              "Type your name, or switch to voice",
    "type":                  "<svg class='icon' viewBox='0 0 24 24' fill='none' stroke-width='2' stroke-linecap='round' stroke-linejoin='round'><rect x='2' y='6' width='20' height='12' rx='2'/><path d='M6 10h0M10 10h0M14 10h0M18 10h0M6 14h12'/></svg> Type",
    "speak":                 "<svg class='icon' viewBox='0 0 24 24' fill='none' stroke-width='2' stroke-linecap='round' stroke-linejoin='round'><path d='M12 2a3 3 0 0 0-3 3v6a3 3 0 0 0 6 0V5a3 3 0 0 0-3-3Z'/><path d='M19 10v1a7 7 0 0 1-14 0v-1M12 18v4M9 22h6'/></svg> Speak",
    "tap-speak":             "Tap mic and say your name",
    "continue":              "Continue",
    "skip":                  "Skip for now",
    "welcome-comma":         "Welcome,",
    "welcome-sub":           "You're all set. The app will guide you<br>with voice and live alerts as you move.",
    "go-home":               "Go to home",
    "camera-active":         "Camera active · AI ready",
    "detect":                "Detect",
    "read-text":             "Read text",
    "currency":              "Currency",
    "color":                 "Color",
    "speak-btn":             "Speak",
    "live-alert-text":       "Step detected ahead",
    "live-alert-sub":        "0.4 m · tap camera card for details",
    "no-hazards":            "No hazards detected",
    "area-clear":            "Area clear",
    "unknown-distance":      "unknown distance",
    "detected-suffix":       "detected",
    "quick-access":          "Quick access",
    "navigation":            "Navigation",
    "nav-sub":               "Smart path & directions",
    "transport":             "Transport",
    "transport-sub":         "Bus & train assist",
    "help":                  "Help",
    "help-sub":              "Guide & tutorial",
    "about":                 "About us",
    "about-sub":             "Project & team info",
    "finder":                "Object Finder",
    "finder-sub":            "Say it, we'll find it",
    "finder-title":          "Object Finder",
    "finder-searching":      "Searching for",
    "finder-clear":          "Clear",
    "finder-common":         "Or pick a common item",
    "finder-note":           "Object Finder recognizes common everyday items (phone, bottle, bag, chair, cup, remote, book, laptop, and similar). Small or uncommon items like keys may not always be detected — try holding them near a recognized object, or slowly pan the camera around the area.",
    "where-to":              "Where to?",
    "search-placeholder":    "Search or speak a destination",
    "recent":                "Recent searches",
    "visited-yesterday":     "420 m · visited yesterday",
    "visited-3days":         "1.2 km · visited 3 days ago",
    "saved-places":          "Saved places",
    "home-place":            "Home",
    "via-main":              "2.4 km · via main road",
    "nearby":                "Nearby",
    "nearby-hospital":       "Hospital",
    "nearby-pharmacy":       "Pharmacy",
    "nearby-police":         "Police",
    "nearby-atm":            "ATM",
    "nearby-bus":            "Bus Stop",
    "nearby-food":           "Food",
    "next-turn":             "Next turn",
    "turn-right":            "Turn right · 40 m",
    "accessible-route":      "Accessible route · updated now",
    "meters":                "Meters",
    "minutes":               "Minutes",
    "turns":                 "Turns",
    "voice-guidance":        "Voice guidance on",
    "voice-guidance-off":    "Voice guidance off",
    "activity-history":      "Activity history",
    "all":                   "All",
    "routes":                "Routes",
    "alerts":                "Alerts",
    "text-scans":            "Text scans",
    "today":                 "Today",
    "yesterday":             "Yesterday",
    "trip-hospital":         "Trip to City Hospital",
    "stairs-detected":       "Stairs detected",
    "trips-week":            "Trips this week",
    "total-dist":            "Total distance",
    "alerts-today":          "Alerts today",
    "high-priority":         "High priority",
    "stairs-ahead":          "Stairs ahead",
    "danger":                "Danger",
    "obstacle":              "Obstacle on path",
    "caution":               "Caution",
    "door":                  "Door detected",
    "scans-week":            "Scans this week",
    "saved-later":           "Saved for later",
    "room-sign":             "Room sign",
    "notice-board":          "Notice board",
    "street-sign":           "Street sign",
    "bus-plate":             "Bus number plate",
    "play-again":            "Play again",
    "settings":              "Settings",
    "edit-profile":          "Edit profile · preferences",
    "voice-alerts":          "Voice & alerts",
    "voice-label":           "Voice alerts",
    "voice-sub":             "Speak hazards automatically",
    "speed":                 "Speech speed",
    "language":              "Language",
    "lang-sub":              "App and voice language",
    "detection":             "Detection",
    "auto-cam":              "Auto-start camera",
    "auto-sub":              "Begin scanning on app open",
    "sensitivity":           "Hazard sensitivity",
    "sens-sub":              "Distance threshold for alerts",
    "high":                  "High ›",
    "vibration":             "Vibration feedback",
    "vib-sub":               "Vibrate on close obstacles",
    "general":               "General",
    "transport-prefs":       "Transport preferences",
    "help-tutorial":         "Help & tutorial",
    "about-app":             "About app",
    "reset":                 "Reset / change name",
    "choose-lang":           "Choose language",
    "lang-hint":             "This changes the app's text and voice alerts.",
    "help-page":             "Help & tutorial",
    "h1-title":              "Live hazard detection",
    "h1-text":               "Point your phone forward. The camera card on Home shows objects and obstacles around you in real time, with distance shown for each one.",
    "h2-title":              "Reading text aloud",
    "h2-text":               'Tap "Read text" on the camera card to scan signs, room numbers and notices. The app reads them out loud automatically.',
    "h3-title":              "Voice alerts",
    "h3-text":               'Tap "Speak" anytime to hear the current alert again. The floating mic button also lets you ask the assistant anything.',
    "h4-title":              "Navigation & transport",
    "h4-text":               "Go to Navigate, choose or speak a destination, and follow turn-by-turn voice guidance. Nearby bus stops and stations are shown too.",
    "h5-title":              "Activity history",
    "h5-text":               "All your past routes, alerts and scanned text are saved under History, grouped by day. Filter by type using the tabs at the top.",
    "h6-title":              "Change language",
    "h6-text":               "Go to Settings → Language to switch between English, Hindi and Marathi. Both the app text and voice alerts will change.",
    "about-page":            "About us",
    "about-tagline":         "Navigate with confidence",
    "about-project-title":   "About the project",
    "about-project-text":    "This app is a final-year diploma project designed to assist visually impaired individuals with everyday navigation. Using the phone's camera, the app detects obstacles, recognizes text such as signs and notices, and provides real-time voice guidance to help users move safely and independently.",
    "features-title":        "Key features",
    "f1":                    "AI-based object & hazard detection",
    "f2":                    "Text-to-speech for signs & notices",
    "f3":                    "Voice alerts for nearby obstacles",
    "f4":                    "Smart navigation & route guidance",
    "f5":                    "Public transport assistance",
    "f6":                    "Multilingual: English, Hindi, Marathi",
    "dev-title":             "Developed by",
    "dev-name":              "Final Year Diploma Student",
    "dev-sub":               "Department of Computer Engineering",
    "version":               "Version 1.0.0",
    "nav-home":              "Home",
    "nav-navigate":          "Navigate",
    "nav-finder":            "Finder",
    "nav-sos":               "SOS",
    "nav-history":           "History",
    "nav-settings":          "Settings",
    "speak-alert":           "Step detected ahead. Zero point four meters ahead. Please proceed with caution.",
    "speak-scan":            "Scanning for text.",
    "speak-scan-currency":   "Scanning currency.",
    "speak-scan-color":      "Scanning color.",
    "speak-welcome":         "Welcome. You are all set.",
    "speak-skip":            "Welcome. You can set your name later in settings.",
    "speak-nav-end":         "Navigation ended.",
    "speak-voice-on":        "Voice guidance on",
    "speak-voice-off":       "Voice guidance off",
    "speak-lang-changed":    "Language set to English.",
    "lang-display":          "English",
    "sos-title":             "SOS",
    "sos-sub":               "Emergency alert",
    "emergency-sos":         "Emergency SOS",
    "sos-hint":              "Press the button to send an emergency alert with your current location to your saved contact.",
    "alert-sent":            "Alert sent",
    "location-shared":       "Location shared with your contact.",
    "show-coords":           "Show my exact coordinates",
    "sos-alert-sent-title":  "🚨 SOS Alert Sent!",
    "stay-calm":             "Stay calm. Your location has been shared.",
    "contact-placeholder":   "Emergency contact number",
    "save":                  "Save",
    "emergency-sos-row":     "Emergency SOS",
    "sos-row-sub":           "Set contact & trigger alert",
    "help-sos-title":        "Emergency SOS",
    "help-sos-text":         "Press SOS and your GPS location is sent via SMS to your saved contact immediately.",
    "feat-sos":              "Emergency SOS with GPS location",
    "hazard-watch":          "👁 Hazard watch",
    "describe-scene":        "Describe scene",
    "speak-scan-scene":      "Describing scene…",
    "scene-found-label":     "Scene",
    "read-again":            "Read again",
    "close":                 "Close",
    "scene-unavailable":     "Scene description unavailable",
    "scene-unavailable-sub": "Check the backend has the scene model installed"
  },

  hi: {
    "splash-title":          "आत्मविश्वास के साथ<br>नेविगेट करें",
    "splash-sub":            "स्मार्ट कैमरा, खतरे की चेतावनी<br>और आवाज़ सहायता — एक ऐप में",
    "get-started":           "शुरू करें",
    "have-account":          "मेरा पहले से अकाउंट है",
    "name-q":                "हम आपको क्या कहें?",
    "name-sub":              "नाम टाइप करें या आवाज़ से बोलें",
    "type":                  "<svg class='icon' viewBox='0 0 24 24' fill='none' stroke-width='2' stroke-linecap='round' stroke-linejoin='round'><rect x='2' y='6' width='20' height='12' rx='2'/><path d='M6 10h0M10 10h0M14 10h0M18 10h0M6 14h12'/></svg> टाइप करें",
    "speak":                 "<svg class='icon' viewBox='0 0 24 24' fill='none' stroke-width='2' stroke-linecap='round' stroke-linejoin='round'><path d='M12 2a3 3 0 0 0-3 3v6a3 3 0 0 0 6 0V5a3 3 0 0 0-3-3Z'/><path d='M19 10v1a7 7 0 0 1-14 0v-1M12 18v4M9 22h6'/></svg> बोलें",
    "tap-speak":             "माइक टैप करें और नाम बोलें",
    "continue":              "आगे बढ़ें",
    "skip":                  "अभी छोड़ें",
    "welcome-comma":         "नमस्ते,",
    "welcome-sub":           "सब तैयार है। चलते समय ऐप<br>आवाज़ और अलर्ट से मार्गदर्शन देगा।",
    "go-home":               "होम पर जाएं",
    "camera-active":         "कैमरा सक्रिय · AI तैयार",
    "detect":                "पहचानें",
    "read-text":             "टेक्स्ट पढ़ें",
    "currency":              "करेंसी",
    "color":                 "रंग",
    "speak-btn":             "बोलें",
    "live-alert-text":       "आगे सीढ़ी का पता चला",
    "live-alert-sub":        "0.4 मीटर · कैमरा कार्ड टैप करें",
    "no-hazards":            "कोई खतरा नहीं मिला",
    "area-clear":            "क्षेत्र साफ़ है",
    "unknown-distance":      "अज्ञात दूरी",
    "detected-suffix":       "का पता चला",
    "quick-access":          "त्वरित एक्सेस",
    "navigation":            "नेविगेशन",
    "nav-sub":               "स्मार्ट रास्ता और दिशाएं",
    "transport":             "परिवहन",
    "transport-sub":         "बस और ट्रेन सहायता",
    "help":                  "सहायता",
    "help-sub":              "गाइड और ट्यूटोरियल",
    "about":                 "हमारे बारे में",
    "about-sub":             "प्रोजेक्ट और टीम जानकारी",
    "finder":                "वस्तु खोजक",
    "finder-sub":            "बोलिए, हम ढूंढ देंगे",
    "finder-title":          "वस्तु खोजक",
    "finder-searching":      "खोजा जा रहा है",
    "finder-clear":          "हटाएं",
    "finder-common":         "या एक सामान्य वस्तु चुनें",
    "finder-note":           "वस्तु खोजक सामान्य रोज़मर्रा की वस्तुओं (फोन, बोतल, बैग, कुर्सी, कप, रिमोट, किताब, लैपटॉप आदि) को पहचानता है। चाबियों जैसी छोटी वस्तुएं हमेशा नहीं मिल सकतीं — उन्हें किसी पहचानी गई वस्तु के पास रखें या कैमरे को धीरे-धीरे घुमाएं।",
    "where-to":              "कहाँ जाना है?",
    "search-placeholder":    "गंतव्य खोजें या बोलें",
    "recent":                "हाल की खोजें",
    "visited-yesterday":     "420 मीटर · कल गए थे",
    "visited-3days":         "1.2 किमी · 3 दिन पहले",
    "saved-places":          "सहेजे गए स्थान",
    "home-place":            "घर",
    "via-main":              "2.4 किमी · मुख्य सड़क से",
    "nearby":                "आस-पास",
    "nearby-hospital":       "अस्पताल",
    "nearby-pharmacy":       "फार्मेसी",
    "nearby-police":         "पुलिस",
    "nearby-atm":            "एटीएम",
    "nearby-bus":            "बस स्टॉप",
    "nearby-food":           "भोजन",
    "next-turn":             "अगला मोड़",
    "turn-right":            "दाएं मुड़ें · 40 मीटर",
    "accessible-route":      "सुगम मार्ग · अभी अपडेट",
    "meters":                "मीटर",
    "minutes":               "मिनट",
    "turns":                 "मोड़",
    "voice-guidance":        "आवाज़ मार्गदर्शन चालू",
    "voice-guidance-off":    "आवाज़ मार्गदर्शन बंद",
    "activity-history":      "गतिविधि इतिहास",
    "all":                   "सभी",
    "routes":                "रास्ते",
    "alerts":                "अलर्ट",
    "text-scans":            "टेक्स्ट स्कैन",
    "today":                 "आज",
    "yesterday":             "कल",
    "trip-hospital":         "सिटी हॉस्पिटल की यात्रा",
    "stairs-detected":       "सीढ़ी का पता चला",
    "trips-week":            "इस सप्ताह यात्राएं",
    "total-dist":            "कुल दूरी",
    "alerts-today":          "आज के अलर्ट",
    "high-priority":         "उच्च प्राथमिकता",
    "stairs-ahead":          "आगे सीढ़ियां",
    "danger":                "खतरा",
    "obstacle":              "रास्ते में बाधा",
    "caution":               "सावधानी",
    "door":                  "दरवाज़ा पाया",
    "scans-week":            "इस सप्ताह स्कैन",
    "saved-later":           "बाद के लिए सहेजे",
    "room-sign":             "रूम साइन",
    "notice-board":          "नोटिस बोर्ड",
    "street-sign":           "सड़क साइन",
    "bus-plate":             "बस नंबर",
    "play-again":            "फिर सुनें",
    "settings":              "सेटिंग्स",
    "edit-profile":          "प्रोफ़ाइल संपादित करें",
    "voice-alerts":          "आवाज़ और अलर्ट",
    "voice-label":           "आवाज़ अलर्ट",
    "voice-sub":             "खतरों को स्वचालित बोलें",
    "speed":                 "बोलने की गति",
    "language":              "भाषा",
    "lang-sub":              "ऐप और आवाज़ भाषा",
    "detection":             "पहचान",
    "auto-cam":              "ऑटो कैमरा शुरू",
    "auto-sub":              "ऐप खुलने पर स्कैन शुरू",
    "sensitivity":           "खतरा संवेदनशीलता",
    "sens-sub":              "अलर्ट दूरी सीमा",
    "high":                  "उच्च ›",
    "vibration":             "वाइब्रेशन",
    "vib-sub":               "बाधाओं पर वाइब्रेट",
    "general":               "सामान्य",
    "transport-prefs":       "परिवहन प्राथमिकताएं",
    "help-tutorial":         "सहायता और ट्यूटोरियल",
    "about-app":             "ऐप के बारे में",
    "reset":                 "रीसेट / नाम बदलें",
    "choose-lang":           "भाषा चुनें",
    "lang-hint":             "इससे ऐप का टेक्स्ट और आवाज़ बदलेगी।",
    "help-page":             "सहायता और ट्यूटोरियल",
    "h1-title":              "लाइव खतरा पहचान",
    "h1-text":               "फोन आगे रखें। होम का कैमरा कार्ड आसपास की वस्तुओं को रियल टाइम में दिखाता है।",
    "h2-title":              "टेक्स्ट जोर से पढ़ना",
    "h2-text":               "साइन और नोटिस स्कैन करने के लिए 'टेक्स्ट पढ़ें' टैप करें। ऐप उन्हें खुद पढ़ता है।",
    "h3-title":              "आवाज़ अलर्ट",
    "h3-text":               "अलर्ट फिर सुनने के लिए 'बोलें' टैप करें। फ्लोटिंग माइक से भी पूछ सकते हैं।",
    "h4-title":              "नेविगेशन और परिवहन",
    "h4-text":               "नेविगेट पर जाएं, गंतव्य चुनें और मोड़-दर-मोड़ आवाज़ मार्गदर्शन पाएं।",
    "h5-title":              "गतिविधि इतिहास",
    "h5-text":               "सभी रास्ते, अलर्ट और स्कैन इतिहास में सहेजे जाते हैं।",
    "h6-title":              "भाषा बदलें",
    "h6-text":               "सेटिंग्स → भाषा पर जाकर अंग्रेज़ी, हिंदी या मराठी चुनें।",
    "about-page":            "हमारे बारे में",
    "about-tagline":         "आत्मविश्वास के साथ नेविगेट करें",
    "about-project-title":   "प्रोजेक्ट के बारे में",
    "about-project-text":    "यह एक अंतिम वर्ष डिप्लोमा प्रोजेक्ट है जो दृष्टिबाधित लोगों की मदद के लिए बनाया गया है। कैमरे से बाधाएं पहचानता है और आवाज़ में मार्गदर्शन देता है।",
    "features-title":        "मुख्य विशेषताएं",
    "f1":                    "एआई-आधारित वस्तु और खतरा पहचान",
    "f2":                    "साइन के लिए टेक्स्ट-टू-स्पीच",
    "f3":                    "नज़दीकी बाधाओं के लिए आवाज़ अलर्ट",
    "f4":                    "स्मार्ट नेविगेशन और मार्ग मार्गदर्शन",
    "f5":                    "सार्वजनिक परिवहन सहायता",
    "f6":                    "बहुभाषी: अंग्रेज़ी, हिंदी, मराठी",
    "dev-title":             "निर्माता",
    "dev-name":              "अंतिम वर्ष डिप्लोमा छात्र",
    "dev-sub":               "कंप्यूटर इंजीनियरिंग विभाग",
    "version":               "संस्करण 1.0.0",
    "nav-home":              "होम",
    "nav-navigate":          "नेविगेट",
    "nav-finder":            "खोजक",
    "nav-sos":               "SOS",
    "nav-history":           "इतिहास",
    "nav-settings":          "सेटिंग्स",
    "speak-alert":           "आगे सीढ़ी का पता चला। 0.4 मीटर आगे। कृपया सावधानी से चलें।",
    "speak-scan":            "टेक्स्ट स्कैन हो रहा है।",
    "speak-scan-currency":   "करेंसी स्कैन हो रही है।",
    "speak-scan-color":      "रंग स्कैन हो रहा है।",
    "speak-welcome":         "नमस्ते। सब तैयार है।",
    "speak-skip":            "नमस्ते। आप बाद में सेटिंग्स में नाम जोड़ सकते हैं।",
    "speak-nav-end":         "नेविगेशन समाप्त हुआ।",
    "speak-voice-on":        "आवाज़ मार्गदर्शन चालू",
    "speak-voice-off":       "आवाज़ मार्गदर्शन बंद",
    "speak-lang-changed":    "भाषा हिन्दी में बदल दी गई है।",
    "lang-display":          "हिन्दी",
    "sos-title":             "SOS",
    "sos-sub":               "आपातकालीन अलर्ट",
    "emergency-sos":         "आपातकालीन SOS",
    "sos-hint":              "अपने सहेजे गए संपर्क को अपने वर्तमान स्थान के साथ आपातकालीन अलर्ट भेजने के लिए बटन दबाएँ।",
    "alert-sent":            "अलर्ट भेजा गया",
    "location-shared":       "स्थान आपके संपर्क के साथ साझा किया गया।",
    "show-coords":           "मेरे सटीक निर्देशांक दिखाएँ",
    "sos-alert-sent-title":  "🚨 SOS अलर्ट भेजा गया!",
    "stay-calm":             "शांत रहें। आपका स्थान साझा कर दिया गया है।",
    "contact-placeholder":   "आपातकालीन संपर्क नंबर",
    "save":                  "सहेजें",
    "emergency-sos-row":     "आपातकालीन SOS",
    "sos-row-sub":           "संपर्क सेट करें और अलर्ट भेजें",
    "help-sos-title":        "आपातकालीन SOS",
    "help-sos-text":         "SOS दबाएँ और आपका GPS स्थान तुरंत SMS के माध्यम से आपके सहेजे गए संपर्क को भेजा जाता है।",
    "feat-sos":              "GPS स्थान के साथ आपातकालीन SOS",
    "hazard-watch":          "👁 खतरा निगरानी",
    "describe-scene":        "दृश्य वर्णन",
    "speak-scan-scene":      "दृश्य का वर्णन किया जा रहा है…",
    "scene-found-label":     "दृश्य",
    "read-again":            "फिर से पढ़ें",
    "close":                 "बंद करें",
    "scene-unavailable":     "दृश्य वर्णन उपलब्ध नहीं है",
    "scene-unavailable-sub": "जांचें कि बैकएंड में सीन मॉडल इंस्टॉल है"
  },

  mr: {
    "splash-title":          "आत्मविश्वासाने<br>मार्गक्रमण करा",
    "splash-sub":            "स्मार्ट कॅमेरा, धोक्याचे इशारे<br>आणि आवाज सहाय्य — एका अॅपमध्ये",
    "get-started":           "सुरू करा",
    "have-account":          "माझ्याकडे आधीच खाते आहे",
    "name-q":                "आम्ही तुम्हाला काय म्हणू?",
    "name-sub":              "नाव टाइप करा किंवा आवाजात सांगा",
    "type":                  "<svg class='icon' viewBox='0 0 24 24' fill='none' stroke-width='2' stroke-linecap='round' stroke-linejoin='round'><rect x='2' y='6' width='20' height='12' rx='2'/><path d='M6 10h0M10 10h0M14 10h0M18 10h0M6 14h12'/></svg> टाइप करा",
    "speak":                 "<svg class='icon' viewBox='0 0 24 24' fill='none' stroke-width='2' stroke-linecap='round' stroke-linejoin='round'><path d='M12 2a3 3 0 0 0-3 3v6a3 3 0 0 0 6 0V5a3 3 0 0 0-3-3Z'/><path d='M19 10v1a7 7 0 0 1-14 0v-1M12 18v4M9 22h6'/></svg> बोला",
    "tap-speak":             "मायक टॅप करा आणि नाव सांगा",
    "continue":              "पुढे जा",
    "skip":                  "आता नको",
    "welcome-comma":         "नमस्कार,",
    "welcome-sub":           "सर्व तयार आहे। चालताना अॅप<br>आवाज व अलर्टसह मार्गदर्शन करेल।",
    "go-home":               "होमवर जा",
    "camera-active":         "कॅमेरा सुरू · AI तयार",
    "detect":                "ओळखा",
    "read-text":             "मजकूर वाचा",
    "currency":              "चलन",
    "color":                 "रंग",
    "speak-btn":             "बोला",
    "live-alert-text":       "पुढे पायरी आढळली",
    "live-alert-sub":        "0.4 मीटर · कॅमेरा कार्ड टॅप करा",
    "no-hazards":            "कोणताही धोका आढळला नाही",
    "area-clear":            "परिसर मोकळा आहे",
    "unknown-distance":      "अज्ञात अंतर",
    "detected-suffix":       "आढळले",
    "quick-access":          "जलद प्रवेश",
    "navigation":            "नेव्हिगेशन",
    "nav-sub":               "स्मार्ट मार्ग आणि दिशा",
    "transport":             "वाहतूक",
    "transport-sub":         "बस आणि ट्रेन सहाय्य",
    "help":                  "मदत",
    "help-sub":              "मार्गदर्शक आणि ट्यूटोरियल",
    "about":                 "आमच्याबद्दल",
    "about-sub":             "प्रोजेक्ट आणि टीम माहिती",
    "finder":                "वस्तू शोधक",
    "finder-sub":            "सांगा, आम्ही शोधतो",
    "finder-title":          "वस्तू शोधक",
    "finder-searching":      "शोधत आहोत",
    "finder-clear":          "साफ करा",
    "finder-common":         "किंवा एक सामान्य वस्तू निवडा",
    "finder-note":           "वस्तू शोधक सामान्य दैनंदिन वस्तू (फोन, बाटली, बॅग, खुर्ची, कप, रिमोट, पुस्तक, लॅपटॉप इ.) ओळखतो. चाव्यांसारख्या लहान वस्तू नेहमी सापडतीलच असे नाही — त्या ओळखलेल्या वस्तूजवळ ठेवा किंवा कॅमेरा हळूहळू फिरवा.",
    "where-to":              "कुठे जायचे?",
    "search-placeholder":    "गंतव्य शोधा किंवा बोला",
    "recent":                "अलीकडील शोध",
    "visited-yesterday":     "420 मीटर · काल भेट",
    "visited-3days":         "1.2 किमी · 3 दिवसांपूर्वी",
    "saved-places":          "जतन केलेली ठिकाणे",
    "home-place":            "घर",
    "via-main":              "2.4 किमी · मुख्य रस्त्याने",
    "nearby":                "जवळपास",
    "nearby-hospital":       "रुग्णालय",
    "nearby-pharmacy":       "फार्मसी",
    "nearby-police":         "पोलीस",
    "nearby-atm":            "एटीएम",
    "nearby-bus":            "बस स्टॉप",
    "nearby-food":           "अन्न",
    "next-turn":             "पुढील वळण",
    "turn-right":            "उजवीकडे वळा · 40 मीटर",
    "accessible-route":      "सुलभ मार्ग · आत्ता अपडेट",
    "meters":                "मीटर",
    "minutes":               "मिनिटे",
    "turns":                 "वळणे",
    "voice-guidance":        "आवाज मार्गदर्शन सुरू",
    "voice-guidance-off":    "आवाज मार्गदर्शन बंद",
    "activity-history":      "क्रियाकलाप इतिहास",
    "all":                   "सर्व",
    "routes":                "मार्ग",
    "alerts":                "इशारे",
    "text-scans":            "मजकूर स्कॅन",
    "today":                 "आज",
    "yesterday":             "काल",
    "trip-hospital":         "सिटी हॉस्पिटलची सफर",
    "stairs-detected":       "पायऱ्या आढळल्या",
    "trips-week":            "या आठवड्यातील सफरी",
    "total-dist":            "एकूण अंतर",
    "alerts-today":          "आजचे इशारे",
    "high-priority":         "उच्च प्राधान्य",
    "stairs-ahead":          "पुढे पायऱ्या",
    "danger":                "धोका",
    "obstacle":              "मार्गात अडथळा",
    "caution":               "सावधगिरी",
    "door":                  "दरवाजा आढळला",
    "scans-week":            "या आठवड्यातील स्कॅन",
    "saved-later":           "नंतरसाठी जतन",
    "room-sign":             "रूम बोर्ड",
    "notice-board":          "सूचना फलक",
    "street-sign":           "रस्ता फलक",
    "bus-plate":             "बस नंबर",
    "play-again":            "पुन्हा ऐका",
    "settings":              "सेटिंग्ज",
    "edit-profile":          "प्रोफाइल संपादित करा",
    "voice-alerts":          "आवाज आणि इशारे",
    "voice-label":           "आवाज इशारे",
    "voice-sub":             "धोके आपोआप सांगा",
    "speed":                 "बोलण्याचा वेग",
    "language":              "भाषा",
    "lang-sub":              "अॅप आणि आवाजाची भाषा",
    "detection":             "ओळख",
    "auto-cam":              "ऑटो कॅमेरा सुरू",
    "auto-sub":              "अॅप उघडल्यावर स्कॅन सुरू",
    "sensitivity":           "धोका संवेदनशीलता",
    "sens-sub":              "इशाऱ्यांसाठी अंतर मर्यादा",
    "high":                  "उच्च ›",
    "vibration":             "व्हायब्रेशन",
    "vib-sub":               "अडथळ्यांवर व्हायब्रेट",
    "general":               "सामान्य",
    "transport-prefs":       "वाहतूक प्राधान्ये",
    "help-tutorial":         "मदत आणि ट्यूटोरियल",
    "about-app":             "अॅपबद्दल",
    "reset":                 "रीसेट / नाव बदला",
    "choose-lang":           "भाषा निवडा",
    "lang-hint":             "यामुळे अॅपचा मजकूर आणि आवाज इशारे बदलतील.",
    "help-page":             "मदत आणि ट्यूटोरियल",
    "h1-title":              "लाइव्ह धोका ओळख",
    "h1-text":               "फोन पुढे धरा. होमचा कॅमेरा कार्ड आजूबाजूच्या वस्तू रिअल टाइममध्ये दाखवतो.",
    "h2-title":              "मजकूर मोठ्याने वाचणे",
    "h2-text":               "फलक आणि सूचना स्कॅन करण्यासाठी 'मजकूर वाचा' टॅप करा. अॅप स्वतः वाचेल.",
    "h3-title":              "आवाज इशारे",
    "h3-text":               "इशारा पुन्हा ऐकण्यासाठी 'बोला' टॅप करा. फ्लोटिंग मायकने सुद्धा विचारता येते.",
    "h4-title":              "नेव्हिगेशन आणि वाहतूक",
    "h4-text":               "नेव्हिगेट वर जा, गंतव्य निवडा आणि वळणावळणाचे आवाज मार्गदर्शन फॉलो करा.",
    "h5-title":              "क्रियाकलाप इतिहास",
    "h5-text":               "सर्व मागील मार्ग, इशारे आणि स्कॅन इतिहासात जतन होतात.",
    "h6-title":              "भाषा बदला",
    "h6-text":               "सेटिंग्ज → भाषा वर जाऊन इंग्रजी, हिंदी किंवा मराठी निवडा.",
    "about-page":            "आमच्याबद्दल",
    "about-tagline":         "आत्मविश्वासाने मार्गक्रमण करा",
    "about-project-title":   "प्रोजेक्टबद्दल",
    "about-project-text":    "हे अंतिम वर्षाचे डिप्लोमा प्रोजेक्ट आहे. दृष्टिहीन व्यक्तींना नेव्हिगेशनमध्ये मदत करण्यासाठी कॅमेरा वापरून अडथळे ओळखतो आणि आवाजाने मार्गदर्शन देतो.",
    "features-title":        "मुख्य वैशिष्ट्ये",
    "f1":                    "एआय-आधारित वस्तू व धोका ओळख",
    "f2":                    "फलकांसाठी टेक्स्ट-टू-स्पीच",
    "f3":                    "जवळच्या अडथळ्यांसाठी आवाज इशारे",
    "f4":                    "स्मार्ट नेव्हिगेशन व मार्ग मार्गदर्शन",
    "f5":                    "सार्वजनिक वाहतूक सहाय्य",
    "f6":                    "बहुभाषिक: इंग्रजी, हिंदी, मराठी",
    "dev-title":             "विकसित केले",
    "dev-name":              "अंतिम वर्ष डिप्लोमा विद्यार्थी",
    "dev-sub":               "संगणक अभियांत्रिकी विभाग",
    "version":               "आवृत्ती 1.0.0",
    "nav-home":              "होम",
    "nav-navigate":          "नेव्हिगेट",
    "nav-finder":            "शोधक",
    "nav-sos":               "SOS",
    "nav-history":           "इतिहास",
    "nav-settings":          "सेटिंग्ज",
    "speak-alert":           "पुढे पायरी आढळली. 0.4 मीटर पुढे. कृपया काळजीपूर्वक चला.",
    "speak-scan":            "मजकूर स्कॅन होत आहे.",
    "speak-scan-currency":   "चलन स्कॅन होत आहे.",
    "speak-scan-color":      "रंग स्कॅन होत आहे.",
    "speak-welcome":         "नमस्कार. सर्व तयार आहे.",
    "speak-skip":            "नमस्कार. तुम्ही नंतर सेटिंग्जमध्ये नाव जोडू शकता.",
    "speak-nav-end":         "नेव्हिगेशन संपले.",
    "speak-voice-on":        "आवाज मार्गदर्शन सुरू",
    "speak-voice-off":       "आवाज मार्गदर्शन बंद",
    "speak-lang-changed":    "भाषा मराठीमध्ये बदलली आहे.",
    "lang-display":          "मराठी",
    "sos-title":             "SOS",
    "sos-sub":               "आपत्कालीन इशारा",
    "emergency-sos":         "आपत्कालीन SOS",
    "sos-hint":              "तुमच्या जतन केलेल्या संपर्काला तुमच्या सध्याच्या स्थानासह आपत्कालीन इशारा पाठवण्यासाठी बटण दाबा.",
    "alert-sent":            "इशारा पाठवला",
    "location-shared":       "स्थान तुमच्या संपर्काशी सामायिक केले.",
    "show-coords":           "माझे अचूक निर्देशांक दाखवा",
    "sos-alert-sent-title":  "🚨 SOS इशारा पाठवला!",
    "stay-calm":             "शांत राहा. तुमचे स्थान सामायिक केले गेले आहे.",
    "contact-placeholder":   "आपत्कालीन संपर्क क्रमांक",
    "save":                  "जतन करा",
    "emergency-sos-row":     "आपत्कालीन SOS",
    "sos-row-sub":           "संपर्क सेट करा आणि इशारा पाठवा",
    "help-sos-title":        "आपत्कालीन SOS",
    "help-sos-text":         "SOS दाबा आणि तुमचे GPS स्थान लगेच SMS द्वारे तुमच्या जतन केलेल्या संपर्काला पाठवले जाते.",
    "feat-sos":              "GPS स्थानासह आपत्कालीन SOS",
    "hazard-watch":          "👁 धोका निरीक्षण",
    "describe-scene":        "दृश्य वर्णन",
    "speak-scan-scene":      "दृश्याचे वर्णन केले जात आहे…",
    "scene-found-label":     "दृश्य",
    "read-again":            "पुन्हा वाचा",
    "close":                 "बंद करा",
    "scene-unavailable":     "दृश्य वर्णन उपलब्ध नाही",
    "scene-unavailable-sub": "बॅकएंडमध्ये सीन मॉडेल इंस्टॉल आहे का ते तपासा"
  }

};

/* =====================================================
   APP STATE
===================================================== */
let currentLang    = "en";
let userName       = "";
let voiceOn        = true;
let speechSpeed    = 1.0;
let speedLabel     = "Normal";

/* =====================================================
   TRANSLATION ENGINE
===================================================== */
function t(key) {
  const dict = LANGS[currentLang] || LANGS.en;
  return dict[key] !== undefined ? dict[key] : (LANGS.en[key] || key);
}

function applyTranslations() {
  /* Every element with id starting with "tx-" maps to a translation key */
  document.querySelectorAll("[id^='tx-']").forEach(function(el) {
    const key = el.id.replace("tx-", "");
    const val = t(key);
    if (val !== undefined) el.innerHTML = val;
  });
  /* Placeholder inputs */
  const ni = document.getElementById("name-input");
  if (ni) ni.placeholder = t("name-place") || "Enter your name";
  const sc = document.getElementById("sos-contact");
  if (sc) sc.placeholder = t("contact-placeholder");
  /* lang-right label in settings */
  const lr = document.getElementById("lang-right");
  if (lr) lr.textContent = t("lang-display");
}

/* =====================================================
   SPOKEN-FEEDBACK STRINGS (dynamic voice output)
   Separate from LANGS above, which only covers on-screen UI text.
   Every speak()/speakQueue() call that used to hardcode English text
   now pulls from here via V(key, params), so switching language changes
   what gets SAID, not just what's shown on screen. {token} placeholders
   are substituted from the params object; a language that doesn't need
   a given token can simply omit it from its string.
===================================================== */
const VOICE_STRINGS = {
  en: {
    voiceSearchUnsupported: "Voice search not supported.",
    sayDestination: "Say the destination name",
    couldNotHear: "Could not hear you. Please try again.",
    noTextFound: "No text found. Please point the camera at a sign or notice and try again.",
    noCurrency: "No currency detected. Hold the note or coin flat and try again.",
    noColor: "No color detected. Hold the camera closer to the surface and try again.",
    finderUnknown: "Sorry, I can't visually search for {item} yet. Try something like phone, bottle, bag, or chair.",
    finderLooking: "Looking for your {item}. Slowly move the camera around.",
    finderCleared: "Cleared. Tell me what to find next.",
    finderVoiceUnsupported: "Voice input isn't supported on this browser. Please pick an item below instead.",
    finderStillLooking: "Still looking for your {item}.",
    finderFoundHere: "Found your {item}. It's right in front of you.",
    finderPosLeft: "{item} on your left{extra}.",
    finderPosRight: "{item} on your right{extra}.",
    finderPosAhead: "{item} straight ahead{extra}.",
    extraClose: ", getting close",
    extraAlmost: ", almost there",
    placeSetting: "Setting your current location as {name}.",
    placeSaved: "{name} saved. Tap again anytime to navigate there.",
    placeCleared: "{name} cleared. Tap it again to set a new location.",
    placeUnavailable: "Sorry, I don't have saved coordinates for {name}. Please search for it again.",
    locationUnavailable: "Location services not available on this device.",
    locationWeak: "Your location signal is weak, accurate to about {m} meters. The route may not start from the right spot. This is common on laptops without GPS — try a phone for a precise fix.",
    locationError: "Could not get your location. Please check location permissions.",
    nearbyLooking: "Looking for {label} nearby.",
    nearbyFailed: "Could not search for {label} nearby. Please try again.",
    nearbyEnableLocation: "Please enable location access to search for {label} nearby.",
    nearbyLocationUnavailable: "Location services are not available on this device.",
    nearbyNone: "No {label} found within 2 kilometers.",
    nearbyFound: "{count} {label}{plural} found nearby. Closest is {name}{dist}. Tap a result to navigate there.",
    distMeters: " about {m} meters away",
    distKm: " about {km} kilometers away",
    sosCoords: "Your coordinates are {lat} latitude, {lng} longitude.",
    sosInvalidPhone: "Please enter a valid phone number.",
    sosContactSaved: "Emergency contact saved.",
    mapRecentered: "Map recentered on your location.",
    navStarting: "Starting navigation to {name}. {dist} meters. About {dur} minutes.",
    navNoRoute: "Could not find a walking route to that destination.",
    navServiceDown: "Navigation service is unavailable right now. Please check your internet connection.",
    navArrived: "You have arrived at {name}.",
    navTurnAhead: "In {dist} meters, {instruction}.",
    navTurnNow: "{instruction} now.",
    navOffRoute: "You seem to be off the route. Recalculating from your current position.",
    recentCleared: "Recent searches cleared.",
    searching: "Searching for {q}",
    searchFound: "Found {name}.",
    searchNotFound: "Could not find that location. Please try a different search.",
    speedSet: "Speed set to {label}.",
    speedSlow: "Slow",
    speedFast: "Fast",
    speedNormal: "Normal"
  },
  hi: {
    voiceSearchUnsupported: "आवाज़ खोज समर्थित नहीं है।",
    sayDestination: "गंतव्य का नाम बोलें",
    couldNotHear: "आपकी आवाज़ सुनाई नहीं दी। कृपया फिर से प्रयास करें।",
    noTextFound: "कोई टेक्स्ट नहीं मिला। कैमरे को किसी साइन या नोटिस की ओर करें और फिर से प्रयास करें।",
    noCurrency: "कोई करेंसी नहीं मिली। नोट या सिक्के को सीधा पकड़ें और फिर से प्रयास करें।",
    noColor: "कोई रंग नहीं मिला। कैमरे को सतह के करीब लाएँ और फिर से प्रयास करें।",
    finderUnknown: "माफ़ कीजिए, मैं अभी {item} को दृश्य रूप से नहीं खोज सकता। फोन, बोतल, बैग या कुर्सी जैसा कुछ आज़माएँ।",
    finderLooking: "आपका {item} ढूंढ रहा हूँ। कैमरे को धीरे-धीरे कमरे में घुमाएँ।",
    finderCleared: "साफ़ कर दिया। अब बताइए आगे क्या खोजना है।",
    finderVoiceUnsupported: "इस ब्राउज़र में आवाज़ इनपुट समर्थित नहीं है। कृपया नीचे से कोई वस्तु चुनें।",
    finderStillLooking: "अभी भी आपका {item} ढूंढ रहा हूँ।",
    finderFoundHere: "आपका {item} मिल गया। यह ठीक आपके सामने है।",
    finderPosLeft: "{item} आपके बाईं ओर है{extra}।",
    finderPosRight: "{item} आपके दाईं ओर है{extra}।",
    finderPosAhead: "{item} सीधे आगे है{extra}।",
    extraClose: ", करीब आ रहे हैं",
    extraAlmost: ", लगभग पहुँच गए",
    placeSetting: "आपकी वर्तमान स्थिति को {name} के रूप में सेट कर रहा हूँ।",
    placeSaved: "{name} सेव हो गया। वहाँ जाने के लिए कभी भी फिर से टैप करें।",
    placeCleared: "{name} हटा दिया गया। नई जगह सेट करने के लिए फिर से टैप करें।",
    placeUnavailable: "माफ़ कीजिए, मेरे पास {name} के लिए सेव किए गए निर्देशांक नहीं हैं। कृपया फिर से खोजें।",
    locationUnavailable: "इस डिवाइस पर लोकेशन सेवाएँ उपलब्ध नहीं हैं।",
    locationWeak: "आपका लोकेशन सिग्नल कमज़ोर है, लगभग {m} मीटर तक सटीक। रूट सही जगह से शुरू नहीं हो सकता। यह अक्सर बिना जीपीएस वाले लैपटॉप पर होता है — सटीक फिक्स के लिए फोन आज़माएँ।",
    locationError: "आपकी लोकेशन नहीं मिल पाई। कृपया लोकेशन अनुमति जांचें।",
    nearbyLooking: "आस-पास {label} ढूंढ रहा हूँ।",
    nearbyFailed: "आस-पास {label} नहीं खोज पाया। कृपया फिर से प्रयास करें।",
    nearbyEnableLocation: "आस-पास {label} खोजने के लिए कृपया लोकेशन एक्सेस चालू करें।",
    nearbyLocationUnavailable: "इस डिवाइस पर लोकेशन सेवाएँ उपलब्ध नहीं हैं।",
    nearbyNone: "2 किलोमीटर के भीतर कोई {label} नहीं मिला।",
    nearbyFound: "{count} {label} आस-पास मिले। सबसे नज़दीक {name}{dist} है। जाने के लिए किसी परिणाम पर टैप करें।",
    distMeters: " लगभग {m} मीटर दूर",
    distKm: " लगभग {km} किलोमीटर दूर",
    sosCoords: "आपके निर्देशांक हैं {lat} अक्षांश, {lng} देशांतर।",
    sosInvalidPhone: "कृपया एक मान्य फ़ोन नंबर दर्ज करें।",
    sosContactSaved: "आपातकालीन संपर्क सेव हो गया।",
    mapRecentered: "मानचित्र आपकी स्थिति पर फिर से केंद्रित किया गया।",
    navStarting: "{name} के लिए नेविगेशन शुरू हो रहा है। {dist} मीटर। लगभग {dur} मिनट।",
    navNoRoute: "उस गंतव्य के लिए पैदल रास्ता नहीं मिला।",
    navServiceDown: "नेविगेशन सेवा अभी उपलब्ध नहीं है। कृपया अपना इंटरनेट कनेक्शन जांचें।",
    navArrived: "आप {name} पहुँच गए हैं।",
    navTurnAhead: "{dist} मीटर में, {instruction}।",
    navTurnNow: "अभी {instruction}।",
    navOffRoute: "लगता है आप रास्ते से हट गए हैं। आपकी वर्तमान स्थिति से फिर से गणना की जा रही है।",
    recentCleared: "हाल की खोजें साफ़ कर दी गईं।",
    searching: "{q} खोज रहा हूँ",
    searchFound: "{name} मिल गया।",
    searchNotFound: "वह जगह नहीं मिली। कृपया कोई और खोज आज़माएँ।",
    speedSet: "गति {label} पर सेट की गई।",
    speedSlow: "धीमी",
    speedFast: "तेज़",
    speedNormal: "सामान्य"
  },
  mr: {
    voiceSearchUnsupported: "आवाज शोध समर्थित नाही.",
    sayDestination: "गंतव्याचे नाव सांगा",
    couldNotHear: "तुमचा आवाज ऐकू आला नाही. कृपया पुन्हा प्रयत्न करा.",
    noTextFound: "मजकूर सापडला नाही. कॅमेरा एखाद्या पाटी किंवा सूचनेकडे करा आणि पुन्हा प्रयत्न करा.",
    noCurrency: "चलन सापडले नाही. नोट किंवा नाणे सपाट धरा आणि पुन्हा प्रयत्न करा.",
    noColor: "रंग सापडला नाही. कॅमेरा पृष्ठभागाजवळ आणा आणि पुन्हा प्रयत्न करा.",
    finderUnknown: "माफ करा, मी सध्या {item} दृश्यरूपाने शोधू शकत नाही. फोन, बाटली, बॅग किंवा खुर्ची असे काहीतरी वापरून पहा.",
    finderLooking: "तुमचा {item} शोधत आहे. कॅमेरा हळूहळू खोलीत फिरवा.",
    finderCleared: "साफ केले. आता पुढे काय शोधायचे ते सांगा.",
    finderVoiceUnsupported: "या ब्राउझरमध्ये आवाज इनपुट समर्थित नाही. कृपया खालून एखादी वस्तू निवडा.",
    finderStillLooking: "अजूनही तुमचा {item} शोधत आहे.",
    finderFoundHere: "तुमचा {item} सापडला. तो अगदी तुमच्यासमोर आहे.",
    finderPosLeft: "{item} तुमच्या डावीकडे आहे{extra}.",
    finderPosRight: "{item} तुमच्या उजवीकडे आहे{extra}.",
    finderPosAhead: "{item} अगदी पुढे आहे{extra}.",
    extraClose: ", जवळ येत आहात",
    extraAlmost: ", जवळपास पोहोचलात",
    placeSetting: "तुमचे सध्याचे स्थान {name} म्हणून सेट करत आहे.",
    placeSaved: "{name} सेव्ह झाले. तिथे जाण्यासाठी कधीही पुन्हा टॅप करा.",
    placeCleared: "{name} काढून टाकले. नवीन स्थान सेट करण्यासाठी पुन्हा टॅप करा.",
    placeUnavailable: "माफ करा, माझ्याकडे {name} साठी जतन केलेले निर्देशांक नाहीत. कृपया पुन्हा शोधा.",
    locationUnavailable: "या डिव्हाइसवर स्थान सेवा उपलब्ध नाहीत.",
    locationWeak: "तुमचे स्थान सिग्नल कमकुवत आहे, सुमारे {m} मीटरपर्यंत अचूक. मार्ग योग्य जागेपासून सुरू होणार नाही. जीपीएस नसलेल्या लॅपटॉपवर हे सामान्य आहे — अचूक स्थानासाठी फोन वापरून पहा.",
    locationError: "तुमचे स्थान मिळाले नाही. कृपया स्थान परवानगी तपासा.",
    nearbyLooking: "जवळपास {label} शोधत आहे.",
    nearbyFailed: "जवळपास {label} शोधता आले नाही. कृपया पुन्हा प्रयत्न करा.",
    nearbyEnableLocation: "जवळपास {label} शोधण्यासाठी कृपया स्थान अ‍ॅक्सेस सुरू करा.",
    nearbyLocationUnavailable: "या डिव्हाइसवर स्थान सेवा उपलब्ध नाहीत.",
    nearbyNone: "2 किलोमीटरच्या आत कोणतेही {label} सापडले नाही.",
    nearbyFound: "जवळपास {count} {label} सापडले. सर्वात जवळचे {name}{dist} आहे. जाण्यासाठी एखाद्या निकालावर टॅप करा.",
    distMeters: " सुमारे {m} मीटर अंतरावर",
    distKm: " सुमारे {km} किलोमीटर अंतरावर",
    sosCoords: "तुमचे निर्देशांक आहेत {lat} अक्षांश, {lng} रेखांश.",
    sosInvalidPhone: "कृपया वैध फोन नंबर टाका.",
    sosContactSaved: "आपत्कालीन संपर्क सेव्ह झाला.",
    mapRecentered: "नकाशा तुमच्या स्थानावर पुन्हा केंद्रित केला.",
    navStarting: "{name} साठी नेव्हिगेशन सुरू होत आहे. {dist} मीटर. सुमारे {dur} मिनिटे.",
    navNoRoute: "त्या गंतव्यासाठी चालण्याचा मार्ग सापडला नाही.",
    navServiceDown: "नेव्हिगेशन सेवा सध्या उपलब्ध नाही. कृपया तुमचे इंटरनेट कनेक्शन तपासा.",
    navArrived: "तुम्ही {name} येथे पोहोचला आहात.",
    navTurnAhead: "{dist} मीटरमध्ये, {instruction}.",
    navTurnNow: "आता {instruction}.",
    navOffRoute: "तुम्ही मार्गापासून भरकटलेले दिसत आहात. तुमच्या सध्याच्या स्थानावरून पुन्हा गणना केली जात आहे.",
    recentCleared: "अलीकडील शोध साफ केले.",
    searching: "{q} शोधत आहे",
    searchFound: "{name} सापडले.",
    searchNotFound: "ते ठिकाण सापडले नाही. कृपया वेगळा शोध वापरून पहा.",
    speedSet: "वेग {label} वर सेट केला.",
    speedSlow: "मंद",
    speedFast: "जलद",
    speedNormal: "सामान्य"
  }
};

// V(key, params): looks up VOICE_STRINGS[currentLang][key] (falling back to
// English) and substitutes any {token} placeholders from params. Used for
// every dynamically-spoken sentence so it's said in whatever language is
// currently active, the same way t() drives on-screen text.
function V(key, params) {
  var dict = VOICE_STRINGS[currentLang] || VOICE_STRINGS.en;
  var str = dict[key] !== undefined ? dict[key] : (VOICE_STRINGS.en[key] || "");
  if (params) {
    Object.keys(params).forEach(function(k) {
      str = str.split("{" + k + "}").join(params[k] == null ? "" : params[k]);
    });
  }
  return str;
}

// Builds a localized "about N meters/kilometers away" fragment from a
// distance in meters, or "" if unknown — shared by the nearby-results and
// route-start announcements so the phrasing stays consistent everywhere.
function _voiceDistancePhrase(meters) {
  if (meters == null) return "";
  return meters >= 1000
    ? V("distKm", { km: (meters / 1000).toFixed(1) })
    : V("distMeters", { m: Math.round(meters) });
}

/* =====================================================
   SCREEN NAVIGATION
===================================================== */
const ONBOARDING = ["s-start", "s-name", "s-welcome"];

function go(id) {
  var wasInFinder = document.getElementById("s-finder") && document.getElementById("s-finder").classList.contains("active");
  var wasInRoute  = document.getElementById("s-route")  && document.getElementById("s-route").classList.contains("active");

  document.querySelectorAll(".screen").forEach(function(s) {
    s.classList.remove("active");
  });
  document.getElementById(id).classList.add("active");
  window.scrollTo(0, 0);

  const nav = document.getElementById("bottom-nav");
  if (ONBOARDING.includes(id)) {
    nav.classList.add("hidden");
  } else {
    nav.classList.remove("hidden");
    /* highlight correct bottom nav item */
    const key = (id === "s-route") ? "s-navigate" : id;
    document.querySelectorAll(".bnav-item").forEach(function(item) {
      item.classList.toggle("on", item.dataset.screen === key);
    });
  }

  // Hide the always-listening assistant button during onboarding, same rule
  // as the bottom nav — there's no app to "control" yet at that point.
  const fabWrap = document.getElementById("assistant-fab-wrap");
  if (fabWrap) fabWrap.classList.toggle("hidden", ONBOARDING.includes(id));

  // Object detection and scene description only make sense while the Home
  // screen (with its camera view) is actually visible — previously both
  // kept running/announcing in the background no matter which screen the
  // user had navigated to. Leaving Home now fully stops them; returning to
  // Home (by tap or voice command) resumes them automatically.
  if (id === "s-home") {
    startDetection();
    startSceneCaptionLoop();
  } else {
    stopDetection();
    stopSceneCaptionLoop();
  }

  // Pull fresh data from Firestore whenever these screens are opened
  if (id === "s-navigate") { renderRecentPlaces(); renderSavedPlaces(); loadNearbyTransport(); }
  if (id === "s-history")  refreshHistoryScreen();
  if (id === "s-finder") {
    enterFinder();
  } else if (wasInFinder) {
    // Leaving Finder — via its back button, the bottom nav, or a voice
    // command — always fully cleans up, not just when leaveFinder() itself
    // was called directly.
    stopFinderLoop();
    if (_finderRecognition) { try { _finderRecognition.stop(); } catch (e) {} }
    _detectionPaused = false;
    if (window.resumeAssistantMic) window.resumeAssistantMic();
  }

  // Leaving live turn-by-turn navigation — via the map's back arrow, the
  // bottom nav, or a voice command — should always stop the GPS watch,
  // same rule as Finder above. endRoute() also calls this, so this covers
  // every other way of leaving the screen too.
  if (id !== "s-route" && wasInRoute) {
    stopNavTracking();
  }
}

/* =====================================================
   NAME ENTRY
===================================================== */
function nameMode(mode) {
  document.getElementById("tab-type").classList.toggle("on",   mode === "type");
  document.getElementById("tab-speak").classList.toggle("on",  mode === "speak");
  document.getElementById("mode-type").classList.toggle("hidden",  mode !== "type");
  document.getElementById("mode-speak").classList.toggle("hidden", mode !== "speak");
}

function updateContinueBtn() {
  /* btn is always enabled — just here if you want future validation */
}

function confirmName() {
  var raw = document.getElementById("name-input").value.trim();
  if (!raw) { raw = "Friend"; }
  setUserName(raw);
  document.getElementById("welcome-name").textContent = userName;
  speak(t("speak-welcome") + " " + userName);
  go("s-welcome");
}

function skipName() {
  setUserName("Friend");
  speak(t("speak-skip"));
  go("s-home");
}

let currentUserId = null;
let currentSessionId = null;
let currentPlaceId = null;
let navigationStartTime = null;
let lastRouteDistanceM = 0;
let lastRouteDurationMin = 0;

async function setUserName(raw) {
  userName = raw.charAt(0).toUpperCase() + raw.slice(1).toLowerCase();

  // Save user to Firestore + start a session
  try {
    if (window.dbCreateUser) {
      currentUserId = await window.dbCreateUser(userName);
      console.log("User created in Firestore:", currentUserId);
    }
    if (window.dbStartSession) {
      currentSessionId = await window.dbStartSession(null);
      console.log("Session started in Firestore:", currentSessionId);
    }
  } catch (err) {
    console.error("Error saving user/session to Firestore:", err);
  }

  /* Update all name display spots */
  var homeName = document.getElementById("home-name");
  var homeAvatar = document.getElementById("home-avatar");
  var settingsName = document.getElementById("settings-name");
  var settingsAvatar = document.getElementById("settings-avatar");
  if (homeName) homeName.textContent = userName;
  if (homeAvatar) homeAvatar.textContent = userName.charAt(0);
  if (settingsName) settingsName.textContent = userName;
  if (settingsAvatar) settingsAvatar.textContent = userName.charAt(0);
  /* Greeting */
  var h = new Date().getHours();
  var greet = h < 12 ? "Good morning" : h < 17 ? "Good afternoon" : "Good evening";
  var el = document.getElementById("home-greeting");
  if (el) el.textContent = greet;
}

/* =====================================================
   VOICE INPUT (Web Speech API)
===================================================== */
function voiceListen() {
  var SR = window.SpeechRecognition || window.webkitSpeechRecognition;
  if (!SR) {
    document.getElementById("mic-label").textContent = "Voice input not supported. Please type your name.";
    return;
  }
  var rec = new SR();
  rec.lang = currentLang === "hi" ? "hi-IN" : currentLang === "mr" ? "mr-IN" : "en-IN";
  rec.interimResults = false;
  rec.maxAlternatives = 1;

  document.getElementById("mic-outer").classList.add("listening");
  document.getElementById("mic-label").textContent = t("tap-speak").replace("Tap mic and say your name", "Listening…");

  rec.start();
  rec.onresult = function(e) {
    var heard = e.results[0][0].transcript.trim().split(" ")[0];
    document.getElementById("name-input").value = heard;
    document.getElementById("mic-label").textContent = "Heard: " + heard;
    document.getElementById("mic-outer").classList.remove("listening");
  };
  rec.onerror = function() {
    document.getElementById("mic-label").textContent = "Could not hear. Please try again.";
    document.getElementById("mic-outer").classList.remove("listening");
  };
  rec.onend = function() {
    document.getElementById("mic-outer").classList.remove("listening");
  };
}

function voiceSearch() {
  var SR = window.SpeechRecognition || window.webkitSpeechRecognition;
  if (!SR) { speak(V("voiceSearchUnsupported")); return; }
  var rec = new SR();
  rec.lang = currentLang === "hi" ? "hi-IN" : currentLang === "mr" ? "mr-IN" : "en-IN";
  speak(V("sayDestination"));
  rec.start();
  rec.onresult = function(e) {
    var heard = e.results[0][0].transcript.trim();
    var input = document.getElementById("search-input");
    if (input) input.value = heard;
    var clear = document.getElementById("search-clear");
    if (clear) clear.style.display = heard.length > 0 ? "block" : "none";
    handleSearch();
  };
  rec.onerror = function() {
    speak(V("couldNotHear"));
  };
}

/* =====================================================
   TEXT-TO-SPEECH
===================================================== */

// Local browser voices (via speechSynthesis) frequently do NOT include a
// Hindi or Marathi voice at all — Windows doesn't ship one by default, so
// even setting utterance.lang correctly falls back to the default English
// voice with nothing to actually speak the Devanagari text. That was the
// real reason Hindi/Marathi announcements kept sounding like English.
//
// Primary fix: ask the backend's /tts endpoint (Microsoft Edge's online
// neural voices via edge-tts) to synthesize real audio and play that back.
// Local speechSynthesis is kept only as an offline fallback if that fails
// (no internet, or edge-tts isn't installed on the backend) — in which
// case a matching local voice is still selected if one happens to exist.
var _ttsVoices = [];
var _warnedMissingVoiceFor = {};
var _ttsAudioEl = new Audio();
var ttsBusy = false;
// Bumped every time speech is (re)started so that a slow/late-arriving
// response from an earlier speak() call can detect it's been superseded
// and skip playing — this is what previously caused two voices to be
// heard at once (an old request finishing just as a new one started).
var _ttsGen = 0;

_ttsAudioEl.addEventListener('ended', function() { ttsBusy = false; _tryFlushPendingScene(); });
_ttsAudioEl.addEventListener('error',  function() { ttsBusy = false; _tryFlushPendingScene(); });

// Once we've picked a voice for a given language, we stick with that exact
// same voice object for the rest of the session. Without this cache,
// _pickVoiceFor's search order could occasionally point at a different
// installed voice (e.g. after the OS/browser fires onvoiceschanged again),
// which is what caused the assistant's voice to sound different sometimes.
var _pickedVoiceCache = {};

// Some OSes/browsers ship more than one voice for a language (often one
// male, one female). Voice objects don't expose gender directly, so we
// look for common naming hints to consistently prefer a female voice —
// keeps the whole app sounding like the same person throughout.
var _FEMALE_VOICE_HINTS = ["female", "swara", "aarohi", "neerja", "heera", "zira", "susan", "samantha", "priya", "veena"];
var _MALE_VOICE_HINTS = ["male", "hemant", "madhur", "ravi", "david", "mark", "prabhat"];

function _rankVoiceForFemalePreference(v) {
  var name = (v.name || "").toLowerCase();
  if (_FEMALE_VOICE_HINTS.some(function(h) { return name.indexOf(h) !== -1; })) return 2;
  if (_MALE_VOICE_HINTS.some(function(h) { return name.indexOf(h) !== -1; })) return 0;
  return 1; // unknown — neither hint matched
}

function _refreshTtsVoices() {
  if (window.speechSynthesis) {
    _ttsVoices = window.speechSynthesis.getVoices() || [];
  }
}
if (window.speechSynthesis) {
  _refreshTtsVoices();
  window.speechSynthesis.onvoiceschanged = _refreshTtsVoices;
}

// langTag e.g. "hi-IN" / "mr-IN" / "en-IN" -> best matching installed voice, or null.
// Deterministic: once a voice is chosen for a langTag it's cached and always
// reused, so switching languages back and forth (or a slow voice-list load)
// can never make this pick a different voice later in the same session.
function _pickVoiceFor(langTag) {
  if (_pickedVoiceCache[langTag] !== undefined) return _pickedVoiceCache[langTag];

  if (!_ttsVoices.length) _refreshTtsVoices();
  var base = langTag.split("-")[0].toLowerCase();

  var exactMatches = _ttsVoices.filter(function(v) { return v.lang && v.lang.toLowerCase() === langTag.toLowerCase(); });
  var candidates = exactMatches.length ? exactMatches :
    _ttsVoices.filter(function(v) { return v.lang && v.lang.toLowerCase().indexOf(base) === 0; });

  var chosen = null;
  if (candidates.length) {
    // Prefer a female-sounding voice when more than one option exists;
    // ties broken by original order for determinism.
    chosen = candidates.slice().sort(function(a, b) {
      return _rankVoiceForFemalePreference(b) - _rankVoiceForFemalePreference(a);
    })[0];
  }

  if (!chosen && base !== "en" && !_warnedMissingVoiceFor[base]) {
    _warnedMissingVoiceFor[base] = true;
    console.warn(
      "[TTS] No local voice installed for '" + langTag + "' either — " +
      "relying entirely on the server /tts endpoint for this language. " +
      "If that also fails (no internet, or edge-tts not installed on the " +
      "backend), this language will not be audible."
    );
  }

  // Only cache once the voice list has actually loaded — an empty list on
  // the very first call (before onvoiceschanged fires) shouldn't get
  // permanently cached as "no voice available".
  if (_ttsVoices.length) _pickedVoiceCache[langTag] = chosen;
  return chosen;
}

function _langTag() {
  return currentLang === "hi" ? "hi-IN" : currentLang === "mr" ? "mr-IN" : "en-IN";
}

// Offline/last-resort fallback only.
function _speakLocally(text, gen) {
  if (!window.speechSynthesis) return;
  if (gen !== undefined && gen !== _ttsGen) return; // a newer speak() call has since taken over
  var u = new SpeechSynthesisUtterance(text);
  var langTag = _langTag();
  u.lang = langTag;
  var voice = _pickVoiceFor(langTag);
  if (voice) u.voice = voice;
  u.rate = speechSpeed;
  u.onend = function() { _tryFlushPendingScene(); };
  u.onerror = function() { _tryFlushPendingScene(); };
  window.speechSynthesis.speak(u);
}

// Primary path: fetch real synthesized speech from the backend and play it.
function _speakViaServer(text, langCode, gen) {
  ttsBusy = true;
  fetch(apiUrl('/tts'), {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ text: text, lang: langCode })
  })
  .then(function(res) {
    if (!res.ok) throw new Error('/tts returned ' + res.status);
    return res.blob();
  })
  .then(function(blob) {
    if (gen !== undefined && gen !== _ttsGen) return; // superseded — don't play a stale response on top of newer speech
    var url = URL.createObjectURL(blob);
    _ttsAudioEl.src = url;
    _ttsAudioEl.onended = function() { ttsBusy = false; URL.revokeObjectURL(url); };
    _ttsAudioEl.onerror = function() { ttsBusy = false; URL.revokeObjectURL(url); };
    return _ttsAudioEl.play();
  })
  .catch(function(err) {
    console.warn('[TTS] Server speech unavailable, falling back to local voice:', err);
    ttsBusy = false;
    if (gen === undefined || gen === _ttsGen) _speakLocally(text, gen);
  });
}

function speak(text, langCode) {
  if (!text) return;
  _ttsGen++; // invalidate any earlier in-flight speak() so it can't play late and overlap this one
  if (window.speechSynthesis) window.speechSynthesis.cancel();
  _ttsAudioEl.pause();
  ttsBusy = false;
  _speakViaServer(text, langCode || currentLang, _ttsGen);
}

// speakQueue: same as speak(), but does NOT stop whatever's currently
// playing first. Call sites already check `ttsBusy` (see startDetection)
// before calling this, so hazard announcements naturally wait their turn
// instead of interrupting each other.
function speakQueue(text) {
  if (!text) return;
  // If something is already speaking via Edge TTS, wait — don't start a
  // second generation (that was swapping voices mid-sentence).
  if (ttsBusy) {
    var waitGen = _ttsGen;
    var tries = 0;
    var timer = setInterval(function() {
      tries++;
      if (!ttsBusy || tries > 40) {
        clearInterval(timer);
        if (waitGen !== _ttsGen && tries <= 40) return; // superseded by speak()
        _ttsGen++;
        _speakViaServer(text, currentLang, _ttsGen);
      }
    }, 150);
    return;
  }
  _ttsGen++;
  _speakViaServer(text, currentLang, _ttsGen);
}

/* =====================================================
   CAMERA MODES
===================================================== */
var _ocrWorker = null;
var _ocrLastText = "";
var _ocrLastLang = "";

function camMode(mode) {
  document.getElementById("cam-detect").classList.toggle("on", mode === "detect");
  document.getElementById("cam-text").classList.toggle("on",   mode === "text");
  document.getElementById("cam-currency").classList.toggle("on", mode === "currency");
  document.getElementById("cam-color").classList.toggle("on", mode === "color");
  var pill = document.getElementById("cam-pill");

  if (mode === "detect") {
    pill.textContent = "LIVE VIEW";
    dismissOcr();
    dismissCurrency();
    dismissColor();
    _detectionPaused = false;   // resume live "X detected" announcements
    // Detect mode now covers both live object detection AND scene
    // description together: object detection is already running
    // continuously via startDetection()'s 700ms poll, and entering (or
    // re-entering) Detect mode also (re)starts the slower scene-caption
    // loop and fires an immediate description of what's in front of the
    // camera right now, shown in the same live view (scene-caption-bar
    // above, hazard cards in live-alert-list below).
    startSceneCaptionLoop();
    runScene();
  } else if (mode === "text") {
    dismissCurrency();
    dismissColor();
    stopSceneCaptionLoop();
    _detectionPaused = true;    // stop live announcements while we scan for text
    window.speechSynthesis.cancel(); // stop anything mid-sentence right now
    pill.textContent = "SCANNING TEXT";
    speak(t("speak-scan") || "Scanning for text");
    // Extra time for phone autofocus before we capture.
    setTimeout(runOcr, 1100);
  } else if (mode === "currency") {
    dismissOcr();
    dismissColor();
    stopSceneCaptionLoop();
    _detectionPaused = true;    // stop live announcements while we scan the note
    window.speechSynthesis.cancel();
    pill.textContent = "SCANNING CURRENCY";
    speak(t("speak-scan-currency") || "Scanning currency");
    setTimeout(runCurrency, 400);
  } else if (mode === "color") {
    dismissOcr();
    dismissCurrency();
    stopSceneCaptionLoop();
    _detectionPaused = true;    // stop live announcements while we scan the swatch
    window.speechSynthesis.cancel();
    pill.textContent = "SCANNING COLOR";
    speak(t("speak-scan-color") || "Scanning color");
    setTimeout(runColor, 400);
  }
}

/* ---- OCR: try Flask backend first, fall back to Tesseract.js ---- */
async function runOcr() {
  showOcrSpinner();

  try {
    var camVideo = document.getElementById("cam-video");
    var data = await postOcrFrame(
      "/read-text?target_lang=" + encodeURIComponent(currentLang),
      camVideo
    );
    if (data) {
      handleOcrResult(data);
      return;
    }
    console.error("Flask /read-text: camera frame not ready yet");
  } catch (e) {
    console.error("Could not reach Flask /read-text — is the backend running on this origin?", e);
  }

  handleOcrResult({ text: "" });
}

function showOcrSpinner() {
  var overlay = document.getElementById("ocr-overlay");
  var spinner = document.getElementById("ocr-spinner");
  var resultBox = document.getElementById("ocr-result-box");
  var noText = document.getElementById("ocr-no-text");
  overlay.style.cssText = "display:flex;flex-direction:column;align-items:center;justify-content:flex-end;gap:10px;padding:20px 16px 16px;position:absolute;left:0;right:0;bottom:0;background:linear-gradient(to top, #0a0c10ee, #0a0c1000);";
  spinner.style.display = "flex";
  resultBox.style.display = "none";
  noText.style.display = "none";
}

function handleOcrResult(data) {
  var overlay = document.getElementById("ocr-overlay");
  var spinner = document.getElementById("ocr-spinner");
  var resultBox = document.getElementById("ocr-result-box");
  var noText = document.getElementById("ocr-no-text");
  var pill = document.getElementById("cam-pill");

  spinner.style.display = "none";

  // Accept either a string (legacy) or the full API payload.
  var text = "";
  var source = "";
  var speakLang = currentLang;
  if (typeof data === "string") {
    text = data.trim();
  } else if (data && typeof data === "object") {
    text = (data.original_text || data.text || "").trim();
    source = data.source || "";
    speakLang = data.speak_lang || data.detected_lang || currentLang;
  }

  if (text && text.length > 0) {
    _ocrLastText = text;
    _ocrLastLang = speakLang;
    document.getElementById("ocr-result-text").textContent = text;
    document.getElementById("ocr-result-text").style.whiteSpace = "pre-wrap";
    document.getElementById("ocr-result-text").style.textAlign = "left";
    resultBox.style.display = "block";
    noText.style.display = "none";
    pill.textContent = (source === "google-vision" || source === "gemini") ? "TEXT (AI)" : "TEXT FOUND";
    // Speak in the language of the page (Hindi / Marathi / English).
    speak(text, speakLang);

    if (window.dbLogDetectedObject) {
      window.dbLogDetectedObject("text: " + text, null, true)
        .catch(function(e) { console.error("Firestore text log error:", e); });
    }
  } else {
    resultBox.style.display = "none";
    noText.style.display = "block";
    pill.textContent = "NO TEXT";
    speak(V("noTextFound"));
  }
}

function speakOcrResult() {
  if (_ocrLastText) speak(_ocrLastText, _ocrLastLang || currentLang);
}

function dismissOcr() {
  var overlay = document.getElementById("ocr-overlay");
  overlay.style.display = "none";
  _ocrLastText = "";
  _ocrLastLang = "";
  var pill = document.getElementById("cam-pill");
  if (pill) pill.textContent = "LIVE VIEW";
  document.getElementById("cam-detect").classList.add("on");
  document.getElementById("cam-text").classList.remove("on");
  _detectionPaused = false;   // resume live "X detected" announcements
}

/* ---- Currency recognition: Flask /recognize-currency ---- */
var _currencyLastMessage = "";

async function runCurrency() {
  showCurrencySpinner();

  try {
    var camVideo = document.getElementById("cam-video");
    var data = await postFrameTo("/recognize-currency", camVideo, null, 0.92, 960);
    if (data) {
      handleCurrencyResult(data);
      return;
    }
    console.error("Flask /recognize-currency: camera frame not ready yet");
    handleCurrencyResult({ status: "not_found" });
  } catch (e) {
    console.error("Could not reach Flask /recognize-currency — is the backend running on this origin?", e);
    handleCurrencyResult({ status: "not_found" });
  }
}

function showCurrencySpinner() {
  var overlay   = document.getElementById("currency-overlay");
  var spinner   = document.getElementById("currency-spinner");
  var resultBox = document.getElementById("currency-result-box");
  var noResult  = document.getElementById("currency-no-result");
  overlay.style.cssText = "display:flex;flex-direction:column;align-items:center;justify-content:flex-end;gap:10px;padding:20px 16px 16px;position:absolute;left:0;right:0;bottom:0;background:linear-gradient(to top, #0a0c10ee, #0a0c1000);";
  spinner.style.display   = "flex";
  resultBox.style.display = "none";
  noResult.style.display  = "none";
}

function handleCurrencyResult(data) {
  var spinner   = document.getElementById("currency-spinner");
  var resultBox = document.getElementById("currency-result-box");
  var noResult  = document.getElementById("currency-no-result");
  var pill      = document.getElementById("cam-pill");

  spinner.style.display = "none";

  if (data && data.status === "found") {
    var items = (data.items && data.items.length) ? data.items : [{
      value: data.value, type: data.type, confidence: data.confidence, source: data.source
    }];
    var lines = items.map(function(it) {
      return "₹" + it.value + " " + (it.type === "coin" ? "coin" : "note");
    });
    var amountText = lines.join(" + ");
    var sources = items.map(function(it) { return it.source; }).filter(Boolean);
    var usedColor = sources.indexOf("color-fallback") >= 0;
    var sub = items.length > 1
      ? (items.length + " items · total ₹" + (data.total != null ? data.total : ""))
      : ((data.confidence != null ? Math.round(data.confidence * 100) + "% confidence" : "") +
         (usedColor ? " · color match" : ""));

    document.getElementById("currency-result-label").textContent =
      items.length > 1 ? "Currency detected" : (items[0].type === "coin" ? "Coin detected" : "Note detected");
    document.getElementById("currency-result-text").textContent = amountText;
    document.getElementById("currency-result-sub").textContent  = sub;
    resultBox.style.display = "block";
    noResult.style.display  = "none";
    pill.textContent = items.length > 1 ? "MULTI FOUND" : (items[0].type === "coin" ? "COIN FOUND" : "NOTE FOUND");

    _currencyLastMessage = data.message || (amountText + " detected");
    speak(_currencyLastMessage);

    if (window.dbLogDetectedObject) {
      window.dbLogDetectedObject("currency: " + amountText, null, true)
        .catch(function(e) { console.error("Firestore currency log error:", e); });
    }
  } else {
    resultBox.style.display = "none";
    noResult.style.display  = "block";
    pill.textContent = "NO CURRENCY";
    speak(V("noCurrency"));
  }
}

function speakCurrencyResult() {
  if (_currencyLastMessage) speak(_currencyLastMessage);
}

function dismissCurrency() {
  var overlay = document.getElementById("currency-overlay");
  overlay.style.display = "none";
  _currencyLastMessage = "";
  var pill = document.getElementById("cam-pill");
  if (pill) pill.textContent = "LIVE VIEW";
  document.getElementById("cam-detect").classList.add("on");
  document.getElementById("cam-currency").classList.remove("on");
  _detectionPaused = false;   // resume live "X detected" announcements
}

/* ---- Color recognition: Flask /recognize-color ---- */
var _colorLastMessage = "";

async function runColor() {
  showColorSpinner();

  try {
    var camVideo = document.getElementById("cam-video");
    var data = await postFrameTo(
      "/recognize-color?target_lang=" + encodeURIComponent(currentLang),
      camVideo,
      null,
      0.85,
      800
    );
    if (data) {
      handleColorResult(data);
      return;
    }
    console.error("Flask /recognize-color: camera frame not ready yet");
    handleColorResult({ status: "not_found" });
  } catch (e) {
    console.error("Could not reach Flask /recognize-color — is the backend running on this origin?", e);
    handleColorResult({ status: "not_found" });
  }
}

function showColorSpinner() {
  var overlay   = document.getElementById("color-overlay");
  var spinner   = document.getElementById("color-spinner");
  var resultBox = document.getElementById("color-result-box");
  var noResult  = document.getElementById("color-no-result");
  overlay.style.cssText = "display:flex;flex-direction:column;align-items:center;justify-content:flex-end;gap:10px;padding:20px 16px 16px;position:absolute;left:0;right:0;bottom:0;background:linear-gradient(to top, #0a0c10ee, #0a0c1000);";
  spinner.style.display   = "flex";
  resultBox.style.display = "none";
  noResult.style.display  = "none";
}

function handleColorResult(data) {
  var spinner   = document.getElementById("color-spinner");
  var resultBox = document.getElementById("color-result-box");
  var noResult  = document.getElementById("color-no-result");
  var pill      = document.getElementById("cam-pill");

  spinner.style.display = "none";

  if (data && data.status === "found") {
    // AI caption is the final user-facing color result.
    var colorText = data.display_text || data.ai_analysis || data.message ||
      ((data.tone_translated ? data.tone_translated + " " : "") + (data.color_translated || data.color || ""));

    document.getElementById("color-result-text").textContent = colorText;
    var swatch = document.getElementById("color-result-swatch");
    if (swatch) swatch.style.background = data.hex || "#ccc";

    var subParts = [];
    if (data.source === "ai") subParts.push("AI color analysis");
    if (data.roi_source === "person-torso") subParts.push("From clothing area");
    document.getElementById("color-result-sub").textContent = subParts.join(" · ");

    resultBox.style.display = "block";
    noResult.style.display  = "none";
    pill.textContent = "AI COLOR";

    _colorLastMessage = data.message || colorText;
    speak(_colorLastMessage);

    if (window.dbLogDetectedObject) {
      window.dbLogDetectedObject("color: " + colorText, null, true)
        .catch(function(e) { console.error("Firestore color log error:", e); });
    }
  } else {
    resultBox.style.display = "none";
    noResult.style.display  = "block";
    pill.textContent = "NO COLOR";
    speak(V("noColor"));
  }
}

function speakColorResult() {
  if (_colorLastMessage) speak(_colorLastMessage);
}

function dismissColor() {
  var overlay = document.getElementById("color-overlay");
  overlay.style.display = "none";
  _colorLastMessage = "";
  var pill = document.getElementById("cam-pill");
  if (pill) pill.textContent = "LIVE VIEW";
  document.getElementById("cam-detect").classList.add("on");
  document.getElementById("cam-color").classList.remove("on");
  _detectionPaused = false;   // resume live "X detected" announcements
}

/* ---- Scene description: Flask /describe-scene (BLIP captioning) ----
   Runs alongside — not instead of — live object detection. Object
   detection stays fast (YOLO, polled every 700ms in startDetection());
   BLIP captioning is much heavier, so it's only called once immediately
   on entering Detect mode and then on a slow recurring cadence
   (SCENE_CAPTION_INTERVAL_MS) while Detect mode stays active, rather than
   on every detection poll. Both results are shown together in the same
   live camera view: the caption in scene-caption-bar at the top, hazard
   cards in live-alert-list below. */
var _sceneLastMessage   = "";
var _sceneLoopTimer     = null;
var _sceneFetchInFlight = false;
var SCENE_CAPTION_INTERVAL_MS = 6000; // lighter BLIP path; slightly slower cadence
                                       // so captions finish before the next poll piles up
                                       // (watch _sceneFetchInFlight if you push this lower)

// Scene speech now fires directly off each new caption arriving in
// handleSceneResult() (see _pendingSceneSpeech below), not off a count of
// hazard announcements — see the comment there for why that changed.

// Holds at most one not-yet-spoken scene caption, queued to speak right
// after the hazard announcement currently in progress finishes. A single
// slot, not a list — a newer caption always replaces an older unspoken
// one, same "use the freshest info" philosophy as the rest of this file.
var _pendingSceneSpeech = null;

// Called anywhere speech just finished (ttsBusy/speechSynthesis.speaking
// both went false). If a scene caption was waiting for its turn, speak it
// now — unless it's gone stale in the meantime, in which case drop it
// silently (the next trigger will bring a current one anyway).
function _tryFlushPendingScene() {
  if (!_pendingSceneSpeech) return;
  if (ttsBusy || (window.speechSynthesis && window.speechSynthesis.speaking)) return;
  var pending = _pendingSceneSpeech;
  _pendingSceneSpeech = null;
  // Previously dropped as "stale" if TTS had been busy for more than 6s.
  // In practice hazard speech (people/cars/etc constantly changing) can
  // easily stay busy longer than that, so the pending scene caption kept
  // getting thrown away right before it ever got a turn — the caption
  // text still updated on screen every 9s, but it was never actually
  // spoken. A scene description isn't as time-critical as a hazard
  // warning, so there's no need to discard it just because TTS was busy;
  // the single-slot queue already guarantees only the freshest caption is
  // ever waiting, so speak it whenever TTS frees up.
  speakQueue(pending.text);
}

function startSceneCaptionLoop() {
  if (_sceneLoopTimer) return; // already running
  _sceneLoopTimer = setInterval(function() {
    if (_detectionPaused) return; // paused while text/currency scan is active
    _tryFlushPendingScene(); // safety net: catch a pending caption even if the
                              // previous audio's ended/error event was missed
    runScene();
  }, SCENE_CAPTION_INTERVAL_MS);
}

function stopSceneCaptionLoop() {
  if (_sceneLoopTimer) {
    clearInterval(_sceneLoopTimer);
    _sceneLoopTimer = null;
  }
}

async function runScene() {
  if (_sceneFetchInFlight) return; // don't pile up requests on a slow connection
  _sceneFetchInFlight = true;
  showSceneLoading();

  try {
    var camVideo = document.getElementById("cam-video");
    var captureTs = Date.now();
    var data = await postFrameTo(
      "/describe-scene?target_lang=" + encodeURIComponent(currentLang),
      camVideo,
      null,
      0.7, 480
    );
    _sceneFetchInFlight = false;
    if (data) {
      handleSceneResult(data, captureTs);
      return;
    }
    console.error("Flask /describe-scene: camera frame not ready yet");
  } catch (e) {
    _sceneFetchInFlight = false;
    console.error("Could not reach Flask /describe-scene — is the backend running on this origin?", e);
  }
}

function showSceneLoading() {
  var bar  = document.getElementById("scene-caption-bar");
  var text = document.getElementById("scene-result-text");
  if (!bar || !text) return;
  bar.style.display = "block";
  // Only show the "Describing scene…" placeholder the first time (before
  // any caption exists) — on later refreshes, keep the last caption
  // visible instead of blanking it out every 9s.
  if (!_sceneLastMessage) {
    text.textContent = t("speak-scan-scene") || "Describing scene…";
  }
}

function handleSceneResult(data, captureTs) {
  var bar  = document.getElementById("scene-caption-bar");
  if (!bar) return;

  if (data && !data.error && data.description) {
    document.getElementById("scene-result-text").textContent = data.description;
    bar.style.display = "block";

    // Only queue it to speak if it's actually new — otherwise every 9s
    // refresh with an unchanged caption would re-queue (and re-speak) the
    // same sentence.
    var isNewCaption = data.description !== _sceneLastMessage;
    _sceneLastMessage = data.description;

    if (isNewCaption) {
      // Speak on the scene loop's own cadence (SCENE_CAPTION_INTERVAL_MS),
      // not gated on hazard-announcement counting. That old approach
      // (_hazardAnnounceCount reaching SCENE_ANNOUNCE_EVERY) relied on
      // hazard announcements re-firing regularly; once hazard speech was
      // changed to only re-announce when the detected set actually
      // changes, a steady/unchanging scene meant that counter almost
      // never advanced — so scene captions stopped being spoken at all.
      _pendingSceneSpeech = { text: data.description, captureTs: captureTs };
      _tryFlushPendingScene(); // speak now if nothing else is talking
    }

    if (window.dbLogDetectedObject) {
      window.dbLogDetectedObject("scene: " + data.description, null, true)
        .catch(function(e) { console.error("Firestore scene log error:", e); });
    }
  } else {
    // Camera view is blank/covered/frozen (status "no_camera_view"), or a
    // real error came back. Clear both the shown caption and anything
    // still queued to speak, so a stale caption never gets announced
    // once the view is no longer valid.
    _sceneLastMessage = "";
    _pendingSceneSpeech = null;
    document.getElementById("scene-result-text").textContent =
      t("scene-unavailable") || "Scene description unavailable";
    bar.style.display = "block";
  }
}

function speakSceneResult() {
  if (_sceneLastMessage) speak(_sceneLastMessage);
}

function dismissScene() {
  var bar = document.getElementById("scene-caption-bar");
  if (bar) bar.style.display = "none";
  stopSceneCaptionLoop();
  _sceneLastMessage = "";
}

function speakAlert() {
  speak(t("speak-alert"));
}

// Unlock voice on first click
document.addEventListener('click', function() {
  window.voiceUnlocked = true;
}, { once: true });


/* =====================================================
   OBJECT FINDER
   Voice command -> in-browser COCO-SSD detection (TensorFlow.js) ->
   spoken + visual left/right/closer guidance.

   Runs entirely client-side against a canvas snapshot of the same
   /video_feed MJPEG stream already used on Home, so it needs no new
   Flask route. This keeps guidance latency low (no server round trip
   per frame) at the cost of a one-time model download in-browser.
===================================================== */

// Everyday items COCO-SSD can actually recognise, mapped from the
// words a person is likely to say. Several spoken words can point at
// the same COCO class (e.g. "bag"/"backpack"/"rucksack"), and a couple
// of COCO classes are offered under more than one alias.
// NOTE: COCO-SSD's 80 classes do NOT include "keys", "wallet", or
// "glasses" — there's no reliable way to visually detect those with
// this model, so they're intentionally left unmapped below rather than
// silently pointing at the wrong class.
const FINDER_ALIASES = {
  "phone":        ["cell phone"],
  "mobile":       ["cell phone"],
  "cellphone":    ["cell phone"],
  "cell phone":   ["cell phone"],
  "bottle":       ["bottle"],
  "water bottle": ["bottle"],
  "bag":          ["backpack", "handbag", "suitcase"],
  "backpack":     ["backpack"],
  "handbag":      ["handbag"],
  "purse":        ["handbag"],
  "suitcase":     ["suitcase"],
  "chair":        ["chair"],
  "cup":          ["cup"],
  "mug":          ["cup"],
  "glass":        ["wine glass", "cup"],
  "remote":       ["remote"],
  "remote control": ["remote"],
  "book":         ["book"],
  "laptop":       ["laptop"],
  "computer":     ["laptop"],
  "keyboard":     ["keyboard"],
  "mouse":        ["mouse"],
  "umbrella":     ["umbrella"],
  "clock":        ["clock"],
  "vase":         ["vase"],
  "scissors":     ["scissors"],
  "toothbrush":   ["toothbrush"],
  "spoon":        ["spoon"],
  "fork":         ["fork"],
  "knife":        ["knife"],
  "bowl":         ["bowl"],
  "sofa":         ["couch"],
  "couch":        ["couch"],
  "bed":          ["bed"],
  "tv":           ["tv"],
  "television":   ["tv"],
  "microwave":    ["microwave"],
  "oven":         ["oven"],
  "sink":         ["sink"],
  "fridge":       ["refrigerator"],
  "refrigerator": ["refrigerator"]
};

var _finderModel        = null;
var _finderModelLoading  = false;
var _finderRecognition   = null;
var _finderListening     = false;
var _finderTargetClasses = null;   // array of COCO-SSD class names currently being searched for
var _finderTargetLabel   = "";     // what we show/speak back to the user
var _finderLoopTimer     = null;
var _finderCanvas        = null;
var _finderLastSpoken    = "";
var _finderLastSpokenAt  = 0;
var _finderFoundStreak   = 0;

function _finderLoadScript(src) {
  return new Promise(function(resolve, reject) {
    var existing = document.querySelector('script[src="' + src + '"]');
    if (existing) { existing._loaded ? resolve() : existing.addEventListener('load', resolve); return; }
    var s = document.createElement('script');
    s.src = src;
    s.onload = function() { s._loaded = true; resolve(); };
    s.onerror = reject;
    document.head.appendChild(s);
  });
}

async function ensureFinderModel() {
  if (_finderModel) return _finderModel;
  if (_finderModelLoading) {
    // Another call already kicked off loading — wait for it.
    while (_finderModelLoading) await new Promise(function(r) { setTimeout(r, 150); });
    return _finderModel;
  }
  _finderModelLoading = true;
  setFinderStatus("Getting ready…", "Loading the object recognition model (only happens once)");
  try {
    await _finderLoadScript("https://cdn.jsdelivr.net/npm/@tensorflow/tfjs@4.17.0/dist/tf.min.js");
    await _finderLoadScript("https://cdn.jsdelivr.net/npm/@tensorflow-models/coco-ssd@2.2.3/dist/coco-ssd.min.js");
    _finderModel = await cocoSsd.load({ base: "lite_mobilenet_v2" });
    setFinderStatus("Ready", "Tap the mic and tell me what to find");
  } catch (err) {
    console.error("Object Finder model failed to load:", err);
    setFinderStatus("Couldn't load object recognition", "Check your internet connection and try again");
  } finally {
    _finderModelLoading = false;
  }
  return _finderModel;
}

function setFinderStatus(text, sub, found) {
  var t1 = document.getElementById("finder-status-text");
  var t2 = document.getElementById("finder-status-sub");
  var wrap = document.getElementById("finder-arrow-wrap");
  if (t1) t1.textContent = text;
  if (t2) t2.textContent = sub || "";
  if (wrap) wrap.classList.toggle("found", !!found);
}

function setFinderArrow(direction) {
  // direction: "up" (centered/ahead), "left", "right", "found"
  var icon = document.getElementById("finder-arrow-icon");
  if (!icon) return;
  var paths = {
    up:    '<path d="M12 19V5M5 12l7-7 7 7"/>',
    left:  '<path d="M19 12H5M12 19l-7-7 7-7"/>',
    right: '<path d="M5 12h14M12 5l7 7-7 7"/>',
    found: '<path d="M20 6 9 17l-5-5"/>'
  };
  icon.innerHTML = paths[direction] || paths.up;
}

function parseFinderQuery(rawText) {
  var text = (rawText || "").toLowerCase().trim();
  // Strip common filler phrases people naturally say.
  text = text.replace(/^(find|locate|look for|where is|where's|search for|help me find)\s+(my|the|a|an)?\s*/i, "").trim();
  text = text.replace(/[.?!]$/g, "").trim();

  if (!text) return null;

  // Exact/substring match against known aliases (longest alias first so
  // "water bottle" matches before the bare "bottle").
  var keys = Object.keys(FINDER_ALIASES).sort(function(a, b) { return b.length - a.length; });
  for (var i = 0; i < keys.length; i++) {
    if (text === keys[i] || text.indexOf(keys[i]) !== -1) {
      return { classes: FINDER_ALIASES[keys[i]], label: keys[i], raw: text };
    }
  }
  return { classes: null, label: text, raw: text };
}

function setFinderTarget(parsed) {
  var pill = document.getElementById("finder-target-pill");
  var nameEl = document.getElementById("finder-target-name");
  if (!parsed) return;

  _finderTargetLabel = parsed.label;
  _finderFoundStreak = 0;

  if (!parsed.classes) {
    _finderTargetClasses = null;
    pill.style.display = "none";
    setFinderStatus("Can't visually search for \"" + parsed.raw + "\" yet",
      "Object Finder currently recognises common items like phone, bottle, bag, chair, cup, remote, book, and laptop.");
    speak(V("finderUnknown", { item: parsed.raw }));
    return;
  }

  _finderTargetClasses = parsed.classes;
  nameEl.textContent = parsed.label.charAt(0).toUpperCase() + parsed.label.slice(1);
  pill.style.display = "flex";
  setFinderStatus("Scanning for " + parsed.label + "…", "Slowly pan the camera around the room");
  setFinderArrow("up");
  speak(V("finderLooking", { item: parsed.label }));

  ensureFinderModel().then(function() { startFinderLoop(); });
}

function setFinderTargetFromChip(word) {
  setFinderTarget(parseFinderQuery(word));
}

function handleFinderSearch() {
  var input = document.getElementById("finder-search-input");
  var val = (input.value || "").trim();
  if (!val) return;
  setFinderTarget(parseFinderQuery(val));
  input.value = "";
  document.getElementById("finder-search-clear").style.display = "none";
}

function clearFinderSearchInput() {
  var input = document.getElementById("finder-search-input");
  input.value = "";
  document.getElementById("finder-search-clear").style.display = "none";
  input.focus();
}

function clearFinderTarget() {
  _finderTargetClasses = null;
  _finderTargetLabel = "";
  document.getElementById("finder-target-pill").style.display = "none";
  setFinderStatus("Tell me what to find", "Tap the mic and say an object, e.g. \"find my bottle\"");
  setFinderArrow("up");
  stopFinderLoop();
  speak(V("finderCleared"));
}

function toggleFinderListening() {
  var Recognition = window.SpeechRecognition || window.webkitSpeechRecognition;
  if (!Recognition) {
    setFinderStatus("Voice input not supported", "Your browser doesn't support speech recognition — use a quick-pick item below instead");
    speak(V("finderVoiceUnsupported"));
    return;
  }

  if (_finderListening) {
    _finderRecognition && _finderRecognition.stop();
    return;
  }

  ensureFinderModel(); // kick off model load in parallel with listening

  _finderRecognition = new Recognition();
  _finderRecognition.lang = currentLang === "hi" ? "hi-IN" : currentLang === "mr" ? "mr-IN" : "en-IN";
  _finderRecognition.interimResults = false;
  _finderRecognition.maxAlternatives = 1;

  var btn = document.getElementById("finder-mic-btn");
  var lbl = document.getElementById("finder-mic-label");

  _finderRecognition.onstart = function() {
    _finderListening = true;
    btn.classList.add("listening");
    lbl.textContent = "Listening… say the object's name";
  };
  _finderRecognition.onresult = function(e) {
    var said = e.results[0][0].transcript;
    lbl.textContent = "Heard: \"" + said + "\"";
    setFinderTarget(parseFinderQuery(said));
  };
  _finderRecognition.onerror = function(e) {
    console.error("Finder speech recognition error:", e.error);
    if (e.error === "no-speech") {
      lbl.textContent = "Didn't catch that — tap and try again";
    } else if (e.error === "not-allowed" || e.error === "service-not-allowed") {
      lbl.textContent = "Microphone access denied";
    } else {
      lbl.textContent = "Tap and speak the object's name";
    }
  };
  _finderRecognition.onend = function() {
    _finderListening = false;
    btn.classList.remove("listening");
    if (lbl.textContent.indexOf("Listening") !== -1) {
      lbl.textContent = "Tap and speak the object's name";
    }
  };

  try {
    _finderRecognition.start();
  } catch (err) {
    console.error("Could not start finder speech recognition:", err);
  }
}

function _finderPosition(centerX, frameWidth) {
  if (centerX < frameWidth / 3) return "left";
  if (centerX > (2 * frameWidth) / 3) return "right";
  return "center";
}

function _finderSpeakThrottled(text) {
  var now = Date.now();
  if (text === _finderLastSpoken && now - _finderLastSpokenAt < 3500) return;
  _finderLastSpoken = text;
  _finderLastSpokenAt = now;
  speakQueue(text);
}

async function _finderTick() {
  if (!_finderModel || !_finderTargetClasses) return;

  var img = document.getElementById("finder-video");
  if (!img || !img.videoWidth) return;

  if (!_finderCanvas) _finderCanvas = document.createElement("canvas");
  _finderCanvas.width  = img.videoWidth;
  _finderCanvas.height = img.videoHeight;
  var ctx = _finderCanvas.getContext("2d");
  try {
    ctx.drawImage(img, 0, 0, _finderCanvas.width, _finderCanvas.height);
  } catch (e) {
    return; // frame not ready this tick
  }

  var predictions;
  try {
    predictions = await _finderModel.detect(_finderCanvas);
  } catch (e) {
    console.error("Object Finder detection error:", e);
    return;
  }

  var matches = predictions.filter(function(p) {
    return _finderTargetClasses.indexOf(p.class) !== -1 && p.score >= 0.5;
  });

  var pill = document.getElementById("finder-pill");

  if (matches.length === 0) {
    _finderFoundStreak = 0;
    if (pill) pill.textContent = "SCANNING";
    setFinderStatus("Still looking for your " + _finderTargetLabel, "Slowly pan the camera left and right");
    setFinderArrow("up");
    return;
  }

  // Use the largest (closest) match.
  matches.sort(function(a, b) { return (b.bbox[2] * b.bbox[3]) - (a.bbox[2] * a.bbox[3]); });
  var best = matches[0];
  var x = best.bbox[0], y = best.bbox[1], w = best.bbox[2], h = best.bbox[3];
  var centerX = x + w / 2;
  var position = _finderPosition(centerX, _finderCanvas.width);
  var sizeRatio = (w * h) / (_finderCanvas.width * _finderCanvas.height);

  if (pill) pill.textContent = "FOUND";

  if (sizeRatio > 0.12 && position === "center") {
    // Close enough and centered — consider it "reached" after a short streak
    // so a single lucky frame doesn't trigger a premature "found it".
    _finderFoundStreak++;
    if (_finderFoundStreak >= 2) {
      setFinderStatus("Found it! Right in front of you", "Your " + _finderTargetLabel + " should be within reach");
      setFinderArrow("found");
      _finderSpeakThrottled(V("finderFoundHere", { item: _finderTargetLabel }));
      return;
    }
  } else {
    _finderFoundStreak = 0;
  }

  if (position === "left") {
    setFinderStatus("Your " + _finderTargetLabel + " is to your left", sizeRatio > 0.05 ? "Getting close" : "Turn left and move closer");
    setFinderArrow("left");
    _finderSpeakThrottled(V("finderPosLeft", { item: _finderTargetLabel, extra: sizeRatio > 0.05 ? V("extraClose") : "" }));
  } else if (position === "right") {
    setFinderStatus("Your " + _finderTargetLabel + " is to your right", sizeRatio > 0.05 ? "Getting close" : "Turn right and move closer");
    setFinderArrow("right");
    _finderSpeakThrottled(V("finderPosRight", { item: _finderTargetLabel, extra: sizeRatio > 0.05 ? V("extraClose") : "" }));
  } else {
    setFinderStatus("Your " + _finderTargetLabel + " is straight ahead", sizeRatio > 0.05 ? "Almost there — keep going" : "Walk forward slowly");
    setFinderArrow("up");
    _finderSpeakThrottled(V("finderPosAhead", { item: _finderTargetLabel, extra: sizeRatio > 0.05 ? V("extraAlmost") : "" }));
  }
}

function startFinderLoop() {
  stopFinderLoop();
  _finderLoopTimer = setInterval(_finderTick, 600);
}

function stopFinderLoop() {
  if (_finderLoopTimer) { clearInterval(_finderLoopTimer); _finderLoopTimer = null; }
  _finderFoundStreak = 0;
  _finderLastSpoken = "";
}

function enterFinder() {
  _detectionPaused = true; // don't let Home's hazard announcements talk over Finder
  window.speechSynthesis && window.speechSynthesis.cancel();
  if (window.suspendAssistantMic) window.suspendAssistantMic(); // Finder's own mic needs sole use of the microphone
  ensureCameraStream();
  ensureFinderModel();
}

function leaveFinder() {
  go("s-home"); // go() now handles all Finder cleanup (loop, recognition, _detectionPaused, assistant mic) centrally
}


/* =====================================================
   NAVIGATION / ROUTE
===================================================== */
/* =====================================================
   SAVED PLACES (Home / Polytechnic College quick-access)
   These used to call a mock startRoute(name, meters, minutes, turns)
   with hardcoded fake numbers — Home was literally startRoute('Home',0,0,0),
   so it never asked for GPS and never hit /route. That's why the map
   showed the wrong (or no) source/destination for saved places.

   Now: the first tap captures the user's current GPS fix and saves it
   as that place (persisted in localStorage, since it's just a per-device
   quick-access shortcut, not account data). Every tap after that runs a
   real startGPSNavigation() route using those saved coordinates, exactly
   like a normal search result would.
===================================================== */
var SAVED_PLACES_KEY = "drishti_saved_places";

function _loadSavedPlaces() {
  try { return JSON.parse(localStorage.getItem(SAVED_PLACES_KEY) || "{}"); }
  catch (e) { return {}; }
}
function _writeSavedPlaces(obj) {
  try { localStorage.setItem(SAVED_PLACES_KEY, JSON.stringify(obj)); } catch (e) {}
}

function renderSavedPlaces() {
  var saved = _loadSavedPlaces();
  ["home", "college"].forEach(function(id) {
    var sub = document.getElementById("saved-" + id + "-sub");
    if (!sub) return;
    var p = saved[id];
    sub.textContent = p ? p.address : "Tap to set your location";
  });
}

function openSavedPlace(id, defaultName) {
  var saved = _loadSavedPlaces();
  var p = saved[id];

  if (p) {
    startGPSNavigation(defaultName, p.lat, p.lng);
    return;
  }

  // Not set yet on this device — capture the current GPS fix as this place.
  speak(V("placeSetting", { name: defaultName }));
  getUserLocation(function(lat, lng) {
    if (lat == null) return; // getUserLocation already spoke the error

    var fallbackAddr = lat.toFixed(5) + ", " + lng.toFixed(5);
    saved[id] = { lat: lat, lng: lng, address: fallbackAddr };
    _writeSavedPlaces(saved);
    renderSavedPlaces();
    speak(V("placeSaved", { name: defaultName }));

    // Upgrade the coordinate label to a readable address in the background —
    // navigation itself never depends on this, only the subtitle text does.
    fetch(apiUrl("/reverse-geocode?lat=" + lat + "&lng=" + lng))
      .then(function(res) { return res.json(); })
      .then(function(data) {
        if (data && data.short_address) {
          var cur = _loadSavedPlaces();
          if (cur[id]) {
            cur[id].address = data.short_address;
            _writeSavedPlaces(cur);
            renderSavedPlaces();
          }
        }
      })
      .catch(function() { /* keep the coordinate fallback label */ });
  });
}

function resetSavedPlace(id, label) {
  var saved = _loadSavedPlaces();
  delete saved[id];
  _writeSavedPlaces(saved);
  renderSavedPlaces();
  speak(V("placeCleared", { name: label || (currentLang === "hi" ? "स्थान" : currentLang === "mr" ? "स्थान" : "Saved place") }));
}

// Fallback for older recent-trip entries that were saved before we started
// storing lat/lng (or where the linked place doc failed to load) — tells the
// user honestly instead of faking a route with 0,0,0 coordinates.
function unavailableRoute(name) {
  speak(V("placeUnavailable", { name: name }));
}
// Below this accuracy (meters), we warn instead of silently routing from a
// fix that could be kilometers off — this is the #1 cause of routes that
// look like they start from the wrong place, especially on laptops/desktops
// with no GPS chip, which fall back to WiFi/IP-based positioning.
var LOCATION_ACCURACY_WARN_M = 500;
var _lowAccuracyWarned = false;

function getUserLocation(callback) {
  if (!navigator.geolocation) {
    speak(V("locationUnavailable"));
    callback(null, null);
    return;
  }
  navigator.geolocation.getCurrentPosition(
    function(pos) {
      var acc = pos.coords.accuracy;
      console.log("Location fix accuracy:", Math.round(acc), "m");
      if (acc > LOCATION_ACCURACY_WARN_M && !_lowAccuracyWarned) {
        _lowAccuracyWarned = true;
        speak(V("locationWeak", { m: Math.round(acc) }));
      }
      callback(pos.coords.latitude, pos.coords.longitude, acc);
    },
    function(err) {
      speak(V("locationError"));
      callback(null, null, null);
    },
    { enableHighAccuracy: true }
  );
}

/* =====================================================
   NEARBY TRANSPORT CHIPS (Navigate screen)
   Real distances via our backend's /nearby proxy (Overpass), instead of
   the hardcoded "Bus stop · 180 m" / "Station · 900 m" placeholders.
===================================================== */
var _nearbyTransportLoaded = false;
function loadNearbyTransport() {
  if (_nearbyTransportLoaded) return; // once per app session is enough
  if (!navigator.geolocation) return;
  navigator.geolocation.getCurrentPosition(
    function(pos) {
      _nearbyTransportLoaded = true;
      if (!lastKnownCoords) lastKnownCoords = { lat: pos.coords.latitude, lng: pos.coords.longitude }; // gives search/autocomplete + the Nearby grid an immediate bias
    },
    function() { /* permission denied/unavailable */ },
    { enableHighAccuracy: false, timeout: 8000 }
  );
}

/* =====================================================
   NEARBY CATEGORY GRID (Navigate screen)
   Hospital / Pharmacy / Police / ATM / Bus Stop / Food tiles.
   Real results via our backend's /nearby proxy (Overpass).
===================================================== */
function openNearbyCategory(query, label) {
  var card  = document.getElementById("nearby-result-card");
  var title = document.getElementById("nearby-result-title");
  var body  = document.getElementById("nearby-result-body");
  if (!card || !title || !body) return;

  card.style.display = "block";
  title.textContent  = label.toUpperCase() + " — SEARCHING…";
  body.innerHTML = '<div class="nearby-empty-box">Looking nearby…</div>';
  card.scrollIntoView({ behavior: "smooth", block: "nearest" });
  speak(V("nearbyLooking", { label: label }));

  function withCoords(lat, lng) {
    if (!lastKnownCoords) lastKnownCoords = { lat: lat, lng: lng };
    fetch(apiUrl("/nearby?lat=" + lat + "&lng=" + lng + "&query=" + query + "&radius=2000"))
      .then(function(res) { return res.json(); })
      .then(function(data) { renderNearbyResults(label, data.places || []); })
      .catch(function(err) {
        console.error("nearby (" + query + ") fetch error:", err);
        title.textContent = label.toUpperCase() + " — SEARCH FAILED";
        body.innerHTML = '<div class="nearby-empty-box">Could not reach the nearby-search service. Please try again.</div>';
        speak(V("nearbyFailed", { label: label }));
      });
  }

  if (lastKnownCoords) {
    withCoords(lastKnownCoords.lat, lastKnownCoords.lng);
  } else if (navigator.geolocation) {
    navigator.geolocation.getCurrentPosition(
      function(pos) { withCoords(pos.coords.latitude, pos.coords.longitude); },
      function() {
        title.textContent = label.toUpperCase() + " — LOCATION UNAVAILABLE";
        body.innerHTML = '<div class="nearby-empty-box">Enable location access to search nearby.</div>';
        speak(V("nearbyEnableLocation", { label: label }));
      },
      { enableHighAccuracy: false, timeout: 8000 }
    );
  } else {
    title.textContent = label.toUpperCase() + " — LOCATION UNAVAILABLE";
    body.innerHTML = '<div class="nearby-empty-box">Location services not available on this device.</div>';
    speak(V("nearbyLocationUnavailable"));
  }
}

function renderNearbyResults(label, places) {
  var title = document.getElementById("nearby-result-title");
  var body  = document.getElementById("nearby-result-body");
  if (!title || !body) return;

  if (!places.length) {
    title.textContent = label.toUpperCase() + " — NONE FOUND NEARBY";
    body.innerHTML = '<div class="nearby-empty-box">No ' + label + ' found within 2 km.</div>';
    speak(V("nearbyNone", { label: label }));
    return;
  }

  title.textContent = label.toUpperCase() + " NEARBY";
  var shown = places.slice(0, 5);
  var closest = shown[0];
  var closestDistTxt = _voiceDistancePhrase(closest.distance_m);
  speak(V("nearbyFound", {
    count: shown.length,
    label: label,
    plural: shown.length === 1 ? "" : (currentLang === "en" ? "s" : ""),
    name: closest.name || label,
    dist: closestDistTxt
  }));

  var html = '<div class="dest-list" style="padding:0;">';
  shown.forEach(function(p) {
    var d = p.distance_m;
    var distTxt = d == null ? "" : (d >= 1000 ? (d / 1000).toFixed(1) + " km" : Math.round(d) + " m");
    var loc  = p.geometry && p.geometry.location;
    var lat  = loc ? loc.lat : 0, lng = loc ? loc.lng : 0;
    var name = p.name || label;
    var safeName = String(name).replace(/'/g, "\\'");
    var sub = [distTxt, p.vicinity].filter(Boolean).join(" · ");
    html += '<div class="dest-item" onclick="startGPSNavigation(\'' + safeName + '\',' + lat + ',' + lng + ')">'
      + '<div class="dest-icon recent"><svg class="icon" viewBox="0 0 24 24" fill="none" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M12 21s7-7.4 7-12a7 7 0 1 0-14 0c0 4.6 7 12 7 12Z"/><circle cx="12" cy="9" r="2.5"/></svg></div>'
      + '<div><div class="dest-name">' + name + '</div><div class="dest-sub">' + sub + '</div></div>'
      + '<span class="dest-arrow">›</span></div>';
  });
  html += '</div>';
  body.innerHTML = html;
}

function closeNearbyResult() {
  var card = document.getElementById("nearby-result-card");
  if (card) card.style.display = "none";
}

/* =====================================================
   SOS EMERGENCY
   Contact is stored in Firestore (dbSaveSosContact /
   dbGetSosContact), not localStorage, so it persists the same
   way the rest of the app's data does. If offline, the event is
   queued locally (sos-queue.js, IndexedDB) and synced once back
   online — the SMS itself still goes out immediately either way,
   since that's handled by the phone's OS, not our backend.
===================================================== */
var _sosLat = null, _sosLng = null;

function revealSOSCoords() {
  if (_sosLat === null) return;
  var coordEl = document.getElementById("sos-coords");
  var linkEl  = document.getElementById("sos-maps-link");
  var full    = document.getElementById("sos-coords-full");
  if (coordEl) coordEl.textContent = _sosLat.toFixed(5) + ", " + _sosLng.toFixed(5);
  if (linkEl) {
    linkEl.href = "https://maps.google.com/?q=" + _sosLat + "," + _sosLng;
    linkEl.style.display = "block";
  }
  if (full) full.style.display = "block";
  var btn = document.querySelector(".sos-reveal-btn");
  if (btn) btn.style.display = "none";
  speak(V("sosCoords", { lat: _sosLat.toFixed(5), lng: _sosLng.toFixed(5) }));
}

var _sosWatchId = null;

function _stopSosLiveTracking() {
  if (_sosWatchId !== null && navigator.geolocation) {
    navigator.geolocation.clearWatch(_sosWatchId);
    _sosWatchId = null;
  }
}

function _startSosLiveTracking(sessionId) {
  _stopSosLiveTracking();
  if (!navigator.geolocation) return;
  _sosWatchId = navigator.geolocation.watchPosition(function(pos) {
    fetch(apiUrl("/live-location/update/" + sessionId), {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ lat: pos.coords.latitude, lng: pos.coords.longitude })
    }).catch(function() {});
  }, function() {}, { enableHighAccuracy: true, maximumAge: 5000 });
}

async function triggerSOS() {
  speak(t("sos-alert-sent-title"));
  if (navigator.vibrate) navigator.vibrate([500, 200, 500, 200, 500]);

  var triggered  = document.getElementById("sos-triggered-box");
  var triggerSub = document.getElementById("tx-stay-calm");
  if (triggered) triggered.style.display = "block";
  if (triggerSub) triggerSub.textContent = "Sending alert…";

  var contact = "";
  if (window.dbGetSosContact) {
    var saved = await window.dbGetSosContact();
    if (saved) contact = saved.replace(/[^0-9+\-\s]/g, "").slice(0, 15);
  }

  getUserLocation(async function(lat, lng) {
    if (lat == null) {
      if (typeof queueSOSEvent === "function") {
        await queueSOSEvent({ timestamp: Date.now(), lat: null, lng: null, accuracy: null });
      }
      if (triggerSub) triggerSub.textContent = "Could not get your location. Alert not sent.";
      return;
    }

    _sosLat = lat;
    _sosLng = lng;
    var card = document.getElementById("sos-location-card");
    if (card) card.style.display = "block";

    if (!contact) {
      if (triggerSub) triggerSub.textContent = "Add an emergency contact number below, then try again.";
      return;
    }

    // Start a live-location session so the SOS message can include a
    // link your contact can open to watch your location update in
    // real time, same as the "share live location" feature.
    var liveUrl = null;
    var sessionId = null;
    if (typeof isOnline === "undefined" || isOnline) {
      try {
        var liveRes = await fetch(apiUrl("/live-location/start"), {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({ lat: lat, lng: lng, name: userName || "" })
        });
        if (liveRes.ok) {
          var liveData = await liveRes.json();
          sessionId = liveData.session_id;
          liveUrl = window.location.origin + "/live-location/view/" + sessionId;
          _startSosLiveTracking(sessionId);
        }
      } catch (e) {
        console.error("Could not start live-location session:", e);
      }
    }

    var sentOk = false;
    if (typeof isOnline === "undefined" || isOnline) {
      try {
        var res = await fetch(apiUrl("/send-sos"), {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({
            phone: contact, name: userName || "", lat: lat, lng: lng, live_url: liveUrl
          })
        });
        var data = await res.json().catch(function() { return {}; });
        sentOk = !!(data && data.ok);
        if (triggerSub) {
          triggerSub.textContent = sentOk
            ? "Your contact has been alerted with your location."
            : ("Could not send automatically (" + (data.detail || "no SMS provider configured") + "). Opening a text message instead.");
        }
      } catch (e) {
        console.error("Could not reach /send-sos — is the backend running on this origin?", e);
        if (triggerSub) triggerSub.textContent = "Could not reach the server. Opening a text message instead.";
      }
    } else if (triggerSub) {
      triggerSub.textContent = "You're offline — opening a text message instead.";
    }

    // Fall back to a device SMS draft (which the person still has to tap
    // send on) if the backend couldn't send automatically — better than
    // leaving them with nothing.
    if (!sentOk) {
      var msg = encodeURIComponent(
        "🚨 Emergency! I need help. My location: https://maps.google.com/?q=" + lat + "," + lng
        + (liveUrl ? " Live tracking: " + liveUrl : "")
      );
      window.location.href = "sms:" + contact + "?body=" + msg;
    }

    // If offline, queue this event (with coordinates this time) instead of
    // logging directly — sos-queue.js syncs it once the connection returns.
    if (typeof isOnline !== "undefined" && !isOnline && typeof queueSOSEvent === "function") {
      await queueSOSEvent({ timestamp: Date.now(), lat: lat, lng: lng, accuracy: null });
    } else if (window.dbLogSOSEvent) {
      window.dbLogSOSEvent({ timestamp: Date.now(), lat: lat, lng: lng, accuracy: null })
        .catch(function(e) { console.error("Firestore SOS log error:", e); });
    }
  });
}

async function saveSosContact() {
  var raw = document.getElementById("sos-contact").value.trim();
  var val = raw.replace(/[^0-9+\-\s]/g, "").slice(0, 15);
  if (!val || val.length < 7) {
    speak(V("sosInvalidPhone"));
    return;
  }
  if (window.dbSaveSosContact) {
    await window.dbSaveSosContact(val);
  }
  speak(V("sosContactSaved"));
}

async function loadSosContact() {
  if (!window.dbGetSosContact) return;
  try {
    var val = await window.dbGetSosContact();
    if (val) document.getElementById("sos-contact").value = val;
  } catch (e) {
    console.error("Could not load SOS contact:", e);
  }
}

async function searchPlace(query, lat, lng) {
  // Goes through our own backend's /search route (which proxies Nominatim
  // server-side) instead of calling nominatim.openstreetmap.org directly
  // from the browser — calling it client-side gets silently blocked/rate
  // limited under Nominatim's usage policy, which was why searches here
  // used to fail with no visible error.
  //
  // lat/lng (when available) bias results toward places near the user —
  // without this, a common place name can resolve to the wrong match
  // anywhere in the world.
  var url = apiUrl("/search?query=" + encodeURIComponent(query));
  if (lat != null && lng != null) url += "&lat=" + lat + "&lng=" + lng;
  try {
    const res = await fetch(url);
    const data = await res.json();
    if (data.places && data.places.length > 0) {
      const p = data.places[0];
      return { lat: p.geometry.location.lat, lng: p.geometry.location.lng, name: p.name };
    }
  } catch (err) {
    console.error("searchPlace error:", err);
  }
  return null;
}

async function fetchAutocomplete(query, lat, lng) {
  var url = apiUrl("/autocomplete?input=" + encodeURIComponent(query));
  if (lat != null && lng != null) url += "&lat=" + lat + "&lng=" + lng;
  try {
    const res = await fetch(url);
    const data = await res.json();
    return data.predictions || [];
  } catch (err) {
    console.error("fetchAutocomplete error:", err);
    return [];
  }
}
let leafletMap = null;
let routeLine = null;
let userMarker = null;
let destMarker = null;
let lastKnownCoords = null; // { lat, lng } — updated whenever we draw/refresh the route map, used by recenterMap()

function getRouteFeature(routeData) {
  // Both branches of the backend's /route (OpenRouteService and its OSRM
  // fallback) return the same GeoJSON-style shape:
  // { features: [{ geometry, properties: { segments: [{ distance, duration, steps }] } }] }
  return (routeData && routeData.features && routeData.features[0]) || null;
}

/* =====================================================
   LIVE TURN-BY-TURN TRACKING (arrival + upcoming-turn voice cues)
   Runs alongside the static route drawn by drawRouteOnMap(): watches the
   device's live position while s-route is open, and announces upcoming
   turns and arrival based on real-time distance to the route's step
   waypoints and the destination.
===================================================== */
var _navWatchId       = null;
var _navDestLat       = null;
var _navDestLng       = null;
var _navDestName      = "";
var _navSteps         = null;   // steps array from the route response
var _navStepIndex     = 0;      // index of the step whose instruction is "next"
var _navGeomCoords    = null;   // [[lat,lng], ...] full route geometry
var _navArrived       = false;
var _navLastRerouteAt = 0;
var _navLastSpoken    = "";
var _navLastSpokenAt  = 0;

var NAV_ARRIVAL_RADIUS_M     = 20;  // within this = "you have arrived"
var NAV_TURN_NOW_RADIUS_M    = 8;   // within this of a turn point = announce it "now" and advance
var NAV_TURN_AHEAD_RADIUS_M  = 30;  // within this = give an early heads-up ("in N meters, turn...")
var NAV_OFFROUTE_RADIUS_M    = 45;  // this far from the route line = consider off-route
var NAV_REROUTE_COOLDOWN_MS  = 20000; // don't reroute more than once per 20s

function haversineMeters(lat1, lng1, lat2, lng2) {
  var R = 6371000;
  var dLat = (lat2 - lat1) * Math.PI / 180;
  var dLng = (lng2 - lng1) * Math.PI / 180;
  var a = Math.sin(dLat / 2) * Math.sin(dLat / 2) +
          Math.cos(lat1 * Math.PI / 180) * Math.cos(lat2 * Math.PI / 180) *
          Math.sin(dLng / 2) * Math.sin(dLng / 2);
  return R * 2 * Math.atan2(Math.sqrt(a), Math.sqrt(1 - a));
}

// Flat-earth (equirectangular) projection to meters, accurate enough for
// city-scale distances — used only to measure how far off the drawn route
// line the user currently is.
function _navToXY(lat, lng, originLat, originLng) {
  var R = 6371000;
  var x = (lng - originLng) * Math.PI / 180 * R * Math.cos(originLat * Math.PI / 180);
  var y = (lat - originLat) * Math.PI / 180 * R;
  return [x, y];
}

function _navPointToSegmentDist(px, py, ax, ay, bx, by) {
  var dx = bx - ax, dy = by - ay;
  var lenSq = dx * dx + dy * dy;
  var t = lenSq === 0 ? 0 : ((px - ax) * dx + (py - ay) * dy) / lenSq;
  t = Math.max(0, Math.min(1, t));
  var cx = ax + t * dx, cy = ay + t * dy;
  var ddx = px - cx, ddy = py - cy;
  return Math.sqrt(ddx * ddx + ddy * ddy);
}

function distanceToRouteMeters(lat, lng) {
  if (!_navGeomCoords || _navGeomCoords.length < 2) return 0;
  var origin = _navGeomCoords[0];
  var p = _navToXY(lat, lng, origin[0], origin[1]);
  var minDist = Infinity;
  for (var i = 0; i < _navGeomCoords.length - 1; i++) {
    var a = _navToXY(_navGeomCoords[i][0], _navGeomCoords[i][1], origin[0], origin[1]);
    var b = _navToXY(_navGeomCoords[i + 1][0], _navGeomCoords[i + 1][1], origin[0], origin[1]);
    var d = _navPointToSegmentDist(p[0], p[1], a[0], a[1], b[0], b[1]);
    if (d < minDist) minDist = d;
  }
  return minDist;
}

function _navSpeakThrottled(text) {
  var now = Date.now();
  if (text === _navLastSpoken && now - _navLastSpokenAt < 8000) return;
  _navLastSpoken = text;
  _navLastSpokenAt = now;
  speak(text);
}

function updateTurnBadge(instruction, distanceM) {
  var turnSpan = document.getElementById("tx-turn-right");
  if (!turnSpan) return;
  turnSpan.textContent = instruction + (distanceM != null ? " · " + Math.round(distanceM) + " m" : "");
}

function startNavTracking(destLat, destLng, destName, routeData) {
  stopNavTracking(); // clear any previous watch first (also covers reroute-in-place)

  _navDestLat  = destLat;
  _navDestLng  = destLng;
  _navDestName = destName;
  _navArrived  = false;
  _navLastRerouteAt = Date.now(); // don't allow an immediate reroute right after starting

  var feature = getRouteFeature(routeData);
  var steps = feature && feature.properties.segments[0].steps;
  _navSteps = (steps && steps.length) ? steps : null;
  // Step 0 is usually "Head toward X" (the depart step) — start announcing
  // from the first real turn if there is one.
  _navStepIndex = (_navSteps && _navSteps.length > 1) ? 1 : 0;

  _navGeomCoords = (feature && feature.geometry && feature.geometry.coordinates)
    ? feature.geometry.coordinates.map(function(c) { return [c[1], c[0]]; })
    : null;

  if (!navigator.geolocation) return;
  _navWatchId = navigator.geolocation.watchPosition(
    function(pos) { handleNavPositionUpdate(pos.coords.latitude, pos.coords.longitude); },
    function(err) { console.error("Navigation watch error:", err); },
    { enableHighAccuracy: true, maximumAge: 2000, timeout: 10000 }
  );
}

function stopNavTracking() {
  if (_navWatchId != null) {
    navigator.geolocation.clearWatch(_navWatchId);
    _navWatchId = null;
  }
  _navSteps = null;
  _navGeomCoords = null;
  _navStepIndex = 0;
  _navArrived = false;
  _navLastSpoken = "";
}

function handleNavPositionUpdate(lat, lng) {
  if (_navArrived) return;

  // Keep the live user marker and map centered on the walker.
  if (userMarker) userMarker.setLatLng([lat, lng]);
  lastKnownCoords = { lat: lat, lng: lng };
  if (leafletMap) leafletMap.panTo([lat, lng], { animate: true });

  var distToDest = haversineMeters(lat, lng, _navDestLat, _navDestLng);
  var metersEl = document.getElementById("route-meters");
  if (metersEl) metersEl.textContent = Math.round(distToDest);

  // ---- Arrival ----
  if (distToDest <= NAV_ARRIVAL_RADIUS_M) {
    _navArrived = true;
    speak(V("navArrived", { name: _navDestName }));
    var turnLabel = document.getElementById("tx-next-turn");
    if (turnLabel) turnLabel.textContent = "Arrived";
    updateTurnBadge("You're here", null);
    stopNavTracking();
    return;
  }

  // ---- Upcoming-turn cues ----
  if (_navSteps && _navGeomCoords) {
    var step = _navSteps[_navStepIndex];
    if (step) {
      var endCoord = null;
      if (step.end_lat != null && step.end_lon != null) {
        endCoord = [step.end_lat, step.end_lon];
      } else if (step.maneuver_location && step.maneuver_location.length === 2) {
        // Current backend's OSRM branch sends [lon, lat] maneuver_location
        // instead of end_lat/end_lon — flip to [lat, lon] for haversineMeters.
        endCoord = [step.maneuver_location[1], step.maneuver_location[0]];
      } else if (step.way_points && _navGeomCoords && _navGeomCoords[step.way_points[1]]) {
        // Fallback for older/un-updated backends that only send way_points.
        endCoord = _navGeomCoords[step.way_points[1]];
      }
      if (endCoord) {
        var distToTurn = haversineMeters(lat, lng, endCoord[0], endCoord[1]);
        updateTurnBadge(step.instruction, distToTurn);

        if (distToTurn <= NAV_TURN_NOW_RADIUS_M) {
          speak(V("navTurnNow", { instruction: step.instruction }));
          if (_navStepIndex < _navSteps.length - 1) _navStepIndex++;
        } else if (distToTurn <= NAV_TURN_AHEAD_RADIUS_M) {
          _navSpeakThrottled(V("navTurnAhead", { dist: Math.round(distToTurn), instruction: step.instruction }));
        }
      }
    }
  }

  // ---- Off-route detection → reroute from current position ----
  var distFromRoute = distanceToRouteMeters(lat, lng);
  var now = Date.now();
  if (distFromRoute > NAV_OFFROUTE_RADIUS_M && (now - _navLastRerouteAt) > NAV_REROUTE_COOLDOWN_MS) {
    _navLastRerouteAt = now;
    speak(V("navOffRoute"));
    startGPSNavigation(_navDestName, _navDestLat, _navDestLng); // recalculates + redraws + restarts tracking
  }
}

function updateTurnInstruction(routeData) {
  const turnSpan = document.getElementById("tx-turn-right");
  if (!turnSpan) return;

  const feature = getRouteFeature(routeData);
  const steps = feature && feature.properties.segments[0].steps;

  if (steps && steps.length > 0) {
    const nextStep = steps.length > 1 ? steps[1] : steps[0];
    const distance = Math.round(nextStep.distance);
    turnSpan.textContent = nextStep.instruction + (distance ? " · " + distance + " m" : "");
  } else {
    turnSpan.textContent = "Head toward destination";
  }
}

function drawRouteOnMap(userLat, userLng, destLat, destLng, routeData) {
  setTimeout(function() {
    const mapDiv = document.getElementById("leaflet-map");
    if (!mapDiv) return;

    if (leafletMap) {
      leafletMap.remove();
      leafletMap = null;
    }

    leafletMap = L.map('leaflet-map', { zoomControl: false }).setView([userLat, userLng], 15);

    L.tileLayer('https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png', {
      maxZoom: 19,
      attribution: '© OpenStreetMap'
    }).addTo(leafletMap);

    userMarker = L.circleMarker([userLat, userLng], {
      radius: 8, fillColor: "#3a5cf5", fillOpacity: 1, color: "#fff", weight: 2
    }).addTo(leafletMap);

    destMarker = L.circleMarker([destLat, destLng], {
      radius: 8, fillColor: "#f87171", fillOpacity: 1, color: "#fff", weight: 2
    }).addTo(leafletMap);

    // Draw the actual walking path from the route geometry — this was
    // missing before, so navigation only ever showed two dots with no
    // line connecting them.
    const feature = getRouteFeature(routeData);
    if (routeLine) { routeLine = null; }
    if (feature && feature.geometry && feature.geometry.coordinates) {
      const latlngs = feature.geometry.coordinates.map(function(c) { return [c[1], c[0]]; });
      routeLine = L.polyline(latlngs, { color: "#3a5cf5", weight: 5, opacity: 0.85 }).addTo(leafletMap);
      leafletMap.fitBounds(routeLine.getBounds(), { padding: [40, 40] });
    }

    lastKnownCoords = { lat: userLat, lng: userLng };
    showNavCam();
  }, 200);
}

/* =====================================================
   RECENTER + NAV HAZARD CAMERA STRIP (live navigation)
   The hazard camera reuses the SAME camera stream that already
   powers the app's continuous /detect polling (see ensureCameraStream()
   below) rather than opening a second getUserMedia stream — that avoids
   fighting the main detection loop for the camera and means detections
   keep announcing normally while this strip is just a visual passthrough.
===================================================== */
function recenterMap() {
  if (!leafletMap) return;
  getUserLocation(function(lat, lng) {
    if (lat == null) return;
    lastKnownCoords = { lat: lat, lng: lng };
    leafletMap.setView([lat, lng], 15, { animate: true });
    if (userMarker) userMarker.setLatLng([lat, lng]);
    speak(V("mapRecentered"));
  });
}

function showNavCam() {
  var strip = document.getElementById("nav-cam-strip");
  var video = document.getElementById("nav-cam-video");
  if (!strip || !video) return;
  ensureCameraStream().then(function(stream) {
    if (!stream) return; // permission denied / unavailable — strip just stays hidden
    video.srcObject = stream;
    strip.classList.add("cam-on");
    setTimeout(function() { if (leafletMap) leafletMap.invalidateSize(true); }, 150);
  });
}

function hideNavCam() {
  var strip = document.getElementById("nav-cam-strip");
  var video = document.getElementById("nav-cam-video");
  if (strip) strip.classList.remove("cam-on");
  if (video) video.srcObject = null; // just detach this <video>; the shared stream itself keeps running for /detect polling
  if (leafletMap) setTimeout(function() { leafletMap.invalidateSize(true); }, 150);
}

async function startGPSNavigation(destName, destLat, destLng) {
  getUserLocation(async function(lat, lng) {
    if (lat == null) return; // getUserLocation already spoke the error

    // Goes through our own backend's /route (OpenRouteService if configured,
    // else its OSRM fallback) instead of calling router.project-osrm.org
    // directly from the browser — the public OSRM demo server disallows
    // production client-side use and blocks/rate-limits it, which is why
    // "Starting navigation" used to silently fail.
    const url = apiUrl("/route?start_lat=" + lat + "&start_lon=" + lng +
                "&end_lat=" + destLat + "&end_lon=" + destLng);
    try {
      const res = await fetch(url);
      const data = await res.json();

      const feature = getRouteFeature(data);
      const segment = feature && feature.properties.segments[0];

      if (segment) {
        const distanceM   = Math.round(segment.distance);
        const durationMin = Math.max(1, Math.round(segment.duration / 60));
        const turns       = (segment.steps || []).length;

        document.getElementById("route-dest-name").textContent = destName;
        document.getElementById("route-meters").textContent = distanceM;
        document.getElementById("route-minutes").textContent = durationMin;
        document.getElementById("route-turns").textContent = turns;
        lastRouteDistanceM   = distanceM;
        lastRouteDurationMin = durationMin;

        // Clear and update search input
        var input = document.getElementById("search-input");
        if (input) input.value = "";
        var clear = document.getElementById("search-clear");
        if (clear) clear.style.display = "none";

        go("s-route");
        drawRouteOnMap(lat, lng, destLat, destLng, data);
        updateTurnInstruction(data);
        speak(V("navStarting", { name: destName, dist: distanceM, dur: durationMin }));
        startNavTracking(destLat, destLng, destName, data);

        // Save destination as a place, link it to the current session
        try {
          if (window.dbAddPlace) {
            currentPlaceId = await window.dbAddPlace(destName, destLat, destLng, "destination", "");
            console.log("Place saved in Firestore:", currentPlaceId);
          }
          navigationStartTime = Date.now();
        } catch (err) {
          console.error("Error saving place to Firestore:", err);
        }
      } else {
        speak(V("navNoRoute"));
      }
    } catch (err) {
      speak(V("navServiceDown"));
    }
  });
}

/* =====================================================
   RECENT SEARCHES (localStorage)
===================================================== */
const RECENT_KEY = "drishti_recent_searches";
const MAX_RECENT = 8;

function getRecentSearches() {
  try {
    return JSON.parse(localStorage.getItem(RECENT_KEY) || "[]");
  } catch(e) { return []; }
}

function saveRecentSearch(query) {
  var list = getRecentSearches().filter(function(q) {
    return q.toLowerCase() !== query.toLowerCase();
  });
  list.unshift(query);
  if (list.length > MAX_RECENT) list = list.slice(0, MAX_RECENT);
  try { localStorage.setItem(RECENT_KEY, JSON.stringify(list)); } catch(e) {}
}

function removeRecentSearch(query) {
  var list = getRecentSearches().filter(function(q) {
    return q.toLowerCase() !== query.toLowerCase();
  });
  try { localStorage.setItem(RECENT_KEY, JSON.stringify(list)); } catch(e) {}
  renderRecentDropdown();
}

function clearAllRecent() {
  try { localStorage.removeItem(RECENT_KEY); } catch(e) {}
  hideRecentSearches();
  speak(V("recentCleared"));
}

/* =====================================================
   FIRESTORE-BACKED RECENTS & ACTIVITY HISTORY
   (turns the data already written by dbAddHistory /
   dbLogDetectedObject into the "Recent" list on the
   Where-to? screen and the Activity History screen)
===================================================== */
function tsToMillis(ts) {
  if (!ts) return 0;
  if (typeof ts.toMillis === "function") return ts.toMillis();
  if (ts.seconds !== undefined) return ts.seconds * 1000;
  return 0;
}

function fmtTime(ts) {
  var ms = tsToMillis(ts);
  if (!ms) return "";
  return new Date(ms).toLocaleTimeString([], { hour: "numeric", minute: "2-digit" });
}

function dayLabel(ts) {
  var ms = tsToMillis(ts);
  if (!ms) return "Earlier";
  var d = new Date(ms);
  var now = new Date();
  var startOfDay = function(x) { return new Date(x.getFullYear(), x.getMonth(), x.getDate()); };
  var diffDays = Math.round((startOfDay(now) - startOfDay(d)) / 86400000);
  if (diffDays <= 0) return "Today";
  if (diffDays === 1) return "Yesterday";
  if (diffDays < 7) return diffDays + " days ago";
  return d.toLocaleDateString();
}

function fmtMetersOrKm(m) {
  if (m === null || m === undefined || m === "") return "";
  if (m >= 1000) return (m / 1000).toFixed(1) + " km";
  return Math.round(m) + " m";
}

function histCardHtml(iconClass, iconSvg, title, timeStr, desc, pillHtml) {
  return '<div class="hist-card">'
    + '<div class="hist-icon ' + iconClass + '"><svg class="icon" viewBox="0 0 24 24" fill="none" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">' + iconSvg + '</svg></div>'
    + '<div class="hist-body"><div class="hist-row"><div class="hist-title">' + title + '</div>'
    + (pillHtml || '') + '<div class="hist-time">' + timeStr + '</div></div>'
    + '<div class="hist-desc">' + desc + '</div></div></div>';
}

var ROUTE_ICON_SVG  = '<path d="M9 4 3 6v14l6-2 6 2 6-2V4l-6 2-6-2Z"/><path d="M9 4v14M15 6v14"/>';
var ALERT_ICON_SVG  = '<path d="m12 3 9.5 17H2.5L12 3Z"/><path d="M12 10v4M12 17h0"/>';

function groupItemsByDay(items, cardBuilder) {
  if (!items.length) {
    return '<div style="padding:20px;text-align:center;color:var(--text-faint);font-size:13px;">No activity yet</div>';
  }
  var html = "", lastLabel = null;
  items.forEach(function(it) {
    var lbl = dayLabel(it.ts);
    if (lbl !== lastLabel) { html += '<div class="day-label">' + lbl + '</div>'; lastLabel = lbl; }
    html += cardBuilder(it);
  });
  return html;
}

/* ---------- "Recent" destinations on the Where-to? screen ---------- */
async function renderRecentPlaces() {
  var list = document.getElementById("recent-places-list");
  if (!list) return;
  if (!window.dbGetUserHistory || !currentUserId) {
    list.innerHTML = '<div style="padding:14px;font-size:12px;color:var(--text-faint);">No recent trips yet</div>';
    return;
  }
  try {
    var historyDocs = await window.dbGetUserHistory(currentUserId);
    historyDocs.sort(function(a, b) { return tsToMillis(b.visited_at) - tsToMillis(a.visited_at); });

    var placesMap = window.dbGetAllPlacesMap ? await window.dbGetAllPlacesMap() : {};

    var seen = {}, rows = [];
    historyDocs.forEach(function(h) {
      if (!h.place_id || seen[h.place_id]) return;
      seen[h.place_id] = true;
      var place = placesMap[h.place_id];
      rows.push({
        name: place ? place.place_name : "Unknown destination",
        lat: place ? place.latitude : null,
        lng: place ? place.longitude : null,
        meters: h.distance,
        whenLabel: dayLabel(h.visited_at)
      });
    });
    rows = rows.slice(0, 5);

    if (!rows.length) {
      list.innerHTML = '<div style="padding:14px;font-size:12px;color:var(--text-faint);">No recent trips yet</div>';
      return;
    }

    list.innerHTML = rows.map(function(r) {
      var safeName = String(r.name).replace(/'/g, "\\'");
      var when = r.whenLabel === "Today" ? "visited today"
               : r.whenLabel === "Yesterday" ? "visited yesterday"
               : "visited " + r.whenLabel.toLowerCase();
      var distTxt = r.meters ? fmtMetersOrKm(r.meters) + " · " : "";
      var clickAction = (r.lat != null && r.lng != null)
        ? "startGPSNavigation('" + safeName + "'," + r.lat + "," + r.lng + ")"
        : "unavailableRoute('" + safeName + "')";
      return '<div class="dest-item" onclick="' + clickAction + '">'
        + '<div class="dest-icon recent"><svg class="icon" viewBox="0 0 24 24" fill="none" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><circle cx="12" cy="12" r="9"/><path d="M12 7v5l3 3"/></svg></div>'
        + '<div><div class="dest-name">' + r.name + '</div><div class="dest-sub">' + distTxt + when + '</div></div>'
        + '<span class="dest-arrow">›</span></div>';
    }).join('');
  } catch (err) {
    console.error("Error loading recent places:", err);
    list.innerHTML = '<div style="padding:14px;font-size:12px;color:var(--text-faint);">Could not load recent trips</div>';
  }
}

/* ---------- Activity History screen ---------- */
async function renderHistoryAll() {
  var container = document.getElementById("hist-all");
  if (!container) return;
  if (!currentUserId) { container.innerHTML = '<div style="padding:20px;text-align:center;color:var(--text-faint);font-size:13px;">No activity yet</div>'; return; }
  try {
    var historyDocs = window.dbGetUserHistory ? await window.dbGetUserHistory(currentUserId) : [];
    var detections  = window.dbGetRecentDetections ? await window.dbGetRecentDetections(60) : [];
    var placesMap   = window.dbGetAllPlacesMap ? await window.dbGetAllPlacesMap() : {};

    var items = [];
    historyDocs.forEach(function(h) {
      var place = placesMap[h.place_id];
      items.push({
        ts: h.visited_at,
        title: "Trip to " + (place ? place.place_name : "destination"),
        desc: [fmtMetersOrKm(h.distance), (h.duration ? Math.round(h.duration / 60) + " min" : null), "completed"].filter(Boolean).join(" · "),
        kind: "route"
      });
    });
    detections.filter(function(d) { return d.was_alerted; }).forEach(function(d) {
      items.push({
        ts: d.detected_at,
        title: (d.obj_label || "Object") + " detected",
        desc: "Alert spoken · " + fmtMetersOrKm(d.distance_m) + " ahead",
        kind: "alert"
      });
    });
    items.sort(function(a, b) { return tsToMillis(b.ts) - tsToMillis(a.ts); });

    container.innerHTML = groupItemsByDay(items, function(it) {
      return histCardHtml(
        it.kind === "alert" ? "warn" : "blue",
        it.kind === "alert" ? ALERT_ICON_SVG : ROUTE_ICON_SVG,
        it.title, fmtTime(it.ts), it.desc
      );
    });
  } catch (err) {
    console.error("Error loading history:", err);
    container.innerHTML = '<div style="padding:20px;text-align:center;color:var(--text-faint);font-size:13px;">Could not load activity</div>';
  }
}

async function renderHistoryRoutes() {
  var container = document.getElementById("hist-routes");
  if (!container) return;
  if (!currentUserId) { container.innerHTML = '<div style="padding:20px;text-align:center;color:var(--text-faint);font-size:13px;">No trips yet</div>'; return; }
  try {
    var historyDocs = await window.dbGetUserHistory(currentUserId);
    var placesMap   = window.dbGetAllPlacesMap ? await window.dbGetAllPlacesMap() : {};
    historyDocs.sort(function(a, b) { return tsToMillis(b.visited_at) - tsToMillis(a.visited_at); });

    var totalDist = historyDocs.reduce(function(s, h) { return s + (h.distance || 0); }, 0);
    var statsHtml = '<div class="hist-stats">'
      + '<div class="hist-stat-box"><div class="hist-stat-val">' + historyDocs.length + '</div><div class="hist-stat-lbl">Trips total</div></div>'
      + '<div class="hist-stat-box"><div class="hist-stat-val">' + (fmtMetersOrKm(totalDist) || '0 m') + '</div><div class="hist-stat-lbl">Total distance</div></div>'
      + '</div>';

    var items = historyDocs.map(function(h) {
      var place = placesMap[h.place_id];
      return {
        ts: h.visited_at,
        title: "Trip to " + (place ? place.place_name : "destination"),
        desc: [fmtMetersOrKm(h.distance), (h.duration ? Math.round(h.duration / 60) + " min" : null), "completed"].filter(Boolean).join(" · ")
      };
    });

    container.innerHTML = statsHtml + groupItemsByDay(items, function(it) {
      return histCardHtml("blue", ROUTE_ICON_SVG, it.title, fmtTime(it.ts), it.desc);
    });
  } catch (err) {
    console.error("Error loading route history:", err);
    container.innerHTML = '<div style="padding:20px;text-align:center;color:var(--text-faint);font-size:13px;">Could not load routes</div>';
  }
}

async function renderHistoryAlerts() {
  var container = document.getElementById("hist-alerts");
  if (!container) return;
  try {
    var detections = window.dbGetRecentDetections ? await window.dbGetRecentDetections(80) : [];
    var alerts = detections.filter(function(d) { return d.was_alerted; });
    alerts.sort(function(a, b) { return tsToMillis(b.detected_at) - tsToMillis(a.detected_at); });

    var todayCount = alerts.filter(function(a) { return dayLabel(a.detected_at) === "Today"; }).length;
    var highPriority = alerts.filter(function(a) { return a.distance_m != null && a.distance_m < 1; }).length;
    var statsHtml = '<div class="hist-stats">'
      + '<div class="hist-stat-box"><div class="hist-stat-val">' + todayCount + '</div><div class="hist-stat-lbl">Alerts today</div></div>'
      + '<div class="hist-stat-box"><div class="hist-stat-val">' + highPriority + '</div><div class="hist-stat-lbl">High priority</div></div>'
      + '</div>';

    var body = groupItemsByDay(alerts.map(function(a) { return { ts: a.detected_at, raw: a }; }), function(it) {
      var a = it.raw;
      var danger = a.distance_m != null && a.distance_m < 1;
      var pill = '<span class="hist-pill ' + (danger ? "red" : "warn") + '">' + (danger ? "Danger" : "Caution") + '</span>';
      return histCardHtml(
        danger ? "red" : "warn", ALERT_ICON_SVG,
        (a.obj_label || "Object") + " ahead", fmtTime(a.detected_at),
        "Alert spoken · " + fmtMetersOrKm(a.distance_m) + " ahead", pill
      );
    });

    container.innerHTML = statsHtml + body;
  } catch (err) {
    console.error("Error loading alerts history:", err);
    container.innerHTML = '<div style="padding:20px;text-align:center;color:var(--text-faint);font-size:13px;">Could not load alerts</div>';
  }
}

var TEXT_ICON_SVG = '<rect x="5" y="3" width="14" height="18" rx="1"/><path d="M14 12h0"/>';

function escHtml(s) {
  return String(s).replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;");
}

function escJsAttr(s) {
  // Safe to drop inside an onclick="speak('...')" double-quoted attribute.
  return String(s)
    .replace(/\\/g, "\\\\")
    .replace(/'/g, "\\'")
    .replace(/"/g, "&quot;")
    .replace(/[\r\n]+/g, " ");
}

function textScanCardHtml(text, timeStr) {
  return '<div class="hist-card">'
    + '<div class="hist-icon amber"><svg class="icon" viewBox="0 0 24 24" fill="none" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">' + TEXT_ICON_SVG + '</svg></div>'
    + '<div class="hist-body">'
    + '<div class="hist-row"><div class="hist-title">Text scan</div><div class="hist-time">' + timeStr + '</div></div>'
    + '<div class="hist-desc">&quot;' + escHtml(text) + '&quot;</div>'
    + '<div class="hist-play" onclick="speak(\'' + escJsAttr(text) + '\')"><svg class="icon" viewBox="0 0 24 24" fill="none" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M11 5 6 9H2v6h4l5 4V5Z"/><path d="M19.07 4.93a10 10 0 0 1 0 14.14M15.54 8.46a5 5 0 0 1 0 7.07"/></svg> <span>Play again</span></div>'
    + '</div></div>';
}

/* ---------- Text scans tab (real scans from /read-text, no demo data) ---------- */
async function renderHistoryText() {
  var container = document.getElementById("hist-text-list");
  var weekVal   = document.getElementById("text-scans-week-val");
  if (!container) return;
  try {
    var detections = window.dbGetRecentDetections ? await window.dbGetRecentDetections(200) : [];
    var scans = detections
      .filter(function(d) { return d.obj_label && d.obj_label.indexOf("text: ") === 0; })
      .map(function(d) { return { ts: d.detected_at, text: d.obj_label.slice(6) }; });
    scans.sort(function(a, b) { return tsToMillis(b.ts) - tsToMillis(a.ts); });

    if (weekVal) {
      var weekAgo = Date.now() - 7 * 86400000;
      weekVal.textContent = scans.filter(function(s) { return tsToMillis(s.ts) >= weekAgo; }).length;
    }

    container.innerHTML = groupItemsByDay(scans, function(it) {
      return textScanCardHtml(it.text, fmtTime(it.ts));
    });
  } catch (err) {
    console.error("Error loading text scan history:", err);
    container.innerHTML = '<div style="padding:20px;text-align:center;color:var(--text-faint);font-size:13px;">Could not load text scans</div>';
  }
}

function refreshHistoryScreen() {
  renderHistoryAll();
  renderHistoryRoutes();
  renderHistoryAlerts();
  renderHistoryText();
}

function renderRecentDropdown() {
  var list = getRecentSearches();
  var container = document.getElementById("recent-list");
  if (!container) return;
  if (list.length === 0) {
    container.innerHTML = '<div style="padding:10px 14px 14px;font-size:12px;color:var(--text-faint);">No recent searches yet</div>';
    return;
  }
  container.innerHTML = list.map(function(q, i) {
    return '<div style="display:flex;align-items:center;gap:12px;padding:11px 14px;border-top:1px solid var(--surface3);cursor:pointer;" onclick="pickRecent(\'' + q.replace(/'/g, "\\'") + '\')">'
      + '<span style="font-size:16px;color:var(--text-faint);flex-shrink:0;">🕐</span>'
      + '<span style="flex:1;font-size:13px;color:var(--text-dim);">' + q + '</span>'
      + '<span onclick="event.stopPropagation();removeRecentSearch(\'' + q.replace(/'/g, "\\'") + '\')" style="font-size:16px;color:var(--text-faint);cursor:pointer;padding:0 2px;">✕</span>'
      + '</div>';
  }).join('');
}

function showRecentSearches() {
  var list = getRecentSearches();
  if (list.length === 0) return;
  renderRecentDropdown();
  var dropdown = document.getElementById("recent-dropdown");
  if (dropdown) dropdown.style.display = "block";
}

function hideRecentSearches() {
  var dropdown = document.getElementById("recent-dropdown");
  if (dropdown) dropdown.style.display = "none";
}

var _autocompleteTimer   = null;
var _autocompleteResults = [];

function onSearchInput(val) {
  var clear = document.getElementById("search-clear");
  if (clear) clear.style.display = val.length > 0 ? "block" : "none";

  clearTimeout(_autocompleteTimer);
  var query = val.trim();
  if (query.length < 2) {
    _autocompleteResults = [];
    showRecentSearches(); // short/empty box → fall back to recent searches
    return;
  }
  // Debounced so we don't fire a request on every keystroke.
  _autocompleteTimer = setTimeout(function() { runAutocomplete(query); }, 300);
}

async function runAutocomplete(query) {
  var coords = lastKnownCoords; // best-effort location bias for nearer results; may be null
  var predictions = await fetchAutocomplete(query, coords ? coords.lat : null, coords ? coords.lng : null);
  _autocompleteResults = predictions;
  renderAutocompleteDropdown();
}

function renderAutocompleteDropdown() {
  var container = document.getElementById("recent-list");
  var dropdown  = document.getElementById("recent-dropdown");
  if (!container || !dropdown) return;

  if (_autocompleteResults.length === 0) {
    container.innerHTML = '<div style="padding:10px 14px 14px;font-size:12px;color:var(--text-faint);">No matches found</div>';
  } else {
    container.innerHTML = _autocompleteResults.map(function(p, i) {
      var main = (p.structured_formatting && p.structured_formatting.main_text) || p.description;
      var sub  = (p.structured_formatting && p.structured_formatting.secondary_text) || "";
      return '<div style="display:flex;align-items:center;gap:12px;padding:11px 14px;border-top:1px solid var(--surface3);cursor:pointer;" onclick="pickAutocomplete(' + i + ')">'
        + '<span style="font-size:16px;color:var(--text-faint);flex-shrink:0;">📍</span>'
        + '<div style="flex:1;min-width:0;">'
        + '<div style="font-size:13px;color:var(--text-dim);white-space:nowrap;overflow:hidden;text-overflow:ellipsis;">' + main + '</div>'
        + (sub ? '<div style="font-size:11px;color:var(--text-faint);white-space:nowrap;overflow:hidden;text-overflow:ellipsis;">' + sub + '</div>' : '')
        + '</div></div>';
    }).join('');
  }
  dropdown.style.display = "block";
}

async function pickAutocomplete(i) {
  var p = _autocompleteResults[i];
  if (!p) return;
  hideRecentSearches();
  var input = document.getElementById("search-input");
  var main  = (p.structured_formatting && p.structured_formatting.main_text) || p.description;
  if (input) input.value = main;
  saveRecentSearch(main);

  // The current backend's /autocomplete only returns text (no lat/lng per
  // prediction), unlike before — so resolve coordinates with one /search
  // call using the full description (more precise than just `main`) before
  // navigating. Bias toward the user's location the same way handleSearch does.
  var loader = document.getElementById("search-loading");
  if (loader) { loader.style.display = "flex"; }
  speak(V("searching", { q: main }));

  var bias = lastKnownCoords;
  var place = await searchPlace(p.description || main, bias ? bias.lat : null, bias ? bias.lng : null);

  if (loader) { loader.style.display = "none"; }

  if (place) {
    speak(V("searchFound", { name: place.name }));
    startGPSNavigation(main, place.lat, place.lng);
  } else {
    speak(V("searchNotFound"));
  }
}

function clearSearchInput() {
  var input = document.getElementById("search-input");
  if (input) { input.value = ""; input.focus(); }
  var clear = document.getElementById("search-clear");
  if (clear) clear.style.display = "none";
  showRecentSearches();
}

function pickRecent(query) {
  var input = document.getElementById("search-input");
  if (input) input.value = query;
  hideRecentSearches();
  handleSearch();
}

async function handleSearch() {
  const input = document.getElementById("search-input");
  const query = input.value.trim();
  if (!query) return;

  hideRecentSearches();

  // Show loading
  var loader = document.getElementById("search-loading");
  if (loader) { loader.style.display = "flex"; }

  speak(V("searching", { q: query }));
  // lastKnownCoords (set when the Navigate screen loads, see
  // loadNearbyTransport) biases the geocode toward nearby matches — without
  // it, an ambiguous name like a small town can resolve to the wrong place
  // anywhere in the world.
  const bias = lastKnownCoords;
  const place = await searchPlace(query, bias ? bias.lat : null, bias ? bias.lng : null);

  if (loader) { loader.style.display = "none"; }

  if (place) {
    saveRecentSearch(query);  // ← save on success
    // Speak back the actual resolved place (not just the raw query) so a
    // wrong geocode match is caught by ear before navigation starts.
    speak(V("searchFound", { name: place.name }));
    startGPSNavigation(query, place.lat, place.lng);
  } else {
    speak(V("searchNotFound"));
    // Show not found feedback
    var searchBtn = document.querySelector('[onclick="handleSearch()"]');
    if (input) {
      input.style.borderColor = "var(--red)";
      setTimeout(function() { input.style.borderColor = ""; }, 2000);
    }
  }
}

function endRoute() {
  stopNavTracking();
  speak(t("speak-nav-end"));
  hideNavCam();

  // Save navigation history + end session
  (async () => {
    try {
      const durationSeconds = navigationStartTime
        ? Math.floor((Date.now() - navigationStartTime) / 1000)
        : 0;

      if (window.dbAddHistory && currentUserId) {
        await window.dbAddHistory(
          currentUserId,
          currentPlaceId,
          "walking",
          Math.max(durationSeconds, lastRouteDurationMin ? lastRouteDurationMin * 60 : 0),
          lastRouteDistanceM,
          "route info here",
          voiceOn
        );
        console.log("History saved to Firestore");
      }
      if (window.dbEndSession && currentSessionId) {
        await window.dbEndSession(currentSessionId, currentPlaceId);
        console.log("Session ended in Firestore");
      }
    } catch (err) {
      console.error("Error saving history/ending session:", err);
    } finally {
      // Refresh the Recents list and History screen so the trip we just
      // finished shows up immediately, without needing a page reload.
      renderRecentPlaces();
      refreshHistoryScreen();
    }
  })();

  go("s-navigate");
}

function toggleVoice() {
  voiceOn = !voiceOn;
  var btn   = document.getElementById("voice-btn");
  var label = document.getElementById("tx-voice-guidance");
  if (voiceOn) {
    btn.classList.remove("off");
    label.textContent = t("voice-guidance");
    speak(t("speak-voice-on"));
  } else {
    btn.classList.add("off");
    label.textContent = t("voice-guidance-off");
    window.speechSynthesis && window.speechSynthesis.cancel();
  }
}

/* =====================================================
   HISTORY TABS
===================================================== */
function histTab(el) {
  document.querySelectorAll(".hist-tab").forEach(function(t) { t.classList.remove("on"); });
  el.classList.add("on");
  var panels = ["hist-all", "hist-routes", "hist-alerts", "hist-text"];
  panels.forEach(function(p) {
    document.getElementById(p).classList.add("hidden");
  });
  document.getElementById(el.dataset.panel).classList.remove("hidden");
}

/* =====================================================
   SETTINGS TOGGLES
===================================================== */
function flipToggle(el) {
  el.classList.toggle("on");
  el.classList.toggle("off");
}

function cycleSpeed() {
  var speeds = [
    { rate: 1.0, label: "Normal", key: "speedNormal" },
    { rate: 0.75, label: "Slow",  key: "speedSlow"   },
    { rate: 1.3,  label: "Fast",  key: "speedFast"   }
  ];
  var cur = speeds.findIndex(function(s) { return s.rate === speechSpeed; });
  var next = speeds[(cur + 1) % speeds.length];
  speechSpeed = next.rate;
  speedLabel  = next.label;
  document.getElementById("speed-val").textContent = next.label;
  document.getElementById("speed-sub").textContent = next.label;
  speak(V("speedSet", { label: V(next.key) }));
}

/* =====================================================
   LANGUAGE SWITCHING
===================================================== */
function setLang(lang) {
  currentLang = lang;
  /* Update active lang item */
  document.querySelectorAll(".lang-item").forEach(function(el) {
    el.classList.toggle("on", el.dataset.lang === lang);
  });
  /* Re-render all translations */
  applyTranslations();
  /* Update lang right label in settings */
  document.getElementById("lang-right").textContent = t("lang-display");
  /* Voice confirm — was mistakenly reusing the "voice guidance on" message,
     so switching language spoke the wrong sentence. */
  speak(t("speak-lang-changed"));

  /* Tell the Flask backend so live detection announcements and read-text
     translation switch to the new language too — without this call the
     backend keeps using whatever language it last had (English by default). */
  fetch(apiUrl("/settings/language"), {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ language: lang })
  }).catch(function(e) {
    console.error("Could not sync language to backend:", e);
  });
}

/* =====================================================
   RESET APP
===================================================== */
function resetApp() {
  userName = "";
  document.getElementById("name-input").value = "";
  nameMode("type");
  go("s-start");
}

/* =====================================================
   INIT
===================================================== */
window.onload = function() {
  applyTranslations();
  go("s-start");
  // Detection/scene-description are no longer force-started here — go()
  // now starts them automatically the moment the user actually reaches
  // the Home screen (and stops them when they leave), so they don't run
  // silently in the background during onboarding or on other screens.
  loadSosContact();
};

// ── Backend connection status badge ─────────────────────────────────────────
// Shows a small pill at the top of the page so you can always tell if Flask
// is reachable.  Green = connected, Red = not reachable.
// Health is driven ONLY by /ping — never by camera errors or slow /detect.
(function injectStatusBadge() {
  var badge = document.createElement('div');
  badge.id = 'backend-status';
  badge.style.cssText = [
    'position:fixed', 'top:10px', 'right:12px', 'z-index:9999',
    'font-size:11px', 'font-weight:600', 'padding:4px 10px',
    'border-radius:20px', 'pointer-events:none',
    'background:#fce6e6', 'color:#d83a3a',
    'transition:background 0.3s,color 0.3s'
  ].join(';');
  badge.textContent = '⬤  Backend: checking…';
  document.addEventListener('DOMContentLoaded', function() {
    document.body.appendChild(badge);
  });
  if (document.body) document.body.appendChild(badge);
})();

function setBackendStatus(ok, detail) {
  var badge = document.getElementById('backend-status');
  if (!badge) return;
  if (ok) {
    badge.style.background = '#e3f8ec';
    badge.style.color      = '#1f9d57';
    badge.textContent      = detail || '⬤  Backend: connected';
  } else {
    badge.style.background = '#fce6e6';
    badge.style.color      = '#d83a3a';
    badge.textContent      = detail || '⬤  Backend: not reachable — open http://127.0.0.1:5000';
  }
}

var _backendFailStreak = 0;
var _backendHealthTimer = null;

function checkBackendHealth() {
  var ctrl = typeof AbortController !== "undefined" ? new AbortController() : null;
  var timer = ctrl ? setTimeout(function() { try { ctrl.abort(); } catch (e) {} }, 4000) : null;
  fetch(apiUrl("/ping"), { signal: ctrl ? ctrl.signal : undefined, cache: "no-store" })
    .then(function(r) {
      if (!r.ok) throw new Error("ping " + r.status);
      return r.json();
    })
    .then(function(data) {
      _backendFailStreak = 0;
      var ready = data && data.models_ready;
      setBackendStatus(true, ready
        ? "⬤  Backend: connected"
        : "⬤  Backend: connected (models warming…)");
    })
    .catch(function() {
      _backendFailStreak += 1;
      // Require 2 misses so a single slow tick doesn't flash red.
      if (_backendFailStreak >= 2) setBackendStatus(false);
    })
    .finally(function() {
      if (timer) clearTimeout(timer);
    });
}

function startBackendHealthCheck() {
  if (_backendHealthTimer) return;
  checkBackendHealth();
  _backendHealthTimer = setInterval(checkBackendHealth, 3000);
}

// Start health checks as soon as the script loads (don't wait for Detect mode).
if (document.readyState === "loading") {
  document.addEventListener("DOMContentLoaded", startBackendHealthCheck);
} else {
  startBackendHealthCheck();
}

// ── Object detection polling ─────────────────────────────────────────────────
// IMPORTANT: Use apiUrl("/detect") so this works from Flask (:5000) AND from
// Live Server / preview on another port (API_BASE points at :5000).
// Opening index.html as file:// also works via API_BASE.
// Keep track of what we last spoke so we don't repeat the same alert every
// poll (which would also block/overlap speech and feel "stuck").
var _lastSpokenLabel = null;
var _lastSpokenAt = 0;
var _detectFetchInFlight = false;
var _detectionPaused = false;   // true while a text/currency scan is in progress

// Mirrors the backend's LABEL_TRANSLATIONS / POSITION_TRANSLATIONS (app1.py)
// so the live-alert CARD (title + sub) can be localized too. The backend
// already sends a fully-localized `message` string per detection, which is
// what we speak aloud (see startDetection below) — but the card UI needs
// the label and position split into separate fields, so we keep small
// client-side copies of the same dictionaries here.
var OBJECT_LABEL_TRANSLATIONS = {
  en: { car: "car", truck: "truck", bus: "bus", motorcycle: "motorcycle",
        bicycle: "bicycle", person: "person", door: "door", window: "window",
        Tree: "tree", "road-signs": "road sign", Stair: "stair",
        "zebra-crossing": "zebra crossing" },
  hi: { car: "कार", truck: "ट्रक", bus: "बस", motorcycle: "मोटरसाइकिल",
        bicycle: "साइकिल", person: "व्यक्ति", door: "दरवाज़ा", window: "खिड़की",
        Tree: "पेड़", "road-signs": "सड़क संकेत", Stair: "सीढ़ी",
        "zebra-crossing": "ज़ेबरा क्रॉसिंग" },
  mr: { car: "कार", truck: "ट्रक", bus: "बस", motorcycle: "मोटरसायकल",
        bicycle: "सायकल", person: "व्यक्ती", door: "दरवाजा", window: "खिडकी",
        Tree: "झाड", "road-signs": "रस्ता चिन्ह", Stair: "पायरी",
        "zebra-crossing": "झेब्रा क्रॉसिंग" }
};
var POSITION_TRANSLATIONS_CLIENT = {
  en: { "on your left": "on your left", "on your right": "on your right", "ahead": "ahead" },
  hi: { "on your left": "आपके बाईं ओर", "on your right": "आपके दाईं ओर", "ahead": "आगे" },
  mr: { "on your left": "तुमच्या डावीकडे", "on your right": "तुमच्या उजवीकडे", "ahead": "पुढे" }
};

function translateObjLabel(label) {
  var dict = OBJECT_LABEL_TRANSLATIONS[currentLang] || OBJECT_LABEL_TRANSLATIONS.en;
  return dict[label] || (OBJECT_LABEL_TRANSLATIONS.en[label] || label);
}
function translatePosition(pos) {
  var dict = POSITION_TRANSLATIONS_CLIENT[currentLang] || POSITION_TRANSLATIONS_CLIENT.en;
  return dict[pos] || pos;
}

// Renders ONE combined live-alert card listing every simultaneous
// detection together (e.g. "Person, Bottle detected"), instead of a
// separate card per object. Always writes to the original
// live-alert-text / live-alert-sub ids so translations keep working.
function renderLiveAlerts(detections, fmtDist) {
  if (!detections || detections.length === 0) {
    document.getElementById("live-alert-text").textContent = t("no-hazards");
    document.getElementById("live-alert-sub").textContent  = t("area-clear");
    return;
  }

  var labels = detections.map(function(det) {
    var label = translateObjLabel(det.label || String(det));
    label = label.charAt(0).toUpperCase() + label.slice(1);
    if (det.count && det.count > 1) {
      return det.count + " " + label;
    }
    return label;
  });

  var detectedWord = t("detected-suffix");
  var combinedLabel = labels.join(", ") + (detectedWord ? " " + detectedWord : "");

  var combinedSub = detections.map(function(det) {
    var dist = det.distance_m != null ? det.distance_m : null;
    var posText = det.position ? translatePosition(det.position) : "";
    return fmtDist(dist) + (posText ? " · " + posText : "");
  }).join("  |  ");

  document.getElementById("live-alert-text").textContent = combinedLabel;
  document.getElementById("live-alert-sub").textContent  = combinedSub;

  // Clean up any leftover per-object cards from an earlier version of
  // this code, in case they're still in the DOM.
  var i = 1;
  var extra;
  while ((extra = document.getElementById("live-card-" + i))) {
    extra.remove();
    i++;
  }
}

/* =====================================================
   CAMERA (client-side, via getUserMedia)
===================================================== */
// The backend used to read frames directly from a webcam physically
// attached to the machine running Flask (cv2.VideoCapture) — that only
// works if the browser and the server are the same computer. Now the
// browser captures frames from whichever device is actually viewing the
// page and uploads each one to the backend for analysis, so this works
// on a phone, a different laptop, or a hosted server.
var _cameraStream = null;
var _cameraStreamPromise = null;

function ensureCameraStream() {
  if (_cameraStream) return Promise.resolve(_cameraStream);
  if (_cameraStreamPromise) return _cameraStreamPromise;

  _cameraStreamPromise = navigator.mediaDevices.getUserMedia({
    video: { facingMode: { ideal: "environment" }, width: { ideal: 1920 }, height: { ideal: 1080 } },
    audio: false
  }).then(function(stream) {
    _cameraStream = stream;
    var camVideo    = document.getElementById("cam-video");
    var finderVideo = document.getElementById("finder-video");
    if (camVideo)    camVideo.srcObject    = stream;
    if (finderVideo) finderVideo.srcObject = stream;
    return stream;
  }).catch(function(err) {
    // Mobile/ngrok: fall back to any camera if rear camera isn't available.
    console.warn("[Camera] environment camera failed, trying default:", err);
    return navigator.mediaDevices.getUserMedia({ video: true, audio: false }).then(function(stream) {
      _cameraStream = stream;
      var camVideo    = document.getElementById("cam-video");
      var finderVideo = document.getElementById("finder-video");
      if (camVideo)    camVideo.srcObject    = stream;
      if (finderVideo) finderVideo.srcObject = stream;
      return stream;
    });
  }).catch(function(err) {
    console.error("[Camera] getUserMedia failed — camera permission denied or unavailable:", err);
    // Camera failure is NOT a backend failure — leave health badge alone.
    _cameraStreamPromise = null;
    return null;
  });

  return _cameraStreamPromise;
}

// Grabs the current video frame as a JPEG Blob, or null if the video
// isn't ready yet (e.g. permission still pending).
//
// Downscales to maxSide before encoding: phones/webcams often report
// 1920x1080 or higher, but the backend only ever runs models at ~640px
// (YOLO imgsz=640/480, BLIP resizes to ~384px) and itself caps incoming
// frames at 960px. Uploading full native resolution just makes every
// request slower — bigger JPEG to encode client-side, more bytes to send
// over the network (this matters a lot over ngrok/mobile), and more to
// decode server-side — for detail the models never use. This is a real
// speedup with no detection-quality cost.
function captureFrameBlob(videoEl, quality, maxSide) {
  return new Promise(function(resolve) {
    if (!videoEl || !videoEl.videoWidth) { resolve(null); return; }
    var srcW = videoEl.videoWidth, srcH = videoEl.videoHeight;
    var cap  = maxSide || 640;
    var scale = Math.min(1, cap / Math.max(srcW, srcH));
    var outW = Math.round(srcW * scale);
    var outH = Math.round(srcH * scale);

    var canvas = document.getElementById("cam-canvas") || document.createElement("canvas");
    canvas.width  = outW;
    canvas.height = outH;
    var ctx = canvas.getContext("2d");
    ctx.imageSmoothingEnabled = true;
    ctx.imageSmoothingQuality = "high";
    ctx.drawImage(videoEl, 0, 0, outW, outH);
    canvas.toBlob(function(blob) { resolve(blob); }, "image/jpeg", quality || 0.7);
  });
}

function captureOcrSnapshot(videoEl) {
  return new Promise(function(resolve) {
    if (!videoEl || !videoEl.videoWidth) { resolve(null); return; }
    var srcW = videoEl.videoWidth, srcH = videoEl.videoHeight;
    var scale = Math.min(1, 1920 / Math.max(srcW, srcH));
    var outW = Math.round(srcW * scale);
    var outH = Math.round(srcH * scale);
    var canvas = document.createElement("canvas");
    canvas.width = outW;
    canvas.height = outH;
    var ctx = canvas.getContext("2d");
    ctx.imageSmoothingEnabled = true;
    ctx.imageSmoothingQuality = "high";
    ctx.drawImage(videoEl, 0, 0, outW, outH);
    var sw = Math.min(outW, 180), sh = Math.min(outH, 180);
    var sample = ctx.getImageData(0, 0, sw, sh).data;
    var mean = 0, n = 0;
    for (var i = 0; i < sample.length; i += 4) {
      mean += 0.299 * sample[i] + 0.587 * sample[i + 1] + 0.114 * sample[i + 2];
      n++;
    }
    mean = n ? mean / n : 0;
    var variance = 0;
    for (var j = 0; j < sample.length; j += 4) {
      var g = 0.299 * sample[j] + 0.587 * sample[j + 1] + 0.114 * sample[j + 2] - mean;
      variance += g * g;
    }
    canvas.toBlob(function(blob) {
      resolve({ blob: blob, sharpness: n ? variance / n : 0 });
    }, "image/jpeg", 0.97);
  });
}

function postOcrFrame(url, videoEl) {
  return captureOcrSnapshot(videoEl).then(function(first) {
    return new Promise(function(resolve) { setTimeout(resolve, 280); }).then(function() {
      return captureOcrSnapshot(videoEl).then(function(second) {
        var picked = first;
        if (second && (!first || second.sharpness > (first.sharpness || 0))) picked = second;
        if (!picked || !picked.blob) return null;
        var formData = new FormData();
        formData.append("frame", picked.blob, "frame.jpg");
        return fetch(apiUrl(url), { method: "POST", body: formData }).then(function(res) {
          if (!res.ok) throw new Error(url + " returned " + res.status);
          return res.json();
        });
      });
    });
  });
}

// Captures a frame from the given <video> element and POSTs it to the
// given backend endpoint as multipart/form-data (field name "frame"),
// exactly what /detect, /read-text, and /recognize-currency now expect.
function postFrameTo(url, videoEl, extraFields, quality, maxSide) {
  return captureFrameBlob(videoEl, quality, maxSide).then(function(blob) {
    if (!blob) return null;
    var formData = new FormData();
    formData.append("frame", blob, "frame.jpg");
    if (extraFields) {
      Object.keys(extraFields).forEach(function(key) {
        formData.append(key, extraFields[key]);
      });
    }
    return fetch(apiUrl(url), { method: "POST", body: formData }).then(function(res) {
      if (!res.ok) throw new Error(url + " returned " + res.status);
      return res.json();
    });
  });
}

var _detectIntervalId = null;

function startDetection() {
  if (_detectIntervalId) return; // already running — don't stack a second interval

  startBackendHealthCheck();
  ensureCameraStream();

  _detectIntervalId = setInterval(function() {
    // Live "person/step/etc detected" alerts pause during a text/currency
    // scan so they don't talk over the scan result.
    if (_detectionPaused) return;

    // Skip this tick if the previous request hasn't returned yet, so polls
    // never pile up on a slow connection.
    if (_detectFetchInFlight) return;
    _detectFetchInFlight = true;

    var camVideo = document.getElementById("cam-video");
    var captureTs = Date.now();
    postFrameTo("/detect", camVideo, null, 0.65, 480)
      .then(function(data) {
        _detectFetchInFlight = false;
        if (!data) return; // camera not ready yet this tick — try again next interval
        // Do not drive the health badge from /detect — only /ping does that.

        var detections = (data.detections || []).slice();

        // Backend now sorts detections by urgency (object type + distance)
        // via rank_detections() in app5.py, so trust that order rather than
        // re-sorting by raw confidence here — confidence alone doesn't tell
        // you what's actually dangerous (e.g. a distant sign vs a close car).

        if (detections.length > 0) {
          var top = detections[0];
          var topLabel = top.label || String(top);
          var topDist  = top.distance_m != null ? top.distance_m : null;

          function fmtDist(d) {
            if (d == null) return t("unknown-distance");
            var unit = (currentLang === "hi" || currentLang === "mr") ? "मी" : "m";
            return d + " " + unit;
          }

          // Speak up to 3 ranked hazards, most urgent first, instead of
          // only ever announcing the single top detection.
          var MAX_ANNOUNCE = 3;
          var toAnnounce = detections.slice(0, MAX_ANNOUNCE);

          // UI now shows one card per simultaneous detection (up to
          // MAX_ANNOUNCE), not just the single most urgent one.
          renderLiveAlerts(toAnnounce, fmtDist);

          // Build a combined key so we only re-announce when the actual
          // set of nearby hazards changes (not just frame-to-frame noise).
          var combinedKey = toAnnounce.map(function(d) { return d.label; }).join("+");

          var now = Date.now();
          var changed = combinedKey !== _lastSpokenLabel;
          // Only announce when nothing is currently being spoken. This
          // means a new detection (or combined set of detections) never
          // interrupts an announcement in progress -- it waits until the
          // current one finishes, then speaks the latest state.
          var speechBusy = ttsBusy || (window.speechSynthesis && window.speechSynthesis.speaking);
          // A response that took a long time to come back likely no longer
          // matches what's actually in front of the camera right now (the
          // user may have already turned or moved on) — skip narrating it
          // so the app doesn't announce a hazard that's already behind you.
          var tooStaleToSpeak = (now - captureTs) > 3000;
          // Previously this also re-fired on a plain 4s timeout even when
          // the detected set hadn't changed (`changed || staleEnough`),
          // which is what made the same object get announced again and
          // again every ~4s while just standing in front of it. Now it
          // only speaks when the set of nearby hazards actually changes.
          if (window.voiceUnlocked && !speechBusy && !tooStaleToSpeak && changed) {
            // The backend already builds a fully localized sentence per
            // detection (see build_message() in app1.py, using whatever
            // language was last set via POST /settings/language), so we
            // speak that directly instead of re-building an English-only
            // "Label detected" string here. Falls back to a client-side
            // translation if an older backend response has no `message`.
            var spoken = toAnnounce.map(function(det) {
              if (det.message) return det.message;
              var dist = det.distance_m != null ? " " + fmtDist(det.distance_m) : "";
              var pos  = det.position ? ", " + translatePosition(det.position) : "";
              var label = translateObjLabel(det.label);
              label = label.charAt(0).toUpperCase() + label.slice(1);
              return label + " " + t("detected-suffix") + dist + pos;
            }).join(". ");
            speakQueue(spoken);
            _lastSpokenLabel = combinedKey;
            _lastSpokenAt = now;
          }

          if (window.dbLogDetectedObject) {
            window.dbLogDetectedObject(topLabel, topDist, true)
              .catch(function(err) { console.error("Error logging detection:", err); });
          }
        } else {
          _lastSpokenLabel = null;
          renderLiveAlerts([], null);
        }
      })
      .catch(function(err) {
        _detectFetchInFlight = false;
        // Slow/failed detect must not flip the badge — health uses /ping only.
        console.log("Detect request failed:", err);
      });
  }, 550); // poll ~1.8×/s — smaller frames + lighter backend keep latency low
            // without stacking requests (_detectFetchInFlight still guards)
}

// Stops the /detect polling loop entirely (not just pausing announcements —
// see _detectionPaused, used for temporary in-Home scans). Called when the
// user navigates away from the Home screen, since object detection and
// scene description should only run while Home is actually visible.
function stopDetection() {
  if (_detectIntervalId) {
    clearInterval(_detectIntervalId);
    _detectIntervalId = null;
  }
  _detectFetchInFlight = false;
  renderLiveAlerts([], null);
}

