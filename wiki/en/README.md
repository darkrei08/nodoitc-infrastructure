# NodoITC — Unified operations guide

[Italiano](../it/README.md)

A guide for people and agents. Follow the chapters appropriate to your role. Identify the target system and obtain authorization before operating on live systems. Values and outputs are illustrative.

<a name="learning-path"></a>

## Progressive learning path

| Phase | Goal | Read before acting |
|---|---|---|
| 0 | Prepare the controller and understand boundaries | [00](#chapter-00), [07](#chapter-07) |
| 1 | Understand identities, keys and secrets | [11](#chapter-11), [15](#chapter-15), [16](#chapter-16), [05](#chapter-05) |
| 2 | Prepare one node and verify private networking | [01](#chapter-01), [09](#chapter-09), [10](#chapter-10) |
| 3 | Verify backup and isolated recovery | [04](#chapter-04) |
| 4 | Evaluate optional services after recovery works | [08](#chapter-08), [12](#chapter-12), [17](#chapter-17), [18](#chapter-18) |
| 5 | Bound agent work | [19](#chapter-19), [contract](../../AGENTS.md), [prompt](../../agents/MASTER-PROMPT.md) |
| 6 | Assess release readiness | [20](#chapter-20) |

Do not run every command in sequence: each phase requires the preceding prerequisites. Optional phases are not required for bootstrap.

## Contents

- [00 — Initial configuration](#chapter-00)
- [01 — Operations runbook](#chapter-01)
- [02 — Agent contract](#chapter-02)
- [03 — Optional services](#chapter-03)
- [04 — Backup and recovery](#chapter-04)
- [05 — Manage secrets](#chapter-05)
- [06 — Optional platform](#chapter-06)
- [07 — Architecture and boundaries](#chapter-07)
- [08 — Proxmox and existing Zot](#chapter-08)
- [09 — Tailscale: DNS, subnet, exit and relay](#chapter-09)
- [10 — SSH and post-quantum](#chapter-10)
- [11 — Users and permissions](#chapter-11)
- [12 — Komodo and Docker socket proxy](#chapter-12)
- [13 — Firewall and sysctl: targeted configuration](#chapter-13)
- [14 — Advanced networking: avoid overlapping roles](#chapter-14)
- [15 — Linux users and groups: step by step](#chapter-15)
- [16 — SSH keys and hardening step by step](#chapter-16)
- [17 — Dockhand on a Docker VM](#chapter-17)
- [18 — Docker for a new user](#chapter-18)
- [19 — Optional agents](#chapter-19)
- [20 — Release verification](#chapter-20)

---

<a name="chapter-00"></a>

## 00 — Initial configuration

### 1. Prepare the controller

Use Debian 12/13, including WSL. Run these commands on the controller, not on VPS hosts.

~~~bash
sudo apt update
sudo apt install -y ansible-core openssh-client git gh python3 nano
gh auth login
mkdir -p ~/projects
cd ~/projects
gh repo clone darkrei08/nodoitc-infrastructure
cd nodoitc-infrastructure
ansible --version
git status --short --branch
~~~

If you already have a checkout, use it rather than cloning over it. Expect the correct repository and no unexpected changes.

### 2. Configure the first node

Copy the local inventory and edit addresses. These values are examples, not real IPs.

~~~bash
cp -n inventory/bootstrap.yml inventory/bootstrap.local.yml
nano inventory/bootstrap.local.yml
~~~

~~~yaml
all:
  children:
    vps:
      hosts:
        vps-01:
          ansible_host: "PUBLIC_IP_01"
        vps-02:
          ansible_host: "PUBLIC_IP_02"
        vps-03:
          ansible_host: "PUBLIC_IP_03"
~~~

~~~bash
ansible-inventory -i inventory/bootstrap.local.yml --graph
ansible-playbook -i inventory/bootstrap.local.yml playbooks/bootstrap.yml --syntax-check
~~~

Expect three hosts and valid syntax. This does not test connectivity.

### 3. Prepare identities and access

Follow runbook step 1 to generate keys. Do not overwrite existing keys. Verify the fingerprint through the provider console before accepting SSH. Copy only the public key using the provider's permitted method.

Bootstrap grants root-equivalent sudo to automation. It requires approval and a recovery console. Do not proceed on an existing host without checking accounts and backups.

### 4. Configure private networking

After Tailscale enrollment, copy and edit the inventory:

~~~bash
cp -n inventory/hosts.yml inventory/hosts.local.yml
nano inventory/hosts.local.yml
ansible-inventory -i inventory/hosts.local.yml --graph
~~~

Replace each ansible_host with its actual Tailscale IP. Restrict relays, docker_hosts and k3s_hosts to intended hosts. For Restic add under children:

~~~yaml
    backup_hosts:
      hosts:
        vps-01:
~~~

Add agent_hosts only when approved. Do not put passwords or keys in inventory.

~~~bash
ansible vps -i inventory/hosts.local.yml -m ping -u ansible --private-key ~/.ssh/nodoitc-automation --limit vps-01
~~~

Expect SUCCESS. If it fails, retain recovery access and check routing, grants, SSH and fingerprints.

### 5. Apply and verify

Follow the [runbook](#chapter-01) for bootstrap, baseline and Tailscale, one node at a time. Configure [secrets](#chapter-05) and test [recovery](#chapter-04) before [services](#chapter-03).

Record Git revision, host, authorization, results and unexecuted checks. Do not publish local inventories or credentials.

---

<a name="chapter-01"></a>

## 01 — Operations runbook

### Preparation

Prerequisites: Debian 12/13 or WSL Debian, private GitHub access, provider console, recoverable backup and authorization for the individual host. Apply commands change the host: stop without authorization.

```bash
cat /etc/os-release
sudo apt update
sudo apt install -y ansible-core openssh-client git gh python3 python3-venv nano
gh auth login
mkdir -p ~/projects
cd ~/projects
gh repo clone darkrei08/nodoitc-infrastructure
cd nodoitc-infrastructure
git status --short --branch
ansible --version
```

Expected: clean checkout and working Ansible. If the repository already exists, use the existing checkout without overwriting it.

### Identity and inventory

Generate distinct keys only if absent. Use strong passphrases. The automation key is root-equivalent through sudo. Copy only .pub files.

```bash
umask 077
mkdir -p ~/.ssh
ssh-keygen -t ed25519 -a 64 -f ~/.ssh/nodoitc-admin
ssh-keygen -t ed25519 -a 64 -f ~/.ssh/nodoitc-automation
eval "$(ssh-agent -s)"
ssh-add ~/.ssh/nodoitc-admin ~/.ssh/nodoitc-automation
cp ~/.ssh/nodoitc-admin.pub keys/admin.pub
cp ~/.ssh/nodoitc-automation.pub keys/automation.pub
cp inventory/bootstrap.yml inventory/bootstrap.local.yml
nano inventory/bootstrap.local.yml
ansible-inventory -i inventory/bootstrap.local.yml --graph
```

Replace documentation addresses with real IPs. Keep the vps-01, vps-02, vps-03 names. Do not commit local inventories or keys.

### Verify SSH

Run the first command in the provider console. Compare its fingerprint with SSH's prompt. Use ssh-copy-id only if the provider permits initial root access; otherwise follow the provider recovery procedure. Never disable host key checking.

```bash
# Provider console
ssh-keygen -lf /etc/ssh/ssh_host_ed25519_key.pub
```

```bash
# Controller: replace with the verified address
read -rp "VPS 01 public IP: " IP1
ssh-copy-id -i ~/.ssh/nodoitc-admin.pub "root@$IP1"
ssh -i ~/.ssh/nodoitc-admin "root@$IP1"
```

### Canary bootstrap

This creates accounts and grants passwordless sudo to automation. Verify key ownership first. Keep the console open. Unmanaged existing accounts are rejected.

```bash
ansible-playbook -i inventory/bootstrap.local.yml playbooks/bootstrap.yml \
  --syntax-check
# Apply only with approval
ansible-playbook -i inventory/bootstrap.local.yml playbooks/bootstrap.yml \
  --limit vps-01 --private-key ~/.ssh/nodoitc-admin \
  -e confirm_automation_root=true
ssh -i ~/.ssh/nodoitc-admin "holo@$IP1"
```

Set a strong local password for holo from the console if needed for sudo. Run sudo -v in the holo session, then exit. The following must return uid=0.

```bash
ssh -i ~/.ssh/nodoitc-automation "ansible@$IP1" 'sudo -n id'
```

### Audit and baseline

Audit is read-only. Review the preview before applying. Check mode is incomplete: it does not guarantee no effects. Repeat the baseline and investigate unexpected changes.

```bash
ansible-playbook -i inventory/bootstrap.local.yml playbooks/audit.yml \
  -u ansible --private-key ~/.ssh/nodoitc-automation --limit vps-01
ansible-playbook -i inventory/bootstrap.local.yml playbooks/base.yml \
  -u ansible --private-key ~/.ssh/nodoitc-automation --limit vps-01 --check --diff
# Apply only after approval
ansible-playbook -i inventory/bootstrap.local.yml playbooks/base.yml \
  -u ansible --private-key ~/.ssh/nodoitc-automation --limit vps-01
```

### Private network

Install Tailscale on the canary, then authenticate from the authorized SSH session. Complete login using the returned link. Install and authenticate Tailscale on the controller too, or verify reachability via Windows.

```bash
ansible-playbook -i inventory/bootstrap.local.yml playbooks/tailscale-install.yml \
  -u ansible --private-key ~/.ssh/nodoitc-automation --limit vps-01
ssh -t -i ~/.ssh/nodoitc-automation "ansible@$IP1" \
  'sudo tailscale up --hostname=vps-01'
ssh -i ~/.ssh/nodoitc-automation "ansible@$IP1" 'tailscale status; tailscale ip -4'
cp inventory/hosts.yml inventory/hosts.local.yml
nano inventory/hosts.local.yml
```

Enter actual Tailscale IPs. Configure grants in the console without replacing the existing policy. Verify private SSH before changing firewall or public access.

```bash
read -rp "VPS 01 Tailscale IP: " TS1
ssh -i ~/.ssh/nodoitc-automation "ansible@$TS1" 'sudo -n id'
ansible vps -i inventory/hosts.local.yml -m ping -u ansible \
  --private-key ~/.ssh/nodoitc-automation --limit vps-01
```

Expected SUCCESS. Optional relays require grants and a reachable UDP port. Review the example policy before merging it.

```bash
ansible-playbook -i inventory/hosts.local.yml playbooks/relays.yml \
  -u ansible --private-key ~/.ssh/nodoitc-automation --limit vps-01 \
  -e confirm_relay_config=true
```

### Secrets

Store the Vault password in a password manager, separate from the file. Vault does not protect output or memory. Use no_log for sensitive tasks. Never pass passwords as arguments. This creates an external encrypted file; it does not configure services automatically.

```bash
umask 077
ansible-vault create ~/nodoitc-secrets.yml
ansible-vault edit ~/nodoitc-secrets.yml
# Only for a playbook that consumes these variables:
# ansible-playbook ... -e @~/nodoitc-secrets.yml --ask-vault-pass
```

### Backups and services

Before services, prepare the Restic repository, protected credentials and backup_hosts group as described in [backup](../../docs/backup-recovery.md). Test restore on an isolated host. Stop without proof. Docker is optional and changes the host.

```bash
# Only after preparing the backup configuration and approving the node
ansible-playbook -i inventory/hosts.local.yml playbooks/restic.yml \
  -u ansible --private-key ~/.ssh/nodoitc-automation --limit vps-01 \
  -e restic_backup_confirm=true
# On an approved Docker host only
ansible-playbook -i inventory/hosts.local.yml playbooks/docker.yml \
  -u ansible --private-key ~/.ssh/nodoitc-automation --limit vps-01 \
  -e confirm_docker_install=true
```

Explicitly add the node to backup_hosts and docker_hosts before the relevant commands. Follow [platform](../../docs/platform.md) and [GitOps](../../docs/gitops.md) for TLS, registry, K3s and Argo CD; standalone is not HA.

### Roll out and recover

Repeat steps 2–7 for vps-02 and vps-03, one at a time, changing IP, hostname and --limit. On failure stop, retain console access and compare state against backups. Never restore over live data. Rotate exposed credentials at the service.

For relay-only rollback, from the authorized session:

```bash
sudo tailscale set --relay-server-port=""
tailscale status
```

Record outcome, host, Git revision and checks without secrets. Consult [readiness](../../docs/readiness.md) before release.

---

<a name="chapter-02"></a>

## 02 — Agent contract

### Purpose

Guidance for LLM agents reading or proposing changes to NodoITC. It grants no operational authority. User instructions and applicable policies take precedence.

### Sequence

1. **IT:** Leggi [indice](README.md), [runbook](#chapter-01), inventario e playbook interessato. Verifica branch e diff. **EN:** Read the index, runbook, inventory and relevant playbook. Check branch and diff.
2. **IT:** Distingui lettura, simulazione e modifica. Prima di accessi remoti richiedi destinazione, operazione e credenziale autorizzate. **EN:** Distinguish read, simulation and mutation. Require authorization for remote destination, operation and credential.
3. **IT:** Non stampare secret, output di debug sensibile, kubeconfig o chiavi. Non usare credenziali ambientali. **EN:** Never print secrets, sensitive debug output, kubeconfigs or keys. Do not reuse ambient credentials.
4. **IT:** Usa un solo canary e verifica accesso di recupero. Non aggirare guardie, controlli SSH o conferme. **EN:** Use one canary and verify recovery access. Never bypass guards, SSH checks or confirmations.
5. **IT:** Esegui verifiche locali pertinenti; separa risultati osservati da ipotesi e attività non eseguite. **EN:** Run relevant local checks; separate observed results from assumptions and unexecuted work.

```bash
git status --short --branch
git diff --stat
ansible-inventory -i inventory/bootstrap.yml --graph
ansible-playbook -i inventory/bootstrap.yml playbooks/bootstrap.yml --syntax-check
```

### Passaggio di consegne

```yaml
scope: local-read-only
git_revision: "<commit>"
target: "<logical-host-or-none>"
authorization: "<reference-or-none>"
checks:
  - command: "<non-secret command>"
    result: "passed | failed | not-run"
changes: []
risks: []
next_step: "<specific action>"
```

---

<a name="chapter-03"></a>

## 03 — Optional services

### Preconditions

Complete the [runbook](#chapter-01) first. Select an authorized host and include it in the appropriate local inventory groups. These commands make real changes; do not run them all together. Check ports, volumes, backups and conflicts first.

### Docker

The docker_hosts group selects nodes. The playbook rejects some conflicting installations; it does not migrate existing volumes. Verify the service on the node after installation.

```bash
ansible-playbook -i inventory/hosts.local.yml playbooks/docker.yml \
  -u ansible --private-key ~/.ssh/nodoitc-automation --limit vps-01 \
  -e confirm_docker_install=true
ssh -i ~/.ssh/nodoitc-automation "ansible@$TS1" 'sudo docker version; sudo docker compose version'
```

### Traefik and Zot

Prepare certificates, CA and htpasswd under /etc/nodoitc/platform on the host. Verify image digests and the IPv4 bind. The role does not generate certificates. Define non-secret platform_traefik_image, platform_zot_image and platform_bind_ip in a reviewed local file. See [platform](../../docs/platform.md) for TLS requirements.

```bash
# platform.local.yml must contain reviewed values; do not store secrets here.
ansible-playbook -i inventory/hosts.local.yml playbooks/platform-compose.yml \
  -u ansible --private-key ~/.ssh/nodoitc-automation --limit vps-01 \
  -e @platform.local.yml -e platform_compose_confirm=true
```

### K3s and Argo CD

K3s is standalone per host, not HA. Select a k3s_hosts node and non-overlapping CIDRs. Choose a verified exact release and supply k3s_version. Installation changes services and networking; check disk, ports and recovery first. Argo requires Helm 3 and a local kubeconfig; it does not configure SSO.

```bash
read -rp "Approved K3s version: " K3S_VERSION
ansible-playbook -i inventory/hosts.local.yml playbooks/k3s-single.yml \
  -u ansible --private-key ~/.ssh/nodoitc-automation --limit vps-02 \
  -e confirm_k3s_install=true -e "k3s_version=$K3S_VERSION"
# Separate approval after validating the cluster:
ansible-playbook -i inventory/hosts.local.yml playbooks/argocd.yml \
  -u ansible --private-key ~/.ssh/nodoitc-automation --limit vps-02 \
  -e argocd_install_confirm=true -e argocd_kubeconfig=/etc/rancher/k3s/k3s.yaml
```

Check nodes, pods, SSO and applications from an authorized administrative session. GitOps templates do not automatically sync. Kestra and agents require dedicated credentials and isolation: [Kestra](../../docs/kestra.md), [AI](../../docs/ai-operations.md).

---

<a name="chapter-04"></a>

## 04 — Backup and recovery

### Prepare

Restic requires an existing repository and authorized destination. On the node prepare /etc/nodoitc/restic as root:root 0700, with repository, password and paths files root:root 0400 or 0600. The paths file contains one absolute path per line. Rclone also requires encrypted configuration and protected password. Never commit secrets.

Keep an independent password copy in the password manager. Verify the external mount before enabling the timer. Add the node to backup_hosts in the local inventory.

```bash
ansible-playbook -i inventory/hosts.local.yml playbooks/restic.yml \
  -u ansible --private-key ~/.ssh/nodoitc-automation --limit vps-01 \
  -e restic_backup_confirm=true
ssh -i ~/.ssh/nodoitc-automation "ansible@$TS1" \
  'sudo systemctl status nodoitc-restic.timer --no-pager'
```

### Isolated drill

On an authorized recovery host, configure RESTIC_REPOSITORY_FILE and RESTIC_PASSWORD_FILE with protected paths. For rclone configure the backend as in [backup](../../docs/backup-recovery.md). Select a snapshot and an empty isolated directory. The following commands read the repository and write only to the drill destination.

```bash
restic snapshots
restic check
read -rp "Snapshot ID: " SNAPSHOT
read -rp "Empty isolated recovery directory: " RECOVERY_DIR
# Verify the selected destination is empty and not a production path first.
restic restore "$SNAPSHOT" --target "$RECOVERY_DIR"
```

Compare hashes, permissions and application data. For PostgreSQL restore native dumps into a new isolated database; copying live files does not guarantee consistency. Record duration, snapshot, result and actions without secrets. Stop rollout on failure. Never restore over production.

---

<a name="chapter-05"></a>

## 05 — Manage secrets

### Local Vault

Vault encrypts the file at rest. It does not automatically configure services. Store the Vault password in a password manager, separate from the file. Never put real secrets in examples, inventory or shell arguments.

```bash
umask 077
ansible-vault create ~/nodoitc-secrets.yml
ansible-vault edit ~/nodoitc-secrets.yml
```

For a playbook that consumes these variables, add `-e @~/nodoitc-secrets.yml --ask-vault-pass`. Current playbooks do not automatically configure services from this file. Use `no_log: true` for sensitive tasks; avoid `--diff` for secrets.

### Keys and recovery

Private SSH keys stay on the controller. The automation key has root-equivalent sudo privileges: restrict access and keep a protected recovery copy. Provision Restic passwords and TLS certificates on the host with restrictive permissions via an authorized channel.

### Rotation

1. Revoke exposed credentials at the service.
2. Generate replacement credentials and update authorized consumers.
3. Verify access and record the outcome without secret values.
4. Remove obsolete copies under policy. Deleting a secret from Git does not revoke it.

---

<a name="chapter-06"></a>

## 06 — Optional platform

### Traefik and Zot

Prerequisites: working Docker, available port 443, backup and approval. The role does not generate certificates. Securely provision `/etc/nodoitc/platform/tls/{tls.crt,tls.key,ca.crt}` and `/etc/nodoitc/platform/htpasswd` on the host. Verify certificate names, CA and permissions for the processes that need access.

Create `platform.local.yml` on the controller with complete digest-pinned images and a trusted IPv4 address:

```yaml
platform_traefik_image: "REGISTRY/IMAGE@sha256:DIGEST"
platform_zot_image: "REGISTRY/IMAGE@sha256:DIGEST"
platform_bind_ip: "100.64.0.10"
```

Replace placeholders with real 64-character hexadecimal digests and the host's address. The current guard accepts IPv4 only. After review:

```bash
ansible-playbook -i inventory/hosts.local.yml playbooks/platform-compose.yml \
  -u ansible --private-key ~/.ssh/nodoitc-automation --limit vps-01 \
  -e @platform.local.yml -e platform_compose_confirm=true
```

On the host check `sudo docker compose -f /opt/nodoitc-platform/compose.yml ps`. Test TLS and authentication from an authorized client; do not disable TLS verification. Do not remove volumes during rollback.

### K3s and GitOps

Each K3s installation is independent. Check version, disk, CIDRs and DNS in inventory. After backup and approval choose an exact release:

```bash
read -rp "Approved K3s version: " K3S_VERSION
ansible-playbook -i inventory/hosts.local.yml playbooks/k3s-single.yml \
  -u ansible --private-key ~/.ssh/nodoitc-automation --limit vps-02 \
  -e confirm_k3s_install=true -e "k3s_version=$K3S_VERSION"
```

On the host verify `sudo k3s kubectl get nodes`. Argo CD requires Helm 3 and a local kubeconfig; it does not configure SSO. Read [GitOps](../../docs/gitops.md) before installation. Three standalone clusters are not HA.

### Kestra and agents

Workflows and agent services are examples requiring isolated validation. See [Kestra](../../docs/kestra.md) and [AI](../../docs/ai-operations.md). Do not enable timers, credentials or production access without separate approval.

---

<a name="chapter-07"></a>

## 07 — Architecture and boundaries

### Initial decision

Separate management, transport and services. Keep Proxmox as the hypervisor; do not install Docker or Zot directly on the PVE host. Prefer a dedicated VM for untrusted Docker workloads or workloads requiring privileges. An unprivileged LXC is lightweight but shares the host kernel. Do not enable nesting or devices without a need.

| Component | Suggested location | Responsibility |
|---|---|---|
| Proxmox | Physical host | VMs, LXCs, storage and backups |
| Tailscale | Controller and nodes; dedicated router if needed | Private networking, approved routes |
| Existing Zot | Leave in place until inventoried | OCI images, TLS, authentication |
| New Docker | Dedicated VM; LXC only after assessment | Containerized services |
| VPS | Separate nodes | Ansible and workloads by role |

A subnet router is not an exit node. A peer relay is not an application proxy. None is required when clients can connect directly.

### Before changes

1. Record VLANs/CIDRs, DNS, management addresses, CTID/VMID, storage and service owners outside Git.
2. Identify registry consumers and data location. Verify a restore before migration.
3. Draw required flows: controller → SSH; clients → registry HTTPS; router → authorized LAN.
4. Make one change at a time with a recovery console available.

Proxmox and TrueNAS are outside the current automatic playbooks. The following commands are manual procedures, not a verified deployment.

Sources: [Proxmox VE](https://pve.proxmox.com/pve-docs/), [Tailscale subnet routers](https://tailscale.com/docs/features/subnet-routers).

---

<a name="chapter-08"></a>

## 08 — Proxmox and existing Zot

### 1. Inventory without changes

From the authorized Proxmox console:

~~~bash
pveversion
pct list
qm list
pvesm status
~~~

Select the actual CTID from the list, then inspect configuration locally (it may contain sensitive data):

~~~bash
read -rp "Existing CTID: " CTID
pct config "$CTID"
~~~

Open the container console in the GUI. Identify the service, port, volume and startup method. If it uses Docker:

~~~bash
sudo docker ps --format 'table {{.Names}}\t{{.Image}}\t{{.Ports}}'
~~~

Do not publish inspect output, environment variables or configuration files. For systemd, identify the actual unit locally; do not assume Docker.

### 2. Connect without reinstalling

Keep existing images, volumes, credentials and TLS. On an authorized client enter the real registry DNS name:

~~~bash
read -rp "Registry HTTPS hostname: " REGISTRY
getent hosts "$REGISTRY"
curl --silent --show-error --output /dev/null --write-out '%{http_code}\n' "https://$REGISTRY/v2/"
~~~

HTTP 200 or 401 indicates a service response; 401 requires authentication. Verify certificate hostname and trust. For a private CA use the approved bundle with --cacert, never --insecure.

Configure a client credential helper first. Use a dedicated least-privilege account and enter the password at the prompt:

~~~bash
docker login "$REGISTRY"
read -rp "Known image reference with @sha256:...: " IMAGE_REF
docker pull "$IMAGE_REF"
~~~

A successful login does not prove recovery. Use a previously verified digest.

### Private network connection

If the registry is LAN-only, prefer a limited subnet route through the dedicated router described in [Tailscale](#chapter-09). Keep the existing HTTPS name through split DNS. Alternatively install Tailscale in the guest for a dedicated tailnet endpoint; verify that the client-facing name is covered by the certificate. Neither option needs an exit node.

For a separate Ansible check, after verifying access and the fingerprint, create a local inventory:

~~~yaml
all:
  hosts:
    zot-observe:
      ansible_host: registry.example.internal
      ansible_user: existing-admin
~~~

Replace values with real ones, save as inventory/lab.local.yml and verify:

~~~bash
ansible -i inventory/lab.local.yml zot-observe -m ping
~~~

Ansible ping requires Python in the guest and authorized SSH access. Do not run bootstrap or provisioning playbooks on the existing container.

### 3. New environment only if needed

Create a dedicated Debian VM in the Proxmox GUI for stronger isolation. For LXC select unprivileged mode and backed-up storage; assess requirements before enabling nesting. Do not change the existing Zot container. For Tailscale in LXC see [Tailscale](#chapter-09).

The platform-compose.yml playbook creates a separate stack: it does not adopt an existing registry. Review ports, volumes, digests, certificates and backups before use; never attach existing data blindly.

### Recovery

Back up configuration, data and secrets separately in protected storage. Test restoration in isolation and verify a pull. Do not delete volumes or run garbage collection during integration.

Sources: [Zot authentication and TLS](https://zotregistry.dev/v2.1.12/articles/authn-authz/), [Proxmox guide](https://pve.proxmox.com/pve-docs/).

---

<a name="chapter-09"></a>

## 09 — Tailscale: DNS, subnet, exit and relay

### Choose the function

| Goal | Function |
|---|---|
| Reach nodes by name | MagicDNS for tailnet devices |
| Reach a LAN IP without a client | Subnet router with approved route |
| Resolve existing LAN names | Split DNS to a reachable LAN resolver |
| Route Internet traffic through a node | Exit node, approved and selected by client |
| Improve non-direct connections | Peer relay, otherwise DERP |

MagicDNS is not LAN multicast discovery: mDNS and broadcast normally do not cross the tailnet. Use managed unicast DNS and specific routes for LAN services; do not expose the entire LAN for convenience.

### 1. Verify from the client

~~~bash
tailscale status
tailscale ip -4
read -rp "Tailnet node name: " NODE
tailscale ping "$NODE"
getent hosts "$NODE"
~~~

Enable MagicDNS in the tailnet DNS console. Verify the full name if the short name is ambiguous. For a name such as registry.home.example configure split DNS for the LAN domain to a resolver holding that record; both resolver and service must be reachable through routes and grants.

### 2. Dedicated router on Proxmox

Use a small VM or dedicated unprivileged LXC. For LXC, in Proxmox GUI → Resources → Add → Device Passthrough add /dev/net/tun; stopping and starting the container requires a maintenance window. Do not make it privileged. Install Tailscale inside the guest using the official guide.

On the Linux router, after verifying firewall and authorization, enable persistent forwarding according to the official guide. Enter only the required subnet:

First inspect existing configuration:

~~~bash
sysctl net.ipv4.ip_forward net.ipv6.conf.all.forwarding
~~~

If needed, use sudoedit to create /etc/sysctl.d/99-nodoitc-forward.conf with the following content (the second line is for IPv6). First verify the firewall denies unauthorized forwarding:

~~~text
net.ipv4.ip_forward = 1
net.ipv6.conf.all.forwarding = 1
~~~

Apply only after review:

~~~bash
sudo sysctl -p /etc/sysctl.d/99-nodoitc-forward.conf
~~~

The following command replaces advertised routes: include any other approved routes in the list.

~~~bash
read -rp "Authorized LAN CIDR: " LAN_CIDR
sudo tailscale set --advertise-routes="$LAN_CIDR"
~~~

Approve the route in Machines → Subnets and restrict access with grants. On a Linux client that needs the route:

~~~bash
sudo tailscale set --accept-routes=true
~~~

Verify an authorized service port. The router normally uses SNAT: the LAN service may see the router IP. For high availability design redundant routers and test failover.

### 3. Optional exit node

It is not needed to reach Zot. On a dedicated node with forwarding and firewall verified:

~~~bash
sudo tailscale set --advertise-exit-node
~~~

Approve in the console and allow use in policy. On the authorized client:

~~~bash
read -rp "Exit node Tailscale IP: " EXIT_IP
sudo tailscale set --exit-node="$EXIT_IP"
# Return to the normal connection:
sudo tailscale set --exit-node=
~~~

Local LAN access while using an exit node is disabled by default; enable only if needed and assessed. An exit node is not a subnet router substitute.

### 4. Optional peer relay

Measure with tailscale ping and status first. A relay needs a supported version (at least 1.86), reachable UDP and a grant with the tailscale.com/cap/relay capability. policies/peer-relay.example.hujson is an example to merge, not a replacement policy. The relays.yml playbook sets a port on enrolled nodes; it does not configure grants or firewalls.

Sources: [MagicDNS](https://tailscale.com/docs/features/magicdns), [subnet](https://tailscale.com/docs/features/subnet-routers), [exit](https://tailscale.com/docs/features/exit-nodes/configure), [relay](https://tailscale.com/docs/features/peer-relay), [LXC](https://tailscale.com/docs/features/containers/lxc/lxc-unprivileged).

---

<a name="chapter-10"></a>

## 10 — SSH and post-quantum

For key creation, copying and key managers, follow [SSH keys step by step](#chapter-16).

### What it protects

OpenSSH 9.0 offers hybrid post-quantum key exchange by default; 9.9 adds mlkem768x25519-sha256, preferred by default from 10.0. Verify actual versions and negotiation. Key exchange does not automatically make authentication signatures post-quantum: Ed25519 remains classical.

### 1. Local verification

On the Linux/WSL controller:

~~~bash
ssh -V
ssh -Q kex
~~~

On an authorized node, from its local console:

~~~bash
sudo sshd -t
sudo sshd -T | grep -E '^(kexalgorithms|passwordauthentication|permitrootlogin|pubkeyauthentication) '
~~~

Effective output may depend on Match and Include: for conditional cases also check sshd -T -C with the real user, host and address. Do not force a single KEX without checking all clients.

### 2. Verify negotiation

Only with an authorized destination and a fingerprint verified from the console:

~~~bash
read -rp "Authorized SSH host: " SSH_HOST
ssh -vv -o BatchMode=yes "$SSH_HOST" true
~~~

Look for "kex: algorithm:" in the output. If it contains mlkem768x25519-sha256 or a supported sntrup hybrid, that session negotiated a hybrid KEX. If absent, update through supported repositories and check overrides. Do not disable host key checking. Review logs before sharing.

### 3. Harden without losing access

1. Keep the provider console and a working session open.
2. Verify key access for the administrator and Ansible account, and expected sudo access.
3. Consider PasswordAuthentication no and PermitRootLogin no only after tests; apply through managed configuration and validate with sshd -t before reloading the service.
4. Open a second session over the private network. Only then verify the firewall and consider removing public access. Recover from the console if needed.

Protect private keys with passphrases, separate human and automation identities, and keep recovery offline. The current role does not enforce a post-quantum KEX: this is a verification procedure, not a guarantee.

Source: [OpenSSH post-quantum cryptography](https://www.openssh.org/pq.html).

---

<a name="chapter-11"></a>

## 11 — Users and permissions

### 1. Separate identities

Linux, Proxmox and Komodo users are different identities. Create one identity per person and a separate one per automation. Grant only necessary permissions; verify access before removing the old path.

### 2. Debian Linux

Follow [Linux users and groups step by step](#chapter-15). It distinguishes root console from sudo users and uses concrete example names. NodoITC bootstrap already manages holo and ansible: do not recreate them manually. Passwordless sudo for Ansible is root-equivalent.

### 3. Proxmox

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

### 4. Komodo

Create the first administrator privately as in [Komodo](#chapter-12). For people use OIDC or controlled local registration; enable new users individually and grant only required resources. Do not share the admin account. Separate observation from deployment or terminal access.

For local login enable KOMODO_LOCAL_AUTH and leave KOMODO_ENABLE_NEW_USERS disabled. The person signs up; the admin opens the user page, enables the user and assigns resource permissions. Verify with a separate login that other resources are inaccessible. Configure a second factor where available.

Sources: [Proxmox VE guide](https://pve.proxmox.com/pve-docs/), [Komodo authentication](https://komo.do/docs/setup/authentication), [Docker post-install](https://docs.docker.com/engine/install/linux-postinstall/).

---

<a name="chapter-12"></a>

## 12 — Komodo and Docker socket proxy

### Boundaries

Komodo Core manages resources and users; Periphery executes operations on Docker nodes. Prefer a dedicated VM for Core and its database. Periphery with Docker access is highly privileged: the docker group is effectively root. A :ro socket mount does not make the API read-only.

### 1. Prepare Core

Follow the [official MongoDB procedure](https://komo.do/docs/setup/mongo) on a dedicated VM with recent Docker Compose. Download all three files from the same verified release tag; never commit secrets:

~~~bash
mkdir -p ~/komodo && chmod 700 ~/komodo
cd ~/komodo
read -rp "Verified Komodo release tag: " TAG
curl -fsSLo mongo.compose.yaml "https://raw.githubusercontent.com/moghtech/komodo/$TAG/compose/mongo.compose.yaml"
curl -fsSLo core.env "https://raw.githubusercontent.com/moghtech/komodo/$TAG/compose/core.env"
curl -fsSLo periphery.env "https://raw.githubusercontent.com/moghtech/komodo/$TAG/compose/periphery.env"
chmod 600 core.env periphery.env
~~~

Check files against the release documentation. Edit core.env and periphery.env: strong database and admin passwords, KOMODO_HOST, protected backup path, verified image versions and encryption keys as documented. Never use defaults. Bind port 9120 to loopback or an explicit private IP in Compose; configure TLS on the reverse proxy before access. The official file may include Periphery with socket and /proc mounts: assess those privileges before starting.

~~~bash
docker compose -p komodo -f mongo.compose.yaml --env-file core.env --env-file periphery.env config --quiet
# Only after deployment review and authorization:
docker compose -p komodo -f mongo.compose.yaml --env-file core.env --env-file periphery.env up -d
docker compose -p komodo -f mongo.compose.yaml --env-file core.env --env-file periphery.env ps
~~~

Log in as the initial admin over the private network. Configure users and back up the database and encryption key separately. Review output and logs before sharing.

### 2. Connect another node

In Settings → Onboard create an onboarding key. Follow [Connect More Servers](https://komo.do/docs/setup/connect-servers) for the installed version: Periphery can connect outbound to Core over TLS. Keep the key in a protected file and remove it after use. Download the script from the installed release tag:

~~~bash
read -rp "Verified release tag: " TAG
curl -fsSLo setup-periphery.py "https://raw.githubusercontent.com/moghtech/komodo/$TAG/scripts/setup-periphery.py"
~~~

Inspect the script before running it. On a new authorized node:

~~~bash
read -rp "Core HTTPS URL: " CORE_URL
read -rp "Komodo server name: " SERVER_NAME
read -rp "Protected onboarding file path: " KEY_FILE
sudo python3 ./setup-periphery.py --core-address="$CORE_URL" --connect-as="$SERVER_NAME" --onboarding-key-file="$KEY_FILE"
~~~

Verify OK status and server identity. Do not install Periphery on the Proxmox host: use the authorized Docker VM. Avoid public Periphery ports.

### 3. Socket proxy: limited observation

A proxy restricts endpoints but does not fully isolate Docker. Komodo deployments need write operations: do not assume a read-only proxy supports Stacks or terminals. Keep Periphery on a trusted, separate node. For a compatible observer this example publishes no ports and permits only ping/version; select a verified digest:

~~~yaml
services:
  socket-proxy:
    image: ${SOCKET_PROXY_IMAGE:?set a verified image digest}
    restart: unless-stopped
    volumes:
      - /var/run/docker.sock:/var/run/docker.sock:ro
    environment:
      POST: "0"
      EVENTS: "0"
      PING: "1"
      VERSION: "1"
    networks: [observe]
networks:
  observe:
    internal: true
~~~

Save outside Git as compose.yml. Set SOCKET_PROXY_IMAGE to a verified tecnativa/docker-socket-proxy@sha256 reference:

~~~bash
read -rp "Verified image reference with digest: " SOCKET_PROXY_IMAGE
export SOCKET_PROXY_IMAGE
docker compose config --quiet
# Only after review and authorization:
docker compose up -d
docker compose ps
~~~

Attach only a trusted compatible client to the network; use tcp://socket-proxy:2375 only within it. Never publish 2375. Even GET on container endpoints can leak secrets; do not enable CONTAINERS or POST indiscriminately. A client able to create containers is not safely isolated by this proxy.

Sources: [Komodo setup](https://komo.do/docs/setup), [Socket proxy](https://github.com/Tecnativa/docker-socket-proxy), [Docker security](https://docs.docker.com/engine/security/).

---

<a name="chapter-13"></a>

## 13 — Firewall and sysctl: targeted configuration

### Do not apply the broad UFW block

The example with ufw reset and dozens of ports is not a safe baseline. Reset removes existing rules; opening databases, mail, DNS and SSH to everyone increases exposure. Rules without a protocol may open both TCP and UDP. Do not use the same policy for PVE, VPS and guests.

### 1. Inventory

On an authorized Debian guest:

~~~bash
sudo ufw status verbose
sudo ufw status numbered
sudo ss -lntup
sysctl net.ipv4.ip_forward net.ipv6.conf.all.forwarding
~~~

Compare services, interfaces and authorized sources with provider rules. Do not paste sensitive output. For Proxmox assess PVE firewall at datacenter, node and guest levels; do not layer UFW without a plan.

### 2. Example rules

Keep recovery console and session open. Verify the actual SSH port and administrative subnet first. Dry-run does not apply rules:

~~~bash
read -rp "Authorized admin subnet: " ADMIN_CIDR
read -rp "Actual SSH TCP port: " SSH_PORT
sudo ufw --dry-run allow from "$ADMIN_CIDR" to any port "$SSH_PORT" proto tcp
~~~

Only after approval apply the rule without --dry-run. Verify a second session before setting default deny incoming or enabling UFW. Check actual reachability externally. Do not use reset routinely.

Docker can publish ports through NAT rules that bypass ordinary UFW rules. Prefer binding to a private IP, provider firewall and rules compatible with the Docker backend; verify externally. Do not blindly modify Docker or Tailscale chains.

### 3. Sysctl

The supplied sysctl files are comparison material, not ready-made profiles. Do not copy sysctl-opt.conf or sysctl.conf.vps.conf wholesale. Forwarding is for routers; strict rp_filter can break asymmetric routing or VPNs; TCP buffers, swappiness and BBR depend on workload and kernel.

~~~bash
sysctl net.ipv4.conf.all.rp_filter
sysctl net.ipv4.tcp_congestion_control
sysctl net.ipv4.tcp_available_congestion_control
~~~

Measure before changing. For a router use a dedicated /etc/sysctl.d/ file only for approved parameters, record previous values and verify recovery. See [Tailscale](#chapter-09). Do not blindly run sysctl --system on PVE or VPS: it loads other configurations too.

### 4. SSH and Fail2Ban

Follow [SSH](#chapter-10) before changing ports or disabling passwords. Fail2Ban is optional, not a substitute for keys and private access. If used, match the port and backend to actual logs, then check fail2ban-client status sshd. Debian may log to journald rather than /var/log/auth.log.

Sources: [Docker and UFW](https://docs.docker.com/engine/network/packet-filtering-firewalls/), [Linux sysctl](https://docs.kernel.org/networking/ip-sysctl.html), [UFW](https://documentation.ubuntu.com/server/how-to/security/firewalls/).

---

<a name="chapter-14"></a>

## 14 — Advanced networking: avoid overlapping roles

### Proxmox material map

| Starting material | Recommended use |
|---|---|
| Initial Proxmox guide | Inventory bridges, storage and backups; do not replace live networking. |
| Harmonized Tailscale guide | [Subnet, DNS, exit and relay](#chapter-09) with separate approval. |
| ProtonVPN gateway / Windows-Linux client | Optional egress, not a LAN requirement. |
| Cloudflare Tunnel / Traefik | Selective publication, distinct from DNS-01. |
| Cert / Serve / Funnel | Certificates, private serving and Internet publication are different functions. |
| DERP | Transport relay; not a peer relay or exit node. |
| Sysctl | [Assess by role](#chapter-13), do not copy wholesale. |

### Cloudflare and Tailscale

For a private service prefer Tailscale plus DNS and TLS. Tailscale Serve exposes to authorized tailnet users; Funnel makes the service public. Cloudflare Tunnel can publish an origin without inbound ports, but needs an explicit access policy. DNS-01 with a Cloudflare token for certificates does not require a tunnel. Limit the token to the zone and necessary DNS permissions.

Before publishing: identify hostname, origin and users; configure authentication, TLS and logs; verify from an authorized external network that only the intended service is reachable. Do not publish PVE panels, Docker or registries for convenience.

### ProtonVPN and exit nodes

A Tailscale exit node routes Internet traffic; adding ProtonVPN introduces a second routing and DNS policy. Design routes, IPv6, DNS, failure behavior and isolation first. Do not apply NAT rules or change default routes on a management host without console access and rollback. Verify the network and provider permit the use. Reaching Zot on the LAN normally only needs a subnet route.

### DERP and peer relay

Use Tailscale's managed DERP relays first. A dedicated peer relay needs grants and reachable UDP; self-hosted DERP instead needs a domain, TLS, maintenance and separate design. Do not copy installation scripts or open ports without assessment. See [Tailscale](#chapter-09).

Sources: [Tailscale Serve](https://tailscale.com/docs/features/tailscale-serve), [Funnel](https://tailscale.com/docs/features/tailscale-funnel), [Cloudflare Tunnel](https://developers.cloudflare.com/cloudflare-one/connections/connect-networks/), [DERP](https://tailscale.com/docs/reference/derp-servers).

---

<a name="chapter-15"></a>

## 15 — Linux users and groups: step by step

### Before starting

At the prompt `[root@pve ~]$` you are already root: **do not use sudo**. Do not copy the prompt. `read` waits for input; Ctrl+C interrupts it and can leave the variable empty. We use the concrete name `alice`: replace it consistently with your chosen name.

These steps target an authorized Debian guest. For the Proxmox GUI create a **PVE** user as in [Users and permissions](#chapter-11): no Linux account is needed. A Linux user does not automatically get GUI permissions. Avoid changing the PVE host without a plan.

### 1. Check the session

~~~bash
whoami
id
getent passwd alice
~~~

If whoami returns root, use the next commands without sudo. If alice already exists, stop and identify the account; do not recreate it. If using a sudo-enabled administrator, prefix system-changing commands with sudo.

### 2. Create the user from a root console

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

### 3. Add the appropriate group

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

`id alice` shows registered groups; inside Alice's session run `id` after a new login. For Docker see [Docker for a new user](#chapter-18).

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

### 4. SSH access

Follow [SSH keys](#chapter-16). Keep the console open until the new access works.

### Proxmox GUI groups

PVE groups are separate from Linux groups. In Datacenter → Permissions → Groups create a group, add the user and assign an ACL on the guest path. For a new group from an authorized PVE console:

~~~bash
pveum group add guest-auditors
pveum acl modify /vms/123 -group guest-auditors -role PVEAuditor
pveum user modify alice@pve -groups guest-auditors
pveum user permissions alice@pve --path /vms/123
~~~

Replace 123 with an existing guest. `--groups` sets the full list: check and preserve existing memberships. The example assumes alice@pve exists and has no other groups.

---

<a name="chapter-16"></a>

## 16 — SSH keys and hardening step by step

### 1. Create the key on the controller, not the server

Run in WSL Debian on the PC. First check whether the name exists:

~~~bash
ls -l ~/.ssh
~~~

If files exist, choose a new name. Otherwise:

~~~bash
mkdir -p ~/.ssh
chmod 700 ~/.ssh
ssh-keygen -t ed25519 -a 64 -f ~/.ssh/nodoitc-alice -C alice-nodoitc
~~~

Enter a strong passphrase at the prompt. `nodoitc-alice` is private: never copy it to the server or Git. `nodoitc-alice.pub` is public.

A message such as `Your public key has been saved in .../nodoitc-alice.pub` confirms creation. Never share the file without the extension.

### 2. Verify the server and copy only the public key

From the authorized server console read the fingerprint:

~~~bash
ssh-keygen -lf /etc/ssh/ssh_host_ed25519_key.pub
~~~

On the controller replace 192.0.2.10 with the real IP (this is a documentation address). At first connection compare the fingerprint with the console; stop if different. An authorized initial login method is required:

~~~bash
ssh-copy-id -i ~/.ssh/nodoitc-alice.pub alice@192.0.2.10
ssh -o IdentitiesOnly=yes -o PreferredAuthentications=publickey -i ~/.ssh/nodoitc-alice alice@192.0.2.10
~~~

On success you may see a server prompt such as `alice@...:~$`. A local key passphrase prompt is normal; `Permission denied (publickey)` means the key was not accepted.

If initial login is unavailable, use the console: create `/home/alice/.ssh` owned by alice with mode 700, append only the .pub line to authorized_keys, owned by alice with mode 600. Do not overwrite existing keys.

### 3. Manage keys

Start with OpenSSH, a passphrase and ssh-agent in WSL. Load the key for this session:

~~~bash
eval "$(ssh-agent -s)"
ssh-add ~/.ssh/nodoitc-alice
ssh-add -l
~~~

Bitwarden Desktop can store SSH keys and provide an agent; verify Windows/WSL client compatibility before migration. A Windows agent is not automatically available in WSL. Use separate protected keys with minimal permissions for automation. Keep an encrypted recovery backup.

### 4. Harden the server

First verify key login in a second session and keep the console open. **Do not blindly disable root on a Proxmox cluster host**: cluster management may require it. For a Debian guest, after verifying administrative access and recovery, create a file from the root console:

~~~bash
nano /etc/ssh/sshd_config.d/90-nodoitc-hardening.conf
~~~

Candidate content for the guest:

~~~text
PubkeyAuthentication yes
PasswordAuthentication no
KbdInteractiveAuthentication no
PermitRootLogin no
~~~

Check syntax and effective configuration before reloading:

~~~bash
sshd -t
sshd -T | grep -E '^(pubkeyauthentication|passwordauthentication|kbdinteractiveauthentication|permitrootlogin) '
~~~

If values differ, inspect Include and Match: ordering matters. Only after a correct result:

~~~bash
systemctl reload ssh
~~~

Open a new key session. If it fails, restore the file from the still-open console and validate before reloading. Do not change the port or firewall at the same time.

Sources: [OpenSSH](https://www.openssh.org/manual.html), [Bitwarden SSH agent](https://bitwarden.com/help/ssh-agent/).

---

<a name="chapter-17"></a>

## 17 — Dockhand on a Docker VM

Dockhand is a Docker management UI, not a Linux or Proxmox user manager. It is an alternative to [Komodo](#chapter-12): avoid two controllers modifying the same stacks. Use a dedicated Docker VM, not the Proxmox host.

### 1. Preparation

On the authorized VM check Docker and the socket group:

~~~bash
docker version
docker compose version
stat -c '%g' /var/run/docker.sock
~~~

If you lack access, contact the administrator. Socket access is effectively root. Do not use chmod 666 or expose 2375.

### 2. Private Compose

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

### 3. First login

From the PC, replace alice and the host with your verified SSH access:

~~~bash
ssh -N -L 3000:127.0.0.1:3000 alice@192.0.2.10
~~~

Open http://127.0.0.1:3000 on the PC. Authentication is disabled on first startup: immediately go to Settings → Authentication, enable it and create the first admin. Prevent access by other local users during setup. In Profile enable MFA if available and save recovery codes.

To create more users use Settings → Authentication → Users. In Free edition all authenticated users have admin access; environment-scoped RBAC requires Enterprise. Do not create supposed read-only users in Free.

### 4. Other servers

In Settings → Environments add an environment. Unix Socket is local; Hawser Edge connects outbound from the remote node. Generate the token in the UI, store it in the vault and follow the matching Hawser manual with verified TLS. Never publish the Docker socket. A read-only proxy cannot deploy stacks.

Inventory volumes and backups before managing Zot or existing stacks; do not blindly redeploy them.

Source: [Dockhand manual](https://dockhand.pro/manual/).

---

<a name="chapter-18"></a>

## 18 — Docker for a new user

### 1. Choose access

On a Debian Docker VM with a rootful daemon, the `docker` group is effectively root. Grant it only to trusted administrators. Browser access to Dockhand or Komodo does not require Linux group membership. Do not add it on Proxmox for convenience.

Examples use the existing Linux user `alice`. For creation see [Linux users](#chapter-15). The next commands run in the VM's root console; do not prepend sudo as root.

### 2. Authorize Alice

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

### 3. Customize Alice's client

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

### 4. Private registry

~~~bash
docker login registry.example.internal
~~~

Replace the name with the real registry. Enter credentials at the prompt, not on the command line. Configure a supported credential helper: without one Docker may store encoded, not encrypted, credentials in `~/.docker/config.json`. Do not publish it. To sign out:

~~~bash
docker logout registry.example.internal
~~~

### 5. Revoke

From the root console:

~~~bash
gpasswd -d alice docker
~~~

Existing sessions may retain the group. Manage session closure and verify after a new login. Revocation does not undo changes made through Docker.

Sources: [Docker post-install](https://docs.docker.com/engine/install/linux-postinstall/), [contexts](https://docs.docker.com/engine/manage-resources/contexts/), [login](https://docs.docker.com/reference/cli/docker/login/).

## Sources and adaptation

- [Proxmox user management](https://github.com/proxmox/pve-docs/blob/master/pveum.adoc): roles, realms and ACLs.
- [DevSec SSH hardening](https://github.com/dev-sec/ansible-ssh-hardening): compare settings; test the role on a guest.
- [Hawser](https://github.com/Finsys/hawser): Standard and Edge modes; verify release and TLS.
- [Komodo Compose](https://github.com/moghtech/komodo/blob/main/docsite/docs/deploy/compose.md): project names for existing stacks.
- [Zot](https://github.com/project-zot/zot): OCI specification and registry documentation.

These are references to verify and adapt. Check the original project's license and version before reusing code.

---

<a name="chapter-19"></a>

## 19 — Optional agents

The `agent_host` role prepares a non-login system account and private directory; it does not install or start a worker. The capabilities inventory is a disabled example, not verified service state.

1. Read [AGENTS.md](../../AGENTS.md) and the [master prompt](../../agents/MASTER-PROMPT.md).
2. Inspect [AI operations](../../docs/ai-operations.md), the [role](../../roles/agent_host/tasks/main.yml) and [example capabilities](../../agents/capabilities.example.yml).
3. On the Linux controller, run the local checks below. A live node requires explicit authorization, verified inventory and a recovery plan.
4. Test in isolation first. Record verified capabilities, network limits and approvals; never put credentials in the inventory.

~~~bash
python3 -m unittest discover -s tests -v
ansible-playbook -i inventory/bootstrap.yml playbooks/agents.yml --syntax-check
~~~

Expect passing tests and valid syntax. This does not prove that an agent is installed or connected.

<a name="chapter-20"></a>

## 20 — Release verification

Before declaring production readiness, consult [readiness](../../docs/readiness.md). Verify access and recovery, backup with isolated restore, network rules, secrets and monitoring on a canary. Record evidence and limits for each node. Optional features need their own verification.

On an isolated Linux controller with lint dependencies installed:

~~~bash
bash scripts/verify.sh
~~~

Expect exit zero. Record missing tools or failed tests as unverified or failed. CI does not replace real-node checks. Do not deploy without authorization.
