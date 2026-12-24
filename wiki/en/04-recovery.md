# Phase 3 — Backup and recovery

[Index](README.md) · [Back: canary](01-runbook.md) · [Italiano](../it/04-recovery.md) · [Next: services](03-services.md)

**Where:** prepare and restore in an isolated lab; enable a timer only on the approved host. The initial provider backup must already be recoverable before bootstrap. This phase validates ongoing backups; it does not replace that prerequisite.

## Prepare

Restic requires an existing repository and authorized destination. On the node prepare /etc/nodoitc/restic as root:root 0700, with repository, password and paths files root:root 0400 or 0600. The paths file contains one absolute path per line. Rclone also requires encrypted configuration and protected password. Never commit secrets.

Keep an independent password copy in the password manager. Verify the external mount before enabling the timer. Add the node to backup_hosts in the local inventory.

Under `all.children` in the local inventory, add a group containing only approved nodes.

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

## Isolated drill

On an authorized recovery host, configure RESTIC_REPOSITORY_FILE and RESTIC_PASSWORD_FILE with protected paths. For rclone configure the backend as in [backup](../../docs/backup-recovery.md). Select a snapshot and an empty isolated directory. The following commands read the repository and write only to the drill destination.

```bash
restic snapshots
restic check
read -rp "Snapshot ID: " SNAPSHOT
RECOVERY_DIR="$(mktemp -d)"
# Verify this is inside the isolated recovery environment first.
restic restore "$SNAPSHOT" --target "$RECOVERY_DIR"
```

Compare hashes, permissions and application data. For PostgreSQL restore native dumps into a new isolated database; copying live files does not guarantee consistency. Record duration, snapshot, result and actions without secrets. Stop rollout on failure. Never restore over production.

## Gate and metrics

Verify off-site destination/mount and DB consistency. Record snapshot, recovered data timestamp, RPO (actual temporal data loss), RTO (restore duration), hashes/permissions and application checks. Compare with agreed targets. `restic check` alone is not enough. Never prune or restore live data here. [#3](https://github.com/darkrei08/nodoitc-infrastructure/issues/3) remains open without relevant evidence.

**Exit:** successful isolated restore and documented recovery path; [select services](03-services.md).
