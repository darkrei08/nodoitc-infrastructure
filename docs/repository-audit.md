# Repository audit — documentation baseline

This audit records repository evidence only. Re-read branch state, CI and live issue dependencies for every mission. No VPS access or runtime deployment is implied.

## Governance improvements

| Finding | Resolution |
|---|---|
| Agent instructions were only in the wiki | Root `AGENTS.md` and reusable `agents/MASTER-PROMPT.md` are now entry points |
| Guides overlapped and were hard to navigate | The English unified guide has a progressive learning path and stable chapter anchors |
| Private networking was presented before its prerequisites | The order is controller → identities/secrets → canary → network → restore → optional platform |
| Examples could be mistaken for deployed state | Readiness tables distinguish implemented, optional, unverified and runtime evidence |
| Native GitHub Wiki could drift | `wiki/GITHUB-WIKI.md` makes the repository guide canonical and the native wiki optional |
| Broad firewall and Docker access could be unsafe | The guide requires least privilege, canary scope, recovery access and explicit approval |

## Verification backlog

| Priority | Existing evidence | Next proof |
|---|---|---|
| P0 bootstrap | CI runs bootstrap twice in Debian 12/13 containers and tests guards | Negative cases and a systemd VM with real idempotency evidence |
| P0 network | Tailscale install and relay opt-in roles | Lab traffic, grants, firewall and reversible SSH migration |
| P0 recovery | Restic and SQLite snapshot examples | Isolated restore, database consistency, off-site target and RPO/RTO |
| P1 platform | Compose, standalone K3s and Argo CD examples | TLS/registry, pinned images, upgrade/restore and a measured HA decision |
| P1 agents | `agent_host` preparation and Kestra examples | Official compatibility, storage/concurrency, session recovery and non-root runner tests |
| P2 release | Readiness table and CI | Runtime evidence for every selected gate and approved canary |

## External solution assessment

- **GitHub `runner-images`** publishes images used by GitHub-hosted runners. It is a reference for package baselines; images change weekly and builds are not guaranteed reproducible or idempotent, so it is not a ready-made self-hosted runner image. A self-hosted runner needs its own build, patching, isolation and ephemeral-registration policy.
- **`agent-readiness`** is an open-source repository-readiness skill with Audit, Explain, Plan, Fix and Compare modes. Use Audit or Explain for read-only evidence; never treat its score as infrastructure security certification.
- **Doco-CD** is a lightweight GitOps option for Compose, Docker Context multi-host deployments and Swarm that watches Git or OCI configuration and redeploys. Its default Docker socket access gives broad host control; it does not replace host hardening or Ansible.
- **Komodo** provides Core/Periphery, resources, Git-backed stacks, builds and actions. Back up its database and encryption keys; it is a management plane, not a reason to grant every user Docker socket access.
- **Kompose** translates Compose into Kubernetes resources, but conversion is not a production migration. Review storage, secrets, probes, ingress, security context and lifecycle semantics manually before applying manifests.

## Sequence

Follow the live issue graph: bootstrap → network and recovery → platform and agents → release. This audit does not certify an installation.
