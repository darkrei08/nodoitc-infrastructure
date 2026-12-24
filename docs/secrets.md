# Secret management

Never put SSH keys, tokens, passwords or state files in the repository. Use dedicated credentials per environment and least privilege; keep recovery copies in a controlled secret manager.

## Ansible Vault

Create a local encrypted file with `ansible-vault create secrets.yml` and edit it with `ansible-vault edit secrets.yml`. Use `--ask-vault-pass` when a playbook includes the file through `-e @secrets.yml`. Never put the Vault password in shell history, the repository or command arguments. For automation, provide it through a protected external mechanism and restrict permissions on any `--vault-password-file`. Do not use the example file for real secrets.

Vault protects data at rest, not decrypted values during execution. Apply `no_log: true` to tasks handling secrets, avoid `debug`, and inspect logs, artifacts, backups and Kestra output. Use a separate secret backend for Kestra; do not pass secrets as workflow inputs.

If a secret is exposed, revoke and rotate it at the issuing service, review access and update authorized consumers. Removing it from a file or Git history alone does not undo compromise.

Reference: [Ansible Vault](https://docs.ansible.com/projects/ansible/latest/vault_guide/vault.html).
