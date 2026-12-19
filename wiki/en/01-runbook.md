# Phase 2 — Debian canary and private network

[Index](README.md) · [Back: secrets](05-secrets.md) · [Italiano](../it/01-runbook.md) · [Next: recovery](04-recovery.md)

**Where:** controller and the selected canary console/sessions only.
**Prerequisites:** phases 0–1, reviewed isolated bootstrap evidence for #1, authorized single-node plan, fingerprint, open provider console, recoverable initial backup and maintenance window. Even read-only SSH requires authorization. Do not run as one batch.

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
  -u ansible --private-key ~/.ssh/nodoitc-automation --limit vps-01 --check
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

## Network gate and stop conditions

Verify inventory groups and target select only the canary; record private reachability, sudo, policy and recovery path. A configured UDP relay port does not prove relay traffic; do not replace existing grants. Preserve public SSH/console until alternative access and rollback are proven; no automatic cutover. On failure retain access and follow the [rollback notes](../../docs/operations.md#verifica-e-rollback).

**Exit:** evidence for #1 and #2; proceed to [backup and recovery](04-recovery.md) before services. Other nodes are a release decision, not a blind repetition.
