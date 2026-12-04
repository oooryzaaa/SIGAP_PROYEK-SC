const CACHE_NAME = "sigap-pwa-v16";
const SHELL_FILES = [
  "/pwa.html",
  "/login.html",
  "/css/auth.css",
  "/js/auth.js",
  "/css/theme.css",
  "/css/pwa.css",
  "/js/loader.js",
  "/js/api.js",
  "/js/scene.js",
  "/js/pwa.js",
  "/layanan.html",
  "/css/layanan.css",
  "/js/layanan.js",
  "/manifest.json",
  "/assets/logo.png",
  "/assets/truk-sampah-3d.png",
  "/assets/hp-3d-pwa.png",
  "/assets/hp-3d-layanan.png",
  "/assets/surabaya/sura-baya.png",
  "/assets/surabaya/sura-baya-siluet.png",
  "/assets/surabaya-kecamatan.geojson"
];

self.addEventListener("install", (event) => {
  self.skipWaiting();
  event.waitUntil(
    caches.open(CACHE_NAME).then((cache) => cache.addAll(SHELL_FILES))
  );
});

self.addEventListener("activate", (event) => {
  event.waitUntil(
    caches
      .keys()
      .then((keys) =>
        Promise.all(
          keys.filter((k) => k !== CACHE_NAME).map((k) => caches.delete(k))
        )
      )
      .then(() => self.clients.claim())
  );
});

self.addEventListener("fetch", (event) => {
  if (event.request.method !== "GET" || event.request.url.includes("/api/")) {
    return;
  }

  event.respondWith(
    fetch(event.request)
      .then((resp) => {
        if (resp && resp.ok && resp.type === "basic") {
          const copy = resp.clone();
          caches.open(CACHE_NAME).then((cache) => cache.put(event.request, copy));
        }
        return resp;
      })
      .catch(() =>
        caches.match(event.request).then((cached) => {
          if (cached) return cached;
          if (event.request.mode === "navigate" && new URL(event.request.url).pathname === "/pwa.html") {
            return caches.match("/pwa.html");
          }
          return new Response("Offline", { status: 503, statusText: "Offline" });
        })
      )
  );
});
