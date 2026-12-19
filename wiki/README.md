# NodoITC Master Wiki

## Lingue / Languages

- [Italiano — wiki operativa](it/README.md)
- [English — operations wiki](en/README.md)

Le pagine seguenti sono il riferimento bilingue originale. / The pages below
are the original bilingual reference.

**IT:** Punto di ingresso operativo per persone e agenti. Segui i passi in ordine; non applicare modifiche ai VPS senza autorizzazione.
**EN:** Operational entry point for humans and agents. Follow the steps in order; do not modify VPS hosts without authorization.

## Navigazione / Navigation

| Obiettivo / Goal | Pagina / Page |
|---|---|
| Preparare e configurare i nodi / Prepare and configure nodes | [01 — Runbook](01-runbook.md) |
| Consultare e operare come agente / Work as an agent | [02 — Agent contract](02-agents.md) |
| Attivare servizi opzionali / Enable optional services | [03 — Services](03-services.md) |
| Verificare backup e recupero / Verify backup and recovery | [04 — Recovery](04-recovery.md) |
| Gestire credenziali / Manage credentials | [Secrets](../docs/secrets.md) |
| Recuperare dati / Recover data | [Backup](../docs/backup-recovery.md) |
| Container e cluster / Containers and clusters | [Platform](../docs/platform.md), [GitOps](../docs/gitops.md) |
| Orchestrazione / Orchestration | [Kestra](../docs/kestra.md), [AI](../docs/ai-operations.md) |
| Limiti e rilascio / Limits and release | [Readiness](../docs/readiness.md), [issues](https://github.com/darkrei08/nodoitc-infrastructure/issues) |

## Regole di rilascio / Release rules

**IT:** La CI valida sintassi, lint, segreti e bootstrap in container Debian 12/13. Non certifica VPS, restore, HA o servizi applicativi. Parti da un canary con console e backup verificati. Non chiudere SSH pubblico prima di aver provato la rete privata.
**EN:** CI validates syntax, lint, secrets and bootstrap in Debian 12/13 containers. It does not certify VPS hosts, restores, HA or applications. Start with one canary with verified console access and backups. Never close public SSH before testing private access.

## Convenzioni / Conventions

**IT:** I comandi Bash sono per il controller Linux salvo indicazione diversa. Sostituisci i segnaposto; non incollare segreti nei comandi o nei log. Le sezioni IT ed EN descrivono la stessa operazione.
**EN:** Bash commands run on the Linux controller unless stated otherwise. Replace placeholders; never paste secrets into commands or logs. IT and EN sections describe the same operation.
