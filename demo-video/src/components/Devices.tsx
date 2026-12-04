import React from "react";
import { Video } from "@remotion/media";
import {
  Easing,
  Freeze,
  Img,
  interpolate,
  spring,
  staticFile,
  useCurrentFrame,
  useVideoConfig,
} from "remotion";
import type { StudioMode } from "./SceneChrome";

export interface ZoomBeat {
  startFrame: number;
  holdEnd: number;
  exitFrame: number;
  scale: number;
  originX: number;
  originY: number;
}

export interface LaptopTabStep {
  tab: string;
  siblingTab: string;
  urlPath: string;
  startFrame: number;
}

interface ZoomTransform {
  scale: number;
  originX: number;
  originY: number;
}

const ZOOM_EASE = Easing.bezier(0.22, 1, 0.36, 1);

function computeZoomTransform(
  frame: number,
  zoomBeats?: readonly ZoomBeat[]
): ZoomTransform {
  if (!zoomBeats || zoomBeats.length === 0) {
    return { scale: 1, originX: 50, originY: 50 };
  }

  for (const beat of zoomBeats) {
    if (frame < beat.startFrame || frame > beat.exitFrame) {
      continue;
    }
    const start = beat.startFrame;
    const holdEnd = Math.max(start + 2, beat.holdEnd);
    const exit = Math.max(holdEnd + 1, beat.exitFrame);
    const rampIn = Math.max(1, Math.min(26, Math.round((holdEnd - start) * 0.32)));
    const enterEnd = Math.min(holdEnd - 1, start + rampIn);

    const scale =
      frame <= enterEnd
        ? interpolate(frame, [start, enterEnd], [1, beat.scale], {
            extrapolateLeft: "clamp",
            extrapolateRight: "clamp",
            easing: ZOOM_EASE,
          })
        : frame <= holdEnd
        ? beat.scale
        : interpolate(frame, [holdEnd, exit], [beat.scale, 1], {
            extrapolateLeft: "clamp",
            extrapolateRight: "clamp",
            easing: ZOOM_EASE,
          });

    return {
      scale,
      originX: beat.originX,
      originY: beat.originY,
    };
  }

  return { scale: 1, originX: 50, originY: 50 };
}

function computeHoldFrame(
  clipDurationSec: number | undefined,
  fps: number,
  playbackRate: number
): number | null {
  if (!clipDurationSec || clipDurationSec <= 0) {
    return null;
  }
  const safeDuration = Math.max(0.05, clipDurationSec - 0.08);
  return Math.max(0, Math.floor((safeDuration * fps) / Math.max(0.05, playbackRate)));
}

interface Laptop3DProps {
  videoSrc: string;
  playbackRate?: number;
  clipDurationSec?: number;
  loop?: boolean;
  steps?: readonly LaptopTabStep[];
  zoomBeats?: readonly ZoomBeat[];
  width?: number;
  enterDelay?: number;
  tiltY?: number;
  tiltX?: number;
  floatPhase?: number;
  continuous?: boolean;
  studio?: StudioMode;
}

const DEFAULT_STEPS: readonly LaptopTabStep[] = [
  {
    tab: "SIGAP Sampah",
    siblingTab: "Portal Layanan",
    urlPath: "/",
    startFrame: 0,
  },
];

