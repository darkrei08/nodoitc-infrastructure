# Release readiness

This repository is an IaC foundation and is **not certified for production**. No real VPS was modified during the documentation work. Documentation, syntax checks and CI are not runtime evidence.

Acceptance path: [English release chapter](../wiki/en/20-release.md), [repository audit](repository-audit.md), and [live issues](https://github.com/darkrei08/nodoitc-infrastructure/issues).

| Area | Current evidence | Still required |
|---|---|---|
| Bootstrap and baseline | Guarded playbooks; CI bootstrap twice in Debian 12/13 containers | Negative cases and systemd VM/canary with provider console |
| Tailscale | Installation and opt-in relay playbooks | Enrollment, policy, UDP reachability and private access |
| SSH and firewall | Manual procedures and documented boundaries | Per-host review and recovery test |
| Docker, Traefik, Zot | Opt-in configuration and guidance | TLS, ports, auth, persistence and real workloads |
| K3s | Opt-in standalone installation | Restore, networking and workload compatibility; HA decision |
| GitOps and HA | Argo CD examples; HA not implemented | SSO, sync, quorum, failure-domain and failover tests |
| Backup | Restic and SQLite snapshot examples | Isolated restore, database consistency, off-site replication and RPO/RTO |
| Kestra | Example workflows | Isolated execution and credential handling |
| Agents | Account preparation and capability example | Herdr/Pi/CLIProxyAPI compatibility and multi-host tests |
| Proxmox and TrueNAS | Operational guidance | Inventory, permissions and storage/recovery tests |
| GitOps for Compose | Doco-CD and Komodo are optional, not installed candidates | Select one owner per stack; verify orphan/deletion settings, secret persistence, version pins, isolated restore and rollback |
| CI runners | `.github/workflows/validate.yml` uses GitHub-hosted `ubuntu-24.04` for validation; no deployment job is defined here | `runner-images` documents hosted VM image contents, not a ready self-hosted runner; any self-hosting needs its own threat model, isolation and patch process |

Before release, prove idempotency, backup and isolated restore, emergency access, monitoring and explicit approval for each node. A green CI run does not certify any VPS.

## References reviewed

- [Ansible Vault](https://docs.ansible.com/projects/ansible/latest/vault_guide/vault.html)
- [Tailscale peer relays](https://tailscale.com/docs/features/peer-relay)
- [Docker Engine on Debian](https://docs.docker.com/engine/install/debian/)
- [K3s embedded etcd](https://docs.k3s.io/datastore/ha-embedded)
- [GitHub runner images](https://github.com/actions/runner-images)
- [agent-readiness](https://github.com/deboste/agent-readiness)
- [Doco-CD](https://doco.cd/)
- [Komodo](https://komo.do/docs)
- [Kompose](https://kompose.io/)
