# Piattaforma opzionale

[Indice](README.md) · [Servizi](03-services.md)

## Traefik e Zot

Prerequisiti: Docker funzionante, porta 443 disponibile, backup e autorizzazione. Il ruolo non genera certificati. Predisponi sul nodo `/etc/nodoitc/platform/tls/{tls.crt,tls.key,ca.crt}` e `/etc/nodoitc/platform/htpasswd` con canale sicuro. Verifica nomi del certificato, CA e permessi leggibili soltanto dai processi necessari.

Crea `platform.local.yml` sul controller con immagini complete fissate per digest e IP IPv4 affidabile:

```yaml
platform_traefik_image: "REGISTRY/IMAGE@sha256:DIGEST"
platform_zot_image: "REGISTRY/IMAGE@sha256:DIGEST"
platform_bind_ip: "100.64.0.10"
```

Sostituisci i segnaposto con digest reali di 64 cifre esadecimali e l'IP assegnato al nodo. Il controllo attuale accetta solo IPv4. Dopo revisione:

```bash
ansible-playbook -i inventory/hosts.local.yml playbooks/platform-compose.yml \
  -u ansible --private-key ~/.ssh/nodoitc-automation --limit vps-01 \
  -e @platform.local.yml -e platform_compose_confirm=true
```

Verifica sul nodo `sudo docker compose -f /opt/nodoitc-platform/compose.yml ps`. Controlla TLS e autenticazione dal client autorizzato; non disabilitare la verifica TLS. Non rimuovere volumi durante il rollback.

## K3s e GitOps

Ogni installazione K3s è indipendente. Verifica versione, spazio, CIDR e DNS in inventario. Dopo backup e approvazione scegli una release esatta:

```bash
read -rp "Versione K3s approvata: " K3S_VERSION
ansible-playbook -i inventory/hosts.local.yml playbooks/k3s-single.yml \
  -u ansible --private-key ~/.ssh/nodoitc-automation --limit vps-02 \
  -e confirm_k3s_install=true -e "k3s_version=$K3S_VERSION"
```

Verifica sul nodo `sudo k3s kubectl get nodes`. Argo CD richiede Helm 3 e kubeconfig locale; non configura SSO. Consulta [GitOps](../../docs/gitops.md) prima di installarlo. Non interpretare tre cluster standalone come HA.

## Kestra e agenti

I workflow e i servizi agenti sono esempi da validare in isolamento. Consulta [Kestra](../../docs/kestra.md) e [AI](../../docs/ai-operations.md). Non abilitare timer, credenziali o accessi di produzione senza approvazione separata.
