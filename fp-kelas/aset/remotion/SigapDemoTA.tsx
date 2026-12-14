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

const TILT_Y = -1.2;
const TILT_X = 1.4;

/* ============================================================================
   CLEAN SUBTITLE OVERLAY (No speaker labels, light translucent backdrop)
   ============================================================================ */
const SubtitleOverlay: React.FC<{
  subtitles: readonly SubtitleCue[];
}> = ({ subtitles }) => {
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

  return (
    <div
      style={{
        position: "absolute",
        left: 0,
        right: 0,
        bottom: 24,
        display: "flex",
        justifyContent: "center",
        zIndex: 60,
        pointerEvents: "none",
        opacity: Math.min(fadeIn, fadeOut),
      }}
    >
      <div
        style={{
          maxWidth: 1260,
          padding: "8px 22px",
          borderRadius: 10,
          background: "rgba(4, 16, 13, 0.52)",
          backdropFilter: "blur(4px)",
          textAlign: "center",
        }}
      >
        <span
          style={{
            fontSize: 23,
            fontWeight: 500,
            color: "#FFFFFF",
            lineHeight: 1.38,
            letterSpacing: "-0.005em",
            textShadow: "0 2px 10px rgba(0, 0, 0, 0.72)",
          }}
        >
          {active.text}
        </span>
      </div>
    </div>
  );
};

/* ============================================================================
   MINIMAL BORDERLESS TYPOGRAPHIC ANNOTATION (No heavy cards or boxes)
   ============================================================================ */
interface MinimalNoteItem {
  startFrame: number;
  endFrame: number;
  top?: number;
  left?: number;
  right?: number;
  bottom?: number;
  label: string;
  detail: string;
  accent?: string;
  darkSurface?: boolean;
}

const MinimalNoteLayer: React.FC<{ items: readonly MinimalNoteItem[] }> = ({
  items,
}) => {
  const frame = useCurrentFrame();
  return (
    <>
      {items.map((item, idx) => {
        if (frame < item.startFrame || frame > item.endFrame) return null;
        const enter = interpolate(
          frame,
          [item.startFrame, item.startFrame + 14],
          [0, 1],
          {
            extrapolateLeft: "clamp",
            extrapolateRight: "clamp",
            easing: Easing.bezier(0.22, 1, 0.36, 1),
          }
        );
        const exit = interpolate(
          frame,
          [item.endFrame - 12, item.endFrame],
          [1, 0],
          { extrapolateLeft: "clamp", extrapolateRight: "clamp" }
        );
        const accent = item.accent ?? "#8CE24D";
        const isDark = item.darkSurface ?? true;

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
              transform: `translateY(${(1 - enter) * 10}px)`,
              borderLeft: `3px solid ${accent}`,
              paddingLeft: 14,
              paddingTop: 2,
              paddingBottom: 2,
              maxWidth: 320,
              pointerEvents: "none",
            }}
          >
            <div
              style={{
                fontSize: 12,
                fontWeight: 700,
                letterSpacing: "0.06em",
                textTransform: "uppercase",
                color: isDark ? accent : "#146B38",
              }}
            >
              {item.label}
            </div>
            <div
              style={{
                marginTop: 3,
                fontSize: 16.5,
                fontWeight: 600,
                lineHeight: 1.35,
                color: isDark ? "#F4FCF6" : "#08342C",
                textShadow: isDark ? "0 2px 8px rgba(0,0,0,0.6)" : "none",
              }}
            >
              {item.detail}
            </div>
          </div>
        );
      })}
    </>
  );
};

/* Subtle animated outline highlight for emphasizing UI areas without zooming */
interface HighlightBox {
  startFrame: number;
  endFrame: number;
  top: number;
  left: number;
  width: number;
  height: number;
  accent?: string;
}

