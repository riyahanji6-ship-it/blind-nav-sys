
import { initializeApp } from "https://www.gstatic.com/firebasejs/10.7.0/firebase-app.js";

import {
  getFirestore,
  collection,
  addDoc,
  doc,
  getDoc,
  getDocs,
  setDoc,
  updateDoc,
  query,
  where,
  serverTimestamp
} from "https://www.gstatic.com/firebasejs/10.7.0/firebase-firestore.js";

import {
  getAuth,
  signInAnonymously,
  onAuthStateChanged
} from "https://www.gstatic.com/firebasejs/10.7.0/firebase-auth.js";


/* ===================== FIREBASE CONFIG ===================== */

const firebaseConfig = {
  apiKey: "AIzaSyCT-jT95VPkdaFfjhOyQGxzAJ_NcxK4F8c",
  authDomain: "blind-nav-80e78.firebaseapp.com",
  databaseURL: "https://blind-nav-80e78-default-rtdb.firebaseio.com",
  projectId: "blind-nav-80e78",
  storageBucket: "blind-nav-80e78.firebasestorage.app",
  messagingSenderId: "529352002356",
  appId: "1:529352002356:web:75562418ef91672c42f361",
  measurementId: "G-549K7KLEB3"
};

const app = initializeApp(firebaseConfig);

const db = getFirestore(app);
const auth = getAuth(app);


/* ===================== ANONYMOUS AUTHENTICATION ===================== */

// Automatically authenticate users without displaying a login screen.

const authReady = new Promise((resolve, reject) => {

  const unsubscribe = onAuthStateChanged(
    auth,
    async (user) => {

      unsubscribe();

      if (user) {
        resolve(user);
        return;
      }

      try {
        const credential = await signInAnonymously(auth);
        resolve(credential.user);

      } catch (error) {
        console.error("Anonymous authentication failed:", error);
        reject(error);
      }
    },
    (error) => {
      unsubscribe();
      reject(error);
    }
  );

});

async function getCurrentUser() {
  const user = await authReady;

  if (!user) {
    throw new Error("User authentication is required.");
  }

  return user;
}

// Optional global access for other application code.
window.walkAssistAuthReady = authReady;

window.getWalkAssistUID = async function() {
  const user = await getCurrentUser();
  return user.uid;
};


/* ===================== USERS ===================== */

window.dbCreateUser = async function(name) {

  const user = await getCurrentUser();

  const userRef = doc(db, "users", user.uid);
  const existingUser = await getDoc(userRef);

  if (existingUser.exists()) {

    await updateDoc(userRef, {
      name: name,
      last_seen: serverTimestamp()
    });

  } else {

    await setDoc(userRef, {
      uid: user.uid,
      name: name,
      created_at: serverTimestamp()
    });

  }

  return user.uid;
};


/* ===================== PLACES ===================== */

// Place creation should be performed by a trusted administrator.
// Public website users can read approved places.

window.dbAddPlace = async function(
  placeName,
  latitude,
  longitude,
  placeType,
  address
) {

  await getCurrentUser();

  const docRef = await addDoc(collection(db, "places"), {
    place_name: placeName,
    latitude: latitude,
    longitude: longitude,
    place_type: placeType,
    address: address
  });

  return docRef.id;
};


window.dbGetAllPlaces = async function() {

  await getCurrentUser();

  const snapshot = await getDocs(collection(db, "places"));

  return snapshot.docs.map(d => ({
    id: d.id,
    ...d.data()
  }));
};


/* ===================== HISTORY ===================== */

window.dbAddHistory = async function(
  userId,
  placeId,
  travelMode,
  duration,
  distance,
  routeTaken,
  audioGuidanceUsed
) {

  const user = await getCurrentUser();

  const docRef = await addDoc(collection(db, "history"), {

    user_id: user.uid,
    place_id: placeId,

    visited_at: serverTimestamp(),
    travel_mode: travelMode,
    duration: duration,
    distance: distance,
    route_taken: routeTaken,
    audio_guidance_used: audioGuidanceUsed,
    last_visited: serverTimestamp()

  });

  return docRef.id;
};


/* ===================== SESSION ===================== */

window.dbStartSession = async function(startPlaceId) {

  const user = await getCurrentUser();

  const docRef = await addDoc(collection(db, "sessions"), {

    user_id: user.uid,
    started_at: serverTimestamp(),
    ended_at: null,
    start_place_id: startPlaceId || null,
    end_place_id: null

  });

  return docRef.id;
};


window.dbEndSession = async function(sessionId, endPlaceId) {

  if (!sessionId) return;

  await getCurrentUser();

  await updateDoc(doc(db, "sessions", sessionId), {

    ended_at: serverTimestamp(),
    end_place_id: endPlaceId || null

  });
};


