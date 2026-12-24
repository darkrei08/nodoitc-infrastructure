# 03 — Optional services

## Preconditions

Complete the [runbook](01-runbook.md) first. Select an authorized host and include it in the appropriate local inventory groups. These commands make real changes; do not run them all together. Check ports, volumes, backups and conflicts first.

## Docker

The docker_hosts group selects nodes. The playbook rejects some conflicting installations; it does not migrate existing volumes. Verify the service on the node after installation.

```bash
ansible-playbook -i inventory/hosts.local.yml playbooks/docker.yml \
  -u ansible --private-key ~/.ssh/nodoitc-automation --limit vps-01 \
  -e confirm_docker_install=true
ssh -i ~/.ssh/nodoitc-automation "ansible@$TS1" 'sudo docker version; sudo docker compose version'
```

## Traefik and Zot

For certificates, digest-pinned images, bind address, apply, verification and rollback, follow the [optional platform procedure](06-platform.md). See [platform requirements](../../docs/platform.md) before selecting a host.

## K3s and Argo CD

Follow the [K3s and GitOps procedure](06-platform.md). K3s is standalone per host, not HA. Select a k3s_hosts node and non-overlapping CIDRs; use a verified exact release. Installation changes services and networking, so check disk, ports and recovery first. Argo requires Helm 3 and a local kubeconfig; it does not configure SSO.

Check nodes, pods, SSO and applications from an authorized administrative session. GitOps templates do not automatically sync. Kestra and agents require dedicated credentials and isolation: [Kestra](../../docs/kestra.md), [AI](../../docs/ai-operations.md).

---
