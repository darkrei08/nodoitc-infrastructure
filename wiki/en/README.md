# NodoITC operations wiki

[Master Wiki](../README.md) · [Italiano](../it/README.md)

## Progressive path

Follow the order below. An exit gate is the requirement for moving forward,
not a statement of current readiness. Every remote operation, including
an audit, requires explicit authorization.

| Phase | Learn and do | Exit gate |
|---|---|---|
| 0 | [Controller and lab](00-configuration.md): checkout, Python environment, local inventories | Local and lab checks; [#1](https://github.com/darkrei08/nodoitc-infrastructure/issues/1) |
| 1 | [Identities and secrets](05-secrets.md): distinct keys, Vault, recovery | Protected local inputs, verified fingerprint, console and initial backup |
| 2 | [Canary and private network](01-runbook.md): bootstrap, baseline, Tailscale, relay | Private SSH and recovery verified; [#1](https://github.com/darkrei08/nodoitc-infrastructure/issues/1), [#2](https://github.com/darkrei08/nodoitc-infrastructure/issues/2) |
| 3 | [Backup and restore](04-recovery.md): Restic and application data | Isolated restore, measured RPO/RTO; [#3](https://github.com/darkrei08/nodoitc-infrastructure/issues/3) |
| 4 | [Service selection](03-services.md): Docker/Compose or independent K3s | Approved port, disk, consistency and ownership plan |
| 5 | [Platform](06-platform.md): Traefik, Zot, K3s, GitOps | Compatibility, storage and endpoint checks; [#4](https://github.com/darkrei08/nodoitc-infrastructure/issues/4) |
| 6 | [Distributed AI and orchestration](07-distributed-ai.md): Herdr/Pi, proxy, Kestra, desktops | Contracts and lab tests; [#5](https://github.com/darkrei08/nodoitc-infrastructure/issues/5) |
| 7 | [Release acceptance](08-release.md): evidence, canary and rollout | Applicable gates verified; [#6](https://github.com/darkrei08/nodoitc-infrastructure/issues/6) |

Backup lab preparation (#3) can proceed alongside networking (#2) after
#1; #4 and #5 depend on both. Install optional components only when needed.

## Quick paths

- Agent: [contract](02-agents.md) → [AGENTS.md](../../AGENTS.md) → [master prompt](../../agents/MASTER-PROMPT.md).
- Access incident/rollback: [technical runbook](../../docs/operations.md).
- Actual status: [readiness](../../docs/readiness.md) and [open issues](https://github.com/darkrei08/nodoitc-infrastructure/issues).
- Existing components: [script migration](../../docs/legacy-script-migration.md).

**Start:** [phase 0 — configuration](00-configuration.md).
