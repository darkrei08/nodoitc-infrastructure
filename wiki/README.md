# NodoITC Master Wiki

The **English guide is canonical**. The Italian directory remains as a compatibility translation for existing links.

- [Progressive English guide](en/README.md#learning-path)
- [Legacy Italian guide](it/README.md#learning-path)
- [Repository contract](../AGENTS.md)
- [Master prompt](../agents/MASTER-PROMPT.md)
- [Release readiness](../docs/readiness.md)
- [Repository audit](../docs/repository-audit.md)
- [Optional native GitHub Wiki bridge](GITHUB-WIKI.md)

## Learning order

1. Prepare the controller and understand authorization boundaries.
2. Create identities and protect secrets.
3. Bootstrap one Debian canary and verify SSH recovery.
4. Enroll Tailscale and verify private reachability.
5. Prove an off-host backup and isolated restore.
6. Evaluate Docker, Zot, Komodo, Dockhand or K3s independently.
7. Design optional agent workflows only after the recovery gate.
8. Record release evidence before production.

A file existing in Git, a syntax check or a successful CI run is not runtime evidence.
