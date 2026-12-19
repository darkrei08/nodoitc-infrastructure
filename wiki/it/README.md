# Wiki operativa NodoITC

[Master Wiki](../README.md) · [English](../en/README.md)

## Percorso progressivo

Procedi nell'ordine indicato. "Uscita" è la condizione per passare alla fase
successiva; non è lo stato attuale del progetto. Ogni esecuzione remota
richiede autorizzazione esplicita, anche per un audit.

| Fase | Cosa impari e fai | Uscita / gate |
|---|---|---|
| 0 | [Controller e laboratorio](00-configuration.md): checkout, ambiente Python, inventari locali | Verifiche locali e lab; [#1](https://github.com/darkrei08/nodoitc-infrastructure/issues/1) |
| 1 | [Identità e segreti](05-secrets.md): chiavi diverse, Vault, recupero | Input locali protetti, fingerprint, console e backup iniziale disponibili |
| 2 | [Canary e rete privata](01-runbook.md): bootstrap, baseline, Tailscale, relay | SSH privato e recupero verificati; [#1](https://github.com/darkrei08/nodoitc-infrastructure/issues/1), [#2](https://github.com/darkrei08/nodoitc-infrastructure/issues/2) |
| 3 | [Backup e ripristino](04-recovery.md): Restic e dati applicativi | Restore isolato, RPO/RTO misurati; [#3](https://github.com/darkrei08/nodoitc-infrastructure/issues/3) |
| 4 | [Selezione dei servizi](03-services.md): Docker/Compose o K3s indipendente | Porte, spazio, coerenza dei dati, ownership approvati |
| 5 | [Piattaforma](06-platform.md): Traefik, Zot, K3s, GitOps | Compatibilità, storage e test endpoint; [#4](https://github.com/darkrei08/nodoitc-infrastructure/issues/4) |
| 6 | [AI e orchestrazione distribuita](07-distributed-ai.md): Herdr/Pi, proxy, Kestra, desktop | Contratti e test in lab; [#5](https://github.com/darkrei08/nodoitc-infrastructure/issues/5) |
| 7 | [Accettazione rilascio](08-release.md): evidenze, canary e replica | Tutti i gate pertinenti verificati; [#6](https://github.com/darkrei08/nodoitc-infrastructure/issues/6) |

La preparazione del backup (#3) può procedere in lab in parallelo alla rete
(#2) dopo #1; le decisioni #4 e #5 dipendono da entrambe. I componenti
opzionali si installano solo se necessari, non perché compaiono nel percorso.

## Percorsi rapidi

- Agente: [contratto](02-agents.md) → [AGENTS.md](../../AGENTS.md) → [master prompt](../../agents/MASTER-PROMPT.md).
- Problema di accesso/rollback: [runbook tecnico](../../docs/operations.md).
- Stato reale: [readiness](../../docs/readiness.md) e [ticket aperti](https://github.com/darkrei08/nodoitc-infrastructure/issues).
- Componenti preesistenti: [migrazione script](../../docs/legacy-script-migration.md).

**Inizia:** [fase 0 — configurazione](00-configuration.md).
