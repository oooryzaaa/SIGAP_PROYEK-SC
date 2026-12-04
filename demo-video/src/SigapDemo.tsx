import React from "react";
import { Audio } from "@remotion/media";
import { TransitionSeries, springTiming } from "@remotion/transitions";
import { fade } from "@remotion/transitions/fade";
import {
  AbsoluteFill,
  Easing,
  Img,
  Sequence,
  interpolate,
  spring,
  staticFile,
  useCurrentFrame,
  useVideoConfig,
} from "remotion";
import {
  Laptop3D,
  LaptopTabStep,
  Phone3DGreen,
  ZoomBeat,
} from "./components/Devices";
import { FONT_OUTFIT, SceneShell } from "./components/SceneChrome";
import {
  B05_PWA_START,
  B10_MOB_START,
  BEATS,
  TOTAL_DURATION_FRAMES,
  TRANSITION_FRAMES,
} from "./timings";

const SMOOTH_FADE_TIMING = springTiming({
  config: { damping: 200 },
  durationInFrames: TRANSITION_FRAMES,
});

function formatThousandsId(value: number): string {
  const n = Math.max(0, Math.round(value));
  if (n >= 1000) {
    return `${Math.floor(n / 1000)}.${String(n % 1000).padStart(3, "0")}`;
  }
  return String(n);
}

/* b01: Pure Kinetic Motion Intro (394f, Dark Emerald Studio) */
const Beat01KineticIntro: React.FC = () => {
  const beat = BEATS[0];
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();

  const p1Opacity = interpolate(frame, [0, 14, 114, 130], [0, 1, 1, 0], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
    easing: Easing.bezier(0.22, 1, 0.36, 1),
  });
  const p1Y = interpolate(frame, [0, 18, 114, 130], [28, 0, 0, -24], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
    easing: Easing.bezier(0.22, 1, 0.36, 1),
  });
  const counterVal = Math.round(
    interpolate(frame, [8, 66], [0, 1624], {
      extrapolateLeft: "clamp",
      extrapolateRight: "clamp",
      easing: Easing.out(Easing.cubic),
    })
  );
  const barProgress = interpolate(frame, [16, 76], [0, 1], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
    easing: Easing.bezier(0.22, 1, 0.36, 1),
  });

  const p2Opacity = interpolate(frame, [120, 136, 224, 240], [0, 1, 1, 0], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
    easing: Easing.bezier(0.22, 1, 0.36, 1),
  });
  const p2Scale = interpolate(frame, [120, 142, 224, 240], [0.92, 1, 1, 1.03], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
    easing: Easing.bezier(0.22, 1, 0.36, 1),
  });

  const p3Spring = spring({
    frame: Math.max(0, frame - 230),
    fps,
    config: { damping: 20, stiffness: 82, mass: 0.9 },
  });
  const p3Opacity = interpolate(frame, [230, 248], [0, 1], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
  });

  return (
    <SceneShell chapter={beat.chapter} title={beat.title} studio="dark">
      <div
        style={{
          position: "relative",
          width: "100%",
          height: "100%",
          display: "flex",
          alignItems: "center",
          justifyContent: "center",
        }}
      >
        <div
          style={{
            position: "absolute",
            display: "flex",
            flexDirection: "column",
            alignItems: "center",
            textAlign: "center",
            opacity: p1Opacity,
            transform: `translateY(${p1Y}px)`,
            width: 960,
          }}
        >
          <div
            style={{
              fontSize: 188,
              fontWeight: 800,
              lineHeight: 0.96,
              letterSpacing: "-0.04em",
              color: "#FFFFFF",
              fontVariantNumeric: "tabular-nums",
            }}
          >
            {formatThousandsId(counterVal)}
          </div>
          <div
            style={{
              marginTop: 18,
              fontSize: 34,
              fontWeight: 600,
              letterSpacing: "-0.015em",
              color: "#D3F4DF",
            }}
          >
            ton / hari masuk TPA Benowo
          </div>

          <div style={{ width: 760, marginTop: 42 }}>
            <div
              style={{
                width: "100%",
                height: 16,
                borderRadius: 99,
                background: "rgba(255,255,255,0.1)",
                overflow: "hidden",
                display: "flex",
                boxShadow: "inset 0 1px 2px rgba(0,0,0,0.35)",
              }}
            >
              <div
                style={{
                  width: `${61.58 * barProgress}%`,
                  height: "100%",
                  background: "linear-gradient(90deg, #54B937 0%, #8CE24D 100%)",
                }}
              />
              <div
                style={{
                  width: `${38.42 * barProgress}%`,
                  height: "100%",
                  background: "linear-gradient(90deg, #E86A3E 0%, #FF8960 100%)",
                }}
              />
            </div>

            <div
              style={{
                marginTop: 14,
                display: "flex",
                justifyContent: "space-between",
                fontSize: 19,
                fontWeight: 600,
              }}
            >
              <span style={{ color: "#A9EC68" }}>1.000 ton kapasitas olah PSEL</span>
              <span style={{ color: "#FF9B78" }}>624 ton melebihi kapasitas</span>
            </div>
          </div>
        </div>

        <div
          style={{
            position: "absolute",
            display: "flex",
            flexDirection: "column",
            alignItems: "center",
            textAlign: "center",
            opacity: p2Opacity,
            transform: `scale(${p2Scale})`,
            width: 980,
          }}
        >
          <div
            style={{
              fontSize: 176,
              fontWeight: 800,
              lineHeight: 0.98,
              letterSpacing: "-0.04em",
              color: "#FF865B",
            }}
          >
            624 ton
          </div>
          <div
            style={{
              marginTop: 18,
              fontSize: 40,
              fontWeight: 700,
              letterSpacing: "-0.02em",
              color: "#F4FCF6",
            }}
          >
            residu menumpuk setiap hari
          </div>
          <div
            style={{
              marginTop: 12,
              fontSize: 22,
              fontWeight: 500,
              color: "#CFECE0",
            }}
          >
            38,4% dari 1.624 ton harian melampaui kapasitas PSEL 1.000 ton
          </div>
        </div>

        <div
          style={{
            position: "absolute",
            display: "flex",
            flexDirection: "column",
            alignItems: "center",
            textAlign: "center",
            opacity: p3Opacity,
            transform: `translateY(${interpolate(p3Spring, [0, 1], [34, 0])}px) scale(${interpolate(
              p3Spring,
              [0, 1],
              [0.94, 1]
            )})`,
            width: 1120,
          }}
        >
          <div style={{ display: "flex", alignItems: "center", gap: 26, marginBottom: 28 }}>
            <div
              style={{
                width: 96,
                height: 96,
                borderRadius: "50%",
                background: "#FFFFFF",
                padding: 11,
                display: "flex",
                alignItems: "center",
                justifyContent: "center",
                boxShadow: "0 18px 42px -12px rgba(0, 0, 0, 0.55)",
              }}
            >
              <Img
                src={staticFile("assets/logo.png")}
                style={{ width: "100%", height: "100%", objectFit: "contain" }}
              />
            </div>
            <div style={{ width: 1.5, height: 54, background: "rgba(255,255,255,0.28)" }} />
            <Img
              src={staticFile("assets/logo-its.png")}
              style={{
                width: 92,
                height: 92,
                objectFit: "contain",
                filter: "drop-shadow(0 12px 24px rgba(0,0,0,0.45))",
              }}
            />
          </div>

          <h1
            style={{
              margin: 0,
              fontSize: 98,
              fontWeight: 800,
              lineHeight: 1.02,
              letterSpacing: "-0.03em",
              color: "#FFFFFF",
            }}
          >
            SIGAP <span style={{ color: "#9BE357" }}>Sampah</span>
          </h1>
          <p
            style={{
              margin: "18px 0 0",
              fontSize: 28,
              fontWeight: 500,
              letterSpacing: "-0.01em",
              color: "#D5F3E0",
            }}
          >
            Pemantauan Tonase &amp; Peringatan Dini TPA Benowo · IoT Hibrida
          </p>
        </div>
      </div>
    </SceneShell>
  );
};

