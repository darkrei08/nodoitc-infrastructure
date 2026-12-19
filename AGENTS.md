# NodoITC — repository instructions

## Mission and entry points

Maintain reproducible, secure Infrastructure as Code for Debian 12/13 VPS
and future Proxmox/TrueNAS nodes. Prefer simple, independently recoverable
components. This repository is not yet certified for production.

- Human onboarding: [Wiki](wiki/README.md) ([Italiano](wiki/it/README.md), [English](wiki/en/README.md)).
- Reusable mission prompt: [MASTER-PROMPT](agents/MASTER-PROMPT.md).
- Current gates: [readiness](docs/readiness.md), [production issues](https://github.com/darkrei08/nodoitc-infrastructure/issues).
- Read the relevant playbook, role, inventory, tests and linked runbook before
  proposing changes. Do not load the entire wiki indiscriminately.
- Use Italian for operator-facing reports and maintain Italian/English wiki parity.
  Code, identifiers, commits and PR descriptions may use English.

## Repository map

| Path | Responsibility |
|---|---|
| `inventory/`, `keys/`, `policies/` | Example node groups, safe defaults, public-key inputs and example tailnet policy |
| `playbooks/`, `roles/`, `ansible.cfg` | Host provisioning and guards; role behavior is authoritative |
| `compose/`, `kubernetes/` | Optional Compose, independent K3s and GitOps resources |
| `backup/` | Restic and K3s SQLite backup scripts and systemd units |
| `kestra/`, `agents/` | Optional operational workflow examples and agent preparation |
| `scripts/`, `tests/`, `.github/workflows/` | Local/CI validation; disposable integration tests |
| `wiki/`, `docs/` | Progressive human guides; technical reference and readiness |

## Work loop

1. Confirm repo, scope, current branch/SHA, status, diff, existing worktrees,
   issues, PRs and check results. Preserve unrelated edits and branches.
2. Select the smallest unblocked task; reconcile live dependencies and evidence.
   Follow #1 → #2/#3 → #4/#5 → #6 unless the issue graph changes; independent
   docs/testing improvements need not wait for production gates.
3. Work in a task branch/worktree based on current `dev`; `main` is the
   stable release line. Never force-push, bypass checks, merge, publish or close
   issues without applicable authority. Advance automatically to the next
   unblocked task **within the authorized scope**; do not request approval
   for every local read, edit or safe verification.
4. Discover actual tools and capabilities before using them. Prefer existing
   Herdr Core/Pi, Pi Extensible Workflows, pi-ext-roles, pi-data-search,
   pi-product-engineering and pi-model-fit when installed and relevant.
   Use native workflow delegation/review only if available and permitted;
   never install tools silently, invent delegation, consume unapproved paid
   capacity, or use Gentle AI as orchestrator/verifier. Close only your own
   completed child sessions/worktrees, after preserving evidence.
5. Test the narrowest affected behavior first, then the required gates.
   Keep commits small, explain why, update docs and tests in the same change.
6. Reconcile CI/results against the exact candidate SHA; report
   PASS / FAIL / BLOCKED / NOT RUN, remaining risks and next action.
   CI green is not proof of a real deployment; never mark production ready
   without the relevant runtime evidence.

## Operational boundaries — fail closed

- Repository work (read/edit/test offline) does not authorize SSH, tailnet
  enrollment, provider API calls, live audits, deployments or remote mutation.
  Obtain explicit approval specifying target, operation, credentials, window
  and rollback before any production access, even read-only. Example commands
  and `confirm_*=true` are not authorization.
- For a real change, one approved canary at a time; use explicit local
  inventory, `--limit <host>`, reviewed plan, provider console, verified backup
  and a tested independent access path. Treat check mode as incomplete and
  sometimes network-active. Stop on failure or unexpected state; do not retry
  blindly. Do not close public SSH before verified private and recovery access.
- `ansible` passwordless sudo and Docker access are root-equivalent. Keep
  admin, automation, agent and application identities separate. No agents
  get root, Docker socket, automation keys, provider or tailnet admin rights
  just because they can edit Git. Never fabricate ownership markers or
  weaken host-key checking/ACLs/guards to make a task pass.
- Never commit secrets, keys (including local public-key inputs), real local
  inventories, auth state, kubeconfigs, dumps or operational logs. Use
  approved secret stores, protected files and `no_log` where necessary; do
  not print sensitive debug, inject secrets in command lines, or expose them
  through `--diff`. Revoke and rotate at the source if exposed.
- No destructive storage operation, volume removal, prune, destructive
  database restore, firewall/SSH cutover, reboot, upgrade, GitOps automatic
  sync, production credential change or migration without separate approval.
  Production state must be read from approved observations, not guessed.

## Engineering and validation

- Use Debian 12/13, repository requirements, FQCN Ansible modules, idempotent
  roles, fail-closed inputs and no broad changes to existing unmanaged
  workloads. Keep the example inventories usable for syntax checks only.
- Pin dependency versions/digests where applicable, verify upstream compatibility
  against official documentation, and test config/rollback with synthetic data.
  Do not assume one distributed WAN cluster, shared auth/quota, or failover
  works; require measurements and a decision record.
- Local Linux controller from repo root:

  ```bash
  python3 -m venv .venv
  source .venv/bin/activate
  python -m pip install -r requirements-ci.txt
  bash scripts/verify.sh
  # Additional CI checks when available:
  shellcheck scripts/*.sh backup/*.sh
  kubectl kustomize kubernetes/clusters/standalone >/dev/null
  ```

- `scripts/integration-bootstrap.sh` creates system users and sudoers:
  run only as root inside a freshly created, disposable Debian container
  (as CI does), never on a workstation or existing VPS. Run two passes and
  retain the recap. For systemd/network/restore behavior use isolated VMs or
  dedicated approved labs; syntax is not integration testing.
- Add a negative/recovery test for each material guard change. Use
  `python3 -m unittest discover -s tests -v` for repository/doc contracts.
- Update the matching IT/EN wiki step with prerequisites, location, exact
  commands (safe placeholders), expected result, failure/rollback, next step
  and issue/evidence. Keep `docs/` for component detail, not a second start
  guide. Do not edit the native GitHub Wiki as a competing source of truth.
