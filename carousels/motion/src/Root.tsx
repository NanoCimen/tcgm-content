import { Composition } from "remotion";
import { SubeTusCartas, DURATION } from "./SubeTusCartas";

export const Root: React.FC = () => (
  <Composition id="SubeTusCartas" component={SubeTusCartas} durationInFrames={DURATION} fps={30} width={1080} height={1920} />
);