/* ============================================================================
   CONTINUOUS LANDING PAGE WALKTHROUGH (b02 -> b03 -> b04, ALL Light Studio,
   SAME Steady Laptop, Top-to-Bottom Scroll -> Clicks 'Masuk'!)
   ============================================================================ */
const LANDING_TILT_Y = -1.6;
const LANDING_TILT_X = 1.8;

const B02_STEPS: readonly LaptopTabStep[] = [
  { tab: "Beranda · SIGAP Sampah", siblingTab: "Portal Layanan", urlPath: "/", startFrame: 0 },
  { tab: "Kota yang Kami Jaga", siblingTab: "Beban TPA", urlPath: "/#kota", startFrame: 155 },
  { tab: "Beban TPA Benowo (Sankey)", siblingTab: "Lapangan", urlPath: "/#masalah", startFrame: 255 },
];
const B02_ZOOMS: readonly ZoomBeat[] = [
  { startFrame: 265, holdEnd: 324, exitFrame: 342, scale: 1.15, originX: 52, originY: 54 },
];

const Beat02LandingHeroSankey: React.FC = () => {
  const beat = BEATS[1];
  return (
    <SceneShell chapter={beat.chapter} title={beat.title} studio="light">
      <Laptop3D
        videoSrc={beat.clipFile}
        playbackRate={beat.playbackRate}
        clipDurationSec={beat.clipSec}
        steps={B02_STEPS}
        zoomBeats={B02_ZOOMS}
        width={1500}
        tiltY={LANDING_TILT_Y}
        tiltX={LANDING_TILT_X}
        studio="light"
      />
    </SceneShell>
  );
};

