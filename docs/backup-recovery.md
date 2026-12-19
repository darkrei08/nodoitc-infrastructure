# Optional Restic backups

The playbook enables a daily timer only when explicitly confirmed. It never initializes repositories, forgets snapshots, prunes, or restores. No remote destination is contacted by this documentation. Obtain separate authorization for the destination and credentials before testing or enabling it.

## Preparation

On each approved Debian host, install a trusted Restic and rclone release (the playbook installs Debian packages). Provision an existing Restic repository separately. Create /etc/nodoitc/restic owned by root with mode 0700. Provision root-owned 0400 or 0600 regular files, never committed to Git:

- repository: one line containing the absolute local repository path or rclone:remote:path.
- password: the Restic repository password, one line. Keep an independent recovery copy in a secret manager.
- paths: one absolute existing source path per line, no empty lines. Do not include the repository or credential directory. Review data scope and application permissions first.
- For rclone only: rclone.conf (encrypted rclone configuration) and rclone-password (its password). Configure the named remote separately. Protect both files and keep recovery copies separately.

The script checks file permissions, verifies the repository can be opened, and passes explicit source paths to Restic. It refuses to create a repository. It does not back up its credential directory. Ensure the repository is not nested inside any source. A valid snapshot is not proof of application consistency.

After approval, run playbooks/restic.yml against the intended backup_hosts inventory group with restic_backup_confirm=true. Check systemctl status nodoitc-restic.timer and journalctl -u nodoitc-restic.service. Monitor nonzero exits and storage capacity. Retention and deletion require separate policy and authorization.

## PostgreSQL consistency

Do not back up a running PostgreSQL data directory as ordinary files. Use an independently managed pg_dump -Fc for each database into a protected staging location, and include completed dumps in paths. Publish a dump by atomic rename only after success; exclude temporary files from backup. pg_dump produces a consistent snapshot of one database, not a synchronized cluster-wide snapshot. Capture globals separately with pg_dumpall --globals-only if required; multiple databases and globals may differ in time. For point-in-time recovery use a separately designed physical backup and WAL archiving solution. Protect dumps as sensitive plaintext before Restic reads them.

## Restore drill

On an isolated authorized recovery host, provision the repository and password files securely. Set RESTIC_REPOSITORY_FILE and RESTIC_PASSWORD_FILE to their protected paths; for rclone configure RCLONE_CONFIG and supply RCLONE_CONFIG_PASS securely from the secret manager without logging it. Run restic snapshots, restic check, then restic restore SNAPSHOT_ID --target /path/to/empty-isolated-directory. Never restore over production. Inspect restored file hashes, permissions and application behavior. For PostgreSQL inspect with pg_restore --list, then restore into a new isolated database and validate queries. Record recovery time and failures; protect and dispose of restored plaintext under the approved policy.

## rclone and TrueNAS

Use a dedicated least-privilege rclone remote or a separately mounted protected TrueNAS dataset. For SMB/NFS, verify mount identity and availability before enabling a local-path repository; a missing mount must not silently redirect writes to the host filesystem. Prefer a dedicated repository subdirectory, monitor capacity and test off-host recovery. TrueNAS snapshots and replication can add a separate recovery layer but do not replace application-consistent backups. Use separate administrative credentials for retention; consider immutable or offline copies. Never put credentials in inventory, command arguments, or logs.

## References

- https://restic.readthedocs.io/en/stable/030_preparing_a_new_repo.html
- https://restic.readthedocs.io/en/stable/050_restore.html
- https://rclone.org/docs/
- https://www.postgresql.org/docs/current/app-pgdump.html