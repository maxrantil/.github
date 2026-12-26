# Session Handoff: Issue #47 - Event text treated as data

**Date**: 2026-12-26
**Issue**: #47 - Treat event text as data in reusable workflows
**Branch**: fix/issue-47-event-text-as-data

**Completed Work**:

- `pr-title-check-reusable.yml` and `protect-master-reusable.yml` read the PR title and commit message from `env`
- Added `tests/test_event_text.py`, which scans every workflow and runs both scripts with shell syntax in the text
- Added a `Test Workflow Scripts` job to `pr-validation.yml`

**Status**: Draft PR open. Agent validation has not been run.

**Next steps**:

1. Run agent validation, mark the PR ready and merge (projects that use `@master` get the fix on merge)
2. Continue with the follow-ups in `project-templates/SESSION_HANDOVER.md`

**Startup prompt**:

```text
Read CLAUDE.md to understand our workflow, then finish the PR for Issue #47 (event text treated as data).

**Immediate priority**: Run agent validation on the draft PR and mark it ready
**Context**: Both affected workflows are fixed and covered by tests/test_event_text.py
**Reference docs**: docs/implementation/SESSION-HANDOFF-47-2026-12-26.md, Issue #47
**Ready state**: Branch pushed, tests passing

**Expected scope**: PR merged and the change confirmed in one consuming repository
```
