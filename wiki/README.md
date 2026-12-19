# NodoITC Master Wiki

[Italiano — percorso completo](it/README.md) · [English — full path](en/README.md)

## Orientamento / Orientation

L'obiettivo è amministrare tre VPS Debian 12/13 e integrare in futuro
Proxmox/TrueNAS, con accesso privato Tailscale. Non è una piattaforma HA già
operativa. / The goal is to manage three Debian VPS and later integrate
Proxmox/TrueNAS through private access; HA is not implemented.

```mermaid
flowchart TD
    C["Controller Debian / WSL + Git"] --> L["Lab + CI"]
    L --> B["Canary: bootstrap + audit"]
    B --> T["Tailscale + verified SSH"]
    B --> R["Isolated backup + restore"]
    T --> P["Optional Compose / standalone K3s"]
    R --> P
    T --> A["Distributed agent design"]
    R --> A
    P --> V["Release acceptance"]
    A --> V
```

## Percorso / Learning path

| Fase / Phase | Italiano | English |
|---|---|---|
| 0 — Controller e lab | [Configurazione](it/00-configuration.md) | [Configuration](en/00-configuration.md) |
| 1 — Identità e segreti | [Credenziali](it/05-secrets.md) | [Credentials](en/05-secrets.md) |
| 2 — Canary e rete | [Runbook](it/01-runbook.md) | [Runbook](en/01-runbook.md) |
| 3 — Recovery gate | [Backup e recupero](it/04-recovery.md) | [Backup and recovery](en/04-recovery.md) |
| 4 — Servizi | [Scelta dei servizi](it/03-services.md) | [Service selection](en/03-services.md) |
| 5 — Piattaforma | [Configurazione](it/06-platform.md) | [Platform configuration](en/06-platform.md) |
| 6 — AI e orchestrazione | [Architettura distribuita](it/07-distributed-ai.md) | [Distributed architecture](en/07-distributed-ai.md) |
| 7 — Rilascio | [Accettazione](it/08-release.md) | [Acceptance](en/08-release.md) |

## Agenti e manutentori / Agents and maintainers

- [AGENTS.md](../AGENTS.md): contratto di repository / repository contract.
- [MASTER-PROMPT.md](../agents/MASTER-PROMPT.md): missione riutilizzabile / reusable mission.
- [Contratto operativo IT](it/02-agents.md) · [Agent contract EN](en/02-agents.md).
- [Audit repository](../docs/repository-audit.md) · [Readiness](../docs/readiness.md) · [GitHub issues](https://github.com/darkrei08/nodoitc-infrastructure/issues).
- [GitHub Wiki nativa / Native Wiki bridge](GITHUB-WIKI.md).

Le pagine in questa directory sono la fonte canonica versionata tramite PR.
Le vecchie pagine bilingui alla radice rimandano alle versioni IT/EN.
La numerazione nei nomi dei file resta compatibile con i link esistenti;
l'ordine operativo è quello della tabella.

No procedure grants production authorization. Local verification, lab proof
and real operation are different levels of evidence.
