(function () {
  "use strict";
  const $ = (s) => document.querySelector(s);
  const mode = document.body.dataset.mode;

  const art = $("#art");
  art.insertAdjacentHTML("afterbegin", Scene.city({ sky: true, variant: location.pathname.includes("register") ? "kapal" : "tugu" }));
  Scene.parallax(art);

  // Tepi sobek: polygon acak dengan seed tetap, mengikuti orientasi layar.
  function tear() {
    let seed = 7;
    const rnd = () => ((seed = (seed * 16807) % 2147483647) / 2147483647);
    const narrow = matchMedia("(max-width: 780px)").matches;
    const pts = [];
    for (let i = 0; i <= 48; i++) {
      const t = ((i / 48) * 100).toFixed(2);
      const bite = rnd() * (i % 2 ? 1 : 0.35);
      pts.push(narrow ? `${t}% ${(bite * 22).toFixed(1)}px` : `calc(100% - ${(bite * 34 + Math.sin(i / 4) * 12 + 12).toFixed(1)}px) ${t}%`);
    }
    $(".torn").style.clipPath = narrow ? `polygon(${pts.join(",")}, 100% 100%, 0 100%)` : `polygon(0 0, ${pts.join(",")}, 0 100%)`;
  }
  tear();
  addEventListener("resize", tear);

  document.querySelectorAll("[data-toggle]").forEach((btn) =>
    btn.addEventListener("click", () => {
      const input = $("#" + btn.dataset.toggle);
      const show = input.type === "password";
      input.type = show ? "text" : "password";
      btn.textContent = show ? "Tutup" : "Lihat";
    })
  );

  $("#form").addEventListener("submit", async (e) => {
    e.preventDefault();
    const error = $("#error"), submit = $("#submit");
    error.textContent = "";
    const data = Object.fromEntries(new FormData(e.target));
    if (mode === "register") {
      if (data.password !== data.confirm) return (error.textContent = "Konfirmasi kata sandi tidak sama.");
      delete data.confirm;
    }
    submit.disabled = true;
    try {
      const user = await App.api(`/auth/${mode}`, { method: "POST", json: data });
      localStorage.setItem("sigap_user", JSON.stringify(user));
      location.href = App.home(user);
    } catch (err) {
      error.textContent = err.status ? err.message : "Server tidak terjangkau.";
      submit.disabled = false;
    }
  });

  App.api("/auth/me").then((user) => location.replace(App.home(user))).catch(() => {});
})();
