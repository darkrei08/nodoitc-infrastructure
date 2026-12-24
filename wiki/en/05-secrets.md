# Phase 1 — Identities and secrets

[Index](README.md) · [Back: controller](00-configuration.md) · [Italiano](../it/05-secrets.md) · [Next: canary](01-runbook.md)

**Where:** controller; no remote changes.
**Prerequisites:** checkout and local inventories from phase 0.

## Distinct SSH identities

Generate both keys only if absent; never overwrite. Use strong passphrases. The automation key is root-equivalent through sudo: protect it on a dedicated runner, without agent forwarding. If keys already exist, verify they are approved and distinct. Copy only .pub files.

```bash
umask 077
mkdir -p ~/.ssh
# Only generate a missing key after inspecting its intended path:
test -e ~/.ssh/nodoitc-admin || test -e ~/.ssh/nodoitc-admin.pub || ssh-keygen -t ed25519 -a 64 -f ~/.ssh/nodoitc-admin
test -e ~/.ssh/nodoitc-automation || test -e ~/.ssh/nodoitc-automation.pub || ssh-keygen -t ed25519 -a 64 -f ~/.ssh/nodoitc-automation
eval "$(ssh-agent -s)"
ssh-add ~/.ssh/nodoitc-admin ~/.ssh/nodoitc-automation
cp -n ~/.ssh/nodoitc-admin.pub keys/admin.pub
cp -n ~/.ssh/nodoitc-automation.pub keys/automation.pub
git check-ignore keys/admin.pub keys/automation.pub
cmp ~/.ssh/nodoitc-admin.pub keys/admin.pub
cmp ~/.ssh/nodoitc-automation.pub keys/automation.pub
```

## Local Vault

Vault encrypts the file at rest. It does not automatically configure services. Store the Vault password in a password manager, separate from the file. Never put real secrets in examples, inventory or shell arguments.

```bash
umask 077
ansible-vault create ~/nodoitc-secrets.yml
ansible-vault edit ~/nodoitc-secrets.yml
```

For a playbook that consumes these variables, add `-e @~/nodoitc-secrets.yml --ask-vault-pass`. Current playbooks do not automatically configure services from this file. Use `no_log: true` for sensitive tasks; avoid `--diff` for secrets.

## Keys and recovery

Private SSH keys stay on the controller. The automation key has root-equivalent sudo privileges: restrict access and keep a protected recovery copy. Provision Restic passwords and TLS certificates on the host with restrictive permissions via an authorized channel.

## Rotation

1. Revoke exposed credentials at the service.
2. Generate replacement credentials and update authorized consumers.
3. Verify access and record the outcome without secret values.
4. Remove obsolete copies under policy. Deleting a secret from Git does not revoke it.

**Gate:** verify that public copies match the approved identities (do not overwrite automatically); prepare console fingerprint, recovery access and a recoverable initial backup. Never commit IPs, keys or passwords. Stop without console/backup/authorization. [Continue to canary](01-runbook.md).
