# External solutions and decision guide

This chapter evaluates ideas supplied for NodoITC. These are **optional candidates**, not installed components or production evidence. An upstream feature list is not proof that the feature is safe or compatible with this repository. Verify the selected release, license, security model and operational behavior before adoption.

**Current default:** keep host configuration under Ansible and use Compose for the existing small platform. Keep K3s/GitOps separate. Do not let two controllers reconcile the same stack. No external controller, runner or converter is required for the existing Traefik/Zot platform.

## 1. GitHub Actions runner images

[`actions/runner-images`](https://github.com/actions/runner-images) contains source and software inventories for GitHub-hosted runner and Azure Pipelines hosted-agent VM images. It is useful when diagnosing which tools a hosted CI job received. It is **not** a ready-to-register Debian self-hosted runner image, and an image label does not freeze every package version. Image contents are refreshed regularly, typically weekly.

NodoITC's checked-in `.github/workflows/validate.yml` uses a GitHub-hosted `ubuntu-24.04` runner for validation jobs; it does not define a production deployment job. Do not describe a hosted image reference as a deployment runner or as self-hosting.

Step by step:

1. Identify the exact workflow, job and commit being diagnosed. Keep untrusted pull-request validation on GitHub-hosted runners.
2. If a hosted job has tool drift, record its runner label and inspect the matching upstream image manifest and release notes for that image. A label selects an image family; it is not a complete toolchain lock.
3. Do not use runner labels as a security boundary between untrusted and privileged work. If self-hosting is ever justified, use GitHub runner groups for access control and keep untrusted PR code away from those runners.
4. Before proposing self-hosting, write a separate threat model and verify a measured need. Build a minimal image from pinned inputs, isolate it from production networks and credentials, and use an ephemeral VM or runner lifecycle.
5. Validate one trusted job, verify host teardown and log handling, and record the actual image/build digest and patch process. Ephemeral runner registration deregisters a runner after a job; it does not wipe the host.

Acceptance evidence for a self-hosted design includes a reproducible build process, patch ownership, network and credential boundaries, one-job registration, teardown verification and a recovery plan. Do not copy the full hosted image as a shortcut.

## 2. Agent readiness

[`deboste/agent-readiness`](https://github.com/deboste/agent-readiness) is an optional coding-agent skill and local report/scoring tool for repository readiness. Its modes include Audit, Explain, Plan, Fix and Compare. It can help identify gaps in instructions, tests and discoverability; its score is not an infrastructure security certification or a release gate.

“Does not edit source files” is not the same as “does not write anything.” Audit/Explain can create `.agent-readiness/` report output, and a plan can be written even when no fix is applied. External commands, CI/branch-protection inspection and connected services are separate access scopes.

Step by step:

1. For a strict no-write review, inspect the repository manually or use a chat-only analysis that does not invoke a repository-writing tool. Do not claim a generated readiness score without running the scoring tool.
2. For an approved pilot, use a disposable credential-free checkout and limit access to repository files. Select planning/reporting behavior only; do not enable Fix or connected-service access without separate authorization.
3. Treat `.agent-readiness/` as generated, potentially sensitive output. Review it locally, keep it out of Git unless explicitly approved, and do not publish it automatically.
4. Check every finding against a concrete file, command result or official source. Mark CI, permissions and runtime state unknown unless separately inspected with authorization.
5. Turn only accepted findings into small tasks with explicit checks. Reassess the same scope after those changes; never let a score authorize SSH, deployment, secret access or release.

## 3. Doco-CD for Docker Compose GitOps

[Doco-CD](https://doco.cd/latest/) can deploy Git- or OCI-backed Compose projects, poll for changes, use webhooks, and target Docker hosts through Docker contexts. It may fit a deliberate Git-driven Compose deployment need, but it does not replace Ansible host hardening or Kubernetes scheduling and policy.

Treat deployment access as host-administrative. A writer to the deployment repository or a holder of a valid deployment webhook secret can cause arbitrary Compose changes on the target. A dedicated service identity, private network or `:ro` Docker-socket mount does not make rootful Docker API access read-only.

Step by step for a first pilot:

1. Assign exactly one owner to the candidate stack. Keep the existing Ansible-managed platform out of scope; do not let Doco-CD, Komodo, Dockhand and Ansible reconcile the same Compose project.
2. Use one disposable Docker VM and a separate protected deployment repository. Choose one small, stateless, non-production project and a digest-pinned application image.
3. Pin the Doco-CD image by digest. Start with polling and no public listener; defer webhooks, API/MCP access, automatic self-update and remote Docker contexts. A remote context adds Docker credentials and another host-control boundary.
4. If the deployment repository is private, use a read-only repository credential restricted to the required host/domain. Do not mount the Ansible SSH directory or reuse its identity. Restrict who can write the deployment branch.
5. Review the selected release's effective deploy settings before the first run. For a pilot, set `remove_orphans: false` where supported and keep orphan/container/volume deletion disabled. Verify that unrelated containers and named volumes remain untouched.
6. Do not promise deleted-container recovery as a default feature. Recovery depends on the selected reconciliation settings and may recreate the last deployed state. Test deletion, reconciliation and a complete freeze on the disposable VM; `pause: true` alone may not stop reconciliation when it is enabled.
7. Keep plaintext `.env` values and keys out of Git. SOPS/age ciphertext may be versioned only if the age identity stays separate. Doco-CD can retain decrypted material in artifact storage, so protect and clean that storage as sensitive. Prefer an approved external secret provider or file delivery where the application supports it, and leave `PASS_ENV` disabled for the first pilot.
8. Test first deployment, a normal update, failed update, restoration of the previous approved revision and an isolated application-data restore. Back up application data independently; a Git revert does not reverse a database migration.

A socket proxy can limit exposed Docker API endpoints, but it does not turn a deployment controller into a read-only observer. Validate the required endpoints and the blast radius for the exact release.

## 4. Komodo

[Komodo](https://komo.do/docs/intro) provides a Core control plane and Periphery agents for Docker hosts, with Stacks, Git-backed resources, builds, Actions and Procedures. It is a richer multi-host management option, not a reason to grant every user unrestricted Docker or terminal access.

Step by step:

1. If there is a measured need for a management UI, use a dedicated private management VM for Core and its database. Keep port `9120` on loopback or an explicit private address and put verified TLS in front of any required remote access.
2. Treat the upstream MongoDB Compose template as a starting point, not a secure default. Pin Core, MongoDB and any deliberately retained Periphery images by digest. If the management VM should not also be a workload node, remove the bundled Periphery service and its Docker socket and `/proc` mounts before deployment.
3. Select one verified release tag for the Compose files, environment templates and Periphery installer. Review the tag-specific installer and its options. The installer defaults to the latest Periphery binary when no version is supplied; use an explicit supported `--version` matching the selected tag, or stop if that tag cannot pin the binary.
4. Connect one approved Docker VM first. Prefer Periphery's outbound TLS connection to Core. Store the onboarding key in a protected file, never in shell arguments, and remove it after enrollment. If using inbound connections, configure and verify the Core public key before exposing Periphery; do not publish its port to the Internet.
5. Start with one manually deployed lab Stack. Before importing an existing project, compare its Compose project name, file paths, networks and volumes with `docker compose ls`. Disable automatic redeploy and `destroy_before_deploy` for the pilot. Cancelling an in-progress deploy is not rollback.
6. Give users only the required resource permissions. Withhold Terminal and Action/Resource Sync write access unless the operator deliberately grants admin-equivalent capability. Scope provider tokens to the resources they need.
7. Do not treat database encryption as protection for every deployed secret: Compose environment handling may write values to host-side `.env` files. Use the repository's approved secret process and inspect the selected release's behavior.
8. Back up the database, encryption key and Core identity key separately. Restore them in an isolated environment, verify a Periphery reconnect and application health, and record the previous approved revision and recovery steps before enabling automation.

Komodo offers more resource workflows and visibility than plain Compose, at the cost of a new control plane, database, identity keys and host-privilege boundary. Keep it separate from Ansible bootstrap and do not add a second reconciler to an existing stack.

## 5. Compose to Kubernetes

[Kompose](https://kompose.io/) converts Compose files into Kubernetes/OpenShift resources. Conversion is a scaffold, not a one-to-one mapping or production migration. Keep Compose unless Kubernetes solves a specific, measurable requirement.

Do not start with the repository's Traefik/Zot platform stack. It binds to a host address, mounts TLS/auth files, persists registry data and relies on a standalone K3s configuration where Traefik and ServiceLB are disabled. Conversion does not reproduce those trust, ingress, storage or recovery semantics.

Step by step for a disposable lab:

1. Select one small, stateless service with no host bind mounts, no credentials and no external side effects. Keep the original Compose file unchanged.
2. Validate the source first from the example directory:

   ```bash
   docker compose -f compose.yaml config --quiet
   ```

3. Record the Kompose release and create a fresh scratch directory outside the checkout. `--out` may be treated as an output file if the path does not already exist:

   ```bash
   scratch="$(mktemp -d)"
   printf 'Review generated files in: %s\n' "$scratch"
   kompose --file compose.yaml convert --out "$scratch"
   ```

4. Inventory every generated object and warning. Review Services/selectors/ports, restart behavior, `depends_on`, probes, resource requests and limits, non-root/security settings, Secrets, and storage. Redesign unsupported behavior instead of weakening policy to accept generated YAML.
5. For any stateful candidate, plan StorageClass, access mode, reclaim policy, data import and an independent restore test separately. Do not assume a generated volume has copied Compose data. Keep plaintext secrets and keys out of source, output and Git.
6. Review namespace-scoped **and cluster-scoped** resources before any cluster request. Use a disposable cluster and a dedicated namespace; a namespace alone does not contain cluster-scoped resources. Confirm the explicit lab context and namespace, then run server-side dry-run only against that authorized lab:

   ```bash
   kubectl --context "$lab_context" -n "$lab_ns" apply --dry-run=server --validate=strict -f "$reviewed_manifest"
   ```

   Dry-run validates an API request; it does not prove pod startup, network reachability, data safety or rollback.
7. Only after separate approval, test rollout, service behavior, restart and rollback in the lab. For stateful workloads, require an isolated restore before considering cutover. Promote reviewed manifests through Git review; never apply raw conversion output to production or trigger an existing GitOps sync as part of this exercise.

## Decision rule

Use the smallest control plane that meets a measured requirement:

- **Compose + Ansible** for a small number of independently recoverable services; this remains NodoITC's default.
- **Doco-CD** only when Git-driven Compose reconciliation is the primary missing capability and its deployment trust/recovery model is accepted.
- **Komodo** when multi-host resource management and workflows justify the additional control plane, key management and permissions work.
- **K3s** only when networking, storage, backup, restore and failure-domain needs are evidenced; Kompose output alone is not that evidence.
- **Self-hosted runners or coding agents** only after a separate isolation, access and credential design.

Record the selected owner, target, version/digest, rejected alternatives, rollback, backup/restore evidence and approvals before any deployment. No real host, runner, cluster or external controller was installed or verified by this documentation change.

## References

- [GitHub runner-images source](https://github.com/actions/runner-images)
- [GitHub-hosted runner concepts](https://docs.github.com/en/actions/concepts/runners/github-hosted-runners)
- [GitHub self-hosted runner security](https://docs.github.com/en/actions/reference/security/secure-use#hardening-for-self-hosted-runners)
- [Agent Readiness repository](https://github.com/deboste/agent-readiness)
- [Doco-CD documentation](https://doco.cd/latest/)
- [Doco-CD Docker API permissions](https://doco.cd/latest/Advanced/Docker-API-Permissions/)
- [Doco-CD encryption](https://doco.cd/latest/Advanced/Encryption/)
- [Doco-CD artifact storage](https://doco.cd/latest/Reference/Artifact-Storage/)
- [Komodo overview](https://komo.do/docs/intro)
- [Komodo setup](https://komo.do/docs/setup/mongo)
- [Komodo server onboarding](https://komo.do/docs/setup/connect-servers)
- [Komodo permissions](https://komo.do/docs/configuration/permissioning)
- [Komodo backup](https://komo.do/docs/setup/backup)
- [Kompose conversion matrix](https://kompose.io/conversion/)
- [Kubernetes Compose translation guide](https://kubernetes.io/docs/tasks/configure-pod-container/translate-compose-kubernetes/)
- [Kubernetes Pod Security Standards](https://kubernetes.io/docs/concepts/security/pod-security-standards/)
- [Kubernetes probes](https://kubernetes.io/docs/concepts/configuration/liveness-readiness-startup-probes/)
- [Kubernetes persistent volumes](https://kubernetes.io/docs/concepts/storage/persistent-volumes/)
- [Kubernetes Secrets good practices](https://kubernetes.io/docs/concepts/security/secrets-good-practices/)
