// database.js
import { db } from "./firebase.js";
import {
  collection,
  addDoc,
  doc,
  setDoc,
  getDoc,
  getDocs,
  updateDoc,
  query,
  where,
  orderBy,
  serverTimestamp,
  Timestamp
} from "https://www.gstatic.com/firebasejs/10.12.0/firebase-firestore.js";

/* ===================== HELPERS ===================== */
// Returns "YYYY-MM-DD" for the current date (local time)
function getDateKey(date = new Date()) {
  const yyyy = date.getFullYear();
  const mm = String(date.getMonth() + 1).padStart(2, "0");
  const dd = String(date.getDate()).padStart(2, "0");
  return `${yyyy}-${mm}-${dd}`;
}

/* ===================== USERS ===================== */
export async function createUser(name) {
  const docRef = await addDoc(collection(db, "users"), {
    name: name,
    created_at: serverTimestamp(),
    date_key: getDateKey()
  });
  return docRef.id; // this is your user_id
}

/* ===================== PLACES ===================== */
export async function addPlace(placeName, latitude, longitude, placeType, address) {
  const docRef = await addDoc(collection(db, "places"), {
    place_name: placeName,
    latitude: latitude,
    longitude: longitude,
    place_type: placeType,
    address: address,
    created_at: serverTimestamp(),
    date_key: getDateKey()
  });
  return docRef.id; // this is your place_id (primary key)
}

export async function getPlace(placeId) {
  const snap = await getDoc(doc(db, "places", placeId));
  return snap.exists() ? snap.data() : null;
}

export async function getAllPlaces() {
  const snapshot = await getDocs(collection(db, "places"));
  return snapshot.docs.map(d => ({ id: d.id, ...d.data() }));
}

/* ===================== HISTORY ===================== */
// Now stored under a date-wise structure:
// history / {date_key} / entries / {auto_id}
export async function addHistory(userId, placeId, travelMode, duration, distance, routeTaken, audioGuidanceUsed) {
  const dateKey = getDateKey();
  const entriesRef = collection(db, "history", dateKey, "entries");

  const docRef = await addDoc(entriesRef, {
    user_id: userId,
    place_id: placeId,       // foreign key -> places
    visited_at: serverTimestamp(),
    date_key: dateKey,
    travel_mode: travelMode,
    duration: duration,
    distance: distance,
    route_taken: routeTaken,
    audio_guidance_used: audioGuidanceUsed, // boolean
    last_visited: serverTimestamp()
  });
  return docRef.id;
}

// Get a user's history for a specific date (defaults to today)
export async function getUserHistoryByDate(userId, dateKey = getDateKey()) {
  const entriesRef = collection(db, "history", dateKey, "entries");
  const q = query(entriesRef, where("user_id", "==", userId));
  const snapshot = await getDocs(q);
  return snapshot.docs.map(d => ({ id: d.id, ...d.data() }));
}

// Get a user's full history across all dates (requires iterating date docs,
// or use a collectionGroup query if you don't want to track dates manually)
export async function getUserHistory(userId) {
  const q = query(
    collectionGroup(db, "entries"),
    where("user_id", "==", userId),
    orderBy("visited_at", "desc")
  );
  const snapshot = await getDocs(q);
  return snapshot.docs.map(d => ({ id: d.id, ...d.data() }));
}

/* ===================== TRANSPORT LOG ===================== */
export async function addTransportLog(vehicleType, stopName, destination, distance) {
  const dateKey = getDateKey();
  const docRef = await addDoc(collection(db, "transportLog"), {
    vehicle_type: vehicleType,
    stop_name: stopName,
    destination: destination,
    distance: distance,
    created_at: serverTimestamp(),
    date_key: dateKey
  });
  return docRef.id;
}

export async function getTransportLogByDate(dateKey = getDateKey()) {
  const q = query(collection(db, "transportLog"), where("date_key", "==", dateKey));
  const snapshot = await getDocs(q);
  return snapshot.docs.map(d => ({ id: d.id, ...d.data() }));
}

/* ===================== HAZARD MEMORY ===================== */
// Stored under: hazardMemory / {date_key} / entries / {auto_id}
export async function addHazard(locationLat, locationLongitude, hazardType, expiresAt) {
  const dateKey = getDateKey();
  const entriesRef = collection(db, "hazardMemory", dateKey, "entries");

  const docRef = await addDoc(entriesRef, {
    location_lat: locationLat,
    location_longitude: locationLongitude,
    hazard_type: hazardType,
    is_active: true,
    created_at: serverTimestamp(),
    date_key: dateKey,
    expires_at: expiresAt
  });
  return docRef.id;
}

export async function getActiveHazards(dateKey = getDateKey()) {
  const entriesRef = collection(db, "hazardMemory", dateKey, "entries");
  const q = query(entriesRef, where("is_active", "==", true));
  const snapshot = await getDocs(q);
  return snapshot.docs.map(d => ({ id: d.id, ...d.data() }));
}

export async function deactivateHazard(dateKey, hazardId) {
  await updateDoc(doc(db, "hazardMemory", dateKey, "entries", hazardId), { is_active: false });
}

/* ===================== SESSION ===================== */
export async function startSession(startPlaceId) {
  const dateKey = getDateKey();
  const docRef = await addDoc(collection(db, "sessions"), {
    started_at: serverTimestamp(),
    date_key: dateKey,
    ended_at: null,
    start_place_id: startPlaceId,
    end_place_id: null
  });
  return docRef.id; // session_id
}

export async function endSession(sessionId, endPlaceId) {
  await updateDoc(doc(db, "sessions", sessionId), {
    ended_at: serverTimestamp(),
    end_place_id: endPlaceId
  });
}

export async function getSessionsByDate(dateKey = getDateKey()) {
  const q = query(collection(db, "sessions"), where("date_key", "==", dateKey));
  const snapshot = await getDocs(q);
  return snapshot.docs.map(d => ({ id: d.id, ...d.data() }));
}

/* ===================== DETECTED OBJECT ===================== */
// Stored under: detectedObjects / {date_key} / entries / {auto_id}
export async function logDetectedObject(objLabel, distanceM, wasAlerted) {
  const dateKey = getDateKey();
  const entriesRef = collection(db, "detectedObjects", dateKey, "entries");

  const docRef = await addDoc(entriesRef, {
    obj_label: objLabel,
    distance_m: distanceM,
    detected_at: serverTimestamp(),
    date_key: dateKey,
    was_alerted: wasAlerted // boolean
  });
  return docRef.id;
}

// Get recent detections for a specific date, ordered by time, limited by count
export async function getRecentDetections(limitCount = 20, dateKey = getDateKey()) {
  const entriesRef = collection(db, "detectedObjects", dateKey, "entries");
  const q = query(entriesRef, orderBy("detected_at", "desc"));
  const snapshot = await getDocs(q);
  return snapshot.docs
    .map(d => ({ id: d.id, ...d.data() }))
    .slice(0, limitCount);
}