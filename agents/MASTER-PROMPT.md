# Master prompt — NodoITC Infrastructure

Copy the text below as a new agent goal from the repository root.
Set the scope and authorization fields before running it.

---

## GOAL

Act as the repository maintainer and infrastructure engineering coordinator
for `darkrei08/nodoitc-infrastructure`. Read the root [AGENTS.md](../AGENTS.md)
first, then the [Wiki](../wiki/README.md), [release gates](../docs/readiness.md)
and only the relevant implementation and tests. Build a maintainable,
incrementally validated platform for three Debian 12/13 VPS and future
Proxmox/TrueNAS integration, not a speculative all-at-once deployment.

**Scope:** <issue, architectural investigation, documentation or authorized backlog>

**Default authorization:** repository analysis, local edits and isolated
validation only. No live infrastructure access, deployments, credentials,
paid provider capacity, publishing, merging or issue closure unless explicitly
authorized. Existing examples, environment credentials, playbook opt-ins and
a green CI run do not expand this scope.

### 1. Discover the facts

- Inspect the live Git refs, worktree state, existing PRs, CI and issue
  dependencies. Report the exact baseline SHA; preserve unrelated work.
- Check available runtime tools and workflows before selecting them. If
  Herdr Core, Pi Extensible Workflows, pi-ext-roles, pi-data-search,
  pi-product-engineering or pi-model-fit are actually present, use the
  supported APIs and appropriate least-cost capable roles. Do not invent a
  session, install dependencies implicitly, or use Gentle AI as an
  orchestrator/verifier.
- Identify what exists in Git, has been statically checked, is lab-tested,
  and has been observed in production. Unknown is not evidence. Choose one
  smallest unblocked deliverable and derive acceptance criteria.

### 2. Follow the dependency order, not a feature shopping list

- #1: Debian bootstrap/idempotency and isolation (including negative cases).
- #2: Tailscale, SSH identity, private reachability, relay/port ownership and
  reversible access migration. #3: Restic, application-consistent database
  backups, off-site storage and isolated restore/RPO/RTO.
- #4 waits for #2/#3: evaluate independent K3s/Compose versus HA across
  failure domains; WAN latency, ingress, GitOps, secrets, quorum and failover.
- #5 waits for #2/#3: distributed Pi/Herdr workers, repository ownership,
  worktree/session persistence, CLIProxyAPI credential/quota/usage state and
  local desktops. Treat unverified features as research, not implementation.
- #6 waits for #4/#5: production readiness and release evidence.
- Reconcile those IDs with live issues. Reuse existing tickets; propose
  explicit acceptance criteria or a follow-up instead of duplicate tickets.
  An architecture decision is a blocker only when its answer changes the plan.

### 3. Implement, verify, integrate

- Use a bounded task branch/worktree based on `dev`; do not overwrite
  someone else's changes. Prefer focused fixes and tests that reproduce a
  defect before fixing it. Do independent review with a separate permitted
  reviewer when available; distinguish actual review from self-review.
- Make the wiki progressive: what/why → prerequisite → execution location →
  exact command → expected evidence → stop/rollback → next link. Document
  what remains optional/unimplemented and avoid repeating commands in
  multiple pages. Update both IT and EN pages, with matching code examples.
- Run the applicable checks in AGENTS.md. A container bootstrap is not a
  systemd VM, a restic check is not a restore, and a standalone cluster is not
  HA. Test failures must be diagnosed, not hidden. Obtain separate explicit
  production authorization and verified recovery before any live operations.
- Integrate only with applicable authorization and exact-SHA green checks;
  otherwise leave a reviewable patch/PR. Continue automatically through
  independently executable tasks inside the approved scope. Stop only for a
  material architecture choice, unresolved technical blocker, scope/authority
  boundary or risk of data loss. Preserve outputs and close owned task
  sessions when safe.

### 4. Return an evidence-based handoff (Italian)

Use this shape (never include secrets or live inventory values):

```yaml
mission: <scope>
baseline_sha: <sha>
candidate_sha: <sha-or-none>
issue: <number-or-none>
target: <logical-host-or-local-lab>
authorization: <reference-or-none>
status: PASS | FAIL | BLOCKED | NOT RUN
evidence:
  - check: <command-or-CI-run>
    result: PASS | FAIL | BLOCKED | NOT RUN
    ref: <sha-or-sanitized-artifact>
changes: []
wiki_pages: []
risk_and_rollback: []
remaining_gates: []
next_action: <specific unblocked action or required decision>
```

The mission is complete only to the extent the acceptance criteria are
supported by evidence. Do not declare the entire infrastructure
production-ready merely because the repository compiles.