const B03_STEPS: readonly LaptopTabStep[] = [
  { tab: "Di Lapangan · 3 Pintu Data", siblingTab: "Alur Data", urlPath: "/#lapangan", startFrame: 0 },
  { tab: "Dari Timbangan ke Keputusan", siblingTab: "Smart Scale 3D", urlPath: "/#alur", startFrame: 135 },
  { tab: "Smart Scale 3D Interaktif", siblingTab: "Target Perwali", urlPath: "/#alat", startFrame: 225 },
];
const B03_ZOOMS: readonly ZoomBeat[] = [
  { startFrame: 268, holdEnd: 360, exitFrame: 380, scale: 1.16, originX: 50, originY: 55 },
];

const Beat03LandingFieldIot: React.FC = () => {
  const beat = BEATS[2];
  return (
    <SceneShell chapter={beat.chapter} title={beat.title} studio="light">
      <Laptop3D
        videoSrc={beat.clipFile}
        playbackRate={beat.playbackRate}
        clipDurationSec={beat.clipSec}
        steps={B03_STEPS}
        zoomBeats={B03_ZOOMS}
        width={1500}
        tiltY={LANDING_TILT_Y}
        tiltX={LANDING_TILT_X}
        continuous
        studio="light"
      />
    </SceneShell>
  );
};

const B04_STEPS: readonly LaptopTabStep[] = [
  { tab: "Target Perwali 35,29%", siblingTab: "Layanan Publik", urlPath: "/#target", startFrame: 0 },
  { tab: "Layanan Publik & Dual HP 3D", siblingTab: "Surabaya Malam", urlPath: "/#layanan", startFrame: 235 },
  { tab: "Panorama Surabaya Malam", siblingTab: "Masuk Portal", urlPath: "/#outro", startFrame: 325 },
  { tab: "Masuk Portal Petugas | SIGAP", siblingTab: "Beranda", urlPath: "/masuk", startFrame: 404 },
];
const B04_ZOOMS: readonly ZoomBeat[] = [
  { startFrame: 78, holdEnd: 186, exitFrame: 214, scale: 1.15, originX: 46, originY: 46 },
];

const Beat04LandingSliderFooter: React.FC = () => {
  const beat = BEATS[3];
  return (
    <SceneShell chapter={beat.chapter} title={beat.title} studio="light">
      <Laptop3D
        videoSrc={beat.clipFile}
        playbackRate={beat.playbackRate}
        clipDurationSec={beat.clipSec}
        steps={B04_STEPS}
        zoomBeats={B04_ZOOMS}
        width={1500}
        tiltY={LANDING_TILT_Y}
        tiltX={LANDING_TILT_X}
        continuous
        studio="light"
      />
    </SceneShell>
  );
};

/* ============================================================================
   b05: SEQUENTIAL SINGLE-FOCUS FLOW (ZERO split-screen moving devices!)
   Phase A (0..166f): Focused Full-Stage Laptop Login -> clicks Masuk
   Phase B (148..466f): Focused Single 3D Lime Phone PWA 3-Click + quiet copy
   ============================================================================ */
const B05_LOGIN_STEPS: readonly LaptopTabStep[] = [
  { tab: "Masuk Portal Petugas | SIGAP", siblingTab: "Beranda", urlPath: "/masuk", startFrame: 0 },
  { tab: "Ringkasan DLH | SIGAP", siblingTab: "PWA Petugas", urlPath: "/dashboard", startFrame: 122 },
];

