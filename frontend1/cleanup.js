// cleanup.js
// Deletes all Firestore records older than 7 days.
//
// NOTE: Rewritten to match your ACTUAL database structure, which is flat
// top-level collections (not date-keyed subcollections like the first
// version assumed). Filtering is done on each collection's timestamp
// field rather than `date_key`, since date_key isn't reliably present
// on every document (confirmed via your detectedObjects screenshot).
//
// IMPORTANT: Double-check the field names below for `detections`,
// `sosContact`, and `sosEvents` — those collections aren't in the
// database.js you originally shared, so I'm guessing based on naming
// convention. Open one document of each in the Firebase console and
// confirm the timestamp field name matches, then adjust COLLECTIONS
// below if needed.
//
// IMPORTANT — Firestore index:
//   Each collection query below needs a single-field index on its
//   timestamp field. Firestore auto-creates these by default for
//   top-level collections, so this should work out of the box. If you
//   get an error with a link to create an index, just click it.
//
// IMPORTANT — Security rules:
//   This runs client-side, so your Firestore rules must allow `delete`
//   on these collections, or every batch.commit() below will fail.
//   Check the console for "Missing or insufficient permissions" if
//   deletes still don't work.

import { db } from "./firebase.js";
import {
  collection,
  query,
  where,
  getDocs,
  writeBatch,
  Timestamp
} from "https://www.gstatic.com/firebasejs/10.12.0/firebase-firestore.js";

const RETENTION_DAYS = 7;
const BATCH_LIMIT = 500; // Firestore max writes per batch

// Every collection to clean up, and the timestamp field that marks
// when each document was created. Edit this list to match your data.
const COLLECTIONS = [
  { name: "users",           field: "created_at" },
  { name: "places",          field: "created_at" },
  { name: "history",         field: "visited_at" },
  { name: "sessions",        field: "started_at" },
  { name: "transportLog",    field: "created_at" },
  { name: "detectedObjects", field: "detected_at" },
  { name: "detections",      field: "detected_at" },   // ⚠️ verify this field name
  { name: "sosContact",      field: "created_at" },    // ⚠️ verify this field name
  { name: "sosEvents",       field: "created_at" }      // ⚠️ verify this field name
];

/* ===================== HELPERS ===================== */

function getCutoffTimestamp() {
  const cutoff = new Date();
  cutoff.setDate(cutoff.getDate() - RETENTION_DAYS);
  return Timestamp.fromDate(cutoff);
}

// Deletes an array of doc refs in chunks of 500 (Firestore batch limit)
async function batchDelete(docs) {
  let deletedCount = 0;

  for (let i = 0; i < docs.length; i += BATCH_LIMIT) {
    const chunk = docs.slice(i, i + BATCH_LIMIT);
    const batch = writeBatch(db);
    chunk.forEach((d) => batch.delete(d.ref));
    await batch.commit();
    deletedCount += chunk.length;
  }

  return deletedCount;
}

async function cleanupCollection(collectionName, timestampField, cutoffTimestamp) {
  try {
    const q = query(
      collection(db, collectionName),
      where(timestampField, "<", cutoffTimestamp)
    );
    const snapshot = await getDocs(q);

    if (snapshot.empty) {
      console.log(`[cleanup] ${collectionName}: nothing to delete`);
      return 0;
    }

    const deleted = await batchDelete(snapshot.docs);
    console.log(`[cleanup] ${collectionName}: deleted ${deleted} record(s)`);
    return deleted;
  } catch (error) {
    console.error(`[cleanup] ${collectionName}: FAILED —`, error.message);
    return 0;
  }
}

/* ===================== MAIN ENTRY POINT ===================== */

export async function deleteOldRecords() {
  const cutoffTimestamp = getCutoffTimestamp();
  console.log(`[cleanup] Running cleanup — deleting records older than ${cutoffTimestamp.toDate()}`);

  const results = await Promise.all(
    COLLECTIONS.map((c) => cleanupCollection(c.name, c.field, cutoffTimestamp))
  );

  const total = results.reduce((sum, n) => sum + n, 0);
  console.log(`[cleanup] Done. Total records deleted: ${total}`);
  return total;
}

/* ===================== OPTIONAL: AUTO-RUN ON APP LOAD ===================== */

export function scheduleDailyCleanup() {
  deleteOldRecords().catch((err) => console.error("[cleanup] Failed:", err));

  setInterval(() => {
    deleteOldRecords().catch((err) => console.error("[cleanup] Failed:", err));
  }, 24 * 60 * 60 * 1000);
}