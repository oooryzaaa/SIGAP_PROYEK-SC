import React from "react";
import { Audio, Video } from "@remotion/media";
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
  SubtitleCue,
  TA_SCENES,
  TA_TOTAL_FRAMES,
  TA_TRANSITION_FRAMES,
  TaSceneMeta,
} from "./taTimings";

const TRANS_TIMING = springTiming({
  config: { damping: 200 },
  durationInFrames: TA_TRANSITION_FRAMES,
});

const TILT_Y = -1.5;
const TILT_X = 1.8;

/* ============================================================================
   SHARED GEMASTIK OVERLAYS: Indonesian Subtitle Bar & Floating Callout Chips
   ============================================================================ */
const SubtitleOverlay: React.FC<{
  subtitles: readonly SubtitleCue[];
  speaker: string;
}> = ({ subtitles, speaker }) => {
  const frame = useCurrentFrame();
  const active = subtitles.find(
    (c) => frame >= c.startFrame && frame < c.endFrame
  );
  if (!active) return null;

  const fadeIn = interpolate(
    frame,
    [active.startFrame, active.startFrame + 6],
    [0, 1],
    { extrapolateLeft: "clamp", extrapolateRight: "clamp" }
  );
  const fadeOut = interpolate(
    frame,
    [active.endFrame - 6, active.endFrame],
    [1, 0],
    { extrapolateLeft: "clamp", extrapolateRight: "clamp" }
  );
  const opacity = Math.min(fadeIn, fadeOut);

  return (
    <div
      style={{
        position: "absolute",
        left: 0,
        right: 0,
        bottom: 22,
        display: "flex",
        justifyContent: "center",
        zIndex: 60,
        pointerEvents: "none",
        opacity,
      }}
    >
      <div
        style={{
          maxWidth: 1320,
          padding: "12px 26px",
          borderRadius: 16,
          background: "rgba(4, 20, 16, 0.86)",
          border: "1.5px solid rgba(155, 227, 87, 0.36)",
          boxShadow: "0 14px 36px rgba(0, 0, 0, 0.42)",
          display: "flex",
          alignItems: "center",
          gap: 14,
          backdropFilter: "blur(8px)",
        }}
      >
        <span
          style={{
            padding: "4px 11px",
            borderRadius: 8,
            background: "rgba(155, 227, 87, 0.18)",
            border: "1px solid rgba(155, 227, 87, 0.48)",
            color: "#A9EC68",
            fontSize: 14,
            fontWeight: 800,
            letterSpacing: "0.02em",
            textTransform: "uppercase",
            flexShrink: 0,
          }}
        >
          {speaker}
        </span>
        <span
          style={{
            fontSize: 23,
            fontWeight: 600,
            color: "#F4FCF6",
            lineHeight: 1.32,
            letterSpacing: "-0.01em",
            textShadow: "0 1px 4px rgba(0,0,0,0.45)",
          }}
        >
          {active.text}
        </span>
      </div>
    </div>
  );
};

interface CalloutItem {
  startFrame: number;
  endFrame: number;
  top?: number;
  left?: number;
  right?: number;
  bottom?: number;
  tag: string;
  text: string;
  accent?: string;
}

const CalloutLayer: React.FC<{ items: readonly CalloutItem[] }> = ({
  items,
}) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();

  return (
    <>
      {items.map((item, idx) => {
        if (frame < item.startFrame || frame > item.endFrame) return null;
        const enter = spring({
          frame: frame - item.startFrame,
          fps,
          config: { damping: 22, stiffness: 130, mass: 0.8 },
        });
        const exit = interpolate(
          frame,
          [item.endFrame - 10, item.endFrame],
          [1, 0],
          { extrapolateLeft: "clamp", extrapolateRight: "clamp" }
        );
        const accent = item.accent ?? "#9BE357";
        return (
          <div
            key={idx}
            style={{
              position: "absolute",
              top: item.top,
              left: item.left,
              right: item.right,
              bottom: item.bottom,
              zIndex: 45,
              opacity: Math.min(enter, exit),
              transform: `translateY(${(1 - enter) * 18}px) scale(${
                0.94 + enter * 0.06
              })`,
              padding: "12px 18px",
              borderRadius: 14,
              background: "rgba(5, 25, 20, 0.9)",
              border: `1.5px solid ${accent}`,
              boxShadow: "0 14px 30px rgba(0, 0, 0, 0.36)",
              maxWidth: 380,
              pointerEvents: "none",
            }}
          >
            <div
              style={{
                fontSize: 12.5,
                fontWeight: 800,
                letterSpacing: "0.04em",
                textTransform: "uppercase",
                color: accent,
                marginBottom: 3,
              }}
            >
              {item.tag}
            </div>
            <div
              style={{
                fontSize: 17.5,
                fontWeight: 600,
                color: "#F4FCF6",
                lineHeight: 1.3,
              }}
            >
              {item.text}
            </div>
          </div>
        );
      })}
    </>
  );
};

const SceneAudio: React.FC<{ scene: TaSceneMeta; includeVoice: boolean }> = ({
  scene,
  includeVoice,
}) => {
  if (!includeVoice) return null;
  return (
    <Sequence from={14}>
      <Audio src={staticFile(scene.audioFile)} volume={1} />
    </Sequence>
  );
};

/* ============================================================================
   S01: LATAR BELAKANG MASALAH — 3 YouTube B-Roll Clips + Source Credit + Data
   ============================================================================ */
