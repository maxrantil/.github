# .github

Centralized reusable workflows and templates for all maxrantil repositories.

## Purpose

This special `.github` repository provides:

- **Reusable Workflows**: Shared CI/CD workflows callable from any repository
- **Workflow Templates**: Pre-configured templates that appear in GitHub's "Actions" tab
- **Profile README**: Showcases on GitHub profile page

## Benefits

**Single Source of Truth**: Update workflows once, all repositories benefit automatically.

**Consistency**: All projects follow the same quality standards and conventions.

**CLAUDE.md Compliance**: Enforces TDD, conventional commits, and session handoff requirements.

## Workflow Validation Status

**All workflows are production-ready**: 14/15 workflows (93%) have been comprehensively validated.

### Validation Metrics

- **Total Workflows**: 15
- **Validated**: 14 (93%)
- **Test Scenarios**: 100+
- **Overall Pass Rate**: 100%
- **Bypass Success Rate**: 0%
- **False Positive Rate**: 0%
- **Confidence Level**: HIGH

### Validation Methodology

All workflows have been tested using one or more of these approaches:

- **Attack Testing**: Attempting to bypass validation logic with malicious/edge case inputs
- **Guidance Testing**: Validating read-only analyzers post helpful, accurate comments
- **Integration Testing**: Testing framework wrappers and error detection

### Validation Documentation

Comprehensive validation reports are available for the following workflows:

1. [VALIDATION_ISSUE_17.md](docs/validation/VALIDATION_ISSUE_17.md) - Issue Auto-Label (17 scenarios, 11 label categories)
2. [VALIDATION_ISSUE_19.md](docs/validation/VALIDATION_ISSUE_19.md) - Issue PRD Reminder (13 scenarios)
3. [VALIDATION_ISSUE_20.md](docs/validation/VALIDATION_ISSUE_20.md) - PR Body AI Attribution (20+ scenarios)
4. [VALIDATION_ISSUE_21.md](docs/validation/VALIDATION_ISSUE_21.md) - PR Title Check (14 scenarios)
5. [VALIDATION_ISSUE_25.md](docs/validation/VALIDATION_ISSUE_25.md) - Block AI Attribution (18 scenarios)
6. [VALIDATION_ISSUE_26.md](docs/validation/VALIDATION_ISSUE_26.md) - Commit Quality Check (8 scenarios)
7. [VALIDATION_ISSUE_27.md](docs/validation/VALIDATION_ISSUE_27.md) - Pre-commit Check (3 integration scenarios)

**Additional validated workflows** (comprehensive testing completed, formal reports not published):

