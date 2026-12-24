# Repository audit — documentation baseline

This audit records repository evidence only. Re-read branch state, CI and live issue dependencies for every mission. No VPS access or runtime deployment is implied.

## Governance improvements

| Finding | Resolution |
|---|---|
| Agent instructions were only in the wiki | Root `AGENTS.md` and reusable `agents/MASTER-PROMPT.md` are now entry points |
| Guides overlapped and were hard to navigate | The English guide has a progressive index and focused topic pages with stable file paths |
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

The detailed, source-linked procedures and acceptance boundaries are in the [English external solutions guide](../wiki/en/21-external-solutions.md). Key corrections:

- **GitHub `runner-images`** describes hosted runner and hosted-agent VM images. NodoITC's current workflow is validation on GitHub-hosted `ubuntu-24.04`, not a production deployment. Image manifests help diagnose tool drift; they are not a ready self-hosted runner or a complete package lock.
- **`agent-readiness`** can produce useful repository evidence, but a run can write `.agent-readiness/` reports without editing source files. Keep output private, limit access to repository files for a read-only pilot and do not treat its score as security certification.
- **Doco-CD** is an optional Compose GitOps candidate, not installed. Deployment-repository writers and webhook-secret holders can control rootful Docker workloads. Review the selected release's default orphan-removal/reconciliation behavior and sensitive artifact storage before testing on a disposable VM.
- **Komodo** is an optional Core/Periphery management plane, not installed. Pin the release and binary, avoid bundled Periphery privileges when Core does not manage local workloads, restrict permissions, and restore the database, encryption key and Core identity key in isolation.
- **Kompose** creates Kubernetes scaffolding, not production-ready migration output. Generate offline and review cluster scope, storage, secrets, policy and runtime behavior against a disposable lab before any separate deployment decision.

## Sequence

Follow the live issue graph: bootstrap → network and recovery → platform and agents → release. This audit does not certify an installation.