const Beat05LoginThenPwa: React.FC = () => {
  const beat = BEATS[4];
  const frame = useCurrentFrame();

  const loginOpacity = interpolate(frame, [B05_PWA_START, B05_PWA_START + 18], [1, 0], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
    easing: Easing.bezier(0.22, 1, 0.36, 1),
  });
  const pwaOpacity = interpolate(frame, [B05_PWA_START, B05_PWA_START + 18], [0, 1], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
    easing: Easing.bezier(0.22, 1, 0.36, 1),
  });

  const pwaStep = frame < B05_PWA_START + 68 ? 1 : frame < B05_PWA_START + 165 ? 2 : 3;

  return (
    <SceneShell chapter={beat.chapter} title={beat.title} studio="dark">

      {/* Phase A: Single Focused Login Laptop */}
      {frame < B05_PWA_START + 22 ? (
        <div
          style={{
            position: "absolute",
            inset: 0,
            display: "flex",
            alignItems: "center",
            justifyContent: "center",
            opacity: loginOpacity,
          }}
        >
          <Laptop3D
            videoSrc={beat.clipDesktopFile ?? "clips/m05_login.mp4"}
            playbackRate={1.0}
            clipDurationSec={beat.clipDesktopSec ?? 5.667}
            steps={B05_LOGIN_STEPS}
            width={1500}
            tiltY={LANDING_TILT_Y}
            tiltX={LANDING_TILT_X}
            studio="dark"
          />
        </div>
      ) : null}

      {/* Phase B: Single Focused 3D Lime Phone + Calm Editorial Steps */}
      <Sequence from={B05_PWA_START} layout="none">
        <div
          style={{
            position: "absolute",
            inset: 0,
            display: "flex",
            alignItems: "center",
            justifyContent: "center",
            gap: 96,
            padding: "0 90px",
            opacity: pwaOpacity,
          }}
        >
          <div style={{ width: 560, display: "flex", flexDirection: "column", gap: 22 }}>
            <div style={{ fontSize: 18, fontWeight: 700, color: "#9BE357" }}>
              PWA Petugas Lapangan · Offline-First (&lt; 30 MB)
            </div>
            <h2
              style={{
                margin: 0,
                fontSize: 52,
                fontWeight: 800,
                lineHeight: 1.08,
                letterSpacing: "-0.025em",
                color: "#FFFFFF",
              }}
            >
              Catat Setoran Cukup 3 Klik di TPS
            </h2>
            <p
              style={{
                margin: 0,
                fontSize: 21,
                lineHeight: 1.5,
                color: "#CFECE0",
              }}
            >
              Dirancang ramah untuk seluruh petugas lapangan. Tetap bisa mencatat saat sinyal
              terputus, lalu tersinkronisasi otomatis ke dasbor DLH.
            </p>

            <div style={{ display: "flex", flexDirection: "column", gap: 14, marginTop: 8 }}>
              {[
                { n: "1", t: "Pilih jenis sampah (Organik / Anorganik / Residu)" },
                { n: "2", t: "Isi berat timbangan (180 kg) & unggah foto bukti wajib" },
                { n: "3", t: "Tekan Kirim — sistem memvalidasi & mencatat real-time" },
              ].map((s, idx) => {
                const active = pwaStep >= idx + 1;
                return (
                  <div
                    key={s.n}
                    style={{
                      display: "flex",
                      alignItems: "center",
                      gap: 16,
                      padding: "14px 18px",
                      borderRadius: 14,
                      background: active
                        ? "rgba(155, 227, 87, 0.14)"
                        : "rgba(255, 255, 255, 0.05)",
                      border: active
                        ? "1.5px solid rgba(155, 227, 87, 0.55)"
                        : "1px solid rgba(255, 255, 255, 0.1)",
                    }}
                  >
                    <span
                      style={{
                        width: 34,
                        height: 34,
                        borderRadius: 10,
                        background: active ? "#78CF34" : "rgba(255,255,255,0.14)",
                        color: active ? "#052319" : "#D5F0E2",
                        fontWeight: 800,
                        fontSize: 17,
                        display: "flex",
                        alignItems: "center",
                        justifyContent: "center",
                        flexShrink: 0,
                      }}
                    >
                      {s.n}
                    </span>
                    <span
                      style={{
                        fontSize: 19,
                        fontWeight: active ? 700 : 500,
                        color: active ? "#FFFFFF" : "#A8CEC0",
                      }}
                    >
                      {s.t}
                    </span>
                  </div>
                );
              })}
            </div>
          </div>

          <Phone3DGreen
            videoSrc={beat.clipFile}
            playbackRate={1.0}
            clipDurationSec={beat.clipSec}
            width={430}
            enterDelay={0}
            tiltY={-9}
            tiltX={4}
            tiltZ={-2}
            chassisColor="lime"
            studio="dark"
          />
        </div>
      </Sequence>
    </SceneShell>
  );
};

/* ============================================================================
   CONTINUOUS EXECUTIVE DASHBOARD DLH (b06 -> b07 -> b08 -> b09 -> b10 Phase A)
   ALL Light Studio, SAME Steady Laptop, Real Sidebar Tab Clicks!
   ============================================================================ */
const B06_STEPS: readonly LaptopTabStep[] = [
  { tab: "Ringkasan Eksekutif DLH | SIGAP", siblingTab: "Peta 31 Kecamatan", urlPath: "/dashboard#ringkasan", startFrame: 0 },
  { tab: "Peta 31 Kecamatan & 21 Titik | SIGAP", siblingTab: "Ringkasan", urlPath: "/dashboard#titik", startFrame: 356 },
];
const B06_ZOOMS: readonly ZoomBeat[] = [
  { startFrame: 28, holdEnd: 112, exitFrame: 136, scale: 1.16, originX: 86, originY: 36 },
  { startFrame: 152, holdEnd: 312, exitFrame: 336, scale: 1.18, originX: 66, originY: 72 },
];

