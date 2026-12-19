# Fase 3 — Backup e recupero

[Indice](README.md) · [Indietro: canary](01-runbook.md) · [English](../en/04-recovery.md) · [Avanti: servizi](03-services.md)

**Dove:** preparazione e restore in un laboratorio isolato; attivazione del timer sul solo host autorizzato. Il backup iniziale del provider deve già essere recuperabile prima del bootstrap. Questo passo valida backup continuativi, non sostituisce quel prerequisito.

## Preparare

Il backup Restic richiede un repository già creato e una destinazione autorizzata. Sul nodo prepara /etc/nodoitc/restic con directory root:root 0700 e file repository, password, paths root:root 0400 o 0600. Il file paths contiene un percorso assoluto per riga. Per rclone servono anche configurazione cifrata e password protetta. Non copiare segreti in Git.

Conserva una copia indipendente della password nel password manager. Verifica il mount esterno prima di abilitare il timer. Aggiungi il nodo a backup_hosts nell'inventario locale.

Nell’inventario locale, sotto `all.children`, aggiungi il gruppo solo con i nodi autorizzati.

```yaml
    backup_hosts:
      hosts:
        vps-01:
```

```bash
read -rp "Verified canary Tailscale IP: " TS1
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
RECOVERY_DIR="$(mktemp -d)"
# Verify this is inside the isolated recovery environment first.
restic restore "$SNAPSHOT" --target "$RECOVERY_DIR"
```

Confronta hash, permessi e dati applicativi. Per PostgreSQL ripristina dump nativi in un database nuovo isolato; una copia di file live non garantisce consistenza. Registra durata, snapshot, risultato e azioni senza segreti. Se fallisce, blocca il rollout. Non ripristinare sopra produzione.

## Gate e metriche

Verifica destinazione off-site/mount e consistenza DB. Registra snapshot, timestamp dei dati recuperati, RPO (perdita dati temporale effettiva), RTO (durata del ripristino), hash/permessi e test applicativo. Confronta con gli obiettivi concordati. `restic check` da solo non basta. Non eseguire prune o restore live. [#3](https://github.com/darkrei08/nodoitc-infrastructure/issues/3) resta aperto finché manca prova pertinente.

**Uscita:** restore riuscito su dati isolati, percorso di recupero documentato; [scegli i servizi](03-services.md).
