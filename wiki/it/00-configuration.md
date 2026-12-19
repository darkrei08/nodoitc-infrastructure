# Configurazione iniziale

[Indice](README.md) · [Runbook](01-runbook.md)

## 1. Preparare il controller

Usa Debian 12/13, anche in WSL. Esegui i comandi sul controller, non sui VPS.

~~~bash
sudo apt update
sudo apt install -y ansible-core openssh-client git gh python3 nano
gh auth login
mkdir -p ~/projects
cd ~/projects
gh repo clone darkrei08/nodoitc-infrastructure
cd nodoitc-infrastructure
ansible --version
git status --short --branch
~~~

Se hai già un checkout, usalo invece di clonare sopra. Atteso: repository corretto e nessuna modifica inattesa.

## 2. Configurare il primo nodo

Copia l'inventario locale e modifica gli indirizzi. I valori qui sotto sono esempi, non IP reali.

~~~bash
cp -n inventory/bootstrap.yml inventory/bootstrap.local.yml
nano inventory/bootstrap.local.yml
~~~

~~~yaml
all:
  children:
    vps:
      hosts:
        vps-01:
          ansible_host: "IP_PUBBLICO_01"
        vps-02:
          ansible_host: "IP_PUBBLICO_02"
        vps-03:
          ansible_host: "IP_PUBBLICO_03"
~~~

~~~bash
ansible-inventory -i inventory/bootstrap.local.yml --graph
ansible-playbook -i inventory/bootstrap.local.yml playbooks/bootstrap.yml --syntax-check
~~~

Atteso: tre host nell'inventario e sintassi valida. Questo non verifica la connessione.

## 3. Preparare identità e accesso

Segui il passo 1 del runbook per generare le chiavi. Se esistono già, non sovrascriverle. Verifica la fingerprint dalla console del provider prima di accettare SSH. Copia solo la chiave pubblica tramite il metodo consentito dal provider.

Il bootstrap assegna sudo root-equivalente all'account automation. Richiede approvazione e console di recupero. Non procedere su un host esistente senza verificare account e backup.

## 4. Configurare la rete privata

Dopo enrollment Tailscale, copia e modifica l'inventario:

~~~bash
cp -n inventory/hosts.yml inventory/hosts.local.yml
nano inventory/hosts.local.yml
ansible-inventory -i inventory/hosts.local.yml --graph
~~~

Sostituisci ogni ansible_host con l'IP Tailscale reale. Mantieni i gruppi relays, docker_hosts e k3s_hosts soltanto per gli host previsti. Per Restic aggiungi sotto children:

~~~yaml
    backup_hosts:
      hosts:
        vps-01:
~~~

Per gli agenti aggiungi agent_hosts soltanto se approvato. Non inserire password o chiavi nell'inventario.

~~~bash
ansible vps -i inventory/hosts.local.yml -m ping -u ansible --private-key ~/.ssh/nodoitc-automation --limit vps-01
~~~

Atteso: SUCCESS. Se fallisce, mantieni l'accesso di recupero e controlla routing, grant, SSH e fingerprint.

## 5. Applicare e verificare

Segui [runbook](01-runbook.md) per bootstrap, baseline e Tailscale, un nodo alla volta. Configura [segreti](05-secrets.md) e prova [recupero](04-recovery.md) prima dei [servizi](03-services.md).

Registra revisione Git, host, autorizzazione, esiti e attività non eseguite. Non pubblicare inventari locali o credenziali.
