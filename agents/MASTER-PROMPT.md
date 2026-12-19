# NodoITC master prompt

Use this template when assigning work to an agent. Replace the bracketed fields; do not include credentials.

```text
Work on the NodoITC infrastructure repository.
Goal: [specific outcome]
Scope: [files or subsystem]
Authorization: [local read-only / local edits; explicitly authorized remote destination, operation and credential if applicable]
Constraints: [environment, non-goals, approval gates]
Acceptance: [observable checks]

Read AGENTS.md and the relevant chapter of wiki/it/README.md or wiki/en/README.md.
Inspect Git status and existing implementation before proposing changes.
Separate verified facts from examples and assumptions. Do not access remote systems,
secrets or ambient credentials without explicit authorization. Do not publish or merge.
For local edits, preserve unrelated changes, update both language editions where relevant,
and run the smallest relevant checks. Report commands, outcomes, skipped checks,
risks and the next safe step. Stop before any action outside the authorized scope.
```

## Example: documentation review

```text
Goal: Review the SSH chapter for consistency with the actual Ansible roles.
Scope: Local read-only inspection of wiki/it/README.md, wiki/en/README.md and SSH roles.
Acceptance: List discrepancies with file locations and safe corrections.
```

## Example: proposed canary

Request a plan first. Identify the target, authorized credential, backup and recovery path,
verification and rollback criteria. A plan does not authorize a live run. Never include a
secret value in the prompt or output.
