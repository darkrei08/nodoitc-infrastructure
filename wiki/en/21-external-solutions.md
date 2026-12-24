# External solutions and decision guide

This chapter records external ideas supplied for NodoITC. They are **candidates**, not installed components. Verify current versions, licenses, security model and operational fit before adopting any of them.

## 1. GitHub Actions runner images

The [`actions/runner-images`](https://github.com/actions/runner-images) repository publishes the image definitions used by GitHub-hosted runners. It is useful for understanding package baselines and CI parity; images change weekly and tagged builds are not guaranteed reproducible or idempotent, so it is not a ready-made production self-hosted runner.

Step by step:

1. Keep production deployment jobs on GitHub-hosted runners until a self-hosted threat model is approved.
2. If a self-hosted runner is required, build an ephemeral image from a pinned OS and tool manifest. Do not clone the full GitHub image blindly.
3. Run the runner in a disposable VM or isolated container with no production credentials by default.
4. Register with a short-lived, repository-scoped token and remove the runner after the job.
5. Patch and rebuild on a schedule; record image digest, package list and test result.
6. Use separate labels for untrusted pull requests and privileged release jobs.

Acceptance evidence: an image build, vulnerability scan, ephemeral registration test, network policy and a documented teardown. A runner image alone is not isolation.

## 2. Agent readiness

[`deboste/agent-readiness`](https://github.com/deboste/agent-readiness) provides an open-source repository-readiness skill with Audit, Explain, Plan, Fix and Compare modes. Use Audit or Explain as read-only gap detectors for instructions, tests and discoverability; use Plan or Fix only with explicit authorization; do not treat its score as an infrastructure security certification.

Step by step:

1. Run it on a branch or clean checkout without credentials.
Use only Audit or Explain for read-only review; Fix can create a branch or change the repository and requires explicit authorization.

2. Review every finding against `AGENTS.md`, the English wiki and actual tests.
3. Convert accepted findings into small repository tasks with explicit acceptance checks.
4. Re-run after the change and retain the before/after report.
5. Never let an agent-readiness result authorize SSH, deployment, secret access or release.

## 3. Doco-CD for Docker Compose GitOps

[Doco-CD](https://doco.cd/) is a lightweight GitOps option for Docker Compose, Docker Context multi-host deployments and Swarm. Its model is attractive for a homelab: Git or an OCI artifact is the desired state, and a controller polls or receives a webhook before reconciling a Compose project.

Use it only after the canary, backup and recovery gates:

1. Create a separate deployment repository; do not mix host bootstrap with application state.
2. Pin the Doco-CD image by version or digest and run it under a dedicated service identity.
3. Define one small non-production Compose project and a protected deployment branch.
4. Store secrets outside Git (for example SOPS/age or an approved secret manager); never place plaintext `.env` files in the repository.
5. Test first deployment, update, deleted-container recovery, failed update and rollback.
6. Add health checks and an approval boundary before production webhooks.
7. Back up volumes and application-consistent databases independently of Doco-CD.

Its default setup may mount the Docker socket, so only trusted deployment repositories may trigger it and the socket blast radius must be documented.

Trade-off: simpler than Kubernetes, but it does not provide Kubernetes scheduling, policy or multi-node quorum. It also does not replace Ansible host hardening.

## 4. Komodo

[Komodo](https://komo.do/docs) provides a Core control plane and Periphery agents for Docker servers, with resources, Git-backed stacks, builds, actions and procedures.

Step by step:

1. Deploy Komodo Core and its database on a dedicated management VM or LXC, not on every workload node.
2. Install Periphery only on approved Docker hosts and connect it through Tailscale or another verified private path.
3. Create a dedicated Periphery identity; do not reuse the Ansible key or a human account.
4. Treat Docker socket access as root-equivalent. Prefer a restricted socket proxy only when the required API calls are understood, and test that destructive endpoints are unavailable.
5. Configure Git and registry providers through Komodo's secret mechanism; never put tokens in repository URLs or TOML committed to Git.
6. Import one existing Compose stack in a lab, compare generated state with `docker compose ls`, and define rollback before enabling sync.
7. Keep Komodo automation separate from host bootstrap and record Core/Periphery versions.

Periphery requires Docker access; a restricted socket proxy may remove required API calls and needs ongoing validation.

Trade-off: richer multi-host management than plain Compose, but a new control plane and credential boundary. Do not run Komodo, Doco-CD and another Compose reconciler against the same stack.

## 5. Compose to Kubernetes

[Kompose](https://kompose.io/) converts Compose files into Kubernetes resources. It is a migration aid, not a production conversion guarantee.

Step by step:

1. Validate the Compose application in isolation and document persistent data, secrets, health checks and network assumptions.
2. Convert into a disposable output directory:

```bash
kompose --file compose.yaml convert --out ./k8s-generated
```

3. Review every generated Deployment, Service, volume, Secret and security context. Replace generated secrets with the chosen secret manager.
4. Add readiness/liveness probes, resource requests, storage classes, ingress/TLS and backup procedures manually.
5. Apply only to a disposable K3s namespace and run application and restore tests.
6. Promote manifests through Git review; never apply generated YAML directly to production.

Trade-off: conversion accelerates scaffolding, but Compose semantics such as volumes, restart behavior and networking may not map one-to-one. For a small homelab, keep Compose unless Kubernetes provides a measured capability you need.

## Decision rule

Use the smallest control plane that meets a measured requirement:

- Compose + Ansible for a few independently recoverable services.
- Doco-CD when Git-driven Compose reconciliation is the primary need.
- Komodo when a human-friendly multi-host management plane and resource workflows are worth the extra control plane.
- K3s only after networking, storage, backup, restore and failure-domain evidence exists.
- Self-hosted runners or agents only with an explicit isolation and credential design.

Back up Komodo Core state, its database and encryption keys as part of the recovery plan.

Record the selected option, rejected alternatives, version/digest, owner, rollback and evidence in a decision record before deployment.

## References

- [GitHub runner images](https://github.com/actions/runner-images)
- [Agent readiness](https://github.com/deboste/agent-readiness)
- [Doco-CD documentation](https://doco.cd/)
- [Komodo documentation](https://komo.do/docs)
- [Kompose](https://kompose.io/)
- [Kubernetes Compose translation guide](https://kubernetes.io/docs/tasks/configure-pod-container/translate-compose-kubernetes/)
