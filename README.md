# NodoITC Infrastructure

Infrastructure as Code per tre VPS Debian 12/13 e futura integrazione Proxmox.
**Stato: sviluppo, non certificato per produzione.** Nessun VPS è stato modificato.

## Iniziare

Consulta la [Master Wiki bilingue / Bilingual Master Wiki](wiki/README.md)
per procedure operative e istruzioni per agenti.

1. Leggi la [procedura operativa italiana](docs/operations.md).
2. Configura gli inventari e verifica le fingerprint dalla console del provider.
3. Conserva le chiavi private fuori da Git. Vedi [secret](docs/secrets.md).
4. Esegui i controlli in un ambiente Linux isolato, poi valuta un solo canary
   con autorizzazione esplicita e accesso di recupero.

## Componenti

- [Nodi e Tailscale](docs/nodes.md)
- [Docker, ingress e K3s](docs/platform.md)
- [Backup e recupero](docs/backup-recovery.md)
- [Agenti e Kestra](docs/ai-operations.md)
- [Migrazione degli script](docs/legacy-script-migration.md)
- [Stato, limiti e criteri di rilascio](docs/readiness.md)

## Validazione locale

Su un controller Linux con Python 3.11+:

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements-ci.txt
bash scripts/verify.sh
```

Per la verifica completa della CI servono anche ShellCheck e kubectl.
La CI esegue il bootstrap due volte in container Debian isolati.
Non eseguire `scripts/integration-bootstrap.sh` su un host reale: crea utenti
e configurazioni sudo. I controlli non sostituiscono le prove di ripristino.

## Sicurezza

Nessuna modifica ai VPS è automatica. I playbook di provisioning richiedono
inventari reali, chiavi autorizzate e opt-in specifici. Non pubblicare chiavi,
password, kubeconfig o token. Ansible Vault protegge i dati a riposo, non i log
o la memoria durante l'esecuzione.