const Beat06DashRingkasan: React.FC = () => {
  const beat = BEATS[5];
  return (
    <SceneShell chapter={beat.chapter} title={beat.title} studio="light">
      <Laptop3D
        videoSrc={beat.clipFile}
        playbackRate={1.0}
        clipDurationSec={beat.clipSec}
        steps={B06_STEPS}
        zoomBeats={B06_ZOOMS}
        width={1500}
        tiltY={LANDING_TILT_Y}
        tiltX={LANDING_TILT_X}
        studio="light"
      />
    </SceneShell>
  );
};

const B07_STEPS: readonly LaptopTabStep[] = [
  { tab: "Peta 31 Kecamatan & 21 Titik | SIGAP", siblingTab: "Pencocokan", urlPath: "/dashboard#titik", startFrame: 0 },
  { tab: "Pencocokan Hulu–Hilir 30 Hari | SIGAP", siblingTab: "Peta 31 Kecamatan", urlPath: "/dashboard#cocok", startFrame: 284 },
];
const B07_ZOOMS: readonly ZoomBeat[] = [
  { startFrame: 36, holdEnd: 244, exitFrame: 266, scale: 1.24, originX: 43, originY: 57 },
];

const Beat07DashMap: React.FC = () => {
  const beat = BEATS[6];
  return (
    <SceneShell chapter={beat.chapter} title={beat.title} studio="light">
      <Laptop3D
        videoSrc={beat.clipFile}
        playbackRate={1.0}
        clipDurationSec={beat.clipSec}
        steps={B07_STEPS}
        zoomBeats={B07_ZOOMS}
        width={1500}
        tiltY={LANDING_TILT_Y}
        tiltX={LANDING_TILT_X}
        continuous
        studio="light"
      />
    </SceneShell>
  );
};

const B08_STEPS: readonly LaptopTabStep[] = [
  { tab: "Pencocokan Hulu–Hilir 30 Hari | SIGAP", siblingTab: "Simulasi What-If", urlPath: "/dashboard#cocok", startFrame: 0 },
  { tab: "Simulasi Kebijakan What-If | SIGAP", siblingTab: "Pencocokan", urlPath: "/dashboard#simulasi", startFrame: 384 },
];
const B08_ZOOMS: readonly ZoomBeat[] = [
  { startFrame: 58, holdEnd: 170, exitFrame: 196, scale: 1.2, originX: 60, originY: 44 },
  { startFrame: 214, holdEnd: 330, exitFrame: 354, scale: 1.18, originX: 45, originY: 74 },
];

const Beat08DashCocok: React.FC = () => {
  const beat = BEATS[7];
  return (
    <SceneShell chapter={beat.chapter} title={beat.title} studio="light">
      <Laptop3D
        videoSrc={beat.clipFile}
        playbackRate={1.0}
        clipDurationSec={beat.clipSec}
        steps={B08_STEPS}
        zoomBeats={B08_ZOOMS}
        width={1500}
        tiltY={LANDING_TILT_Y}
        tiltX={LANDING_TILT_X}
        continuous
        studio="light"
      />
    </SceneShell>
  );
};

const B09_STEPS: readonly LaptopTabStep[] = [
  { tab: "Simulasi Kebijakan What-If | SIGAP", siblingTab: "Ekspor SIPSN", urlPath: "/dashboard#simulasi", startFrame: 0 },
  { tab: "Pengaturan & Ekspor SIPSN | SIGAP", siblingTab: "Simulasi What-If", urlPath: "/dashboard#atur", startFrame: 312 },
];
const B09_ZOOMS: readonly ZoomBeat[] = [
  { startFrame: 44, holdEnd: 270, exitFrame: 294, scale: 1.2, originX: 44, originY: 46 },
];

const Beat09DashSimulasi: React.FC = () => {
  const beat = BEATS[8];
  return (
    <SceneShell chapter={beat.chapter} title={beat.title} studio="light">
      <Laptop3D
        videoSrc={beat.clipFile}
        playbackRate={1.0}
        clipDurationSec={beat.clipSec}
        steps={B09_STEPS}
        zoomBeats={B09_ZOOMS}
        width={1500}
        tiltY={LANDING_TILT_Y}
        tiltX={LANDING_TILT_X}
        continuous
        studio="light"
      />
    </SceneShell>
  );
};

