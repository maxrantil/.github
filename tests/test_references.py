# ABOUTME: Checks that documented references to this repository's workflows and files work
# ABOUTME: Covers the README, the profile page and the starter workflows

import re
from pathlib import Path

import pytest
import yaml

ROOT = Path(__file__).resolve().parent.parent
WORKFLOWS = ROOT / ".github" / "workflows"
STARTERS = sorted((ROOT / "workflow-templates").glob("*.yml"))
DOCS = [ROOT / "README.md", ROOT / "profile" / "README.md"]
USES = re.compile(r"maxrantil/\.github/\.github/workflows/([\w-]+\.yml)@(\S+)")
LINK = re.compile(r"github\.com/maxrantil/\.github/(?:blob|tree)/([^/]+)/([^)\s#]+)")
# Refs the README uses to show pinning and testing a branch
EXAMPLE_REFS = {"abc1234", "your-branch-name"}


def relative(path: Path) -> str:
    return str(path.relative_to(ROOT))


@pytest.mark.parametrize("path", DOCS + STARTERS, ids=relative)
def test_workflow_references_resolve(path: Path) -> None:
    for name, ref in USES.findall(path.read_text()):
        assert ref in {"master", *EXAMPLE_REFS}, f"{name}@{ref}"
        assert (WORKFLOWS / name).is_file(), name


@pytest.mark.parametrize("path", DOCS, ids=relative)
def test_links_resolve(path: Path) -> None:
    for branch, target in LINK.findall(path.read_text()):
        assert branch == "master", f"{branch}/{target}"
        assert (ROOT / target).exists(), target


@pytest.mark.parametrize("path", DOCS, ids=relative)
def test_docs_do_not_recommend_main(path: Path) -> None:
    assert "@main" not in path.read_text()


@pytest.mark.parametrize("path", STARTERS, ids=relative)
def test_starter_inputs_exist(path: Path) -> None:
    for job in yaml.safe_load(path.read_text())["jobs"].values():
        name = USES.search(job["uses"]).group(1)
        # YAML 1.1 parses the bare key `on` as True.
        trigger = yaml.safe_load((WORKFLOWS / name).read_text())[True]
        assert set(job.get("with", {})) <= set(trigger["workflow_call"]["inputs"])


@pytest.mark.parametrize("path", STARTERS, ids=relative)
def test_starter_reruns_when_pr_becomes_ready(path: Path) -> None:
    """The session handoff check skips drafts, so it has to run again afterwards."""
    trigger = yaml.safe_load(path.read_text())[True]["pull_request"]
    expected = {"opened", "synchronize", "reopened", "ready_for_review"}
    assert expected <= set(trigger.get("types", []))


def test_python_starter_uses_uv() -> None:
    assert "pip install" not in (ROOT / "workflow-templates/python-ci.yml").read_text()