const SubtleHighlightLayer: React.FC<{ boxes: readonly HighlightBox[] }> = ({
  boxes,
}) => {
  const frame = useCurrentFrame();
  return (
    <>
      {boxes.map((b, idx) => {
        if (frame < b.startFrame || frame > b.endFrame) return null;
        const enter = interpolate(
          frame,
          [b.startFrame, b.startFrame + 14],
          [0, 1],
          { extrapolateLeft: "clamp", extrapolateRight: "clamp" }
        );
        const exit = interpolate(
          frame,
          [b.endFrame - 12, b.endFrame],
          [1, 0],
          { extrapolateLeft: "clamp", extrapolateRight: "clamp" }
        );
        const pulse = 0.78 + 0.22 * Math.sin((frame - b.startFrame) * 0.14);
        const color = b.accent ?? "#E86A3E";

        return (
          <div
            key={idx}
            style={{
              position: "absolute",
              top: b.top,
              left: b.left,
              width: b.width,
              height: b.height,
              borderRadius: 14,
              border: `2.5px solid ${color}`,
              boxShadow: `0 0 0 6px ${color}24`,
              opacity: Math.min(enter, exit) * pulse,
              zIndex: 42,
              pointerEvents: "none",
            }}
          />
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
   S01: CINEMATIC DOCUMENTARY OPENING & PROBLEM (Full-screen footage, no boxes)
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
      source:
        "Sumber: CNN Indonesia — Kontroversi Wacana Pembukaan TPA Baru di Surabaya (YouTube)",
      start: 0,
      end: third,
      eyebrow: "KONDISI PERSAMPAHAN SURABAYA",
      heroNum: "3,00 Juta",
      heroUnit: "jiwa bertumpu pada satu TPA aktif",
      subLine:
        "TPA Benowo menjadi satu-satunya muara sampah Kota Surabaya hingga kontrak BOT 2032.",
      accent: "#9BE357",
      showBar: false,
    },
    {
      clip: "clips/yt_psel_jokowi.mp4",
      source:
        "Sumber: Sekretariat Presiden — Peresmian PSEL TPA Benowo, 6 Mei 2021 (YouTube)",
      start: third,
      end: third * 2,
      eyebrow: "KESENJANGAN KAPASITAS HARIAN",
      heroNum: "1.624 ton",
      heroUnit: "masuk setiap hari · naik 5,7% dari 2024",
      subLine:
        "Melampaui plafon gasifikasi PSEL sebesar 1.000 ton/hari yang stagnan sejak 2021.",
      accent: "#FF9B78",
      showBar: true,
    },
    {
      clip: "clips/yt_beritasatu.mp4",
      source: "Sumber: BeritaSatu — Wajah Baru TPA Benowo Surabaya (YouTube)",
      start: third * 2,
      end: dur,
      eyebrow: "AKUMULASI RESIDU & RISIKO LANDFILL",
      heroNum: "624 ton",
      heroUnit: "residu menumpuk setiap hari (38,4%)",
      subLine:
        "Pengurangan hulu baru 7,43% vs target Perwali 35,29% · Insiden kebakaran Blok 1B (±900 m², Juli 2026).",
      accent: "#FF7B54",
      showBar: false,
    },
  ];

  const activeIdx = frame < third ? 0 : frame < third * 2 ? 1 : 2;
  const activeSeg = ytSegments[activeIdx];
  const localFrame = frame - activeSeg.start;
  const segDur = Math.max(1, activeSeg.end - activeSeg.start);

  const driftScale = interpolate(localFrame, [0, segDur], [1.0, 1.05], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
  });
  const lineW = interpolate(localFrame, [4, 24], [0, 72], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
    easing: Easing.bezier(0.22, 1, 0.36, 1),
  });
  const numReveal = interpolate(localFrame, [6, 26], [0, 1], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
    easing: Easing.bezier(0.22, 1, 0.36, 1),
  });
  const descReveal = interpolate(localFrame, [22, 42], [0, 1], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
    easing: Easing.bezier(0.22, 1, 0.36, 1),
  });
  const barProgress = interpolate(localFrame, [28, 72], [0, 1], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
    easing: Easing.bezier(0.22, 1, 0.36, 1),
  });

  return (
    <AbsoluteFill style={{ background: "#03120E", fontFamily: FONT_OUTFIT }}>
      <SceneAudio scene={scene} includeVoice={includeVoice} />

      {/* Full-screen TPA Benowo documentary footage */}
      {ytSegments.map((seg, idx) => (
        <Sequence
          key={seg.clip}
          from={seg.start}
          durationInFrames={seg.end - seg.start + 12}
        >
          <AbsoluteFill
            style={{
              transform: `scale(${idx === activeIdx ? driftScale : 1.02})`,
            }}
          >
            <Video
              src={staticFile(seg.clip)}
              muted
              loop
              objectFit="cover"
              style={{
                width: "100%",
                height: "100%",
                filter: "brightness(0.56) contrast(1.06) saturate(0.92)",
              }}
            />
          </AbsoluteFill>
        </Sequence>
      ))}

      {/* Subtle directional gradient vignette so footage remains dominant & text is effortlessly legible */}
      <AbsoluteFill
        style={{
          background:
            "linear-gradient(95deg, rgba(3,17,13,0.84) 0%, rgba(3,17,13,0.46) 48%, rgba(3,17,13,0.16) 100%), linear-gradient(180deg, rgba(3,17,13,0.42) 0%, rgba(3,17,13,0) 26%, rgba(3,17,13,0.72) 100%)",
        }}
      />

      {/* Subtle top-right source attribution — small, borderless, unobtrusive */}
      <div
        style={{
          position: "absolute",
          top: 26,
          right: 44,
          zIndex: 35,
          fontSize: 12.5,
          fontWeight: 500,
          color: "rgba(255, 255, 255, 0.66)",
          textShadow: "0 1px 6px rgba(0, 0, 0, 0.8)",
          letterSpacing: "0.01em",
        }}
      >
        {activeSeg.source}
      </div>

      {/* Minimal top-left brand mark */}
      <div
        style={{
          position: "absolute",
          top: 26,
          left: 64,
          zIndex: 35,
          display: "flex",
          alignItems: "center",
          gap: 10,
          opacity: 0.88,
        }}
      >
        <div
          style={{
            width: 24,
            height: 24,
            borderRadius: "50%",
            background: "rgba(255,255,255,0.92)",
            padding: 2.5,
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
        <span style={{ fontSize: 15, fontWeight: 700, color: "#FFFFFF" }}>
          SIGAP <span style={{ color: "#9BE357" }}>Sampah</span>
        </span>
      </div>

      {/* Editorial Documentary Typography Overlay — NO boxes, NO borders */}
      <div
        style={{
          position: "absolute",
          left: 88,
          right: 120,
          bottom: 132,
          zIndex: 30,
          maxWidth: 1040,
        }}
      >
        <div
          style={{
            width: lineW,
            height: 3.5,
            background: activeSeg.accent,
            marginBottom: 18,
          }}
        />
        <div
          style={{
            fontSize: 15,
            fontWeight: 700,
            letterSpacing: "0.12em",
            color: activeSeg.accent,
            opacity: numReveal,
            textShadow: "0 2px 10px rgba(0,0,0,0.65)",
          }}
        >
          {activeSeg.eyebrow}
        </div>

        <div
          style={{
            marginTop: 8,
            display: "flex",
            alignItems: "baseline",
            gap: 22,
            flexWrap: "wrap",
            opacity: numReveal,
            transform: `translateY(${(1 - numReveal) * 20}px)`,
          }}
        >
          <span
            style={{
              fontSize: 112,
              fontWeight: 800,
              lineHeight: 0.98,
              letterSpacing: "-0.035em",
              color: "#FFFFFF",
              textShadow: "0 8px 28px rgba(0,0,0,0.65)",
            }}
          >
            {activeSeg.heroNum}
          </span>
          <span
            style={{
              fontSize: 32,
              fontWeight: 600,
              color: "#E8F8EE",
              textShadow: "0 4px 16px rgba(0,0,0,0.7)",
            }}
          >
            {activeSeg.heroUnit}
          </span>
        </div>

        <div
          style={{
            marginTop: 18,
            fontSize: 23,
            fontWeight: 400,
            lineHeight: 1.45,
            color: "rgba(235, 248, 240, 0.9)",
            maxWidth: 820,
            opacity: descReveal,
            transform: `translateY(${(1 - descReveal) * 12}px)`,
            textShadow: "0 2px 12px rgba(0,0,0,0.75)",
          }}
        >
          {activeSeg.subLine}
        </div>

        {activeSeg.showBar ? (
          <div style={{ marginTop: 26, maxWidth: 680, opacity: descReveal }}>
            <div
              style={{
                width: "100%",
                height: 8,
                borderRadius: 99,
                background: "rgba(255,255,255,0.18)",
                overflow: "hidden",
                display: "flex",
              }}
            >
              <div
                style={{
                  width: `${61.58 * barProgress}%`,
                  height: "100%",
                  background: "#8CE24D",
                }}
              />
              <div
                style={{
                  width: `${38.42 * barProgress}%`,
                  height: "100%",
                  background: "#FF7B54",
                }}
              />
            </div>
            <div
              style={{
                marginTop: 10,
                display: "flex",
                justifyContent: "space-between",
                fontSize: 15,
                fontWeight: 600,
                textShadow: "0 2px 8px rgba(0,0,0,0.75)",
              }}
            >
              <span style={{ color: "#A9EC68" }}>1.000 t/h kapasitas olah PSEL</span>
              <span style={{ color: "#FF9B78" }}>+624 t/h surplus landfill</span>
            </div>
          </div>
        ) : null}
      </div>

      <SubtitleOverlay subtitles={scene.subtitles} />
    </AbsoluteFill>
  );
};

/* ============================================================================
   S02: ANIMATED SYSTEM STORYTELLING (Sequential SVG Data-Flow, NO 4-box grid)
   ============================================================================ */
const Scene02Architecture: React.FC<{ includeVoice: boolean }> = ({
  includeVoice,
}) => {
  const scene = TA_SCENES[1];
  const frame = useCurrentFrame();
  const dur = scene.durationInFrames;

  // Phase 1 (0..22%): Solution Intro | Phase 2 (22..100%): Animated Data Flow Pipeline
  const introOut = interpolate(frame, [dur * 0.19, dur * 0.23], [1, 0], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
  });
  const introIn = interpolate(frame, [0, 22], [0, 1], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
    easing: Easing.bezier(0.22, 1, 0.36, 1),
  });
  const flowIn = interpolate(frame, [dur * 0.21, dur * 0.26], [0, 1], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
  });

  // Sequential reveal frames for the 4 connected stages
  const f1 = dur * 0.24;
  const f2 = dur * 0.42;
  const f3 = dur * 0.6;
  const f4 = dur * 0.77;

  const r1 = interpolate(frame, [f1, f1 + 22], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
  const l12 = interpolate(frame, [f1 + 18, f2], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
  const r2 = interpolate(frame, [f2, f2 + 22], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
  const l23 = interpolate(frame, [f2 + 18, f3], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
  const r3 = interpolate(frame, [f3, f3 + 22], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
  const l34 = interpolate(frame, [f3 + 18, f4], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
  const r4 = interpolate(frame, [f4, f4 + 22], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
  const alertReveal = interpolate(frame, [dur * 0.85, dur * 0.9], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });

  // Continuous traveling packet along active segments
  const pulsePos = (frame % 75) / 75;

  const nodes = [
    {
      x: 190,
      reveal: r1,
      step: "01",
      title: "Perangkat Lapangan",
      bullets: ["Smart Scale IoT · 9 TPS3R", "Jembatan Timbang TPA", "PWA TPS Kecil (< 30 MB)"],
    },
    {
      x: 610,
      reveal: r2,
      step: "02",
      title: "Jaringan Komunikasi",
      bullets: ["4G LTE · MQTT Ringan", "Ring Buffer Offline", "HTTPS / TLS untuk PWA"],
    },
    {
      x: 1030,
      reveal: r3,
      step: "03",
      title: "Cloud Jakarta",
      bullets: ["Patuh UU PDP 27/2022", "PostgreSQL & TimescaleDB", "Rekonsiliasi ±5% & AES-256"],
    },
    {
      x: 1450,
      reveal: r4,
      step: "04",
      title: "Aplikasi & Peringatan",
      bullets: ["Dasbor DLH (≤ 5 menit)", "Portal Aduan Warga", "Ekspor JSON API SIPSN"],
    },
  ];

  const lineLen = 300;

  return (
    <SceneShell chapter={scene.chapter} title={scene.title} studio="dark">
      <SceneAudio scene={scene} includeVoice={includeVoice} />

      {/* Phase 1: Clean Solution Reveal */}
      {frame < dur * 0.25 ? (
        <div
          style={{
            position: "absolute",
            inset: 0,
            display: "flex",
            flexDirection: "column",
            alignItems: "center",
            justifyContent: "center",
            textAlign: "center",
            paddingBottom: 60,
            opacity: introIn * introOut,
            transform: `translateY(${(1 - introIn) * 24}px)`,
          }}
        >
          <div
            style={{
              width: 86,
              height: 86,
              borderRadius: "50%",
              background: "#FFFFFF",
              padding: 10,
              display: "flex",
              alignItems: "center",
              justifyContent: "center",
              marginBottom: 22,
              boxShadow: "0 16px 40px rgba(0,0,0,0.45)",
            }}
          >
            <Img
              src={staticFile("assets/logo.png")}
              style={{ width: "100%", height: "100%", objectFit: "contain" }}
            />
          </div>
          <div style={{ fontSize: 82, fontWeight: 800, color: "#FFFFFF", letterSpacing: "-0.03em", lineHeight: 1 }}>
            SIGAP <span style={{ color: "#9BE357" }}>Sampah</span>
          </div>
          <div style={{ marginTop: 18, fontSize: 27, fontWeight: 500, color: "#D6F3E3", maxWidth: 900 }}>
            Pemantauan Tonase Harian &amp; Peringatan Dini Kapasitas TPA Benowo
          </div>
          <div
            style={{
              marginTop: 28,
              display: "flex",
              alignItems: "center",
              gap: 18,
              fontSize: 18,
              fontWeight: 600,
              color: "#A9EC68",
            }}
          >
            <span>Paket C · IoT Hibrida</span>
            <span style={{ opacity: 0.4 }}>|</span>
            <span>Skor AHP &amp; WDM 3,76 (#1)</span>
            <span style={{ opacity: 0.4 }}>|</span>
            <span>CR = 0,014 Konsisten</span>
          </div>
        </div>
      ) : null}

      {/* Phase 2: Sequential Animated System Data-Flow */}
      <div
        style={{
          width: "100%",
          maxWidth: 1640,
          display: "flex",
          flexDirection: "column",
          alignItems: "center",
          paddingBottom: 56,
          opacity: flowIn,
        }}
      >
        <div
          style={{
            width: "100%",
            display: "flex",
            justifyContent: "space-between",
            alignItems: "baseline",
            padding: "0 48px",
            marginBottom: 18,
          }}
        >
          <div style={{ fontSize: 17, fontWeight: 600, color: "#A9EC68", letterSpacing: "0.04em" }}>
            ALUR DATA END-TO-END · ARSITEKTUR IOT HIBRIDA (SKOR WDM 3,76)
          </div>
          <div style={{ fontSize: 16, fontWeight: 500, color: "#B8DEC9" }}>
            Latensi Peringatan ≤ 5 Menit · SLA ≥ 99,5%
          </div>
        </div>

        {/* SVG Animated Connecting Pipeline */}
        <svg width="1640" height="420" viewBox="0 0 1640 420" style={{ overflow: "visible" }}>
          {/* Segment 1 -> 2 */}
          <line x1="250" y1="110" x2="550" y2="110" stroke="rgba(155,227,87,0.18)" strokeWidth="3" />
          <line
            x1="250"
            y1="110"
            x2="550"
            y2="110"
            stroke="#9BE357"
            strokeWidth="3.5"
            strokeDasharray={lineLen}
            strokeDashoffset={lineLen * (1 - l12)}
          />
          {l12 > 0.9 ? (
            <circle cx={250 + 300 * pulsePos} cy="110" r="6" fill="#B9F679" />
          ) : null}

          {/* Segment 2 -> 3 */}
          <line x1="670" y1="110" x2="970" y2="110" stroke="rgba(155,227,87,0.18)" strokeWidth="3" />
          <line
            x1="670"
            y1="110"
            x2="970"
            y2="110"
            stroke="#9BE357"
            strokeWidth="3.5"
            strokeDasharray={lineLen}
            strokeDashoffset={lineLen * (1 - l23)}
          />
          {l23 > 0.9 ? (
            <circle cx={670 + 300 * ((pulsePos + 0.33) % 1)} cy="110" r="6" fill="#B9F679" />
          ) : null}

          {/* Segment 3 -> 4 */}
          <line x1="1090" y1="110" x2="1390" y2="110" stroke="rgba(155,227,87,0.18)" strokeWidth="3" />
          <line
            x1="1090"
            y1="110"
            x2="1390"
            y2="110"
            stroke="#9BE357"
            strokeWidth="3.5"
            strokeDasharray={lineLen}
            strokeDashoffset={lineLen * (1 - l34)}
          />
          {l34 > 0.9 ? (
            <circle cx={1090 + 300 * ((pulsePos + 0.66) % 1)} cy="110" r="6" fill="#B9F679" />
          ) : null}

          {/* 4 Nodes & Clean Borderless Typography Below Each Node */}
          {nodes.map((n) => (
            <g
              key={n.step}
              opacity={n.reveal}
              transform={`translate(0, ${(1 - n.reveal) * 16})`}
            >
              <circle
                cx={n.x}
                cy="110"
                r="52"
                fill="rgba(11, 52, 41, 0.92)"
                stroke="#9BE357"
                strokeWidth="2.5"
              />
              <text
                x={n.x}
                y="119"
                textAnchor="middle"
                fill="#9BE357"
                fontSize="28"
                fontWeight="800"
                fontFamily="Outfit, sans-serif"
              >
                {n.step}
              </text>

              <text
                x={n.x}
                y="206"
                textAnchor="middle"
                fill="#FFFFFF"
                fontSize="25"
                fontWeight="700"
                fontFamily="Outfit, sans-serif"
              >
                {n.title}
              </text>

              {n.bullets.map((b, bi) => (
                <text
                  key={b}
                  x={n.x}
                  y={246 + bi * 32}
                  textAnchor="middle"
                  fill="#CFECE0"
                  fontSize="18"
                  fontWeight="500"
                  fontFamily="Outfit, sans-serif"
                >
                  {b}
                </text>
              ))}
            </g>
          ))}
        </svg>

        {/* Minimal inline alert legend (no boxed banners) */}
        <div
          style={{
            marginTop: 18,
            display: "flex",
            gap: 48,
            alignItems: "center",
            opacity: alertReveal,
            fontSize: 18,
            color: "#D8F4E3",
          }}
        >
          <div style={{ display: "flex", alignItems: "center", gap: 10 }}>
            <span style={{ width: 10, height: 10, borderRadius: "50%", background: "#F59E0B" }} />
            <strong style={{ color: "#FCD34D" }}>WASPADA</strong>
            <span>Proyeksi masuk &gt; rata-rata 30 hari (1.624 t/h)</span>
          </div>
          <div style={{ display: "flex", alignItems: "center", gap: 10 }}>
            <span style={{ width: 10, height: 10, borderRadius: "50%", background: "#EF4444" }} />
            <strong style={{ color: "#FCA5A5" }}>KRITIS</strong>
            <span>Proyeksi residu (masuk − 1.000 t) &gt; ambang DLH</span>
          </div>
        </div>
      </div>

      <SubtitleOverlay subtitles={scene.subtitles} />
    </SceneShell>
  );
};

/* ============================================================================
   S03: BERANDA & SANKEY (Stable framing, 1 gentle zoom on Sankey only)
   ============================================================================ */
const Scene03Landing: React.FC<{ includeVoice: boolean }> = ({
  includeVoice,
}) => {
  const scene = TA_SCENES[2];
  const dur = scene.durationInFrames;
  const steps: readonly LaptopTabStep[] = [
    { tab: "Beranda · SIGAP Sampah", siblingTab: "Portal Layanan", urlPath: "/", startFrame: 0 },
    { tab: "Beban TPA Benowo (Sankey)", siblingTab: "Smart Scale 3D", urlPath: "/#masalah", startFrame: Math.round(dur * 0.44) },
  ];
  const zooms: readonly ZoomBeat[] = [
    { startFrame: Math.round(dur * 0.5), holdEnd: Math.round(dur * 0.86), exitFrame: dur - 24, scale: 1.14, originX: 52, originY: 56 },
  ];

  return (
    <SceneShell chapter={scene.chapter} title={scene.title} studio="light">
      <SceneAudio scene={scene} includeVoice={includeVoice} />
      <div style={{ paddingBottom: 42 }}>
        <Laptop3D
          videoSrc="clips/m02_landing_hero_sankey.mp4"
          loop
          steps={steps}
          zoomBeats={zooms}
          width={1440}
          tiltY={TILT_Y}
          tiltX={TILT_X}
          studio="light"
        />
      </div>
      <SubtitleOverlay subtitles={scene.subtitles} />
    </SceneShell>
  );
};

/* ============================================================================
   S04: SMART SCALE 3D (1 purposeful zoom on Exploded View + borderless notes)
   ============================================================================ */
const Scene04SmartScale3D: React.FC<{ includeVoice: boolean }> = ({
  includeVoice,
}) => {
  const scene = TA_SCENES[3];
  const dur = scene.durationInFrames;
  const zooms: readonly ZoomBeat[] = [
    { startFrame: Math.round(dur * 0.36), holdEnd: Math.round(dur * 0.78), exitFrame: dur - 28, scale: 1.18, originX: 44, originY: 48 },
  ];
  const notes: readonly MinimalNoteItem[] = [
    {
      startFrame: Math.round(dur * 0.24),
      endFrame: Math.round(dur * 0.56),
      top: 112,
      left: 52,
      label: "Sensor & Kontrol",
      detail: "4 Load Cell · HX711 24-bit · ESP32 · OLED SSD1306 · 4 Tombol",
      darkSurface: true,
    },
    {
      startFrame: Math.round(dur * 0.58),
      endFrame: dur - 24,
      top: 112,
      right: 52,
      label: "Ketahanan & Keandalan",
      detail: "Casing IP65 · Panel Surya · 4G MQTT · Ring Buffer · Skala Wokwi 1:100",
      darkSurface: true,
    },
  ];

  return (
    <SceneShell chapter={scene.chapter} title={scene.title} studio="dark">
      <SceneAudio scene={scene} includeVoice={includeVoice} />
      <div style={{ paddingBottom: 42 }}>
        <Laptop3D
          videoSrc="clips/ta_alat_3d.mp4"
          loop
          steps={[
            { tab: "Smart Scale 3D Interaktif | SIGAP", siblingTab: "Peta 31 Kecamatan", urlPath: "/dashboard#alat", startFrame: 0 },
          ]}
          zoomBeats={zooms}
          width={1440}
          tiltY={TILT_Y}
          tiltX={TILT_X}
          studio="dark"
        />
      </div>
      <MinimalNoteLayer items={notes} />
      <SubtitleOverlay subtitles={scene.subtitles} />
    </SceneShell>
  );
};

/* ============================================================================
   S05: LOGIN & PWA PETUGAS ≤ 3 KLIK (Stable framing + borderless steps)
   ============================================================================ */
const Scene05LoginPwa: React.FC<{ includeVoice: boolean }> = ({
  includeVoice,
}) => {
  const scene = TA_SCENES[4];
  const frame = useCurrentFrame();
  const dur = scene.durationInFrames;
  const pwaStart = Math.round(dur * 0.22);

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
            paddingBottom: 42,
            opacity: loginOpacity,
          }}
        >
          <Laptop3D
            videoSrc="clips/m05_login.mp4"
            loop
            steps={[
              { tab: "Masuk Portal Petugas | SIGAP", siblingTab: "Beranda", urlPath: "/login", startFrame: 0 },
            ]}
            width={1440}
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
            gap: 96,
            padding: "0 100px 48px",
            opacity: pwaOpacity,
          }}
        >
          <div style={{ width: 560, display: "flex", flexDirection: "column", gap: 22 }}>
            <div style={{ fontSize: 15, fontWeight: 700, letterSpacing: "0.08em", color: "#9BE357" }}>
              PWA PETUGAS LAPANGAN · OFFLINE-FIRST (&lt; 30 MB)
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
              Catat Setoran Maksimal 3 Klik
            </h2>
            <div style={{ display: "flex", flexDirection: "column", gap: 20, marginTop: 8 }}>
              {[
                { n: "01", t: "Pilih titik TPS & kategori (Organik / Anorganik / Residu)" },
                { n: "02", t: "Masukkan berat (180 kg) & ambil foto bukti wajib" },
                { n: "03", t: "Tekan Kirim — validasi otomatis & sinkron saat online" },
              ].map((s, idx) => {
                const on = activeStep === idx + 1;
                const passed = activeStep > idx + 1;
                return (
                  <div
                    key={s.n}
                    style={{
                      display: "flex",
                      alignItems: "flex-start",
                      gap: 16,
                      borderLeft: `3px solid ${
                        on ? "#9BE357" : passed ? "rgba(155,227,87,0.4)" : "rgba(255,255,255,0.15)"
                      }`,
                      paddingLeft: 18,
                      opacity: on ? 1 : passed ? 0.72 : 0.45,
                    }}
                  >
                    <span style={{ fontSize: 16, fontWeight: 800, color: "#9BE357", paddingTop: 2 }}>
                      {s.n}
                    </span>
                    <span style={{ fontSize: 20, fontWeight: on ? 700 : 500, color: "#F4FCF6", lineHeight: 1.38 }}>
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
            tiltY={-8}
            tiltX={3}
            tiltZ={-1.5}
            chassisColor="lime"
            studio="dark"
          />
        </div>
      </Sequence>

      <SubtitleOverlay subtitles={scene.subtitles} />
    </SceneShell>
  );
};

/* ============================================================================
   S06: DASBOR EKSEKUTIF DLH (Stable framing + 1 calm focus on Alert Panel)
   ============================================================================ */
const Scene06Dashboard: React.FC<{ includeVoice: boolean }> = ({
  includeVoice,
}) => {
  const scene = TA_SCENES[5];
  const dur = scene.durationInFrames;
  const zooms: readonly ZoomBeat[] = [
    { startFrame: Math.round(dur * 0.3), holdEnd: Math.round(dur * 0.56), exitFrame: Math.round(dur * 0.64), scale: 1.14, originX: 86, originY: 42 },
  ];

  return (
    <SceneShell chapter={scene.chapter} title={scene.title} studio="light">
      <SceneAudio scene={scene} includeVoice={includeVoice} />
      <div style={{ paddingBottom: 42 }}>
        <Laptop3D
          videoSrc="clips/ta_dash_ringkasan.mp4"
          loop
          steps={[
            { tab: "Ringkasan Eksekutif DLH | SIGAP", siblingTab: "Peta 31 Kecamatan", urlPath: "/dashboard#ringkasan", startFrame: 0 },
          ]}
          zoomBeats={zooms}
          width={1440}
          tiltY={TILT_Y}
          tiltX={TILT_X}
          studio="light"
        />
      </div>
      <SubtitleOverlay subtitles={scene.subtitles} />
    </SceneShell>
  );
};

/* ============================================================================
   S07: PETA 31 KECAMATAN (Stable framing + 1 calm focus on Choropleth Map)
   ============================================================================ */
const Scene07Map: React.FC<{ includeVoice: boolean }> = ({ includeVoice }) => {
  const scene = TA_SCENES[6];
  const dur = scene.durationInFrames;
  const zooms: readonly ZoomBeat[] = [
    { startFrame: 48, holdEnd: Math.round(dur * 0.78), exitFrame: dur - 24, scale: 1.16, originX: 44, originY: 54 },
  ];

  return (
    <SceneShell chapter={scene.chapter} title={scene.title} studio="light">
      <SceneAudio scene={scene} includeVoice={includeVoice} />
      <div style={{ paddingBottom: 42 }}>
        <Laptop3D
          videoSrc="clips/m07_dash_map.mp4"
          loop
          steps={[
            { tab: "Peta 31 Kecamatan & 21 Titik | SIGAP", siblingTab: "Pencocokan", urlPath: "/dashboard#titik", startFrame: 0 },
          ]}
          zoomBeats={zooms}
          width={1440}
          tiltY={TILT_Y}
          tiltX={TILT_X}
          continuous
          studio="light"
        />
      </div>
      <SubtitleOverlay subtitles={scene.subtitles} />
    </SceneShell>
  );
};

/* ============================================================================
   S08: AUDIT REKONSILIASI ±5% (Stable 1.0x framing + subtle outline highlight)
   ============================================================================ */
const Scene08Reconcile: React.FC<{ includeVoice: boolean }> = ({
  includeVoice,
}) => {
  const scene = TA_SCENES[7];
  const dur = scene.durationInFrames;

  return (
    <SceneShell chapter={scene.chapter} title={scene.title} studio="light">
      <SceneAudio scene={scene} includeVoice={includeVoice} />
      <div style={{ paddingBottom: 42 }}>
        <Laptop3D
          videoSrc="clips/ta_dash_cocok.mp4"
          loop
          steps={[
            { tab: "Pencocokan Hulu–Hilir 30 Hari | SIGAP", siblingTab: "Simulasi What-If", urlPath: "/dashboard#cocok", startFrame: 0 },
          ]}
          width={1440}
          tiltY={TILT_Y}
          tiltX={TILT_X}
          continuous
          studio="light"
        />
      </div>
      <SubtleHighlightLayer
        boxes={[
          {
            startFrame: Math.round(dur * 0.34),
            endFrame: Math.round(dur * 0.68),
            top: 295,
            left: 380,
            width: 720,
            height: 290,
            accent: "#E86A3E",
          },
        ]}
      />
      <MinimalNoteLayer
        items={[
          {
            startFrame: Math.round(dur * 0.34),
            endFrame: Math.round(dur * 0.72),
            top: 112,
            right: 52,
            label: "Deteksi Anomali ±5%",
            detail: "29/30 hari cocok · Selisih −12,0% (−185 ton) otomatis ditandai.",
            accent: "#E86A3E",
            darkSurface: false,
          },
        ]}
      />
      <SubtitleOverlay subtitles={scene.subtitles} />
    </SceneShell>
  );
};

/* ============================================================================
   S09: SIMULASI WHAT-IF (1 purposeful zoom during slider/number input only)
   ============================================================================ */
const Scene09WhatIf: React.FC<{ includeVoice: boolean }> = ({
  includeVoice,
}) => {
  const scene = TA_SCENES[8];
  const dur = scene.durationInFrames;
  const zooms: readonly ZoomBeat[] = [
    { startFrame: Math.round(dur * 0.28), holdEnd: Math.round(dur * 0.72), exitFrame: Math.round(dur * 0.8), scale: 1.18, originX: 44, originY: 38 },
  ];

  return (
    <SceneShell chapter={scene.chapter} title={scene.title} studio="light">
      <SceneAudio scene={scene} includeVoice={includeVoice} />
      <div style={{ paddingBottom: 42 }}>
        <Laptop3D
          videoSrc="clips/ta_dash_simulasi.mp4"
          loop
          steps={[
            { tab: "Simulasi Kebijakan What-If | SIGAP", siblingTab: "Pengaturan", urlPath: "/dashboard#simulasi", startFrame: 0 },
          ]}
          zoomBeats={zooms}
          width={1440}
          tiltY={TILT_Y}
          tiltX={TILT_X}
          continuous
          studio="light"
        />
      </div>
      <MinimalNoteLayer
        items={[
          {
            startFrame: Math.round(dur * 0.42),
            endFrame: Math.round(dur * 0.68),
            top: 112,
            right: 52,
            label: "Target Perwali 35,29%",
            detail: "Residu landfill turun drastis menjadi 51 ton/hari.",
            darkSurface: false,
          },
          {
            startFrame: Math.round(dur * 0.7),
            endFrame: dur - 24,
            top: 112,
            right: 52,
            label: "Titik Impas 38,4%",
            detail: "0 ton residu · Seluruh sampah tertangani PSEL 1.000 t/h.",
            accent: "#0284C7",
            darkSurface: false,
          },
        ]}
      />
      <SubtitleOverlay subtitles={scene.subtitles} />
    </SceneShell>
  );
};

/* ============================================================================
   S10: PENGATURAN AMBANG & EKSPOR SIPSN (1 purposeful zoom on JSON Export)
   ============================================================================ */
const Scene10SettingsSipsn: React.FC<{ includeVoice: boolean }> = ({
  includeVoice,
}) => {
  const scene = TA_SCENES[9];
  const dur = scene.durationInFrames;
  const zooms: readonly ZoomBeat[] = [
    { startFrame: Math.round(dur * 0.56), holdEnd: Math.round(dur * 0.86), exitFrame: dur - 22, scale: 1.15, originX: 60, originY: 56 },
  ];

  return (
    <SceneShell chapter={scene.chapter} title={scene.title} studio="light">
      <SceneAudio scene={scene} includeVoice={includeVoice} />
      <div style={{ paddingBottom: 42 }}>
        <Laptop3D
          videoSrc="clips/ta_atur_sipsn.mp4"
          loop
          steps={[
            { tab: "Pengaturan & Ekspor SIPSN | SIGAP", siblingTab: "Portal Layanan", urlPath: "/dashboard#atur", startFrame: 0 },
          ]}
          zoomBeats={zooms}
          width={1440}
          tiltY={TILT_Y}
          tiltX={TILT_X}
          continuous
          studio="light"
        />
      </div>
      <SubtitleOverlay subtitles={scene.subtitles} />
    </SceneShell>
  );
};

/* ============================================================================
   S11: PORTAL LAYANAN PUBLIK & ADUAN MOBILE (Stable framing, borderless copy)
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
            paddingBottom: 42,
            opacity: deskOp,
          }}
        >
          <Laptop3D
            videoSrc="clips/ta_layanan_desktop.mp4"
            loop
            steps={[
              { tab: "Portal Layanan Publik | SIGAP", siblingTab: "Dasbor DLH", urlPath: "/layanan.html", startFrame: 0 },
            ]}
            width={1440}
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
            gap: 96,
            padding: "0 100px 48px",
            opacity: mobOp,
          }}
        >
          <div style={{ width: 560, display: "flex", flexDirection: "column", gap: 20 }}>
            <div style={{ fontSize: 15, fontWeight: 700, letterSpacing: "0.08em", color: "#9BE357" }}>
              TRANSPARANSI WARGA &amp; UU PDP 27/2022
            </div>
            <h2
              style={{
                margin: 0,
                fontSize: 48,
                fontWeight: 800,
                lineHeight: 1.08,
                color: "#FFFFFF",
              }}
            >
              Aduan Bau &amp; Asap TPA Terlacak Tiketnya
            </h2>
            <p style={{ margin: 0, fontSize: 20, lineHeight: 1.55, color: "#CFECE0" }}>
              Warga sekitar TPA Benowo dapat mengirim laporan langsung dari ponsel disertai
              persetujuan eksplisit dan jejak audit privasi sesuai UU PDP.
            </p>
            <div
              style={{
                marginTop: 6,
                borderLeft: "3px solid #9BE357",
                paddingLeft: 16,
                fontSize: 17,
                fontWeight: 600,
                color: "#DDF8E8",
                lineHeight: 1.6,
              }}
            >
              KPI 21 Kelurahan · Poin Insentif RW &amp; Horeka · Tiket Aduan Terlacak
            </div>
          </div>

          <Phone3DGreen
            videoSrc="clips/m10_mobile_aduan.mp4"
            loop
            width={410}
            enterDelay={0}
            tiltY={-8}
            tiltX={3}
            tiltZ={-1.5}
            chassisColor="lime"
            studio="dark"
          />
        </div>
      </Sequence>

      <SubtitleOverlay subtitles={scene.subtitles} />
    </SceneShell>
  );
};

/* ============================================================================
   S12: MODERN TYPOGRAPHIC CLOSING & UPDATED TEAM CREDITS (No tables/boxes)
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
    config: { damping: 22, stiffness: 80, mass: 0.9 },
  });
  const creditsEnter = interpolate(frame, [28, 54], [0, 1], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
    easing: Easing.bezier(0.22, 1, 0.36, 1),
  });

  const impacts = [
    { v: "≤ 5 Menit", l: "Latensi Dasbor DLH & SIPSN" },
    { v: "±624 t/h", l: "Residu Terpantau Harian" },
    { v: "21 Kel.", l: "KPI Transparan & Aduan UU PDP" },
    { v: "9 TPS3R", l: "IoT Hibrida · Pilot 9 Bulan" },
  ];

  const team = [
    { name: "Erlinda Annisa Zahra", nrp: "50272411048" },
    { name: "Oryza Qiara Ramadhani", nrp: "5027241084" },
    { name: "Fika Arka Nuriyah", nrp: "5027241071" },
  ];

  return (
    <SceneShell chapter={scene.chapter} title={scene.title} studio="dark">
      <SceneAudio scene={scene} includeVoice={includeVoice} />

      <div
        style={{
          width: "100%",
          maxWidth: 1440,
          display: "flex",
          flexDirection: "column",
          alignItems: "center",
          textAlign: "center",
          paddingBottom: 68,
          opacity: enter,
          transform: `translateY(${(1 - enter) * 22}px)`,
        }}
      >
        {/* Brand Marks */}
        <div style={{ display: "flex", alignItems: "center", gap: 22, marginBottom: 18 }}>
          <div
            style={{
              width: 78,
              height: 78,
              borderRadius: "50%",
              background: "#FFFFFF",
              padding: 9,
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
          <div style={{ width: 1.5, height: 44, background: "rgba(255,255,255,0.24)" }} />
          <Img
            src={staticFile("assets/logo-its.png")}
            style={{ width: 76, height: 76, objectFit: "contain" }}
          />
        </div>

        <h1 style={{ margin: 0, fontSize: 78, fontWeight: 800, lineHeight: 1.02, letterSpacing: "-0.03em", color: "#FFFFFF" }}>
          SIGAP <span style={{ color: "#9BE357" }}>Sampah</span>
        </h1>
        <p style={{ margin: "10px 0 0", fontSize: 28, fontWeight: 500, color: "#D6F3E3" }}>
          Sampah Terpantau, Surabaya Lega.
        </p>

        {/* Clean Borderless Impact Metrics separated by thin vertical hairlines */}
        <div
          style={{
            display: "grid",
            gridTemplateColumns: "repeat(4, 1fr)",
            width: "100%",
            marginTop: 42,
            paddingTop: 28,
            paddingBottom: 28,
            borderTop: "1px solid rgba(255,255,255,0.14)",
            borderBottom: "1px solid rgba(255,255,255,0.14)",
          }}
        >
          {impacts.map((m, idx) => (
            <div
              key={m.v}
              style={{
                padding: "0 20px",
                borderLeft: idx > 0 ? "1px solid rgba(255,255,255,0.12)" : "none",
                display: "flex",
                flexDirection: "column",
                gap: 6,
              }}
            >
              <strong style={{ fontSize: 34, fontWeight: 800, color: "#9BE357", letterSpacing: "-0.02em" }}>
                {m.v}
              </strong>
              <span style={{ fontSize: 16, fontWeight: 500, color: "#D9F4E5" }}>{m.l}</span>
            </div>
          ))}
        </div>

        {/* Modern Editorial Team Credits — NO PowerPoint table, NO boxes */}
        <div
          style={{
            marginTop: 40,
            width: "100%",
            opacity: creditsEnter,
            transform: `translateY(${(1 - creditsEnter) * 14}px)`,
          }}
        >
          <div
            style={{
              fontSize: 12.5,
              fontWeight: 700,
              letterSpacing: "0.14em",
              textTransform: "uppercase",
              color: "#A9EC68",
              marginBottom: 18,
            }}
          >
            TIM PENGEMBANG · DEPARTEMEN TEKNOLOGI INFORMASI · FTEIC ITS
          </div>

          <div
            style={{
              display: "grid",
              gridTemplateColumns: "repeat(3, 1fr)",
              gap: 32,
              maxWidth: 1140,
              margin: "0 auto",
            }}
          >
            {team.map((member) => (
              <div
                key={member.nrp}
                style={{
                  display: "flex",
                  flexDirection: "column",
                  alignItems: "center",
                  gap: 4,
                }}
              >
                <div style={{ fontSize: 22, fontWeight: 700, color: "#FFFFFF", letterSpacing: "-0.01em" }}>
                  {member.name}
                </div>
                <div
                  style={{
                    fontSize: 15.5,
                    fontWeight: 500,
                    color: "rgba(214, 243, 227, 0.78)",
                    fontVariantNumeric: "tabular-nums",
                    letterSpacing: "0.04em",
                  }}
                >
                  {member.nrp}
                </div>
              </div>
            ))}
          </div>
        </div>
      </div>

      <SubtitleOverlay subtitles={scene.subtitles} />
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
        height: 3,
        background: "rgba(128, 175, 145, 0.16)",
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
      <Audio
        src={staticFile("audio/bgm_modern.mp3")}
        loop
        volume={includeVoice ? 0.12 : 0.16}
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
