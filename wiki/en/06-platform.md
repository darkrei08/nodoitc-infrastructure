# Phase 5 — Configure the optional platform

[Index](README.md) · [Back: services](03-services.md) · [Italiano](../it/06-platform.md) · [Next: distributed AI](07-distributed-ai.md)

**Where:** controller and the selected authorized node. Compose and K3s are independent paths; run only the selected one. Validate configuration in the lab before live use.

## Traefik and Zot

Prerequisites: working Docker, available port 443, backup and approval. The role does not generate certificates. Securely provision `/etc/nodoitc/platform/tls/{tls.crt,tls.key,ca.crt}` and `/etc/nodoitc/platform/htpasswd` on the host. Verify certificate names, CA and permissions for the processes that need access.

Create `platform.local.yml` on the controller with complete digest-pinned images and a trusted IPv4 address:

```yaml
platform_traefik_image: "REGISTRY/IMAGE@sha256:DIGEST"
platform_zot_image: "REGISTRY/IMAGE@sha256:DIGEST"
platform_bind_ip: "100.64.0.10"
```

Replace placeholders with real 64-character hexadecimal digests and the host's address. The current guard accepts IPv4 only. After review:

```bash
ansible-playbook -i inventory/hosts.local.yml playbooks/platform-compose.yml \
  -u ansible --private-key ~/.ssh/nodoitc-automation --limit vps-01 \
  -e @platform.local.yml -e platform_compose_confirm=true
```

On the host check `sudo docker compose -f /opt/nodoitc-platform/compose.yml ps`. Test TLS and authentication from an authorized client; do not disable TLS verification. Do not remove volumes during rollback.

## K3s and GitOps

Each K3s installation is independent. Check version, disk, CIDRs and DNS in inventory. After backup and approval choose an exact release:

```bash
read -rp "Approved K3s version: " K3S_VERSION
ansible-playbook -i inventory/hosts.local.yml playbooks/k3s-single.yml \
  -u ansible --private-key ~/.ssh/nodoitc-automation --limit vps-02 \
  -e confirm_k3s_install=true -e "k3s_version=$K3S_VERSION"
```

On the host verify `sudo k3s kubectl get nodes`. Argo CD requires Helm 3 and a local kubeconfig; it does not configure SSO. Read [GitOps](../../docs/gitops.md) before installation. Three standalone clusters are not HA.

After cluster installation and separate approval for Argo CD:

```bash
ansible-playbook -i inventory/hosts.local.yml playbooks/argocd.yml \
  -u ansible --private-key ~/.ssh/nodoitc-automation --limit vps-02 \
  -e argocd_install_confirm=true -e argocd_kubeconfig=/etc/rancher/k3s/k3s.yaml
```

## Kestra and agents

Workflows and agent services are examples requiring isolated validation. See [Kestra](../../docs/kestra.md) and [AI](../../docs/ai-operations.md). Do not enable timers, credentials or production access without separate approval.

## Gate

For Compose verify TLS/authentication and registry persistence; for K3s API, Ready pods, datastore and application volume recovery; for Argo CD authorized access, policy, diff and manual reconciliation. Flux is not installed and HA is not implemented. On failure preserve data and configuration, stop rollout. [#4](https://github.com/darkrei08/nodoitc-infrastructure/issues/4) also requires WAN measurements and an architecture decision. [Continue to distributed AI design](07-distributed-ai.md).
