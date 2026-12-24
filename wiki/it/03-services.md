# Fase 4 — Scegliere i servizi

[Indice](README.md) · [Indietro: recupero](04-recovery.md) · [English](../en/03-services.md) · [Avanti: piattaforma](06-platform.md)

**Prerequisiti:** canary e rete privata verificati, restore isolato riuscito,
inventario per ruolo, capacità e porte note, autorizzazione al componente.

## Decidere prima di installare

| Esigenza | Scelta | Vincolo |
|---|---|---|
| Servizi Docker esistenti, registry Zot | Docker/Compose e Traefik | Un solo proprietario 80/443 per nodo; nessuna migrazione automatica |
| Workload Kubernetes | K3s indipendente per nodo | CIDR non sovrapposti, backup datastore e volumi; non HA |
| Distribuire manifest dichiarativi | Argo CD opzionale | Helm/CRD, repo e SSO autorizzati; sync manuale |
| Manutenzione programmata | Kestra opzionale | Non sostituisce Ansible/Git; nessun trigger attivo |
| Worker PI/Herdr e proxy AI | Progetto da validare | Nessuna condivisione di credenziali/quota o root per gli agenti |

Il modello di inventario suggerisce Docker su vps-01 e K3s su vps-02/03:
sono esempi, non uno stato osservato. Non sovrapporre Dockploy, Traefik,
K3s ingress o altri orchestratori senza un piano. Se non serve Kubernetes,
Compose resta una scelta valida.

## Docker (solo host approvato)

Il ruolo controlla alcune installazioni in conflitto, ma non migra i volumi.
Esegui dal controller con il singolo nodo in docker_hosts, dopo verifica
del valore TS1 nella sessione corrente:

```bash
read -rp "Verified canary Tailscale IP: " TS1
ansible-playbook -i inventory/hosts.local.yml playbooks/docker.yml \
  -u ansible --private-key ~/.ssh/nodoitc-automation --limit vps-01 \
  -e confirm_docker_install=true
ssh -i ~/.ssh/nodoitc-automation "ansible@$TS1" 'sudo docker version; sudo docker compose version'
```

**Gate:** versioni Docker/Compose e servizio verificati sul nodo scelto, nessuna perdita nei workload preesistenti. Se fallisce, ferma il rollout senza cancellare container o volumi. Per TLS, registry e K3s vai alla [configurazione piattaforma](06-platform.md).
