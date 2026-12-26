# ABOUTME: Checks that workflows treat event text (titles, messages, branch names) as data
# ABOUTME: Runs the affected scripts with shell syntax in that text and expects no execution

import os
import re
import subprocess
from pathlib import Path

import pytest
import yaml

ROOT = Path(__file__).resolve().parent.parent
WORKFLOWS = sorted((ROOT / ".github/workflows").glob("*.yml"))
EXPRESSION = re.compile(r"\$\{\{\s*(.*?)\s*\}\}")
EVENT_TEXT = re.compile(r"github\.(event\b|head_ref\b|ref_name\b)")

PAYLOADS = [
    "fix: a $(touch executed)",
    "fix: a `touch executed`",
    'fix: a"; touch executed; echo "',
    'fix: a"\ntouch executed\necho "',
]


def steps(path: Path) -> list[dict]:
    """Return every step of every job in a workflow."""
    jobs = yaml.safe_load(path.read_text())["jobs"].values()
    return [step for job in jobs for step in job.get("steps", [])]


def run_first_script(
    workflow: str, context: dict[str, str], cwd: Path
) -> subprocess.CompletedProcess[str]:
    """Run a workflow's first script the way the runner does.

    Expressions are replaced as plain text in the script and in env values.
    `gh` is replaced by a stub, so nothing reaches the network.
    """
    step = next(s for s in steps(ROOT / ".github/workflows" / workflow) if "run" in s)

    def render(text: str) -> str:
        return EXPRESSION.sub(lambda match: context[match.group(1)], text)

    stub = cwd / "bin/gh"
    stub.parent.mkdir()
    stub.write_text("#!/bin/sh\necho 0\n")
    stub.chmod(0o755)
    env = {key: render(str(value)) for key, value in step.get("env", {}).items()}
    env["PATH"] = f"{stub.parent}:{os.environ['PATH']}"
    script = render(step["run"])
    return subprocess.run(
        ["bash", "-e", "-c", script],
        cwd=cwd,
        env=env,
        capture_output=True,
        text=True,
        check=False,
    )


def check_title(title: str, cwd: Path) -> subprocess.CompletedProcess[str]:
    context = {
        "github.event.pull_request.title": title,
        "inputs.allowed-types": "feat,fix,docs",
    }
    return run_first_script("pr-title-check-reusable.yml", context, cwd)


def check_push(message: str, cwd: Path) -> subprocess.CompletedProcess[str]:
    context = {
        "github.event.head_commit.message": message,
        "github.repository": "example/repo",
        "github.sha": "0" * 40,
        "github.token": "unused",
        "inputs.protected-branch": "master",
    }
    return run_first_script("protect-master-reusable.yml", context, cwd)


@pytest.mark.parametrize("path", WORKFLOWS, ids=lambda path: path.name)
def test_scripts_do_not_embed_event_text(path: Path) -> None:
    for step in steps(path):
        script = step.get("run", "") + str(step.get("with", {}).get("script", ""))
        embedded = [e for e in EXPRESSION.findall(script) if EVENT_TEXT.search(e)]
        assert not embedded, f"Pass through env instead: {embedded}"


@pytest.mark.parametrize("payload", PAYLOADS)
@pytest.mark.parametrize("check", [check_title, check_push])
def test_event_text_is_not_executed(check, payload: str, tmp_path: Path) -> None:
    check(payload, tmp_path)
    assert not (tmp_path / "executed").exists()


@pytest.mark.parametrize(
    ("title", "accepted"),
    [
        ("feat(api): add endpoint", True),
        ('fix!: drop `old` "quoted" $HOME option', True),
        ("Add endpoint", False),
    ],
)
def test_title_check_result(title: str, accepted: bool, tmp_path: Path) -> None:
    result = check_title(title, tmp_path)
    assert (result.returncode == 0) is accepted, result.stdout + result.stderr
    assert title in result.stdout


@pytest.mark.parametrize(
    ("message", "accepted"),
    [
        ('feat: add `x` (#12)\n\nBody with "quotes"', True),
        ("Merge pull request #12 from a/b", True),
        ("feat: pushed directly", False),
    ],
)
def test_push_check_result(message: str, accepted: bool, tmp_path: Path) -> None:
    result = check_push(message, tmp_path)
    assert (result.returncode == 0) is accepted, result.stdout + result.stderr
