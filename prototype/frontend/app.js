if ("serviceWorker" in navigator) {
  navigator.serviceWorker.getRegistrations().then((regs) => regs.forEach((r) => r.update())).catch(() => {});
}

let dailyChart = null;
let residuChart = null;
let catChart = null;
let reconChart = null;
let whatIfChart = null;

let activeEntryFilter = "all";
let lastEntriesCache = [];
let settingsLoaded = false;

function fmtNum(val, dec = 2) {
  if (val === null || val === undefined || Number.isNaN(val)) return "-";
  return Number(val).toLocaleString("id-ID", {
    minimumFractionDigits: dec,
    maximumFractionDigits: dec,
  });
}

// Sidebar mobile toggle
const sidebarEl = document.getElementById("sidebar");
const mobileBtn = document.getElementById("mobile-menu-btn");
if (mobileBtn) {
  mobileBtn.addEventListener("click", () => {
    sidebarEl.classList.toggle("open");
  });
}

// Tab switching
document.querySelectorAll(".tab-btn").forEach((btn) => {
  btn.addEventListener("click", () => {
    document.querySelectorAll(".tab-btn").forEach((b) => b.classList.remove("active"));
    document.querySelectorAll(".tab-panel").forEach((p) => p.classList.remove("active"));
    btn.classList.add("active");
    const target = document.getElementById("tab-" + btn.dataset.tab);
    if (target) target.classList.add("active");
    if (window.Sigap3D) {
      window.Sigap3D.setActive(btn.dataset.tab === "mockup3d");
    }
    const titleEl = document.getElementById("topbar-page-title");
    if (titleEl && btn.dataset.title) titleEl.innerHTML = btn.dataset.title;
    sidebarEl.classList.remove("open");
  });
});

// Entry table filter chips
document.querySelectorAll("#entry-filter-bar .filter-chip").forEach((chip) => {
  chip.addEventListener("click", () => {
    document.querySelectorAll("#entry-filter-bar .filter-chip").forEach((c) => c.classList.remove("active"));
    chip.classList.add("active");
    activeEntryFilter = chip.dataset.source;
    renderEntries(lastEntriesCache);
  });
});

async function fetchJson(url, opts) {
  const res = await fetch(url, opts);
  if (!res.ok) throw new Error(await res.text());
  return res.json();
}

async function startReplay(scenario) {
  await fetchJson("/api/sim/replay", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ scenario, speed: 4.0 }),
  });
  refreshAll();
}

async function resetSim() {
  await fetchJson("/api/sim/reset", { method: "POST" });
  refreshAll();
}

function renderSummary(s) {
  document.getElementById("kpi-masuk").textContent = `${fmtNum(s.masuk_hari_ini)} ton`;
  document.getElementById("kpi-progress").textContent = `Progres hari: ${Math.round((s.day_progress || 0) * 100)}% (${s.sim_date})`;
  document.getElementById("kpi-proyeksi").textContent =
    s.proyeksi === null ? "mengumpulkan data" : `${fmtNum(s.proyeksi)} ton`;
  document.getElementById("kpi-kapasitas").textContent = `Kapasitas gasifikasi: ${fmtNum(s.kapasitas, 0)} ton/hari`;
  document.getElementById("kpi-rata2").textContent = `${fmtNum(s.rata2_30)} ton`;
  document.getElementById("kpi-residu").textContent =
    s.residu_proyeksi === null ? `${fmtNum(s.residu_hari_ini)} ton (berjalan)` : `${fmtNum(s.residu_proyeksi)} ton`;
  document.getElementById("kpi-kritis-thresh").textContent = `Ambang KRITIS: ${fmtNum(s.kritis_residu_ton, 0)} ton/hari`;

  const statusCard = document.getElementById("kpi-status-card");
  statusCard.className = `card kpi-card status-card ${s.status}`;
  document.getElementById("kpi-status").textContent = s.status;
  document.getElementById("kpi-obs").textContent = s.observation_mode
    ? "Mode pengamatan: AKTIF (log saja)"
    : "Mode pengamatan: Nonaktif";

  const topChip = document.getElementById("topbar-status-chip");
  topChip.className = `chip chip-status ${s.status}`;
  topChip.textContent = `Status: ${s.status}`;

  const banner = document.getElementById("kritis-banner");
  if (s.status === "KRITIS") {
    banner.classList.remove("hidden");
  } else {
    banner.classList.add("hidden");
  }
}

