# Phase 0 — Controller and lab

[Index](README.md) · [Italiano](../it/00-configuration.md) · [Next: identities and secrets](05-secrets.md)

**Where:** Debian 12/13 controller (including WSL); no VPS access.
**Goal:** obtain a verifiable checkout and prepare local inventories.

## 1. Prepare the controller

If necessary, install WSL Debian from administrative PowerShell
(`wsl --install -d Debian`) and reboot if requested. In Debian:

```bash
cat /etc/os-release
sudo apt update
sudo apt install -y openssh-client git gh python3 python3-venv age nano
gh auth login
mkdir -p ~/projects
cd ~/projects
gh repo clone darkrei08/nodoitc-infrastructure
cd nodoitc-infrastructure
git status --short --branch
git rev-parse HEAD
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements-ci.txt
ansible --version
```

Reuse an existing checkout rather than overwriting work. Use `dev` for
development and `main` for an approved stable revision; record the actual
commit. The virtual environment uses the CI requirements.

## 2. Make local inventory copies

```bash
cp -n inventory/bootstrap.yml inventory/bootstrap.local.yml
cp -n inventory/hosts.yml inventory/hosts.local.yml
git check-ignore inventory/bootstrap.local.yml inventory/hosts.local.yml
ansible-inventory -i inventory/bootstrap.local.yml --graph
ansible-inventory -i inventory/hosts.local.yml --graph
```

Edit the local copies, not the tracked examples: `bootstrap.local.yml`
with verified public addresses; `hosts.local.yml` with Tailscale or MagicDNS
addresses only after enrollment. Preserve the groups and CIDRs/DNS from
the template; review actual roles and `inventory/group_vars/all.yml`.
The relays, docker_hosts and k3s_hosts groups are examples; restrict them to
intended, approved nodes. Do not publish local inventories or their output.

## 3. Verify locally

```bash
ansible-playbook -i inventory/bootstrap.local.yml playbooks/bootstrap.yml --syntax-check
bash scripts/verify.sh
```

Expected: three logical nodes in the initial inventory and green syntax,
test and lint checks. These commands do not prove reachability or provisioning.
See CI for the repeated Debian 12/13 bootstrap test; the integration test
creates accounts, so run it only inside a disposable container as in CI.
Baseline/systemd also needs a VM lab. Do not install services or access VPS
hosts to pass this phase.

**Gate:** record SHA, checks and limitations. Fix failures in a branch and
retest. Before remote access, continue to [identities and secrets](05-secrets.md).
