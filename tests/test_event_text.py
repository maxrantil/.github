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
PUSHED_SHA = "0" * 40
MERGED_PR = {
    "number": 12,
    "merged_at": "2026-01-01T00:00:00Z",
    "base": {"ref": "master", "repo": {"full_name": "example/repo"}},
    "head": {"sha": "1" * 40},
}
OPEN_PR = {**MERGED_PR, "merged_at": None}
OTHER_BASE_PR = {**MERGED_PR, "base": {**MERGED_PR["base"], "ref": "develop"}}
OTHER_REPO_PR = {
    **MERGED_PR,
    "base": {"ref": "master", "repo": {"full_name": "upstream/repo"}},
}
# GitHub also marks a PR as merged when its own commit is pushed to the base branch.
PUSHED_HEAD_PR = {**MERGED_PR, "head": {"sha": PUSHED_SHA}}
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
    for command, body in {"gh": gh, "sleep": "echo $1 >> sleep_calls"}.items():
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


# Answers the Nth call from response_N.json, using the caller's --jq filter ($4).
# Without that file it fails like the real gh: error body on stdout, exit code 1.
GH_STUB = """
echo "$1 $2 $3" >> gh_calls
response="response_$(grep -c '' gh_calls).json"
if [ -f "$response" ]; then
    jq -r "$4" "$response"
else
    echo '{"message":"Bad Gateway","status":"502"}'
    echo "gh: Bad Gateway (HTTP 502)" >&2
    exit 1
fi
"""


def check_push(
    message: str,
    cwd: Path,
    responses: list[list[dict] | None] | None = None,
    branch: str = "master",
    forced: str = "false",
    created: str = "false",
    default_branch: str = "master",
) -> subprocess.CompletedProcess[str]:
    """Run the push check with one API response per attempt; None is a failed request."""
    for number, response in enumerate(responses or [[], [], []], start=1):
        if response is not None:
            (cwd / f"response_{number}.json").write_text(json.dumps(response))
    context = {
        "github.event.created": created,
        "github.event.forced": forced,
        "github.event.head_commit.message": message,
        "github.event.repository.default_branch": default_branch,
        "github.repository": "example/repo",
        "github.sha": PUSHED_SHA,
        "github.token": "unused",
        "inputs.protected-branch": branch,
    }
    return run_script("protect-master-reusable.yml", PUSH_STEP, context, cwd, GH_STUB)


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
@pytest.mark.parametrize(
    "pulls", [[MERGED_PR], [OPEN_PR, OTHER_BASE_PR, MERGED_PR], [MERGED_PR, OPEN_PR]]
)
def test_push_accepted_for_merged_pr(
    message: str, pulls: list[dict], tmp_path: Path
) -> None:
    result = check_push(message, tmp_path, [pulls])
    assert result.returncode == 0, result.stdout + result.stderr
    assert "#12" in result.stdout
    endpoint = f"repos/example/repo/commits/{PUSHED_SHA}/pulls"
    assert (tmp_path / "gh_calls").read_text() == f"api {endpoint} --jq\n"


@pytest.mark.parametrize(
    "message", ["feat: direct", "feat: direct (#12)", "Merge pull request #12 from a/b"]
)
@pytest.mark.parametrize(
    "pulls",
    [[], [OPEN_PR], [OTHER_BASE_PR], [OTHER_REPO_PR], [PUSHED_HEAD_PR]],
    ids=["none", "open", "other-base", "other-repo", "pushed-head"],
)
def test_push_rejected_without_merged_pr(
    message: str, pulls: list[dict], tmp_path: Path
) -> None:
    result = check_push(message, tmp_path, [pulls] * 3)
    assert result.returncode == 1, result.stdout + result.stderr
    assert "Direct pushes" in result.stdout
    assert len((tmp_path / "gh_calls").read_text().splitlines()) == 3
    assert (tmp_path / "sleep_calls").read_text().split() == ["5", "5"]


@pytest.mark.parametrize(("pull", "code"), [(OTHER_BASE_PR, 0), (MERGED_PR, 1)])
def test_push_check_uses_protected_branch(
    pull: dict, code: int, tmp_path: Path
) -> None:
    result = check_push("feat: x", tmp_path, [[pull]] * 3, branch="develop")
    assert result.returncode == code, result.stdout + result.stderr


def test_force_push_is_rejected(tmp_path: Path) -> None:
    result = check_push("feat: old merge", tmp_path, [[MERGED_PR]], forced="true")
    assert result.returncode == 1
    assert "Force pushes" in result.stdout


@pytest.mark.parametrize("branch", ["master", "trunk"])
def test_first_push_to_new_repository_is_accepted(branch: str, tmp_path: Path) -> None:
    result = check_push(
        "chore: initial commit",
        tmp_path,
        branch=branch,
        created="true",
        default_branch=branch,
    )
    assert result.returncode == 0, result.stdout + result.stderr
    assert "first push" in result.stdout
    assert not (tmp_path / "gh_calls").exists()


def test_creating_another_protected_branch_is_checked(tmp_path: Path) -> None:
    result = check_push("feat: x", tmp_path, branch="develop", created="true")
    assert result.returncode == 1, result.stdout + result.stderr
    assert "Direct pushes" in result.stdout


def test_force_push_is_rejected_before_first_push_is_accepted(tmp_path: Path) -> None:
    result = check_push("feat: x", tmp_path, forced="true", created="true")
    assert result.returncode == 1
    assert "Force pushes" in result.stdout


@pytest.mark.parametrize("first", [[], None])
def test_push_check_retries(first: list[dict] | None, tmp_path: Path) -> None:
    result = check_push("feat: merged", tmp_path, [first, [MERGED_PR]])
    assert result.returncode == 0, result.stdout + result.stderr


@pytest.mark.parametrize("responses", [[None, None, None], [[], [], None]])
def test_push_check_reports_api_failure(
    responses: list[list[dict] | None], tmp_path: Path
) -> None:
    result = check_push("feat: merged (#12)", tmp_path, responses)
    assert result.returncode == 1
    assert "Could not check" in result.stdout
    assert "Direct pushes" not in result.stdout


def test_push_check_has_token_and_permissions() -> None:
    path = ROOT / ".github/workflows/protect-master-reusable.yml"
    step = next(s for s in steps(path) if s.get("name") == PUSH_STEP)
    assert "GH_TOKEN" in step["env"]
    permissions = yaml.safe_load(path.read_text())["permissions"]
    assert permissions == {"contents": "read", "pull-requests": "read"}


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
