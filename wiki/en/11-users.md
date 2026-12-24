# 11 — Users and permissions

## 1. Separate identities

Linux, Proxmox and Komodo users are different identities. Create one identity per person and a separate one per automation. Grant only necessary permissions; verify access before removing the old path.

## 2. Debian Linux

Follow [Linux users and groups step by step](15-linux-users.md). It distinguishes root console from sudo users and uses concrete example names. NodoITC bootstrap already manages holo and ansible: do not recreate them manually. Passwordless sudo for Ansible is root-equivalent.

## 3. Proxmox

In the GUI: Datacenter → Permissions → Users → Add. Choose the correct realm; @pve is not @pam. Under Permissions assign a role at only the required VM/LXC path. For read-only access consider PVEAuditor; verify effective permissions. Enable MFA as supported by the realm.

Example from an authorized PVE console for a new local PVE user and one existing guest:

~~~bash
read -rp "PVE user (without @pve): " PVE_USER
read -rp "Existing guest ID: " GUEST_ID
pveum user add "$PVE_USER@pve"
pveum passwd "$PVE_USER@pve"
pveum acl modify "/vms/$GUEST_ID" -user "$PVE_USER@pve" -role PVEAuditor
pveum user permissions "$PVE_USER@pve" --path "/vms/$GUEST_ID"
~~~

For APIs use a separate privilege-separated token with minimal ACLs; keep its value in the vault. Do not grant Administrator on / for convenience.

## 4. Komodo

Create the first administrator privately as in [Komodo](12-komodo.md). For people use OIDC or controlled local registration; enable new users individually and grant only required resources. Do not share the admin account. Separate observation from deployment or terminal access. Treat Terminal and Action/Resource Sync write access as admin-equivalent; grant them only when explicitly required.

For local login enable KOMODO_LOCAL_AUTH and leave KOMODO_ENABLE_NEW_USERS disabled. The person signs up; the admin opens the user page, enables the user and assigns resource permissions. Verify with a separate login that other resources are inaccessible. Configure a second factor where available.

Sources: [Proxmox VE guide](https://pve.proxmox.com/pve-docs/), [Komodo authentication](https://komo.do/docs/setup/authentication), [Docker post-install](https://docs.docker.com/engine/install/linux-postinstall/).

---