- Shell Quality (Issue #12)
- Python Test (Issue #13)
- Session Handoff Check (Issue #14)
- Protect Master (Issue #16)
- Issue Format Check (Issue #18)
- Conventional Commit Check
- Issue AI Attribution Check

All validation work tracked in [Issue #15](https://github.com/maxrantil/.github/issues/15) (closed).

## Available Reusable Workflows

### Python Test Workflow

**File**: `.github/workflows/python-test-reusable.yml`

Runs Python tests with configurable Python version, dependencies, and test commands.

**Usage**:

```yaml
jobs:
  test:
    uses: maxrantil/.github/.github/workflows/python-test-reusable.yml@master
    with:
      python-version: '3.11'
      # Uses uv by default per CLAUDE.md requirements
      # Customize if needed:
      # pre-install-command: 'sudo apt-get install -y system-package'
      # install-command: 'uv sync'
      # test-command: 'uv run pytest --cov'
```

**Inputs**:

- `python-version`: Python version (default: `3.11`)
- `pre-install-command`: Command before dependency install (default: `''`) - For system packages
- `install-command`: Dependency installation command (default: `uv sync`) - Per CLAUDE.md UV requirement
- `test-command`: Test execution command (default: `uv run pytest --cov --cov-report=term-missing`)
- `working-directory`: Working directory (default: `.`)

**Caching**:

- Uses `astral-sh/setup-uv@v7` with built-in UV dependency caching
- Cache automatically invalidates when `pyproject.toml` or `uv.lock` changes
- Cache performance metrics reported in GitHub step summary
- Expected cache hit rate: >80% for stable dependencies

### Shell Quality Workflow

**File**: `.github/workflows/shell-quality-reusable.yml`

Runs ShellCheck and shfmt 3.15.0 formatting validation. Use the same shfmt version locally, because other versions may format differently.

**Usage**:

```yaml
jobs:
  shell-quality:
    uses: maxrantil/.github/.github/workflows/shell-quality-reusable.yml@master
    with:
      shellcheck-severity: 'warning'
      shfmt-options: '-d -i 4 -ci -sr'
```

**Inputs**:

- `shellcheck-severity`: ShellCheck severity level (default: `warning`)
- `shellcheck-ignore-paths`: Paths to ignore (space-separated)
- `shfmt-paths`: Paths to check (default: `**/*.sh`)
- `shfmt-options`: shfmt formatting options (default: `-d -i 4 -ci -sr`)

### Conventional Commit Check

**File**: `.github/workflows/conventional-commit-check-reusable.yml`

Validates commit messages follow conventional commit format.

**Usage**:

```yaml
jobs:
  commit-format:
    uses: maxrantil/.github/.github/workflows/conventional-commit-check-reusable.yml@master
    with:
      base-branch: 'master'
```

**Inputs**:

- `allowed-types`: Comma-separated commit types (default: `feat,fix,docs,style,refactor,test,chore,perf,ci,build,revert`)
- `base-branch`: Base branch to compare (default: `master`)

### Session Handoff Check

**File**: `.github/workflows/session-handoff-check-reusable.yml`

Ensures session handoff documentation exists per CLAUDE.md requirements. The check skips draft PRs, so include `ready_for_review` in the caller's `pull_request` types.

**Usage**:

```yaml
jobs:
  session-handoff:
    uses: maxrantil/.github/.github/workflows/session-handoff-check-reusable.yml@master
    with:
      base-branch: 'master'
```

**Inputs**:

- `base-branch`: Base branch to compare (default: `master`)
- `handoff-file`: Expected handoff file (default: `SESSION_HANDOVER.md`)
- `handoff-dir`: Directory for dated files (default: `docs/implementation`)
- `min-lines`: Minimum lines for valid doc (default: `10`)

### Block AI Attribution

**File**: `.github/workflows/block-ai-attribution-reusable.yml`

Blocks AI tool and agent attribution in commit messages.

**Usage**:

```yaml
jobs:
  block-attribution:
    uses: maxrantil/.github/.github/workflows/block-ai-attribution-reusable.yml@master
    with:
      base-branch: 'master'
```

**Inputs**:

- `base-branch`: Base branch to compare (default: `master`)
- `block-ai-tools`: Block AI tool names in Co-authored-by and Generated with (default: `true`)
- `block-agent-mentions`: Block agent names in commit messages (default: `true`)

### PR Title Check

**File**: `.github/workflows/pr-title-check-reusable.yml`

Validates PR titles follow conventional commit format.

**Usage**:

```yaml
jobs:
  pr-title:
    uses: maxrantil/.github/.github/workflows/pr-title-check-reusable.yml@master
    with:
      allowed-types: 'feat,fix,docs,style,refactor,test,chore'
```

**Inputs**:

- `allowed-types`: Comma-separated commit types (default: `feat,fix,docs,style,refactor,test,chore,perf,ci,build,revert`)

### Protect Master Branch

**File**: `.github/workflows/protect-master-reusable.yml`

Flags pushes to the protected branch that did not come from merging a PR on GitHub. The job fails for force pushes, and when GitHub lists no merged PR into that branch for the latest commit. A PR does not count if its own head commit is what was pushed to the branch, and the text of the commit message is not used to decide. The push that creates the repository's default branch passes, because a new repository has no branch to open a PR against. Nothing in that push is checked, including any history it brings along.

This is best-effort detection. The job runs after the push and undoes nothing, so use branch protection to block pushes outright. In particular:

- Only the latest commit of a push is checked.
- A PR merged locally with a merge commit and then pushed may pass.
- A passing job does not show that the PR was reviewed or that its checks passed.
- Deleting the branch and recreating it at an older merged commit may pass.
- `[skip ci]` or a similar marker in the latest commit message, or a push that edits the calling workflow, can prevent the job from running.

**Usage**:

```yaml
jobs:
  protect-master:
    permissions:
      contents: read
      pull-requests: read
    uses: maxrantil/.github/.github/workflows/protect-master-reusable.yml@master
    with:
      protected-branch: 'master'
```

The calling job must grant both permissions. Without them GitHub does not start the workflow, so nothing is checked.

**Migration**: Earlier versions also accepted a push because of its commit message, or because of any associated PR, even an open one or one into another branch. Such pushes now fail, including promoting one branch to another by pushing directly. Force pushes also fail. Merge into the protected branch through a PR on GitHub instead.

**Inputs**:

- `protected-branch`: Branch to protect (default: `master`)

**Note**: This workflow runs on `push` events, not `pull_request`. Add it to a separate workflow file or use `on: [push, pull_request]`.

### Pre-commit Check

**File**: `.github/workflows/pre-commit-check-reusable.yml`

Runs pre-commit hooks in CI to catch bypassed hooks.

**Usage**:

```yaml
jobs:
  pre-commit:
    uses: maxrantil/.github/.github/workflows/pre-commit-check-reusable.yml@master
    with:
      python-version: '3.11'
```

**Inputs**:

- `python-version`: Python version for pre-commit (default: `3.x`)
- `base-branch`: Base branch to compare for changed files (default: `master`)
- `run-on-all-files`: Run on all files instead of just changed files (default: `false`)

**Caching**:

- Pre-commit hook environments cached at `~/.cache/pre-commit`
- Cache key: `precommit-${{ runner.os }}-py${{ inputs.python-version }}-${{ hashFiles('.pre-commit-config.yaml') }}`
- Cache invalidates when `.pre-commit-config.yaml` or Python version changes
- UV tool installation cached via `astral-sh/setup-uv@v7`
- Cache performance metrics reported in GitHub step summary
- Expected cache hit rate: >80% for stable hook configurations

### Commit Quality Check

**File**: `.github/workflows/commit-quality-check-reusable.yml`

Analyzes commit history for fixup patterns and provides cleanup guidance without modifying commits.

**Usage**:

```yaml
jobs:
  commit-quality:
    uses: maxrantil/.github/.github/workflows/commit-quality-check-reusable.yml@master
    with:
      base-branch: 'master'
      fail-on-fixups: false
      suggest-cleanup: true
```

**Inputs**:

- `base-branch`: Base branch to compare against (default: `master`)
- `fail-on-fixups`: Fail workflow if fixup commits detected (default: `false`)
- `suggest-cleanup`: Post comment with cleanup suggestions (default: `true`)
- `cleanup-score-threshold`: Minimum score to suggest cleanup: `LOW`, `MEDIUM`, `HIGH` (default: `MEDIUM`)

**Behavior**:

- Detects fixup patterns: `fixup`, `wip:`, `tmp:`, `oops`, `typo`, `ci `, `lint `, `pre-commit`
- Calculates cleanup benefit score based on commit count and fixup ratio
- Generates ready-to-run cleanup script in PR comment
- Provides three options: automated script, manual rebase, or squash-on-merge
- **Read-only**: Never modifies commits (validation only)

**Cleanup Benefit Scores**:

- **HIGH**: >10 commits with >3 fixups - strong cleanup benefit
- **MEDIUM**: >1 fixup - moderate cleanup benefit
- **LOW**: 0-1 fixups - minimal cleanup benefit

**Phase 1** (Current): Validation-only workflow provides guidance
**Phase 2** (Future): Optional comment-triggered automation (`/cleanup-commits` command)

### Secret Scanning

**File**: `.github/workflows/secret-scan-reusable.yml`

Scans repository for accidentally committed secrets using Gitleaks to prevent credential leaks.

**Usage**:

```yaml
jobs:
  secret-scan:
    uses: maxrantil/.github/.github/workflows/secret-scan-reusable.yml@master
    with:
      gitleaks-version: 'latest'
      config-path: '.gitleaks.toml'
```

**Inputs**:

- `gitleaks-version`: Gitleaks version to use (default: `latest`)
- `config-path`: Path to custom Gitleaks config file (default: `''`)
- `fail-on-error`: Fail workflow if secrets are detected (default: `true`)
- `scan-path`: Path to directory to scan relative to repository root (default: `.`)

**Behavior**:

- Scans full git history (fetch-depth: 0) for comprehensive secret detection
- Detects common secret patterns: API keys, tokens, passwords, private keys, etc.
- Uses MIT-licensed `gacts/gitleaks` action (no license key required)
- Customizable via `.gitleaks.toml` configuration file
- Fails workflow by default when secrets detected (configurable)

**Custom Configuration**:

Create `.gitleaks.toml` in repository root for custom rules:

```toml
title = "Gitleaks Config"

[extend]
useDefault = true

[allowlist]
description = "Allow common false positives"
paths = [
  '''\.md$''',  # Allow example secrets in documentation
  '''test/fixtures/.*''',  # Allow test fixtures
]

regexes = [
  '''example\.com''',  # Allow example domains
]
```

**Best Practices**:

- Add to all repositories with potential secrets (infrastructure, deployment configs)
- Run on both push and pull_request events
- Use custom config to reduce false positives
- Review and remediate any detected secrets immediately
- Consider scanning all commits on first run to catch historical secrets

**Security Note**: This workflow scans git history for secrets. If secrets are detected, they should be rotated immediately as git history is immutable (secrets remain in commit history even after deletion).

### Terraform Validation

**File**: `.github/workflows/terraform-validate-reusable.yml`

Validates Terraform configurations with fmt, validate, and optional plan.

**Usage**:

```yaml
jobs:
  terraform-validate:
    uses: maxrantil/.github/.github/workflows/terraform-validate-reusable.yml@master
    with:
      terraform-version: 'latest'
      working-directory: './terraform'
      run-plan: false
```

**Inputs**:

- `terraform-version`: Terraform version to use (default: `latest`)
- `working-directory`: Directory containing Terraform files (default: `./terraform`)
- `run-plan`: Run terraform plan (requires credentials) (default: `false`)

**Behavior**:

- Checks Terraform formatting with `terraform fmt -check -recursive`
- Initializes Terraform with `terraform init -backend=false` (no remote state for validation)
- Validates Terraform configuration with `terraform validate`
- Optionally runs `terraform plan` if credentials are available (disabled by default)
- Runs on Ubuntu latest with explicit `contents: read` permission

**Best Practices**:

- Use `run-plan: false` for pull request validation (no credentials needed)
- Use `run-plan: true` only if you have configured Terraform backend credentials
- Trigger on changes to `terraform/**` paths to avoid unnecessary runs
- Use with infrastructure repositories (vm-infra, cloud deployments)

**Example with path filtering**:

```yaml
name: Terraform Validation
on:
  pull_request:
    branches: [master]
    paths:
      - 'terraform/**'

jobs:
  validate:
    uses: maxrantil/.github/.github/workflows/terraform-validate-reusable.yml@master
    with:
      working-directory: 'terraform'
```

### Ansible Linting

**File**: `.github/workflows/ansible-lint-reusable.yml`

Validates Ansible playbooks with ansible-lint, YAML validation, and syntax checking.

**Usage**:

```yaml
jobs:
  ansible-lint:
    uses: maxrantil/.github/.github/workflows/ansible-lint-reusable.yml@master
    with:
      working-directory: './ansible'
      ansible-lint-version: 'latest'
      playbook-path: 'playbook.yml'
```

**Inputs**:

- `working-directory`: Directory containing Ansible files (default: `./ansible`)
- `ansible-lint-version`: ansible-lint version to use (default: `latest`)
- `playbook-path`: Path to playbook file relative to working-directory (default: `playbook.yml`)

**Behavior**:

- **ansible-lint**: Validates Ansible best practices (naming, deprecated syntax, task complexity, privilege escalation, etc.)
- **yamllint**: Checks YAML formatting (indentation, line length, trailing spaces, document structure) for all `.yml` and `.yaml` files
- **Ansible syntax check**: Verifies playbook syntax with `ansible-playbook --syntax-check` (detects undefined variables, import errors, module issues)
- Executes two parallel jobs for efficiency: `ansible-lint` (includes yamllint) and `ansible-syntax` (~1-2 minutes total on typical playbooks)
- Uses Python 3.12 with explicit `contents: read` permission for security best practices

**Collections**:

List the collections that the playbook needs in `requirements.yml` in the working directory. Both jobs install them first; without the file, this step installs nothing.

```yaml
# requirements.yml
collections:
  - name: ansible.posix
    version: 2.2.2
```

- Pin an exact version of every collection, and of the collections it depends on, so that a new release does not change the result unnoticed. ansible-core itself is not pinned
- This step does not install roles, so the syntax check fails for a playbook that needs a role from the file. The old format, a list without the `collections` key, stops the job with an error
- The file decides which third-party code is downloaded and loaded. Review changes to it like code, and call this workflow from `pull_request`, not from `pull_request_target`

**Custom Configuration**:

Create `.ansible-lint` in your repository root to customize ansible-lint rules:

```yaml
# .ansible-lint
skip_list:
  - yaml[line-length]  # Allow longer lines for readability
  - name[casing]       # Allow flexible task naming
  - role-name          # Skip role naming conventions

warn_list:
  - experimental       # Warn on experimental features

# Exclude specific files/directories
exclude_paths:
  - .cache/
  - .github/
  - test/fixtures/
```

Create `.yamllint` in your repository root to customize YAML formatting rules:

```yaml
# .yamllint
extends: default

rules:
  line-length:
    max: 120          # Allow longer lines
    level: warning    # Don't fail on long lines
  indentation:
    spaces: 2
    indent-sequences: true
  comments:
    min-spaces-from-content: 1
```

**Best Practices**:

- **Path Filtering**: Trigger only on `ansible/**` changes to avoid unnecessary runs and save CI minutes
- **Version Pinning Strategy**:
  - Use `'latest'` (default) for active development and non-critical projects to get automatic updates
  - Pin to specific versions (e.g., `'6.22.2'`) for production environments requiring reproducible builds
  - Test with `'latest'` first, then pin version once stable
- **Playbook Configuration**: Customize `playbook-path` if using non-standard names (e.g., `site.yml`, `deploy.yml`)
- **Custom Rules**: Add `.ansible-lint` to skip rules that don't apply to your workflow (see Custom Configuration above)
- **Incremental Adoption**: Start with warnings, gradually enforce stricter rules as codebase matures

**Example with path filtering**:

```yaml
name: Ansible Linting
on:
  pull_request:
    branches: [master]
    paths:
      - 'ansible/**'

jobs:
  lint:
    uses: maxrantil/.github/.github/workflows/ansible-lint-reusable.yml@master
    with:
      working-directory: 'ansible'
      playbook-path: 'site.yml'
```

**Troubleshooting**:

Common issues and solutions:

- **ansible-lint failures on role names**:
  - Error: `role-name: Role name should match pattern '^[a-z][a-z0-9_]+$'`
  - Solution: Rename role or add `role-name` to `skip_list` in `.ansible-lint`

- **yamllint line-length errors**:
  - Error: `line too long (120 > 80 characters)`
  - Solution: Increase `max: 120` in `.yamllint` or set `level: warning` for non-blocking checks

- **Syntax check fails with "undefined variable"**:
  - Error: `The error appears to be in 'playbook.yml': line 10, column 3`
  - Solution: Ensure all variables are defined in `vars`, `defaults`, or inventory files

- **"couldn't resolve module/action" errors**:
  - Error: `couldn't resolve module/action 'synchronize'`
  - Solution: Add the collection that contains the module to `requirements.yml` in the working directory

- **"playbook not found" errors**:
  - Error: `ERROR! the playbook: playbook.yml could not be found`
  - Solution: Verify `working-directory` and `playbook-path` match your repository structure

- **ansible-lint version conflicts**:
  - Error: `ansible-lint: error: unrecognized arguments`
  - Solution: Pin to specific version if using custom rules that depend on specific ansible-lint features

**Related Workflows**:

- [Terraform Validation](#terraform-validation) - Infrastructure as Code validation with similar three-stage approach
- [Secret Scanning](#secret-scanning) - Detect secrets in Ansible vault files and configuration

## Issue Validation Workflows

Phase 2 workflows for automated issue validation, labeling, and policy enforcement.

### Issue AI Attribution Check

**File**: `.github/workflows/issue-ai-attribution-check-reusable.yml`

Detects and blocks AI tool attribution and agent mentions in GitHub issues.

**Usage**:

```yaml
jobs:
  ai-attribution-check:
    permissions:
      issues: write
    uses: maxrantil/.github/.github/workflows/issue-ai-attribution-check-reusable.yml@master
    with:
      fail_on_attribution: true
```

**Inputs**:

- `fail_on_attribution`: Whether to fail the workflow when AI attribution is detected (default: `true`)

**Behavior**:

- Scans issue title and body for AI tool patterns (Claude, GPT, ChatGPT, Copilot, etc.)
- Detects agent validation mentions (architecture-designer, security-validator, etc.)
- Posts detailed policy explanation comment
- Adds `needs-revision` label
- Fails workflow (if enabled) to block issue until edited

**Policy Enforced**: Per CLAUDE.md Section 1, AI/agent attribution should NOT be in issues, commits, or PRs. Agent validations belong in session handoff and implementation docs.

### Issue Format Check

**File**: `.github/workflows/issue-format-check-reusable.yml`

Validates issue structure and completeness, providing feedback for improvement.

**Usage**:

```yaml
jobs:
  format-check:
    permissions:
      issues: write
    uses: maxrantil/.github/.github/workflows/issue-format-check-reusable.yml@master
    with:
      min_body_length: 20
      fail_on_problems: true
```

**Inputs**:

- `min_body_length`: Minimum required length for issue body in characters (default: `20`)
- `fail_on_problems`: Whether to fail workflow on critical format problems (default: `true`)

**Behavior**:

- Checks for empty or very short descriptions
- Detects vague titles
- Suggests issue templates for better structure
- Posts structured feedback with recommended formats for bugs/features/tasks
- Adds `needs-info` label for critical problems
- Optionally fails workflow to encourage better issues

### Issue PRD/PDR Reminder

**File**: `.github/workflows/issue-prd-reminder-reusable.yml`

Reminds about PRD/PDR documentation requirements for feature requests and enhancements.

**Usage**:

```yaml
jobs:
  prd-reminder:
    permissions:
      issues: write
    uses: maxrantil/.github/.github/workflows/issue-prd-reminder-reusable.yml@master
    with:
      prd_location_path: 'docs/implementation/'
      required_for_labels: 'enhancement,feature'
```

**Inputs**:

- `prd_location_path`: Path where PRD/PDR documents should be stored (default: `docs/implementation/`)
- `required_for_labels`: Comma-separated list of labels that trigger reminder (default: `enhancement,feature`)

**Behavior**:

- Only triggers for issues with specified labels (enhancement, feature, etc.)
- Skips if issue already mentions PRD/PDR
- Posts comprehensive workflow reminder with:
  - PRD requirements and review process
  - PDR requirements and agent validation steps
  - Complete workflow diagram (Idea → PRD → PDR → Implementation)
- Does not fail workflow (informational only)

### Issue Auto-Labeling

**File**: `.github/workflows/issue-auto-label-reusable.yml`

Automatically applies relevant labels based on issue content analysis.

**Usage**:

```yaml
jobs:
  auto-label:
    permissions:
      issues: write
    uses: maxrantil/.github/.github/workflows/issue-auto-label-reusable.yml@master
    with:
      enable_comment: true
```

**Inputs**:

- `enable_comment`: Whether to post a comment explaining applied labels (default: `true`)

**Behavior**:

- Analyzes issue title and body for keywords
- Applies relevant labels:
  - `bug` - Error, crash, failure, broken
  - `enhancement` - Feature, new, implement, improve
  - `documentation` - Docs, readme, guide
  - `security` - Vulnerability, exploit, CVE
  - `performance` - Slow, optimize, latency
  - `testing` - Test, coverage, unit test
  - `refactoring` - Refactor, cleanup, technical debt
  - `ci-cd` - Pipeline, workflow, GitHub Actions
  - `priority: high` - Urgent, critical, blocker (from title)
  - `priority: medium` - Important, soon
  - `question` - Contains question marks or "how to"
- Optionally posts comment listing applied labels
- Never fails workflow (labeling is informational)

### Complete Issue Validation Example

Combine all 4 issue workflows for comprehensive validation:

```yaml
name: Issue Validation
on:
  issues:
    types: [opened, edited, labeled]

permissions:
  issues: write

jobs:
  ai-attribution-check:
    name: Check AI Attribution
    uses: maxrantil/.github/.github/workflows/issue-ai-attribution-check-reusable.yml@master
    with:
      fail_on_attribution: true

  format-check:
    name: Check Format
    uses: maxrantil/.github/.github/workflows/issue-format-check-reusable.yml@master
    with:
      min_body_length: 20
      fail_on_problems: true

  prd-reminder:
    name: PRD/PDR Reminder
    uses: maxrantil/.github/.github/workflows/issue-prd-reminder-reusable.yml@master
    with:
      prd_location_path: 'docs/implementation/'
      required_for_labels: 'enhancement,feature'

  auto-label:
    name: Auto-Label
    uses: maxrantil/.github/.github/workflows/issue-auto-label-reusable.yml@master
    with:
      enable_comment: true
```

**Note**: Issue workflows require `permissions: issues: write` in the calling workflow.

## Performance & Caching

### Caching Strategy

The Python Test and Pre-commit Check workflows implement automatic caching to reduce CI execution time by 50-80%.

### UV Dependency Caching (Python Test Workflow)

**Implementation**:

- Uses `astral-sh/setup-uv@v7` action with built-in caching enabled
- Automatically caches UV dependencies and Python packages
- No configuration required - works out of the box

**Cache Invalidation Triggers**:

- Changes to `pyproject.toml`
- Changes to `uv.lock`
- Python version change
- Runner OS change

**Performance Metrics**:

- Cache hit rate: >80% for stable dependencies
- First run (cache miss): Full dependency installation
- Subsequent runs (cache hit): 50-70% faster dependency installation
- Cache performance reported in GitHub step summary

**Example output** (visible in step summary):

```text
### UV Cache Statistics
- Cache directory: /home/runner/.cache/uv
- Cache size: 245M
✅ Dependency installation completed (see timing in previous step)
```

### Pre-commit Environment Caching

**Implementation**:

- Explicit caching using `actions/cache@v6`
- Cache path: `~/.cache/pre-commit`
- Cache key includes OS, Python version, and `.pre-commit-config.yaml` hash

**Cache Key Structure**:

```text
precommit-${{ runner.os }}-py${{ inputs.python-version }}-${{ hashFiles('.pre-commit-config.yaml') }}
```

**Cache Invalidation Triggers**:

- Changes to `.pre-commit-config.yaml` (hook versions, configuration)
- Python version change (e.g., `3.11` → `3.12`)
- Runner OS change (unlikely in practice)

**Performance Metrics**:

- Cache hit rate: >80% for stable hook configurations
- First run (cache miss): Full pre-commit environment setup (~2-3 minutes)
- Subsequent runs (cache hit): ~10-15 seconds (80-90% reduction)
- Cache performance reported in GitHub step summary

**Example output** (visible in step summary):

```text
### Pre-commit Cache Statistics
- Cache location: ~/.cache/pre-commit
- Cache size: 180M
- Pre-commit version: 3.5.0
✅ Pre-commit environment ready (see timing in previous step)
```

### GitHub Actions Cache Behavior

**Storage Limits**:

- 10GB per repository
- 7-day eviction policy for unused caches
- Automatic cleanup of least-recently-used caches when limit reached

**Cache Scope**:

- Caches are branch-scoped with fallback to default branch
- Pull requests can use caches from base branch
- Different workflows share cache namespace

**Cache Restoration**:

- Automatic on every workflow run
- Restore keys allow partial cache matches
- Cache miss triggers full installation (expected on first run)

### Expected Performance Improvements

**Before Caching** (typical timing):

- Python Test Workflow: ~3-4 minutes
- Pre-commit Check Workflow: ~3-4 minutes
- Total CI time: ~6-8 minutes

**After Caching** (with cache hits):

- Python Test Workflow: ~1-2 minutes (50-60% reduction)
- Pre-commit Check Workflow: ~30-60 seconds (75-85% reduction)
- Total CI time: ~2-3 minutes (60-70% reduction)

**Note**: First run or after cache invalidation will take full time to populate cache.

### Verifying Cache Performance

**Check Step Summary**:

1. Navigate to workflow run in GitHub Actions
2. Click on job (e.g., "Run Test Suite" or "Run Pre-commit Hooks")
3. Scroll to bottom to view step summary
4. Look for "UV Cache Statistics" or "Pre-commit Cache Statistics"

**Verify Cache Hit**:

- Look for "Cache restored from key" in cache restore step
- Check timing of dependency installation steps (should be faster on cache hits)
- Review cache statistics in step summary

**Verify Cache Miss** (expected scenarios):

- First workflow run on new branch
- After updating `pyproject.toml`, `uv.lock`, or `.pre-commit-config.yaml`
- After changing Python version
- After 7 days of inactivity (cache evicted)

### Troubleshooting Cache Issues

**Cache not working (always missing)**:

1. Verify cache restore step in workflow logs
2. Check if lockfiles are committed (`uv.lock`, `.pre-commit-config.yaml`)
3. Ensure consistent Python version across runs
4. Check repository cache storage limit (Settings → Actions → Caches)

**Manually clearing caches**:

1. Go to repository Settings → Actions → Caches
2. Find caches with prefix `precommit-` or managed by `setup-uv`
3. Delete specific caches or all caches to force fresh installation
4. Next workflow run will repopulate cache

**Cache causing issues** (stale dependencies):

1. Update `pyproject.toml` or `uv.lock` to invalidate cache
2. Or manually delete cache (see above)
3. Cache will rebuild with fresh dependencies

**Common cache miss scenarios**:

**Expected** (cache should miss):

- First run on new branch
- After dependency file changes
- After Python version change
- After 7 days of inactivity

**Unexpected** (investigate if occurring):

- Every run on same branch with no changes
- After unrelated code changes
- Inconsistent cache hits/misses on identical commits

**Performance regression investigation**:

1. Check step summary for cache statistics
2. Compare timing of "Install dependencies" step across runs
3. Verify cache restore step shows "Cache restored from key" message
4. Check repository cache storage usage (may be hitting 10GB limit)

### Disabling Caching

Caching is enabled by default and strongly recommended. However, if needed:

**Disable UV caching** (not recommended):

- Cannot be disabled in reusable workflow without modification
- Fork workflow and remove `enable-cache: true` parameter

**Disable pre-commit caching** (not recommended):

- Cannot be disabled in reusable workflow without modification
- Fork workflow and remove cache step

**Note**: Disabling caching will increase CI time by 50-80%. Only disable if caching causes critical issues.

### Additional Resources

- [GitHub Actions Caching Documentation](https://docs.github.com/en/actions/using-workflows/caching-dependencies-to-speed-up-workflows)
- [astral-sh/setup-uv Documentation](https://github.com/astral-sh/setup-uv)
- [actions/cache Documentation](https://github.com/actions/cache)

## Workflow Templates

Templates appear in GitHub's "Actions" → "New workflow" interface.

### Python CI Template

**Template**: `workflow-templates/python-ci.yml`

Complete Python CI with tests, commit checks, and handoff verification.

### Shell CI Template

**Template**: `workflow-templates/shell-ci.yml`

Complete Shell CI with quality checks, commit format, and handoff verification.

## Document Templates

Centralized templates for project documentation, issues, PRs, and development guidelines.

**Location**: `docs/templates/`

### Available Templates

- **PRD-template.md** - Product Requirements Document
- **PDR-template.md** - Product Design & Requirements
- **session-handoff-template.md** - Session continuity documentation
- **github-issue-template.md** - GitHub issue with TDD checklist (consolidated)
- **github-issue-prd-template.md** - PRD-specific issue tracking
- **github-issue-pdr-template.md** - PDR-specific issue tracking
- **github-pr-template.md** - Pull request template with agent validation
- **github-commit-template.md** - Conventional commit message format
- **WRITING_STYLE.md** - Anti-AI writing guidelines

### Usage from Other Repositories

**Direct URLs** (for reference in CLAUDE.md files):

```markdown
- All templates: https://github.com/maxrantil/.github/tree/master/docs/templates
- PRD: https://github.com/maxrantil/.github/blob/master/docs/templates/PRD-template.md
- PDR: https://github.com/maxrantil/.github/blob/master/docs/templates/PDR-template.md
- Session Handoff: https://github.com/maxrantil/.github/blob/master/docs/templates/session-handoff-template.md
- Issue: https://github.com/maxrantil/.github/blob/master/docs/templates/github-issue-template.md
- PR: https://github.com/maxrantil/.github/blob/master/docs/templates/github-pr-template.md
- Writing Style: https://github.com/maxrantil/.github/blob/master/docs/templates/WRITING_STYLE.md
```

### TEMPLATE Command

In CLAUDE.md files across repositories, the **TEMPLATE command** allows quick template fetching:

```markdown
Doctor Hubert: "TEMPLATE PRD"
Claude: [Reads and displays PRD-template.md]
```

**Available commands:**

- `TEMPLATE PRD` → Product Requirements Document
- `TEMPLATE PDR` → Product Design & Requirements
- `TEMPLATE SESSION-HANDOFF` → Session handoff template
- `TEMPLATE ISSUE` → GitHub issue template
- `TEMPLATE PR` → Pull request template
- `TEMPLATE COMMIT` → Commit message template
- `TEMPLATE WRITING` → Anti-AI writing style guidelines

This enables Doctor Hubert to instantly retrieve templates without navigating GitHub URLs.

## Usage Examples

### Migrating Existing Repository

**Before** (project-specific workflow):

```yaml
# .github/workflows/ci.yml (in each repo)
name: CI
on:
  pull_request:
    branches: [master]
jobs:
  test:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-python@v5
        with:
          python-version: '3.11'
      - run: pip install -e ".[dev]"
      - run: pytest --cov
```

**After** (using reusable workflow):

```yaml
# .github/workflows/ci.yml (in each repo)
name: CI
on:
  pull_request:
    branches: [master]
jobs:
  test:
    uses: maxrantil/.github/.github/workflows/python-test-reusable.yml@master
    with:
      python-version: '3.11'
```

**Benefits**:

- Shorter, clearer workflows
- Updates propagate automatically
- Consistency across all projects

### Adding to New Repository

1. **Create workflow file** in your repo: `.github/workflows/ci.yml`
2. **Reference reusable workflows**:

```yaml
name: CI
on:
  pull_request:
    types: [opened, synchronize, reopened, ready_for_review]
    branches: [master]

jobs:
  test:
    uses: maxrantil/.github/.github/workflows/python-test-reusable.yml@master

  commit-format:
    uses: maxrantil/.github/.github/workflows/conventional-commit-check-reusable.yml@master

  session-handoff:
    uses: maxrantil/.github/.github/workflows/session-handoff-check-reusable.yml@master
```

3. **Customize inputs** as needed

## Repository Structure

```text
.github/
├── .github/
│   └── workflows/                  # Reusable workflows
│       ├── Phase 1: PR Validation
│       ├── python-test-reusable.yml
│       ├── shell-quality-reusable.yml
│       ├── conventional-commit-check-reusable.yml
│       ├── session-handoff-check-reusable.yml
│       ├── block-ai-attribution-reusable.yml
│       ├── pr-title-check-reusable.yml
│       ├── protect-master-reusable.yml
│       ├── pre-commit-check-reusable.yml
│       ├── commit-quality-check-reusable.yml
│       ├── Phase 2: Issue Validation
│       ├── issue-ai-attribution-check-reusable.yml
│       ├── issue-format-check-reusable.yml
│       ├── issue-prd-reminder-reusable.yml
│       └── issue-auto-label-reusable.yml
├── tests/                          # Workflow script and reference tests
├── workflow-templates/             # Templates for GitHub UI
│   ├── python-ci.yml
│   ├── python-ci.properties.json
│   ├── shell-ci.yml
│   └── shell-ci.properties.json
├── docs/
│   └── templates/                  # Centralized project templates
│       ├── PRD-template.md
│       ├── PDR-template.md
│       ├── session-handoff-template.md
│       ├── github-issue-template.md
│       ├── github-issue-prd-template.md
│       ├── github-issue-pdr-template.md
│       ├── github-pr-template.md
│       ├── github-commit-template.md
│       └── WRITING_STYLE.md
├── profile/
│   └── README.md                   # GitHub profile showcase
├── CLAUDE.md                       # Development guidelines
├── PDR-commit-cleanup-workflow-2025-10-10.md  # Phase 1 design doc
└── README.md                       # This file
```

## Versioning Strategy

**Current approach**: Reference `@master` for automatic updates.

**Pinned versions**: For stability, reference specific commits:

```yaml
uses: maxrantil/.github/.github/workflows/python-test-reusable.yml@abc1234
```

**Recommendation**: Use `@master` to get improvements automatically. Pin to commit SHA for critical production projects.

## Updating Workflows

**To update a reusable workflow**:

1. Clone this repository
2. Make changes to workflow files
3. Commit and push to `master`
4. All repositories using `@master` get updates on next workflow run

**Migration path for repositories**:

- No changes needed if using `@master`
- Update commit SHA if pinned to specific version

## Projects Using These Workflows

- [protonvpn-manager](https://github.com/maxrantil/protonvpn-manager)
- [vm-infra](https://github.com/maxrantil/vm-infra)
- [dotfiles](https://github.com/maxrantil/dotfiles)
- [project-templates](https://github.com/maxrantil/project-templates)

## Relationship to project-templates

**`.github`** (this repo):

- Centralized reusable workflows
- Single source of truth
- Updates propagate automatically
- For existing projects

**[project-templates](https://github.com/maxrantil/project-templates)**:

- Complete project starters
- Copy-paste approach
- For new projects
- Includes full directory structure

**Both have value**: Use `.github` for workflow updates across all repos. Use `project-templates` when starting new projects.

## Development Workflow

Per CLAUDE.md requirements:

1. **Feature branches** only (never commit to master)
2. **Conventional commits** (enforced by own workflows)
3. **Session handoff** after each change
4. **Test workflows** before merging

## Testing Workflow Changes

**CRITICAL**: All workflow changes MUST be tested before merging.

### Workflow Script Tests

```bash
uvx --with pyyaml pytest -v tests
```

CI runs these on every PR. Never put event text such as `${{ github.event.pull_request.title }}` or `${{ github.head_ref }}` inside `run:` or `script:`, because it can be executed as code. Pass it through `env:` and read it as `"$NAME"` in shell or `process.env.NAME` in `actions/github-script`. The test rejects every expression in a script that is not listed in `SAFE_EXPRESSION` in `tests/test_event_text.py`. Add one there only if its value cannot carry event text.

`tests/test_references.py` fails if a README or starter workflow refers to a missing workflow or file, passes an input the workflow does not have, or uses a branch other than `master`.

### Method 1: Local Testing with act (Optional - Quick Iteration)

```bash
# Install act (nektos/act)
brew install act  # macOS
# or: https://github.com/nektos/act#installation

# List available workflows
act -l

# Simulate pull_request event
act pull_request

# Test specific workflow
act -W .github/workflows/python-test-reusable.yml
```

**Limitations**: Some GitHub Actions features may not work identically in act.

### Method 2: Test Repository (Required Before Merge)

1. **Create test repository** or use existing project
2. **Add workflow** that uses modified reusable workflow:

```yaml
# .github/workflows/test-reusable.yml
name: Test Reusable Workflow
on: [push, pull_request]

jobs:
  test:
    uses: maxrantil/.github/.github/workflows/python-test-reusable.yml@your-branch-name
    with:
      python-version: '3.11'
```

3. **Push to test repository** and verify workflow runs successfully
4. **Test edge cases** with different input combinations
5. **Verify all jobs pass** and output is as expected

### Method 3: Gradual Rollout (For Breaking Changes)

1. Create new semantic version tag (e.g., `v2.0.0`)
2. Update **one** consuming repository to use new version
3. Validate thoroughly in real-world usage
4. Update other repositories once proven stable
5. Merge to `master` after validation, which updates every caller that uses `@master`

### Pre-Merge Checklist

- [ ] Workflow tested in real repository (not just locally)
- [ ] Edge cases validated (different inputs, failure modes)
- [ ] Documentation updated (README, input descriptions)
- [ ] Breaking changes documented with migration guide
- [ ] Session handoff created per CLAUDE.md requirements

## Contributing

1. Create feature branch: `feat/improve-python-workflow`
2. Make changes to workflows
3. **Test in sandbox repository** (see Testing section above)
4. Update README.md with any new inputs or behavior changes
5. Create PR with session handoff documentation
6. Merge to master after validation

## License

Same as individual projects (varies by repository).

## Questions?

Check the [project-templates README](https://github.com/maxrantil/project-templates) for more context on the overall workflow philosophy.
