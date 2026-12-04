"""Keep reader-facing serving numbers tied to committed measurement artifacts."""

import json
import re
from pathlib import Path

PROJECT = Path(__file__).resolve().parents[1]
REPO = PROJECT.parents[1]


def _load(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def _sci(value: float) -> str:
    return re.sub(r"e([+-])0+(\d+)", r"e\1\2", f"{value:.2e}")


def test_readme_design_and_docs_quote_committed_metrics() -> None:
    metrics = _load(PROJECT / "reports" / "metrics.json")
    docker = _load(PROJECT / "reports" / "docker_run.json")
    slim = _load(PROJECT / "reports" / "docker_slim.json")

    expected = {
        "reproduction MAE": f"{metrics['reproduction']['derived_test_mae']:.4f}",
        "parity max-abs": _sci(metrics["parity"]["max_abs_rentals"]),
        "parity limit": _sci(metrics["parity"]["limit"]),
        "full image MB": f"{docker['total_mb']:,.0f}",
        "slim image MB": f"{slim['total_mb']:,.0f}",
    }
    surfaces = {
        "README": PROJECT / "README.md",
        "DESIGN": PROJECT / "DESIGN.md",
        "docs": REPO / "docs" / "projects" / "13-model-serving.md",
    }
    for name, path in surfaces.items():
        text = path.read_text(encoding="utf-8")
        for label, token in expected.items():
            assert token in text, f"{name} lost the committed {label} quote {token!r}"
