"""Post-run parity over the committed real-track benchmark results."""

import json
from pathlib import Path

from data_engineering.data import rows_equal


def test_committed_real_track_has_cross_engine_parity() -> None:
    metrics_path = Path(__file__).resolve().parents[1] / "reports" / "metrics.json"
    metrics = json.loads(metrics_path.read_text())

    checked = 0
    failures: list[str] = []
    for task_name, task in metrics["tasks"].items():
        engines = task["engines"]
        pandas_result = engines["pandas"]["result"]
        for engine, block in engines.items():
            checked += 1
            if not rows_equal(pandas_result, block["result"]):
                failures.append(f"{task_name}/{engine}")

    assert checked == 39
    assert failures == []
