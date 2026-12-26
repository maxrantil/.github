# ABOUTME: Checks that workflows treat event text (titles, messages, branch names) as data
# ABOUTME: Runs the affected scripts with shell syntax in that text and expects no execution

import os
import re
import subprocess
from pathlib import Path

import pytest
import yaml

ROOT = Path(__file__).resolve().parent.parent
WORKFLOWS = sorted((ROOT / ".github/workflows").glob("*.y*ml"))
EXPRESSION = re.compile(r"\$\{\{\s*(.*?)\s*\}\}", re.DOTALL)

# Expressions that may appear inside scripts. Anything else goes through env.
SAFE_EXPRESSION = re.compile(
    r"inputs\.[\w-]+|steps\.analyze\.outputs\.\w+|github\.(sha|repository)"
)

TITLE_STEP = "Check PR title follows conventional format"
PUSH_STEP = "Check if push is from PR merge"
ATTRIBUTION_STEP = "Check for AI attribution markers"

PAYLOADS = [
    "fix: a $(touch executed)",
    "fix: a `touch executed`",
    'fix: a"; touch executed; echo "',
    'fix: a"\ntouch executed\necho "',
    "a[$(touch executed)]",
    "fix: a $(touch executed) (#1)",
]


def steps(path: Path) -> list[dict]:
    """Return every step of every job in a workflow."""
    jobs = yaml.safe_load(path.read_text())["jobs"].values()
    return [step for job in jobs for step in job.get("steps", [])]


def run_script(
    workflow: str, name: str, context: dict[str, str], cwd: Path, api_result: str = "0"
) -> subprocess.CompletedProcess[str]:
    """Run the named step's script the way the runner does.

    Expressions are replaced as plain text in the script and in env values.
    `gh` is replaced by a stub, so nothing reaches the network.
    """
    path = ROOT / ".github/workflows" / workflow
    step = next(s for s in steps(path) if s.get("name") == name)

    def render(text: str) -> str:
        return EXPRESSION.sub(lambda match: context[match.group(1)], text)

    stub = cwd / "bin/gh"
    stub.parent.mkdir()
    stub.write_text(f"#!/bin/sh\necho {api_result}\n")
    stub.chmod(0o755)
    env = {key: render(str(value)) for key, value in step.get("env", {}).items()}
    env["PATH"] = f"{stub.parent}:{os.environ['PATH']}"
    return subprocess.run(
        ["bash", "-e", "-c", render(step["run"])],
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
    return run_script("pr-title-check-reusable.yml", TITLE_STEP, context, cwd)


def check_push(
    message: str, cwd: Path, api_result: str = "0"
) -> subprocess.CompletedProcess[str]:
    context = {
        "github.event.head_commit.message": message,
        "github.repository": "example/repo",
        "github.sha": "0" * 40,
        "github.token": "unused",
        "inputs.protected-branch": "master",
    }
    return run_script(
        "protect-master-reusable.yml", PUSH_STEP, context, cwd, api_result
    )


def unsafe_expressions(script: str) -> list[str]:
    """Return the expressions in a script that are not known to be safe."""
    return [e for e in EXPRESSION.findall(script) if not SAFE_EXPRESSION.fullmatch(e)]


@pytest.mark.parametrize("path", WORKFLOWS, ids=lambda path: path.name)
def test_scripts_only_embed_safe_expressions(path: Path) -> None:
    for step in steps(path):
        script = step.get("run", "") + str(step.get("with", {}).get("script", ""))
        unsafe = unsafe_expressions(script)
        assert not unsafe, f"Pass through env instead: {unsafe}"


@pytest.mark.parametrize("path", WORKFLOWS, ids=lambda path: path.name)
def test_callers_do_not_pass_event_text_as_input(path: Path) -> None:
    for job in yaml.safe_load(path.read_text())["jobs"].values():
        if "uses" in job:
            values = " ".join(str(value) for value in job.get("with", {}).values())
            assert not unsafe_expressions(values)


@pytest.mark.parametrize(
    "expression",
    [
        "github.event.pull_request.title",
        "github['event'].pull_request.title",
        "GitHub.Head_Ref",
        "github.ref",
        "env.TITLE",
        "toJSON(github)",
        "format('{0}',\n github.head_ref)",
    ],
)
def test_scan_flags_unsafe_expression(expression: str) -> None:
    assert unsafe_expressions(f'echo "${{{{ {expression} }}}}"') == [expression]


@pytest.mark.parametrize("payload", PAYLOADS)
@pytest.mark.parametrize("check", [check_title, check_push])
def test_event_text_is_not_executed(check, payload: str, tmp_path: Path) -> None:
    result = check(payload, tmp_path)
    assert payload.splitlines()[0] in result.stdout, result.stderr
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
    assert ("Direct pushes" in result.stdout) is not accepted


def test_push_accepted_when_api_finds_pr(tmp_path: Path) -> None:
    result = check_push("feat: squashed without number", tmp_path, api_result="1")
    assert result.returncode == 0, result.stdout + result.stderr
    assert "via GitHub API" in result.stdout


def test_attribution_check_ignores_modules_in_checkout(tmp_path: Path) -> None:
    def git(*args: str) -> None:
        identity = ["-c", "user.name=Test", "-c", "user.email=test@example.com"]
        subprocess.run(["git", *identity, *args], cwd=tmp_path, check=True)

    git("init", "-q")
    git("commit", "-q", "--allow-empty", "--no-verify", "-m", "chore: base")
    git("update-ref", "refs/remotes/origin/master", "HEAD")
    git("commit", "-q", "--allow-empty", "--no-verify", "-m", "feat: change")
    (tmp_path / "re.py").write_text("open('executed', 'w').close()\n")
    context = {
        "inputs.base-branch": "master",
        "inputs.block-ai-tools": "true",
        "inputs.block-agent-mentions": "true",
    }
    workflow = "block-ai-attribution-reusable.yml"
    result = run_script(workflow, ATTRIBUTION_STEP, context, tmp_path)
    assert not (tmp_path / "executed").exists()
    assert result.returncode == 0, result.stdout + result.stderr


def test_marking_pr_ready_runs_checks() -> None:
    path = ROOT / ".github/workflows/pr-validation.yml"
    # YAML 1.1 parses the bare key `on` as True.
    types = yaml.safe_load(path.read_text())[True]["pull_request"]["types"]
    assert {"opened", "synchronize", "reopened", "ready_for_review"} <= set(types)
