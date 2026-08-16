import { db } from "./firebase.js";
import {
  createUser,
  startSession,
  endSession,
  addPlace,
  getAllPlaces,
  addHistory,
  logDetectedObject
} from "./database.js";
import { scheduleDailyCleanup } from "./cleanup.js";

// Runs cleanup once immediately, then every 24 hours while the app stays open
scheduleDailyCleanup();

const FLASK_URL = "http://127.0.0.1:5000";

let userId = null;
let sessionId = null;
let currentPlaceId = null;
let navigationStartTime = null;
let detectionInterval = null;


/* ===================== STEP 1: ENTER NAME → AUTO START ===================== */
document.getElementById("startBtn").addEventListener("click", async () => {
  const name = document.getElementById("userName").value.trim();
  if (!name) { alert("Please enter your name!"); return; }

  try {
    // 1. Create user in Firestore
    userId = await createUser(name);
    sessionStorage.setItem("userId", userId);

    // 2. Start a session immediately (no place yet, set later)
    sessionId = await startSession(null);
    sessionStorage.setItem("sessionId", sessionId);

    navigationStartTime = Date.now();

    console.log("User created:", userId, "Session started:", sessionId);

    // Update UI
    document.getElementById("nameSection").style.display = "none";
    document.getElementById("navigationSection").style.display = "block";
    document.getElementById("greeting").textContent = `Hello, ${name}!`;

    speak(`Welcome ${name}. Where would you like to go?`);

  } catch (error) {
    console.error("Error starting navigation:", error);
    alert("Something went wrong starting navigation. Check console.");
  }
});


/* ===================== STEP 2: USER TYPES DESTINATION ===================== */
document.getElementById("destinationBtn").addEventListener("click", async () => {
  const placeName = document.getElementById("destinationInput").value.trim();
  if (!placeName) { alert("Please enter a destination!"); return; }

  try {
    // Check if place already exists, otherwise create it
    const allPlaces = await getAllPlaces();
    let existingPlace = allPlaces.find(p => p.place_name.toLowerCase() === placeName.toLowerCase());

    if (existingPlace) {
      currentPlaceId = existingPlace.id;
    } else {
      // No lat/lng yet? Use placeholders or get from geolocation
      currentPlaceId = await addPlace(placeName, 0, 0, "destination", "");
    }

    sessionStorage.setItem("currentPlaceId", currentPlaceId);
    console.log("Destination set:", currentPlaceId);

    speak(`Navigating to ${placeName}`);

    // Start continuous obstacle detection loop
    startDetectionLoop();

  } catch (error) {
    console.error("Error setting destination:", error);
  }
});


/* ===================== STEP 3: CONTINUOUS YOLO DETECTION LOOP ===================== */
function startDetectionLoop() {
  if (detectionInterval) return; // already running

  detectionInterval = setInterval(async () => {
    try {
      const response = await fetch(`${FLASK_URL}/detect`);
      const data = await response.json();

      if (data.detections && data.detections.length > 0) {
        for (const label of data.detections) {
          // Log EVERY detection to Firestore
          await logDetectedObject(label, 1.5, true); // distance is placeholder unless YOLO gives it
        }
        speak(`Detected: ${data.detections.join(", ")}`);
      }
    } catch (error) {
      console.error("Detection loop error:", error);
    }
  }, 4000); // every 4 seconds — adjust as needed
}

function stopDetectionLoop() {
  clearInterval(detectionInterval);
  detectionInterval = null;
}


/* ===================== STEP 4: END NAVIGATION ===================== */
document.getElementById("endNavBtn").addEventListener("click", async () => {
  try {
    stopDetectionLoop();

    const durationSeconds = Math.floor((Date.now() - navigationStartTime) / 1000);

    // Save history record
    await addHistory(
      userId,
      currentPlaceId,
      "walking",
      durationSeconds,
      0,                  // distance — fill in if you calculate it
      "route info here",
      true
    );

    // End the session
    await endSession(sessionId, currentPlaceId);

    speak("Navigation ended. History saved.");
    console.log("Navigation ended and saved.");

  } catch (error) {
    console.error("Error ending navigation:", error);
  }
});


/* ===================== TEXT TO SPEECH ===================== */
function speak(text) {
  const speech = new SpeechSynthesisUtterance(text);
  speech.lang = "en-US";
  window.speechSynthesis.speak(speech);
}