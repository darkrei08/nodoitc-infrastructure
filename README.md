# NodoITC Infrastructure

Infrastructure as Code per VPS Debian e integrazione del laboratorio Proxmox.

## Guida operativa unica / Unified operations guide

- [Italiano](wiki/it/README.md)
- [English](wiki/en/README.md)

## Agenti / Agents

- [Contratto operativo / Operating contract](AGENTS.md)
- [Master prompt](agents/MASTER-PROMPT.md)
- [Percorso progressivo / Learning path](wiki/it/README.md#learning-path) · [English](wiki/en/README.md#learning-path)

Le due edizioni contengono procedure, comandi, output attesi e riferimenti.
The two editions contain procedures, commands, expected outputs and references.

## Repository

- [Playbook](playbooks/) · [Roles](roles/) · [Inventories](inventory/)
- [Release readiness](docs/readiness.md) · [CI validation](.github/workflows/validate.yml)

Le procedure non autorizzano modifiche ai sistemi in esercizio. Non pubblicare
chiavi, password, token o kubeconfig. La CI non certifica la produzione.
Live changes require authorization. Never commit secrets; CI does not certify production.
