(async function () {
  "use strict";
  const $ = (s) => document.querySelector(s);
  const { api, esc, fmt, toast } = App;
  const QUEUE_KEY = "sigap_offline_queue";
  const SITE_KEY = "sigap_selected_site";
  const REJECTED_KEY = "sigap_rejected";

  if ("serviceWorker" in navigator) navigator.serviceWorker.register("/sw.js").catch(() => {});

  const read = (key, fallback) => {
    try { return JSON.parse(localStorage.getItem(key)) ?? fallback; } catch (_e) { return fallback; }
  };

  // Offline: pakai identitas terakhir. Server tetap memeriksa sesi saat data dikirim.
  let user;
  try {
    user = await api("/auth/me");
    localStorage.setItem("sigap_user", JSON.stringify(user));
  } catch (err) {
    user = !err.status || err.status >= 500 ? read("sigap_user", null) : null;
    if (!user) return location.replace("/login.html");
  }
  $("#user-name").textContent = user.name.split(" ")[0];
  $("#logout").addEventListener("click", App.logout);
  App.profilePhoto($("#avatar"), user.name);
  $("#head-art").innerHTML = Scene.city();

  async function loadSites() {
    let sites;
    try {
      sites = (await api("/sites")).items.filter((s) => s.type !== "TPA");
      localStorage.setItem("sigap_sites", JSON.stringify(sites));
    } catch (_e) {
      sites = read("sigap_sites", []);
    }
    $("#site").innerHTML = sites.map((s) => `<option value="${esc(s.id)}">${esc(s.name)}</option>`).join("");
    const saved = localStorage.getItem(SITE_KEY);
    if (sites.some((s) => s.id === saved)) $("#site").value = saved;
  }
  $("#site").addEventListener("change", (e) => localStorage.setItem(SITE_KEY, e.target.value));

  const row = (state, name, detail, weight) =>
    `<li class="${esc(state)}"><span>${esc(name)}<small>${esc(detail)}</small></span><b>${fmt(weight, 1)} kg</b></li>`;

  async function loadHistory() {
    // Antrean yang ditolak server tetap terlihat agar petugas bisa mengulang input.
    const rejected = read(REJECTED_KEY, []).map((r) => row("ditolak", r.siteId, r.reason, r.weight)).join("");
    try {
      const items = (await api("/entries?limit=100")).items.filter((e) => e.source === "manual").slice(0, 5);
      $("#history").innerHTML = rejected + items.map((e) => row(e.status, e.site_name, `${e.category} · ${e.status}`, e.weight_kg)).join("") || "<li>Belum ada setoran.</li>";
    } catch (_e) {
      $("#history").innerHTML = rejected + "<li>Riwayat tampil saat online.</li>";
    }
  }

  const getQueue = () => read(QUEUE_KEY, []);
  function setQueue(queue) {
    localStorage.setItem(QUEUE_KEY, JSON.stringify(queue));
    $("#flush").hidden = !queue.length;
    $("#flush").textContent = `Kirim ${queue.length} antrean`;
  }

  function net() {
    $("#net").textContent = navigator.onLine ? "Online" : "Offline, setoran disimpan di ponsel";
  }

  // Perkecil foto agar muat di antrean offline dan hemat kuota.
  async function shrink(file) {
    try {
      const bitmap = await createImageBitmap(file);
      const scale = Math.min(1, 1280 / Math.max(bitmap.width, bitmap.height));
      const canvas = document.createElement("canvas");
      canvas.width = Math.round(bitmap.width * scale);
      canvas.height = Math.round(bitmap.height * scale);
      canvas.getContext("2d").drawImage(bitmap, 0, 0, canvas.width, canvas.height);
      return canvas.toDataURL("image/jpeg", 0.72);
    } catch (_e) {
      return new Promise((resolve, reject) => {
        const reader = new FileReader();
        reader.onload = () => resolve(reader.result);
        reader.onerror = reject;
        reader.readAsDataURL(file);
      });
    }
  }

  async function send(item) {
    const blob = await (await fetch(item.photo)).blob();
    const form = new FormData();
    form.append("site_id", item.siteId);
    form.append("category", item.category);
    form.append("weight_kg", String(item.weight));
    form.append("photo", blob, blob.type === "image/jpeg" ? "bukti.jpg" : item.filename);
    return api("/entries", { method: "POST", body: form });
  }

  // Layak dicoba lagi: jaringan putus, sesi habis, atau server bermasalah.
  const retryable = (err) => !err.status || err.status === 401 || err.status >= 500;

  let flushing = false;
  async function flush() {
    if (flushing || !navigator.onLine) return;
    flushing = true;
    let sent = 0, problem = "";
    for (const item of getQueue()) {
      let reason = "";
      try {
        const res = await send(item);
        if (res.status === "ditolak") reason = res.reason;
        else sent++;
      } catch (err) {
        if (retryable(err)) {
          problem = err.status === 401 ? "Sesi habis. Masuk ulang agar antrean terkirim." : err.message;
          break;
        }
        reason = err.message;
      }
      if (reason) {
        problem = "Ada setoran ditolak, lihat daftar di bawah.";
        const note = { siteId: item.siteId, weight: item.weight, reason };
        localStorage.setItem(REJECTED_KEY, JSON.stringify([note, ...read(REJECTED_KEY, [])].slice(0, 5)));
      }
      setQueue(getQueue().filter((q) => q.id !== item.id));
    }
    flushing = false;
    if (sent) toast(`${sent} antrean terkirim.`);
    if (problem) toast(problem, true);
    loadHistory();
  }

  function show(status, text) {
    const box = $("#result");
    box.className = "result " + status;
    box.textContent = text;
    box.hidden = false;
  }

  function resetPhoto() {
    $("#preview").hidden = true;
    URL.revokeObjectURL($("#preview").src);
    $("#photo-text").textContent = "Ambil foto bukti";
  }
  $("#photo").addEventListener("change", (e) => {
    const file = e.target.files[0];
    if (!file) return resetPhoto();
    $("#preview").src = URL.createObjectURL(file);
    $("#preview").hidden = false;
    $("#photo-text").textContent = "Ganti foto";
  });

  $("#entry").addEventListener("submit", async (e) => {
    e.preventDefault();
    const file = $("#photo").files[0];
    const weight = parseFloat($("#weight").value);
    if (!$("#site").value) return show("ditolak", "Daftar titik belum termuat.");
    if (!(weight > 0)) return show("ditolak", "Isi berat dalam kg.");
    if (!file) return show("ditolak", "Foto bukti wajib.");

    $("#send").disabled = true;
    const item = { id: Date.now(), siteId: $("#site").value, category: new FormData(e.target).get("category"), weight, filename: file.name, photo: "" };
    let done = false;
    try {
      item.photo = await shrink(file);
      const res = await send(item);
      show(res.status, res.status === "valid" ? `Tercatat: ${fmt(res.weight_kg, 1)} kg` : res.reason);
      done = true;
      loadHistory();
    } catch (err) {
      if (!retryable(err)) {
        show("ditolak", err.message);
      } else {
        try {
          setQueue([...getQueue(), item]);
          show("ditandai", err.status === 401 ? "Sesi habis. Disimpan di antrean, silakan masuk ulang." : "Disimpan di antrean, terkirim saat online.");
          done = true;
        } catch (_quota) {
          show("ditolak", "Memori antrean penuh. Kirim antrean lama dulu.");
        }
      }
    }
    if (done) {
      $("#weight").value = "";
      $("#photo").value = "";
      resetPhoto();
    }
    $("#send").disabled = false;
  });

  $("#flush").addEventListener("click", flush);
  addEventListener("online", () => { net(); flush(); });
  addEventListener("offline", net);
  net();
  setQueue(getQueue().map((q, i) => ({ id: q.id ?? i + 1, photo: q.photo ?? q.photoDataUrl, siteId: q.siteId, category: q.category, weight: q.weight ?? q.weightKg, filename: q.filename })));
  await loadSites();
  loadHistory();
  flush();
})();
