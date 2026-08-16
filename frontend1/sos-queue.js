// --------------------------------------------------------------------------
// sos-queue.js — offline-safe SOS event queue for Drishti
// --------------------------------------------------------------------------

let isOnline = navigator.onLine;

window.addEventListener('online', () => {
  isOnline = true;
  if (typeof speak === 'function') speak("Back online. Syncing pending alerts.");
  syncQueuedSOSEvents();
});

window.addEventListener('offline', () => {
  isOnline = false;
  if (typeof speak === 'function') speak("No internet connection. Emergency SMS will still work.");
});

const SOS_DB_NAME = 'drishti_sos_queue';
const SOS_STORE_NAME = 'pending_events';

function openQueueDB() {
  return new Promise((resolve, reject) => {
    const req = indexedDB.open(SOS_DB_NAME, 1);
    req.onupgradeneeded = (e) => {
      const db = e.target.result;
      if (!db.objectStoreNames.contains(SOS_STORE_NAME)) {
        db.createObjectStore(SOS_STORE_NAME, { keyPath: 'id', autoIncrement: true });
      }
    };
    req.onsuccess = () => resolve(req.result);
    req.onerror = () => reject(req.error);
  });
}

async function queueSOSEvent(eventData) {
  const db = await openQueueDB();
  return new Promise((resolve, reject) => {
    const tx = db.transaction(SOS_STORE_NAME, 'readwrite');
    tx.objectStore(SOS_STORE_NAME).add({ ...eventData, queuedAt: Date.now() });
    tx.oncomplete = () => resolve();
    tx.onerror = () => reject(tx.error);
  });
}

async function getQueuedSOSEvents() {
  const db = await openQueueDB();
  return new Promise((resolve, reject) => {
    const tx = db.transaction(SOS_STORE_NAME, 'readonly');
    const req = tx.objectStore(SOS_STORE_NAME).getAll();
    req.onsuccess = () => resolve(req.result);
    req.onerror = () => reject(req.error);
  });
}

async function clearQueuedSOSEvent(id) {
  const db = await openQueueDB();
  return new Promise((resolve, reject) => {
    const tx = db.transaction(SOS_STORE_NAME, 'readwrite');
    tx.objectStore(SOS_STORE_NAME).delete(id);
    tx.oncomplete = () => resolve();
    tx.onerror = () => reject(tx.error);
  });
}

async function syncQueuedSOSEvents() {
  const queued = await getQueuedSOSEvents();
  if (queued.length === 0) return;

  for (const event of queued) {
    try {
      await dbLogSOSEvent({
        timestamp: event.timestamp,
        lat: event.lat,
        lng: event.lng,
        accuracy: event.accuracy
      });
      await clearQueuedSOSEvent(event.id);
    } catch (err) {
      console.error('Sync failed for event', event.id, err);
    }
  }

  if (typeof speak === 'function') {
    speak(`${queued.length} pending emergency log${queued.length > 1 ? 's' : ''} synced.`);
  }
}

window.addEventListener('load', () => {
  if (navigator.onLine) syncQueuedSOSEvents();
});