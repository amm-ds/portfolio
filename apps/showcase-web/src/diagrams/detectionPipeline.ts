import type { DiagramSpec } from "./types";

// Facts: projects/03-anomaly-detection/reports/nab_v2/headline.json (results);
// projects/03-anomaly-detection/manifests/nab_v2_split.json (split counts, probation, refit rule).
export const DETECTION_PIPELINE_SPEC = {
  id: "03-detection-pipeline",
  title: "Causal streaming detection and P1–P4 paging over NAB",
  direction: "LR",
  canvasHeight: 420,
  nodes: [
    {
      id: "nab",
      label: "NAB 58 series",
      kind: "source",
      facts: [
        "12 development series (31 windows) and 46 sealed series (40 with 85 windows; 6 anomaly-free).",
        "Split by name in a checksummed manifest before any v2 detector code existed.",
      ],
    },
    {
      id: "synthetic",
      label: "Synthetic stream",
      kind: "source",
      facts: [
        "Seeded CI plumbing probe only — never calibrates real NAB thresholds.",
        "Kept strictly separate from sealed telemetry claims.",
      ],
    },
    {
      id: "scorer",
      label: "Causal streaming scorer",
      kind: "model",
      facts: [
        "Expanding causal refits every 10% after NAB-native probation; fit-window ECDF only.",
        "291 DEV configs filtered by gate-aligned admissibility (R-S3-1) to SubIF champion.",
      ],
    },
    {
      id: "p1",
      label: "P1: 14-day quantile",
      kind: "gate",
      facts: [
        "Trimmed rolling 14-day quantile refreshed hourly; strict > inequality (RC10).",
        "Replaces the static fit-window cutoff that flooded drifted series.",
      ],
    },
    {
      id: "p2p3",
      label: "P2–P3: Persist + floor",
      kind: "tool",
      facts: [
        "2-of-3 persistence plus 99.5% episode severity floor suppress isolated glitches.",
        "Causal paging alone delivers 82% of the sealed range-F1 gain on C0 scores.",
      ],
    },
    {
      id: "p4",
      label: "P4: 12 h cooldown",
      kind: "tool",
      facts: [
        "At most one page per series per 12 hours after an episode qualifies.",
        "Sealed pages: 196 (134 outside) vs 678 (592 outside) for causal v1-port C0.",
      ],
    },
    {
      id: "gates",
      label: "G1–G6 sealed gates",
      kind: "output",
      facts: [
        "Pass: G1, G2 F1 0.465 vs 0.207, G3 FP/wk 1.02 vs 3.80, G6 precision 0.434 vs 0.179.",
        "Fail: G4 recall 0.645 vs 0.807, G5 VUS-PR 0.340 vs 0.324; TSB-AD-U favours C0 (0.3335 vs 0.3748).",
      ],
    },
  ],
  edges: [
    { id: "nab-scorer", source: "nab", target: "scorer", kind: "task", label: "46 sealed" },
    { id: "synthetic-scorer", source: "synthetic", target: "scorer", kind: "task", label: "probe" },
    { id: "scorer-p1", source: "scorer", target: "p1", kind: "result", label: "stream" },
    { id: "p1-p2p3", source: "p1", target: "p2p3", kind: "task", label: "above τ" },
    { id: "p2p3-p4", source: "p2p3", target: "p4", kind: "task", label: "episodes" },
    { id: "p4-gates", source: "p4", target: "gates", kind: "result", label: "pages" },
  ],
} as const satisfies DiagramSpec;
