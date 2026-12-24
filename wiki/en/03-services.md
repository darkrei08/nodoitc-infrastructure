# Phase 4 — Select services

[Index](README.md) · [Back: recovery](04-recovery.md) · [Italiano](../it/03-services.md) · [Next: platform](06-platform.md)

**Prerequisites:** verified canary and private network, successful isolated
restore, role-specific inventory, known capacity/ports and component approval.

## Decide before installing

| Need | Choice | Constraint |
|---|---|---|
| Existing Docker services, Zot registry | Docker/Compose and Traefik | One owner of 80/443 per node; no automatic migration |
| Kubernetes workloads | Independent K3s per node | Non-overlapping CIDRs, datastore and volume backup; not HA |
| Declarative manifests | Optional Argo CD | Approved Helm/CRD, repository and SSO; manual sync |
| Scheduled maintenance | Optional Kestra | Does not replace Ansible/Git; no active trigger |
| Pi/Herdr workers and AI proxy | Design to validate | No unverified shared credentials/quota or agent root access |

The inventory suggests Docker on vps-01 and K3s on vps-02/03: examples only,
not observed state. Do not overlap Dokploy, Traefik, K3s ingress or other
orchestrators without a plan. If Kubernetes is unnecessary, Compose remains
a valid choice.

## Docker (approved host only)

The role checks some conflicting installations but does not migrate volumes.
Run on the controller, with the selected node in docker_hosts and TS1
verified in the current session:

```bash
read -rp "Verified canary Tailscale IP: " TS1
ansible-playbook -i inventory/hosts.local.yml playbooks/docker.yml \
  -u ansible --private-key ~/.ssh/nodoitc-automation --limit vps-01 \
  -e confirm_docker_install=true
ssh -i ~/.ssh/nodoitc-automation "ansible@$TS1" 'sudo docker version; sudo docker compose version'
```

**Gate:** Docker/Compose versions and service verified on the selected node, no loss of existing workloads. On failure stop rollout without deleting containers or volumes. For TLS, registry and K3s continue to [platform configuration](06-platform.md).
