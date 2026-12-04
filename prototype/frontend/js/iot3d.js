/* Model 3D Smart Scale SIGAP (Three.js). Dipakai di beranda dan dasbor. */
(function () {
  "use strict";

  const COLORS = { organik: 0x5fae20, anorganik: 0xf2b21a, residu: 0x7c8a94 };

  function roundedBox(w, h, d, r, color, extra) {
    const s = new THREE.Shape();
    const x = -w / 2, y = -d / 2;
    s.moveTo(x + r, y);
    s.lineTo(x + w - r, y);
    s.quadraticCurveTo(x + w, y, x + w, y + r);
    s.lineTo(x + w, y + d - r);
    s.quadraticCurveTo(x + w, y + d, x + w - r, y + d);
    s.lineTo(x + r, y + d);
    s.quadraticCurveTo(x, y + d, x, y + d - r);
    s.lineTo(x, y + r);
    s.quadraticCurveTo(x, y, x + r, y);
    const bevel = Math.min(0.025, h / 4);
    const geo = new THREE.ExtrudeGeometry(s, { depth: h - bevel * 2, bevelEnabled: true, bevelThickness: bevel, bevelSize: bevel, bevelSegments: 3, curveSegments: 10 });
    geo.rotateX(-Math.PI / 2);
    geo.translate(0, -h / 2 + bevel, 0);
    const mesh = new THREE.Mesh(geo, new THREE.MeshStandardMaterial(Object.assign({ color, roughness: 0.62, metalness: 0.04 }, extra)));
    mesh.castShadow = true;
    mesh.receiveShadow = true;
    return mesh;
  }

  function cyl(r1, r2, h, color, extra) {
    const mesh = new THREE.Mesh(new THREE.CylinderGeometry(r1, r2, h, 40), new THREE.MeshStandardMaterial(Object.assign({ color, roughness: 0.55 }, extra)));
    mesh.castShadow = true;
    mesh.receiveShadow = true;
    return mesh;
  }

  const at = (obj, x, y, z, parent) => {
    obj.position.set(x, y, z);
    parent.add(obj);
    return obj;
  };

  function create(container, options) {
    if (typeof THREE === "undefined") {
      container.textContent = "Model 3D tidak dapat dimuat.";
      return null;
    }
    const opts = Object.assign({ labels: true, zoom: true }, options);
    let renderer;
    try {
      renderer = new THREE.WebGLRenderer({ antialias: true, alpha: true, preserveDrawingBuffer: true });
    } catch (_e) {
      container.textContent = "Peramban ini tidak mendukung WebGL.";
      return null;
    }
    renderer.setPixelRatio(Math.min(devicePixelRatio, 2));
    renderer.shadowMap.enabled = true;
    renderer.shadowMap.type = THREE.PCFSoftShadowMap;
    renderer.domElement.style.touchAction = "pan-y";
    renderer.domElement.setAttribute("aria-label", "Model 3D Smart Scale, geser untuk memutar");
    container.appendChild(renderer.domElement);

    const scene = new THREE.Scene();
    const camera = new THREE.PerspectiveCamera(33, 1, 0.1, 50);
    scene.add(new THREE.HemisphereLight(0xffffff, 0x9ccf7a, 0.78));
    const sun = new THREE.DirectionalLight(0xffffff, 0.62);
    sun.position.set(3.5, 6, 3);
    sun.castShadow = true;
    sun.shadow.mapSize.set(1024, 1024);
    sun.shadow.radius = 6;
    Object.assign(sun.shadow.camera, { left: -3, right: 3, top: 3, bottom: -3 });
    scene.add(sun);

    const root = new THREE.Group();
    scene.add(root);
    const parts = []; // { obj, base, lift }
    const part = (obj, lift) => {
      parts.push({ obj, base: obj.position.clone(), lift: new THREE.Vector3(...lift) });
      return obj;
    };
    const group = (x, y, z, lift) => part(at(new THREE.Group(), x, y, z, root), lift);

    // Alas pulau berlapis (senada dengan tema kertas)
    at(cyl(2.25, 2.25, 0.1, 0xbfe573), 0, -0.2, 0, root);
    at(cyl(2.0, 2.0, 0.1, 0xa2d84a), 0, -0.1, 0, root);
    for (const [x, z, s] of [[-1.7, -0.6, 1], [-1.45, -1.15, 0.7], [1.55, -1.15, 0.85], [1.75, 0.55, 0.6]]) {
      at(cyl(0.03 * s, 0.045 * s, 0.34 * s, 0x8a6a45), x, 0.12 * s, z, root);
      const crown = new THREE.Mesh(new THREE.IcosahedronGeometry(0.2 * s, 1), new THREE.MeshStandardMaterial({ color: 0x4f9a1c, flatShading: true }));
      crown.castShadow = true;
      at(crown, x, 0.4 * s, z, root);
    }

    // Rangka bawah + 4 load cell
    const frame = group(-0.3, 0.07, 0, [0, 0, 0]);
    frame.add(roundedBox(1.5, 0.08, 1.25, 0.16, 0x2f3b35));
    const cells = group(-0.3, 0.17, 0, [0, 0.28, 0]);
    for (const x of [-0.55, 0.55]) for (const z of [-0.43, 0.43]) {
      at(cyl(0.11, 0.13, 0.1, 0xc9d1d6, { metalness: 0.55, roughness: 0.3 }), x, 0, z, cells);
      at(cyl(0.05, 0.05, 0.04, 0x1b6b36), x, 0.07, z, cells);
    }

    // Dek timbang
    const deck = group(-0.3, 0.3, 0, [0, 0.58, 0]);
    deck.add(roundedBox(1.62, 0.11, 1.36, 0.2, 0xffffff));
    at(roundedBox(1.36, 0.025, 1.1, 0.14, 0xdfe8da, { metalness: 0.25 }), 0, 0.066, 0, deck);
    at(roundedBox(1.64, 0.035, 1.38, 0.2, 0x96d435), 0, -0.045, 0, deck);

    // Bin pilah
    const bin = group(-0.3, 0.8, 0, [0, 1.15, 0]);
    const binMat = new THREE.MeshStandardMaterial({ color: COLORS.organik, roughness: 0.5 });
    const body = roundedBox(0.86, 0.8, 0.74, 0.17, COLORS.organik);
    body.material = binMat;
    bin.add(body);
    const lid = roundedBox(0.96, 0.1, 0.84, 0.2, 0x1b6b36);
    at(lid, 0, 0.45, 0, bin);
    at(roundedBox(0.3, 0.06, 0.09, 0.03, 0xffffff), 0, 0.53, 0.18, bin);
    const badge = at(cyl(0.17, 0.17, 0.02, 0xffffff), 0, 0.02, 0.4, bin);
    badge.rotation.x = Math.PI / 2;
    const logoTex = new THREE.TextureLoader().load("/assets/logo.png");
    at(new THREE.Mesh(new THREE.PlaneGeometry(0.27, 0.27), new THREE.MeshBasicMaterial({ map: logoTex, transparent: true, depthWrite: false, polygonOffset: true, polygonOffsetFactor: -4 })), 0, 0.02, 0.425, bin);

    // Tiang + kepala kontrol
    at(cyl(0.2, 0.25, 0.09, 0x2f3b35), 1.0, 0.07, -0.1, root);
    at(cyl(0.055, 0.055, 1.35, 0xdfe5e8, { metalness: 0.5, roughness: 0.3 }), 1.0, 0.78, -0.1, root);

    const head = group(1.0, 1.62, 0, [0.18, 0.15, 0]);
    head.add(roundedBox(0.78, 0.62, 0.2, 0.05, 0xf8faf6));
    const front = part(at(new THREE.Group(), 0, 0, 0.125, head), [0, 0, 0.75]);
    at(roundedBox(0.7, 0.55, 0.045, 0.02, 0x143d2c), 0, 0, 0, front);

    const oled = document.createElement("canvas");
    oled.width = 256;
    oled.height = 128;
    const oledTex = new THREE.CanvasTexture(oled);
    at(new THREE.Mesh(new THREE.PlaneGeometry(0.58, 0.29), new THREE.MeshBasicMaterial({ map: oledTex })), 0, 0.09, 0.03, front);

    const buttons = {};
    ["organik", "anorganik", "residu", "kirim"].forEach((key, i) => {
      const btn = cyl(0.048, 0.055, 0.045, key === "kirim" ? 0x2f86d6 : COLORS[key]);
      btn.rotation.x = Math.PI / 2;
      buttons[key] = at(btn, -0.225 + i * 0.15, -0.16, 0.045, front);
    });
    const led = at(cyl(0.022, 0.022, 0.03, 0x7dff6a, { emissive: 0x3ecf2e }), 0.29, 0.22, 0.035, front);
    led.rotation.x = Math.PI / 2;

    // Elektronik di balik penutup (terlihat saat dibongkar)
    const esp = part(at(new THREE.Group(), -0.15, 0.03, 0.09, head), [-0.55, 0.28, 0.3]);
    esp.add(roundedBox(0.28, 0.4, 0.03, 0.005, 0x1d2b45));
    esp.children[0].rotation.x = Math.PI / 2;
    at(roundedBox(0.2, 0.2, 0.035, 0.01, 0xc9d1d6, { metalness: 0.7 }), 0, 0.07, 0.04, esp);
    const hx = part(at(new THREE.Group(), 0.19, -0.1, 0.11, head), [0.55, -0.12, 0.3]);
    at(roundedBox(0.2, 0.16, 0.035, 0.01, 0x1f8a46), 0, 0, 0, hx);
    at(roundedBox(0.08, 0.07, 0.03, 0.005, 0x15191c), 0, 0, 0.035, hx);

    // Panel surya + antena
    const solar = group(1.0, 2.15, -0.06, [0.1, 0.62, 0]);
    solar.rotation.x = 0.34;
    solar.add(roundedBox(0.88, 0.05, 0.54, 0.07, 0xdfe5e8, { metalness: 0.4 }));
    for (let i = 0; i < 4; i++) for (let j = 0; j < 2; j++)
      at(roundedBox(0.18, 0.012, 0.21, 0.02, 0x1d4f8c, { metalness: 0.5, roughness: 0.25 }), -0.3 + i * 0.2, 0.032, -0.115 + j * 0.23, solar);
    const antenna = group(1.33, 2.0, -0.1, [0.45, 0.55, 0]);
    antenna.add(cyl(0.014, 0.014, 0.5, 0x2f3b35));
    at(new THREE.Mesh(new THREE.SphereGeometry(0.04, 20, 20), new THREE.MeshStandardMaterial({ color: 0xff8a3d })), 0, 0.27, 0, antenna);
    const waves = [0, 1, 2].map(() => {
      const ring = new THREE.Mesh(new THREE.TorusGeometry(0.1, 0.007, 8, 48), new THREE.MeshBasicMaterial({ color: 0x1b6b36, transparent: true }));
      return at(ring, 0, 0.27, 0, antenna);
    });

    // Kabel load cell menuju kepala
    const curve = new THREE.CatmullRomCurve3([new THREE.Vector3(0.28, 0.12, -0.45), new THREE.Vector3(0.75, 0.06, -0.55), new THREE.Vector3(1.0, 0.2, -0.2), new THREE.Vector3(1.02, 1.3, -0.17)]);
    root.add(new THREE.Mesh(new THREE.TubeGeometry(curve, 48, 0.016, 8), new THREE.MeshStandardMaterial({ color: 0x22302a })));

    // Label komponen
    const layer = document.createElement("div");
    layer.className = "iot-labels";
    container.appendChild(layer);
    const labels = [
      ["Panel surya", solar, [0, 0.12, 0]],
      ["Layar OLED", front, [-0.34, 0.12, 0.05]],
      ["ESP32", esp, [0, 0.2, 0.05]],
      ["HX711", hx, [0.06, -0.08, 0.05]],
      ["Bin pilah", bin, [-0.46, 0.25, 0.2]],
      ["4 load cell", cells, [-0.55, 0, 0.43]],
    ].map(([text, obj, offset]) => {
      const el = document.createElement("span");
      el.textContent = text;
      layer.appendChild(el);
      return { el, obj, offset: new THREE.Vector3(...offset) };
    });

    const state = { weight: 0, shown: 0, category: "organik", explode: 0, exploded: false, rotate: true, labels: opts.labels, theta: 0.55, phi: 1.2, radius: 7.3 };
    let drawnKey = "";

    function drawOled() {
      const key = state.category + Math.round(state.shown);
      if (key === drawnKey) return;
      drawnKey = key;
      const c = oled.getContext("2d");
      c.fillStyle = "#07150f";
      c.fillRect(0, 0, 256, 128);
      c.fillStyle = "#b9f55a";
      c.fillRect(0, 0, 256, 26);
      c.fillStyle = "#07150f";
      c.font = "bold 17px monospace";
      c.fillText("SIGAP  TPS3R-01", 10, 19);
      c.fillStyle = "#e9ffd0";
      c.font = "bold 52px monospace";
      c.textAlign = "right";
      c.fillText(String(Math.round(state.shown)), 196, 84);
      c.textAlign = "left";
      c.font = "20px monospace";
      c.fillText("kg", 204, 84);
      c.fillText(state.category.toUpperCase(), 10, 115);
      oledTex.needsUpdate = true;
    }

    const el = renderer.domElement;
    let drag = null;
    el.addEventListener("pointerdown", (e) => {
      drag = [e.clientX, e.clientY];
      state.rotate = false;
      el.setPointerCapture(e.pointerId);
    });
    el.addEventListener("pointermove", (e) => {
      if (!drag) return;
      state.theta -= (e.clientX - drag[0]) * 0.008;
      state.phi = Math.max(0.35, Math.min(1.5, state.phi - (e.clientY - drag[1]) * 0.005));
      drag = [e.clientX, e.clientY];
    });
    el.addEventListener("pointerup", () => (drag = null));
    el.addEventListener("pointercancel", () => (drag = null));
    if (opts.zoom) el.addEventListener("wheel", (e) => {
      e.preventDefault();
      state.radius = Math.max(3.4, Math.min(9, state.radius + e.deltaY * 0.004));
    }, { passive: false });

    let aspect = 1;
    function resize() {
      const w = container.clientWidth, h = container.clientHeight;
      if (!w || !h) return;
      aspect = w / h;
      renderer.setSize(w, h, false);
      camera.aspect = aspect;
      camera.updateProjectionMatrix();
    }
    new ResizeObserver(resize).observe(container);
    resize();

    let visible = true;
    new IntersectionObserver((entries) => (visible = entries[0].isIntersecting)).observe(container);
    const calm = matchMedia("(prefers-reduced-motion: reduce)").matches;
    const v = new THREE.Vector3();

    function frameLoop(ms) {
      requestAnimationFrame(frameLoop);
      if (!visible || !container.clientWidth) return;
      const t = ms / 1000;
      if (state.rotate && !calm) state.theta = 0.55 + Math.sin(t * 0.28) * 0.55;
      state.explode += ((state.exploded ? 1 : 0) - state.explode) * 0.08;
      state.shown += (state.weight - state.shown) * 0.1;
      if (Math.abs(state.weight - state.shown) < 0.5) state.shown = state.weight;
      parts.forEach((p) => p.obj.position.copy(p.base).addScaledVector(p.lift, state.explode));
      deck.position.y -= Math.min(state.weight / 500, 1) * 0.025 * (1 - state.explode);
      waves.forEach((ring, i) => {
        const k = calm ? i / 3 : (t * 0.6 + i / 3) % 1;
        ring.scale.setScalar(0.5 + k * 2.2);
        ring.material.opacity = (1 - k) * 0.7;
        ring.lookAt(camera.position);
      });
      // Layar sempit: jauhkan kamera agar model tidak terpotong.
      const radius = (state.radius + state.explode * 1.5) * Math.max(1, 1.15 / aspect);
      const lookY = 0.92 + state.explode * 0.45;
      camera.position.set(radius * Math.sin(state.phi) * Math.sin(state.theta), lookY + radius * Math.cos(state.phi), radius * Math.sin(state.phi) * Math.cos(state.theta));
      camera.lookAt(0, lookY, 0);
      drawOled();
      renderer.render(scene, camera);
      const show = state.labels && state.explode > 0.5;
      layer.style.opacity = show ? "1" : "0";
      if (show) labels.forEach((l) => {
        l.obj.localToWorld(v.copy(l.offset)).project(camera);
        l.el.style.transform = `translate(-50%,-50%) translate(${((v.x + 1) / 2) * container.clientWidth}px, ${((1 - v.y) / 2) * container.clientHeight}px)`;
      });
    }
    requestAnimationFrame(frameLoop);

    const views = { iso: [0.55, 1.2, 7.3], depan: [0, 1.45, 6.4], samping: [1.45, 1.35, 6.8], atas: [0.2, 0.4, 7.3] };

    return {
      setExploded(flag) { state.exploded = !!flag; },
      setLabels(flag) { state.labels = !!flag; },
      setRotate(flag) { state.rotate = !!flag; },
      setWeight(kg) { state.weight = Math.max(0, Number(kg) || 0); },
      setCategory(cat) {
        if (!COLORS[cat]) return;
        state.category = cat;
        binMat.color.setHex(COLORS[cat]);
        Object.entries(buttons).forEach(([k, b]) => (b.position.z = k === cat ? 0.03 : 0.045));
      },
      setView(name) {
        const view = views[name];
        if (!view) return;
        state.rotate = false;
        [state.theta, state.phi, state.radius] = view;
      },
      download() {
        const a = document.createElement("a");
        a.href = renderer.domElement.toDataURL("image/png");
        a.download = "sigap-smart-scale.png";
        a.click();
      },
    };
  }

  window.IoT3D = { create };
})();
