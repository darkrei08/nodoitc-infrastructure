# Backup e recupero

## Preparare

Il backup Restic richiede un repository già creato e una destinazione autorizzata. Sul nodo prepara /etc/nodoitc/restic con directory root:root 0700 e file repository, password, paths root:root 0400 o 0600. Il file paths contiene un percorso assoluto per riga. Per rclone servono anche configurazione cifrata e password protetta. Non copiare segreti in Git.

Conserva una copia indipendente della password nel password manager. Verifica il mount esterno prima di abilitare il timer. Aggiungi il nodo a backup_hosts nell'inventario locale.

```bash
ansible-playbook -i inventory/hosts.local.yml playbooks/restic.yml \
  -u ansible --private-key ~/.ssh/nodoitc-automation --limit vps-01 \
  -e restic_backup_confirm=true
ssh -i ~/.ssh/nodoitc-automation "ansible@$TS1" \
  'sudo systemctl status nodoitc-restic.timer --no-pager'
```

## Prova isolata

Su un host di recupero autorizzato, configura RESTIC_REPOSITORY_FILE e RESTIC_PASSWORD_FILE con percorsi protetti. Per rclone configura anche il backend come in [backup](../../docs/backup-recovery.md). Scegli uno snapshot e una directory vuota isolata. I seguenti comandi leggono il repository e scrivono solo nella destinazione di prova.

```bash
restic snapshots
restic check
read -rp "Snapshot ID: " SNAPSHOT
read -rp "Empty isolated recovery directory: " RECOVERY_DIR
# Verify the selected destination is empty and not a production path first.
restic restore "$SNAPSHOT" --target "$RECOVERY_DIR"
```

Confronta hash, permessi e dati applicativi. Per PostgreSQL ripristina dump nativi in un database nuovo isolato; una copia di file live non garantisce consistenza. Registra durata, snapshot, risultato e azioni senza segreti. Se fallisce, blocca il rollout. Non ripristinare sopra produzione.