const Scene01Background: React.FC<{ includeVoice: boolean }> = ({
  includeVoice,
}) => {
  const scene = TA_SCENES[0];
  const frame = useCurrentFrame();
  const dur = scene.durationInFrames;
  const third = Math.floor(dur / 3);

  const ytSegments = [
    {
      clip: "clips/yt_cnn_tpa.mp4",
      source: "Sumber: CNN Indonesia — Kontroversi Wacana Pembukaan TPA Baru di Surabaya (YouTube)",
      start: 0,
      end: third,
      statVal: "3,00 Juta Jiwa",
      statLabel: "Bertumpu pada 1 TPA Aktif (TPA Benowo · BOT s.d. 2032)",
      statAccent: "#9BE357",
    },
    {
      clip: "clips/yt_psel_jokowi.mp4",
      source: "Sumber: Sekretariat Presiden — Peresmian PSEL TPA Benowo, 6 Mei 2021 (YouTube)",
      start: third,
      end: third * 2,
      statVal: "1.624 t/h vs 1.000 t/h",
      statLabel: "Masuk TPA (+5,7% YoY) melampaui plafon gasifikasi PSEL",
      statAccent: "#FF9B78",
    },
    {
      clip: "clips/yt_beritasatu.mp4",
      source: "Sumber: BeritaSatu — Wajah Baru TPA Benowo Surabaya (YouTube)",
      start: third * 2,
      end: dur,
      statVal: "±624 t/h Residu (38,4%)",
      statLabel: "Pengurangan hulu baru 7,43% vs target Perwali 35,29% · Kebakaran Blok 1B (±900 m²)",
      statAccent: "#FF865B",
    },
  ];

  const activeIdx = frame < third ? 0 : frame < third * 2 ? 1 : 2;
  const activeSeg = ytSegments[activeIdx];
  const localFrame = frame - activeSeg.start;
  const cardEnter = interpolate(localFrame, [0, 18], [0, 1], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
    easing: Easing.bezier(0.22, 1, 0.36, 1),
  });

  return (
    <AbsoluteFill style={{ background: "#041612", fontFamily: FONT_OUTFIT }}>
      <SceneAudio scene={scene} includeVoice={includeVoice} />

      {/* Full-bleed YouTube B-roll footage with smooth crossfades */}
      {ytSegments.map((seg, i) => (
        <Sequence
          key={seg.clip}
          from={seg.start}
          durationInFrames={seg.end - seg.start + 12}
        >
          <AbsoluteFill>
            <Video
              src={staticFile(seg.clip)}
              muted
              loop
              objectFit="cover"
              style={{
                width: "100%",
                height: "100%",
                filter: "brightness(0.42) contrast(1.06) saturate(0.92)",
              }}
            />
          </AbsoluteFill>
        </Sequence>
      ))}

      {/* Cinematic emerald gradient overlay for crisp text legibility */}
      <AbsoluteFill
        style={{
          background:
            "linear-gradient(180deg, rgba(4,22,18,0.72) 0%, rgba(4,22,18,0.28) 45%, rgba(4,22,18,0.86) 100%)",
        }}
      />

      {/* Top header + YouTube Source Credit Badge */}
      <div
        style={{
          position: "absolute",
          top: 28,
          left: 56,
          right: 56,
          display: "flex",
          justifyContent: "space-between",
          alignItems: "flex-start",
          zIndex: 30,
        }}
      >
        <div>
          <div style={{ fontSize: 15, fontWeight: 700, color: "#A9EC68" }}>
            {scene.chapter}
          </div>
          <div
            style={{
              fontSize: 32,
              fontWeight: 800,
              color: "#FFFFFF",
              letterSpacing: "-0.02em",
              marginTop: 2,
            }}
          >
            {scene.title}
          </div>
        </div>

        {/* Explicit YouTube Source Citation */}
        <div
          style={{
            padding: "9px 16px",
            borderRadius: 12,
            background: "rgba(4, 20, 16, 0.84)",
            border: "1px solid rgba(255, 255, 255, 0.24)",
            color: "#E4F7EB",
            fontSize: 14,
            fontWeight: 600,
            maxWidth: 600,
            textAlign: "right",
          }}
        >
          {activeSeg.source}
        </div>
      </div>

      {/* Center Kinetic Crisis Card synced with active B-roll */}
      <div
        style={{
          position: "absolute",
          inset: 0,
          display: "flex",
          flexDirection: "column",
          alignItems: "center",
          justifyContent: "center",
          paddingBottom: 64,
          zIndex: 25,
          opacity: cardEnter,
          transform: `translateY(${(1 - cardEnter) * 24}px)`,
        }}
      >
        <div
          style={{
            padding: "36px 52px",
            borderRadius: 26,
            background: "rgba(5, 26, 21, 0.82)",
            border: `2px solid ${activeSeg.statAccent}`,
            boxShadow: "0 24px 60px rgba(0,0,0,0.5)",
            textAlign: "center",
            maxWidth: 1120,
            backdropFilter: "blur(10px)",
          }}
        >
          <div
            style={{
              fontSize: 82,
              fontWeight: 800,
              color: activeSeg.statAccent,
              letterSpacing: "-0.03em",
              lineHeight: 1.05,
            }}
          >
            {activeSeg.statVal}
          </div>
          <div
            style={{
              marginTop: 14,
              fontSize: 28,
              fontWeight: 600,
              color: "#F4FCF6",
              lineHeight: 1.35,
            }}
          >
            {activeSeg.statLabel}
          </div>

          {/* 3-pill summary bar */}
          <div
            style={{
              marginTop: 26,
              display: "flex",
              justifyContent: "center",
              gap: 16,
              flexWrap: "wrap",
            }}
          >
            {[
              "APKL 19/20 · USG 15/15 (#1)",
              "Rumah Tangga 85,2% · Organik ~60%",
              "Gap Perwali −27,86 pp (4,7× di bawah target)",
            ].map((pill) => (
              <span
                key={pill}
                style={{
                  padding: "8px 16px",
                  borderRadius: 99,
                  background: "rgba(255,255,255,0.09)",
                  border: "1px solid rgba(255,255,255,0.2)",
                  fontSize: 16,
                  fontWeight: 600,
                  color: "#D8F4E3",
                }}
              >
                {pill}
              </span>
            ))}
          </div>
        </div>
      </div>

      <SubtitleOverlay subtitles={scene.subtitles} speaker={scene.speaker} />
    </AbsoluteFill>
  );
};

/* ============================================================================
   S02: SOLUSI & ARSITEKTUR 4 LAPIS (AHP/WDM Paket C 3,76 + 4-Layer Flow)
   ============================================================================ */
