# Phase 6 — Distributed AI and orchestration

[Index](README.md) · [Back: platform](06-platform.md) · [Italiano](../it/07-distributed-ai.md) · [Next: release](08-release.md)

**Status:** design and optional preparation; Herdr, Pi, CLIProxyAPI and
multi-host operation are not installed or verified by this repository.
Tracking issue: [#5](https://github.com/darkrei08/nodoitc-infrastructure/issues/5).

## 1. Separate responsibilities

| Plane | Proposed responsibility |
|---|---|
| Git | Code origin, PRs, branches/worktrees and durable issue state |
| Ansible | Idempotent Debian node configuration, access and services |
| Kestra | Reviewed and approved operations (audit, maintenance, recovery) |
| Herdr Core + Pi | Repository workspaces, tasks, sessions and delegation on available nodes |
| CLIProxyAPI | Provider routing and separately validated auth/quota state |
| Proxmox/TrueNAS | Compute/storage and backup, not default shared .git workspaces |

## 2. Define a lab

- Measure availability, WAN latency, CPU/RAM/disk and network needs for
  each VPS, Proxmox and Windows/WSL desktop. Keep local-file projects on
  their owning nodes.
- Test one local clone per repository on each approved worker, worktrees
  for parallel work, commit/push handoffs and recovery from remote.
  Do not share .git directories or live sessions across WAN filesystems.
- Separate coordinator/worker, Git and proxy credentials; no sudo or Docker
  socket for AI workers. Record observed capabilities in
  [capabilities.example.yml](../../agents/capabilities.example.yml).
- Before replicating CLIProxyAPI, prove auth, refresh, usage deduplication,
  shared pool and failover semantics; do not assume a shared DB resolves
  concurrency, quotas or single points of failure.
- Define node/provider outage, contention, timeout and session recovery
  behavior; test closure of only owned completed child workspaces.
  No fallback to unauthorized paid capacity.

## 3. Evaluate the existing components

[agent_host](../../roles/agent_host/tasks/main.yml) provisions only a
system account without login/sudo and a private directory; it does not
install workers or proxies. [Kestra examples](../../docs/kestra.md) are not
active flows. See [AI operations](../../docs/ai-operations.md) for bounded
preparation and [AGENTS.md](../../AGENTS.md) for the repository contract.

**Gate:** an ADR covering topology, credentials, isolation, repository/session
ownership, measurements and failure/recovery tests; #5 also requires #2
and #3. No hypothetical live deployment. [Continue to release](08-release.md).
