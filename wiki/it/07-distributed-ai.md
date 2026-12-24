# Fase 6 — AI e orchestrazione distribuita

[Indice](README.md) · [Indietro: piattaforma](06-platform.md) · [English](../en/07-distributed-ai.md) · [Avanti: rilascio](08-release.md)

**Stato:** progettazione e preparazione opzionale; Herdr, Pi, CLIProxyAPI
e multi-host non sono installati né verificati da questo repository.
Il ticket di riferimento è [#5](https://github.com/darkrei08/nodoitc-infrastructure/issues/5).

## 1. Separare i piani

| Piano | Responsabilità proposta |
|---|---|
| Git | Origine del codice, PR, branch/worktree e stato durevole dei ticket |
| Ansible | Configurazione idempotente dei nodi Debian, accesso e servizi |
| Kestra | Workflow operativi revisionati e approvati (audit, manutenzione, recovery) |
| Herdr Core + Pi | Workspace per repository, task, sessioni e delega sui nodi disponibili |
| CLIProxyAPI | Routing provider e stato credenziali/quota da validare separatamente |
| Proxmox/TrueNAS | Compute/storage e backup, non default per workspace .git condivisi |

## 2. Definire un laboratorio

- Misura disponibilità, latenza WAN, CPU/RAM/disco e requisiti di rete per
  ciascuna VPS, Proxmox e desktop Windows/WSL. Mantieni i progetti con file
  locali sul nodo che li possiede.
- Sperimenta un clone locale per repository su ogni worker autorizzato,
  worktree per lavoro parallelo, commit/push di handoff e recovery da remoto.
  Non condividere directory .git o sessioni mediante filesystem WAN.
- Separa coordinatore/worker, credenziali Git e proxy; niente sudo o Docker
  socket per un worker AI. Verifica quali capacità sono realmente presenti
  mediante [capabilities.example.yml](../../agents/capabilities.example.yml).
- Prima di replicare CLIProxyAPI, dimostra semantica di auth, refresh,
  deduplicazione usage, pool condivisi e failover; non assumere che un DB
  condiviso risolva concorrenza, quote o single point of failure.
- Definisci il comportamento a nodo/provider offline, contesa, timeout e
  ripresa sessione; testa anche la chiusura dei soli workspace dei sottoagenti
  completati. Nessun fallback a costi non autorizzati.

## 3. Valutare i componenti esistenti

[Il ruolo agent_host](../../roles/agent_host/tasks/main.yml) prepara solo un
account di sistema senza login/sudo e una directory privata; non installa
worker o proxy. [Esempi Kestra](../../docs/kestra.md) non sono flussi attivi.
Vedi [operazioni AI](../../docs/ai-operations.md) per preparazione limitata e
[AGENTS.md](../../AGENTS.md) per il contratto repository.

**Gate:** documentare un ADR con topologia, credenziali, isolamento,
ownership repo/sessioni, misure e test di guasto/ripristino; #5 richiede
anche #2 e #3. Nessun deploy live su base ipotetica. [Avanti: rilascio](08-release.md).