const Scene02Architecture: React.FC<{ includeVoice: boolean }> = ({
  includeVoice,
}) => {
  const scene = TA_SCENES[1];
  const frame = useCurrentFrame();
  const dur = scene.durationInFrames;

  // Highlight each layer sequentially across the scene
  const activeLayer =
    frame < dur * 0.28
      ? 0
      : frame < dur * 0.52
      ? 1
      : frame < dur * 0.74
      ? 2
      : 3;

  const layers = [
    {
      num: "01",
      title: "Perangkat Lapangan",
      desc: "Smart Scale IoT di 9 TPS3R utama, Jembatan Timbang TPA Benowo, & PWA di ratusan TPS kecil.",
      tag: "Akuisisi Hibrida",
    },
    {
      num: "02",
      title: "Jaringan Komunikasi",
      desc: "4G LTE protokol MQTT ringan + ring buffer offline untuk IoT; HTTPS/TLS untuk PWA petugas.",
      tag: "Anti Putus Sinyal",
    },
    {
      num: "03",
      title: "Cloud Jakarta (UU PDP)",
      desc: "PostgreSQL + TimescaleDB, enkripsi AES-256, mesin peringatan WASPADA/KRITIS & rekonsiliasi ±5%.",
      tag: "SLA ≥ 99,5%",
    },
    {
      num: "04",
      title: "Aplikasi & Interoperabilitas",
      desc: "Dasbor Eksekutif DLH (≤ 5 menit), PWA ≤ 3 klik, Portal Aduan Warga, & Ekspor JSON API SIPSN.",
      tag: "Permen LHK 6/2022",
    },
  ];

  return (
    <SceneShell chapter={scene.chapter} title={scene.title} studio="dark">
      <SceneAudio scene={scene} includeVoice={includeVoice} />

      <div
        style={{
          width: "100%",
          maxWidth: 1620,
          display: "flex",
          flexDirection: "column",
          gap: 28,
          paddingBottom: 68,
        }}
      >
        {/* Top Row: Brand + AHP/WDM Winner Banner */}
        <div
          style={{
            display: "grid",
            gridTemplateColumns: "1.15fr 1fr",
            gap: 24,
            alignItems: "center",
          }}
        >
          <div style={{ display: "flex", alignItems: "center", gap: 22 }}>
            <div
              style={{
                width: 82,
                height: 82,
                borderRadius: "50%",
                background: "#FFFFFF",
                padding: 10,
                display: "flex",
                alignItems: "center",
                justifyContent: "center",
                flexShrink: 0,
              }}
            >
              <Img
                src={staticFile("assets/logo.png")}
                style={{ width: "100%", height: "100%", objectFit: "contain" }}
              />
            </div>
            <div>
              <div style={{ fontSize: 52, fontWeight: 800, color: "#FFFFFF", lineHeight: 1.05 }}>
                SIGAP <span style={{ color: "#9BE357" }}>Sampah</span>
              </div>
              <div style={{ fontSize: 21, color: "#CFECE0", marginTop: 6 }}>
                Sistem Pemantauan Tonase &amp; Peringatan Dini TPA Benowo Berbasis IoT Hibrida
              </div>
            </div>
          </div>

          <div
            style={{
              padding: "20px 26px",
              borderRadius: 18,
              background: "rgba(155, 227, 87, 0.12)",
              border: "1.5px solid rgba(155, 227, 87, 0.45)",
              display: "flex",
              justifyContent: "space-between",
              alignItems: "center",
            }}
          >
            <div>
              <div style={{ fontSize: 14, fontWeight: 800, color: "#A9EC68", letterSpacing: "0.04em" }}>
                TERPILIH #1 · AHP (CR = 0,014) &amp; WDM
              </div>
              <div style={{ fontSize: 25, fontWeight: 800, color: "#FFFFFF", marginTop: 4 }}>
                Paket C — IoT Hibrida
              </div>
              <div style={{ fontSize: 16, color: "#D6F3E3", marginTop: 2 }}>
                Unggul dari Manual Penuh (3,58) &amp; IoT Semua TPS (3,42)
              </div>
            </div>
            <div style={{ fontSize: 54, fontWeight: 800, color: "#9BE357" }}>3,76</div>
          </div>
        </div>

        {/* 4-Layer Animated Architecture Cards */}
        <div
          style={{
            display: "grid",
            gridTemplateColumns: "repeat(4, 1fr)",
            gap: 20,
          }}
        >
          {layers.map((layer, idx) => {
            const isActive = idx === activeLayer;
            const isPast = idx < activeLayer;
            return (
              <div
                key={layer.num}
                style={{
                  padding: "26px 24px",
                  borderRadius: 20,
                  background: isActive
                    ? "rgba(155, 227, 87, 0.16)"
                    : "rgba(255, 255, 255, 0.05)",
                  border: isActive
                    ? "2px solid #9BE357"
                    : isPast
                    ? "1.5px solid rgba(155, 227, 87, 0.4)"
                    : "1px solid rgba(255, 255, 255, 0.14)",
                  transform: isActive ? "translateY(-8px) scale(1.02)" : "none",
                  boxShadow: isActive
                    ? "0 20px 44px rgba(0, 0, 0, 0.4)"
                    : "none",
                  display: "flex",
                  flexDirection: "column",
                  gap: 12,
                }}
              >
                <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center" }}>
                  <span
                    style={{
                      width: 44,
                      height: 44,
                      borderRadius: 12,
                      background: isActive ? "#9BE357" : "rgba(155,227,87,0.18)",
                      color: isActive ? "#052218" : "#9BE357",
                      fontSize: 20,
                      fontWeight: 800,
                      display: "flex",
                      alignItems: "center",
                      justifyContent: "center",
                    }}
                  >
                    {layer.num}
                  </span>
                  <span
                    style={{
                      fontSize: 13,
                      fontWeight: 700,
                      padding: "4px 10px",
                      borderRadius: 99,
                      background: "rgba(255,255,255,0.09)",
                      color: "#B6EFC8",
                    }}
                  >
                    {layer.tag}
                  </span>
                </div>
                <div style={{ fontSize: 24, fontWeight: 800, color: "#FFFFFF" }}>
                  {layer.title}
                </div>
                <div style={{ fontSize: 17, lineHeight: 1.48, color: "#D5F1E2" }}>
                  {layer.desc}
                </div>
              </div>
            );
          })}
        </div>

        {/* Bottom 2-threshold alert legend */}
        <div style={{ display: "grid", gridTemplateColumns: "1fr 1fr", gap: 20 }}>
          <div
            style={{
              padding: "16px 22px",
              borderRadius: 14,
              background: "rgba(245, 158, 11, 0.14)",
              border: "1.5px solid rgba(245, 158, 11, 0.55)",
              display: "flex",
              alignItems: "center",
              gap: 14,
            }}
          >
            <span style={{ fontSize: 16, fontWeight: 800, color: "#FCD34D" }}>WASPADA</span>
            <span style={{ fontSize: 17, color: "#FEF3C7" }}>
              Proyeksi sampah masuk melebihi rata-rata 30 hari (1.624 ton/hari).
            </span>
          </div>
          <div
            style={{
              padding: "16px 22px",
              borderRadius: 14,
              background: "rgba(239, 68, 68, 0.16)",
              border: "1.5px solid rgba(248, 113, 113, 0.6)",
              display: "flex",
              alignItems: "center",
              gap: 14,
            }}
          >
            <span style={{ fontSize: 16, fontWeight: 800, color: "#FCA5A5" }}>KRITIS</span>
            <span style={{ fontSize: 17, color: "#FEE2E2" }}>
              Proyeksi residu (masuk − 1.000 ton PSEL) melampaui ambang batas DLH.
            </span>
          </div>
        </div>
      </div>

      <SubtitleOverlay subtitles={scene.subtitles} speaker={scene.speaker} />
    </SceneShell>
  );
};

