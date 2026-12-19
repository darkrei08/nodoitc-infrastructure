# Backup e recupero / Backup and recovery

## Preparare / Prepare

**IT:** Il backup Restic richiede un repository già creato e una destinazione autorizzata. Sul nodo prepara /etc/nodoitc/restic con directory root:root 0700 e file repository, password, paths root:root 0400 o 0600. Il file paths contiene un percorso assoluto per riga. Per rclone servono anche configurazione cifrata e password protetta. Non copiare segreti in Git.
**EN:** Restic requires an existing repository and authorized destination. On the node prepare /etc/nodoitc/restic as root:root 0700, with repository, password and paths files root:root 0400 or 0600. The paths file contains one absolute path per line. Rclone also requires encrypted configuration and protected password. Never commit secrets.

**IT:** Conserva una copia indipendente della password nel password manager. Verifica il mount esterno prima di abilitare il timer. Aggiungi il nodo a backup_hosts nell'inventario locale.
**EN:** Keep an independent password copy in the password manager. Verify the external mount before enabling the timer. Add the node to backup_hosts in the local inventory.

```bash
ansible-playbook -i inventory/hosts.local.yml playbooks/restic.yml \
  -u ansible --private-key ~/.ssh/nodoitc-automation --limit vps-01 \
  -e restic_backup_confirm=true
ssh -i ~/.ssh/nodoitc-automation "ansible@$TS1" \
  'sudo systemctl status nodoitc-restic.timer --no-pager'
```

## Prova isolata / Isolated drill

**IT:** Su un host di recupero autorizzato, configura RESTIC_REPOSITORY_FILE e RESTIC_PASSWORD_FILE con percorsi protetti. Per rclone configura anche il backend come in [backup](../docs/backup-recovery.md). Scegli uno snapshot e una directory vuota isolata. I seguenti comandi leggono il repository e scrivono solo nella destinazione di prova.
**EN:** On an authorized recovery host, configure RESTIC_REPOSITORY_FILE and RESTIC_PASSWORD_FILE with protected paths. For rclone configure the backend as in [backup](../docs/backup-recovery.md). Select a snapshot and an empty isolated directory. The following commands read the repository and write only to the drill destination.

```bash
restic snapshots
restic check
read -rp "Snapshot ID: " SNAPSHOT
read -rp "Empty isolated recovery directory: " RECOVERY_DIR
# Verify the selected destination is empty and not a production path first.
restic restore "$SNAPSHOT" --target "$RECOVERY_DIR"
```

**IT:** Confronta hash, permessi e dati applicativi. Per PostgreSQL ripristina dump nativi in un database nuovo isolato; una copia di file live non garantisce consistenza. Registra durata, snapshot, risultato e azioni senza segreti. Se fallisce, blocca il rollout. Non ripristinare sopra produzione.
**EN:** Compare hashes, permissions and application data. For PostgreSQL restore native dumps into a new isolated database; copying live files does not guarantee consistency. Record duration, snapshot, result and actions without secrets. Stop rollout on failure. Never restore over production.
