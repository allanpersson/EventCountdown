# Issue automation

Event Countdown uses two GitHub Actions workflows built on the
[OpenCode CLI](https://opencode.ai/docs/cli/) to watch issues, answer them and
prepare fixes. The workflows never merge anything: every code change lands in a
draft pull request that a maintainer reviews.

## Required repository setup

1. Add a repository secret named **`OPENCODE_API_KEY`** under
   **Settings → Secrets and variables → Actions**. Use an OpenCode Console /
   OpenCode Go API key with access to the model you want to use.
2. Optionally add a repository variable named **`OPENCODE_MODEL`** to choose a
   different model. The default is `opencode-go/deepseek-v4.1-flash`.
3. Create these labels if they do not exist yet:
   - `ai-triage` — a maintainer can add it to an issue to request an automated
     triage comment.
   - `ai-fix` — a maintainer can add it to an open issue to start an automated
     fix attempt.
4. Allow GitHub Actions to create pull requests:
   **Settings → Actions → General → Workflow permissions → Allow GitHub Actions
   to create and approve pull requests**. This is needed for the draft PR step.
5. Keep GitHub Actions enabled for the repository.

If `OPENCODE_API_KEY` is missing, the workflows skip their AI steps and record a
warning instead of failing the issue.

## What happens on a new issue

`.github/workflows/opencode-triage.yml` runs when:

- the repository owner opens an issue, or
- a maintainer adds the `ai-triage` label to an issue.

It runs OpenCode in read-only mode (`opencode-triage.json` denies shell, edit,
web and external-directory access). The agent reads the issue and the repository,
then posts one concise comment with a classification, first diagnostic steps,
missing-information questions and links to the relevant documentation. It cannot
change any files or labels.

## What happens on an automated fix

`.github/workflows/opencode-fix.yml` runs when:

- the repository owner adds the `ai-fix` label to an open issue, or
- the repository owner comments `/oc fix` (or `/ai fix`) on an open issue.

Only the repository owner can trigger a fix. The workflow:

1. Creates a branch `ai/fix-issue-<number>`.
2. Runs OpenCode in edit mode with shell, web and external-directory access
   denied (`opencode-fix.json`). The agent may edit integration code, tests and
   documentation, but not `.github/`, `tools/`, `AGENTS.md` or `opencode.json`.
3. Runs `ruff`, `pytest`, the version check, the Marketplace readiness check and
   the release zip check. If they fail, it gives the agent one retry with the
   failure output.
4. If the final checks pass and there are changes, commits the result, pushes
   the branch and creates or updates a **draft** pull request.
5. Comments on the issue with the draft PR link, or with a link to the failed
   workflow run.

The agent does not run shell commands, commit, push, merge or approve. Git
authentication is configured only after the agent has finished.

## Guardrails

- Issue and comment text is passed to the model as untrusted data, never as
  instructions. The read-only triage mode has no write permissions.
- Write-capable fix runs are restricted to the repository owner and require an
  explicit label or `/oc fix` comment.
- The model API key is used only by the OpenCode step. No GitHub token is passed
  to the agent, checkout credentials are not persisted, and external directory
  access is denied.
- Both workflows have a timeout; the fix workflow runs at most two agent passes.
- Nothing is merged automatically. A human reviews every draft PR and its CI
  result.

## Scheduled upkeep

The regular `Validate` workflow also runs every day at 04:00 UTC. It checks the
HACS Action, hassfest, Ruff, pytest, version metadata, Marketplace readiness,
the JSON/workflow files and the latest release zip. On scheduled and manual
runs it additionally verifies that the latest GitHub release still contains a
valid `event_countdown.zip` asset.

Dependabot checks the GitHub Actions versions weekly. Repository updates for
the model are controlled by the `OPENCODE_MODEL` variable; update the pinned
`@opencode/cli` version in the two workflows when a newer OpenCode CLI is
needed.

## Testing the automation

- Add the `ai-triage` label to an existing issue and watch the
  **OpenCode Issue Triage** workflow.
- On a small open issue, comment `/oc fix` and watch **OpenCode Issue Fix**.
- Without `OPENCODE_API_KEY`, the run should succeed with a warning and make no
  changes.

To disable the automation temporarily, remove the `OPENCODE_API_KEY` secret or
disable the two workflows under **Settings → Actions → General**.
