# Runbook operativo / Operations runbook

## 0. Preparazione / Preparation

**IT:** Prerequisiti: Debian 12/13 o WSL Debian, accesso GitHub al repository privato, console del provider, backup ripristinabile e autorizzazione per il singolo nodo. I comandi di applicazione cambiano il nodo: fermati se non hai autorizzazione.
**EN:** Prerequisites: Debian 12/13 or WSL Debian, private GitHub access, provider console, recoverable backup and authorization for the individual host. Apply commands change the host: stop without authorization.

```bash
cat /etc/os-release
sudo apt update
sudo apt install -y ansible-core openssh-client git gh python3 python3-venv nano
gh auth login
mkdir -p ~/projects
cd ~/projects
gh repo clone darkrei08/nodoitc-infrastructure
cd nodoitc-infrastructure
git status --short --branch
ansible --version
```

**IT:** Atteso: checkout pulito e Ansible disponibile. Se il repository esiste già, usa il checkout esistente senza sovrascriverlo.
**EN:** Expected: clean checkout and working Ansible. If the repository already exists, use the existing checkout without overwriting it.

## 1. Identità e inventario / Identity and inventory

**IT:** Genera chiavi distinte solo se non esistono. Imposta passphrase robuste. La chiave automation equivale a root tramite sudo. Copia soltanto i file .pub.
**EN:** Generate distinct keys only if absent. Use strong passphrases. The automation key is root-equivalent through sudo. Copy only .pub files.

```bash
umask 077
mkdir -p ~/.ssh
ssh-keygen -t ed25519 -a 64 -f ~/.ssh/nodoitc-admin
ssh-keygen -t ed25519 -a 64 -f ~/.ssh/nodoitc-automation
eval "$(ssh-agent -s)"
ssh-add ~/.ssh/nodoitc-admin ~/.ssh/nodoitc-automation
cp ~/.ssh/nodoitc-admin.pub keys/admin.pub
cp ~/.ssh/nodoitc-automation.pub keys/automation.pub
cp inventory/bootstrap.yml inventory/bootstrap.local.yml
nano inventory/bootstrap.local.yml
ansible-inventory -i inventory/bootstrap.local.yml --graph
```

**IT:** Sostituisci gli indirizzi di documentazione con gli IP reali. Mantieni i nomi vps-01, vps-02, vps-03. Non committare inventari locali o chiavi.
**EN:** Replace documentation addresses with real IPs. Keep the vps-01, vps-02, vps-03 names. Do not commit local inventories or keys.

## 2. Verificare SSH / Verify SSH

**IT:** Dalla console del provider esegui il primo comando. Confronta la fingerprint con quella mostrata da SSH. Usa ssh-copy-id solo se il provider consente l'accesso root iniziale; altrimenti segui il recupero del provider. Non disabilitare il controllo host key.
**EN:** Run the first command in the provider console. Compare its fingerprint with SSH's prompt. Use ssh-copy-id only if the provider permits initial root access; otherwise follow the provider recovery procedure. Never disable host key checking.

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

## 3. Bootstrap canary / Canary bootstrap

**IT:** Il comando crea account e concede sudo senza password all'account automation. Verifica prima chi controlla la chiave. Mantieni aperta la console. L'account preesistente non gestito viene rifiutato.
**EN:** This creates accounts and grants passwordless sudo to automation. Verify key ownership first. Keep the console open. Unmanaged existing accounts are rejected.

```bash
ansible-playbook -i inventory/bootstrap.local.yml playbooks/bootstrap.yml \
  --syntax-check
# Apply only with approval
ansible-playbook -i inventory/bootstrap.local.yml playbooks/bootstrap.yml \
  --limit vps-01 --private-key ~/.ssh/nodoitc-admin \
  -e confirm_automation_root=true
ssh -i ~/.ssh/nodoitc-admin "holo@$IP1"
```

**IT:** Da console imposta una password locale robusta per holo se necessaria per sudo. Nella sessione holo esegui sudo -v, poi esci. Il controllo seguente deve restituire uid=0.
**EN:** Set a strong local password for holo from the console if needed for sudo. Run sudo -v in the holo session, then exit. The following must return uid=0.

```bash
ssh -i ~/.ssh/nodoitc-automation "ansible@$IP1" 'sudo -n id'
```

## 4. Audit e baseline / Audit and baseline

**IT:** L'audit è in lettura. Esamina l'anteprima prima di applicare. Check mode è incompleto: non garantisce assenza di effetti. Ripeti la baseline e indaga cambiamenti inattesi.
**EN:** Audit is read-only. Review the preview before applying. Check mode is incomplete: it does not guarantee no effects. Repeat the baseline and investigate unexpected changes.

```bash
ansible-playbook -i inventory/bootstrap.local.yml playbooks/audit.yml \
  -u ansible --private-key ~/.ssh/nodoitc-automation --limit vps-01
ansible-playbook -i inventory/bootstrap.local.yml playbooks/base.yml \
  -u ansible --private-key ~/.ssh/nodoitc-automation --limit vps-01 --check --diff
# Apply only after approval
ansible-playbook -i inventory/bootstrap.local.yml playbooks/base.yml \
  -u ansible --private-key ~/.ssh/nodoitc-automation --limit vps-01
```

## 5. Rete privata / Private network

