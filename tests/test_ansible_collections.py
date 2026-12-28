# ABOUTME: Checks when the Ansible workflow installs collections from requirements.yml
# ABOUTME: uvx is replaced by a stub, so nothing is downloaded

import os
import subprocess
from pathlib import Path

import pytest
import yaml

ROOT = Path(__file__).resolve().parent.parent
WORKFLOW = ROOT / ".github/workflows/ansible-lint-reusable.yml"
STEP = "Install Ansible collections"
CHECKS = {"ansible-lint": "Run ansible-lint", "ansible-syntax": "Ansible Syntax Check"}


def steps(job: str) -> list[dict]:
    return yaml.safe_load(WORKFLOW.read_text())["jobs"][job]["steps"]


def run_step(job: str, cwd: Path, exit_code: int = 0) -> tuple[int, str]:
    step = next(step for step in steps(job) if step.get("name") == STEP)
    stubs = cwd / "bin"
    stubs.mkdir()
    (stubs / "uvx").write_text(f'#!/bin/sh\necho "$*" > uvx_call\nexit {exit_code}\n')
    (stubs / "uvx").chmod(0o755)
    result = subprocess.run(
        ["bash", "-e", "-c", step["run"]],
        cwd=cwd,
        env={**os.environ, "PATH": f"{stubs}:{os.environ['PATH']}"},
        capture_output=True,
        text=True,
        check=False,
    )
    call = cwd / "uvx_call"
    return result.returncode, call.read_text() if call.exists() else ""


@pytest.mark.parametrize("job", CHECKS)
def test_collections_are_installed_before_the_check(job: str) -> None:
    names = [step.get("name") for step in steps(job)]
    assert names.index(STEP) < names.index(CHECKS[job])
    step = steps(job)[names.index(STEP)]
    assert step["working-directory"] == "${{ inputs.working-directory }}"


@pytest.mark.parametrize("job", CHECKS)
def test_listed_collections_are_installed(job: str, tmp_path: Path) -> None:
    (tmp_path / "requirements.yml").write_text("collections: [ansible.posix]\n")
    code, call = run_step(job, tmp_path)
    assert code == 0
    assert call.split() == [
        *("--from", "ansible-core", "ansible-galaxy"),
        *("collection", "install", "-r", "requirements.yml"),
    ]


@pytest.mark.parametrize("job", CHECKS)
def test_nothing_is_installed_without_the_file(job: str, tmp_path: Path) -> None:
    assert run_step(job, tmp_path) == (0, "")


@pytest.mark.parametrize("job", CHECKS)
def test_failed_installation_stops_the_job(job: str, tmp_path: Path) -> None:
    (tmp_path / "requirements.yml").write_text("collections: [ansible.posix]\n")
    code, _ = run_step(job, tmp_path, exit_code=1)
    assert code != 0
