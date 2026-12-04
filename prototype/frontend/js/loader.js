/* Layar muat SIGAP: truk sampah melaju sampai halaman siap. Dimuat di <head>, tanpa ketergantungan. */
(function () {
  "use strict";
  const css = `
  #loader{position:fixed;inset:0;z-index:1000;display:grid;place-content:center;justify-items:center;gap:14px;background:linear-gradient(115deg,#addf80,#7edc78);transition:opacity .25s}
  #loader.done{opacity:0;pointer-events:none}
  #loader .card{display:grid;justify-items:center;gap:10px;padding:28px 34px;background:#fff;border-radius:34px;box-shadow:0 30px 60px -28px rgba(32,92,30,.38);font:600 1rem Outfit,"Century Gothic",sans-serif;color:#1b6b36}
  #loader img{width:56px;height:56px}
  #loader svg{width:190px;height:60px;overflow:hidden}
  #loader .truck{animation:ld-drive 1.6s linear infinite}
  #loader .road{stroke-dasharray:10 8;animation:ld-road .5s linear infinite}
  @keyframes ld-drive{from{transform:translateX(-90px)}to{transform:translateX(200px)}}
  @keyframes ld-road{to{stroke-dashoffset:18}}
  @media (prefers-reduced-motion:reduce){#loader,#loader *{animation:none!important;transition:none!important}#loader .truck{transform:translateX(56px)}}`;
  const box = document.createElement("div");
  box.id = "loader";
  box.setAttribute("role", "status");
  box.innerHTML = `<style>${css}</style><div class="card"><img src="/assets/logo.png" alt="">
    <svg viewBox="0 0 190 60" aria-hidden="true"><path class="road" d="M0 55H190" stroke="#96d435" stroke-width="4"/>
      <g class="truck"><g transform="translate(0 12)"><rect width="52" height="30" rx="7" fill="#1b6b36"/><path d="M54 8h16l10 12v10H54z" fill="#96d435"/><path d="M59 12h9l6 8H59z" fill="#dff4f7"/><path d="M14 8c12 0 20 6 22 15-12 1-21-5-22-15z" fill="#96d435"/>
      <circle cx="14" cy="33" r="7" fill="#2f3338"/><circle cx="40" cy="33" r="7" fill="#2f3338"/><circle cx="68" cy="33" r="7" fill="#2f3338"/></g></g></svg>
    <span>Memuat SIGAP</span></div>`;
  document.documentElement.appendChild(box);
  document.documentElement.classList.add("loading");

  let gone = false;
  const hide = () => {
    if (gone) return;
    gone = true;
    document.documentElement.classList.remove("loading");
    box.classList.add("done");
    setTimeout(() => box.remove(), 300);
  };
  // Siap = halaman dan huruf selesai dimuat. Batas keras 4 detik agar tidak pernah macet.
  const loaded = new Promise((done) => (document.readyState === "complete" ? done() : addEventListener("load", done, { once: true })));
  loaded.then(() => document.fonts && document.fonts.ready).then(hide, hide);
  setTimeout(hide, 4000);
})();