/* ============================================================================
   S03: BERANDA & TRANSPARANSI BEBAN TPA (Sankey Zoom-in)
   ============================================================================ */
const Scene03Landing: React.FC<{ includeVoice: boolean }> = ({
  includeVoice,
}) => {
  const scene = TA_SCENES[2];
  const dur = scene.durationInFrames;
  const steps: readonly LaptopTabStep[] = [
    { tab: "Beranda · SIGAP Sampah", siblingTab: "Portal Layanan", urlPath: "/", startFrame: 0 },
    { tab: "Beban TPA Benowo (Sankey)", siblingTab: "Smart Scale 3D", urlPath: "/#masalah", startFrame: Math.round(dur * 0.42) },
  ];
  const zooms: readonly ZoomBeat[] = [
    { startFrame: 45, holdEnd: Math.round(dur * 0.34), exitFrame: Math.round(dur * 0.42), scale: 1.15, originX: 50, originY: 42 },
    { startFrame: Math.round(dur * 0.5), holdEnd: Math.round(dur * 0.86), exitFrame: dur - 24, scale: 1.22, originX: 52, originY: 56 },
  ];
  const callouts: readonly CalloutItem[] = [
    {
      startFrame: Math.round(dur * 0.52),
      endFrame: Math.round(dur * 0.88),
      top: 108,
      right: 54,
      tag: "Grafik Sankey Real-Time",
      text: "1.624 t/h masuk → 1.000 t/h terolah PSEL + 624 t/h menumpuk di landfill.",
    },
  ];

  return (
    <SceneShell chapter={scene.chapter} title={scene.title} studio="light">
      <SceneAudio scene={scene} includeVoice={includeVoice} />
      <div style={{ paddingBottom: 44 }}>
        <Laptop3D
          videoSrc="clips/m02_landing_hero_sankey.mp4"
          loop
          steps={steps}
          zoomBeats={zooms}
          width={1420}
          tiltY={TILT_Y}
          tiltX={TILT_X}
          studio="light"
        />
      </div>
      <CalloutLayer items={callouts} />
      <SubtitleOverlay subtitles={scene.subtitles} speaker={scene.speaker} />
    </SceneShell>
  );
};

/* ============================================================================
   S04: PENJELASAN ALAT SMART SCALE 3D (Live Exploded View + Hardware Specs)
   ============================================================================ */
const Scene04SmartScale3D: React.FC<{ includeVoice: boolean }> = ({
  includeVoice,
}) => {
  const scene = TA_SCENES[3];
  const dur = scene.durationInFrames;
  const steps: readonly LaptopTabStep[] = [
    { tab: "Smart Scale 3D Interaktif | SIGAP", siblingTab: "Peta 31 Kecamatan", urlPath: "/dashboard#alat", startFrame: 0 },
  ];
  const zooms: readonly ZoomBeat[] = [
    { startFrame: 90, holdEnd: Math.round(dur * 0.36), exitFrame: Math.round(dur * 0.42), scale: 1.18, originX: 44, originY: 48 },
    { startFrame: Math.round(dur * 0.46), holdEnd: Math.round(dur * 0.84), exitFrame: dur - 28, scale: 1.26, originX: 45, originY: 46 },
  ];
  const callouts: readonly CalloutItem[] = [
    {
      startFrame: Math.round(dur * 0.2),
      endFrame: Math.round(dur * 0.48),
      top: 108,
      left: 52,
      tag: "Sensor & Kontrol",
      text: "4 Load Cell + ADC 24-bit HX711 + ESP32 + OLED SSD1306 (0x3C) + 4 Tombol.",
    },
    {
      startFrame: Math.round(dur * 0.5),
      endFrame: Math.round(dur * 0.78),
      top: 108,
      right: 52,
      tag: "Ketahanan Lapangan IP65",
      text: "Casing tahan air & debu, Panel Surya, Modem 4G LTE & Baterai Cadangan.",
    },
    {
      startFrame: Math.round(dur * 0.76),
      endFrame: dur - 18,
      bottom: 112,
      right: 52,
      tag: "Keandalan & Simulasi Wokwi",
      text: "Heartbeat 15 dtk, Ring Buffer offline, MQTT HiveMQ, Skala 1:100 (5 kg = 500 kg).",
      accent: "#38BDF8",
    },
  ];

  return (
    <SceneShell chapter={scene.chapter} title={scene.title} studio="dark">
      <SceneAudio scene={scene} includeVoice={includeVoice} />
      <div style={{ paddingBottom: 44 }}>
        <Laptop3D
          videoSrc="clips/ta_alat_3d.mp4"
          loop
          steps={steps}
          zoomBeats={zooms}
          width={1420}
          tiltY={TILT_Y}
          tiltX={TILT_X}
          studio="dark"
        />
      </div>
      <CalloutLayer items={callouts} />
      <SubtitleOverlay subtitles={scene.subtitles} speaker={scene.speaker} />
    </SceneShell>
  );
};

/* ============================================================================
   S05: LOGIN & PWA PETUGAS (≤ 3 Klik, Offline-First)
   ============================================================================ */
