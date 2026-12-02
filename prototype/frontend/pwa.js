let selectedCategory = "organik";
const QUEUE_KEY = "sigap_offline_queue";
const SITE_KEY = "sigap_selected_site";

if ("serviceWorker" in navigator) {
  navigator.serviceWorker.register("/sw.js").catch(() => {});
}

document.querySelectorAll(".cat-btn").forEach((btn) => {
  btn.addEventListener("click", () => {
    document.querySelectorAll(".cat-btn").forEach((b) => b.classList.remove("selected"));
    btn.classList.add("selected");
    selectedCategory = btn.dataset.cat;
  });
});

function getQueue() {
  try {
    return JSON.parse(localStorage.getItem(QUEUE_KEY) || "[]");
  } catch {
    return [];
  }
}

function setQueue(q) {
  localStorage.setItem(QUEUE_KEY, JSON.stringify(q));
  document.getElementById("queue-badge").textContent = `Antrean: ${q.length}`;
}

function updateNetStatus() {
  document.getElementById("net-status").textContent = navigator.onLine
    ? "Status: Online"
    : "Status: Offline (data akan diantrekan)";
}

window.addEventListener("online", () => {
  updateNetStatus();
  flushQueue();
});
window.addEventListener("offline", updateNetStatus);

async function loadSites() {
  const sel = document.getElementById("pwa-site");
  try {
    const res = await fetch("/api/sites");
    const data = await res.json();
    const manualSites = (data.items || []).filter((s) => s.type !== "TPA");
    sel.innerHTML = manualSites
      .map((s) => `<option value="${s.id}">${s.name} (${s.kelurahan})</option>`)
      .join("");
    const saved = localStorage.getItem(SITE_KEY);
    if (saved) sel.value = saved;
  } catch {
    sel.innerHTML = `<option value="TPS-KEL-01">TPS Klaster A</option>`;
  }
  sel.addEventListener("change", () => localStorage.setItem(SITE_KEY, sel.value));
}

function showResult(status, text) {
  const box = document.getElementById("pwa-result");
  box.className = `result-box ${status}`;
  box.textContent = text;
  box.classList.remove("hidden");
}

function fileToDataUrl(file) {
  return new Promise((resolve, reject) => {
    const reader = new FileReader();
    reader.onload = () => resolve(reader.result);
    reader.onerror = reject;
    reader.readAsDataURL(file);
  });
}

function dataUrlToBlob(dataUrl) {
  const [meta, b64] = dataUrl.split(",");
  const mime = meta.match(/:(.*?);/)[1];
  const bin = atob(b64);
  const arr = new Uint8Array(bin.length);
  for (let i = 0; i < bin.length; i++) arr[i] = bin.charCodeAt(i);
  return new Blob([arr], { type: mime });
}

async function sendFormData(siteId, category, weightKg, blob, filename) {
  const fd = new FormData();
  fd.append("site_id", siteId);
  fd.append("category", category);
  fd.append("weight_kg", String(weightKg));
  fd.append("photo", blob, filename || "bukti.jpg");
  const res = await fetch("/api/entries", { method: "POST", body: fd });
  const body = await res.json();
  if (!res.ok) throw new Error(body.detail || "Gagal mengirim");
  return body;
}

async function flushQueue() {
  const q = getQueue();
  if (!q.length || !navigator.onLine) return;
  const remaining = [];
  for (const item of q) {
    try {
      const blob = dataUrlToBlob(item.photoDataUrl);
      await sendFormData(item.siteId, item.category, item.weightKg, blob, item.filename);
    } catch {
      remaining.push(item);
    }
  }
  setQueue(remaining);
  if (remaining.length < q.length) {
    showResult("valid", "Antrean offline berhasil disinkronkan ke server.");
  }
}

document.getElementById("pwa-submit").addEventListener("click", async () => {
  const siteId = document.getElementById("pwa-site").value;
  const weightKg = parseFloat(document.getElementById("pwa-weight").value);
  const photoInput = document.getElementById("pwa-photo");
  const file = photoInput.files && photoInput.files[0];

  if (!file) {
    showResult("ditolak", "Foto bukti wajib diunggah sebelum mengirim.");
    return;
  }
  if (Number.isNaN(weightKg)) {
    showResult("ditolak", "Masukkan bobot sampah dalam satuan kg.");
    return;
  }

  try {
    const res = await sendFormData(siteId, selectedCategory, weightKg, file, file.name);
    showResult(
      res.status,
      `Status: ${res.status.toUpperCase()} — ${res.reason} (${res.weight_kg} kg)`
    );
    document.getElementById("pwa-weight").value = "";
    photoInput.value = "";
  } catch (err) {
    if (!navigator.onLine || err instanceof TypeError) {
      const dataUrl = await fileToDataUrl(file);
      const q = getQueue();
      q.push({
        siteId,
        category: selectedCategory,
        weightKg,
        photoDataUrl: dataUrl,
        filename: file.name,
      });
      setQueue(q);
      showResult("ditandai", "Koneksi terputus — entri disimpan di antrean offline.");
    } else {
      showResult("ditolak", err.message);
    }
  }
});

updateNetStatus();
setQueue(getQueue());
loadSites();
