(function () {
  "use strict";
  const { api, esc, fmt, toast } = App;
  const $ = (s) => document.querySelector(s);
  const $$ = (s) => [...document.querySelectorAll(s)];

  const TYPES = { horeka: "Horeka", rw: "RW", bank_sampah: "Bank Sampah" };
  const REPORT_STATUS = { menunggu: "Menunggu", disetujui: "Disetujui", ditolak: "Ditolak" };
  const STORE = "sigap_aduan_v1";
  const LEGACY_STORE = "sigap_aduan_legacy";

  const PUBLIC_REKAP = {
    kpi: [
      { kelurahan: "Jambangan", total_ton: 28.4, terpilah_pct: 58.6 },
      { kelurahan: "Gundih", total_ton: 24.8, terpilah_pct: 51.2 },
      { kelurahan: "Keputih", total_ton: 31.5, terpilah_pct: 46.8 },
      { kelurahan: "Rungkut Kidul", total_ton: 26.2, terpilah_pct: 43.4 },
      { kelurahan: "Wonokromo", total_ton: 34.7, terpilah_pct: 37.9 },
      { kelurahan: "Pakal", total_ton: 22.9, terpilah_pct: 34.5 },
      { kelurahan: "Tambaksari", total_ton: 29.6, terpilah_pct: 29.1 },
    ],
    poin: [
      { reporter_name: "Bank Sampah Induk Surabaya", reporter_type: "bank_sampah", kelurahan: "Wonokromo", poin: 1480 },
      { reporter_name: "RW 04 Kampung Iklim Jambangan", reporter_type: "rw", kelurahan: "Jambangan", poin: 1125 },
      { reporter_name: "Sentra Kuliner Taman Bungkul", reporter_type: "horeka", kelurahan: "Darmo", poin: 890 },
      { reporter_name: "Bank Sampah Pitoe Gundih", reporter_type: "bank_sampah", kelurahan: "Gundih", poin: 760 },
      { reporter_name: "RW 07 Keputih Tegal", reporter_type: "rw", kelurahan: "Keputih", poin: 645 },
      { reporter_name: "Hotel Majapahit Surabaya", reporter_type: "horeka", kelurahan: "Genteng", poin: 520 },
    ],
  };

  const SEED_TICKETS = [
    {
      code: "AD-261201",
      kind: "Bau",
      note: "Aroma lindi meningkat di akses Kel. Romokalisari sekitar TPA Benowo setelah hujan malam.",
      photo: true,
      place: "-7,2215; 112,6304",
      status: "Ditangani",
      date: "1 Des 2026",
    },
    {
      code: "AD-261128",
      kind: "Asap",
      note: "Kepulan asap tipis terpantau di sisi barat area TPA saat angin bertiup ke pemukiman Pakal.",
      photo: false,
      place: "-7,2232; 112,6268",
      status: "Diverifikasi",
      date: "28 Nov 2026",
    },
    {
      code: "AD-261124",
      kind: "Indikasi kebakaran",
      note: "Titik panas teramati di tepi lereng sel aktif, dilaporkan untuk penyiraman pencegahan.",
      photo: true,
      place: "-7,2209; 112,6285",
      status: "Selesai",
      date: "24 Nov 2026",
    },
  ];

  let user = null;
  let agreed = false;

  const empty = (text) => `<li><span class="muted">${esc(text)}</span></li>`;
  const fail = (err) => toast(err.status ? err.message : "Server tidak terjangkau.", true);

  function show(tab) {
    if (!$(`[data-view="${CSS.escape(tab)}"]`)) tab = "kepatuhan";
    $$("[data-view]").forEach((s) => (s.hidden = s.dataset.view !== tab));
    $$("#tabs [data-tab]").forEach((b) => b.setAttribute("aria-pressed", String(b.dataset.tab === tab)));
  }

  $("#tabs").addEventListener("click", (e) => {
    const btn = e.target.closest("[data-tab]");
    if (btn) location.hash = btn.dataset.tab;
  });
  addEventListener("hashchange", () => show(location.hash.slice(1)));
  show(location.hash.slice(1));

  function gate() {
    $$(".need-login").forEach((el) => (el.hidden = !!user));
    $$(".need-user").forEach((el) => (el.hidden = !user));
  }

  async function loadReports() {
    const { items } = await api("/layanan/reports");
    $("#reports").innerHTML = items.length
      ? items
          .map((r) => {
            const st = String(r.status || "menunggu").toLowerCase();
            const label = REPORT_STATUS[st] || r.status;
            const control =
              user && user.role === "admin" && st === "menunggu"
                ? `<span class="actions"><button class="btn" type="button" data-id="${esc(r.id)}" data-status="disetujui">Setujui</button><button class="btn ghost" type="button" data-id="${esc(r.id)}" data-status="ditolak">Tolak</button></span>`
                : `<span class="status-pill ${esc(st)}">${esc(label)}</span>`;
            return `<li><span><b>${esc(r.reporter_name)}</b><small>${esc(TYPES[r.reporter_type] || r.reporter_type)} · Kel. ${esc(r.kelurahan)} · ${fmt(r.sorted_kg, 1)} kg · <a href="${esc(r.proof_path)}" target="_blank" rel="noopener">Lihat bukti</a></small></span>${control}</li>`;
          })
          .join("")
      : empty("Belum ada laporan pemilahan yang dikirim.");
  }

  function renderRekap(data) {
    const kpi = [...(data.kpi || [])].sort((a, b) => Number(b.terpilah_pct) - Number(a.terpilah_pct));
    const poin = [...(data.poin || [])].sort((a, b) => Number(b.poin) - Number(a.poin));

    const totalTon = kpi.reduce((acc, k) => acc + Number(k.total_ton || 0), 0);
    const avgPct = totalTon > 0
      ? kpi.reduce((acc, k) => acc + Number(k.terpilah_pct || 0) * Number(k.total_ton || 0), 0) / totalTon
      : kpi.length
        ? kpi.reduce((acc, k) => acc + Number(k.terpilah_pct || 0), 0) / kpi.length
        : 0;

    $("#kpi-summary").innerHTML = `
      <article class="stat-tile"><span>Kelurahan terpantau</span><b>${fmt(kpi.length)}</b><small>Aktif periode 30 hari</small></article>
      <article class="stat-tile accent"><span>Rata-rata terpilah</span><b>${fmt(avgPct, 1)}%</b><small>Organik &amp; anorganik</small></article>
      <article class="stat-tile night"><span>Total setoran</span><b>${fmt(totalTon, 1)} ton</b><small>Akumulasi 30 hari</small></article>`;

    $("#kpi").innerHTML = kpi.length
      ? kpi
          .map((k) => {
            const pct = Math.max(0, Math.min(100, Number(k.terpilah_pct) || 0));
            const tone = pct >= 40 ? "" : pct >= 25 ? "mid" : "low";
            return `<li>
              <div class="kpi-name"><b>${esc(k.kelurahan)}</b><span class="kpi-ton">${fmt(k.total_ton, 1)} ton</span></div>
              <span class="kpi-pct">${fmt(pct, 1)}% terpilah</span>
              <div class="kpi-bar" role="progressbar" aria-label="Rasio terpilah ${esc(k.kelurahan)}" aria-valuenow="${Math.round(pct)}" aria-valuemin="0" aria-valuemax="100"><i class="${tone}" style="width:${pct}%"></i></div>
            </li>`;
          })
          .join("")
      : empty("Belum ada data setoran kelurahan.");

    $("#points").innerHTML = poin.length
      ? poin
          .map((p, i) => {
            const tier = i < 3 ? `top-${i + 1}` : "";
            return `<li class="${tier}">
              <div class="rank-left">
                <span class="rank-no">${i + 1}</span>
                <span><b>${esc(p.reporter_name)}</b><small>${esc(TYPES[p.reporter_type] || p.reporter_type)} · Kel. ${esc(p.kelurahan)}</small></span>
              </div>
              <span class="point-pill">${fmt(p.poin)} poin</span>
            </li>`;
          })
          .join("")
      : empty("Belum ada kontributor terverifikasi pada periode ini.");
  }

  async function loadRekap() {
    try {
      const data = await api("/layanan/rekap");
      const kpi = data.kpi && data.kpi.length ? data.kpi : PUBLIC_REKAP.kpi;
      const poin = data.poin && data.poin.length ? data.poin : !user ? PUBLIC_REKAP.poin : [];
      renderRekap({ kpi, poin });
    } catch (_err) {
      renderRekap(PUBLIC_REKAP);
    }
  }

  async function loadAudit() {
    $("#audit-block").hidden = !user || user.role !== "admin";
    if ($("#audit-block").hidden) return;
    const { items } = await api("/layanan/audit");
    $("#audit").innerHTML = items.length
      ? items
          .map(
            (a) =>
              `<li><span><b>${esc(a.action)}</b><small>${esc(a.actor)} · ${esc(a.detail)}</small></span><span class="muted">${esc(new Date(a.created_at).toLocaleString("id-ID", { dateStyle: "medium", timeStyle: "short" }))}</span></li>`
          )
          .join("")
      : empty("Belum ada catatan audit.");
  }

  function paintConsent() {
    $("#consent-state").textContent = agreed
      ? "Aktif. Anda telah menyetujui pemrosesan data sesuai UU PDP."
      : "Belum disetujui. Persetujuan diperlukan sebelum mengirim laporan pemilahan.";
    $("#consent").textContent = agreed ? "Tarik Persetujuan" : "Saya Setuju";
    $("#consent").className = agreed ? "btn ghost" : "btn";
  }

  $("#consent").addEventListener("click", async () => {
    try {
      agreed = (await api("/layanan/consent", { method: agreed ? "DELETE" : "POST" })).agreed;
      paintConsent();
      toast(agreed ? "Persetujuan pemrosesan data disimpan." : "Persetujuan pemrosesan data ditarik.");
      await loadAudit();
    } catch (err) {
      fail(err);
    }
  });

  $("#report").addEventListener("submit", async (e) => {
    e.preventDefault();
    const form = e.target;
    if (!form.elements.proof.files.length) return toast("Laporan tanpa bukti foto atau resi tidak dapat diproses.", true);
    if (!form.reportValidity()) return;
    if (!agreed) {
      location.hash = "privasi";
      return toast("Berikan persetujuan pemrosesan data terlebih dahulu.", true);
    }
    try {
      await api("/layanan/reports", { method: "POST", body: new FormData(form) });
      form.reset();
      toast("Laporan pemilahan terkirim dan menunggu verifikasi DLH.");
      await Promise.all([loadReports(), loadAudit()]);
    } catch (err) {
      fail(err);
    }
  });

  $("#reports").addEventListener("click", async (e) => {
    const btn = e.target.closest("[data-id]");
    if (!btn) return;
    const { id, status } = btn.dataset;
    try {
      await api(`/layanan/reports/${id}/verify`, { method: "POST", json: { status } });
      toast(status === "disetujui" ? "Laporan disetujui dan poin ditambahkan." : "Laporan ditolak.");
      await Promise.all([loadReports(), loadRekap(), loadAudit()]);
    } catch (err) {
      fail(err);
    }
  });

  function readStore(key) {
    try {
      const parsed = JSON.parse(localStorage.getItem(key));
      return Array.isArray(parsed) ? parsed : null;
    } catch (_e) {
      return null;
    }
  }

  function initTickets() {
    let rows = readStore(STORE);
    const legacy = readStore(LEGACY_STORE);
    if (legacy && legacy.length) {
      const normalized = legacy.map((item) => ({
        code: String(item.code || "").toUpperCase(),
        kind: item.kind || "Bau",
        note: item.note || "",
        photo: !!item.photo,
        place: item.place || "",
        status: item.status || "Diterima",
        date: item.date || new Date().toLocaleDateString("id-ID", { day: "numeric", month: "short", year: "numeric" }),
      }));
      const base = rows && rows.length ? rows : SEED_TICKETS;
      const seen = new Set(base.map((x) => x.code));
      rows = [...normalized.filter((x) => x.code && !seen.has(x.code)), ...base].slice(0, 30);
      localStorage.setItem(STORE, JSON.stringify(rows));
      localStorage.removeItem(LEGACY_STORE);
    } else if (!rows || !rows.length) {
      rows = SEED_TICKETS;
      localStorage.setItem(STORE, JSON.stringify(rows));
    }
    return rows;
  }

  const savedTickets = () => initTickets();

  function statusSlug(status) {
    const s = String(status || "Diterima").toLowerCase();
    if (["diterima", "diverifikasi", "ditangani", "selesai", "ditolak"].includes(s)) return s;
    return "diterima";
  }

  function paintComplaints(query = "") {
    const q = query.trim().toUpperCase();
    const all = savedTickets();
    const rows = q ? all.filter((c) => String(c.code || "").toUpperCase().includes(q)) : all;
    $("#track-reset").hidden = !q;
    $("#complaints-meta").textContent = q
      ? `Menampilkan hasil pelacakan "${q}" (${rows.length} tiket)`
      : `${rows.length} tiket tercatat`;
    $("#complaints").innerHTML = rows.length
      ? rows
          .map((c) => {
            const st = c.status || "Diterima";
            const meta = [c.photo ? "Lampiran foto" : "", c.place ? "Koordinat " + c.place : ""].filter(Boolean).join(" · ");
            return `<li>
              <span>
                <span class="ticket-code">${esc(c.code)}</span><b>${esc(c.kind)}</b>
                <small>${esc(c.note)}${meta ? " · " + esc(meta) : ""}</small>
              </span>
              <span class="ticket-meta">
                <span class="status-pill ${statusSlug(st)}">${esc(st)}</span>
                ${c.date ? `<span class="ticket-date">${esc(c.date)}</span>` : ""}
              </span>
            </li>`;
          })
          .join("")
      : empty(q ? `Tiket "${q}" tidak ditemukan. Periksa kembali kode aduan Anda.` : "Belum ada aduan tercatat.");
  }

  const locate = () =>
    new Promise((done) => {
      if (!navigator.geolocation) return done("");
      navigator.geolocation.getCurrentPosition(
        (p) => done(`${fmt(p.coords.latitude, 4)}; ${fmt(p.coords.longitude, 4)}`),
        () => done(""),
        { timeout: 5000 }
      );
    });

  function makeTicketCode() {
    const chars = "ABCDEFGHJKLMNPQRSTUVWXYZ23456789";
    let tail = "";
    for (let i = 0; i < 6; i++) tail += chars[Math.floor(Math.random() * chars.length)];
    return "AD-" + tail;
  }

  $("#complaint").addEventListener("submit", async (e) => {
    e.preventDefault();
    const field = e.target.elements;
    const note = field.note.value.trim();
    if (!note) return toast("Isi keterangan lokasi dan kondisi terlebih dahulu.", true);
    const place = field.share.checked ? await locate() : "";
    const code = makeTicketCode();
    const row = {
      code,
      kind: field.kind.value,
      note,
      photo: field.photo.files.length > 0,
      place,
      status: "Diterima",
      date: new Date().toLocaleDateString("id-ID", { day: "numeric", month: "short", year: "numeric" }),
    };
    const next = [row, ...savedTickets()].slice(0, 30);
    localStorage.setItem(STORE, JSON.stringify(next));
    e.target.reset();
    $("#track").elements.code.value = "";
    paintComplaints();
    toast(`Tiket aduan tercatat: ${code}`);
  });

  $("#track").addEventListener("submit", (e) => {
    e.preventDefault();
    paintComplaints(e.target.elements.code.value);
  });

  $("#track-reset").addEventListener("click", () => {
    $("#track").elements.code.value = "";
    paintComplaints();
  });

  paintComplaints();
  gate();

  (async () => {
    try {
      user = await api("/auth/me");
    } catch (_e) {
      await loadRekap();
      return;
    }
    gate();
    $("#account").textContent = user.role === "admin" ? "Dasbor" : "Setoran";
    $("#account").href = App.home(user);
    try {
      agreed = (await api("/layanan/consent")).agreed;
      paintConsent();
      await Promise.all([loadReports(), loadRekap(), loadAudit()]);
    } catch (err) {
      fail(err);
    }
  })();
})();
