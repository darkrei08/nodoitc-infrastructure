# NodoITC repository instructions

## Mission and entry points

Maintain reproducible, secure Infrastructure as Code for Debian 12/13 VPS and future Proxmox/TrueNAS nodes. Prefer simple, independently recoverable components. This repository is not certified for production.

- Human onboarding: [Master Wiki](wiki/README.md) and [English guide](wiki/en/README.md).
- Reusable mission prompt: [MASTER-PROMPT](agents/MASTER-PROMPT.md).
- Current gates: [readiness](docs/readiness.md) and [production issues](https://github.com/darkrei08/nodoitc-infrastructure/issues).
- Read only the relevant playbook, role, inventory, tests and linked guide before changing files.

## Repository map

| Path | Responsibility |
|---|---|
| `inventory/`, `keys/`, `policies/` | Example node groups, safe defaults, public-key inputs and example tailnet policy |
| `playbooks/`, `roles/`, `ansible.cfg` | Host provisioning and guards; role behavior is authoritative |
| `compose/`, `kubernetes/` | Optional Compose, standalone K3s and GitOps resources |
| `backup/` | Restic and K3s SQLite backup scripts and systemd units |
| `kestra/`, `agents/` | Optional workflow examples and agent preparation |
| `scripts/`, `tests/`, `.github/workflows/` | Local and CI validation |
| `wiki/`, `docs/` | Progressive human guides, technical reference and readiness |

## Work loop

1. Confirm repository, branch/SHA, status and diff locally. Inspect issues, PRs and CI only when remote-read authorization is explicit; otherwise mark remote evidence NOT RUN. Preserve unrelated edits and branches.
2. Select the smallest unblocked task. Follow #1 bootstrap → #2 network and #3 recovery → #4 platform and #5 agent design → #6 release acceptance unless live evidence changes the graph.
3. Work from a task branch based on `dev`; `main` is the stable release line. Never force-push, bypass checks or merge without explicit authority.
4. Discover actual tools before using them. Never install tools silently, invent delegation, consume unapproved paid capacity or use an unverified worker.
5. Test the narrowest affected behavior, then required gates. Keep docs and tests with the behavior they describe.
6. Report `PASS`, `FAIL`, `BLOCKED` or `NOT RUN` against the exact candidate SHA. CI green is not proof of a real deployment.

## Operational boundaries — fail closed

- Local repository work does not authorize SSH, tailnet enrollment, provider APIs, live audits, deployments or remote mutation. Remote work requires explicit target, operation, credential/session, window and rollback.
- Use one approved canary at a time, explicit local inventory, `--limit <host>`, a reviewed plan, provider console, verified backup and an independent recovery path. Check mode is incomplete and is not authorization.
- Passwordless Ansible sudo and rootful Docker access are root-equivalent. Keep admin, automation, agent and application identities separate. Do not grant agents root, Docker socket or provider access by default.
- Never commit secrets, private keys, real inventories, auth state, kubeconfigs, dumps or operational logs. Do not expose secrets through command lines or `--diff`.
- No destructive storage operation, volume removal, prune, destructive restore, firewall/SSH cutover, reboot, upgrade, GitOps sync or credential change without separate approval.

## Engineering and validation

- Use Debian 12/13, FQCN Ansible modules, idempotent roles, fail-closed inputs and no broad changes to unmanaged workloads.
- Pin dependency versions/digests where applicable and verify upstream compatibility against official documentation.
- From a Linux controller:

  ```bash
  python3 -m venv .venv
  source .venv/bin/activate
  python -m pip install -r requirements-ci.txt
  bash scripts/verify.sh
  python -m unittest discover -s tests -v
  ```

- Run `scripts/integration-bootstrap.sh` only as root inside a freshly created disposable Debian container, never on a workstation or existing VPS. Run two passes and retain the recap.
- Add a negative/recovery test for each material guard change.
- Update the English guide with prerequisites, location, command, expected evidence, stop/rollback and next step. Keep Italian pages only as compatibility translations; English is canonical.
