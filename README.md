# NodoITC Infrastructure

Infrastructure as Code per tre VPS Debian 12/13 e futura integrazione Proxmox/TrueNAS.

**Stato: sviluppo — non certificato per produzione.** Nessun VPS è stato
raggiunto o modificato durante questa attività di sviluppo documentale.

## Inizia da qui

**[Apri la Wiki operativa](wiki/README.md)** · [Italiano](wiki/it/README.md) · [English](wiki/en/README.md)

La Wiki distingue un percorso di preparazione locale, il canary autorizzato,
il recupero, i servizi opzionali e l'architettura distribuita. Ogni fase ha
prerequisiti e un criterio di uscita; non eseguire tutti i playbook in blocco.

- **Operatore:** [Configurazione iniziale](wiki/it/00-configuration.md)
- **Agente di sviluppo:** [AGENTS.md](AGENTS.md) e [Master prompt](agents/MASTER-PROMPT.md)
- **Manutentore:** [Criteri di rilascio](docs/readiness.md) e [ticket di produzione](https://github.com/darkrei08/nodoitc-infrastructure/issues)
- **Wiki nativa GitHub:** [collegamento facoltativo e fonte canonica](wiki/GITHUB-WIKI.md)

## Struttura

| Percorso | Contenuto |
|---|---|
| `inventory/`, `keys/`, `policies/` | Esempi di inventario, input chiavi pubbliche, policy di rete |
| `playbooks/`, `roles/` | Provisioning Debian e ruoli opzionali |
| `compose/`, `kubernetes/` | Container, registry, cluster e GitOps |
| `backup/` | Backup Restic e K3s, timer |
| `kestra/`, `agents/` | Esempi di automazione e contratto agenti |
| `wiki/`, `docs/` | Guide progressive bilingui e riferimenti tecnici |
| `tests/`, `scripts/`, `.github/workflows/` | Verifiche locali e CI |

## Validazione locale

Dal controller Linux con Python 3.11+:

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements-ci.txt
bash scripts/verify.sh
```

La CI aggiunge ShellCheck, rendering Kustomize, scansione dei segreti e
bootstrap ripetuto in container Debian 12/13. Non eseguire
`scripts/integration-bootstrap.sh` su macchine reali: crea utenti e sudoers.
La CI non prova restore, HA, servizi applicativi o accesso ai VPS.

## Sicurezza e governance

Sviluppo su `dev`, rilascio stabile su `main`; modifiche mediante branch e
PR verificabili. Le operazioni remote necessitano di autorizzazione esplicita,
inventario locale, canary, backup recuperabile e console del provider.
Mai committare segreti, inventari reali, chiavi o kubeconfig.
