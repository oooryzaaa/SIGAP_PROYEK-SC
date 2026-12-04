(function () {
  "use strict";
  const $ = (s) => document.querySelector(s);
  document.documentElement.classList.add("js");
  const pct = (v, d = 2) => v.toLocaleString("id-ID", { maximumFractionDigits: d });

  $("#hero-art").innerHTML = Scene.hero();
  const hero = $("#beranda");
  const paintSky = () => ($("#hero-sky").innerHTML = Scene.day(hero.clientWidth, hero.clientHeight));
  paintSky();
  addEventListener("resize", paintSky);
  // Panorama footer digambar sesuai lebar wadah; digambar ulang hanya bila lebarnya berubah.
  const art = $("#outro-art");
  let artWidth = 0;
  new ResizeObserver(() => {
    const w = art.clientWidth;
    if (!w || w === artWidth) return;
    artWidth = w;
    art.innerHTML = Scene.skyline(w, art.clientHeight);
    $("#outro-sky").innerHTML = Scene.night(w, art.parentElement.clientHeight);
  }).observe(art);
  // Bukit penyambung: warna paling depan = warna bagian berikutnya.
  const parts = [...document.querySelectorAll(".sheet > section, .sheet > footer")];
  const bg = (el) => getComputedStyle(el).getPropertyValue("--bg").trim() || "#ffffff";
  parts.slice(0, -1).forEach((el, i) => el.insertAdjacentHTML("beforeend", Scene.wave("#cdeaa0", "#9fd65a", bg(parts[i + 1]))));
  document.querySelectorAll("[data-leaf]").forEach((el) => (el.innerHTML = Scene.leaf(el.dataset.leaf)));
  $("#sky").innerHTML = `<svg class="scene" viewBox="0 0 1200 160" preserveAspectRatio="xMaxYMin slice">${Scene.bird(720, 10, 0.65, 0, -5)}${Scene.bird(775, 22, 0.8, 2, 4)}${Scene.bird(688, 24, 0.45, 3, -8)}</svg>`;

  /* Pembagian 1.624 ton: diagram Sankey editorial terbuka tanpa kartu (61,6% diolah PSEL vs 38,4% menumpuk). */
  const factory = (x, y, k) => `<g transform="translate(${x} ${y}) scale(${k})">`
    + `<ellipse cx="0" cy="4" rx="82" ry="6" fill="#cfe2c3"/>`
    + `<path d="M-68 0V-58L-35-38V-58L-2-38V-58L32-38V-58H58V0Z" fill="#eef5ee" stroke="#c8d8c9" stroke-width="1.5" stroke-linejoin="round"/>`
    + `<path d="M22-38L32-58H58V0H22Z" fill="#dfeae1"/>`
    + `<rect x="38" y="-98" width="20" height="98" rx="3" fill="#cfdcd3" stroke="#bac9be" stroke-width="1.2"/>`
    + `<rect x="38" y="-92" width="20" height="7" fill="#0f4a3b"/>`
    + `<path d="M-64-16C-64-32-44-32-44-16V0H-64Z" fill="#5fae20"/><path d="M-54-28V0" stroke="#3d7d18" stroke-width="1.5"/>`
    + `<rect x="-34" y="-26" width="16" height="14" rx="2" fill="#7fb7c4"/><rect x="-10" y="-26" width="16" height="14" rx="2" fill="#7fb7c4"/><rect x="14" y="-26" width="14" height="14" rx="2" fill="#5fa2b0"/>`
    + `<circle cx="48" cy="-112" r="9" fill="#dfece3"/><circle cx="60" cy="-126" r="12" fill="#ebf4ed"/>`
    + `<rect x="-76" y="0" width="152" height="6" rx="3" fill="#2e7d32"/>`
    + `</g>`;
  const mound = Scene.heap;
  function split(narrow) {
    const defs = `<defs>
      <filter id="sk-trunk" x="-12%" y="-14%" width="124%" height="132%"><feDropShadow dx="0" dy="8" stdDeviation="10" flood-color="#174a14" flood-opacity=".14"/></filter>
      <linearGradient id="flow-ok" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#87cd2e"/><stop offset=".55" stop-color="#3c9e35"/><stop offset=".9" stop-color="#1d7036"/><stop offset="1" stop-color="#1d7036" stop-opacity=".28"/></linearGradient>
      <linearGradient id="flow-over" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#f2a036"/><stop offset=".55" stop-color="#df5f2d"/><stop offset=".9" stop-color="#b8401f"/><stop offset="1" stop-color="#b8401f" stop-opacity=".28"/></linearGradient>
      <linearGradient id="flow-ok-v" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#87cd2e"/><stop offset=".55" stop-color="#3c9e35"/><stop offset=".86" stop-color="#1d7036"/><stop offset="1" stop-color="#1d7036" stop-opacity="0"/></linearGradient>
      <linearGradient id="flow-over-v" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#f2a036"/><stop offset=".55" stop-color="#df5f2d"/><stop offset=".86" stop-color="#b8401f"/><stop offset="1" stop-color="#b8401f" stop-opacity="0"/></linearGradient>
      <linearGradient id="intake-grad" x1="0" y1="0" x2="0.15" y2="1"><stop offset="0" stop-color="#489e26"/><stop offset=".55" stop-color="#287c35"/><stop offset="1" stop-color="#175a2b"/></linearGradient>
    </defs>`;
    if (narrow) {
      const body = `${defs}
        <path d="M134 108C134 176 48 176 48 244C48 262 146 262 146 244C146 176 268 176 268 108Z" fill="url(#flow-ok-v)"/>
        <path d="M268 108C268 176 250 176 250 244C250 262 320 262 320 244C320 176 354 176 354 108Z" fill="url(#flow-over-v)"/>
        <path d="M150 120C150 176 66 178 66 232" stroke="#fff" stroke-opacity=".24" stroke-width="4" stroke-linecap="round" fill="none"/>
        <path d="M282 120C282 176 266 178 266 232" stroke="#fff" stroke-opacity=".22" stroke-width="3.5" stroke-linecap="round" fill="none"/>
        <ellipse cx="60" cy="86" rx="46" ry="6" fill="#d3e6c2"/>
        ${Scene.truck(18, 46, 0.94)}
        <rect x="118" y="10" width="250" height="102" rx="20" fill="url(#intake-grad)" filter="url(#sk-trunk)"/>
        <rect x="132" y="106" width="134" height="5" rx="2.5" fill="#96d435"/><rect x="270" y="106" width="84" height="5" rx="2.5" fill="#f2a51a"/>
        <g text-anchor="middle" font-family="Outfit, sans-serif">
          <text x="243" y="58" font-size="34" font-weight="800" fill="#fff">1.624</text>
          <text x="243" y="82" font-size="14" font-weight="500" fill="#e4f5c4">ton masuk tiap hari</text>
          <text x="128" y="190" font-size="16" font-weight="700" fill="#fff">61,6%</text>
          <text x="294" y="190" font-size="16" font-weight="700" fill="#fff">38,4%</text>
        </g>
        ${factory(96, 362, 0.78)}
        <g text-anchor="middle" font-family="Outfit, sans-serif">
          <text x="96" y="412" font-size="34" font-weight="800" fill="#1b6b36">1.000</text>
          <text x="96" y="436" font-size="14" font-weight="500" fill="#173b0c">ton sanggup diolah</text>
          <text x="96" y="458" font-size="11.5" fill="#555e65">Kapasitas PSEL gasifikasi</text>
        </g>
        <ellipse cx="284" cy="364" rx="68" ry="7" fill="#dfcfb8"/>
        ${mound(284, 362, 0.72)}${Scene.excavator(273, 300, 0.54)}
        <g text-anchor="middle" font-family="Outfit, sans-serif">
          <text x="284" y="412" font-size="34" font-weight="800" fill="#b8401f">624</text>
          <text x="284" y="436" font-size="14" font-weight="500" fill="#7a2712">ton menumpuk</text>
          <text x="284" y="458" font-size="11.5" fill="#555e65">Sisa ke blok timbunan</text>
        </g>`;
      return `<svg viewBox="0 0 380 476" role="img" aria-label="Dari 1.624 ton per hari yang masuk TPA Benowo, 1.000 ton sanggup diolah (61,6%) dan 624 ton menumpuk tiap hari (38,4%)">${body}</svg>`;
    }
    const wideBody = `${defs}
      <path d="M366 72C496 72 544 96 670 98C686 98 688 146 670 146C544 146 496 208 366 208Z" fill="url(#flow-ok)"/>
      <path d="M366 208C496 208 544 294 676 308C692 310 694 344 676 344C544 344 496 292 366 292Z" fill="url(#flow-over)"/>
      <path d="M380 88C498 88 546 110 652 112" stroke="#fff" stroke-opacity=".24" stroke-width="4.5" stroke-linecap="round" fill="none"/>
      <path d="M380 222C498 222 546 304 654 316" stroke="#fff" stroke-opacity=".2" stroke-width="4" stroke-linecap="round" fill="none"/>
      <ellipse cx="78" cy="212" rx="64" ry="8" fill="#d3e6c2"/>
      ${Scene.truck(28, 166, 1.16)}
      <rect x="166" y="64" width="206" height="236" rx="22" fill="url(#intake-grad)" filter="url(#sk-trunk)"/>
      <rect x="366" y="72" width="6" height="134" rx="3" fill="#96d435"/><rect x="366" y="209" width="6" height="83" rx="3" fill="#f2a51a"/>
      <g text-anchor="middle" font-family="Outfit, sans-serif">
        <text x="268" y="176" font-size="54" font-weight="800" fill="#fff">1.624</text>
        <text x="268" y="210" font-size="16" font-weight="500" fill="#e4f5c4">ton masuk tiap hari</text>
        <text x="518" y="138" font-size="22" font-weight="700" fill="#fff">61,6%</text>
        <text x="518" y="278" font-size="22" font-weight="700" fill="#fff">38,4%</text>
      </g>
      ${factory(734, 146, 1.04)}
      <g font-family="Outfit, sans-serif">
        <text x="836" y="102" font-size="50" font-weight="800" fill="#1b6b36">1.000</text>
        <text x="836" y="130" font-size="18" font-weight="500" fill="#173b0c">ton sanggup diolah</text>
        <text x="836" y="154" font-size="13.5" fill="#555e65">Kapasitas PSEL gasifikasi</text>
      </g>
      <ellipse cx="734" cy="346" rx="92" ry="9" fill="#dfcfb8"/>
      ${mound(734, 344, 0.88)}${Scene.excavator(720, 268, 0.66)}
      <g font-family="Outfit, sans-serif">
        <text x="836" y="294" font-size="50" font-weight="800" fill="#b8401f">624</text>
        <text x="836" y="322" font-size="18" font-weight="500" fill="#7a2712">ton menumpuk</text>
        <text x="836" y="346" font-size="13.5" fill="#555e65">Sisa residu ke blok timbunan</text>
      </g>`;
    return `<svg viewBox="0 0 1080 370" role="img" aria-label="Dari 1.624 ton per hari yang masuk TPA Benowo, 1.000 ton sanggup diolah (61,6%) dan 624 ton menumpuk tiap hari (38,4%)">${wideBody}</svg>`;
  }
  const narrowQuery = matchMedia("(max-width: 700px)");
  const drawSplit = () => ($("#split").innerHTML = split(narrowQuery.matches));
  narrowQuery.addEventListener("change", drawSplit);
  drawSplit();

  /* Tiga pintu data */
  const DOORS = {
    phone: '<rect x="18" y="6" width="28" height="52" rx="7" fill="#0f4a3b"/><rect x="22" y="13" width="20" height="34" rx="2" fill="#e4f5c4"/><circle cx="32" cy="30" r="7" fill="none" stroke="#3d7d18" stroke-width="3"/><circle cx="32" cy="52" r="2" fill="#fff"/>',
    scale: '<path d="M16 24h32l-4-14H20z" fill="#5fae20"/><rect x="8" y="26" width="48" height="8" rx="3" fill="#0f4a3b"/><rect x="14" y="34" width="36" height="22" rx="6" fill="#96d435"/><rect x="23" y="40" width="18" height="9" rx="2" fill="#0f4a3b"/>',
    bridge: `${Scene.truck(5, 17, 0.62)}<path d="M2 42h60v6H2z" fill="#0f4a3b"/><path d="M10 48h8v10h-8zM46 48h8v10h-8z" fill="#96d435"/>`,
  };
  document.querySelectorAll("[data-art]").forEach((li) => li.insertAdjacentHTML("afterbegin", `<svg viewBox="0 0 64 64" aria-hidden="true">${DOORS[li.dataset.art]}</svg>`));

  /* Jalur alur data: satu pulau kecil per perhentian */
  const ISLES = [
    () => Scene.smartScale(-26, 8, 0.82) + Scene.bins(26, 18, 0.6),
    () => `<path d="M-36-2a20 20 0 0 1 4-40 30 30 0 0 1 56-6 22 22 0 0 1 6 46z" fill="#fff"/><path d="M-14-24q14-14 28 0M-7-16q7-7 14 0" fill="none" stroke="#3d7d18" stroke-width="5" stroke-linecap="round"/><circle cy="-8" r="4" fill="#3d7d18"/>` + Scene.sacks(-28, 18, 0.6),
    () => Scene.weighbridge(-4, 14, 0.74),
    () => `<rect x="-52" y="-66" width="76" height="52" rx="9" fill="#0f4a3b"/>${[16, 28, 22, 36].map((h, i) => `<rect x="${-40 + i * 15}" y="${-22 - h}" width="9" height="${h}" rx="4" fill="${i === 3 ? "#e4572e" : "#96d435"}"/>`).join("")}<path d="M-24-14h20l6 18h-32z" fill="#dfe7ea"/>` + Scene.officer(36, 18, 0.62, true),
  ];
  const plate = '<path d="M0 46-70 14V2L0 34 70 2v12z" fill="#3d7d18"/><path d="M0 46V34L70 2v12z" fill="#2f6a12"/><path d="M0-30 70 2 0 34-70 2z" fill="#d9f59b" stroke="#fff" stroke-width="3"/>';
  document.querySelectorAll("#stops > li").forEach((li, i) => li.insertAdjacentHTML("afterbegin", `<svg class="isle" viewBox="-80 -86 160 136" aria-hidden="true">${plate}${ISLES[i]()}</svg>`));
  $("#hills").innerHTML = `<svg class="scene" viewBox="0 0 1200 600" preserveAspectRatio="none"><g data-depth="8"><path d="M-40 250C150 150 330 300 560 220S960 90 1240 190V700H-40Z" fill="#dcf2b4"/></g><g data-depth="4"><path d="M-40 400C220 310 420 450 690 370s400-60 550-10V700H-40Z" fill="#c4e88c"/></g></svg>`;

  /* Footage asli: putar saat terlihat */
  const vid = $("#vid");
  const reduce = matchMedia("(prefers-reduced-motion: reduce)").matches;
  if (!reduce) {
    new IntersectionObserver((es) => es.forEach((e) => { e.isIntersecting ? vid.play().catch(() => {}) : vid.pause(); }), { threshold: 0.4 }).observe(vid);
  }
  document.querySelectorAll(".reel-bar .chip").forEach((b) => b.addEventListener("click", () => {
    document.querySelectorAll(".reel-bar .chip").forEach((x) => x.setAttribute("aria-pressed", String(x === b)));
    vid.poster = b.dataset.poster; vid.src = b.dataset.src; vid.load();
    if (!reduce) vid.play().catch(() => {});
  }));

  /* Model alat */
  const model = IoT3D.create($("#viewer"), { zoom: false });
  if (model) {
    model.setWeight(240);
    document.querySelectorAll("[data-cat]").forEach((btn) =>
      btn.addEventListener("click", () => {
        document.querySelectorAll("[data-cat]").forEach((b) => b.setAttribute("aria-pressed", String(b === btn)));
        model.setCategory(btn.dataset.cat);
        model.setWeight({ organik: 240, anorganik: 85, residu: 130 }[btn.dataset.cat]);
      })
    );
    $("#btn-explode").addEventListener("click", (e) => {
      const on = e.currentTarget.getAttribute("aria-pressed") !== "true";
      e.currentTarget.setAttribute("aria-pressed", String(on));
      e.currentTarget.textContent = on ? "Rakit lagi" : "Bongkar alat";
      model.setExploded(on);
    });
  }

  /* Simulasi pengurangan */
  // Gunungan menyusut seiring pengurangan; tunas tampak ketika sisa habis.
  $("#heap").innerHTML = `<svg viewBox="0 0 400 220" aria-hidden="true"><path d="M10 192Q200 168 390 192V214Q200 200 10 214Z" fill="#96d435"/>
    ${[70, 125, 200, 276, 332].map((x) => `<path transform="translate(${x} 188)" d="M0 0v-16q-16 0-18-14 16-2 18 12 2-18 18-18 0 18-18 20" fill="#3d7d18" stroke="#3d7d18" stroke-width="2"/>`).join("")}
    <g id="gunung">${mound(0, 0, 1)}</g></svg>`;
  const BASE = 1623.95, CAP = 1000;
  const cut = $("#cut");
  function updateCut() {
    const p = Number(cut.value);
    const left = Math.max(0, BASE * (1 - p / 100) - CAP);
    $("#cut-value").textContent = pct(p) + "%";
    $("#left-ton").textContent = App.fmt(left);
    $("#gunung").setAttribute("transform", `translate(200 190) scale(${Math.sqrt(left / (BASE - CAP)) * 1.7})`);
  }
  cut.addEventListener("input", updateCut);
  document.querySelectorAll("[data-cut]").forEach((b) => b.addEventListener("click", () => { cut.value = b.dataset.cut; updateCut(); }));
  updateCut();

  /* Muncul saat digulir, hitung angka, titik navigasi */
  function countUp(el) {
    const end = Number(el.dataset.count), t0 = performance.now();
    if (matchMedia("(prefers-reduced-motion: reduce)").matches) { el.textContent = App.fmt(end); return; }
    const step = (t) => {
      const k = Math.min(1, (t - t0) / 1100);
      el.textContent = App.fmt(end * (1 - Math.pow(1 - k, 3)));
      if (k < 1) requestAnimationFrame(step);
    };
    requestAnimationFrame(step);
  }
  const reveal = new IntersectionObserver((entries) => entries.forEach((e) => {
    if (!e.isIntersecting) return;
    e.target.classList.add("seen");
    e.target.querySelectorAll("[data-count]").forEach(countUp);
    reveal.unobserve(e.target);
  }), { threshold: 0.2 });
  document.querySelectorAll(".block").forEach((el) => { el.classList.add("rise-in"); reveal.observe(el); });

  const dots = [...document.querySelectorAll(".dots a")];
  const spy = new IntersectionObserver((entries) => entries.forEach((e) => {
    if (e.isIntersecting) dots.forEach((d) => d.classList.toggle("on", d.hash === "#" + e.target.id));
  }), { rootMargin: "-45% 0px -45% 0px" });
  dots.forEach((d) => spy.observe($(d.hash)));

  Scene.parallax();

  App.api("/auth/me").then((user) => {
    $("#nav-cta").textContent = "Buka aplikasi";
    $("#nav-cta").href = App.home(user);
  }).catch(() => {});
})();
