import React from "react";
import {
  AbsoluteFill,
  Easing,
  Img,
  continueRender,
  delayRender,
  interpolate,
  staticFile,
  useCurrentFrame,
} from "remotion";

if (typeof document !== "undefined" && typeof FontFace !== "undefined") {
  const handle = delayRender("Loading local Outfit font");
  const face = new FontFace(
    "Outfit",
    `url(${staticFile("fonts/Outfit-var.woff2")}) format("woff2")`,
    { weight: "100 900", style: "normal" }
  );
  face
    .load()
    .then((loaded) => {
      document.fonts.add(loaded);
      continueRender(handle);
    })
    .catch(() => {
      continueRender(handle);
    });
}

export const FONT_OUTFIT = "'Outfit', 'Segoe UI', sans-serif";

export type StudioMode = "dark" | "light";

const UPPERCASE_TOKENS = new Set([
  "TPA",
  "PWA",
  "TPS",
  "DLH",
  "SIPSN",
  "KPI",
  "SIGAP",
  "IoT",
  "3D",
  "UU",
  "PDP",
  "ITS",
]);

function formatChapterLabel(raw: string): string {
  return raw
    .split(" ")
    .map((word) => {
      const upper = word.toUpperCase();
      if (UPPERCASE_TOKENS.has(upper) || /^[0-9]+$/.test(word) || word === "·") {
        return upper === "IOT" ? "IoT" : word;
      }
      if (word.includes("–")) {
        return word
          .split("–")
          .map((part) =>
            part.length > 0
              ? part.charAt(0).toUpperCase() + part.slice(1).toLowerCase()
              : part
          )
          .join("–");
      }
      if (word === "&") {
        return "&";
      }
      return word.charAt(0).toUpperCase() + word.slice(1).toLowerCase();
    })
    .join(" ");
}

interface SceneShellProps {
  chapter: string;
  title: string;
  studio?: StudioMode;
  children: React.ReactNode;
}

export const SceneShell: React.FC<SceneShellProps> = ({
  chapter,
  title,
  studio = "dark",
  children,
}) => {
  const frame = useCurrentFrame();
  const isDark = studio === "dark";

  const titleEnter = interpolate(frame, [0, 14], [0, 1], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
    easing: Easing.bezier(0.22, 1, 0.36, 1),
  });

  const cycloramaBg = isDark
    ? "linear-gradient(155deg, #041713 0%, #051D18 48%, #0B342B 100%)"
    : "linear-gradient(155deg, #F5FAF0 0%, #F1F8EC 48%, #E2F1D9 100%)";

  const spotlightBg = isDark
    ? "radial-gradient(ellipse 66% 58% at 50% 48%, rgba(120, 207, 52, 0.13) 0%, rgba(27, 135, 70, 0.08) 42%, rgba(5, 29, 24, 0) 76%)"
    : "radial-gradient(ellipse 68% 58% at 50% 45%, rgba(255, 255, 255, 0.82) 0%, rgba(186, 232, 144, 0.22) 46%, rgba(226, 241, 217, 0) 76%)";

  return (
    <AbsoluteFill
      style={{
        background: cycloramaBg,
        fontFamily: FONT_OUTFIT,
        overflow: "hidden",
        color: isDark ? "#F4FCF6" : "#08342C",
      }}
    >
      {/* Subtle drifting studio cyclorama spotlight */}
      <div
        style={{
          position: "absolute",
          inset: 0,
          background: spotlightBg,
          pointerEvents: "none",
        }}
      />

      {/* Grounded studio floor vignette & contact ambient shadow */}
      <div
        style={{
          position: "absolute",
          inset: 0,
          background: isDark
            ? "linear-gradient(180deg, rgba(4,22,18,0) 68%, rgba(2,11,8,0.58) 100%)"
            : "linear-gradient(180deg, rgba(241,248,236,0) 74%, rgba(198,223,183,0.42) 100%)",
          pointerEvents: "none",
        }}
      />
      <div
        style={{
          position: "absolute",
          left: "50%",
          bottom: 24,
          width: 1460,
          height: 86,
          marginLeft: -730,
          borderRadius: "50%",
          background: isDark
            ? "radial-gradient(ellipse at center, rgba(0, 0, 0, 0.56) 0%, rgba(0, 0, 0, 0) 72%)"
            : "radial-gradient(ellipse at center, rgba(11, 59, 46, 0.14) 0%, rgba(11, 59, 46, 0) 72%)",
          pointerEvents: "none",
        }}
      />

      {/* Whisper-minimal floating top title strip inside top 74px safe margin */}
      <div
        style={{
          position: "absolute",
          top: 20,
          left: 56,
          right: 56,
          height: 48,
          display: "flex",
          alignItems: "center",
          justifyContent: "space-between",
          zIndex: 20,
        }}
      >
        <div
          style={{
            display: "flex",
            flexDirection: "column",
            justifyContent: "center",
            opacity: titleEnter,
            transform: `translateY(${(1 - titleEnter) * 5}px)`,
          }}
        >
          <span
            style={{
              fontSize: 13,
              fontWeight: 600,
              letterSpacing: "0.015em",
              color: isDark ? "#A9EC68" : "#156B38",
              lineHeight: 1.15,
            }}
          >
            {formatChapterLabel(chapter)}
          </span>
          <span
            style={{
              fontSize: 21,
              fontWeight: 700,
              letterSpacing: "-0.018em",
              lineHeight: 1.15,
              color: isDark ? "#F4FCF6" : "#08342C",
              marginTop: 2,
            }}
          >
            {title}
          </span>
        </div>

        {/* Tiny clean SIGAP brand mark (zero pill clutter) */}
        <div
          style={{
            display: "inline-flex",
            alignItems: "center",
            gap: 9,
            opacity: 0.86,
          }}
        >
          {isDark ? (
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
          ) : (
            <Img
              src={staticFile("assets/logo.png")}
              style={{ width: 22, height: 22, objectFit: "contain" }}
            />
          )}
          <span
            style={{
              fontSize: 14.5,
              fontWeight: 700,
              letterSpacing: "-0.01em",
              color: isDark ? "#E6F8EB" : "#0B3B2E",
            }}
          >
            SIGAP <span style={{ color: isDark ? "#A9EC68" : "#1B8746" }}>Sampah</span>
          </span>
        </div>
      </div>

      {/* Main gallery-clean hero device stage (85-92% canvas dominance) */}
      <div
        style={{
          position: "absolute",
          top: 74,
          left: 40,
          right: 40,
          bottom: 14,
          display: "flex",
          alignItems: "center",
          justifyContent: "center",
          zIndex: 10,
        }}
      >
        {children}
      </div>
    </AbsoluteFill>
  );
};
