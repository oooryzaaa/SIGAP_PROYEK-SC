import React from "react";
import { Composition } from "remotion";
import { SigapDemo } from "./SigapDemo";
import { TOTAL_DURATION_FRAMES, VIDEO_FPS } from "./timings";

export const RemotionRoot: React.FC = () => {
  return (
    <>
      <Composition
        id="SigapDemo"
        component={SigapDemo}
        durationInFrames={TOTAL_DURATION_FRAMES}
        fps={VIDEO_FPS}
        width={1920}
        height={1080}
      />
    </>
  );
};