function renderDailyCharts(items, summary) {
  const labels = items.map((i) => i.sim_date.slice(5));
  const tpaData = items.map((i) => i.tpa_ton);
  const capLine = items.map(() => summary.kapasitas || 1000);
  const avgLine = items.map(() => summary.rata2_30 || 1623.95);
  const residuData = items.map((i) => i.residu_ton);
  const residuColors = residuData.map((v) =>
    v > (summary.kritis_residu_ton || 700) ? "#c62828" : "#dd6b20"
  );

  if (!dailyChart) {
    const ctxDaily = document.getElementById("chart-daily").getContext("2d");
    dailyChart = new Chart(ctxDaily, {
      type: "line",
      data: {
        labels,
        datasets: [
          {
            label: "Masuk TPA (ton/hari)",
            data: tpaData,
            borderColor: "#147a49",
            backgroundColor: "rgba(20, 122, 73, 0.12)",
            fill: true,
            tension: 0.25,
          },
          {
            label: "Rata-rata 30 Hari",
            data: avgLine,
            borderColor: "#d68b15",
            borderDash: [6, 4],
            pointRadius: 0,
          },
          {
            label: "Kapasitas Gasifikasi (1.000 ton)",
            data: capLine,
            borderColor: "#c62828",
            borderDash: [4, 4],
            pointRadius: 0,
          },
        ],
      },
      options: { responsive: true, maintainAspectRatio: false, animation: false },
    });
  } else {
    dailyChart.data.labels = labels;
    dailyChart.data.datasets[0].data = tpaData;
    dailyChart.data.datasets[1].data = avgLine;
    dailyChart.data.datasets[2].data = capLine;
    dailyChart.update("none");
  }

  if (!residuChart) {
    const ctxResidu = document.getElementById("chart-residu").getContext("2d");
    residuChart = new Chart(ctxResidu, {
      type: "bar",
      data: {
        labels,
        datasets: [
          {
            label: "Residu Tertimbun (ton/hari)",
            data: residuData,
            backgroundColor: residuColors,
            borderRadius: 4,
          },
        ],
      },
      options: { responsive: true, maintainAspectRatio: false, animation: false },
    });
  } else {
    residuChart.data.labels = labels;
    residuChart.data.datasets[0].data = residuData;
    residuChart.data.datasets[0].backgroundColor = residuColors;
    residuChart.update("none");
  }

  const totOrg = items.reduce((a, b) => a + b.organik_ton, 0);
  const totAnorg = items.reduce((a, b) => a + b.anorganik_ton, 0);
  const totRes = items.reduce((a, b) => a + b.residu_hulu_ton, 0);
  const catValues = totOrg + totAnorg + totRes > 0 ? [totOrg, totAnorg, totRes] : [60, 20, 20];

  if (!catChart) {
    const ctxCat = document.getElementById("chart-category").getContext("2d");
    catChart = new Chart(ctxCat, {
      type: "doughnut",
      data: {
        labels: ["Organik (~60%)", "Anorganik", "Residu"],
        datasets: [
          {
            data: catValues,
            backgroundColor: ["#147a49", "#18649b", "#6e7f76"],
            borderWidth: 2,
          },
        ],
      },
      options: {
        responsive: true,
        maintainAspectRatio: false,
        animation: false,
        cutout: "66%",
      },
    });
  } else {
    catChart.data.datasets[0].data = catValues;
    catChart.update("none");
  }
}