const Scene05LoginPwa: React.FC<{ includeVoice: boolean }> = ({
  includeVoice,
}) => {
  const scene = TA_SCENES[4];
  const frame = useCurrentFrame();
  const dur = scene.durationInFrames;
  const pwaStart = Math.round(dur * 0.24);

  const loginOpacity = interpolate(frame, [pwaStart, pwaStart + 18], [1, 0], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
  });
  const pwaOpacity = interpolate(frame, [pwaStart, pwaStart + 18], [0, 1], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
  });

  const rel = Math.max(0, frame - pwaStart);
  const pwaDur = dur - pwaStart;
  const activeStep = rel < pwaDur * 0.34 ? 1 : rel < pwaDur * 0.68 ? 2 : 3;

  return (
    <SceneShell chapter={scene.chapter} title={scene.title} studio="dark">
      <SceneAudio scene={scene} includeVoice={includeVoice} />

      {frame < pwaStart + 22 ? (
        <div
          style={{
            position: "absolute",
            inset: 0,
            display: "flex",
            alignItems: "center",
            justifyContent: "center",
            paddingBottom: 44,
            opacity: loginOpacity,
          }}
        >
          <Laptop3D
            videoSrc="clips/m05_login.mp4"
            loop
            steps={[
              { tab: "Masuk Portal Petugas | SIGAP", siblingTab: "Beranda", urlPath: "/login", startFrame: 0 },
            ]}
            zoomBeats={[
              { startFrame: 24, holdEnd: Math.max(40, pwaStart - 30), exitFrame: pwaStart, scale: 1.18, originX: 50, originY: 50 },
            ]}
            width={1420}
            tiltY={TILT_Y}
            tiltX={TILT_X}
            studio="dark"
          />
        </div>
      ) : null}

      <Sequence from={pwaStart} layout="none">
        <div
          style={{
            position: "absolute",
            inset: 0,
            display: "flex",
            alignItems: "center",
            justifyContent: "center",
            gap: 88,
            padding: "0 90px 52px",
            opacity: pwaOpacity,
          }}
        >
          <div style={{ width: 580, display: "flex", flexDirection: "column", gap: 20 }}>
            <div style={{ fontSize: 17, fontWeight: 700, color: "#9BE357" }}>
              PWA Petugas Lapangan · Offline-First (&lt; 30 MB)
            </div>
            <h2
              style={{
                margin: 0,
                fontSize: 48,
                fontWeight: 800,
                lineHeight: 1.08,
                letterSpacing: "-0.025em",
                color: "#FFFFFF",
              }}
            >
              Catat Setoran Maksimal 3 Klik di TPS
            </h2>
            <div style={{ display: "flex", flexDirection: "column", gap: 14, marginTop: 6 }}>
              {[
                { n: "1", t: "Pilih titik TPS & ikon kategori (Organik / Anorganik / Residu)" },
                { n: "2", t: "Isi berat timbangan (180 kg) & ambil foto bukti wajib" },
                { n: "3", t: "Tekan Kirim — validasi rentang otomatis & sync offline" },
              ].map((s, idx) => {
                const on = activeStep >= idx + 1;
                return (
                  <div
                    key={s.n}
                    style={{
                      display: "flex",
                      alignItems: "center",
                      gap: 16,
                      padding: "14px 18px",
                      borderRadius: 14,
                      background: on
                        ? "rgba(155, 227, 87, 0.16)"
                        : "rgba(255, 255, 255, 0.05)",
                      border: on
                        ? "1.5px solid rgba(155, 227, 87, 0.6)"
                        : "1px solid rgba(255, 255, 255, 0.12)",
                    }}
                  >
                    <span
                      style={{
                        width: 34,
                        height: 34,
                        borderRadius: 10,
                        background: on ? "#9BE357" : "rgba(255,255,255,0.14)",
                        color: on ? "#052319" : "#D5F0E2",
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
                    <span style={{ fontSize: 19, fontWeight: on ? 700 : 500, color: on ? "#FFFFFF" : "#A8CEC0" }}>
                      {s.t}
                    </span>
                  </div>
                );
              })}
            </div>
          </div>

          <Phone3DGreen
            videoSrc="clips/m05_pwa.mp4"
            loop
            width={410}
            enterDelay={0}
            tiltY={-9}
            tiltX={4}
            tiltZ={-2}
            chassisColor="lime"
            studio="dark"
          />
        </div>
      </Sequence>

      <SubtitleOverlay subtitles={scene.subtitles} speaker={scene.speaker} />
    </SceneShell>
  );
};

/* ============================================================================
   S06: DASBOR EKSEKUTIF DLH (Status KRITIS, Grafik 30 Hari & Komposisi)
   ============================================================================ */
const Scene06Dashboard: React.FC<{ includeVoice: boolean }> = ({
  includeVoice,
}) => {
  const scene = TA_SCENES[5];
  const dur = scene.durationInFrames;
  const zooms: readonly ZoomBeat[] = [
    { startFrame: 40, holdEnd: Math.round(dur * 0.3), exitFrame: Math.round(dur * 0.36), scale: 1.2, originX: 46, originY: 28 },
    { startFrame: Math.round(dur * 0.38), holdEnd: Math.round(dur * 0.62), exitFrame: Math.round(dur * 0.68), scale: 1.24, originX: 88, originY: 42 },
    { startFrame: Math.round(dur * 0.7), holdEnd: Math.round(dur * 0.9), exitFrame: dur - 20, scale: 1.18, originX: 52, originY: 64 },
  ];
  const callouts: readonly CalloutItem[] = [
    {
      startFrame: Math.round(dur * 0.38),
      endFrame: Math.round(dur * 0.66),
      top: 108,
      left: 54,
      tag: "Peringatan Dini Otomatis",
      text: "WASPADA (> rata-rata 30 hari) & KRITIS (residu > ambang DLH).",
      accent: "#FF865B",
    },
  ];

  return (
    <SceneShell chapter={scene.chapter} title={scene.title} studio="light">
      <SceneAudio scene={scene} includeVoice={includeVoice} />
      <div style={{ paddingBottom: 44 }}>
        <Laptop3D
          videoSrc="clips/ta_dash_ringkasan.mp4"
          loop
          steps={[
            { tab: "Ringkasan Eksekutif DLH | SIGAP", siblingTab: "Peta 31 Kecamatan", urlPath: "/dashboard#ringkasan", startFrame: 0 },
          ]}
          zoomBeats={zooms}
          width={1420}
          tiltY={TILT_Y}
          tiltX={TILT_X}
          studio="light"
        />
      </div>
      <CalloutLayer items={callouts} />
      <SubtitleOverlay subtitles={scene.subtitles} speaker={scene.speaker} />
    </SceneShell>
  );
};

/* ============================================================================
   S07: PETA 31 KECAMATAN & 21 TITIK TIMBANG
   ============================================================================ */
const Scene07Map: React.FC<{ includeVoice: boolean }> = ({ includeVoice }) => {
  const scene = TA_SCENES[6];
  const dur = scene.durationInFrames;
  const zooms: readonly ZoomBeat[] = [
    { startFrame: 42, holdEnd: Math.round(dur * 0.82), exitFrame: dur - 22, scale: 1.26, originX: 44, originY: 54 },
  ];
  const callouts: readonly CalloutItem[] = [
    {
      startFrame: 60,
      endFrame: dur - 26,
      top: 108,
      right: 54,
      tag: "Pemantauan Spasial",
      text: "Choropleth 31 kecamatan + 21 titik aktif (9 TPS3R IoT & 12 klaster TPS).",
    },
  ];

  return (
    <SceneShell chapter={scene.chapter} title={scene.title} studio="light">
      <SceneAudio scene={scene} includeVoice={includeVoice} />
      <div style={{ paddingBottom: 44 }}>
        <Laptop3D
          videoSrc="clips/m07_dash_map.mp4"
          loop
          steps={[
            { tab: "Peta 31 Kecamatan & 21 Titik | SIGAP", siblingTab: "Pencocokan", urlPath: "/dashboard#titik", startFrame: 0 },
          ]}
          zoomBeats={zooms}
          width={1420}
          tiltY={TILT_Y}
          tiltX={TILT_X}
          continuous
          studio="light"
        />
      </div>
      <CalloutLayer items={callouts} />
      <SubtitleOverlay subtitles={scene.subtitles} speaker={scene.speaker} />
    </SceneShell>
  );
};

/* ============================================================================
   S08: AUDIT REKONSILIASI HULU–HILIR ±5%
   ============================================================================ */
const Scene08Reconcile: React.FC<{ includeVoice: boolean }> = ({
  includeVoice,
}) => {
  const scene = TA_SCENES[7];
  const dur = scene.durationInFrames;
  const zooms: readonly ZoomBeat[] = [
    { startFrame: 56, holdEnd: Math.round(dur * 0.5), exitFrame: Math.round(dur * 0.56), scale: 1.22, originX: 52, originY: 42 },
    { startFrame: Math.round(dur * 0.6), holdEnd: Math.round(dur * 0.88), exitFrame: dur - 22, scale: 1.2, originX: 46, originY: 66 },
  ];
  const callouts: readonly CalloutItem[] = [
    {
      startFrame: Math.round(dur * 0.25),
      endFrame: Math.round(dur * 0.86),
      top: 108,
      right: 54,
      tag: "Audit Anti-Manipulasi ±5%",
      text: "29/30 hari cocok · Anomali −12,0% (−185 ton) otomatis ditandai merah.",
      accent: "#FF865B",
    },
  ];

  return (
    <SceneShell chapter={scene.chapter} title={scene.title} studio="light">
      <SceneAudio scene={scene} includeVoice={includeVoice} />
      <div style={{ paddingBottom: 44 }}>
        <Laptop3D
          videoSrc="clips/ta_dash_cocok.mp4"
          loop
          steps={[
            { tab: "Pencocokan Hulu–Hilir 30 Hari | SIGAP", siblingTab: "Simulasi What-If", urlPath: "/dashboard#cocok", startFrame: 0 },
          ]}
          zoomBeats={zooms}
          width={1420}
          tiltY={TILT_Y}
          tiltX={TILT_X}
          continuous
          studio="light"
        />
      </div>
      <CalloutLayer items={callouts} />
      <SubtitleOverlay subtitles={scene.subtitles} speaker={scene.speaker} />
    </SceneShell>
  );
};

/* ============================================================================
   S09: SIMULASI KEBIJAKAN WHAT-IF (Perwali 35,29% -> 51 t/h; Impas 38,4% -> 0)
   ============================================================================ */
const Scene09WhatIf: React.FC<{ includeVoice: boolean }> = ({
  includeVoice,
}) => {
  const scene = TA_SCENES[8];
  const dur = scene.durationInFrames;
  const zooms: readonly ZoomBeat[] = [
    { startFrame: 60, holdEnd: Math.round(dur * 0.56), exitFrame: Math.round(dur * 0.62), scale: 1.24, originX: 45, originY: 36 },
    { startFrame: Math.round(dur * 0.66), holdEnd: Math.round(dur * 0.9), exitFrame: dur - 22, scale: 1.2, originX: 48, originY: 66 },
  ];
  const callouts: readonly CalloutItem[] = [
    {
      startFrame: Math.round(dur * 0.35),
      endFrame: Math.round(dur * 0.64),
      top: 108,
      right: 54,
      tag: "Target Perwali 64/2018",
      text: "Pengurangan hulu 35,29% menurunkan residu landfill drastis ke 51 ton/hari.",
    },
    {
      startFrame: Math.round(dur * 0.66),
      endFrame: dur - 22,
      top: 108,
      right: 54,
      tag: "Titik Impas 0 Residu",
      text: "Pengurangan 38,4% membuat seluruh sampah tertangani PSEL 1.000 ton/hari.",
      accent: "#38BDF8",
    },
  ];

  return (
    <SceneShell chapter={scene.chapter} title={scene.title} studio="light">
      <SceneAudio scene={scene} includeVoice={includeVoice} />
      <div style={{ paddingBottom: 44 }}>
        <Laptop3D
          videoSrc="clips/ta_dash_simulasi.mp4"
          loop
          steps={[
            { tab: "Simulasi Kebijakan What-If | SIGAP", siblingTab: "Pengaturan", urlPath: "/dashboard#simulasi", startFrame: 0 },
          ]}
          zoomBeats={zooms}
          width={1420}
          tiltY={TILT_Y}
          tiltX={TILT_X}
          continuous
          studio="light"
        />
      </div>
      <CalloutLayer items={callouts} />
      <SubtitleOverlay subtitles={scene.subtitles} speaker={scene.speaker} />
    </SceneShell>
  );
};

/* ============================================================================
   S10: PENGATURAN AMBANG, MODE PENGAMATAN & EKSPOR SIPSN
   ============================================================================ */
const Scene10SettingsSipsn: React.FC<{ includeVoice: boolean }> = ({
  includeVoice,
}) => {
  const scene = TA_SCENES[9];
  const dur = scene.durationInFrames;
  const zooms: readonly ZoomBeat[] = [
    { startFrame: 48, holdEnd: Math.round(dur * 0.46), exitFrame: Math.round(dur * 0.52), scale: 1.22, originX: 30, originY: 42 },
    { startFrame: Math.round(dur * 0.56), holdEnd: Math.round(dur * 0.88), exitFrame: dur - 20, scale: 1.24, originX: 62, originY: 54 },
  ];
  const callouts: readonly CalloutItem[] = [
    {
      startFrame: Math.round(dur * 0.56),
      endFrame: dur - 22,
      top: 108,
      left: 54,
      tag: "Interoperabilitas SIPSN KLH",
      text: "Ekspor JSON harian 1 klik sesuai Permen LHK No. 6/2022 tanpa input ganda.",
    },
  ];

  return (
    <SceneShell chapter={scene.chapter} title={scene.title} studio="light">
      <SceneAudio scene={scene} includeVoice={includeVoice} />
      <div style={{ paddingBottom: 44 }}>
        <Laptop3D
          videoSrc="clips/ta_atur_sipsn.mp4"
          loop
          steps={[
            { tab: "Pengaturan & Ekspor SIPSN | SIGAP", siblingTab: "Portal Layanan", urlPath: "/dashboard#atur", startFrame: 0 },
          ]}
          zoomBeats={zooms}
          width={1420}
          tiltY={TILT_Y}
          tiltX={TILT_X}
          continuous
          studio="light"
        />
      </div>
      <CalloutLayer items={callouts} />
      <SubtitleOverlay subtitles={scene.subtitles} speaker={scene.speaker} />
    </SceneShell>
  );
};

/* ============================================================================
   S11: PORTAL LAYANAN PUBLIK (5 Tab Desktop + Mobile Aduan Warga UU PDP)
   ============================================================================ */
const Scene11CitizenPortal: React.FC<{ includeVoice: boolean }> = ({
  includeVoice,
}) => {
  const scene = TA_SCENES[10];
  const frame = useCurrentFrame();
  const dur = scene.durationInFrames;
  const mobStart = Math.round(dur * 0.62);

  const deskOp = interpolate(frame, [mobStart, mobStart + 18], [1, 0], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
  });
  const mobOp = interpolate(frame, [mobStart, mobStart + 18], [0, 1], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
  });

  return (
    <SceneShell chapter={scene.chapter} title={scene.title} studio="dark">
      <SceneAudio scene={scene} includeVoice={includeVoice} />

      {frame < mobStart + 22 ? (
        <div
          style={{
            position: "absolute",
            inset: 0,
            display: "flex",
            alignItems: "center",
            justifyContent: "center",
            paddingBottom: 44,
            opacity: deskOp,
          }}
        >
          <Laptop3D
            videoSrc="clips/ta_layanan_desktop.mp4"
            loop
            steps={[
              { tab: "Portal Layanan Publik | SIGAP", siblingTab: "Dasbor DLH", urlPath: "/layanan.html", startFrame: 0 },
            ]}
            zoomBeats={[
              { startFrame: 60, holdEnd: Math.round(mobStart * 0.45), exitFrame: Math.round(mobStart * 0.52), scale: 1.18, originX: 50, originY: 46 },
              { startFrame: Math.round(mobStart * 0.58), holdEnd: mobStart - 24, exitFrame: mobStart, scale: 1.18, originX: 50, originY: 50 },
            ]}
            width={1420}
            tiltY={TILT_Y}
            tiltX={TILT_X}
            studio="dark"
          />
        </div>
      ) : null}

      <Sequence from={mobStart} layout="none">
        <div
          style={{
            position: "absolute",
            inset: 0,
            display: "flex",
            alignItems: "center",
            justifyContent: "center",
            gap: 88,
            padding: "0 90px 52px",
            opacity: mobOp,
          }}
        >
          <div style={{ width: 580, display: "flex", flexDirection: "column", gap: 18 }}>
            <div style={{ fontSize: 17, fontWeight: 700, color: "#9BE357" }}>
              Transparansi Warga &amp; Kepatuhan UU PDP 27/2022
            </div>
            <h2
              style={{
                margin: 0,
                fontSize: 48,
                fontWeight: 800,
                lineHeight: 1.1,
                color: "#FFFFFF",
              }}
            >
              Aduan Bau &amp; Asap TPA Terlacak Tiketnya
            </h2>
            <p style={{ margin: 0, fontSize: 20, lineHeight: 1.5, color: "#CFECE0" }}>
              Warga sekitar TPA Benowo dapat mengirim laporan langsung dari ponsel disertai
              persetujuan eksplisit dan jejak audit privasi sesuai UU PDP.
            </p>
            <div style={{ display: "flex", gap: 12, flexWrap: "wrap", marginTop: 6 }}>
              {["KPI 21 Kelurahan", "Poin Insentif RW & Horeka", "Tiket Aduan Terlacak", "Consent UU PDP"].map((t) => (
                <span
                  key={t}
                  style={{
                    padding: "8px 14px",
                    borderRadius: 10,
                    background: "rgba(155, 227, 87, 0.14)",
                    border: "1px solid rgba(155, 227, 87, 0.45)",
                    color: "#DDF8E8",
                    fontSize: 16,
                    fontWeight: 700,
                  }}
                >
                  {t}
                </span>
              ))}
            </div>
          </div>

          <Phone3DGreen
            videoSrc="clips/m10_mobile_aduan.mp4"
            loop
            width={410}
            enterDelay={0}
            tiltY={-9}
            tiltX={4}
            tiltZ={-2}
            chassisColor="lime"
            studio="dark"
          />
        </div>
      </Sequence>

      <SubtitleOverlay subtitles={scene.subtitles} speaker={scene.speaker} />
    </SceneShell>
  );
};