/* ============================================================================
   b10: SEQUENTIAL SINGLE-FOCUS FLOW (ZERO split-screen moving devices!)
   Phase A (0..208f): Continuous Laptop -> Pengaturan SIPSN -> Portal KPI Kelurahan
   Phase B (190..428f): Single Focused 3D Emerald Phone -> Aduan Warga TPA & UU PDP
   ============================================================================ */
const B10_LAPTOP_STEPS: readonly LaptopTabStep[] = [
  { tab: "Pengaturan & Ekspor SIPSN | SIGAP", siblingTab: "Portal Layanan", urlPath: "/dashboard#atur", startFrame: 0 },
  { tab: "KPI 21 Kelurahan | Portal Layanan", siblingTab: "Aduan Warga", urlPath: "/layanan#kpi", startFrame: 96 },
];
const B10_LAPTOP_ZOOMS: readonly ZoomBeat[] = [
  { startFrame: 12, holdEnd: 74, exitFrame: 92, scale: 1.15, originX: 42, originY: 44 },
];

const Beat10AdminThenCitizen: React.FC = () => {
  const beat = BEATS[9];
  const frame = useCurrentFrame();

  const laptopOpacity = interpolate(frame, [B10_MOB_START, B10_MOB_START + 18], [1, 0], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
    easing: Easing.bezier(0.22, 1, 0.36, 1),
  });
  const phoneOpacity = interpolate(frame, [B10_MOB_START, B10_MOB_START + 18], [0, 1], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
    easing: Easing.bezier(0.22, 1, 0.36, 1),
  });

  const citizenStep = frame < B10_MOB_START + 150 ? 1 : 2;

  return (
    <SceneShell chapter={beat.chapter} title={beat.title} studio="light">

      {/* Phase A: Continuous Single Focused Laptop (SIPSN & KPI Kelurahan) */}
      {frame < B10_MOB_START + 22 ? (
        <div
          style={{
            position: "absolute",
            inset: 0,
            display: "flex",
            alignItems: "center",
            justifyContent: "center",
            opacity: laptopOpacity,
          }}
        >
          <Laptop3D
            videoSrc={beat.clipFile}
            playbackRate={1.0}
            clipDurationSec={beat.clipSec}
            steps={B10_LAPTOP_STEPS}
            zoomBeats={B10_LAPTOP_ZOOMS}
            width={1500}
            tiltY={LANDING_TILT_Y}
            tiltX={LANDING_TILT_X}
            continuous
            studio="light"
          />
        </div>
      ) : null}

      {/* Phase B: Single Focused 3D Emerald Phone (Aduan Warga TPA + UU PDP) */}
      <Sequence from={B10_MOB_START} layout="none">
        <div
          style={{
            position: "absolute",
            inset: 0,
            display: "flex",
            alignItems: "center",
            justifyContent: "center",
            gap: 96,
            padding: "0 90px",
            opacity: phoneOpacity,
          }}
        >
          <div style={{ width: 560, display: "flex", flexDirection: "column", gap: 22 }}>
            <div style={{ fontSize: 18, fontWeight: 700, color: "#156B38" }}>
              Portal Warga Surabaya · UU PDP No. 27 Tahun 2022
            </div>
            <h2
              style={{
                margin: 0,
                fontSize: 50,
                fontWeight: 800,
                lineHeight: 1.08,
                letterSpacing: "-0.025em",
                color: "#08342C",
              }}
            >
              Lapor Aduan TPA &amp; Kontrol Privasi Data
            </h2>
            <p
              style={{
                margin: 0,
                fontSize: 21,
                lineHeight: 1.5,
                color: "#2A5445",
              }}
            >
              Warga sekitar Benowo dapat melaporkan bau atau asap langsung dari ponsel, melacak
              tiket penanganan, serta mengelola persetujuan data pribadinya secara transparan.
            </p>

            <div style={{ display: "flex", flexDirection: "column", gap: 14, marginTop: 8 }}>
              {[
                { n: "1", t: "Kirim aduan bau/asap kawasan TPA — tiket AD otomatis terlacak" },
                { n: "2", t: "Kelola persetujuan & audit privasi data sesuai UU PDP 27/2022" },
              ].map((s, idx) => {
                const active = citizenStep >= idx + 1;
                return (
                  <div
                    key={s.n}
                    style={{
                      display: "flex",
                      alignItems: "center",
                      gap: 16,
                      padding: "15px 18px",
                      borderRadius: 14,
                      background: active ? "#FFFFFF" : "rgba(255, 255, 255, 0.52)",
                      border: active
                        ? "1.5px solid #2A9652"
                        : "1px solid rgba(11, 59, 46, 0.14)",
                      boxShadow: active ? "0 10px 24px -10px rgba(11, 59, 46, 0.2)" : "none",
                    }}
                  >
                    <span
                      style={{
                        width: 34,
                        height: 34,
                        borderRadius: 10,
                        background: active ? "#146C43" : "#CFE2D5",
                        color: active ? "#FFFFFF" : "#355E4E",
                        fontWeight: 800,
                        fontSize: 17,
                        display: "flex",
                        alignItems: "center",
                        justifyContent: "center",
                        flexShrink: 0,
                      }}
                    >
                      {s.n}
                    </span>
                    <span
                      style={{
                        fontSize: 18.5,
                        fontWeight: active ? 700 : 500,
                        color: active ? "#08342C" : "#3D6355",
                      }}
                    >
                      {s.t}
                    </span>
                  </div>
                );
              })}
            </div>
          </div>

          <Phone3DGreen
            videoSrc={beat.clipMobileFile ?? "clips/m10_mobile_aduan.mp4"}
            playbackRate={1.0}
            clipDurationSec={beat.clipMobileSec ?? 8.067}
            width={430}
            enterDelay={0}
            tiltY={-9}
            tiltX={4}
            tiltZ={-2}
            chassisColor="emerald"
            studio="light"
          />
        </div>
      </Sequence>
    </SceneShell>
  );
};

