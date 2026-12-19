# Stato e criteri di rilascio

Questo repository è una base IaC **non ancora certificata per produzione**.
Nessun VPS è stato raggiunto o modificato durante lo sviluppo.

| Area | Stato | Verifica ancora necessaria |
|---|---|---|
| Bootstrap e baseline | Playbook e guardie | Prova su Debian 12/13 e canary con console |
| Tailscale | Installazione e relay opt-in | Enrollment, policy, UDP e accesso privato |
| SSH e firewall | Procedura manuale | Revisione per host e prova di recupero |
| Docker, Traefik, Zot | Configurazione opt-in | TLS, porte, autenticazione e workload reali |
| K3s | Installazione standalone opt-in | Ripristino, networking e compatibilità workload |
| GitOps e HA | Argo CD opt-in, esempi; HA non implementata | SSO, sincronizzazione, quorum e test di failover |
| Backup | Restic e snapshot SQLite opzionali | Restore isolato, backup DB e replica off-site |
| Kestra | Workflow di esempio | Esecuzione isolata e gestione credenziali |
| Agenti | Preparazione account e policy | Integrazione Herdr/PI/CPA e test multi-host |
| Proxmox e TrueNAS | Indicazioni operative | Inventario, permessi, prove storage |

Non usare la presenza di un file o il successo della sintassi come prova di
funzionamento. Prima del rilascio servono test di idempotenza, backup e restore,
accesso di emergenza e approvazione esplicita per ogni nodo.

## Riferimenti

- [Ansible Vault](https://docs.ansible.com/projects/ansible/latest/vault_guide/vault.html)
- [Tailscale Peer Relays](https://tailscale.com/docs/features/peer-relay)
- [Docker su Debian](https://docs.docker.com/engine/install/debian/)
- [K3s embedded etcd](https://docs.k3s.io/datastore/ha-embedded)
