#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
export ANSIBLE_CONFIG="$PWD/ansible.cfg"
python3 -m unittest discover -s tests -v
python3 -m unittest discover -s roles/node_guard/tests -v
for playbook in playbooks/*.yml; do
  ansible-playbook -i inventory/bootstrap.yml "$playbook" --syntax-check
done
yamllint -c .yamllint .
ansible-lint --offline