function renderEntries(items) {
  lastEntriesCache = items;
  const filtered =
    activeEntryFilter === "all"
      ? items
      : items.filter((e) => e.source === activeEntryFilter);

  const tbody = document.getElementById("entries-tbody");
  tbody.innerHTML = filtered.length
    ? filtered
        .slice(0, 14)
        .map(
          (e) => `
          <tr>
            <td>${e.site_name || e.site_id}</td>
            <td><code>${e.source}</code></td>
            <td>${e.category}</td>
            <td class="tabular">${fmtNum(e.weight_kg, 1)}</td>
            <td><span class="pill pill-${e.status}">${e.status}</span></td>
          </tr>`
        )
        .join("")
    : `<tr><td colspan="5">Belum ada entri untuk filter ini.</td></tr>`;

  const sensorRows = items.filter((e) => e.source === "sensor").slice(0, 20);
  if (sensorRows.length > 0 && window.Sigap3D) {
    window.Sigap3D.syncSensorEntry(sensorRows[0]);
  }
  document.getElementById("sensor-tbody").innerHTML =
    sensorRows.length === 0
      ? `<tr><td colspan="6">Belum ada data sensor langsung (kirim dari Wokwi SIGAP_KEL7 untuk melihat entri live).</td></tr>`
      : sensorRows
          .map(
            (e) => `
          <tr>
            <td class="tabular">${(e.created_at || "").slice(11, 19)}</td>
            <td><strong>${e.device_id || "-"}</strong></td>
            <td>${e.site_id}</td>
            <td>${e.category}</td>
            <td class="tabular">${fmtNum(e.weight_kg, 2)}</td>
            <td><span class="pill pill-${e.status}">${e.status}</span></td>
          </tr>`
          )
          .join("");
}

function renderAlerts(items) {
  const feed = document.getElementById("tg-feed");
  if (!items.length) {
    feed.innerHTML = `<div class="card-sub">Belum ada peringatan aktif. Jalankan Replay Waspada atau Kritis untuk menguji notifikasi.</div>`;
    return;
  }
  feed.innerHTML = items
    .slice(0, 15)
    .map(
      (a) => `
      <div class="tg-bubble ${a.level}">
        <strong>[SIGAP BOT &mdash; ${a.level}]</strong><br/>
        ${a.message}
        <div class="tg-meta">
          Tanggal sim: ${a.sim_date} &bull; ${
        a.observation_mode ? "Mode Pengamatan (tidak dikirim)" : a.sent ? "Terkirim ke DLH" : "Menunggu"
      }
        </div>
      </div>`
    )
    .join("");
}

function renderDevices(items) {
  const onlineCount = items.filter((d) => d.online).length;
  const totalBuf = items.reduce((acc, d) => acc + (d.buffered || 0), 0);

  document.getElementById("badge-iot-online").textContent = `${onlineCount}/${items.length}`;
  document.getElementById("iot-total").textContent = `${items.length} unit`;
  document.getElementById("iot-online").textContent = `${onlineCount} unit`;
  document.getElementById("iot-buffered").textContent = `${totalBuf} entri`;

  const wokwiDev = items.find((d) => d.is_wokwi);
  const wokwiStatusEl = document.getElementById("wokwi-live-status");
  if (wokwiStatusEl) {
    wokwiStatusEl.textContent = wokwiDev && wokwiDev.online ? "ONLINE (Terhubung)" : "Offline (Menunggu Heartbeat Wokwi)";
  }

  document.getElementById("devices-tbody").innerHTML = items
    .map(
      (d) => `
      <tr>
        <td><strong>${d.device_id}</strong> ${d.is_wokwi ? '<span class="pill pill-mockup">Wokwi ESP32+HX711</span>' : ""}</td>
        <td>${d.site_name}</td>
        <td><span class="pill ${d.online ? "pill-online" : "pill-offline"}">${d.online ? "Online" : "Offline"}</span></td>
        <td class="tabular">${d.last_seen ? d.last_seen.slice(0, 19).replace("T", " ") : "Belum pernah"}</td>
        <td class="tabular">${d.rssi !== null && d.rssi !== undefined ? d.rssi + " dBm" : "-"}</td>
        <td class="tabular">${d.buffered || 0}</td>
      </tr>`
    )
    .join("");
}

