(async function () {
  "use strict";
  const $ = (s) => document.querySelector(s);
  const $$ = (s) => [...document.querySelectorAll(s)];
  const { api, esc, fmt, toast } = App;

  let user;
  try {
    user = await api("/auth/me");
  } catch (_e) {
    location.replace("/login.html");
    return;
  }
  const isAdmin = user.role === "admin";
  $("#user-name").textContent = user.name;
  $("#user-role").textContent = isAdmin ? "Admin DLH" : "Petugas";
  App.profilePhoto($("#avatar"), user.name);
  if (!isAdmin) $("[data-admin]").remove();
  $("#logout").addEventListener("click", App.logout);
  $("#side-art").innerHTML = Scene.city({ variant: "tugu" });
  $("#today").textContent = new Date().toLocaleDateString("id-ID", { weekday: "long", day: "numeric", month: "long" });
  const tick = () => ($("#clock").textContent = new Date().toLocaleTimeString("id-ID", { hour: "2-digit", minute: "2-digit" }) + " WIB");
  tick();
  setInterval(tick, 20000);

  const TITLES = { ringkasan: "Ringkasan", titik: "Titik timbang", alat: "Smart Scale", cocok: "Pencocokan", simulasi: "Simulasi", atur: "Pengaturan" };
  let view = "ringkasan", source = "", model = null, lastSensorId = null, mixRange = "today", summary = null, insights = null;
  const mixData = {};

  const time = (iso) => new Date(iso).toLocaleString("id-ID", { day: "numeric", month: "short", hour: "2-digit", minute: "2-digit" });
  const day = (iso) => new Date(iso + "T00:00:00").toLocaleDateString("id-ID", { day: "numeric", month: "short" });
  const SOURCE = { sensor: "Sensor", simulator: "Simulator", manual: "Manual", jembatan_timbang: "Jembatan timbang" };

  function entryCard(e) {
    const photo = e.photo_path && e.photo_path.startsWith("/uploads/") ? `<a href="${esc(e.photo_path)}" target="_blank" rel="noopener">Lihat foto</a>` : "";
    const state = e.status === "valid" ? "" : `<small>${esc(e.reason)}</small>`;
    return `<article class="entry ${esc(e.status)}">
      <header><span class="tag ${esc(e.category)}">${esc(e.category)}</span><span>${time(e.created_at)}</span></header>
      <b>${fmt(e.weight_kg)} kg</b><p>${esc(e.site_name)}</p><small>${SOURCE[e.source] || esc(e.source)}</small>${state}${photo}</article>`;
  }
  const list = (el, items, render, empty) => (el.innerHTML = items.length ? items.map(render).join("") : `<div class="empty-note">${empty}</div>`);

  // Isi ulang hanya bila berubah, agar tooltip dan fokus tidak hilang tiap polling.
  const seen = {};
  const changed = (key, data) => {
    const next = JSON.stringify(data);
    if (seen[key] === next) return false;
    seen[key] = next;
    return true;
  };

  const signed = (v, d = 1) => (v > 0 ? "+" : "") + fmt(v, d);
  const sum = (rows, f) => rows.reduce((a, x) => a + f(x), 0);

  // Satu tooltip bersama untuk semua tanda grafik: muncul saat disorot atau difokus.
  const tip = document.body.appendChild(Object.assign(document.createElement("div"), { className: "chart-tip", hidden: true }));
  function showTip(el) {
    tip.textContent = el.dataset.tip;
    tip.hidden = false;
    const r = (el.querySelector("[data-anchor]") || el).getBoundingClientRect();
    const w = tip.offsetWidth, h = tip.offsetHeight;
    tip.style.left = Math.max(8, Math.min(document.documentElement.clientWidth - w - 8, r.left + r.width / 2 - w / 2)) + "px";
    tip.style.top = (r.top - h - 8 < 8 ? r.bottom + 8 : r.top - h - 8) + "px";
  }
  const hideTip = () => (tip.hidden = true);
  const onMark = (e) => { const el = e.target.closest?.("[data-tip]"); if (el) showTip(el); else hideTip(); };
  document.addEventListener("pointerover", onMark);
  document.addEventListener("focusin", onMark);
  document.addEventListener("focusout", hideTip);
  addEventListener("scroll", hideTip, { passive: true });
  const mark = (text) => `tabindex="0" aria-label="${esc(text.replace(/\n/g, ", "))}" data-tip="${esc(text)}"`;

  function niceStep(range, count) {
    const raw = range / count, p = 10 ** Math.floor(Math.log10(raw));
    return [1, 2, 2.5, 5, 10].find((m) => m * p >= raw) * p;
  }
  /* Grafik kolom berskala. items: {value, parts:[[nilai, kelas]], label, tip, partial}.
     diverging: sumbu simetris di sekitar nol. */
  function columns(el, o) {
    if (!o.items.length) { el.innerHTML = `<div class="empty-note">${o.empty}</div>`; return; }
    const peak = Math.max(1e-9, ...(o.refs || []).map((r) => Math.abs(r.at)), ...o.items.map((d) => Math.abs(d.value)));
    const step = niceStep(o.diverging ? peak * 2 : peak, 4);
    const top = o.max || Math.ceil((peak * 1.02) / step) * step;
    const low = o.diverging ? -top : 0;
    const y = (v) => ((v - low) / (top - low)) * 100;
    const ticks = o.ticks || Array.from({ length: Math.floor((top - low) / step) + 1 }, (_, i) => (o.diverging ? Math.ceil(low / step) * step : 0) + i * step).filter((t) => t <= top);
    const digits = step % 1 ? 1 : 0;
    const n = o.items.length;
    const focused = el.contains(document.activeElement) ? [...el.querySelectorAll(".col")].indexOf(document.activeElement) : -1;
    el.innerHTML = `<div class="chart ${o.small ? "small" : ""}">
      <p class="unit">${o.unit}</p>
      <div class="plot">
        ${ticks.map((t) => `<span class="grid-line ${t === 0 ? "zero" : ""}" style="bottom:${y(t)}%"><small>${fmt(t, digits)}</small></span>`).join("")}
        <div class="cols">${o.items.map((d, i) => {
          let body;
          if (o.diverging) {
            const h = Math.abs(y(d.value) - y(0));
            body = `<i data-anchor class="bar ${d.parts[0][1]} ${d.value < 0 ? "neg" : ""} ${d.partial ? "partial" : ""}" style="height:${h}%;bottom:${d.value < 0 ? y(0) - h : y(0)}%"></i>`;
          } else {
            body = `<i data-anchor class="bar stack-bar ${d.partial ? "partial" : ""}" style="height:${y(sum(d.parts, (p) => p[0]))}%">${d.parts
              .filter((p) => p[0] > 0).map((p) => `<em class="${p[1]}" style="flex:${p[0]} 1 0"></em>`).join("")}</i>`;
          }
          const show = (n - 1 - i) % (o.every || 1) === 0;
          return `<div class="col" ${mark(d.tip)}>${body}${show ? `<small class="x ${o.thin && (n - 1 - i) % 2 ? "thin" : ""} ${i === n - 1 ? "last" : ""}">${d.label}</small>` : ""}</div>`;
        }).join("")}</div>
        ${(o.refs || []).map((r) => `<span class="ref" style="bottom:${y(r.at)}%"></span>`).join("")}
      </div></div>`;
    if (focused >= 0) el.querySelectorAll(".col")[focused]?.focus({ preventScroll: true });
  }

  function drawMix() {
    const data = mixData[mixRange];
    const mix = ["organik", "anorganik", "residu"].map((k) => [k, data?.[k] || 0, `var(--c-${k})`]);
    const total = sum(mix, (m) => m[1]);
    const donut = $("#donut");
    donut.classList.toggle("empty", !total);
    let at = 0;
    // Celah putih antaririsan agar batasnya jelas tanpa mengandalkan warna.
    donut.style.background = total ? `conic-gradient(${mix.filter((m) => m[1]).map(([, v, c]) => {
      const from = at;
      at += (v / total) * 360;
      return `#fff ${from}deg ${from + 1.5}deg, ${c} ${from + 1.5}deg ${at}deg`;
    }).join(", ")})` : "";
    $("#donut-total").textContent = fmt(total);
    $("#donut-unit").textContent = mixRange !== "today" ? "ton, 30 hari" : summary && summary.s.day_progress < 1 ? "ton, sementara" : "ton hari ini";
    $("#mix").innerHTML = mix.map(([k, v, c]) => `<li style="--c:${c}">${k}<b>${total ? fmt((v / total) * 100) : 0}%</b><span>${fmt(v)} t</span></li>`).join("");
  }

  function drawInsight() {
    if (!summary) return;
    const { s, full } = summary;
    const el = $("#insight");
    el.hidden = !full.length;
    if (!full.length) { $("#kpis").innerHTML = ""; return; }
    const over = full.filter((d) => d.tpa_ton > s.kapasitas);
    const avg = sum(full, (d) => d.tpa_ton) / full.length;
    const gap = ((avg - s.kapasitas) / s.kapasitas) * 100;
    el.textContent = `${over.length} dari ${full.length} hari penuh terakhir melewati kapasitas ${fmt(s.kapasitas)} ton. Rata-ratanya ${fmt(avg)} ton, ${fmt(Math.abs(gap))}% ${gap > 0 ? "di atas" : "di bawah"} kapasitas.`;

    const c = insights?.compare;
    const delta = c?.prev30_avg_ton ? ((c.last30_avg_ton - c.prev30_avg_ton) / c.prev30_avg_ton) * 100 : null;
    const flat = delta !== null && Math.abs(delta) < 0.05;
    const kpi = (title, value, note, tone = "") => `<article class="kpi"><span>${title}</span><b>${value}</b><small class="${tone}">${note}</small></article>`;
    $("#kpis").innerHTML =
      (c?.last30_avg_ton == null ? "" : kpi("Rata-rata 30 hari", `${fmt(c.last30_avg_ton)} t/hari`,
        delta === null ? "belum ada pembanding" : flat ? "sama dengan 30 hari sebelumnya" : `${delta > 0 ? "&#9650; naik" : "&#9660; turun"} ${fmt(Math.abs(delta), 1)}% dari 30 hari sebelumnya`,
        delta === null || flat ? "" : delta > 0 ? "up" : "down")) +
      kpi("Hari lewat kapasitas", `${over.length} dari ${full.length}`, "hari penuh terakhir") +
      kpi("Total kelebihan", `${fmt(sum(over, (d) => d.tpa_ton - s.kapasitas))} ton`, `di atas ${fmt(s.kapasitas)} ton per hari`);
  }

  async function loadSummary() {
    const [s, daily, entries] = await Promise.all([api("/summary"), api("/daily?days=31"), api("/entries?limit=500")]);
    $("#s-masuk").textContent = fmt(s.masuk_hari_ini);
    const waiting = s.proyeksi === null;
    $("#s-proyeksi").textContent = waiting ? "-" : fmt(s.proyeksi);
    $("#s-proyeksi-unit").textContent = waiting ? "mengumpulkan data" : "ton";
    $("#s-residu").textContent = waiting ? "-" : fmt(s.residu_proyeksi);
    const pill = $("#status-pill");
    pill.textContent = s.status[0] + s.status.slice(1).toLowerCase();
    pill.className = "pill " + s.status.toLowerCase();

    const running = s.day_progress < 1;
    const full = daily.items.filter((d) => !(running && d.sim_date === s.sim_date)).slice(-30);
    const shown = daily.items.slice(-30);
    summary = { s, full };
    $("#s-masuk-note").textContent = running ? `Sementara, hari baru berjalan ${fmt(s.day_progress * 100)}%` : "Hari selesai";
    $("#s-proyeksi-note").textContent = waiting || !s.rata2_30 ? "" : `${signed(((s.proyeksi - s.rata2_30) / s.rata2_30) * 100)}% vs rata-rata 30 hari (${fmt(s.rata2_30)} t)`;
    $("#s-residu-note").textContent = `Di atas kapasitas ${fmt(s.kapasitas)} ton`;
    drawInsight();

    if (changed("daily", [shown, s.kapasitas, s.day_progress])) {
      const cap = s.kapasitas;
      $("#cap-legend").textContent = `Kapasitas ${fmt(cap)} ton`;
      columns($("#trend"), {
        unit: "ton per hari", every: 7, empty: "Belum ada data. Jalankan simulator atau Simulasi data di menu Atur.",
        refs: [{ at: cap }],
        items: shown.map((d) => {
          const partial = running && d.sim_date === s.sim_date;
          const over = Math.max(0, d.tpa_ton - cap);
          return {
            value: d.tpa_ton, partial, parts: [[over, "over"], [Math.min(cap, d.tpa_ton), "in"]],
            label: partial ? "Hari ini" : day(d.sim_date),
            tip: `${day(d.sim_date)}${partial ? ` (sementara, ${fmt(s.day_progress * 100)}% hari)` : ""}\n${fmt(d.tpa_ton)} ton masuk TPA\n` +
              (over ? `${fmt(over)} ton di atas kapasitas` : partial ? "Belum melewati kapasitas" : "Di bawah kapasitas"),
          };
        }),
      });
    }

    const today = daily.items.find((d) => d.sim_date === s.sim_date);
    mixData.today = today && { organik: today.organik_ton, anorganik: today.anorganik_ton, residu: today.residu_hulu_ton };
    if (changed("mix", [mixData, mixRange])) drawMix();

    const rows = entries.items.filter((e) => !source || e.source === source).slice(0, 8);
    if (changed("entries", rows)) list($("#entries"), rows, entryCard, "Belum ada setoran.");
  }

  function officerCard(o, i, best) {
    const url = typeof o.photo === "string" && o.photo.startsWith("/uploads/") ? o.photo : "";
    return `<article class="officer"><span class="no">${i + 1}</span><div class="face" data-name="${esc(o.name)}">${url ? `<img src="${esc(url)}" alt="">` : Scene.avatar(o.name)}</div><b>${esc(o.name)}</b>
      <small>${esc(o.site_name || "-")} · ${esc(o.shift || "-")}</small><strong>${fmt(o.ton, 1)} ton</strong><small>${fmt(o.entries)} setoran</small>
      <i class="meter" aria-hidden="true"><i style="width:${(o.ton / best) * 100}%"></i></i></article>`;
  }
  // Foto yang gagal dimuat diganti potret ilustrasi.
  $("#officers").addEventListener("error", (e) => {
    const box = e.target.closest(".face");
    if (box) box.innerHTML = Scene.avatar(box.dataset.name);
  }, true);

  async function loadInsights() {
    const r = await api("/insights");
    insights = r;
    drawInsight();
    if (r.categories30) {
      mixData.month = Object.fromEntries(r.categories30.map((c) => [c.category, c.ton]));
      $("[data-range=month]").hidden = false;
      if (changed("mix", [mixData, mixRange])) drawMix();
    }
    const cap = r.capacity_ton ?? summary?.s.kapasitas;
    if (!changed("insights", [r, cap])) return;
    const monthDate = (m) => new Date(m + "-01T00:00:00");
    const short = (m) => monthDate(m).toLocaleDateString("id-ID", { month: "short" }) + (m.endsWith("-01") ? " " + m.slice(2, 4) : "");
    const long = (m) => monthDate(m).toLocaleDateString("id-ID", { month: "long", year: "numeric" });
    const partial = (m) => m.days < new Date(Number(m.month.slice(0, 4)), Number(m.month.slice(5)), 0).getDate();
    const note = (m) => (partial(m) ? ` (belum penuh, ${m.days} hari data)` : "");
    if (cap) $("#cap-legend-year").textContent = `Kapasitas ${fmt(cap)} ton`;
    columns($("#year-bars"), {
      unit: "ton per hari", thin: true, empty: "Belum ada riwayat.",
      refs: cap ? [{ at: cap }] : [],
      items: r.months.map((m) => ({
        value: m.avg_ton, partial: partial(m), parts: [[m.avg_ton, "in"]], label: short(m.month),
        tip: `${long(m.month)}${note(m)}\nRata-rata ${fmt(m.avg_ton)} ton per hari\nTotal ${fmt(m.total_ton)} ton`,
      })),
    });
    const hasOver = r.months.some((m) => m.over_days !== undefined);
    $("#over-block").hidden = !hasOver;
    if (hasOver) columns($("#over-bars"), {
      unit: "jumlah hari", thin: true, small: true, max: 31, ticks: [0, 10, 20, 30], empty: "Belum ada riwayat.",
      items: r.months.map((m) => ({
        value: m.days, partial: partial(m), parts: [[m.days - m.over_days, "rest"], [m.over_days, "over"]], label: short(m.month),
        tip: `${long(m.month)}${note(m)}\n${m.over_days} dari ${m.days} hari di atas kapasitas`,
      })),
    });
    $("#year-total").textContent = fmt(sum(r.months, (m) => m.total_ton)) + " ton dalam 12 bulan";
    const top = Math.max(1, ...r.sites.map((x) => x.ton));
    list($("#top-sites"), [...r.sites].sort((a, b) => b.ton - a.ton), (x) => `<li ${mark(`${x.name}\n${fmt(x.ton, 1)} ton dalam 30 hari`)}><span>${esc(x.name)}</span><b>${fmt(x.ton)} t</b><i data-anchor style="width:${(x.ton / top) * 100}%"></i></li>`, "Belum ada data.");
    const best = Math.max(1, ...r.officers.map((o) => o.ton));
    list($("#officers"), [...r.officers].sort((a, b) => b.ton - a.ton), (o, i) => officerCard(o, i, best), "Belum ada petugas.");
  }

  async function loadAlerts() {
    const { items } = await api("/alerts");
    const rows = items.slice(0, 6);
    if (changed("alerts", rows)) $("#alerts").innerHTML = rows.length
      ? rows.map((a) => `<li class="${esc(a.level)}"><b>${esc(a.level)} · ${day(a.sim_date)}</b>${esc(a.message)}</li>`).join("")
      : "<li>Aman. Belum ada peringatan.</li>";
  }

  // Peta Leaflet titik timbang TPA Benowo, TPS3R, dan TPS Kota Surabaya [lintang, bujur].
  const TPA_AT = [-7.2218, 112.629];
  const SPOTS = {
    TPS3R: [[-7.255, 112.655], [-7.245, 112.695], [-7.262, 112.775], [-7.295, 112.65], [-7.275, 112.7], [-7.29, 112.755], [-7.285, 112.8], [-7.32, 112.69], [-7.322, 112.775]],
    TPS: [[-7.262, 112.67], [-7.285, 112.675], [-7.255, 112.722], [-7.238, 112.752], [-7.27, 112.79], [-7.315, 112.665], [-7.3, 112.728], [-7.328, 112.735], [-7.31, 112.797], [-7.305, 112.76], [-7.235, 112.72], [-7.31, 112.643]],
  };
  // Warna dan huruf pin; legenda dibuat dari daftar yang sama.
  const PINS = {
    tpa: ["#8e2c8e", "A", "TPA"], over: ["#e0661c", "A", "TPA di atas kapasitas"],
    tps3r: ["#146b3a", "R", "TPS3R"], tps: ["#2f86d6", "S", "TPS"], none: ["#68737a", "-", "TPS/TPS3R belum setor hari ini"],
  };
  const pinSvg = (kind, letter) => `<svg viewBox="0 0 28 38" aria-hidden="true"><path d="M14 1C6.8 1 1 6.8 1 14c0 9.5 13 23 13 23s13-13.5 13-23C27 6.8 21.2 1 14 1z" fill="${PINS[kind][0]}" stroke="#fff" stroke-width="2"/><circle cx="14" cy="14" r="8" fill="#fff"/><text x="14" y="18" text-anchor="middle" font-size="12" font-weight="700" fill="${PINS[kind][0]}">${letter || PINS[kind][1]}</text></svg>`;
  $("#map-legend").innerHTML = Object.keys(PINS).map((k) => `<span>${pinSvg(k, k === "none" ? "-" : "")}${PINS[k][2]}</span>`).join("");

  // Skala 5 tingkat indeks beban wilayah (31 kecamatan Surabaya).
  const RAMP = [
    { min: 81, color: "#cf4a3e", label: "Padat / Kawasan TPA", range: "81–100" },
    { min: 61, color: "#e88c38", label: "Tinggi", range: "61–80" },
    { min: 41, color: "#f2c94c", label: "Sedang", range: "41–60" },
    { min: 21, color: "#279b52", label: "Terpantau", range: "21–40" },
    { min: 0, color: "#52c97a", label: "Rendah / Aman", range: "0–20" },
  ];
  const KEC_BASE = {
    Pakal: 88, Semampir: 86, Sawahan: 84, Asemrowo: 83, Tambaksari: 82,
    Simokerto: 75, Benowo: 74, Wonokromo: 74, Krembangan: 72, Gubeng: 71, Bubutan: 69, Kenjeran: 68, Tandes: 66,
    Genteng: 58, "Pabean Cantian": 56, Rungkut: 55, Tegalsari: 54, Mulyorejo: 52, Sukomanunggal: 49, Wonocolo: 48, "Dukuh Pakis": 46, "Tenggilis Mejoyo": 45,
    Gayungan: 38, Sukolilo: 36, Bulak: 34, "Karang Pilang": 32, Wiyung: 28, Sambikerep: 26,
    Jambangan: 19, "Gunung Anyar": 18, Lakarsantri: 16,
  };
  const rampFor = (score) => RAMP.find((r) => score >= r.min) || RAMP[RAMP.length - 1];

  function pointInRing(lng, lat, ring) {
    let inside = false;
    for (let i = 0, j = ring.length - 1; i < ring.length; j = i++) {
      const [xi, yi] = ring[i], [xj, yj] = ring[j];
      if ((yi > lat) !== (yj > lat) && lng < ((xj - xi) * (lat - yi)) / (yj - yi) + xi) inside = !inside;
    }
    return inside;
  }
  function pointInPoly(lng, lat, rings) {
    if (!pointInRing(lng, lat, rings[0])) return false;
    for (let i = 1; i < rings.length; i++) if (pointInRing(lng, lat, rings[i])) return false;
    return true;
  }
  function pointInFeature(lat, lng, feature) {
    const g = feature?.geometry;
    if (!g) return false;
    if (g.type === "Polygon") return pointInPoly(lng, lat, g.coordinates);
    if (g.type === "MultiPolygon") return g.coordinates.some((poly) => pointInPoly(lng, lat, poly));
    return false;
  }

  let map = null, mapMode = "wilayah", kecGeo = null, kecLayer = null, kecLoading = false, kecFitted = false, floatLegendEl = null, lastMapState = null;
  const markers = {};
  let kecInfo = {};

  function renderFloatLegend() {
    if (!floatLegendEl) return;
    if (mapMode === "wilayah") {
      floatLegendEl.innerHTML = `<div class="mfl-title">Indeks Beban Wilayah</div><ul>${RAMP.map(
        (r) => `<li><i style="background:${r.color}"></i><span><b>${r.range}</b> ${r.label}</span></li>`
      ).join("")}</ul>`;
    } else {
      floatLegendEl.innerHTML = `<div class="mfl-title">Titik Timbang</div><ul>${Object.keys(PINS).map(
        (k) => `<li><i style="background:${PINS[k][0]}"></i><span>${PINS[k][2]}</span></li>`
      ).join("")}</ul>`;
    }
  }

  function kecStyle(feature) {
    const name = feature.properties?.kecamatan || "";
    if (mapMode === "titik") {
      return { color: "rgba(15, 74, 59, 0.38)", weight: 1, fillColor: "#d9ebd0", fillOpacity: 0.24 };
    }
    const info = kecInfo[name];
    const score = info ? info.score : KEC_BASE[name] ?? 35;
    return { color: "rgba(15, 74, 59, 0.45)", weight: 1.15, fillColor: rampFor(score).color, fillOpacity: 0.78 };
  }

  function kecTooltipHtml(name) {
    const info = kecInfo[name] || { score: KEC_BASE[name] ?? 35, points: 0, sent: 0, ton: 0, tpaTon: null, tpaPct: null };
    const band = rampFor(info.score);
    if (info.tpaTon !== null) {
      const over = info.tpaPct !== null && info.tpaPct > 100;
      return `<div class="kec-tip-name">${esc(name)}</div>` +
        `<div class="kec-tip-row">TPA Benowo · <b>${fmt(info.tpaTon, 1)} ton</b></div>` +
        `<div class="kec-tip-sub">${info.tpaPct !== null ? `${fmt(info.tpaPct)}% kapasitas${over ? " (di atas kapasitas)" : ""}` : "Kawasan TPA"}</div>`;
    }
    const siteNote = info.points
      ? `<div class="kec-tip-sub">${info.sent}/${info.points} titik setor · ${fmt(info.ton, 1)} ton hari ini</div>`
      : `<div class="kec-tip-sub">Status wilayah: ${esc(band.label)}</div>`;
    return `<div class="kec-tip-name">${esc(name)}</div>` +
      `<div class="kec-tip-row">Indeks beban: <b>${fmt(info.score)}</b> · ${esc(band.label)}</div>` +
      siteNote;
  }

  function computeKecInfo(points, s) {
    const byName = {};
    const ratio = s && s.kapasitas > 0 ? (s.masuk_hari_ini / s.kapasitas) : null;
    const tpaPct = ratio !== null ? ratio * 100 : null;
    const features = kecGeo?.features || [];
    for (const f of features) {
      const name = f.properties?.kecamatan || "";
      byName[name] = { score: KEC_BASE[name] ?? 35, points: 0, sent: 0, ton: 0, tpaTon: null, tpaPct: null };
    }
    let tpaDistrict = "";
    for (const p of points) {
      const hit = features.find((f) => pointInFeature(p.spot[0], p.spot[1], f));
      const name = hit?.properties?.kecamatan || (p.tpa ? "Benowo" : "");
      if (!name || !byName[name]) continue;
      if (p.tpa) {
        tpaDistrict = name;
        byName[name].tpaTon = p.ton;
        byName[name].tpaPct = tpaPct;
        if (ratio !== null) byName[name].score = Math.round(Math.min(100, Math.max(68, ratio * 88)));
      } else {
        byName[name].points += 1;
        if (p.sent) byName[name].sent += 1;
        byName[name].ton += p.ton;
      }
    }
    if (!tpaDistrict && byName.Benowo && s) {
      tpaDistrict = "Benowo";
      byName.Benowo.tpaTon = s.masuk_hari_ini;
      byName.Benowo.tpaPct = tpaPct;
      if (ratio !== null) byName.Benowo.score = Math.round(Math.min(100, Math.max(68, ratio * 88)));
    }
    const corridor = tpaDistrict === "Benowo" ? "Pakal" : "Benowo";
    if (byName[corridor] && ratio !== null) {
      byName[corridor].score = Math.round(Math.min(94, Math.max(62, 68 + (ratio - 0.8) * 35)));
    }
    for (const name of Object.keys(byName)) {
      const d = byName[name];
      if (d.tpaTon === null && d.ton > 0) {
        d.score = Math.min(98, Math.round(d.score + Math.min(10, d.ton * 0.15)));
      }
    }
    kecInfo = byName;
  }

  function refreshKecLayer() {
    if (!kecLayer) return;
    kecLayer.eachLayer((layer) => {
      const name = layer.feature?.properties?.kecamatan || "";
      layer.setStyle(kecStyle(layer.feature));
      if (layer.getTooltip()) layer.setTooltipContent(kecTooltipHtml(name));
    });
  }

  function mountKecGeo(geo) {
    if (!map || !geo || kecLayer) return;
    kecGeo = geo;
    if (lastMapState) computeKecInfo(lastMapState.points, lastMapState.s);
    kecLayer = L.geoJSON(geo, {
      pane: "kecPane",
      style: kecStyle,
      onEachFeature(feature, layer) {
        const name = feature.properties?.kecamatan || "";
        layer.bindTooltip(kecTooltipHtml(name), {
          sticky: true,
          direction: "top",
          offset: [0, -10],
          className: "kec-tip",
          opacity: 1,
        });
        layer.on("mouseover", () => {
          hideTip();
          layer.setStyle({
            weight: 2.6,
            color: "#0f4a3b",
            fillOpacity: mapMode === "titik" ? 0.42 : 0.92,
          });
          layer.bringToFront();
        });
        layer.on("mouseout", () => {
          layer.setStyle(kecStyle(feature));
        });
      },
    }).addTo(map);
    if (!kecFitted && view === "titik") {
      map.invalidateSize();
      map.fitBounds(kecLayer.getBounds(), { padding: [14, 14] });
      kecFitted = true;
    }
  }

  function loadKecamatan() {
    if (kecGeo) { mountKecGeo(kecGeo); return; }
    if (kecLoading) return;
    kecLoading = true;
    fetch("/assets/surabaya-kecamatan.geojson")
      .then((res) => (res.ok ? res.json() : null))
      .then((geo) => { if (geo) mountKecGeo(geo); })
      .catch(() => {})
      .finally(() => { kecLoading = false; });
  }

  function initMap() {
    if (map || !window.L) return map;
    map = L.map("map", { scrollWheelZoom: false, zoomSnap: 0.25 });
    map.attributionControl.setPrefix('<a href="https://leafletjs.com" target="_blank" rel="noopener">Leaflet</a>');
    map.createPane("kecPane");
    map.getPane("kecPane").style.zIndex = 380;
    map.fitBounds([TPA_AT, ...SPOTS.TPS, ...SPOTS.TPS3R], { padding: [16, 16] });
    let loaded = false;
    L.tileLayer("https://tile.openstreetmap.org/{z}/{x}/{y}.png", {
      maxZoom: 18,
      attribution: '&copy; <a href="https://www.openstreetmap.org/copyright" target="_blank" rel="noopener">OpenStreetMap</a> contributors',
    })
      .on("tileload", () => { loaded = true; $("#map-offline").hidden = true; })
      .on("tileerror", () => { if (!loaded) $("#map-offline").hidden = false; })
      .addTo(map);

    const pill = document.createElement("div");
    pill.className = "map-title-pill";
    pill.textContent = "Kota Surabaya · 31 Kecamatan";
    map.getContainer().appendChild(pill);

    const LegendCtrl = L.Control.extend({
      options: { position: "bottomleft" },
      onAdd() {
        const div = L.DomUtil.create("div", "map-float-legend");
        L.DomEvent.disableClickPropagation(div);
        L.DomEvent.disableScrollPropagation(div);
        floatLegendEl = div;
        renderFloatLegend();
        return div;
      },
    });
    new LegendCtrl().addTo(map);

    map.on("popupopen", hideTip);
    loadKecamatan();
    return map;
  }

  $$("#map-modes button").forEach((btn) => btn.addEventListener("click", () => {
    mapMode = btn.dataset.mapMode || "wilayah";
    $$("#map-modes button").forEach((b) => {
      const active = b === btn;
      b.classList.toggle("on", active);
      b.setAttribute("aria-pressed", String(active));
    });
    renderFloatLegend();
    refreshKecLayer();
  }));

  function drawMap(sites, devices, entries, s) {
    const today = entries.filter((e) => e.sim_date === s.sim_date && e.status !== "ditolak");
    // Bila 500 kiriman terbaru semuanya hari ini, total per titik bisa belum lengkap.
    const partialList = entries.length >= 500 && entries.every((e) => e.sim_date === s.sim_date);
    const used = { TPS3R: 0, TPS: 0 };
    const points = [...sites].sort((a, b) => a.id.localeCompare(b.id)).map((site) => {
      const rows = today.filter((e) => e.site_id === site.id);
      const tpa = site.type === "TPA";
      const ton = tpa ? s.masuk_hari_ini : sum(rows, (e) => e.weight_kg) / 1000;
      const spot = tpa ? TPA_AT : SPOTS[site.type]?.[used[site.type]++];
      if (!spot) return null;
      const kind = tpa ? (ton > s.kapasitas ? "over" : "tpa") : ton > 0 ? site.type.toLowerCase() : "none";
      const device = devices.find((d) => d.site_id === site.id);
      const lines = [
        tpa ? "TPA Benowo" : site.name,
        ton > 0 ? `${fmt(ton, 1)} ton hari ini (sementara)` : "Belum ada setoran hari ini",
        tpa
          ? (ton > s.kapasitas ? `${fmt(ton - s.kapasitas)} ton di atas kapasitas` : `Kapasitas ${fmt(s.kapasitas)} ton, belum terlewati`)
          : `${partialList ? "minimal " : ""}${fmt(rows.length)} setoran`,
        device ? `Timbangan: ${device.online ? "aktif" : "tidak terhubung"}` : "",
        tpa ? "Jembatan Timbang · Kec. Pakal" : site.type === "TPS3R" ? "Smart Scale IoT · Hulu" : "Pencatatan Petugas · Hulu",
      ].filter(Boolean);
      return { id: site.id, type: site.type, tpa, kind, spot, ton, lines, sent: ton > 0 };
    }).filter(Boolean);
    const upstream = points.filter((p) => !p.tpa);
    $("#map-count").textContent = `${upstream.filter((p) => p.sent).length} dari ${upstream.length} TPS dan TPS3R`;
    if (!initMap()) {
      $("#map").innerHTML = '<div class="empty-note">Peta tidak bisa dimuat.</div>';
      return;
    }
    map.invalidateSize();
    lastMapState = { points, s };
    if (kecGeo) {
      computeKecInfo(points, s);
      if (changed("kec-info", kecInfo)) refreshKecLayer();
      if (kecLayer && !kecFitted && view === "titik") {
        map.fitBounds(kecLayer.getBounds(), { padding: [20, 20] });
        kecFitted = true;
      }
    } else {
      loadKecamatan();
    }
    for (const p of points) {
      const size = p.tpa ? [36, 49] : [26, 35];
      const html = `<b>${esc(p.lines[0])}</b><br>${p.lines.slice(1).map(esc).join("<br>")}`;
      const icon = () => L.divIcon({ className: "pin", html: pinSvg(p.kind), iconSize: size, iconAnchor: [size[0] / 2, size[1]], popupAnchor: [0, -size[1]] });
      let m = markers[p.id];
      if (!m) {
        m = markers[p.id] = L.marker(p.spot, { icon: icon(), zIndexOffset: p.tpa ? 1000 : 200 }).bindPopup(html).addTo(map);
        m.kind = p.kind;
      } else {
        if (m.kind !== p.kind) { m.setIcon(icon()); m.kind = p.kind; }
        if (m.getPopup().getContent() !== html) m.setPopupContent(html);
      }
      const el = m.getElement();
      el.dataset.tip = p.lines.join("\n");
      el.setAttribute("aria-label", p.lines.join(", "));
    }
  }

  async function loadDevices() {
    const [devices, entries, sites, s] = await Promise.all([api("/devices"), api("/entries?limit=500"), api("/sites"), api("/summary")]);
    drawMap(sites.items, devices.items, entries.items, s);
    $("#online-count").textContent = `${devices.items.filter((d) => d.online).length} dari ${devices.items.length} aktif`;
    list($("#devices"), devices.items, (d) => `<article class="dev ${d.online ? "on" : ""}">
      <i>${esc(d.site_id.split("-").pop())}</i><b>${esc(d.site_id)}</b>
      <small>${d.online ? "Aktif" : d.last_seen ? "Terakhir " + time(d.last_seen) : "Belum terhubung"}</small>
      <small>${d.rssi !== null ? esc(Number(d.rssi)) + " dBm · " : ""}antrean ${esc(Number(d.buffered) || 0)}</small></article>`, "Belum ada perangkat.");
    const feed = entries.items.filter((e) => e.source === "sensor").slice(0, 8);
    if (changed("feed", feed)) list($("#sensor-feed"), feed, entryCard, "Belum ada kiriman. Tekan KIRIM di Wokwi.");
  }

  async function loadModel() {
    if (!model) {
      model = IoT3D.create($("#viewer"));
      if (!model) return;
      model.setWeight(0);
    }
    const { items } = await api("/entries?limit=500");
    const last = items.find((e) => e.source === "sensor");
    if (last && last.id !== lastSensorId) {
      lastSensorId = last.id;
      model.setCategory(last.category);
      model.setWeight(last.weight_kg);
      $("#live-info").textContent = `${last.site_name}: ${fmt(last.weight_kg)} kg ${last.category}, ${time(last.created_at)}`;
    }
  }

  async function loadRecon() {
    const [r, s] = await Promise.all([api("/reconciliation?days=30"), api("/summary")]);
    const running = s.day_progress < 1;
    if (!changed("recon", [r, s.sim_date, running])) return;
    const tol = r.tolerance_pct;
    const items = r.items.map((d) => ({
      ...d, partial: running && d.sim_date === s.sim_date,
      diff: d.tpa_ton ? (d.selisih_ton / d.tpa_ton) * 100 : 0,
    }));
    const status = (d) => (!d.tpa_ton ? "Belum ada timbangan TPA" : d.anomali ? "Tidak cocok" : "Cocok");
    $("#tol-legend").textContent = `Batas toleransi ±${fmt(tol, 1)}%`;
    columns($("#recon-bars"), {
      unit: "selisih hulu terhadap TPA (%)", diverging: true, every: 7, empty: "Belum ada data untuk dicocokkan.",
      refs: [{ at: tol }, { at: -tol }],
      items: items.map((d) => ({
        value: d.diff, partial: d.partial, parts: [[d.diff, d.anomali ? "over" : "in"]],
        label: d.partial ? "Hari ini" : day(d.sim_date),
        tip: `${day(d.sim_date)}${d.partial ? " (sementara)" : ""}: ${status(d)}\nSelisih ${signed(d.diff)}% (${signed(d.selisih_ton)} ton)\nHulu ${fmt(d.hulu_ton)} t, TPA ${fmt(d.tpa_ton)} t`,
      })),
    });
    const newest = [...items].reverse();
    $("#recon-table").innerHTML = `<table><thead><tr><th>Tanggal</th><th>Hulu (t)</th><th>TPA (t)</th><th>Selisih</th><th>Status</th></tr></thead><tbody>${newest.map((d) =>
      `<tr><td>${day(d.sim_date)}${d.partial ? " (sementara)" : ""}</td><td>${fmt(d.hulu_ton)}</td><td>${fmt(d.tpa_ton)}</td><td>${signed(d.diff)}%</td><td>${status(d)}</td></tr>`).join("")}</tbody></table>`;
    const compared = items.filter((d) => d.tpa_ton > 0);
    const note = $("#recon-insight");
    note.hidden = !compared.length;
    if (compared.length) {
      const widest = compared.reduce((a, b) => (Math.abs(b.diff) > Math.abs(a.diff) ? b : a));
      note.textContent = `${compared.filter((d) => !d.anomali).length} dari ${compared.length} hari cocok. Selisih terbesar ${signed(widest.diff)}% pada ${day(widest.sim_date)}${widest.partial ? " (hari ini, belum selesai)" : ""}.`;
    }
    const bad = newest.filter((d) => d.anomali);
    $("#anomaly-title").textContent = `${bad.length} hari selisih lebih dari ${fmt(tol, 1)}%`;
    list($("#anomalies"), bad, (d) => `<article class="entry bad"><header><span>${day(d.sim_date)}${d.partial ? " (hari ini)" : ""}</span></header><b>${signed(d.diff)}%</b><p>${signed(d.selisih_ton)} ton</p><small>Hulu ${fmt(d.hulu_ton)} · TPA ${fmt(d.tpa_ton)}</small></article>`, "Semua cocok.");
  }

  function drawScenarios(w, pct) {
    const cap = w.kapasitas_ton;
    const ref = (word) => (w.referensi || []).find((x) => x.label.includes(word));
    const rows = [
      { name: "Sekarang (rata-rata 30 hari)", ton: w.baseline_masuk_ton },
      { name: `Pilihan Anda (${pct.toLocaleString("id-ID", { maximumFractionDigits: 2 })}%)`, ton: w.masuk_ton, on: true },
      { name: "Target Perwali (35,29%)", ton: ref("Perwali")?.masuk_ton },
      { name: "Titik impas (38,4%)", ton: ref("Impas")?.masuk_ton },
    ].filter((x) => x.ton !== undefined);
    const peak = Math.max(cap, w.baseline_masuk_ton);
    const step = niceStep(peak, 4);
    const max = Math.ceil(peak / step) * step;
    const x = (v) => (v / max) * 100;
    $("#wi-bars").innerHTML = `<div class="hbars">${rows.map((row) => {
      const over = Math.max(0, row.ton - cap);
      const text = `${row.name}\n${fmt(row.ton)} ton masuk per hari\n${over ? fmt(over) + " ton menumpuk" : "Muat di kapasitas"}`;
      return `<div class="hrow ${row.on ? "on" : ""}" ${mark(text)}><span>${row.name}</span><b>${fmt(row.ton)} t</b>
        <div class="track" data-anchor><div class="fill" style="width:${x(row.ton)}%"><em class="in" style="flex:${Math.min(cap, row.ton)} 1 0"></em>${over ? `<em class="over" style="flex:${over} 1 0"></em>` : ""}</div><i class="capline" style="left:${x(cap)}%"></i></div></div>`;
    }).join("")}<div class="axis">${Array.from({ length: Math.round(max / step) + 1 }, (_, i) => `<span style="left:${x(i * step)}%">${fmt(i * step)}</span>`).join("")}</div>
      <p class="cap-note">Garis putus-putus: kapasitas ${fmt(cap)} ton per hari</p></div>`;
  }

  let wiRequest = 0;
  async function loadWhatIf() {
    const pct = Number($("#wi").value), mine = ++wiRequest;
    $("#wi-pct").textContent = pct.toLocaleString("id-ID", { maximumFractionDigits: 2 }) + "%";
    const w = await api("/whatif?pct=" + pct);
    if (mine !== wiRequest) return;
    $("#wi-residu").textContent = fmt(w.residu_ton);
    $("#wi-note").textContent = `Tanpa pengurangan: ${fmt(Math.max(0, w.baseline_masuk_ton - w.kapasitas_ton))} ton`;
    $("#wi-masuk").textContent = fmt(w.masuk_ton);
    $("#wi-hemat").textContent = fmt(w.baseline_masuk_ton - w.masuk_ton);
    $("#wi-cap").textContent = fmt(w.kapasitas_ton);
    drawScenarios(w, pct);
  }

  async function loadSettings() {
    const s = await api("/settings");
    const f = $("#settings");
    f.kritis_residu_ton.value = s.kritis_residu_ton;
    f.recon_tolerance_pct.value = s.recon_tolerance_pct;
    f.observation_mode.checked = !!s.observation_mode;
  }

  const LOADERS = { ringkasan: () => Promise.all([loadSummary(), loadInsights()]), titik: loadDevices, alat: loadModel, cocok: loadRecon, simulasi: loadWhatIf, atur: loadSettings };

  async function refresh() {
    try {
      // Pengaturan tidak dipolling: akan menimpa isian yang sedang diketik.
      await Promise.all([view === "atur" ? null : LOADERS[view](), loadAlerts()]);
    } catch (err) {
      if (err.status === 401) location.replace("/login.html");
      else toast(err.status ? err.message : "Server tidak terjangkau.", true);
    }
  }

  function route() {
    hideTip();
    const wanted = location.hash.slice(1);
    view = TITLES[wanted] && (wanted !== "atur" || isAdmin) ? wanted : "ringkasan";
    $$("[data-view]").forEach((el) => (el.hidden = el.dataset.view !== view));
    $$("#tabs a").forEach((a) => (a.hash === "#" + view ? a.setAttribute("aria-current", "page") : a.removeAttribute("aria-current")));
    $("#page-title").textContent = TITLES[view];
    if (view === "atur") loadSettings().catch((e) => toast(e.message, true));
    refresh();
  }
  addEventListener("hashchange", route);

  $$("#mix-range button").forEach((btn) => btn.addEventListener("click", () => {
    mixRange = btn.dataset.range;
    $$("#mix-range button").forEach((b) => { b.classList.toggle("on", b === btn); b.setAttribute("aria-pressed", String(b === btn)); });
    drawMix();
  }));

  $$("#source-filter button").forEach((btn) => btn.addEventListener("click", () => {
    source = btn.dataset.source;
    $$("#source-filter button").forEach((b) => b.classList.toggle("on", b === btn));
    refresh();
  }));

  $$("[data-view-name]").forEach((b) => b.addEventListener("click", () => {
    model?.setView(b.dataset.viewName);
    $("#t-rotate").setAttribute("aria-pressed", "false");
  }));
  const toggle = (el, apply) => el.addEventListener("click", () => {
    const on = el.getAttribute("aria-pressed") !== "true";
    el.setAttribute("aria-pressed", String(on));
    apply(on);
  });
  toggle($("#t-explode"), (on) => model?.setExploded(on));
  toggle($("#t-rotate"), (on) => model?.setRotate(on));
  $("#t-download").addEventListener("click", () => model?.download());

  $("#wi").addEventListener("input", () => loadWhatIf().catch(() => {}));
  $$("[data-pct]").forEach((b) => b.addEventListener("click", () => {
    $("#wi").value = b.dataset.pct;
    loadWhatIf().catch(() => {});
  }));

  const act = async (job, done) => {
    try {
      await job();
      if (done) toast(done);
    } catch (err) {
      toast(err.message, true);
    }
  };

  $("#settings").addEventListener("submit", (e) => {
    e.preventDefault();
    const f = e.target;
    act(() => api("/settings", { method: "PUT", json: {
      kritis_residu_ton: Number(f.kritis_residu_ton.value),
      recon_tolerance_pct: Number(f.recon_tolerance_pct.value),
      observation_mode: f.observation_mode.checked ? 1 : 0,
    } }), "Tersimpan.");
  });

  let polling = null;
  function watchReplay() {
    const bar = $("#sim-progress");
    bar.hidden = false;
    clearInterval(polling);
    polling = setInterval(() => act(async () => {
      const st = await api("/sim/status");
      bar.max = st.total_steps || 40;
      bar.value = st.step;
      if (!st.running) {
        clearInterval(polling);
        bar.hidden = true;
        toast("Simulasi selesai.");
        loadAlerts();
      }
    }), 800);
  }
  $$("[data-replay]").forEach((b) => b.addEventListener("click", () => {
    if (!confirm("Ganti data simulasi dengan skenario baru dan hitung ulang peringatan? Data asli jembatan timbang, sensor, dan input petugas tetap ada.")) return;
    act(async () => {
      await api("/sim/replay", { method: "POST", json: { scenario: b.dataset.replay, speed: 4 } });
      watchReplay();
    }, "Simulasi berjalan.");
  }));
  $("#reset-data").addEventListener("click", () => {
    if (!confirm("Hapus data simulasi dan hitung ulang peringatan? Data asli jembatan timbang, sensor, dan input petugas tetap ada.")) return;
    act(async () => { await api("/sim/reset", { method: "POST" }); loadAlerts(); }, "Data simulasi dihapus.");
  });
  $("#export").addEventListener("click", () => act(async () => {
    const data = await api("/sipsn/export");
    const a = document.createElement("a");
    a.href = URL.createObjectURL(new Blob([JSON.stringify(data, null, 2)], { type: "application/json" }));
    a.download = `sipsn-${data.tanggal}.json`;
    a.click();
    URL.revokeObjectURL(a.href);
  }));

  route();
  setInterval(() => { if (!document.hidden && view !== "simulasi") refresh(); }, 3000);
})();
