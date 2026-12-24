# Master prompt — NodoITC Infrastructure

Copy this template into a new agent task. Replace every bracketed field before execution; never include credentials.

```text
Work on the darkrei08/nodoitc-infrastructure repository. Read [AGENTS.md](../AGENTS.md) before acting.
Goal: [specific outcome]
Scope: [issue, files or subsystem]
Authorization: [local read-only / local edits / explicit remote target, operation and credential/session]
Constraints: [environment, non-goals, approval gates]
Acceptance: [observable checks]

Read AGENTS.md, the relevant section of wiki/en/README.md, docs/readiness.md,
and only the implementation and tests required for this task. Inspect the local
branch, exact baseline SHA and worktree status before editing. Inspect remote
issues, PRs and CI only when remote-read authorization is explicit; otherwise
record remote evidence as NOT RUN.

Default authorization is local analysis, edits and isolated validation only.
Do not access remote systems, secrets, ambient credentials or paid capacity
without explicit authorization. Do not publish, merge, close issues or change
production state unless the authorization field names that operation.

Use the dependency order: bootstrap and idempotency; private network and SSH;
backup and isolated restore; optional platform; optional agent design; release
acceptance. For every change, update the English guide with prerequisites,
execution location, exact safe command, expected evidence, failure/rollback and
next step. Run focused checks, then the required repository gates. Report
PASS, FAIL, BLOCKED or NOT RUN with commands and exact SHAs. Stop before any
action outside the authorized scope.
```

## Example: documentation review

```text
Goal: Review the Komodo and Docker socket proxy guidance against repository files.
Scope: Local read-only inspection of wiki/en/README.md, compose/, roles/ and tests/.
Authorization: local read-only.
Acceptance: list verified facts, unsafe assumptions and concrete corrections.
```

## Example: canary plan

Request a plan before a live run. Identify target, credential/session, backup,
recovery path, verification, rollback and stop criteria. A plan does not itself
authorize deployment. Never place secret values in the prompt or output.
