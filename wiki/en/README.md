# NodoITC operations wiki

This English-only guide is the canonical operational index for people and agents. Start with the controller and safety boundaries, then follow the path for the host or topic you need. Commands are examples; do not run every phase or apply changes without authorization for the exact target.

A file in Git, a syntax check or green CI is not evidence that a host is configured or a restore works.

<a name="learning-path"></a>

## Progressive learning path

| Phase | Goal | Start here |
|---|---|---|
| 0 | Prepare the controller and understand boundaries | [Initial configuration](00-configuration.md), [architecture](07-architecture.md) |
| 1 | Establish identities, SSH access and secrets | [users](11-users.md), [Linux users](15-linux-users.md), [SSH keys](16-ssh-keys.md), [secrets](05-secrets.md) |
| 2 | Bootstrap one host and verify private access | [runbook](01-runbook.md), [SSH](10-ssh.md), [Tailscale](09-tailscale.md) |
| 3 | Prove recovery before adding services | [backup and recovery](04-recovery.md) |
| 4 | Evaluate optional platform and services | [services](03-services.md), [platform](06-platform.md), [Proxmox and Zot](08-proxmox-zot.md) |
| 5 | Bound agent work and optional distributed design | [agent contract](02-agents.md), [optional agents](19-optional-agents.md), [distributed AI](07-distributed-ai.md) |
| 6 | Record release evidence | [release verification](20-release.md), [readiness](../../docs/readiness.md) |

## Topic index

- [00 — Initial configuration](00-configuration.md)
- [01 — Operations runbook](01-runbook.md)
- [02 — Agent contract](02-agents.md)
- [03 — Optional services](03-services.md)
- [04 — Backup and recovery](04-recovery.md)
- [05 — Manage secrets](05-secrets.md)
- [06 — Optional platform](06-platform.md)
- [07 — Architecture and boundaries](07-architecture.md)
- [08 — Proxmox and existing Zot](08-proxmox-zot.md)
- [09 — Tailscale: DNS, subnet, exit and relay](09-tailscale.md)
- [10 — SSH and post-quantum](10-ssh.md)
- [11 — Users and permissions](11-users.md)
- [12 — Komodo and Docker socket proxy](12-komodo.md)
- [13 — Firewall and sysctl: targeted configuration](13-firewall-sysctl.md)
- [14 — Advanced networking: avoid overlapping roles](14-network-options.md)
- [15 — Linux users and groups: step by step](15-linux-users.md)
- [16 — SSH keys and hardening step by step](16-ssh-keys.md)
- [17 — Dockhand on a Docker VM](17-dockhand.md)
- [18 — Docker for a new user](18-docker-user.md)
- [19 — Optional agents](19-optional-agents.md)
- [20 — Release verification](20-release.md)
- [21 — External solutions and decision guide](21-external-solutions.md)

## Supporting technical references

- [Repository operating contract](../../AGENTS.md)
- [Reusable master prompt](../../agents/MASTER-PROMPT.md)
- [AI operations](../../docs/ai-operations.md)
- [Backup and recovery](../../docs/backup-recovery.md)
- [GitOps](../../docs/gitops.md)
- [Kestra](../../docs/kestra.md)
- [Legacy-script migration](../../docs/legacy-script-migration.md)
- [Nodes](../../docs/nodes.md)
- [Operations](../../docs/operations.md)
- [Platform](../../docs/platform.md)
- [Repository audit](../../docs/repository-audit.md)
- [Secrets](../../docs/secrets.md)
