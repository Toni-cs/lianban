import type { LianbanState } from "@/lib/mascot";

export interface SceneProps {
  playing: boolean;
  onCue?: (state: LianbanState) => void;
  onEnded?: () => void;
  label: string;
}
