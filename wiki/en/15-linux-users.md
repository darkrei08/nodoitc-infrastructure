# 15 — Linux users and groups: step by step

## Before starting

At the prompt `[root@pve ~]$` you are already root: **do not use sudo**. Do not copy the prompt. `read` waits for input; Ctrl+C interrupts it and can leave the variable empty. We use the concrete name `alice`: replace it consistently with your chosen name.

These steps target an authorized Debian guest. For the Proxmox GUI create a **PVE** user as in [Users and permissions](11-users.md): no Linux account is needed. A Linux user does not automatically get GUI permissions. Avoid changing the PVE host without a plan.

## 1. Check the session

~~~bash
whoami
id
getent passwd alice
~~~

If whoami returns root, use the next commands without sudo. If alice already exists, stop and identify the account; do not recreate it. If using a sudo-enabled administrator, prefix system-changing commands with sudo.

## 2. Create the user from a root console

~~~bash
adduser alice
id alice
~~~

Enter the requested password; it is not displayed. Descriptive fields are optional. Expected: id displays alice and her groups.

Illustrative output:

~~~text
uid=1001(alice) gid=1001(alice) groups=1001(alice)
~~~

If `adduser: The user 'alice' already exists` appears, inspect the existing account instead of recreating it.

## 3. Add the appropriate group

For a shared application group, not administration:

~~~bash
getent group ops-shared
~~~

If it does not exist, create it; then add alice:

~~~bash
groupadd ops-shared
usermod -aG ops-shared alice
id alice
~~~

If the group exists, skip groupadd. `-aG` appends without removing existing groups. Membership alone does not grant file access: the resource also needs permissions or ACLs.

Example `id alice` output (IDs vary):

~~~text
uid=1001(alice) gid=1001(alice) groups=1001(alice),1002(ops-shared)
~~~

`id alice` shows registered groups; inside Alice's session run `id` after a new login. For Docker see [Docker for a new user](18-docker-user.md).

For a new shared directory:

~~~bash
install -d -o root -g ops-shared -m 2770 /srv/nodoitc/shared
ls -ld /srv/nodoitc/shared
~~~

Setgid preserves the group on new files; write access also depends on umask and ACLs.

To remove only group membership without deleting the user:

~~~bash
gpasswd -d alice ops-shared
id alice
~~~

Existing sessions may retain old groups: to revoke access, identify and terminate affected sessions under your policy.

Only for an authorized Debian guest administrator:

~~~bash
usermod -aG sudo alice
~~~

The sudo group grants elevated privileges according to guest policy. Do not add users to docker for convenience: rootful Docker is effectively root access. Log out and back in to activate new group memberships; verify with `id`.

## 4. SSH access

Follow [SSH keys](16-ssh-keys.md). Keep the console open until the new access works.

## Proxmox GUI groups

PVE groups are separate from Linux groups. In Datacenter → Permissions → Groups create a group, add the user and assign an ACL on the guest path. For a new group from an authorized PVE console:

~~~bash
pveum group add guest-auditors
pveum acl modify /vms/123 -group guest-auditors -role PVEAuditor
pveum user modify alice@pve -groups guest-auditors
pveum user permissions alice@pve --path /vms/123
~~~

Replace 123 with an existing guest. `--groups` sets the full list: check and preserve existing memberships. The example assumes alice@pve exists and has no other groups.

---
