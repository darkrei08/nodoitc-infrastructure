# Fase 2 — Canary Debian e rete privata

[Indice](README.md) · [Indietro: segreti](05-secrets.md) · [English](../en/01-runbook.md) · [Avanti: recupero](04-recovery.md)

**Dove:** controller e console/sessioni del solo VPS canary.
**Prerequisiti:** fasi 0–1, prove isolate di bootstrap #1 revisionate, piano autorizzato per il singolo nodo, fingerprint, console del provider aperta, backup iniziale recuperabile e finestra di manutenzione. Anche SSH in lettura richiede autorizzazione. Non eseguire in blocco.

## 1. Verificare SSH

Dalla console del provider esegui il primo comando. Confronta la fingerprint con quella mostrata da SSH. Usa ssh-copy-id solo se il provider consente l'accesso root iniziale; altrimenti segui il recupero del provider. Non disabilitare il controllo host key.

```bash
# Provider console
ssh-keygen -lf /etc/ssh/ssh_host_ed25519_key.pub
```

```bash
# Controller: replace with the verified address
read -rp "VPS 01 public IP: " IP1
ssh-copy-id -i ~/.ssh/nodoitc-admin.pub "root@$IP1"
ssh -i ~/.ssh/nodoitc-admin "root@$IP1"
```

## 2. Bootstrap canary

Il comando crea account e concede sudo senza password all'account automation. Verifica prima chi controlla la chiave. Mantieni aperta la console. L'account preesistente non gestito viene rifiutato.

```bash
ansible-playbook -i inventory/bootstrap.local.yml playbooks/bootstrap.yml \
  --syntax-check
# Apply only with approval
ansible-playbook -i inventory/bootstrap.local.yml playbooks/bootstrap.yml \
  --limit vps-01 --private-key ~/.ssh/nodoitc-admin \
  -e confirm_automation_root=true
ssh -i ~/.ssh/nodoitc-admin "holo@$IP1"
```

Da console imposta una password locale robusta per holo se necessaria per sudo. Nella sessione holo esegui sudo -v, poi esci. Il controllo seguente deve restituire uid=0.

```bash
ssh -i ~/.ssh/nodoitc-automation "ansible@$IP1" 'sudo -n id'
```

## 3. Audit e baseline

L'audit è in lettura. Esamina l'anteprima prima di applicare. Check mode è incompleto: non garantisce assenza di effetti. Ripeti la baseline e indaga cambiamenti inattesi.

```bash
ansible-playbook -i inventory/bootstrap.local.yml playbooks/audit.yml \
  -u ansible --private-key ~/.ssh/nodoitc-automation --limit vps-01
ansible-playbook -i inventory/bootstrap.local.yml playbooks/base.yml \
  -u ansible --private-key ~/.ssh/nodoitc-automation --limit vps-01 --check
# Apply only after approval
ansible-playbook -i inventory/bootstrap.local.yml playbooks/base.yml \
  -u ansible --private-key ~/.ssh/nodoitc-automation --limit vps-01
```

## 4. Rete privata

Installa Tailscale sul canary, poi autenticalo dalla sessione SSH autorizzata. Completa il login tramite il link restituito. Installa e autentica Tailscale anche sul controller o verifica la raggiungibilità via Windows.

```bash
ansible-playbook -i inventory/bootstrap.local.yml playbooks/tailscale-install.yml \
  -u ansible --private-key ~/.ssh/nodoitc-automation --limit vps-01
ssh -t -i ~/.ssh/nodoitc-automation "ansible@$IP1" \
  'sudo tailscale up --hostname=vps-01'
ssh -i ~/.ssh/nodoitc-automation "ansible@$IP1" 'tailscale status; tailscale ip -4'
nano inventory/hosts.local.yml
```

Inserisci gli IP Tailscale effettivi. Configura grants nella console senza sostituire la policy esistente. Verifica SSH privato prima di modificare firewall o accesso pubblico.

```bash
read -rp "VPS 01 Tailscale IP: " TS1
ssh -i ~/.ssh/nodoitc-automation "ansible@$TS1" 'sudo -n id'
ansible vps -i inventory/hosts.local.yml -m ping -u ansible \
  --private-key ~/.ssh/nodoitc-automation --limit vps-01
```

Atteso SUCCESS. Relay opzionale: servono grant e porta UDP raggiungibile. Verifica la policy di esempio prima di integrarla.

```bash
ansible-playbook -i inventory/hosts.local.yml playbooks/relays.yml \
  -u ansible --private-key ~/.ssh/nodoitc-automation --limit vps-01 \
  -e confirm_relay_config=true
```

## 5. Gate di rete e arresto

Verifica che i gruppi e il target in inventario corrispondano al solo canary, registra raggiungibilità privata, sudo, policy e percorso di recupero. Una porta UDP di relay configurata non prova traffico relay; non sostituire i grant esistenti. Mantieni SSH pubblico/console finché l’accesso alternativo e il rollback non sono provati; nessun cutover automatico. Se fallisce, conserva l’accesso e segui le [note di rollback](../../docs/operations.md#verifica-e-rollback).

**Uscita:** evidenza per #1 e #2; passa al [backup e recupero](04-recovery.md) prima dei servizi. La replica sugli altri nodi è una decisione di rilascio, non una ripetizione cieca.
