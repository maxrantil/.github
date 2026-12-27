# ABOUTME: Checks that documented references to this repository's workflows and files work
# ABOUTME: Covers the README, the profile page, CLAUDE.md and the starter workflows

import re
from pathlib import Path

import pytest
import yaml

ROOT = Path(__file__).resolve().parent.parent
WORKFLOWS = ROOT / ".github" / "workflows"
README = ROOT / "README.md"
DOCS = [README, ROOT / "profile" / "README.md", ROOT / "CLAUDE.md"]
STARTERS = sorted((ROOT / "workflow-templates").glob("*.yml"))
USES = re.compile(r"uses:\s*(maxrantil/\.github/\S+)")
WORKFLOW = re.compile(r"maxrantil/\.github/\.github/workflows/([\w-]+\.yml)@(\S+)")
LINK = re.compile(r"github\.com/maxrantil/\.github/(?:blob|tree)/([^/]+)/([^)\s#>]+)")
RELATIVE_LINK = re.compile(r"\]\((?!https?:|mailto:|#)([^)#\s]+)")
YAML_BLOCK = re.compile(r"^```yaml\n(.*?)^```", re.MULTILINE | re.DOTALL)
# Refs the README uses to show pinning and testing a branch
EXAMPLE_REFS = {"abc1234", "your-branch-name"}


def relative(path: Path) -> str:
    return str(path.relative_to(ROOT))


def workflow_name(uses: str) -> str:
    """Return the reusable workflow's file name; fail if the reference is malformed."""
    match = WORKFLOW.fullmatch(uses)
    assert match, uses
    name, ref = match.groups()
    assert ref in {"master", *EXAMPLE_REFS}, uses
    assert (WORKFLOWS / name).is_file(), uses
    return name


def called_jobs(text: str) -> list[dict]:
    """Return the jobs in a workflow that call one of this repository's workflows."""
    data = yaml.safe_load(text)
    jobs = data.get("jobs") if isinstance(data, dict) else None
    return [
        job
        for job in (jobs or {}).values()
        if str(job.get("uses", "")).startswith("maxrantil/.github/")
    ]


def check_inputs(job: dict) -> None:
    # YAML 1.1 parses the bare key `on` as True.
    workflow = yaml.safe_load((WORKFLOWS / workflow_name(job["uses"])).read_text())
    inputs = (workflow[True]["workflow_call"] or {}).get("inputs", {})
    assert set(job.get("with") or {}) <= set(inputs), job


@pytest.mark.parametrize("path", [README, *STARTERS], ids=relative)
def test_workflow_references_resolve(path: Path) -> None:
    references = USES.findall(path.read_text())
    assert references
    for uses in references:
        workflow_name(uses)


@pytest.mark.parametrize("path", DOCS, ids=relative)
def test_links_resolve(path: Path) -> None:
    text = path.read_text()
    links = LINK.findall(text)
    assert links
    for branch, target in links:
        assert branch == "master", f"{branch}/{target}"
        assert (ROOT / target).exists(), target
    for target in RELATIVE_LINK.findall(text):
        assert (path.parent / target).exists(), target


@pytest.mark.parametrize("path", DOCS, ids=relative)
def test_docs_do_not_recommend_main(path: Path) -> None:
    assert "@main" not in path.read_text()


def test_readme_example_inputs_exist() -> None:
    blocks = YAML_BLOCK.findall(README.read_text())
    jobs = [job for block in blocks for job in called_jobs(block)]
    assert len(jobs) > 10
    for job in jobs:
        check_inputs(job)


@pytest.mark.parametrize("path", STARTERS, ids=relative)
def test_starter_inputs_exist(path: Path) -> None:
    jobs = called_jobs(path.read_text())
    assert len(jobs) == 3
    for job in jobs:
        check_inputs(job)


@pytest.mark.parametrize("path", STARTERS, ids=relative)
def test_starter_reruns_when_pr_becomes_ready(path: Path) -> None:
    """The session handoff check skips drafts, so it has to run again afterwards."""
    trigger = yaml.safe_load(path.read_text())[True]["pull_request"]
    expected = {"opened", "synchronize", "reopened", "ready_for_review"}
    assert expected <= set(trigger.get("types", []))


def test_python_starter_uses_uv() -> None:
    assert "pip install" not in (ROOT / "workflow-templates/python-ci.yml").read_text()