**IT:** Installa Tailscale sul canary, poi autenticalo dalla sessione SSH autorizzata. Completa il login tramite il link restituito. Installa e autentica Tailscale anche sul controller o verifica la raggiungibilità via Windows.
**EN:** Install Tailscale on the canary, then authenticate from the authorized SSH session. Complete login using the returned link. Install and authenticate Tailscale on the controller too, or verify reachability via Windows.

```bash
ansible-playbook -i inventory/bootstrap.local.yml playbooks/tailscale-install.yml \
  -u ansible --private-key ~/.ssh/nodoitc-automation --limit vps-01
ssh -t -i ~/.ssh/nodoitc-automation "ansible@$IP1" \
  'sudo tailscale up --hostname=vps-01'
ssh -i ~/.ssh/nodoitc-automation "ansible@$IP1" 'tailscale status; tailscale ip -4'
cp inventory/hosts.yml inventory/hosts.local.yml
nano inventory/hosts.local.yml
```

**IT:** Inserisci gli IP Tailscale effettivi. Configura grants nella console senza sostituire la policy esistente. Verifica SSH privato prima di modificare firewall o accesso pubblico.
**EN:** Enter actual Tailscale IPs. Configure grants in the console without replacing the existing policy. Verify private SSH before changing firewall or public access.

```bash
read -rp "VPS 01 Tailscale IP: " TS1
ssh -i ~/.ssh/nodoitc-automation "ansible@$TS1" 'sudo -n id'
ansible vps -i inventory/hosts.local.yml -m ping -u ansible \
  --private-key ~/.ssh/nodoitc-automation --limit vps-01
```

**IT:** Atteso SUCCESS. Relay opzionale: servono grant e porta UDP raggiungibile. Verifica la policy di esempio prima di integrarla.
**EN:** Expected SUCCESS. Optional relays require grants and a reachable UDP port. Review the example policy before merging it.

```bash
ansible-playbook -i inventory/hosts.local.yml playbooks/relays.yml \
  -u ansible --private-key ~/.ssh/nodoitc-automation --limit vps-01 \
  -e confirm_relay_config=true
```

## 6. Segreti / Secrets

**IT:** Conserva password Vault nel password manager, separata dal file. Il Vault non protegge output o memoria. Usa no_log per task sensibili. Non passare password in argomenti. L'esempio crea un file cifrato esterno, non configura automaticamente i servizi.
**EN:** Store the Vault password in a password manager, separate from the file. Vault does not protect output or memory. Use no_log for sensitive tasks. Never pass passwords as arguments. This creates an external encrypted file; it does not configure services automatically.

```bash
umask 077
ansible-vault create ~/nodoitc-secrets.yml
ansible-vault edit ~/nodoitc-secrets.yml
# Only for a playbook that consumes these variables:
# ansible-playbook ... -e @~/nodoitc-secrets.yml --ask-vault-pass
```

## 7. Backup e servizi / Backups and services

**IT:** Prima dei servizi prepara repository Restic, credenziali protette e gruppo backup_hosts come in [backup](../docs/backup-recovery.md). Prova il restore su un host isolato. Senza prova non procedere. Docker è opzionale e modifica il nodo.
**EN:** Before services, prepare the Restic repository, protected credentials and backup_hosts group as described in [backup](../docs/backup-recovery.md). Test restore on an isolated host. Stop without proof. Docker is optional and changes the host.

```bash
# Only after preparing the backup configuration and approving the node
ansible-playbook -i inventory/hosts.local.yml playbooks/restic.yml \
  -u ansible --private-key ~/.ssh/nodoitc-automation --limit vps-01 \
  -e restic_backup_confirm=true
# On an approved Docker host only
ansible-playbook -i inventory/hosts.local.yml playbooks/docker.yml \
  -u ansible --private-key ~/.ssh/nodoitc-automation --limit vps-01 \
  -e confirm_docker_install=true
```

**IT:** Aggiungi esplicitamente il nodo a backup_hosts e docker_hosts prima dei comandi pertinenti. Per TLS, registry, K3s e Argo CD segui [platform](../docs/platform.md) e [GitOps](../docs/gitops.md); non installare cluster HA assumendo che standalone lo sia.
**EN:** Explicitly add the node to backup_hosts and docker_hosts before the relevant commands. Follow [platform](../docs/platform.md) and [GitOps](../docs/gitops.md) for TLS, registry, K3s and Argo CD; standalone is not HA.

## 8. Replicare e recuperare / Roll out and recover

**IT:** Ripeti i passi 2–7 per vps-02 e vps-03, uno alla volta, cambiando IP, hostname e --limit. Se fallisce un controllo, fermati, conserva la console e confronta stato e backup. Non ripristinare dati sopra sistemi live. Ruota credenziali esposte presso il servizio.
**EN:** Repeat steps 2–7 for vps-02 and vps-03, one at a time, changing IP, hostname and --limit. On failure stop, retain console access and compare state against backups. Never restore over live data. Rotate exposed credentials at the service.

**IT:** Per il solo rollback del relay, dalla sessione autorizzata:
**EN:** For relay-only rollback, from the authorized session:

```bash
sudo tailscale set --relay-server-port=""
tailscale status
```

**IT:** Registra esito, nodo, revisione Git e verifiche senza segreti. Consulta [readiness](../docs/readiness.md) prima del rilascio.
**EN:** Record outcome, host, Git revision and checks without secrets. Consult [readiness](../docs/readiness.md) before release.
