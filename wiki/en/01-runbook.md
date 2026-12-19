# Operations runbook

## Preparation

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

## Identity and inventory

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

## Verify SSH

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

## Canary bootstrap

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

## Audit and baseline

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

## Private network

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

## Secrets

Store the Vault password in a password manager, separate from the file. Vault does not protect output or memory. Use no_log for sensitive tasks. Never pass passwords as arguments. This creates an external encrypted file; it does not configure services automatically.

```bash
umask 077
ansible-vault create ~/nodoitc-secrets.yml
ansible-vault edit ~/nodoitc-secrets.yml
# Only for a playbook that consumes these variables:
# ansible-playbook ... -e @~/nodoitc-secrets.yml --ask-vault-pass
```

## Backups and services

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

## Roll out and recover

Repeat steps 2–7 for vps-02 and vps-03, one at a time, changing IP, hostname and --limit. On failure stop, retain console access and compare state against backups. Never restore over live data. Rotate exposed credentials at the service.

For relay-only rollback, from the authorized session:

```bash
sudo tailscale set --relay-server-port=""
tailscale status
```

Record outcome, host, Git revision and checks without secrets. Consult [readiness](../../docs/readiness.md) before release.
