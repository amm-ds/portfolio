#!/usr/bin/env bash
# P2 paired baseline-vs-graph driver (2026-12-11): 5 interleaved rounds of the
# 19-task held-out suite against the hosted kimi-for-coding endpoint. Each
# round runs `graph` then `baseline` back-to-back to cancel provider drift.
# Hard budget stop: $2.50 total cap, $0.40 per-run suite cap -> stop before
# cumulative spend reaches $2.10 ($2.50 - $0.40).
#
# Usage (from the project directory):
#   bash reports/baseline_vs_graph_20261211/run_pairs.sh
set -euo pipefail

cd "$(dirname "$0")/../.."                   # projects/09-agentic-workflows
set -a && . ../../.env && set +a             # repo-root .env (never printed)

export LLM_SUITE_COST_LIMIT_USD=0.40
MAX_ROUNDS=5
STOP_BEFORE_USD=2.10

OUT=reports/baseline_vs_graph_20261211
mkdir -p "$OUT"
cumulative="0"

for i in $(seq 1 "$MAX_ROUNDS"); do
  for arm in graph baseline; do
    stop=$(python3 -c "print(1 if float('$cumulative') >= $STOP_BEFORE_USD else 0)")
    if [ "$stop" = "1" ]; then
      echo "STOP: cumulative estimated spend \$$cumulative >= \$$STOP_BEFORE_USD before round $i ($arm) (hard \$2.50 budget)"
      exit 0
    fi
    dir="$OUT/round${i}_${arm}"
    mkdir -p "$dir"
    echo "=== round $i ($arm) — $(date -u +%H:%M:%S) ==="
    uv run python -m agentic_workflows.cli run-all --heldout --arm "$arm" \
      --records-path "$dir/heldout_live_records.json" 2>&1 | tee "$dir/run.log"
    spend=$(grep -oE 'estimated spend \$[0-9.]+' "$dir/run.log" | tail -1 | grep -oE '[0-9.]+')
    cumulative=$(python3 -c "print(round(float('$cumulative') + float('${spend:-0}'), 6))")
    echo "round $i ($arm) estimated spend: \$${spend:-unknown} (cumulative \$$cumulative)"
    echo '{}' > "$dir/metrics.json"
    uv run python -m agentic_workflows.cli evaluate --heldout \
      --records-path "$dir/heldout_live_records.json" \
      --reports-dir "$dir" \
      --run-label "paired round $i of $MAX_ROUNDS ($arm), 2026-12-11" 2>&1 | tee -a "$dir/run.log"
    mv "$dir/metrics.json" "$dir/live_grading_metrics.json"
  done
done
echo "ALL PAIRED ROUNDS DONE — cumulative estimated spend: \$$cumulative"
