# Optional services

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

Prepare certificates, CA and htpasswd under /etc/nodoitc/platform on the host. Verify image digests and the IPv4 bind. The role does not generate certificates. Define non-secret platform_traefik_image, platform_zot_image and platform_bind_ip in a reviewed local file. See [platform](../../docs/platform.md) for TLS requirements.

```bash
# platform.local.yml must contain reviewed values; do not store secrets here.
ansible-playbook -i inventory/hosts.local.yml playbooks/platform-compose.yml \
  -u ansible --private-key ~/.ssh/nodoitc-automation --limit vps-01 \
  -e @platform.local.yml -e platform_compose_confirm=true
```

## K3s and Argo CD

K3s is standalone per host, not HA. Select a k3s_hosts node and non-overlapping CIDRs. Choose a verified exact release and supply k3s_version. Installation changes services and networking; check disk, ports and recovery first. Argo requires Helm 3 and a local kubeconfig; it does not configure SSO.

```bash
read -rp "Approved K3s version: " K3S_VERSION
ansible-playbook -i inventory/hosts.local.yml playbooks/k3s-single.yml \
  -u ansible --private-key ~/.ssh/nodoitc-automation --limit vps-02 \
  -e confirm_k3s_install=true -e "k3s_version=$K3S_VERSION"
# Separate approval after validating the cluster:
ansible-playbook -i inventory/hosts.local.yml playbooks/argocd.yml \
  -u ansible --private-key ~/.ssh/nodoitc-automation --limit vps-02 \
  -e argocd_install_confirm=true -e argocd_kubeconfig=/etc/rancher/k3s/k3s.yaml
```

Check nodes, pods, SSO and applications from an authorized administrative session. GitOps templates do not automatically sync. Kestra and agents require dedicated credentials and isolation: [Kestra](../../docs/kestra.md), [AI](../../docs/ai-operations.md).
