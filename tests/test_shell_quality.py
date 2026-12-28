# ABOUTME: Checks that the shell quality workflow only installs the shfmt build it was pinned to
# ABOUTME: Downloads and sudo are replaced by stubs, so nothing reaches the network or the system

import hashlib
import os
import subprocess
from pathlib import Path

import pytest
import yaml

ROOT = Path(__file__).resolve().parent.parent
WORKFLOW = ROOT / ".github/workflows/shell-quality-reusable.yml"
BINARY = b"#!/bin/sh\necho v0.0.0\n"


def install_step() -> dict:
    steps = yaml.safe_load(WORKFLOW.read_text())["jobs"]["shfmt"]["steps"]
    return next(step for step in steps if step.get("name") == "Install shfmt")


@pytest.mark.parametrize("intact", [True, False], ids=["intact", "altered"])
def test_only_the_pinned_download_is_installed(intact: bool, tmp_path: Path) -> None:
    step = install_step()
    stubs = tmp_path / "bin"
    stubs.mkdir()
    (tmp_path / "download").write_bytes(BINARY if intact else BINARY + b"# altered\n")
    for command, body in {
        "wget": 'echo "$*" > wget_call; cp download shfmt',
        "sudo": 'echo "$*" > sudo_call',
    }.items():
        (stubs / command).write_text(f"#!/bin/sh\n{body}\n")
        (stubs / command).chmod(0o755)
    env = {**os.environ, **step["env"], "PATH": f"{stubs}:{os.environ['PATH']}"}
    env["SHFMT_SHA256"] = hashlib.sha256(BINARY).hexdigest()
    result = subprocess.run(
        ["bash", "-e", "-c", step["run"]],
        cwd=tmp_path,
        env=env,
        capture_output=True,
        text=True,
        check=False,
    )
    version = step["env"]["SHFMT_VERSION"]
    assert (
        f"/v{version}/shfmt_v{version}_linux_amd64"
        in (tmp_path / "wget_call").read_text()
    )
    assert (result.returncode == 0) is intact, result.stdout + result.stderr
    assert (tmp_path / "sudo_call").exists() is intact
