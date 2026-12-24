# 10 — SSH and post-quantum

For key creation, copying and key managers, follow [SSH keys step by step](16-ssh-keys.md).

## What it protects

OpenSSH 9.0 offers hybrid post-quantum key exchange by default; 9.9 adds mlkem768x25519-sha256, preferred by default from 10.0. Verify actual versions and negotiation. Key exchange does not automatically make authentication signatures post-quantum: Ed25519 remains classical.

## 1. Local verification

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

## 2. Verify negotiation

Only with an authorized destination and a fingerprint verified from the console:

~~~bash
read -rp "Authorized SSH host: " SSH_HOST
ssh -vv -o BatchMode=yes "$SSH_HOST" true
~~~

Look for "kex: algorithm:" in the output. If it contains mlkem768x25519-sha256 or a supported sntrup hybrid, that session negotiated a hybrid KEX. If absent, update through supported repositories and check overrides. Do not disable host key checking. Review logs before sharing.

## 3. Harden without losing access

1. Keep the provider console and a working session open.
2. Verify key access for the administrator and Ansible account, and expected sudo access.
3. Consider PasswordAuthentication no and PermitRootLogin no only after tests; apply through managed configuration and validate with sshd -t before reloading the service.
4. Open a second session over the private network. Only then verify the firewall and consider removing public access. Recover from the console if needed.

Protect private keys with passphrases, separate human and automation identities, and keep recovery offline. The current role does not enforce a post-quantum KEX: this is a verification procedure, not a guarantee.

Source: [OpenSSH post-quantum cryptography](https://www.openssh.org/pq.html).

---
