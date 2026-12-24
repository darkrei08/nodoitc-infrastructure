# Optional AI operations

Files under `agents/` are examples, not active workers. `capabilities.example.yml` is a manually maintained inventory: record only verified capabilities, allowed repositories, network access and approval requirements. It contains no credentials and enables no service automatically.

## Host preparation

Only after explicit authorization, add a node to the `agent_hosts` group in a controlled inventory. Verify SSH identity and the plan before running:

```bash
ansible-playbook -i inventory/hosts.yml playbooks/agents.yml --limit <host> --check -e agent_host_confirm_setup=true
```

Apply only after approval by repeating without `--check` and with `-e agent_host_confirm_setup=true`. The role creates a non-login system account and private directory; it does not install software, configure sudo, distribute keys or start an agent. The first check run may report that the account or group is absent because check mode does not create them.

`codex-review.service.example` is an uninstalled systemd template. It requires a verified Codex binary at `/usr/local/bin/codex`, a dedicated checkout at `/srv/nodoitc-review`, authorized authentication and separate network configuration. It does not configure firewall or secrets. Verify versions, paths, resource limits, Codex configuration and MCP servers before use. A Codex sandbox is not host isolation. Never give it production access. The template is oneshot and has no automatic timer.

## Kestra

`kestra/validate.example.yml` performs a manual syntax check without connecting to nodes. Import it into a controlled namespace with the Ansible plugin and matching namespace files. `audit.example.yml` requires authorized SSH, verified `known_hosts` and the dedicated secret named by the flow. Its output can contain operational information; restrict access, retention and logging. Do not enable triggers or production audits without explicit authorization. Pin approved plugin versions and runner images before import.

No real Kestra or Codex installation has been verified. Test an isolated worker first and record results and limits in the inventory. During an incident stop the authorized service, revoke affected credentials and retain only evidence without secrets.

References: [Codex non-interactive](https://developers.openai.com/codex/noninteractive/), [Codex CLI](https://developers.openai.com/codex/cli/reference/), [Kestra AnsibleCLI](https://kestra.io/plugins/plugin-ansible/ansible-cli/io.kestra.plugin.ansible.cli.ansiblecli).
