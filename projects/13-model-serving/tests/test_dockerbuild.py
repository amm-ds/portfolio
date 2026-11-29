"""Docker size measurements use one decimal-MB unit (no daemon required)."""

import subprocess

import pytest
from model_serving.dockerbuild import image_footprint


def test_image_footprint_converts_du_kib_to_decimal_mb(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    calls: list[tuple[str, ...]] = []

    def fake_docker(*args: str, **kwargs: object) -> subprocess.CompletedProcess[str]:
        calls.append(args)
        if args[:2] == ("image", "inspect"):
            return subprocess.CompletedProcess(args, 0, stdout="")
        if args[0] == "run":
            return subprocess.CompletedProcess(
                args,
                0,
                stdout="1024\t/app/.venv\n2048\t/app/models\n",
            )
        raise AssertionError(f"unexpected docker call: {args}")

    monkeypatch.setattr("model_serving.dockerbuild._docker", fake_docker)
    monkeypatch.setattr("model_serving.dockerbuild.image_size_mb", lambda _ref: 0.0)

    footprint = image_footprint("unused")

    assert calls[1][-1] == "du -sk /app/.venv /app/models"
    assert footprint["venv_mb"] == pytest.approx(1.048576)
    assert footprint["models_mb"] == pytest.approx(2.097152)
    assert footprint["size_unit"] == "MB"
