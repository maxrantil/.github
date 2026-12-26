# ABOUTME: Checks that workflows treat event text (titles, messages, branch names) as data
# ABOUTME: Runs the affected scripts with shell syntax in that text and expects no execution

import json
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
MERGED_PR = {"number": 12, "merged_at": "2026-01-01", "base": {"ref": "master"}}
OPEN_PR = {**MERGED_PR, "merged_at": None}
OTHER_BASE_PR = {**MERGED_PR, "base": {"ref": "develop"}}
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
    workflow: str, name: str, context: dict[str, str], cwd: Path, gh: str = "exit 1"
) -> subprocess.CompletedProcess[str]:
    """Run the named step's script the way the runner does.

    Expressions are replaced as plain text in the script and in env values.
    `gh` and `sleep` are replaced by stubs, so nothing reaches the network.
    """
    path = ROOT / ".github/workflows" / workflow
    step = next(s for s in steps(path) if s.get("name") == name)

    def render(text: str) -> str:
        return EXPRESSION.sub(lambda match: context[match.group(1)], text)

    stubs = cwd / "bin"
    stubs.mkdir()
    for command, body in {"gh": gh, "sleep": "exit 0"}.items():
        (stubs / command).write_text(f"#!/bin/sh\n{body}\n")
        (stubs / command).chmod(0o755)
    env = {key: render(str(value)) for key, value in step.get("env", {}).items()}
    env["PATH"] = f"{stubs}:{os.environ['PATH']}"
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


def gh_returning(*responses: list[dict] | None) -> str:
    """Return a `gh api` stub that gives one response per call, then repeats the last.

    None stands for a failed request. The caller's --jq filter runs for real.
    """
    cases = "\n".join(
        f"{number}) echo '{json.dumps(response)}' | jq -r \"$filter\" ;;"
        if response is not None
        else f"{number}) echo 'HTTP 502' >&2; exit 1 ;;"
        for number, response in enumerate(responses, start=1)
    )
    return f"""
for arg; do [ "$previous" = --jq ] && filter=$arg; previous=$arg; done
echo call >> gh_calls
call=$(wc -l < gh_calls)
[ "$call" -gt {len(responses)} ] && call={len(responses)}
case $((call)) in
{cases}
esac"""


def check_push(
    message: str, cwd: Path, *responses: list[dict] | None
) -> subprocess.CompletedProcess[str]:
    context = {
        "github.event.head_commit.message": message,
        "github.repository": "example/repo",
        "github.sha": "0" * 40,
        "github.token": "unused",
        "inputs.protected-branch": "master",
    }
    stub = gh_returning(*(responses or ([],)))
    return run_script("protect-master-reusable.yml", PUSH_STEP, context, cwd, stub)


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
    "message", ['feat: add `x` (#12)\n\nBody with "quotes"', "feat: no number"]
)
def test_push_accepted_for_merged_pr(message: str, tmp_path: Path) -> None:
    result = check_push(message, tmp_path, [MERGED_PR])
    assert result.returncode == 0, result.stdout + result.stderr
    assert "#12" in result.stdout


@pytest.mark.parametrize(
    "message", ["feat: direct", "feat: direct (#12)", "Merge pull request #12 from a/b"]
)
@pytest.mark.parametrize("pulls", [[], [OPEN_PR], [OTHER_BASE_PR]])
def test_push_rejected_without_merged_pr(
    message: str, pulls: list[dict], tmp_path: Path
) -> None:
    result = check_push(message, tmp_path, pulls)
    assert result.returncode == 1, result.stdout + result.stderr
    assert "Direct pushes" in result.stdout


@pytest.mark.parametrize("first", [[], None])
def test_push_check_retries(first: list[dict] | None, tmp_path: Path) -> None:
    result = check_push("feat: merged", tmp_path, first, [MERGED_PR])
    assert result.returncode == 0, result.stdout + result.stderr


def test_push_check_reports_api_failure(tmp_path: Path) -> None:
    result = check_push("feat: merged (#12)", tmp_path, None)
    assert result.returncode == 1
    assert "Could not check" in result.stdout
    assert "Direct pushes" not in result.stdout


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