/* b11: Clean Calm Closing Brand Finale (327f, Dark Emerald Studio — Single Focal Point) */
const Beat11ClosingFinale: React.FC = () => {
  const beat = BEATS[10];
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const pop = spring({ frame, fps, config: { damping: 20, stiffness: 82 } });

  return (
    <SceneShell chapter={beat.chapter} title={beat.title} studio="dark">
      <div
        style={{
          display: "flex",
          flexDirection: "column",
          alignItems: "center",
          justifyContent: "center",
          textAlign: "center",
          maxWidth: 1180,
          gap: 22,
          opacity: interpolate(pop, [0, 0.45], [0, 1], { extrapolateRight: "clamp" }),
          transform: `translateY(${interpolate(pop, [0, 1], [26, 0])}px)`,
        }}
      >
        <div style={{ display: "flex", alignItems: "center", gap: 26, marginBottom: 4 }}>
          <div
            style={{
              width: 96,
              height: 96,
              borderRadius: "50%",
              background: "#FFFFFF",
              padding: 10,
              display: "flex",
              alignItems: "center",
              justifyContent: "center",
              boxShadow: "0 18px 42px -12px rgba(0, 0, 0, 0.55)",
            }}
          >
            <Img
              src={staticFile("assets/logo.png")}
              style={{ width: "100%", height: "100%", objectFit: "contain" }}
            />
          </div>
          <div style={{ width: 1.5, height: 54, background: "rgba(255,255,255,0.28)" }} />
          <Img
            src={staticFile("assets/logo-its.png")}
            style={{
              width: 92,
              height: 92,
              objectFit: "contain",
              filter: "drop-shadow(0 12px 24px rgba(0,0,0,0.45))",
            }}
          />
        </div>

        <h1
          style={{
            margin: 0,
            fontSize: 96,
            fontWeight: 800,
            lineHeight: 1.02,
            letterSpacing: "-0.03em",
            color: "#FFFFFF",
          }}
        >
          SIGAP <span style={{ color: "#9BE357" }}>Sampah</span>
        </h1>
        <p
          style={{
            margin: 0,
            fontSize: 34,
            fontWeight: 600,
            color: "#DDF8EA",
            lineHeight: 1.32,
          }}
        >
          Sampah terpantau, Surabaya lega.
        </p>

        <div
          style={{
            display: "grid",
            gridTemplateColumns: "repeat(4, 1fr)",
            gap: 16,
            width: "100%",
            marginTop: 18,
          }}
        >
          {[
            { v: "9 TPS3R", l: "Smart Scale IoT Hibrida" },
            { v: "≤ 3 Klik", l: "PWA Petugas Offline-First" },
            { v: "31 Kec.", l: "Peta, Rekonsiliasi & SIPSN" },
            { v: "UU PDP", l: "Portal Aduan & Privasi Warga" },
          ].map((m) => (
            <div
              key={m.v}
              style={{
                padding: "18px 20px",
                borderRadius: 16,
                background: "rgba(255,255,255,0.07)",
                border: "1px solid rgba(255,255,255,0.16)",
                display: "flex",
                flexDirection: "column",
                gap: 6,
              }}
            >
              <strong style={{ fontSize: 30, fontWeight: 800, color: "#9BE357" }}>{m.v}</strong>
              <span style={{ fontSize: 16, fontWeight: 500, color: "#D9F4E5" }}>{m.l}</span>
            </div>
          ))}
        </div>

        <div
          style={{
            marginTop: 18,
            fontSize: 18,
            color: "#BCE5D4",
            fontWeight: 600,
          }}
        >
          Kelompok 7 · Departemen Teknologi Informasi · FTEIC ITS · 2026
        </div>
      </div>
    </SceneShell>
  );
};