/* ===================== DETECTED OBJECT ===================== */

window.dbLogDetectedObject = async function(
  objLabel,
  distanceM,
  wasAlerted
) {

  const user = await getCurrentUser();

  const docRef = await addDoc(collection(db, "detectedObjects"), {

    user_id: user.uid,
    obj_label: objLabel,
    distance_m: distanceM,
    detected_at: serverTimestamp(),
    was_alerted: wasAlerted

  });

  return docRef.id;
};


/* ===================== HAZARD MEMORY ===================== */

window.dbAddHazard = async function(
  locationLat,
  locationLongitude,
  hazardType,
  expiresAt
) {

  const user = await getCurrentUser();

  const docRef = await addDoc(collection(db, "hazardMemory"), {

    user_id: user.uid,
    location_lat: locationLat,
    location_longitude: locationLongitude,
    hazard_type: hazardType,
    is_active: true,
    expires_at: expiresAt

  });

  return docRef.id;
};


/* ===================== TRANSPORT LOG ===================== */

window.dbAddTransportLog = async function(
  vehicleType,
  stopName,
  destination,
  distance
) {

  const user = await getCurrentUser();

  const docRef = await addDoc(collection(db, "transportLog"), {

    user_id: user.uid,
    vehicle_type: vehicleType,
    stop_name: stopName,
    destination: destination,
    distance: distance

  });

  return docRef.id;
};


/* ===================== USER HISTORY ===================== */

window.dbGetUserHistory = async function(userId) {

  const user = await getCurrentUser();

  const q = query(
    collection(db, "history"),
    where("user_id", "==", user.uid)
  );

  const snapshot = await getDocs(q);

  return snapshot.docs.map(d => ({
    id: d.id,
    ...d.data()
  }));
};


/* ===================== GET PLACE ===================== */

window.dbGetPlace = async function(placeId) {

  if (!placeId) return null;

  await getCurrentUser();

  const snap = await getDoc(doc(db, "places", placeId));

  return snap.exists()
    ? { id: placeId, ...snap.data() }
    : null;
};


/* ===================== ALL PLACES MAP ===================== */

window.dbGetAllPlacesMap = async function() {

  await getCurrentUser();

  const snapshot = await getDocs(collection(db, "places"));

  const map = {};

  snapshot.docs.forEach(d => {
    map[d.id] = d.data();
  });

  return map;
};


/* ===================== RECENT DETECTIONS ===================== */

window.dbGetRecentDetections = async function(limitCount) {

  const user = await getCurrentUser();

  const q = query(
    collection(db, "detectedObjects"),
    where("user_id", "==", user.uid)
  );

  const snapshot = await getDocs(q);

  const all = snapshot.docs.map(d => ({
    id: d.id,
    ...d.data()
  }));

  all.sort(function(a, b) {

    const am = a.detected_at && a.detected_at.toMillis
      ? a.detected_at.toMillis()
      : 0;

    const bm = b.detected_at && b.detected_at.toMillis
      ? b.detected_at.toMillis()
      : 0;

    return bm - am;

  });

  return limitCount ? all.slice(0, limitCount) : all;
};


/* ===================== SOS EVENTS ===================== */

window.dbLogSOSEvent = async function(eventData) {

  const user = await getCurrentUser();

  const docRef = await addDoc(collection(db, "sosEvents"), {

    user_id: user.uid,

    timestamp: eventData.timestamp || Date.now(),

    lat: eventData.lat != null ? eventData.lat : null,
    lng: eventData.lng != null ? eventData.lng : null,

    accuracy: eventData.accuracy != null
      ? eventData.accuracy
      : null,

    logged_at: serverTimestamp()

  });

  return docRef.id;
};


/* ===================== SOS CONTACT ===================== */

// Each user has their own SOS contact document.
// Document ID is the authenticated user's UID.

window.dbSaveSosContact = async function(phoneNumber) {

  const user = await getCurrentUser();

  await setDoc(
    doc(db, "sosContact", user.uid),
    {
      user_id: user.uid,
      phone: phoneNumber,
      saved_at: serverTimestamp()
    }
  );

  return user.uid;
};


window.dbGetSosContact = async function() {

  const user = await getCurrentUser();

  const snap = await getDoc(
    doc(db, "sosContact", user.uid)
  );

  return snap.exists() ? snap.data().phone : null;
};


/* ===================== READY ===================== */

authReady.then(user => {

  console.log("WalkAssist Firebase connected.");
  console.log("Anonymous authentication successful.");
  console.log("User UID:", user.uid);

}).catch(error => {

  console.error("WalkAssist Firebase initialization failed:", error);

});