export const Laptop3D: React.FC<Laptop3DProps> = ({
  videoSrc,
  playbackRate = 1,
  clipDurationSec,
  loop = false,
  steps = DEFAULT_STEPS,
  zoomBeats,
  width = 1480,
  enterDelay = 0,
  tiltY = -3,
  tiltX = 2.4,
  continuous = false,
  studio = "light",
}) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const isDark = studio === "dark";

  const enter = continuous
    ? 1
    : spring({
        frame: Math.max(0, frame - enterDelay),
        fps,
        config: { damping: 24, stiffness: 86, mass: 0.92 },
      });

  const floatY = 0;
  const subtleYaw = continuous
    ? tiltY
    : tiltY + interpolate(enter, [0, 1], [tiltY < 0 ? -3.5 : 3.5, 0]);
  const entryTiltX = continuous ? tiltX : tiltX + interpolate(enter, [0, 1], [3.5, 0]);

  // Exact 16:10 viewport proportion matching 1280x800 Playwright captures
  const viewportWidth = width * 0.92 - 26;
  const screenH = Math.round(viewportWidth * 0.625);

  const zoom = computeZoomTransform(frame, zoomBeats);
  const chassisZoom = 1 + (zoom.scale - 1) * 0.1;
  const holdAtFrame = loop ? null : computeHoldFrame(clipDurationSec, fps, playbackRate);

  let activeStep = steps[0] ?? DEFAULT_STEPS[0];
  for (const step of steps) {
    if (frame >= step.startFrame) {
      activeStep = step;
    }
  }

  const videoNode = (
    <Video
      src={staticFile(videoSrc)}
      playbackRate={playbackRate}
      loop={loop}
      muted
      objectFit="cover"
      style={{
        width: "100%",
        height: "100%",
        display: "block",
      }}
    />
  );

  return (
    <div
      style={{
        width,
        perspective: 2200,
        display: "flex",
        flexDirection: "column",
        alignItems: "center",
        opacity: interpolate(enter, [0, 0.32], [0, 1], { extrapolateRight: "clamp" }),
        transform: `translateY(${
          interpolate(enter, [0, 1], [42, 0]) + floatY
        }px) scale(${interpolate(enter, [0, 1], [0.955, 1]) * chassisZoom})`,
      }}
    >
      <div
        style={{
          width: "100%",
          transformStyle: "preserve-3d",
          transform: `rotateX(${entryTiltX}deg) rotateY(${subtleYaw}deg)`,
          display: "flex",
          flexDirection: "column",
          alignItems: "center",
        }}
      >
        {/* Laptop Aluminum Lid */}
        <div
          style={{
            width: "92%",
            position: "relative",
            background: "linear-gradient(155deg, #1d322b 0%, #091512 60%, #162822 100%)",
            borderRadius: "20px 20px 6px 6px",
            padding: "13px 13px 10px",
            boxShadow: isDark
              ? "0 44px 90px -22px rgba(0, 0, 0, 0.72), 0 18px 34px -14px rgba(0, 0, 0, 0.55), inset 0 0 0 1.5px rgba(255,255,255,0.18), inset 0 0 0 3.5px rgba(0,0,0,0.45)"
              : "0 36px 74px -22px rgba(7, 36, 26, 0.38), 0 12px 26px -10px rgba(7, 36, 26, 0.22), inset 0 0 0 1.5px rgba(255,255,255,0.16), inset 0 0 0 3.5px rgba(0,0,0,0.42)",
          }}
        >
          {/* Webcam dot */}
          <div
            style={{
              position: "absolute",
              top: 5,
              left: "50%",
              width: 5,
              height: 5,
              marginLeft: -2.5,
              borderRadius: "50%",
              background: "#2d4c41",
              boxShadow: "0 0 0 1.5px rgba(255,255,255,0.12)",
            }}
          />

          {/* Browser Chrome inside Laptop */}
          <div
            style={{
              borderRadius: 10,
              overflow: "hidden",
              background: "#F5FAF6",
              border: "1px solid #08120F",
            }}
          >
            {/* Dark-emerald Tab strip */}
            <div
              style={{
                background: "linear-gradient(180deg, #124839 0%, #0d3a2e 100%)",
                padding: "6px 12px 0",
                display: "flex",
                alignItems: "flex-end",
                gap: 10,
              }}
            >
              <div style={{ display: "flex", gap: 6, paddingBottom: 7 }}>
                <span style={{ width: 8.5, height: 8.5, borderRadius: "50%", background: "#FF6058" }} />
                <span style={{ width: 8.5, height: 8.5, borderRadius: "50%", background: "#FFBD2E" }} />
                <span style={{ width: 8.5, height: 8.5, borderRadius: "50%", background: "#28CA42" }} />
              </div>
              <div style={{ display: "flex", gap: 5, flex: 1 }}>
                <div
                  style={{
                    background: "#F5FAF6",
                    color: "#0B3B2E",
                    padding: "4px 13px",
                    borderRadius: "8px 8px 0 0",
                    fontSize: 11.5,
                    fontWeight: 700,
                    display: "flex",
                    alignItems: "center",
                    gap: 6,
                  }}
                >
                  <Img src={staticFile("assets/logo.png")} style={{ width: 13, height: 13 }} />
                  <span>{activeStep.tab}</span>
                </div>
                <div
                  style={{
                    background: "rgba(255,255,255,0.1)",
                    color: "rgba(232,248,236,0.74)",
                    padding: "4px 11px",
                    borderRadius: "8px 8px 0 0",
                    fontSize: 11,
                    fontWeight: 500,
                  }}
                >
                  {activeStep.siblingTab}
                </div>
              </div>
            </div>

            {/* URL bar */}
            <div
              style={{
                background: "#F5FAF6",
                borderBottom: "1px solid #D9E8DD",
                padding: "4px 12px",
                display: "flex",
                alignItems: "center",
                gap: 8,
              }}
            >
              <span style={{ color: "#5E7B6A", fontSize: 11, fontWeight: 700 }}>
                ← &nbsp;→ &nbsp;↻
              </span>
              <div
                style={{
                  flex: 1,
                  background: "#FFFFFF",
                  border: "1px solid #D2E3D7",
                  borderRadius: 99,
                  padding: "2.5px 11px",
                  fontSize: 11,
                  color: "#3A5747",
                  fontWeight: 500,
                }}
              >
                <strong style={{ color: "#0B3B2E" }}>sigap.surabaya.go.id</strong>
                {activeStep.urlPath}
              </div>
            </div>

            {/* Live Recorded Interactive Viewport with Screen Studio Zoom & Clean EOF Hold */}
            <div
              style={{
                position: "relative",
                width: "100%",
                height: screenH,
                background: "#F5FAF6",
                overflow: "hidden",
              }}
            >
              <div
                style={{
                  width: "100%",
                  height: "100%",
                  transformOrigin: `${zoom.originX}% ${zoom.originY}%`,
                  transform: `scale(${zoom.scale})`,
                }}
              >
                {holdAtFrame !== null ? (
                  <Freeze frame={holdAtFrame} active={frame >= holdAtFrame}>
                    {videoNode}
                  </Freeze>
                ) : (
                  videoNode
                )}
              </div>

              {/* Subtle glossy screen reflection */}
              <div
                style={{
                  position: "absolute",
                  inset: 0,
                  background:
                    "linear-gradient(125deg, rgba(255,255,255,0.08) 0%, rgba(255,255,255,0) 34%, rgba(255,255,255,0) 100%)",
                  pointerEvents: "none",
                }}
              />
            </div>
          </div>
        </div>

        {/* Brushed Aluminum Laptop Deck Base */}
        <div
          style={{
            width: "100%",
            height: 19,
            borderRadius: "4px 4px 14px 14px",
            background:
              "linear-gradient(180deg, #EEF4F0 0%, #C7D6CE 52%, #94AB9F 100%)",
            position: "relative",
            boxShadow: isDark
              ? "0 28px 48px -12px rgba(0, 0, 0, 0.7), inset 0 2px 0 rgba(255,255,255,0.92)"
              : "0 24px 38px -14px rgba(10, 44, 30, 0.34), inset 0 2px 0 rgba(255,255,255,0.92)",
          }}
        >
          {/* Thumb notch */}
          <div
            style={{
              position: "absolute",
              top: 0,
              left: "50%",
              width: 114,
              height: 6,
              marginLeft: -57,
              borderRadius: "0 0 8px 8px",
              background: "linear-gradient(180deg, #8DA397 0%, #B4C6BC 100%)",
            }}
          />
        </div>
      </div>
    </div>
  );
};