function renderReconciliation(data) {
  const items = data.items || [];
  const anomBadge = document.getElementById("badge-recon-anom");
  anomBadge.textContent = String(data.anomaly_count || 0);
  anomBadge.className = `nav-badge ${data.anomaly_count > 0 ? "warn" : ""}`;

  document.getElementById("recon-tol-val").textContent = `±${data.tolerance_pct}%`;
  document.getElementById("recon-days-val").textContent = `${items.length} hari`;
  document.getElementById("recon-anom-val").textContent = `${data.anomaly_count} hari`;
  document.getElementById("recon-summary").textContent =
    `Toleransi aktif: ±${data.tolerance_pct}% | Jumlah hari anomali terdeteksi: ${data.anomaly_count}`;

  document.getElementById("recon-tbody").innerHTML = [...items]
    .reverse()
    .map(
      (r) => `
      <tr class="${r.anomali ? "row-anomaly" : ""}">
        <td class="tabular">${r.sim_date}</td>
        <td class="tabular">${fmtNum(r.hulu_ton)}</td>
        <td class="tabular">${fmtNum(r.tpa_ton)}</td>
        <td class="tabular">${fmtNum(r.selisih_ton)}</td>
        <td class="tabular">${fmtNum(r.selisih_pct)}%</td>
        <td>${r.anomali ? '<span class="pill pill-ditolak">ANOMALI</span>' : '<span class="pill pill-valid">Wajar</span>'}</td>
      </tr>`
    )
    .join("");

  const labels = items.map((i) => i.sim_date.slice(5));
  const huluArr = items.map((i) => i.hulu_ton);
  const tpaArr = items.map((i) => i.tpa_ton);

  if (!reconChart) {
    const ctx = document.getElementById("chart-recon").getContext("2d");
    reconChart = new Chart(ctx, {
      type: "line",
      data: {
        labels,
        datasets: [
          { label: "Total Hulu (ton)", data: huluArr, borderColor: "#18649b", tension: 0.2 },
          { label: "Jembatan Timbang TPA (ton)", data: tpaArr, borderColor: "#147a49", tension: 0.2 },
        ],
      },
      options: { responsive: true, maintainAspectRatio: false, animation: false },
    });
  } else {
    reconChart.data.labels = labels;
    reconChart.data.datasets[0].data = huluArr;
    reconChart.data.datasets[1].data = tpaArr;
    reconChart.update("none");
  }
}

async function setWhatIf(pct) {
  const slider = document.getElementById("whatif-slider");
  slider.value = pct;
  document.getElementById("whatif-pct-label").textContent = `${pct}%`;
  const data = await fetchJson(`/api/whatif?pct=${pct}`);
  document.getElementById("whatif-base").textContent = `${fmtNum(data.baseline_masuk_ton)} ton/hari`;
  document.getElementById("whatif-masuk").textContent = `${fmtNum(data.masuk_ton)} ton/hari`;
  document.getElementById("whatif-residu").textContent = `${fmtNum(data.residu_ton)} ton/hari`;
  document.getElementById("whatif-note").textContent = data.catatan;

  const vals = [data.baseline_masuk_ton, data.masuk_ton, data.kapasitas_ton, data.residu_ton];
  if (!whatIfChart) {
    const ctx = document.getElementById("chart-whatif").getContext("2d");
    whatIfChart = new Chart(ctx, {
      type: "bar",
      data: {
        labels: ["Baseline Masuk", "Setelah Pengurangan", "Kapasitas Gasifikasi", "Sisa Residu"],
        datasets: [
          {
            label: "Ton / Hari",
            data: vals,
            backgroundColor: ["#6e7f76", "#18649b", "#147a49", data.residu_ton > 0 ? "#c62828" : "#1ca362"],
            borderRadius: 6,
          },
        ],
      },
      options: {
        responsive: true,
        maintainAspectRatio: false,
        animation: false,
        plugins: { legend: { display: false } },
      },
    });
  } else {
    whatIfChart.data.datasets[0].data = vals;
    whatIfChart.data.datasets[0].backgroundColor[3] = data.residu_ton > 0 ? "#c62828" : "#1ca362";
    whatIfChart.update("none");
  }
}

