/* Pemanggil API + sesi (cookie HttpOnly dikelola server). */
(function () {
  "use strict";

  async function api(path, options) {
    const opt = Object.assign({ credentials: "same-origin", headers: {} }, options);
    if (opt.json !== undefined) {
      opt.headers["Content-Type"] = "application/json";
      opt.body = JSON.stringify(opt.json);
      delete opt.json;
    }
    const res = await fetch("/api" + path, opt);
    const body = await res.json().catch(() => ({}));
    if (!res.ok) {
      const err = new Error(typeof body.detail === "string" ? body.detail : "Permintaan gagal.");
      err.status = res.status;
      throw err;
    }
    return body;
  }

  const esc = (v) =>
    String(v ?? "").replace(/[&<>"']/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" })[c]);

  const fmt = (v, digits = 0) =>
    v === null || v === undefined ? "-" : Number(v).toLocaleString("id-ID", { maximumFractionDigits: digits, minimumFractionDigits: digits });

  let toastTimer;
  function toast(message, bad) {
    let el = document.querySelector(".toast");
    if (!el) {
      el = document.createElement("div");
      el.className = "toast";
      el.setAttribute("role", "status");
      document.body.appendChild(el);
    }
    el.textContent = message;
    el.className = "toast show" + (bad ? " bad" : "");
    clearTimeout(toastTimer);
    toastTimer = setTimeout(() => el.classList.remove("show"), 3600);
  }

  const home = (user) => (user.role === "admin" ? "/dashboard.html" : "/pwa.html");

  async function logout() {
    try {
      await api("/auth/logout", { method: "POST" });
    } catch (_e) {
      // Cookie HttpOnly hanya bisa dihapus server: jangan pura-pura sudah keluar.
      toast("Belum bisa keluar. Sambungkan internet dulu.", true);
      return;
    }
    localStorage.removeItem("sigap_user");
    location.href = "/login.html";
  }

  // Foto profil: tampilkan foto asli bila ada, selain itu potret ilustrasi. Klik untuk mengganti.
  async function profilePhoto(box, name) {
    const show = (url) => (box.innerHTML = url ? `<img src="${esc(url)}" alt="">` : Scene.avatar(name));
    show(null);
    const input = Object.assign(document.createElement("input"), { type: "file", accept: "image/jpeg,image/png,image/webp", hidden: true });
    box.after(input);
    box.setAttribute("role", "button");
    box.tabIndex = 0;
    box.title = "Ganti foto";
    box.setAttribute("aria-label", "Ganti foto profil");
    box.addEventListener("click", () => input.click());
    box.addEventListener("keydown", (e) => { if (e.key === "Enter" || e.key === " ") { e.preventDefault(); input.click(); } });
    input.addEventListener("change", async () => {
      if (!input.files[0]) return;
      const body = new FormData();
      body.append("photo", input.files[0]);
      try {
        show((await api("/profile/photo", { method: "POST", body })).photo);
        toast("Foto tersimpan.");
      } catch (err) {
        toast(err.message, true);
      }
      input.value = "";
    });
    try { show((await api("/profile")).photo); } catch (_e) { /* offline: tetap ilustrasi */ }
  }

  window.App = { api, esc, fmt, toast, home, logout, profilePhoto };
})();
