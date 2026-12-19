# Servizi opzionali

## Condizioni

Completa prima il [runbook](01-runbook.md). Scegli un host autorizzato; i gruppi nell'inventario locale devono includerlo. I comandi sono modifiche reali, non esempi da eseguire tutti insieme. Verifica porte, volumi, backup e conflitti prima dell'applicazione.

## Docker

Il gruppo docker_hosts seleziona i nodi. Il playbook rifiuta alcune installazioni in conflitto; non migra volumi esistenti. Dopo l'installazione verifica il servizio sul nodo.

```bash
ansible-playbook -i inventory/hosts.local.yml playbooks/docker.yml \
  -u ansible --private-key ~/.ssh/nodoitc-automation --limit vps-01 \
  -e confirm_docker_install=true
ssh -i ~/.ssh/nodoitc-automation "ansible@$TS1" 'sudo docker version; sudo docker compose version'
```

## Traefik e Zot

Prepara certificati, CA e htpasswd in /etc/nodoitc/platform sul nodo. Verifica i digest delle immagini e il bind IPv4. Il ruolo non genera certificati. Definisci le variabili non segrete platform_traefik_image, platform_zot_image e platform_bind_ip in un file locale protetto e controllato. Segui [platform](../../docs/platform.md) per i requisiti TLS.

```bash
# platform.local.yml must contain reviewed values; do not store secrets here.
ansible-playbook -i inventory/hosts.local.yml playbooks/platform-compose.yml \
  -u ansible --private-key ~/.ssh/nodoitc-automation --limit vps-01 \
  -e @platform.local.yml -e platform_compose_confirm=true
```

## K3s e Argo CD

K3s è standalone per host, non HA. Seleziona un nodo in k3s_hosts e CIDR non sovrapposti. Scegli una release esatta verificata e fornisci k3s_version. L'installazione cambia servizi e rete; verifica prima spazio, porte e piano di recupero. Argo richiede Helm 3 e kubeconfig locale; non configura SSO.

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

Controlla nodi, pod, SSO e applicazioni dalla sessione amministrativa autorizzata. I template GitOps non sincronizzano automaticamente. Kestra e agenti richiedono credenziali e isolamento dedicati: [Kestra](../../docs/kestra.md), [AI](../../docs/ai-operations.md).
