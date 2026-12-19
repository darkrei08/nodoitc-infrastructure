#!/usr/bin/env bash
set -euo pipefail

# This test creates users and sudoers entries. Run only in a disposable container.
if [[ ! -f /.dockerenv || "$(id -u)" != 0 ]]; then
  echo "Run only as root in a disposable Docker container." >&2
  exit 1
fi
cd "$(dirname "$0")/.."
umask 077
ssh-keygen -q -t ed25519 -N '' -f /tmp/nodoitc-test-admin
ssh-keygen -q -t ed25519 -N '' -f /tmp/nodoitc-test-automation
cp /tmp/nodoitc-test-admin.pub keys/admin.pub
cp /tmp/nodoitc-test-automation.pub keys/automation.pub
printf '[vps]\ncanary ansible_connection=local\n' > /tmp/nodoitc-test-inventory
args=(-i /tmp/nodoitc-test-inventory playbooks/bootstrap.yml
      -e @inventory/group_vars/all.yml -e confirm_automation_root=true)
ansible-playbook "${args[@]}"
ansible-playbook "${args[@]}" | tee /tmp/nodoitc-test-repeat
grep -Eq 'changed=0 .*failed=0' /tmp/nodoitc-test-repeat
sudo -n -l -U ansible >/dev/null
