# 18 — Docker for a new user

## 1. Choose access

On a Debian Docker VM with a rootful daemon, the `docker` group is effectively root. Grant it only to trusted administrators. Browser access to Dockhand or Komodo does not require Linux group membership. Do not add it on Proxmox for convenience.

Examples use the existing Linux user `alice`. For creation see [Linux users](15-linux-users.md). The next commands run in the VM's root console; do not prepend sudo as root.

## 2. Authorize Alice

~~~bash
getent group docker
stat -c '%U %G %a' /var/run/docker.sock
~~~

Illustrative output:

~~~text
docker:x:999:
root docker 660
~~~

If the group is absent or the socket belongs to another group, stop and check the installation. If correct:

~~~bash
usermod -aG docker alice
id alice
~~~

Example: `groups=1001(alice),999(docker)`. Numbers vary. `-aG` appends the group without removing others.

Alice must log out and back in. In Alice's new session:

~~~bash
id
docker ps
~~~

A header-only `CONTAINER ID ...` output means no containers are running. `permission denied` means socket access failed; check session groups and socket ownership. Do not use chmod 666.

## 3. Customize Alice's client

Run as Alice, not root. Configuration lives in her home (`~/.docker`), not in the daemon.

~~~bash
docker context ls
~~~

Illustrative output:

~~~text
NAME        DESCRIPTION                 DOCKER ENDPOINT
default *   Current DOCKER_HOST-based   unix:///var/run/docker.sock
~~~

For a recognizable local daemon name, only if the context does not already exist:

~~~bash
docker context create nodoitc-local --docker host=unix:///var/run/docker.sock
docker context use nodoitc-local
docker context show
~~~

The last command should print `nodoitc-local`. The context is for this client; variables such as DOCKER_HOST or DOCKER_CONTEXT can change the target. Verify before operations.

Optional Bash shortcuts: open `nano ~/.bashrc` and add:

~~~text
alias dps='docker ps'
alias dimg='docker image ls'
~~~

Open a new shell and try `dps`. Aliases do not grant permissions.

## 4. Private registry

~~~bash
docker login registry.example.internal
~~~

Replace the name with the real registry. Enter credentials at the prompt, not on the command line. Configure a supported credential helper: without one Docker may store encoded, not encrypted, credentials in `~/.docker/config.json`. Do not publish it. To sign out:

~~~bash
docker logout registry.example.internal
~~~

## 5. Revoke

From the root console:

~~~bash
gpasswd -d alice docker
~~~

Existing sessions may retain the group. Manage session closure and verify after a new login. Revocation does not undo changes made through Docker.

Sources: [Docker post-install](https://docs.docker.com/engine/install/linux-postinstall/), [contexts](https://docs.docker.com/engine/manage-resources/contexts/), [login](https://docs.docker.com/reference/cli/docker/login/).

# Sources and adaptation

- [Proxmox user management](https://github.com/proxmox/pve-docs/blob/master/pveum.adoc): roles, realms and ACLs.
- [DevSec SSH hardening](https://github.com/dev-sec/ansible-ssh-hardening): compare settings; test the role on a guest.
- [Hawser](https://github.com/Finsys/hawser): Standard and Edge modes; verify release and TLS.
- [Komodo Compose](https://github.com/moghtech/komodo/blob/main/docsite/docs/deploy/compose.md): project names for existing stacks.
- [Zot](https://github.com/project-zot/zot): OCI specification and registry documentation.

These are references to verify and adapt. Check the original project's license and version before reusing code.

---