/* ============================================================================
   S12: DAMPAK TERUKUR, PERAN TIM & PENUTUP
   ============================================================================ */
const Scene12Closing: React.FC<{ includeVoice: boolean }> = ({
  includeVoice,
}) => {
  const scene = TA_SCENES[11];
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();

  const enter = spring({
    frame,
    fps,
    config: { damping: 20, stiffness: 86, mass: 0.9 },
  });

  return (
    <SceneShell chapter={scene.chapter} title={scene.title} studio="dark">
      <SceneAudio scene={scene} includeVoice={includeVoice} />

      <div
        style={{
          width: "100%",
          maxWidth: 1460,
          display: "flex",
          flexDirection: "column",
          alignItems: "center",
          textAlign: "center",
          gap: 22,
          paddingBottom: 68,
          opacity: enter,
          transform: `translateY(${(1 - enter) * 26}px)`,
        }}
      >
        <div style={{ display: "flex", alignItems: "center", gap: 24 }}>
          <div
            style={{
              width: 84,
              height: 84,
              borderRadius: "50%",
              background: "#FFFFFF",
              padding: 10,
              display: "flex",
              alignItems: "center",
              justifyContent: "center",
            }}
          >
            <Img
              src={staticFile("assets/logo.png")}
              style={{ width: "100%", height: "100%", objectFit: "contain" }}
            />
          </div>
          <div style={{ width: 1.5, height: 48, background: "rgba(255,255,255,0.28)" }} />
          <Img
            src={staticFile("assets/logo-its.png")}
            style={{ width: 82, height: 82, objectFit: "contain" }}
          />
        </div>

        <h1 style={{ margin: 0, fontSize: 78, fontWeight: 800, lineHeight: 1.02, color: "#FFFFFF" }}>
          SIGAP <span style={{ color: "#9BE357" }}>Sampah</span>
        </h1>
        <p style={{ margin: 0, fontSize: 30, fontWeight: 600, color: "#DDF8EA" }}>
          Sampah Terpantau, Surabaya Lega.
        </p>

        {/* 4 Impact Dimension Cards */}
        <div
          style={{
            display: "grid",
            gridTemplateColumns: "repeat(4, 1fr)",
            gap: 16,
            width: "100%",
            marginTop: 6,
          }}
        >
          {[
            { v: "≤ 5 Menit", l: "Latensi Dasbor DLH & Ekspor SIPSN" },
            { v: "±624 t/h", l: "Residu Terpantau · Cegah Kebakaran" },
            { v: "21 Kel.", l: "KPI Transparan, Poin & Aduan UU PDP" },
            { v: "9 TPS3R", l: "IoT Hibrida Hemat APBD · Pilot 9 Bln" },
          ].map((m) => (
            <div
              key={m.v}
              style={{
                padding: "18px 18px",
                borderRadius: 16,
                background: "rgba(255,255,255,0.07)",
                border: "1px solid rgba(155,227,87,0.3)",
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

        {/* Team Member Roles Strip (required by brief!) */}
        <div
          style={{
            display: "grid",
            gridTemplateColumns: "repeat(3, 1fr)",
            gap: 16,
            width: "100%",
            marginTop: 4,
          }}
        >
          {[
            { name: "Oryza Qiara Ramadhani", nrp: "5027241084", role: "Analisis Kebijakan & Riset" },
            { name: "Arya Bisma Putra Refman", nrp: "5027241036", role: "Arsitektur Sistem & IoT" },
            { name: "Fika Arka Nuriyah", nrp: "5027241071", role: "Desain Layanan & Data" },
          ].map((t) => (
            <div
              key={t.nrp}
              style={{
                padding: "12px 16px",
                borderRadius: 12,
                background: "rgba(155,227,87,0.1)",
                border: "1px solid rgba(155,227,87,0.28)",
              }}
            >
              <div style={{ fontSize: 18, fontWeight: 700, color: "#FFFFFF" }}>{t.name}</div>
              <div style={{ fontSize: 14.5, fontWeight: 600, color: "#A9EC68", marginTop: 2 }}>
                {t.nrp} · {t.role}
              </div>
            </div>
          ))}
        </div>

        <div style={{ fontSize: 17, color: "#BCE5D4", fontWeight: 600 }}>
          Kelompok 7 · Departemen Teknologi Informasi · FTEIC ITS · Smart City 2026
        </div>
      </div>

      <SubtitleOverlay subtitles={scene.subtitles} speaker={scene.speaker} />
    </SceneShell>
  );
};

const TaProgressBar: React.FC = () => {
  const frame = useCurrentFrame();
  const progress = Math.min(1, Math.max(0, frame / Math.max(1, TA_TOTAL_FRAMES - 1)));
  return (
    <div
      style={{
        position: "absolute",
        left: 0,
        right: 0,
        bottom: 0,
        height: 4,
        background: "rgba(128, 175, 145, 0.2)",
        zIndex: 70,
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

export interface SigapDemoTAProps {
  includeVoice?: boolean;
}

export const SigapDemoTA: React.FC<SigapDemoTAProps> = ({
  includeVoice = true,
}) => {
  return (
    <AbsoluteFill style={{ fontFamily: FONT_OUTFIT, background: "#051D18" }}>
      {/* Soft modern corporate BGM looped seamlessly across entire video */}
      <Audio
        src={staticFile("audio/bgm_modern.mp3")}
        loop
        volume={includeVoice ? 0.13 : 0.18}
      />

      <TransitionSeries>
        <TransitionSeries.Sequence name="s01 Latar Belakang" durationInFrames={TA_SCENES[0].durationInFrames}>
          <Scene01Background includeVoice={includeVoice} />
        </TransitionSeries.Sequence>
        <TransitionSeries.Transition presentation={fade()} timing={TRANS_TIMING} />

        <TransitionSeries.Sequence name="s02 Solusi & Arsitektur" durationInFrames={TA_SCENES[1].durationInFrames}>
          <Scene02Architecture includeVoice={includeVoice} />
        </TransitionSeries.Sequence>
        <TransitionSeries.Transition presentation={fade()} timing={TRANS_TIMING} />

        <TransitionSeries.Sequence name="s03 Beranda & Sankey" durationInFrames={TA_SCENES[2].durationInFrames}>
          <Scene03Landing includeVoice={includeVoice} />
        </TransitionSeries.Sequence>
        <TransitionSeries.Transition presentation={fade()} timing={TRANS_TIMING} />

        <TransitionSeries.Sequence name="s04 Alat Smart Scale 3D" durationInFrames={TA_SCENES[3].durationInFrames}>
          <Scene04SmartScale3D includeVoice={includeVoice} />
        </TransitionSeries.Sequence>
        <TransitionSeries.Transition presentation={fade()} timing={TRANS_TIMING} />

        <TransitionSeries.Sequence name="s05 Login & PWA 3 Klik" durationInFrames={TA_SCENES[4].durationInFrames}>
          <Scene05LoginPwa includeVoice={includeVoice} />
        </TransitionSeries.Sequence>
        <TransitionSeries.Transition presentation={fade()} timing={TRANS_TIMING} />

        <TransitionSeries.Sequence name="s06 Dasbor Eksekutif DLH" durationInFrames={TA_SCENES[5].durationInFrames}>
          <Scene06Dashboard includeVoice={includeVoice} />
        </TransitionSeries.Sequence>
        <TransitionSeries.Transition presentation={fade()} timing={TRANS_TIMING} />

        <TransitionSeries.Sequence name="s07 Peta 31 Kecamatan" durationInFrames={TA_SCENES[6].durationInFrames}>
          <Scene07Map includeVoice={includeVoice} />
        </TransitionSeries.Sequence>
        <TransitionSeries.Transition presentation={fade()} timing={TRANS_TIMING} />

        <TransitionSeries.Sequence name="s08 Rekonsiliasi ±5%" durationInFrames={TA_SCENES[7].durationInFrames}>
          <Scene08Reconcile includeVoice={includeVoice} />
        </TransitionSeries.Sequence>
        <TransitionSeries.Transition presentation={fade()} timing={TRANS_TIMING} />

        <TransitionSeries.Sequence name="s09 Simulasi What-If" durationInFrames={TA_SCENES[8].durationInFrames}>
          <Scene09WhatIf includeVoice={includeVoice} />
        </TransitionSeries.Sequence>
        <TransitionSeries.Transition presentation={fade()} timing={TRANS_TIMING} />

        <TransitionSeries.Sequence name="s10 Pengaturan & SIPSN" durationInFrames={TA_SCENES[9].durationInFrames}>
          <Scene10SettingsSipsn includeVoice={includeVoice} />
        </TransitionSeries.Sequence>
        <TransitionSeries.Transition presentation={fade()} timing={TRANS_TIMING} />

        <TransitionSeries.Sequence name="s11 Portal Layanan & UU PDP" durationInFrames={TA_SCENES[10].durationInFrames}>
          <Scene11CitizenPortal includeVoice={includeVoice} />
        </TransitionSeries.Sequence>
        <TransitionSeries.Transition presentation={fade()} timing={TRANS_TIMING} />

        <TransitionSeries.Sequence name="s12 Dampak & Penutup" durationInFrames={TA_SCENES[11].durationInFrames}>
          <Scene12Closing includeVoice={includeVoice} />
        </TransitionSeries.Sequence>
      </TransitionSeries>

      <TaProgressBar />
    </AbsoluteFill>
  );
};
