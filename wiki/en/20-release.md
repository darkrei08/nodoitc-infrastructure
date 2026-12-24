# 20 — Release verification and acceptance

[Index](README.md) · [Back: distributed AI](07-distributed-ai.md)

Before declaring production readiness, consult [readiness](../../docs/readiness.md). Documentation completion, syntax checks and CI are not runtime evidence. Verify access and recovery, backup with isolated restore, network rules, secrets and monitoring on an explicitly approved canary. Optional features need their own verification.

On an isolated Linux controller with lint dependencies installed:

~~~bash
bash scripts/verify.sh
~~~

Expect exit zero. Record missing tools or failed tests as NOT RUN or FAIL. CI does not replace real-node checks. Do not deploy without authorization.

## Dependent gates

```mermaid
flowchart LR
  A["#1 Debian"] --> B["#2 Network"]
  A --> C["#3 Restore"]
  B --> D["#4 Platform"]
  C --> D
  B --> E["#5 AI"]
  C --> E
  D --> F["#6 Acceptance"]
  E --> F
```

Reconcile the [live issue graph](https://github.com/darkrei08/nodoitc-infrastructure/issues); do not infer status or dependencies from file existence.

## Release checklist

- [ ] Candidate SHA and branch; full CI on that SHA; relevant review and tickets.
- [ ] Bootstrap twice on Debian 12/13; baseline/systemd and negative cases in lab.
- [ ] Console, initial backup, public/private SSH, policy and rollback path verified.
- [ ] Isolated restores, database consistency, RPO/RTO, application data and off-site replication proven.
- [ ] Selected components: versions, TLS/ports, GitOps, node failure and recorded limits.
- [ ] AI/Kestra: measured isolation, auth, quota and recovery where applicable.
- [ ] Canary change and node-by-node rollout separately approved; stop plan.
- [ ] English docs aligned with code and evidence; no credentials or real inventories.

Record logical target, revision, authorization, operations, result (PASS/FAIL/BLOCKED/NOT RUN), evidence reference and rollback. Justify non-applicable gates rather than disguising missing evidence.

**Final gate:** [#6](https://github.com/darkrei08/nodoitc-infrastructure/issues/6) only with demonstrated [readiness](../../docs/readiness.md) criteria and release approval. Do not claim servers work without authorized evidence. Return to the [index](README.md) for the next task.
