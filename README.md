# NodoITC Infrastructure

Secure Infrastructure as Code for Debian 12/13 VPS with optional Proxmox/TrueNAS, Tailscale, Docker, registry, backup and agent integration.

**Status: development; not production-certified.** No document or green CI run proves that a real VPS, restore, HA cluster or service deployment works.

## Start here

- [English master wiki](wiki/en/README.md#learning-path)
- [Repository contract](AGENTS.md)
- [Master prompt](agents/MASTER-PROMPT.md)
- [Release readiness](docs/readiness.md)
- [Live production issues](https://github.com/darkrei08/nodoitc-infrastructure/issues)

The guide is progressive: controller → identities and secrets → one canary → private network → isolated restore → optional services → agent design → release acceptance. Do not run every playbook in sequence.

## Repository layout

| Path | Purpose |
|---|---|
| `inventory/`, `keys/`, `policies/` | Example inventories, public-key inputs and network policy examples |
| `playbooks/`, `roles/` | Debian provisioning and guarded roles |
| `compose/`, `kubernetes/` | Optional container and standalone K3s resources |
| `backup/`, `kestra/`, `agents/` | Backup, workflow and agent examples |
| `docs/`, `wiki/` | Technical reference and progressive operations guide |
| `tests/`, `scripts/`, `.github/workflows/` | Local and CI validation |

## Validation

From an isolated Linux controller:

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements-ci.txt
python -m unittest discover -s tests -v
bash scripts/verify.sh
```

Do not run `scripts/integration-bootstrap.sh` on a workstation or an existing VPS: it creates users and sudoers.

## Security

Remote work requires explicit target, operation, credential/session, window and rollback. Never commit secrets, private keys, real inventories or kubeconfigs. Development targets `dev`; `main` is the stable release line.
