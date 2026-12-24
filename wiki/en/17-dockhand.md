# 17 — Dockhand on a Docker VM

Dockhand is a Docker management UI, not a Linux or Proxmox user manager. It is an alternative to [Komodo](12-komodo.md) and Doco-CD: assign one deployment owner per stack and do not let Ansible, Dockhand, Komodo and Doco-CD reconcile the same Compose project. Use a dedicated Docker VM, not the Proxmox host.

## 1. Preparation

On the authorized VM check Docker and the socket group:

~~~bash
docker version
docker compose version
stat -c '%g' /var/run/docker.sock
~~~

If you lack access, contact the administrator. Socket access is effectively root. Do not use chmod 666 or expose 2375.

## 2. Private Compose

In a new VM directory save this as compose.yml. Loopback allows access over an SSH tunnel; the socket grants Dockhand control of local Docker.

~~~yaml
services:
  dockhand:
    image: ${DOCKHAND_IMAGE:?set a verified image digest}
    restart: unless-stopped
    group_add:
      - "${DOCKER_GID:?set socket group ID}"
    ports:
      - "127.0.0.1:3000:3000"
    volumes:
      - /var/run/docker.sock:/var/run/docker.sock
      - dockhand-data:/app/data
volumes:
  dockhand-data:
~~~

Enter a verified digest-pinned fnsys/dockhand image and the GID returned by stat:

~~~bash
read -rp "Dockhand image with digest: " DOCKHAND_IMAGE
read -rp "Docker socket GID: " DOCKER_GID
export DOCKHAND_IMAGE DOCKER_GID
docker compose -f compose.yml config --quiet
~~~

Only after review and authorization:

~~~bash
docker compose -f compose.yml up -d
docker compose -f compose.yml ps
~~~

Example: the service should show `Up` in STATUS. If it shows `Exited`, inspect logs locally with `docker compose -f compose.yml logs --tail 50` without publishing secrets.

Keep non-secret values for restarts, for example in a local .env excluded from Git. If the GID does not suffice, check permissions and image version in the manual; do not blindly increase privileges.

## 3. First login

From the PC, replace alice and the host with your verified SSH access:

~~~bash
ssh -N -L 3000:127.0.0.1:3000 alice@192.0.2.10
~~~

Open http://127.0.0.1:3000 on the PC. Authentication is disabled on first startup: immediately go to Settings → Authentication, enable it and create the first admin. Prevent access by other local users during setup. In Profile enable MFA if available and save recovery codes.

To create more users use Settings → Authentication → Users. In Free edition all authenticated users have admin access; environment-scoped RBAC requires Enterprise. Do not create supposed read-only users in Free.

## 4. Other servers

In Settings → Environments add an environment. Unix Socket is local; Hawser Edge connects outbound from the remote node. Generate the token in the UI, store it in the vault and follow the matching Hawser manual with verified TLS. Never publish the Docker socket. A read-only proxy cannot deploy stacks.

Inventory volumes and backups before managing Zot or existing stacks; do not blindly redeploy them.

Source: [Dockhand manual](https://dockhand.pro/manual/).

---
