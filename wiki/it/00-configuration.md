# Fase 0 — Controller e laboratorio

[Indice](README.md) · [English](../en/00-configuration.md) · [Avanti: identità e segreti](05-secrets.md)

**Dove:** controller Debian 12/13, anche in WSL; nessun accesso ai VPS.
**Obiettivo:** ottenere un checkout verificabile e configurare inventari locali.

## 1. Preparare il controller

Se necessario, prima installa WSL Debian da PowerShell amministrativo
(`wsl --install -d Debian`) e riavvia se richiesto. In Debian:

```bash
cat /etc/os-release
sudo apt update
sudo apt install -y openssh-client git gh python3 python3-venv age nano
gh auth login
mkdir -p ~/projects
cd ~/projects
gh repo clone darkrei08/nodoitc-infrastructure
cd nodoitc-infrastructure
git status --short --branch
git rev-parse HEAD
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements-ci.txt
ansible --version
```

Usa il checkout esistente se presente; non clonare sopra altri file.
Usa `dev` per sviluppo, `main` per una revisione stabile approvata; annota
il commit effettivo. Ansible dal virtualenv segue i requisiti della CI.

## 2. Creare le copie locali degli inventari

```bash
cp -n inventory/bootstrap.yml inventory/bootstrap.local.yml
cp -n inventory/hosts.yml inventory/hosts.local.yml
git check-ignore inventory/bootstrap.local.yml inventory/hosts.local.yml
ansible-inventory -i inventory/bootstrap.local.yml --graph
ansible-inventory -i inventory/hosts.local.yml --graph
```

Modifica le copie locali (non gli esempi tracciati): `bootstrap.local.yml`
con gli IP pubblici verificati; `hosts.local.yml` con IP Tailscale o MagicDNS
solo dopo enrollment. Conserva la struttura dei gruppi e i CIDR/DNS dal
modello, rivedi effettivi ruoli e `inventory/group_vars/all.yml`.
I gruppi relays, docker_hosts, k3s_hosts indicano una selezione di esempio;
seleziona soltanto i nodi destinati al servizio e autorizzati. Non pubblicare
gli inventari o i loro output.

## 3. Verificare localmente

```bash
ansible-playbook -i inventory/bootstrap.local.yml playbooks/bootstrap.yml --syntax-check
bash scripts/verify.sh
```

Atteso: tre nodi logici nell'inventario iniziale, sintassi/test/lint verdi.
Nessuno di questi comandi prova raggiungibilità o provisioning reale.
Consulta la CI per la prova bootstrap ripetuta su Debian 12 e 13; il
test di integrazione crea account, quindi va eseguito esclusivamente in
container usa-e-getta come in CI. Per baseline/systemd serve anche un lab VM.
Non installare servizi o accedere ai VPS per far passare questa fase.

**Gate:** registra SHA, verifiche e limiti. Se un controllo fallisce,
correggi in un branch e ripeti. Prima di ogni accesso remoto passa alla
[gestione identità e segreti](05-secrets.md).
