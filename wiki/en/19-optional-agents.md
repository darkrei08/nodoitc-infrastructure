# 19 — Optional agents

## Scope and trust boundary

The `agent_host` role prepares one isolated system identity and a private state directory. It does **not** install, configure or start an agent, grant login access, grant sudo, add Docker access, or provide provider credentials. Treat any later runtime, network access or secret delivery as a separate design and authorization decision.

Use a dedicated Debian 12/13 guest, not the Proxmox host. Select one host in the local `agent_hosts` inventory group. Keep the provider console and recovery path available. Never put tokens, private keys or real host data in the example capabilities inventory or Git.

## 1. Review and test the role

Read [AGENTS.md](../../AGENTS.md), the [master prompt](../../agents/MASTER-PROMPT.md), [AI operations](../../docs/ai-operations.md), the [role tasks](../../roles/agent_host/tasks/main.yml) and [example capabilities](../../agents/capabilities.example.yml). Confirm that this task is only preparing the account and directory.

Run the focused safety tests and syntax check on the controller. These checks do not contact a host or prove runtime isolation:

~~~bash
py -3 -m unittest discover -s tests -p test_agent_host.py -v
ansible-playbook -i inventory/bootstrap.yml playbooks/agents.yml --syntax-check
~~~

Expected: both identity-guard tests pass and Ansible reports valid syntax. If either check fails, stop and resolve it before any host change.

## 2. Prepare and apply to one approved host

Create or update an ignored local inventory so exactly the approved guest is in `agent_hosts`. Before applying, confirm that the account and group are either absent or already managed by the role's root-owned marker. A pre-existing account without a consistent marker is rejected; do not rename, delete or adopt it automatically.

Only after separate authorization for this host and operation, run the role with the exact host limit:

~~~bash
read -rp "Approved agent host from agent_hosts: " AGENT_HOST
ansible-playbook -i inventory/hosts.local.yml playbooks/agents.yml \
  -u ansible --private-key ~/.ssh/nodoitc-automation --limit "$AGENT_HOST" \
  -e agent_host_confirm_setup=true
~~~

Do not treat check mode as proof that sudo access is absent: the role skips its live sudo-list check in check mode. A successful play only prepares identity and directory state; no agent service is started.

## 3. Verify the resulting state

On the authorized guest console, inspect the account, group, marker and directory without exposing unrelated account data:

~~~bash
getent passwd nodoitc-agent
id nodoitc-agent
sudo -n -l -U nodoitc-agent
sudo stat -c '%U:%G %a %n' /var/lib/nodoitc-agent /etc/nodoitc-agent-managed
~~~

Expected: the account uses `/usr/sbin/nologin`, has no supplementary groups, has no sudo authorization, owns `/var/lib/nodoitc-agent` with mode `0700`, and the root-owned management marker has mode `0600`. The sudo check is expected to report that the identity is not allowed to use sudo. Stop if any result differs; do not publish command output containing unrelated host details.

## Stop and next step

Stop on an unmanaged or inconsistent account, a failed authorization guard, unexpected group membership, unexpected sudo access or a failed permission check. Keep the host unchanged and investigate through the approved recovery path; this role does not provide account-removal or runtime rollback.

Before installing a worker, write and review a separate design for runtime ownership, network egress, credential delivery, resource limits, update and stop behavior, monitoring, recovery and an independent test. See [AI operations](../../docs/ai-operations.md) and [distributed AI](07-distributed-ai.md). The capabilities inventory is a disabled example, not verified service state.