document.getElementById("whatif-slider").addEventListener("input", (e) => {
  setWhatIf(e.target.value);
});

async function loadSettings() {
  const s = await fetchJson("/api/settings");
  if (!settingsLoaded) {
    document.getElementById("set-kritis").value = s.kritis_residu_ton;
    document.getElementById("set-tol").value = s.recon_tolerance_pct;
    document.getElementById("set-obs").checked = Boolean(s.observation_mode);
    settingsLoaded = true;
  }
}

async function saveSettings(ev) {
  ev.preventDefault();
  const body = {
    kritis_residu_ton: parseFloat(document.getElementById("set-kritis").value),
    recon_tolerance_pct: parseFloat(document.getElementById("set-tol").value),
    observation_mode: document.getElementById("set-obs").checked ? 1 : 0,
  };
  await fetchJson("/api/settings", {
    method: "PUT",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(body),
  });
  document.getElementById("settings-saved-msg").textContent = "Pengaturan berhasil disimpan.";
  setTimeout(() => (document.getElementById("settings-saved-msg").textContent = ""), 2500);
  refreshAll();
}

async function testSipsnExport() {
  const out = document.getElementById("sipsn-preview");
  out.textContent = "Memanggil /api/sipsn/export ...";
  try {
    const data = await fetchJson("/api/sipsn/export", {
      headers: { "X-API-Token": "demo-sipsn-token" },
    });
    out.textContent = JSON.stringify(data, null, 2);
  } catch (err) {
    out.textContent = "Gagal: " + err.message;
  }
}

async function refreshAll() {
  try {
    const [summary, daily, entries, alerts, devices, recon, sim] = await Promise.all([
      fetchJson("/api/summary"),
      fetchJson("/api/daily?days=31"),
      fetchJson("/api/entries?limit=60"),
      fetchJson("/api/alerts"),
      fetchJson("/api/devices"),
      fetchJson("/api/reconciliation?days=31"),
      fetchJson("/api/sim/status"),
    ]);

    renderSummary(summary);
    renderDailyCharts(daily.items || [], summary);
    renderEntries(entries.items || []);
    renderAlerts(alerts.items || []);
    renderDevices(devices.items || []);
    renderReconciliation(recon);
    await loadSettings();

    const pill = document.getElementById("sim-status-pill");
    const phaseTxt = document.getElementById("sim-phase-text");
    const progFill = document.getElementById("sim-progress-fill");
    if (sim.running) {
      const pct = sim.total_steps ? Math.round((sim.step / sim.total_steps) * 100) : 0;
      pill.textContent = `Replay ${sim.scenario} (${sim.step}/${sim.total_steps})`;
      phaseTxt.textContent = `Sedang memutar: ${sim.phase}`;
      progFill.style.width = `${pct}%`;
    } else {
      pill.textContent = sim.phase === "selesai" ? `Selesai (${sim.scenario})` : "Siap";
      progFill.style.width = sim.phase === "selesai" ? "100%" : "0%";
    }

    const now = new Date();
    document.getElementById("last-updated-chip").textContent =
      `Update: ${now.toTimeString().slice(0, 8)}`;
  } catch (err) {
    console.error("Gagal refresh dasbor:", err);
  }
}

setWhatIf(0);
refreshAll();
setInterval(refreshAll, 2000);