interface Phone3DGreenProps {
  videoSrc: string;
  playbackRate?: number;
  clipDurationSec?: number;
  loop?: boolean;
  zoomBeats?: readonly ZoomBeat[];
  width?: number;
  enterDelay?: number;
  tiltY?: number;
  tiltX?: number;
  tiltZ?: number;
  floatPhase?: number;
  chassisColor?: "lime" | "emerald";
  studio?: StudioMode;
}

export const Phone3DGreen: React.FC<Phone3DGreenProps> = ({
  videoSrc,
  playbackRate = 1,
  clipDurationSec,
  loop = false,
  zoomBeats,
  width = 395,
  enterDelay = 0,
  tiltY = -13,
  tiltX = 6,
  tiltZ = -3,
  floatPhase = 0,
  chassisColor = "lime",
  studio = "light",
}) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const isDark = studio === "dark";

  const enter = spring({
    frame: Math.max(0, frame - enterDelay),
    fps,
    config: { damping: 18, stiffness: 84, mass: 0.9 },
  });

  const floatY = Math.sin((frame + floatPhase) * 0.045) * 5;
  const dynYaw =
    tiltY +
    Math.sin((frame + floatPhase) * 0.022) * 1.8 +
    interpolate(enter, [0, 1], [tiltY < 0 ? -6 : 6, 0]);

  // Match 390x844 mobile viewport proportion cleanly inside bezel (24px top, 13px sides/bottom)
  const height = Math.round((width - 26) * (844 / 390)) + 37;
  const edgeDir = tiltY < 0 ? 1 : -1;

  const isLime = chassisColor === "lime";
  const bodyGrad = isLime
    ? "linear-gradient(145deg, #7be038 0%, #57be22 52%, #369416 100%)"
    : "linear-gradient(145deg, #47cc8b 0%, #249b63 52%, #146c46 100%)";
  const sideEdge = isLime ? "#2b7a12" : "#0e5235";
  const rimMid = isLime ? "#43a51b" : "#1a8052";

  const zoom = computeZoomTransform(frame, zoomBeats);
  const chassisZoom = 1 + (zoom.scale - 1) * 0.08;
  const holdAtFrame = loop ? null : computeHoldFrame(clipDurationSec, fps, playbackRate);

  const islandWidth = Math.round(width * 0.22);
  const islandHeight = 10;
  const islandTop = 7;
  const cornerOuter = Math.round(width * 0.13);
  const cornerInner = Math.max(22, cornerOuter - 11);

  const videoNode = (
    <Video
      src={staticFile(videoSrc)}
      playbackRate={playbackRate}
      loop={loop}
      muted
      objectFit="cover"
      style={{
        width: "100%",
        height: "100%",
        display: "block",
      }}
    />
  );

  return (
    <div
      style={{
        display: "flex",
        flexDirection: "column",
        alignItems: "center",
        perspective: 1600,
        opacity: interpolate(enter, [0, 0.35], [0, 1], { extrapolateRight: "clamp" }),
        transform: `translateY(${
          interpolate(enter, [0, 1], [58, 0]) + floatY
        }px) scale(${interpolate(enter, [0, 1], [0.92, 1]) * chassisZoom})`,
      }}
    >
      <div
        style={{
          position: "relative",
          width,
          height,
          borderRadius: cornerOuter,
          padding: "24px 13px 13px",
          background: bodyGrad,
          transform: `rotateX(${tiltX}deg) rotateY(${dynYaw}deg) rotateZ(${tiltZ}deg)`,
          boxShadow: [
            `${edgeDir * 2}px 2px 0 ${rimMid}`,
            `${edgeDir * 5}px 4px 0 ${rimMid}`,
            `${edgeDir * 8}px 7px 0 ${sideEdge}`,
            `${edgeDir * 11}px 10px 0 ${sideEdge}`,
            isDark
              ? `${edgeDir * 22}px 36px 56px -12px rgba(0, 0, 0, 0.68)`
              : `${edgeDir * 20}px 32px 48px -12px rgba(14, 62, 24, 0.42)`,
            `inset 0 2px 3px rgba(255,255,255,0.65)`,
            `inset 0 -3px 6px rgba(12, 60, 16, 0.35)`,
          ].join(", "),
        }}
      >
        {/* Sculpted green speaker pill cleanly in top bezel — never obscures viewport */}
        <div
          style={{
            position: "absolute",
            top: islandTop,
            left: "50%",
            width: islandWidth,
            height: islandHeight,
            marginLeft: -Math.round(islandWidth / 2),
            borderRadius: 99,
            background: sideEdge,
            zIndex: 8,
            display: "flex",
            alignItems: "center",
            justifyContent: "center",
            gap: 7,
            boxShadow: "inset 0 1px 2px rgba(0,0,0,0.4)",
          }}
        >
          <span
            style={{
              width: Math.round(islandWidth * 0.38),
              height: 3.5,
              borderRadius: 99,
              background: "rgba(10,36,20,0.75)",
            }}
          />
          <span style={{ width: 5, height: 5, borderRadius: "50%", background: "#0b271c" }} />
        </div>

        {/* Crisp glass screen playing live mobile Playwright clip */}
        <div
          style={{
            position: "relative",
            width: "100%",
            height: "100%",
            borderRadius: cornerInner,
            overflow: "hidden",
            background: "#F5FAF6",
            boxShadow: "inset 0 0 0 1.5px rgba(10, 48, 24, 0.14)",
          }}
        >
          <div
            style={{
              width: "100%",
              height: "100%",
              transformOrigin: `${zoom.originX}% ${zoom.originY}%`,
              transform: `scale(${zoom.scale})`,
            }}
          >
            {holdAtFrame !== null ? (
              <Freeze frame={holdAtFrame} active={frame >= holdAtFrame}>
                {videoNode}
              </Freeze>
            ) : (
              videoNode
            )}
          </div>

          {/* Diagonal subtle glass glare */}
          <div
            style={{
              position: "absolute",
              inset: 0,
              background:
                "linear-gradient(120deg, rgba(255,255,255,0.14) 0%, rgba(255,255,255,0.02) 30%, transparent 54%)",
              pointerEvents: "none",
            }}
          />
        </div>
      </div>
    </div>
  );
};
