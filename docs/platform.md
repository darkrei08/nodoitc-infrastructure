# Optional platform

All steps are opt-in. No deployment, restore, Git push, or remote verification was performed here. Review inventory, firewall, disk capacity, package conflicts and maintenance windows first.

## Compose

Install Docker with playbooks/docker.yml only after confirming package changes. Then use playbooks/platform-compose.yml with platform_compose_confirm=true, platform_traefik_image and platform_zot_image (full image references pinned by sha256 digest), and platform_bind_ip (an explicit trusted host IP). Provision /etc/nodoitc/platform/tls/{tls.crt,tls.key,ca.crt} and /etc/nodoitc/platform/htpasswd securely on the host first. Use a certificate valid for both the public registry hostname and zot, signed by the supplied CA; use bcrypt htpasswd. Restrict key and password-file access while ensuring container users can read them. Do not commit these files. The proxy uses file configuration, not the Docker socket; only registry /v2/ routes are configured. Restrict port 443 at the firewall. The registry volume persists across restarts; never remove it without a verified backup. Review changes before rerunning: Compose may recreate containers.

## Independent K3s

Use playbooks/k3s-single.yml with confirm_k3s_install=true, an exact k3s_version and explicit non-overlapping CIDRs and DNS. Each host is an independent cluster, not HA. The bundled ingress and service load balancer are disabled. Keep kubeconfig and server tokens private. Existing installations are not upgraded automatically.

Flux is not installed automatically. The restricted workloads namespace in kubernetes/clusters/standalone is a starting point. Review and copy it to the intended Git repository path. Flux bootstrap installs controllers AND pushes commits; it requires separate explicit authorization for the destination and credentials. Follow https://fluxcd.io/flux/installation/ after approval, selecting the matching path and a dedicated credential. Check flux check and reconciliation status afterward. Do not commit secrets; use a separately managed secret solution.

## Backup and recovery

For default SQLite only, install sqlite3 and age on the host, prepare an existing protected backup directory, and separately retain the age identity offline. Run playbooks/platform-backup.yml with platform_backup_confirm=true, platform_backup_dir and platform_age_recipient to enable a daily timer. Inspect systemctl status k3s-backup.timer and journalctl -u k3s-backup.service; verify an actual encrypted restore in an isolated environment. The script takes an online SQLite backup and copies the server token and optional config; it does not back up application volumes, external databases, registry data, or other host files. Back those up separately with application-consistent procedures. No automatic deletion or retention is configured.

Restore is manual and disruptive: stop K3s in an approved maintenance window, preserve the current server directory, decrypt into a protected temporary directory, inspect it, and restore db/ and token to /var/lib/rancher/k3s/server/ with root-only permissions. Review config.yaml against /etc/rancher/k3s/config.yaml before restoring it. Start the same compatible K3s release, inspect nodes and workloads, and verify application data separately. Never overwrite a live datastore. Follow https://docs.k3s.io/datastore/backup-restore for the selected datastore.

## References

- https://doc.traefik.io/traefik/reference/install-configuration/providers/overview/
- https://zotregistry.dev/v2.1.20/articles/authn-authz/
- https://docs.docker.com/compose/how-tos/use-secrets/
- https://fluxcd.io/flux/installation/