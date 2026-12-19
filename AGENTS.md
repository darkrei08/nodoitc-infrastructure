# NodoITC agent contract

This repository contains Ansible infrastructure automation and a bilingual operations wiki.
Treat the checkout as the source of truth; examples are not proof of a deployed service.

## Start here

1. Read the relevant [Italian](wiki/it/README.md#learning-path) or [English](wiki/en/README.md#learning-path) learning path.
2. Read only the chapter and implementation relevant to the task. Use [the master prompt](agents/MASTER-PROMPT.md) to scope work.
3. Check Git status before editing. Preserve existing changes and never overwrite unrelated work.

## Boundaries

- Distinguish local analysis from live operations. Remote access or transfer requires explicit authorization for the destination, operation and credential/session. Do not discover or reuse ambient SSH agents or sessions.
- Do not print, commit or copy secrets, private keys, tokens, inventories containing sensitive data or kubeconfigs. Use placeholders in examples.
- Treat SSH, sudo, Docker access, firewall, Tailscale and secret changes as security-sensitive. Never apply to production as a side effect of documentation work.
- For approved live changes, verify host identity and recovery access first; start with one canary. Check access and rollback before expanding. A dry run is not proof of safety.
- Do not publish, push, merge or change repository visibility without separate authorization.

## Working conventions

- Keep operational instructions in `wiki/it/README.md` and `wiki/en/README.md` in sync. Preserve stable chapter anchors and explain where to run commands, expected results and recovery.
- Verify examples against actual playbooks, roles and defaults. Mark optional, example, unverified and implemented capabilities distinctly.
- Keep secrets out of logs and examples. Prefer least privilege; Docker group access is effectively root-equivalent.
- Use conventional commits if commits are authorized. Do not add AI attribution.

## Validation and handoff

Run `bash scripts/verify.sh` in a suitable isolated Linux environment when available. Run focused tests with `python3 -m unittest discover -s tests -v`. Report unavailable checks rather than claiming success. Do not run deployment playbooks to validate documentation.

Report changed files, checks and their results, remaining risks, and the next safe step. Never equate CI success with production readiness.