const MasterSoundtrack: React.FC = () => {
  return <Audio src={staticFile("audio/master_track_r10.mp3")} volume={1} />;
};

const GlobalProgressBar: React.FC = () => {
  const frame = useCurrentFrame();
  const progress = Math.min(
    1,
    Math.max(0, frame / Math.max(1, TOTAL_DURATION_FRAMES - 1))
  );

  return (
    <div
      style={{
        position: "absolute",
        left: 0,
        right: 0,
        bottom: 0,
        height: 3,
        background: "rgba(128, 175, 145, 0.18)",
        zIndex: 50,
        pointerEvents: "none",
      }}
    >
      <div
        style={{
          width: `${progress * 100}%`,
          height: "100%",
          background: "linear-gradient(90deg, #78CF34 0%, #34C88A 62%, #1AA4B8 100%)",
        }}
      />
    </div>
  );
};

export const SigapDemo: React.FC = () => {
  return (
    <AbsoluteFill style={{ fontFamily: FONT_OUTFIT, background: "#051D18" }}>
      <MasterSoundtrack />
      <TransitionSeries>
        <TransitionSeries.Sequence name="b01 Tantangan Surabaya" durationInFrames={BEATS[0].durationInFrames}>
          <Beat01KineticIntro />
        </TransitionSeries.Sequence>
        <TransitionSeries.Transition presentation={fade()} timing={SMOOTH_FADE_TIMING} />
        <TransitionSeries.Sequence name="b02 Beranda & Sankey" durationInFrames={BEATS[1].durationInFrames}>
          <Beat02LandingHeroSankey />
        </TransitionSeries.Sequence>
        <TransitionSeries.Transition presentation={fade()} timing={SMOOTH_FADE_TIMING} />
        <TransitionSeries.Sequence name="b03 Lapangan & Smart Scale 3D" durationInFrames={BEATS[2].durationInFrames}>
          <Beat03LandingFieldIot />
        </TransitionSeries.Sequence>
        <TransitionSeries.Transition presentation={fade()} timing={SMOOTH_FADE_TIMING} />
        <TransitionSeries.Sequence name="b04 Perwali, Dual HP & Surabaya Malam" durationInFrames={BEATS[3].durationInFrames}>
          <Beat04LandingSliderFooter />
        </TransitionSeries.Sequence>
        <TransitionSeries.Transition presentation={fade()} timing={SMOOTH_FADE_TIMING} />
        <TransitionSeries.Sequence name="b05 Login & PWA 3 Klik" durationInFrames={BEATS[4].durationInFrames}>
          <Beat05LoginThenPwa />
        </TransitionSeries.Sequence>
        <TransitionSeries.Transition presentation={fade()} timing={SMOOTH_FADE_TIMING} />
        <TransitionSeries.Sequence name="b06 Dasbor Ringkasan KRITIS" durationInFrames={BEATS[5].durationInFrames}>
          <Beat06DashRingkasan />
        </TransitionSeries.Sequence>
        <TransitionSeries.Transition presentation={fade()} timing={SMOOTH_FADE_TIMING} />
        <TransitionSeries.Sequence name="b07 Peta 31 Kecamatan" durationInFrames={BEATS[6].durationInFrames}>
          <Beat07DashMap />
        </TransitionSeries.Sequence>
        <TransitionSeries.Transition presentation={fade()} timing={SMOOTH_FADE_TIMING} />
        <TransitionSeries.Sequence name="b08 Pencocokan -12,0%" durationInFrames={BEATS[7].durationInFrames}>
          <Beat08DashCocok />
        </TransitionSeries.Sequence>
        <TransitionSeries.Transition presentation={fade()} timing={SMOOTH_FADE_TIMING} />
        <TransitionSeries.Sequence name="b09 Simulasi What-If" durationInFrames={BEATS[8].durationInFrames}>
          <Beat09DashSimulasi />
        </TransitionSeries.Sequence>
        <TransitionSeries.Transition presentation={fade()} timing={SMOOTH_FADE_TIMING} />
        <TransitionSeries.Sequence name="b10 SIPSN, KPI & Aduan Warga" durationInFrames={BEATS[9].durationInFrames}>
          <Beat10AdminThenCitizen />
        </TransitionSeries.Sequence>
        <TransitionSeries.Transition presentation={fade()} timing={SMOOTH_FADE_TIMING} />
        <TransitionSeries.Sequence name="b11 Penutup SIGAP Sampah" durationInFrames={BEATS[10].durationInFrames}>
          <Beat11ClosingFinale />
        </TransitionSeries.Sequence>
      </TransitionSeries>
      <GlobalProgressBar />
    </AbsoluteFill>
  );
};
