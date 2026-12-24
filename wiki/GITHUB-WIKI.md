# Native GitHub Wiki bridge

The canonical operational documentation is maintained in this repository under [`wiki/`](README.md) and reviewed with the code. Keep that version as the single source of truth; do not maintain a second copy of commands, procedures or credentials in GitHub's separate Wiki.

## Optional activation

A repository owner may enable GitHub's native Wiki only when the repository plan and project policy support it. Enabling the Wiki is a separate repository setting; this page does not claim that the feature is currently enabled.

If the owner chooses to use it:

1. Keep the checked-in documentation authoritative.
2. Create the native Wiki `Home` page with a short navigation index only. Use stable `main` links after content is integrated; use the development branch only for a clearly labeled preview.
3. Link to the English topic index, the repository operating contract and the master prompt.
4. Do not copy private data, credentials, operational logs or independent procedures into the separate Wiki.
5. After publishing the checked-in change, verify navigation with an authorized account. Do not make the repository public merely to enable the Wiki.

Example `Home` navigation:

```markdown
# NodoITC Infrastructure

- [English topic index](https://github.com/darkrei08/nodoitc-infrastructure/blob/main/wiki/en/README.md)
- [Repository operating contract](https://github.com/darkrei08/nodoitc-infrastructure/blob/main/AGENTS.md)
- [Reusable master prompt](https://github.com/darkrei08/nodoitc-infrastructure/blob/main/agents/MASTER-PROMPT.md)
- [Project issues and readiness work](https://github.com/darkrei08/nodoitc-infrastructure/issues)
```

If the native Wiki is unavailable or not enabled, the repository README and the checked-in `wiki/` directory remain the navigation path. This bridge is guidance only; it is not evidence that the separate Wiki was enabled or published.
