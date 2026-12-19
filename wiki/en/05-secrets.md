# Manage secrets

[Index](README.md) · [Recovery](04-recovery.md)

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
