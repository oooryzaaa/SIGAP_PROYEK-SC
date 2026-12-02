(function () {
  if (typeof THREE === "undefined") {
    console.error("Three.js belum termuat.");
    return;
  }

  const state = {
    active: false,
    rafId: null,
    exploded: false,
    explodedT: 0,
    xray: false,
    autoRotate: false,
    showLabels: true,
    darkTheme: false,
    syncLive: true,
    weightKg: 240,
    category: "organik",
    lastSyncedEntryId: null,
    mqttConnected: true,
    // Kamera sferis
    theta: 0.78,
    phi: 1.08,
    radius: 4.8,
    targetTheta: 0.78,
    targetPhi: 1.08,
    targetRadius: 4.8,
    targetLook: new THREE.Vector3(0, 0.72, 0),
    curLook: new THREE.Vector3(0, 0.72, 0),
    dragging: false,
    lastPtrX: 0,
    lastPtrY: 0,
  };

  let renderer, scene, camera, containerEl, wrapEl, labelsLayerEl;
  let floorGrid, dirLight;
  let rootGroup, deckGroup, binGroup, binMat, lidMat;
  let casingBodyGroup, frontCoverGroup, espGroup, hxGroup, modemGroup, batGroup;
  let oledTex, oledCtx, oledCanvas;
  let mqttLedMat;
  const xrayTargets = [];
  const calloutPins = [];

  const CAT_COLORS = {
    organik: 0x1ca362,
    anorganik: 0x1e78b4,
    residu: 0x64748b,
  };

  function makeSafetyStripeTexture() {
    const c = document.createElement("canvas");
    c.width = 256;
    c.height = 32;
    const ctx = c.getContext("2d");
    ctx.fillStyle = "#eab308";
    ctx.fillRect(0, 0, 256, 32);
    ctx.fillStyle = "#1f2937";
    for (let x = -32; x < 288; x += 32) {
      ctx.beginPath();
      ctx.moveTo(x, 32);
      ctx.lineTo(x + 16, 32);
      ctx.lineTo(x + 32, 0);
      ctx.lineTo(x + 16, 0);
      ctx.closePath();
      ctx.fill();
    }
    const tex = new THREE.CanvasTexture(c);
    tex.wrapS = THREE.RepeatWrapping;
    tex.repeat.set(3, 1);
    tex.encoding = THREE.sRGBEncoding;
    return tex;
  }

  function makeNameplateTexture() {
    const c = document.createElement("canvas");
    c.width = 512;
    c.height = 128;
    const ctx = c.getContext("2d");
    ctx.fillStyle = "#0f3825";
    ctx.fillRect(0, 0, 512, 128);
    ctx.strokeStyle = "#38d388";
    ctx.lineWidth = 6;
    ctx.strokeRect(6, 6, 500, 116);
    ctx.fillStyle = "#ffffff";
    ctx.font = "bold 36px Segoe UI, sans-serif";
    ctx.textAlign = "center";
    ctx.fillText("SIGAP SAMPAH", 256, 56);
    ctx.fillStyle = "#9ae6b4";
    ctx.font = "bold 24px Segoe UI, sans-serif";
    ctx.fillText("SMART SCALE TPS3R • KEL. 7 ITS", 256, 94);
    const tex = new THREE.CanvasTexture(c);
    tex.encoding = THREE.sRGBEncoding;
    return tex;
  }

  function redrawOledTexture() {
    if (!oledCtx || !oledTex) return;
    const ctx = oledCtx;
    ctx.fillStyle = "#050b14";
    ctx.fillRect(0, 0, 256, 128);

    ctx.fillStyle = "#38bdf8";
    ctx.font = "bold 18px monospace";
    ctx.fillText("SIGAP TPS3R-01", 10, 24);

    ctx.fillStyle = "#4ade80";
    ctx.font = "15px monospace";
    ctx.fillText("4G:OK  MQTT:OK", 10, 48);

    ctx.fillStyle = "#facc15";
    ctx.font = "bold 17px monospace";
    ctx.fillText("KAT: " + state.category.toUpperCase(), 10, 76);

    ctx.fillStyle = "#ffffff";
    ctx.font = "bold 26px monospace";
    ctx.fillText(state.weightKg.toFixed(1) + " kg", 10, 110);

    oledTex.needsUpdate = true;
  }

  function makeBox(w, h, d, color, opts = {}) {
    const geo = new THREE.BoxGeometry(w, h, d);
    const mat = new THREE.MeshStandardMaterial({
      color,
      roughness: opts.roughness !== undefined ? opts.roughness : 0.45,
      metalness: opts.metalness !== undefined ? opts.metalness : 0.25,
      emissive: opts.emissive || 0x000000,
      emissiveIntensity: opts.emissiveIntensity || 0,
    });
    const mesh = new THREE.Mesh(geo, mat);
    mesh.castShadow = opts.castShadow !== false;
    mesh.receiveShadow = opts.receiveShadow !== false;
    if (opts.xray) xrayTargets.push(mat);
    return mesh;
  }

  function buildSmartScale() {
    rootGroup = new THREE.Group();
    scene.add(rootGroup);

    // 1. Rangka Bawah & 4 Kaki Karet
    const baseGroup = new THREE.Group();
    const frameMat = new THREE.MeshStandardMaterial({ color: 0x263238, roughness: 0.55, metalness: 0.65 });
    const barOffsets = [
      [0, 0.08, 0.72, 1.56, 0.06, 0.08],
      [0, 0.08, -0.72, 1.56, 0.06, 0.08],
      [-0.74, 0.08, 0, 0.08, 0.06, 1.48],
      [0.74, 0.08, 0, 0.08, 0.06, 1.48],
      [0, 0.08, 0, 1.44, 0.05, 0.08],
      [0, 0.08, 0, 0.08, 0.05, 1.4],
    ];
    barOffsets.forEach(([x, y, z, w, h, d]) => {
      const m = new THREE.Mesh(new THREE.BoxGeometry(w, h, d), frameMat);
      m.position.set(x, y, z);
      m.castShadow = true;
      m.receiveShadow = true;
      baseGroup.add(m);
    });

    const footGeo = new THREE.CylinderGeometry(0.06, 0.07, 0.05, 16);
    const footMat = new THREE.MeshStandardMaterial({ color: 0x111827, roughness: 0.85 });
    [
      [-0.7, -0.68],
      [0.7, -0.68],
      [-0.7, 0.68],
      [0.7, 0.68],
    ].forEach(([fx, fz]) => {
      const foot = new THREE.Mesh(footGeo, footMat);
      foot.position.set(fx, 0.025, fz);
      foot.castShadow = true;
      baseGroup.add(foot);
    });
    rootGroup.add(baseGroup);

    // 2. 4 Unit Load Cell & Junction Box
    const lcGroup = new THREE.Group();
    const lcMetal = new THREE.MeshStandardMaterial({ color: 0xcbd5e1, roughness: 0.3, metalness: 0.85 });
    const strainMat = new THREE.MeshStandardMaterial({ color: 0x2563eb, roughness: 0.4 });
    [
      [-0.64, -0.6],
      [0.64, -0.6],
      [-0.64, 0.6],
      [0.64, 0.6],
    ].forEach(([lx, lz]) => {
      const cell = new THREE.Mesh(new THREE.BoxGeometry(0.16, 0.055, 0.09), lcMetal);
      cell.position.set(lx, 0.135, lz);
      cell.castShadow = true;
      lcGroup.add(cell);

      const patch = new THREE.Mesh(new THREE.BoxGeometry(0.05, 0.058, 0.045), strainMat);
      patch.position.set(lx, 0.136, lz);
      lcGroup.add(patch);
    });
    const jbox = makeBox(0.18, 0.045, 0.14, 0x334155, { metalness: 0.3 });
    jbox.position.set(0, 0.125, 0);
    lcGroup.add(jbox);
    rootGroup.add(lcGroup);

    // 3. Plat Timbangan Atas + Strip Keselamatan
    deckGroup = new THREE.Group();
    deckGroup.userData.normalY = 0.2;
    deckGroup.userData.explodedY = 0.62;
    deckGroup.position.set(0, 0.2, 0);

    const deckPlate = makeBox(1.56, 0.06, 1.52, 0x355e4b, { roughness: 0.38, metalness: 0.55 });
    deckGroup.add(deckPlate);

    const topSurface = makeBox(1.44, 0.015, 1.4, 0x2a4b3c, { roughness: 0.65, metalness: 0.3 });
    topSurface.position.y = 0.032;
    deckGroup.add(topSurface);

    const stripeTex = makeSafetyStripeTexture();
    const stripeMat = new THREE.MeshStandardMaterial({ map: stripeTex, roughness: 0.4 });
    const frontStripe = new THREE.Mesh(new THREE.BoxGeometry(1.57, 0.035, 0.01), stripeMat);
    frontStripe.position.set(0, 0, 0.761);
    deckGroup.add(frontStripe);
    rootGroup.add(deckGroup);

    // 4. Tong Sampah 3D di Atas Platform
    binGroup = new THREE.Group();
    binGroup.position.set(0, 0.24, 0.04);
    binMat = new THREE.MeshStandardMaterial({ color: CAT_COLORS[state.category], roughness: 0.45, metalness: 0.1 });
    lidMat = new THREE.MeshStandardMaterial({ color: 0x1e293b, roughness: 0.5 });

    const binBody = new THREE.Mesh(new THREE.CylinderGeometry(0.36, 0.3, 0.72, 24), binMat);
    binBody.position.y = 0.36;
    binBody.castShadow = true;
    binBody.receiveShadow = true;
    binGroup.add(binBody);

    const binRim = new THREE.Mesh(new THREE.CylinderGeometry(0.38, 0.37, 0.05, 24), lidMat);
    binRim.position.y = 0.73;
    binRim.castShadow = true;
    binGroup.add(binRim);

    const binLid = new THREE.Mesh(new THREE.CylinderGeometry(0.34, 0.38, 0.06, 24), binMat);
    binLid.position.y = 0.77;
    binLid.castShadow = true;
    binGroup.add(binLid);

    const handle = new THREE.Mesh(new THREE.BoxGeometry(0.18, 0.04, 0.06), lidMat);
    handle.position.y = 0.815;
    binGroup.add(handle);
    rootGroup.add(binGroup);

    // 5. Tiang Penyangga Belakang + Pelat Identitas Kelompok 7
    const poleGroup = new THREE.Group();
    const pole = makeBox(0.08, 1.38, 0.08, 0x334155, { metalness: 0.7 });
    pole.position.set(0, 0.78, -0.84);
    poleGroup.add(pole);

    const neck = makeBox(0.07, 0.07, 0.14, 0x334155, { metalness: 0.7 });
    neck.position.set(0, 1.32, -0.76);
    poleGroup.add(neck);

    const plateMat = new THREE.MeshStandardMaterial({ map: makeNameplateTexture(), roughness: 0.35 });
    const nameplate = new THREE.Mesh(new THREE.BoxGeometry(0.68, 0.17, 0.02), plateMat);
    nameplate.position.set(0, 0.94, -0.79);
    poleGroup.add(nameplate);
    rootGroup.add(poleGroup);

    // 6. Casing IP65 (Rangka Kotak + Gasket + Antena 4G)
    casingBodyGroup = new THREE.Group();
    casingBodyGroup.position.set(0, 1.34, -0.58);

    const backWall = makeBox(0.76, 0.56, 0.04, 0xd8dee4, { roughness: 0.38, xray: true });
    backWall.position.z = -0.14;
    casingBodyGroup.add(backWall);

    const topWall = makeBox(0.76, 0.04, 0.28, 0xd8dee4, { roughness: 0.38, xray: true });
    topWall.position.y = 0.26;
    casingBodyGroup.add(topWall);

    const botWall = makeBox(0.76, 0.04, 0.28, 0xd8dee4, { roughness: 0.38, xray: true });
    botWall.position.y = -0.26;
    casingBodyGroup.add(botWall);

    const leftWall = makeBox(0.04, 0.52, 0.28, 0xd8dee4, { roughness: 0.38, xray: true });
    leftWall.position.x = -0.36;
    casingBodyGroup.add(leftWall);

    const rightWall = makeBox(0.04, 0.52, 0.28, 0xd8dee4, { roughness: 0.38, xray: true });
    rightWall.position.x = 0.36;
    casingBodyGroup.add(rightWall);

    // Gasket oranye IP65
    const gasket = makeBox(0.73, 0.53, 0.015, 0xf97316, { roughness: 0.7 });
    gasket.position.z = 0.14;
    casingBodyGroup.add(gasket);

    // Kelenjar kabel bawah
    [-0.14, 0.14].forEach((gx) => {
      const gland = new THREE.Mesh(
        new THREE.CylinderGeometry(0.025, 0.025, 0.07, 12),
        new THREE.MeshStandardMaterial({ color: 0x1e293b })
      );
      gland.position.set(gx, -0.3, 0);
      casingBodyGroup.add(gland);
    });

    // Antena 4G LTE eksternal
    const antBase = new THREE.Mesh(
      new THREE.CylinderGeometry(0.025, 0.03, 0.05, 12),
      new THREE.MeshStandardMaterial({ color: 0xd97706, metalness: 0.85, roughness: 0.25 })
    );
    antBase.position.set(0.28, 0.3, -0.02);
    casingBodyGroup.add(antBase);

    const antRod = new THREE.Mesh(
      new THREE.CylinderGeometry(0.012, 0.018, 0.34, 12),
      new THREE.MeshStandardMaterial({ color: 0x111827, roughness: 0.5 })
    );
    antRod.position.set(0.28, 0.49, -0.02);
    antRod.castShadow = true;
    casingBodyGroup.add(antRod);

    rootGroup.add(casingBodyGroup);

    // 6b. Penutup Depan Casing (OLED + 4 Tombol + LED MQTT)
    frontCoverGroup = new THREE.Group();
    frontCoverGroup.userData.normalPos = new THREE.Vector3(0, 1.34, -0.43);
    frontCoverGroup.userData.explodedPos = new THREE.Vector3(0, 1.34, 0.18);
    frontCoverGroup.position.copy(frontCoverGroup.userData.normalPos);

    const coverPanel = makeBox(0.76, 0.56, 0.03, 0xe2e8f0, { roughness: 0.35, xray: true });
    frontCoverGroup.add(coverPanel);

    // Bezel & Layar OLED
    const oledBezel = makeBox(0.42, 0.23, 0.02, 0x0f172a, { roughness: 0.4 });
    oledBezel.position.set(-0.1, 0.1, 0.02);
    frontCoverGroup.add(oledBezel);

    oledCanvas = document.createElement("canvas");
    oledCanvas.width = 256;
    oledCanvas.height = 128;
    oledCtx = oledCanvas.getContext("2d");
    oledTex = new THREE.CanvasTexture(oledCanvas);
    oledTex.encoding = THREE.sRGBEncoding;
    redrawOledTexture();

    const oledScreen = new THREE.Mesh(
      new THREE.PlaneGeometry(0.38, 0.19),
      new THREE.MeshBasicMaterial({ map: oledTex })
    );
    oledScreen.position.set(-0.1, 0.1, 0.032);
    frontCoverGroup.add(oledScreen);

    // 4 Tombol Pushbutton
    const btnSpecs = [
      { x: -0.22, color: 0x16a34a }, // Organik
      { x: -0.07, color: 0xeab308 }, // Anorganik
      { x: 0.08, color: 0x64748b },  // Residu
      { x: 0.24, color: 0x2563eb },  // Kirim
    ];
    btnSpecs.forEach((b) => {
      const btnBase = makeBox(0.09, 0.09, 0.015, 0x1e293b);
      btnBase.position.set(b.x, -0.14, 0.018);
      frontCoverGroup.add(btnBase);

      const cap = new THREE.Mesh(
        new THREE.CylinderGeometry(0.03, 0.03, 0.03, 16),
        new THREE.MeshStandardMaterial({ color: b.color, roughness: 0.35 })
      );
      cap.rotation.x = Math.PI / 2;
      cap.position.set(b.x, -0.14, 0.032);
      frontCoverGroup.add(cap);
    });

    // LED Status MQTT
    mqttLedMat = new THREE.MeshStandardMaterial({
      color: 0x22c55e,
      emissive: 0x22c55e,
      emissiveIntensity: 1.2,
      roughness: 0.2,
    });
    const ledMesh = new THREE.Mesh(new THREE.SphereGeometry(0.022, 16, 16), mqttLedMat);
    ledMesh.position.set(0.24, 0.14, 0.025);
    frontCoverGroup.add(ledMesh);

    rootGroup.add(frontCoverGroup);

    // 7. Modul Elektronik Internal (ESP32, HX711, Modem 4G, Baterai)
    // ESP32 DevKit
    espGroup = new THREE.Group();
    espGroup.userData.normalPos = new THREE.Vector3(-0.17, 1.44, -0.6);
    espGroup.userData.explodedPos = new THREE.Vector3(-0.46, 1.58, -0.26);
    espGroup.position.copy(espGroup.userData.normalPos);
    espGroup.add(makeBox(0.24, 0.13, 0.02, 0x111827, { roughness: 0.4 }));
    const rfShield = makeBox(0.09, 0.09, 0.02, 0xcbd5e1, { metalness: 0.85, roughness: 0.2 });
    rfShield.position.set(-0.05, 0, 0.018);
    espGroup.add(rfShield);
    const usbPort = makeBox(0.035, 0.045, 0.02, 0x94a3b8, { metalness: 0.85 });
    usbPort.position.set(0.11, 0, 0.015);
    espGroup.add(usbPort);
    rootGroup.add(espGroup);

    // HX711 ADC 24-bit
    hxGroup = new THREE.Group();
    hxGroup.userData.normalPos = new THREE.Vector3(-0.17, 1.23, -0.6);
    hxGroup.userData.explodedPos = new THREE.Vector3(-0.46, 1.18, -0.26);
    hxGroup.position.copy(hxGroup.userData.normalPos);
    hxGroup.add(makeBox(0.17, 0.1, 0.018, 0x15803d, { roughness: 0.4 }));
    const hxChip = makeBox(0.055, 0.04, 0.014, 0x0f172a);
    hxChip.position.z = 0.014;
    hxGroup.add(hxChip);
    rootGroup.add(hxGroup);

    // Modem 4G LTE + SIM IoT
    modemGroup = new THREE.Group();
    modemGroup.userData.normalPos = new THREE.Vector3(0.17, 1.44, -0.6);
    modemGroup.userData.explodedPos = new THREE.Vector3(0.48, 1.58, -0.26);
    modemGroup.position.copy(modemGroup.userData.normalPos);
    modemGroup.add(makeBox(0.22, 0.14, 0.02, 0x1d4ed8, { roughness: 0.4 }));
    const lteCan = makeBox(0.11, 0.1, 0.022, 0xd1d5db, { metalness: 0.85, roughness: 0.25 });
    lteCan.position.z = 0.018;
    modemGroup.add(lteCan);
    rootGroup.add(modemGroup);

    // Baterai Cadangan Li-Ion
    batGroup = new THREE.Group();
    batGroup.userData.normalPos = new THREE.Vector3(0.17, 1.23, -0.6);
    batGroup.userData.explodedPos = new THREE.Vector3(0.48, 1.18, -0.26);
    batGroup.position.copy(batGroup.userData.normalPos);
    const cellGeo = new THREE.CylinderGeometry(0.036, 0.036, 0.19, 16);
    const cellMat = new THREE.MeshStandardMaterial({ color: 0x0284c7, roughness: 0.35 });
    [-0.04, 0.04].forEach((cy) => {
      const cell = new THREE.Mesh(cellGeo, cellMat);
      cell.rotation.z = Math.PI / 2;
      cell.position.y = cy;
      cell.castShadow = true;
      batGroup.add(cell);
    });
    rootGroup.add(batGroup);

    // Daftarkan 7 Callout Label 3D -> 2D
    registerCallout("Plat Timbangan", () => new THREE.Vector3(0.55, deckGroup.position.y + 0.06, 0.55));
    registerCallout("4x Load Cell", () => new THREE.Vector3(-0.64, 0.15, 0.6));
    registerCallout("Casing IP65", () => new THREE.Vector3(-0.38, 1.58, -0.56));
    registerCallout("ESP32 + HX711", () => espGroup.position.clone().add(new THREE.Vector3(0, 0.06, 0.04)));
    registerCallout("Modem 4G LTE", () => modemGroup.position.clone().add(new THREE.Vector3(0, 0.06, 0.04)));
    registerCallout("Layar OLED & 4 Tombol", () => frontCoverGroup.position.clone().add(new THREE.Vector3(-0.1, 0.18, 0.04)));
    registerCallout("Baterai Cadangan", () => batGroup.position.clone().add(new THREE.Vector3(0, -0.05, 0.04)));
  }

  function registerCallout(label, posFn) {
    if (!labelsLayerEl) return;
    const el = document.createElement("div");
    el.className = "callout-tag";
    el.textContent = label;
    labelsLayerEl.appendChild(el);
    calloutPins.push({ el, posFn });
  }

  function updateCallouts() {
    if (!labelsLayerEl || !containerEl) return;
    labelsLayerEl.style.display = state.showLabels ? "block" : "none";
    if (!state.showLabels) return;

    const w = containerEl.clientWidth;
    const h = containerEl.clientHeight;
    if (!w || !h) return;

    const proj = new THREE.Vector3();
    for (const pin of calloutPins) {
      proj.copy(pin.posFn()).project(camera);
      if (proj.z > 1) {
        pin.el.style.display = "none";
        continue;
      }
      pin.el.style.display = "block";
      const x = (proj.x * 0.5 + 0.5) * w;
      const y = (-proj.y * 0.5 + 0.5) * h;
      pin.el.style.left = `${x}px`;
      pin.el.style.top = `${y}px`;
    }
  }

  function applyTheme() {
    if (!scene) return;
    const bgHex = state.darkTheme ? 0x0e2219 : 0xedf3f0;
    scene.background = new THREE.Color(bgHex);
    if (floorGrid) {
      floorGrid.material.opacity = state.darkTheme ? 0.22 : 0.35;
    }
  }

  function applyXray() {
    for (const mat of xrayTargets) {
      mat.transparent = state.xray;
      mat.opacity = state.xray ? 0.24 : 1.0;
      mat.depthWrite = !state.xray;
      mat.needsUpdate = true;
    }
  }

  function setupInteractions() {
    const dom = renderer.domElement;
    dom.addEventListener("pointerdown", (e) => {
      state.dragging = true;
      state.autoRotate = false;
      const autoCb = document.getElementById("cb-3d-rotate");
      if (autoCb) autoCb.checked = false;
      state.lastPtrX = e.clientX;
      state.lastPtrY = e.clientY;
      dom.setPointerCapture(e.pointerId);
    });

    dom.addEventListener("pointermove", (e) => {
      if (!state.dragging) return;
      const dx = e.clientX - state.lastPtrX;
      const dy = e.clientY - state.lastPtrY;
      state.lastPtrX = e.clientX;
      state.lastPtrY = e.clientY;
      state.targetTheta -= dx * 0.008;
      state.targetPhi = THREE.MathUtils.clamp(state.targetPhi - dy * 0.007, 0.16, Math.PI * 0.47);
    });

    const stopDrag = () => {
      state.dragging = false;
    };
    dom.addEventListener("pointerup", stopDrag);
    dom.addEventListener("pointercancel", stopDrag);

    dom.addEventListener(
      "wheel",
      (e) => {
        e.preventDefault();
        state.targetRadius = THREE.MathUtils.clamp(state.targetRadius + e.deltaY * 0.003, 2.4, 9.5);
      },
      { passive: false }
    );
  }

  function init() {
    containerEl = document.getElementById("viewport-3d");
    wrapEl = document.getElementById("viewport-3d-wrap");
    labelsLayerEl = document.getElementById("labels-3d");
    if (!containerEl) return;

    scene = new THREE.Scene();
    camera = new THREE.PerspectiveCamera(42, 16 / 10, 0.1, 100);

    renderer = new THREE.WebGLRenderer({ antialias: true, preserveDrawingBuffer: true });
    renderer.setPixelRatio(Math.min(window.devicePixelRatio || 1, 2));
    renderer.shadowMap.enabled = true;
    renderer.shadowMap.type = THREE.PCFSoftShadowMap;
    renderer.outputEncoding = THREE.sRGBEncoding;
    containerEl.appendChild(renderer.domElement);

    // Pencahayaan studio
    const hemi = new THREE.HemisphereLight(0xffffff, 0x334155, 0.85);
    scene.add(hemi);

    dirLight = new THREE.DirectionalLight(0xffffff, 1.05);
    dirLight.position.set(3.8, 6.2, 4.4);
    dirLight.castShadow = true;
    dirLight.shadow.mapSize.set(1024, 1024);
    dirLight.shadow.camera.near = 1;
    dirLight.shadow.camera.far = 16;
    const d = 2.6;
    dirLight.shadow.camera.left = -d;
    dirLight.shadow.camera.right = d;
    dirLight.shadow.camera.top = d;
    dirLight.shadow.camera.bottom = -d;
    scene.add(dirLight);

    const rim = new THREE.DirectionalLight(0x9ae6b4, 0.35);
    rim.position.set(-4, 3, -3.5);
    scene.add(rim);

    // Lantai bayangan + grid tipis
    const shadowFloor = new THREE.Mesh(
      new THREE.PlaneGeometry(14, 14),
      new THREE.ShadowMaterial({ opacity: 0.18 })
    );
    shadowFloor.rotation.x = -Math.PI / 2;
    shadowFloor.receiveShadow = true;
    scene.add(shadowFloor);

    floorGrid = new THREE.GridHelper(10, 20, 0x64748b, 0x94a3b8);
    floorGrid.material.transparent = true;
    floorGrid.position.y = 0.002;
    scene.add(floorGrid);

    buildSmartScale();
    applyTheme();
    setupInteractions();

    if (typeof ResizeObserver !== "undefined") {
      new ResizeObserver(() => resize()).observe(containerEl);
    }
    window.addEventListener("resize", resize);
    document.addEventListener("fullscreenchange", () => setTimeout(resize, 60));

    resize();
  }

  function resize() {
    if (!renderer || !camera || !containerEl) return;
    const w = containerEl.clientWidth;
    const h = containerEl.clientHeight;
    if (w <= 0 || h <= 0) return;
    camera.aspect = w / h;
    camera.updateProjectionMatrix();
    renderer.setSize(w, h, false);
  }

  function animate(ts) {
    if (!state.active) {
      state.rafId = null;
      return;
    }
    state.rafId = requestAnimationFrame(animate);

    if (state.autoRotate && !state.dragging) {
      state.targetTheta += 0.0055;
    }

    // Interpolasi kamera halus
    state.theta = THREE.MathUtils.lerp(state.theta, state.targetTheta, 0.1);
    state.phi = THREE.MathUtils.lerp(state.phi, state.targetPhi, 0.1);
    state.radius = THREE.MathUtils.lerp(state.radius, state.targetRadius, 0.1);
    state.curLook.lerp(state.targetLook, 0.1);

    const sinPhi = Math.sin(state.phi);
    camera.position.set(
      state.curLook.x + state.radius * sinPhi * Math.sin(state.theta),
      state.curLook.y + state.radius * Math.cos(state.phi),
      state.curLook.z + state.radius * sinPhi * Math.cos(state.theta)
    );
    camera.lookAt(state.curLook);

    // Interpolasi Exploded View & Defleksi Beban
    const targetExp = state.exploded ? 1 : 0;
    state.explodedT = THREE.MathUtils.lerp(state.explodedT, targetExp, 0.1);

    const deflection = (Math.min(state.weightKg, 500) / 500) * 0.025;
    const deckY = THREE.MathUtils.lerp(deckGroup.userData.normalY - deflection, deckGroup.userData.explodedY, state.explodedT);
    deckGroup.position.y = deckY;

    // Posisi & visibilitas tong sampah
    const hasWeight = state.weightKg > 0.5;
    binGroup.visible = hasWeight;
    const targetBinY = deckY + 0.04 + state.explodedT * 0.22;
    binGroup.position.y = THREE.MathUtils.lerp(binGroup.position.y, targetBinY, 0.15);

    // Explode modul box IoT
    [frontCoverGroup, espGroup, hxGroup, modemGroup, batGroup].forEach((grp) => {
      grp.position.lerpVectors(grp.userData.normalPos, grp.userData.explodedPos, state.explodedT);
    });

    // Kedip halus LED MQTT
    if (mqttLedMat) {
      mqttLedMat.emissiveIntensity = 0.65 + 0.65 * Math.sin((ts || 0) * 0.005);
    }

    renderer.render(scene, camera);
    updateCallouts();
  }

  function setActive(flag) {
    state.active = Boolean(flag);
    if (state.active) {
      if (!renderer) init();
      resize();
      if (!state.rafId) {
        state.rafId = requestAnimationFrame(animate);
      }
    }
  }

  function setPreset(name) {
    if (name === "iso") {
      state.targetTheta = 0.78;
      state.targetPhi = 1.08;
      state.targetRadius = 4.8;
      state.targetLook.set(0, 0.72, 0);
    } else if (name === "box") {
      state.targetTheta = 0.28;
      state.targetPhi = 1.32;
      state.targetRadius = 2.65;
      state.targetLook.set(0, 1.34, -0.45);
    } else if (name === "side") {
      state.targetTheta = Math.PI / 2;
      state.targetPhi = 1.28;
      state.targetRadius = 4.6;
      state.targetLook.set(0, 0.78, -0.2);
    } else if (name === "top") {
      state.targetTheta = 0.02;
      state.targetPhi = 0.22;
      state.targetRadius = 5.2;
      state.targetLook.set(0, 0.4, -0.15);
    }
  }

  function setWeight(kg) {
    state.weightKg = Math.max(0, Math.min(500, Number(kg) || 0));
    const lbl = document.getElementById("lbl-3d-weight");
    if (lbl) lbl.textContent = `${state.weightKg.toFixed(1)} kg`;
    const slider = document.getElementById("slider-3d-weight");
    if (slider && Number(slider.value) !== state.weightKg) slider.value = state.weightKg;
    redrawOledTexture();
  }

  function setCategory(cat) {
    const c = String(cat || "organik").toLowerCase();
    if (!CAT_COLORS[c]) return;
    state.category = c;
    if (binMat) binMat.color.setHex(CAT_COLORS[c]);
    document.querySelectorAll(".btn-3d-cat").forEach((b) => {
      b.classList.toggle("active", b.dataset.cat === c);
    });
    redrawOledTexture();
  }

  function syncSensorEntry(entry) {
    if (!state.syncLive || !entry || entry.id === state.lastSyncedEntryId) return;
    state.lastSyncedEntryId = entry.id;
    setCategory(entry.category || "organik");
    setWeight(entry.weight_kg || 0);
    const infoEl = document.getElementById("lbl-3d-sync-info");
    if (infoEl) {
      infoEl.textContent = `Sinkron terakhir: ${entry.device_id || "SS-TPS3R-01"} • ${Number(entry.weight_kg).toFixed(1)} kg (${entry.category})`;
    }
  }

  function downloadPng() {
    if (!renderer) return;
    renderer.render(scene, camera);
    const url = renderer.domElement.toDataURL("image/png");
    const a = document.createElement("a");
    a.href = url;
    a.download = "sigap-smart-scale-3d.png";
    a.click();
  }

  function toggleFullscreen() {
    if (!wrapEl) return;
    if (document.fullscreenElement) {
      document.exitFullscreen().catch(() => {});
      wrapEl.classList.remove("is-fullscreen");
    } else if (wrapEl.requestFullscreen) {
      wrapEl.requestFullscreen().catch(() => {
        wrapEl.classList.toggle("is-fullscreen");
        setTimeout(resize, 60);
      });
    } else {
      wrapEl.classList.toggle("is-fullscreen");
      setTimeout(resize, 60);
    }
  }

  window.Sigap3D = {
    setActive,
    setPreset,
    setWeight,
    setCategory,
    syncSensorEntry,
    downloadPng,
    toggleFullscreen,
    setExploded: (v) => { state.exploded = Boolean(v); },
    setXray: (v) => { state.xray = Boolean(v); applyXray(); },
    setAutoRotate: (v) => { state.autoRotate = Boolean(v); },
    setShowLabels: (v) => { state.showLabels = Boolean(v); },
    setDarkTheme: (v) => { state.darkTheme = Boolean(v); applyTheme(); },
    setSyncLive: (v) => { state.syncLive = Boolean(v); },
  };
})();
