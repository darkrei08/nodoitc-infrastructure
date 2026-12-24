# Node operations

These playbooks target Debian 12 and 13. Start with one canary using `--limit`; verify a provider console and a recoverable backup first. Keep the original root session open until a separate administrator login and `sudo -v` succeed. Bootstrap never disables root or removes existing keys. It assumes regular accounts live under `/home/<user>`.

## Bootstrap

1. Copy `inventory/bootstrap.yml` to the ignored `inventory/bootstrap.local.yml` and replace documentation IPs only in that copy.
2. Place distinct, single-line Ed25519 public keys in `keys/admin.pub` and `keys/automation.pub`. Verify the SSH host fingerprint independently.
3. Run the guarded canary command:

```bash
ansible-playbook -i inventory/bootstrap.local.yml playbooks/bootstrap.yml \
  --limit vps-01 --private-key ~/.ssh/nodoitc-admin \
  -e confirm_automation_root=true
```

The automation account receives unrestricted passwordless sudo and is root-equivalent. Use a protected dedicated runner and never forward its agent. Bootstrap refuses existing unmanaged system accounts, unexpected home paths and unrelated automation authorized keys. Inspect partial failures from the provider console; never fabricate the management marker to bypass guards. Verify both the human login and automation `sudo -n id` before closing the root session. Do not use check mode on a host without Python.

## Base and Tailscale

Run `playbooks/audit.yml` first. Use the bootstrap inventory while connecting to public addresses; replace example addresses in the ignored `inventory/hosts.local.yml` after enrollment. Run `playbooks/base.yml` and `playbooks/tailscale-install.yml` with the automation account, one host at a time. Check mode cannot fully predict package installation on a fresh host. Hostname management is opt-in through `manage_hostname`; security updates do not enable automatic reboot. Tailscale installation starts the daemon but does not enroll the node or change SSH.

## Peer relays

Restrict the `relays` group to intended relay hosts. Review the existing tailnet policy and merge the example rather than replacing it. Arrange provider firewall access for the selected UDP `relay_port` separately. After enrollment and policy review, run:

```bash
ansible-playbook -i inventory/hosts.local.yml playbooks/relays.yml --limit vps-01 -u ansible \
  --private-key ~/.ssh/nodoitc-automation -e confirm_relay_config=true
```

The playbook refuses disconnected nodes and invalid ports, and only sets the port when the current preference differs. It does not modify tailnet policy or firewall rules. A configured port alone does not establish that relay traffic is authorized or reachable.
