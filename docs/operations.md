# Operations and rollback

Use the [English master wiki](../wiki/en/README.md) for the executable sequence. This document keeps technical access, baseline, relay and rollback notes without duplicating every command.

## Prerequisites and controller

Start with [initial configuration](../wiki/en/README.md#chapter-00). Any apply operation requires an authorized destination, operation, credential/session and change window, a recoverable backup and a working provider console. Do not operate on all nodes at once. In WSL, keep private keys in the Linux filesystem, not in shared Windows directories.

## Credentials and inventory

Use the [secrets chapter](../wiki/en/README.md#chapter-05). The automation key is root-equivalent. Prepare initial access through the VPS provider and compare the SSH fingerprint from the provider console. If root SSH is not allowed, stop and adapt to the provider policy; do not re-enable it automatically. Never commit real inventories; use ignored `inventory/bootstrap.local.yml` and `inventory/hosts.local.yml`.

## Bootstrap and canary

Read [node operations](nodes.md) and the [runbook](../wiki/en/README.md#chapter-01). Bootstrap rejects unmanaged existing accounts and unlocked automation passwords. After a partial interruption inspect accounts, sudoers and the marker from the console; do not create a marker to bypass a guard. Check mode does not fully simulate package installation and is not authorization. Do not perform a distribution upgrade as part of bootstrap.

## Private network

Follow the [Tailscale chapter](../wiki/en/README.md#chapter-09). Assign approved tags in the Tailscale console and merge only required grants from the [example policy](../policies/peer-relay.example.hujson). For a peer relay verify client compatibility, grants and provider UDP access in the official Tailscale documentation before applying. Keep public recovery access until private reachability is proven. Relay configuration does not open a provider firewall automatically.

## Secrets and optional services

Use [secrets](../wiki/en/README.md#chapter-05), [backup and recovery](../wiki/en/README.md#chapter-04) and the optional service chapters. Vault encrypts at rest, not during execution; restrict logs and artifacts. Do not pass secrets as command arguments or workflow inputs. Revoke and rotate exposed credentials at the issuing service.

## Verification and rollback

Repeat the authorized audit and retain the Ansible recap on the canary. Verify sudo, public and private SSH, services and application access. Record results without secrets. If a check fails, stop rollout and use the retained provider console. Do not remove keys or change SSH blindly.

To disable only a configured relay, after confirming recovery access on the authorized node:

```bash
sudo tailscale set --relay-server-port=""
tailscale status
```

Remove only grants introduced by the change and restore the previous provider firewall rule after recovery is verified. For bootstrap/base rollback compare with backup before replacing APT, hostname or sudoers files; validate sudoers with `visudo -cf`. Do not remove automation access until an independent administrator has verified sudo. Data or cluster rollback requires a specific procedure and an isolated restore; no automatic rollback is guaranteed.
