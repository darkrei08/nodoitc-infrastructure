# 02 — Agent contract

## Purpose

Guidance for LLM agents reading or proposing changes to NodoITC. It grants no operational authority. User instructions and applicable policies take precedence.

## Sequence

1. Read the index, runbook, inventory and relevant playbook. Check branch and diff.
2. Distinguish read-only analysis, simulation and mutation. Before remote access require an authorized destination, operation and credential/session.
3. Never print secrets, sensitive debug output, kubeconfigs or keys. Do not reuse ambient credentials.
4. Use one canary and verify recovery access. Never bypass guards, SSH checks or confirmations.
5. Run relevant local checks; separate observed results from assumptions and unexecuted work.

```bash
git status --short --branch
git diff --stat
ansible-inventory -i inventory/bootstrap.yml --graph
ansible-playbook -i inventory/bootstrap.yml playbooks/bootstrap.yml --syntax-check
```

## Handoff

```yaml
scope: local-read-only
git_revision: "<commit>"
target: "<logical-host-or-none>"
authorization: "<reference-or-none>"
checks:
  - command: "<non-secret command>"
    result: "passed | failed | not-run"
changes: []
risks: []
next_step: "<specific action>"
```

---
