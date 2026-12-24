# Optional Kestra orchestration

Files under `kestra/*.example.yml` are manually imported templates. They have no triggers and are not distributed automatically. `operations.yml` is a supporting playbook, not a flow; always run it with explicit `--tags`. Never run it without tags because it contains protected update and reboot tasks.

## Preparation

Install and verify the Ansible plugin in an isolated environment and the Slack plugin only for notifications. Pin approved Kestra, plugin and runner image versions. Publish the same revision of `inventory/`, `playbooks/`, `roles/base/`, `ansible.cfg` and `kestra/operations.yml` into the `nodoitc.infrastructure` namespace. Ensure the isolated runner has SSH access only to authorized nodes, with a dedicated read-only key mounted at `/run/secrets/nodoitc_ssh_key` and verified host keys at `/run/secrets/nodoitc_known_hosts`. These mounts are not created by flows: configure them on the actual runner, not only on the Kestra server. Never place keys in namespace files. Configure `SLACK_WEBHOOK_URL` in the Kestra backend only when notifications are required. Restrict logs because audit and Ansible output can contain operational data.

## Flows

- `observe.example.yml`: audit, base configuration check mode, Restic integrity check and systemd status. Drift is not a complete role verification; inspect the planned-change summary.
- `maintenance.example.yml`: requires manual approval, checks Restic, updates one node at a time and checks health after each node. Before approval verify backup availability and that each node's `unattended-upgrades` policy allows only intended security origins. The flow does not verify that policy automatically and does not guarantee every update is security-only. On failure it stops; inspect state before retrying. Slack success/error notifications are disabled by default.
- `reboot.example.yml`: requires new approval, reboots only `vps-01`, waits for return and checks systemd. Create a separately reviewed flow with a fixed target for other nodes, one at a time. Never reboot without a maintenance window and verified backup.
- `recovery.example.yml`: collects audit, Restic integrity and health; it does not restore or repair. Inspect available results and intervene manually only after authorization. `restic check` is not a restore; perform and document isolated restores separately.

A pause expires with an error; no response or a negative response does not authorize mutation. Restrict flow-resume permissions to authorized operators. These templates have not been verified on a Kestra instance or production servers.

References: [AnsibleCLI](https://kestra.io/plugins/plugin-ansible/v1.6.8/io.kestra.plugin.ansible.cli.ansiblecli), [Pause and resume](https://kestra.io/docs/how-to-guides/pause-resume), [Slack example](https://kestra.io/blueprints/getting-started-automation).
