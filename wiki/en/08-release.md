# Phase 7 — Release acceptance and rollout

[Index](README.md) · [Back: distributed AI](07-distributed-ai.md) · [Italiano](../it/08-release.md)

**Where:** repository, lab and explicitly approved canary only.
Documentation completion is not production certification.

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

Reconcile the [live issue graph](https://github.com/darkrei08/nodoitc-infrastructure/issues);
do not infer status or dependencies from file existence.

## Checklist

- [ ] Candidate SHA and branch; full CI on that SHA; relevant review and tickets.
- [ ] Bootstrap twice on Debian 12/13; baseline/systemd and negative cases in lab.
- [ ] Console, initial backup, public/private SSH, policy and rollback path verified.
- [ ] Isolated restores, database consistency, RPO/RTO, application data and off-site replication proven.
- [ ] Selected components: versions, TLS/ports, GitOps, node failure and recorded limits.
- [ ] AI/Kestra: measured isolation, auth, quota and recovery where applicable.
- [ ] Canary change and node-by-node rollout separately approved; stop plan.
- [ ] IT/EN docs aligned with code and evidence; no credentials or real inventories.

Record logical target, revision, authorization, operations, result
(PASS/FAIL/BLOCKED/NOT RUN), evidence reference and rollback.
Justify non-applicable gates rather than disguising missing evidence.

**Final gate:** [#6](https://github.com/darkrei08/nodoitc-infrastructure/issues/6)
only with demonstrated [readiness](../../docs/readiness.md) criteria and
release approval. Do not claim servers work without authorized evidence.
Return to the [index](README.md) for the next task.
