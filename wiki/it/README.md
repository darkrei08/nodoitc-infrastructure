# NodoITC — Guida operativa unica

[English](../en/README.md)

Guida per persone e agenti. Segui i capitoli adatti al tuo ruolo. Identifica il sistema su cui eseguire ogni comando e ottieni autorizzazione prima di operare su sistemi reali. Valori e output sono illustrativi.

<a name="learning-path"></a>

## Percorso progressivo

| Fase | Obiettivo | Leggi prima di agire |
|---|---|---|
| 0 | Preparare il controller e capire i confini | [00](#chapter-00), [07](#chapter-07) |
| 1 | Comprendere identità, chiavi e segreti | [11](#chapter-11), [15](#chapter-15), [16](#chapter-16), [05](#chapter-05) |
| 2 | Preparare un solo nodo e verificare la rete privata | [01](#chapter-01), [09](#chapter-09), [10](#chapter-10) |
| 3 | Verificare backup e recupero isolato | [04](#chapter-04) |
| 4 | Valutare servizi opzionali, solo dopo il recupero | [08](#chapter-08), [12](#chapter-12), [17](#chapter-17), [18](#chapter-18) |
| 5 | Delimitare il lavoro degli agenti | [19](#chapter-19), [contratto](../../AGENTS.md), [prompt](../../agents/MASTER-PROMPT.md) |
| 6 | Valutare la prontezza al rilascio | [20](#chapter-20) |

Non eseguire tutti i comandi in sequenza: ogni fase richiede i prerequisiti della precedente. Le fasi opzionali non sono necessarie per il bootstrap.

## Indice

- [00 — Configurazione iniziale](#chapter-00)
- [01 — Runbook operativo](#chapter-01)
- [02 — Contratto agenti](#chapter-02)
- [03 — Servizi opzionali](#chapter-03)
- [04 — Backup e recupero](#chapter-04)
- [05 — Gestire i segreti](#chapter-05)
- [06 — Piattaforma opzionale](#chapter-06)
- [07 — Architettura e confini](#chapter-07)
- [08 — Proxmox e Zot già esistente](#chapter-08)
- [09 — Tailscale: DNS, subnet, exit e relay](#chapter-09)
- [10 — SSH e post-quantum](#chapter-10)
- [11 — Utenti e permessi](#chapter-11)
- [12 — Komodo e Docker socket proxy](#chapter-12)
- [13 — Firewall e sysctl: configurazione mirata](#chapter-13)
- [14 — Rete avanzata: scegliere senza sovrapporre ruoli](#chapter-14)
- [15 — Utenti Linux e gruppi: passo per passo](#chapter-15)
- [16 — Chiavi SSH e hardening passo per passo](#chapter-16)
- [17 — Dockhand su una VM Docker](#chapter-17)
- [18 — Docker per un nuovo utente](#chapter-18)
- [19 — Agenti opzionali](#chapter-19)
- [20 — Verifica del rilascio](#chapter-20)

---

<a name="chapter-00"></a>

## 00 — Configurazione iniziale

### 1. Preparare il controller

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

### 2. Configurare il primo nodo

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

### 3. Preparare identità e accesso

Segui il passo 1 del runbook per generare le chiavi. Se esistono già, non sovrascriverle. Verifica la fingerprint dalla console del provider prima di accettare SSH. Copia solo la chiave pubblica tramite il metodo consentito dal provider.

Il bootstrap assegna sudo root-equivalente all'account automation. Richiede approvazione e console di recupero. Non procedere su un host esistente senza verificare account e backup.

### 4. Configurare la rete privata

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

### 5. Applicare e verificare

Segui [runbook](#chapter-01) per bootstrap, baseline e Tailscale, un nodo alla volta. Configura [segreti](#chapter-05) e prova [recupero](#chapter-04) prima dei [servizi](#chapter-03).

Registra revisione Git, host, autorizzazione, esiti e attività non eseguite. Non pubblicare inventari locali o credenziali.

---

<a name="chapter-01"></a>

## 01 — Runbook operativo

### 0. Preparazione

Prerequisiti: Debian 12/13 o WSL Debian, accesso GitHub al repository privato, console del provider, backup ripristinabile e autorizzazione per il singolo nodo. I comandi di applicazione cambiano il nodo: fermati se non hai autorizzazione.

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

Atteso: checkout pulito e Ansible disponibile. Se il repository esiste già, usa il checkout esistente senza sovrascriverlo.

### 1. Identità e inventario

Genera chiavi distinte solo se non esistono. Imposta passphrase robuste. La chiave automation equivale a root tramite sudo. Copia soltanto i file .pub.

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

Sostituisci gli indirizzi di documentazione con gli IP reali. Mantieni i nomi vps-01, vps-02, vps-03. Non committare inventari locali o chiavi.

### 2. Verificare SSH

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

### 3. Bootstrap canary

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

### 4. Audit e baseline

L'audit è in lettura. Esamina l'anteprima prima di applicare. Check mode è incompleto: non garantisce assenza di effetti. Ripeti la baseline e indaga cambiamenti inattesi.

```bash
ansible-playbook -i inventory/bootstrap.local.yml playbooks/audit.yml \
  -u ansible --private-key ~/.ssh/nodoitc-automation --limit vps-01
ansible-playbook -i inventory/bootstrap.local.yml playbooks/base.yml \
  -u ansible --private-key ~/.ssh/nodoitc-automation --limit vps-01 --check --diff
# Apply only after approval
ansible-playbook -i inventory/bootstrap.local.yml playbooks/base.yml \
  -u ansible --private-key ~/.ssh/nodoitc-automation --limit vps-01
```

### 5. Rete privata

Installa Tailscale sul canary, poi autenticalo dalla sessione SSH autorizzata. Completa il login tramite il link restituito. Installa e autentica Tailscale anche sul controller o verifica la raggiungibilità via Windows.

```bash
ansible-playbook -i inventory/bootstrap.local.yml playbooks/tailscale-install.yml \
  -u ansible --private-key ~/.ssh/nodoitc-automation --limit vps-01
ssh -t -i ~/.ssh/nodoitc-automation "ansible@$IP1" \
  'sudo tailscale up --hostname=vps-01'
ssh -i ~/.ssh/nodoitc-automation "ansible@$IP1" 'tailscale status; tailscale ip -4'
cp inventory/hosts.yml inventory/hosts.local.yml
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

### 6. Segreti

Conserva password Vault nel password manager, separata dal file. Il Vault non protegge output o memoria. Usa no_log per task sensibili. Non passare password in argomenti. L'esempio crea un file cifrato esterno, non configura automaticamente i servizi.

```bash
umask 077
ansible-vault create ~/nodoitc-secrets.yml
ansible-vault edit ~/nodoitc-secrets.yml
# Only for a playbook that consumes these variables:
# ansible-playbook ... -e @~/nodoitc-secrets.yml --ask-vault-pass
```

### 7. Backup e servizi

Prima dei servizi prepara repository Restic, credenziali protette e gruppo backup_hosts come in [backup](../../docs/backup-recovery.md). Prova il restore su un host isolato. Senza prova non procedere. Docker è opzionale e modifica il nodo.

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

Aggiungi esplicitamente il nodo a backup_hosts e docker_hosts prima dei comandi pertinenti. Per TLS, registry, K3s e Argo CD segui [platform](../../docs/platform.md) e [GitOps](../../docs/gitops.md); non installare cluster HA assumendo che standalone lo sia.

### 8. Replicare e recuperare

Ripeti i passi 2–7 per vps-02 e vps-03, uno alla volta, cambiando IP, hostname e --limit. Se fallisce un controllo, fermati, conserva la console e confronta stato e backup. Non ripristinare dati sopra sistemi live. Ruota credenziali esposte presso il servizio.

Per il solo rollback del relay, dalla sessione autorizzata:

```bash
sudo tailscale set --relay-server-port=""
tailscale status
```

Registra esito, nodo, revisione Git e verifiche senza segreti. Consulta [readiness](../../docs/readiness.md) prima del rilascio.

---

<a name="chapter-02"></a>

## 02 — Contratto agenti

### Scopo

Guida per agenti LLM che consultano o propongono modifiche a NodoITC. Non conferisce autorizzazione operativa. Le istruzioni dell'utente e le policy applicabili hanno precedenza.

### Sequenza

1. **IT:** Leggi [indice](README.md), [runbook](#chapter-01), inventario e playbook interessato. Verifica branch e diff. **EN:** Read the index, runbook, inventory and relevant playbook. Check branch and diff.
2. **IT:** Distingui lettura, simulazione e modifica. Prima di accessi remoti richiedi destinazione, operazione e credenziale autorizzate. **EN:** Distinguish read, simulation and mutation. Require authorization for remote destination, operation and credential.
3. **IT:** Non stampare secret, output di debug sensibile, kubeconfig o chiavi. Non usare credenziali ambientali. **EN:** Never print secrets, sensitive debug output, kubeconfigs or keys. Do not reuse ambient credentials.
4. **IT:** Usa un solo canary e verifica accesso di recupero. Non aggirare guardie, controlli SSH o conferme. **EN:** Use one canary and verify recovery access. Never bypass guards, SSH checks or confirmations.
5. **IT:** Esegui verifiche locali pertinenti; separa risultati osservati da ipotesi e attività non eseguite. **EN:** Run relevant local checks; separate observed results from assumptions and unexecuted work.

```bash
git status --short --branch
git diff --stat
ansible-inventory -i inventory/bootstrap.yml --graph
ansible-playbook -i inventory/bootstrap.yml playbooks/bootstrap.yml --syntax-check
```

### Handoff

```yaml
scope: local-read-only
git_revision: "<commit>"
target: "<logical-host-or-none>"
authorization: "<reference-or-none>"
checks:
  - command: "<non-secret command>"
    result: "passed | failed | not-run"
changes: []
risks: []
next_step: "<specific action>"
```

Non includere valori segreti nel report. Se un controllo fallisce, ferma il rollout e descrivi il blocco. Un check verde non dimostra un restore. **EN:** Never include secret values in reports. If a check fails, stop rollout and describe the blocker. A green check does not prove a restore.

---

<a name="chapter-03"></a>

## 03 — Servizi opzionali

### Condizioni

Completa prima il [runbook](#chapter-01). Scegli un host autorizzato; i gruppi nell'inventario locale devono includerlo. I comandi sono modifiche reali, non esempi da eseguire tutti insieme. Verifica porte, volumi, backup e conflitti prima dell'applicazione.

### Docker

Il gruppo docker_hosts seleziona i nodi. Il playbook rifiuta alcune installazioni in conflitto; non migra volumi esistenti. Dopo l'installazione verifica il servizio sul nodo.

```bash
ansible-playbook -i inventory/hosts.local.yml playbooks/docker.yml \
  -u ansible --private-key ~/.ssh/nodoitc-automation --limit vps-01 \
  -e confirm_docker_install=true
ssh -i ~/.ssh/nodoitc-automation "ansible@$TS1" 'sudo docker version; sudo docker compose version'
```

### Traefik e Zot

Prepara certificati, CA e htpasswd in /etc/nodoitc/platform sul nodo. Verifica i digest delle immagini e il bind IPv4. Il ruolo non genera certificati. Definisci le variabili non segrete platform_traefik_image, platform_zot_image e platform_bind_ip in un file locale protetto e controllato. Segui [platform](../../docs/platform.md) per i requisiti TLS.

```bash
# platform.local.yml must contain reviewed values; do not store secrets here.
ansible-playbook -i inventory/hosts.local.yml playbooks/platform-compose.yml \
  -u ansible --private-key ~/.ssh/nodoitc-automation --limit vps-01 \
  -e @platform.local.yml -e platform_compose_confirm=true
```

### K3s e Argo CD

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

---

<a name="chapter-04"></a>

## 04 — Backup e recupero

### Preparare

Il backup Restic richiede un repository già creato e una destinazione autorizzata. Sul nodo prepara /etc/nodoitc/restic con directory root:root 0700 e file repository, password, paths root:root 0400 o 0600. Il file paths contiene un percorso assoluto per riga. Per rclone servono anche configurazione cifrata e password protetta. Non copiare segreti in Git.

Conserva una copia indipendente della password nel password manager. Verifica il mount esterno prima di abilitare il timer. Aggiungi il nodo a backup_hosts nell'inventario locale.

```bash
ansible-playbook -i inventory/hosts.local.yml playbooks/restic.yml \
  -u ansible --private-key ~/.ssh/nodoitc-automation --limit vps-01 \
  -e restic_backup_confirm=true
ssh -i ~/.ssh/nodoitc-automation "ansible@$TS1" \
  'sudo systemctl status nodoitc-restic.timer --no-pager'
```

### Prova isolata

Su un host di recupero autorizzato, configura RESTIC_REPOSITORY_FILE e RESTIC_PASSWORD_FILE con percorsi protetti. Per rclone configura anche il backend come in [backup](../../docs/backup-recovery.md). Scegli uno snapshot e una directory vuota isolata. I seguenti comandi leggono il repository e scrivono solo nella destinazione di prova.

```bash
restic snapshots
restic check
read -rp "Snapshot ID: " SNAPSHOT
read -rp "Empty isolated recovery directory: " RECOVERY_DIR
# Verify the selected destination is empty and not a production path first.
restic restore "$SNAPSHOT" --target "$RECOVERY_DIR"
```

Confronta hash, permessi e dati applicativi. Per PostgreSQL ripristina dump nativi in un database nuovo isolato; una copia di file live non garantisce consistenza. Registra durata, snapshot, risultato e azioni senza segreti. Se fallisce, blocca il rollout. Non ripristinare sopra produzione.

---

<a name="chapter-05"></a>

## 05 — Gestire i segreti

### Vault locale

Vault cifra il file a riposo. Non rende automaticamente disponibili i segreti ai servizi. Conserva la password Vault nel password manager, separata dal file. Non usare segreti reali in esempi, inventari o argomenti della shell.

```bash
umask 077
ansible-vault create ~/nodoitc-secrets.yml
ansible-vault edit ~/nodoitc-secrets.yml
```

Per un playbook che dichiara di consumare queste variabili, aggiungi `-e @~/nodoitc-secrets.yml --ask-vault-pass`. I playbook attuali non configurano automaticamente servizi da quel file. Usa `no_log: true` nei task sensibili; evita `--diff` per dati riservati.

### Chiavi e recupero

Le chiavi SSH private restano sul controller. La chiave automation ha privilegi root tramite sudo: limita accesso e mantieni una copia di recupero protetta. Password Restic e certificati TLS vanno predisposti sul nodo con permessi restrittivi, tramite un canale autorizzato.

### Rotazione

1. Revoca la credenziale esposta presso il servizio.
2. Genera una nuova credenziale e aggiorna i consumatori autorizzati.
3. Verifica l'accesso e registra l'esito senza valori segreti.
4. Rimuovi le copie obsolete secondo la policy. La sola cancellazione da Git non revoca un segreto.

---

<a name="chapter-06"></a>

## 06 — Piattaforma opzionale

### Traefik e Zot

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

### K3s e GitOps

Ogni installazione K3s è indipendente. Verifica versione, spazio, CIDR e DNS in inventario. Dopo backup e approvazione scegli una release esatta:

```bash
read -rp "Versione K3s approvata: " K3S_VERSION
ansible-playbook -i inventory/hosts.local.yml playbooks/k3s-single.yml \
  -u ansible --private-key ~/.ssh/nodoitc-automation --limit vps-02 \
  -e confirm_k3s_install=true -e "k3s_version=$K3S_VERSION"
```

Verifica sul nodo `sudo k3s kubectl get nodes`. Argo CD richiede Helm 3 e kubeconfig locale; non configura SSO. Consulta [GitOps](../../docs/gitops.md) prima di installarlo. Non interpretare tre cluster standalone come HA.

### Kestra e agenti

I workflow e i servizi agenti sono esempi da validare in isolamento. Consulta [Kestra](../../docs/kestra.md) e [AI](../../docs/ai-operations.md). Non abilitare timer, credenziali o accessi di produzione senza approvazione separata.

---

<a name="chapter-07"></a>

## 07 — Architettura e confini

### Decisione iniziale

Separa piano di gestione, trasporto e servizi. Mantieni Proxmox come hypervisor; non installare Docker o Zot direttamente sull'host PVE. Preferisci una VM dedicata per workload Docker non fidati o che richiedono privilegi; un LXC non privilegiato è leggero ma condivide il kernel. Non abilitare nesting o dispositivi senza necessità.

| Componente | Collocazione consigliata | Responsabilità |
|---|---|---|
| Proxmox | Host fisico | VM, LXC, storage e backup |
| Tailscale | Controller e nodi; router dedicato se serve | Rete privata, rotte approvate |
| Zot esistente | Lascia dove si trova finché non è censito | Immagini OCI, TLS, autenticazione |
| Docker nuovo | VM dedicata; LXC solo dopo valutazione | Servizi containerizzati |
| VPS | Nodi separati | Ansible e workload per ruolo |

Un router di subnet non è un exit node. Un peer relay non è un proxy applicativo. Nessuna di queste funzioni è necessaria se i client possono collegarsi direttamente.

### Prima di cambiare

1. Annota VLAN/CIDR, DNS, indirizzi di gestione, CTID/VMID, storage e proprietario di ogni servizio fuori da Git.
2. Identifica chi usa il registry e dove risiedono i dati. Verifica un restore prima di migrare.
3. Disegna i flussi necessari: controller → SSH; client → registry HTTPS; router → LAN autorizzata.
4. Applica un solo cambiamento per volta con console di recupero disponibile.

Proxmox e TrueNAS restano fuori dai playbook automatici attuali. I comandi delle pagine successive sono procedure manuali, non un deployment verificato.

Fonti: [Proxmox VE](https://pve.proxmox.com/pve-docs/), [Tailscale subnet routers](https://tailscale.com/docs/features/subnet-routers).

---

<a name="chapter-08"></a>

## 08 — Proxmox e Zot già esistente

### 1. Censimento senza modifiche

Dalla console Proxmox autorizzata:

~~~bash
pveversion
pct list
qm list
pvesm status
~~~

Seleziona il CTID reale dalla lista, poi esamina la configurazione localmente (può contenere dati sensibili):

~~~bash
read -rp "CTID esistente: " CTID
pct config "$CTID"
~~~

Apri la console del container dalla GUI. Individua servizio, porta, volume e modalità di avvio. Se usa Docker:

~~~bash
sudo docker ps --format 'table {{.Names}}\t{{.Image}}\t{{.Ports}}'
~~~

Non pubblicare output di inspect, variabili d'ambiente o file di configurazione. Se Zot è un servizio systemd, verifica il nome effettivo con systemctl; non assumere Docker.

### 2. Collegare senza reinstallare

Mantieni immagine, volume, credenziali e TLS esistenti. Dal client autorizzato imposta il nome DNS reale del registry:

~~~bash
read -rp "Hostname HTTPS del registry: " REGISTRY
getent hosts "$REGISTRY"
curl --silent --show-error --output /dev/null --write-out '%{http_code}\n' "https://$REGISTRY/v2/"
~~~

HTTP 200 o 401 indica una risposta del servizio; 401 richiede autenticazione. Verifica che il certificato sia valido per il nome e la CA sia fidata. Per una CA privata usa il bundle approvato con --cacert, mai --insecure.

Per Docker configura prima un credential helper sul client. Usa un account dedicato a privilegi minimi e inserisci la password al prompt:

~~~bash
docker login "$REGISTRY"
read -rp "Riferimento immagine noto con @sha256:...: " IMAGE_REF
docker pull "$IMAGE_REF"
~~~

Un login riuscito non prova il recupero dei dati. Usa un digest già verificato.

### Collegamento alla rete privata

Se il registry è solo sulla LAN, preferisci una rotta di subnet limitata tramite il router dedicato descritto in [Tailscale](#chapter-09). Mantieni il nome HTTPS esistente tramite split DNS. In alternativa installa Tailscale nel guest se vuoi un endpoint tailnet dedicato; in quel caso verifica che il nome usato dai client sia incluso nel certificato. Nessuna delle due opzioni richiede un exit node.

Per una verifica Ansible separata, crea solo dopo aver verificato accesso e fingerprint un inventario locale, ad esempio:

~~~yaml
all:
  hosts:
    zot-observe:
      ansible_host: registry.example.internal
      ansible_user: existing-admin
~~~

Sostituisci i valori con quelli reali, conserva il file in inventory/lab.local.yml e verifica:

~~~bash
ansible -i inventory/lab.local.yml zot-observe -m ping
~~~

Il ping Ansible richiede Python nel guest e accesso SSH autorizzato. Non eseguire bootstrap o playbook di provisioning sul container esistente.

### 3. Nuovo ambiente, solo se necessario

In Proxmox crea dalla GUI una VM Debian dedicata se serve isolamento più forte. Per LXC scegli non privilegiato e storage con backup; valuta i requisiti prima di abilitare nesting. Non cambiare il container Zot esistente. Per Tailscale in LXC consulta [Tailscale](#chapter-09).

Il playbook platform-compose.yml crea uno stack separato: non è una procedura di adozione del registry esistente. Prima di usarlo verifica porte, volumi, digest, certificati e backup; non collegarlo ai dati esistenti alla cieca.

### Recupero

Salva configurazione, dati e segreti separatamente in un backup protetto. Prova il ripristino in un ambiente isolato e verifica il pull. Non cancellare volumi né eseguire garbage collection durante l'integrazione.

Fonti: [Zot autenticazione e TLS](https://zotregistry.dev/v2.1.12/articles/authn-authz/), [Proxmox guide](https://pve.proxmox.com/pve-docs/).

---

<a name="chapter-09"></a>

## 09 — Tailscale: DNS, subnet, exit e relay

### Scegli la funzione

| Obiettivo | Funzione |
|---|---|
| Raggiungere nodi per nome | MagicDNS per dispositivi nella tailnet |
| Raggiungere un IP LAN senza client | Subnet router con rotta approvata |
| Risolvere nomi LAN esistenti | Split DNS verso resolver LAN raggiungibile |
| Instradare Internet tramite un nodo | Exit node, approvato e selezionato dal client |
| Migliorare connessioni non dirette | Peer relay, altrimenti DERP |

MagicDNS non è discovery multicast della LAN: mDNS e broadcast normalmente non attraversano la tailnet. Per servizi LAN usa DNS unicast gestito e rotte specifiche; non aprire tutta la LAN per comodità.

### 1. Verifica dal client

~~~bash
tailscale status
tailscale ip -4
read -rp "Nome del nodo nella tailnet: " NODE
tailscale ping "$NODE"
getent hosts "$NODE"
~~~

Abilita MagicDNS nella console DNS della tailnet. Verifica il nome completo se il nome breve è ambiguo. Per un nome come registry.home.example configura split DNS per il dominio LAN verso un resolver che conosca quel record; il resolver e il servizio devono essere raggiungibili tramite rotte e grant.

### 2. Router dedicato su Proxmox

Puoi usare una piccola VM o un LXC non privilegiato dedicato. Per LXC, nella GUI Proxmox → Resources → Add → Device Passthrough aggiungi /dev/net/tun; arresto e avvio del solo container richiedono una finestra di manutenzione. Non rendere privilegiato il container. Installa Tailscale nel guest seguendo la guida ufficiale.

Sul router Linux, dopo aver verificato firewall e autorizzazione, abilita forwarding persistente secondo la guida ufficiale. Sostituisci il CIDR con la sola subnet necessaria:

Prima controlla la configurazione esistente:

~~~bash
sysctl net.ipv4.ip_forward net.ipv6.conf.all.forwarding
~~~

Se necessario, crea tramite sudoedit /etc/sysctl.d/99-nodoitc-forward.conf con il contenuto seguente (la seconda riga serve per IPv6). Verifica prima che il firewall neghi forwarding non autorizzato:

~~~text
net.ipv4.ip_forward = 1
net.ipv6.conf.all.forwarding = 1
~~~

Applica solo dopo revisione:

~~~bash
sudo sysctl -p /etc/sysctl.d/99-nodoitc-forward.conf
~~~

Il comando seguente sostituisce le rotte pubblicizzate: se ne esistono altre, includile nella lista approvata.

~~~bash
read -rp "CIDR LAN autorizzato: " LAN_CIDR
sudo tailscale set --advertise-routes="$LAN_CIDR"
~~~

Approva la rotta in Machines → Subnets e limita l'accesso con grants. Su un client Linux che deve usare la rotta:

~~~bash
sudo tailscale set --accept-routes=true
~~~

Verifica una porta del servizio autorizzato. Il router usa normalmente SNAT: il servizio LAN può vedere l'IP del router. Per alta disponibilità progetta router ridondanti e prova il failover.

### 3. Exit node opzionale

Non serve per raggiungere Zot. Su un nodo dedicato con forwarding e firewall verificati:

~~~bash
sudo tailscale set --advertise-exit-node
~~~

Approva in console e consenti l'uso tramite policy. Sul client autorizzato:

~~~bash
read -rp "IP Tailscale dell'exit node: " EXIT_IP
sudo tailscale set --exit-node="$EXIT_IP"
# Per tornare alla connessione normale:
sudo tailscale set --exit-node=
~~~

L'accesso LAN locale mentre si usa un exit node è disabilitato per default; abilitalo solo se necessario e valutato. Non usare l'exit node come sostituto del subnet router.

### 4. Peer relay opzionale

Misura prima con tailscale ping e status. Per relay serve una versione supportata (almeno 1.86), UDP raggiungibile e grant con capability tailscale.com/cap/relay. Il file policies/peer-relay.example.hujson è un esempio da integrare, non sostituisce la policy. Il playbook relays.yml imposta la porta su nodi già registrati, non configura grant o firewall.

Fonti: [MagicDNS](https://tailscale.com/docs/features/magicdns), [subnet](https://tailscale.com/docs/features/subnet-routers), [exit](https://tailscale.com/docs/features/exit-nodes/configure), [relay](https://tailscale.com/docs/features/peer-relay), [LXC](https://tailscale.com/docs/features/containers/lxc/lxc-unprivileged).

---

<a name="chapter-10"></a>

## 10 — SSH e post-quantum

Per creare e copiare le chiavi e scegliere un gestore, segui [Chiavi SSH passo per passo](#chapter-16).

### Cosa protegge

OpenSSH 9.0 offre per default uno scambio di chiavi ibrido post-quantum; OpenSSH 9.9 aggiunge mlkem768x25519-sha256, preferito di default dalla 10.0. Verifica comunque le versioni e la negoziazione reali. Lo scambio di chiavi non rende automaticamente post-quantum le firme di autenticazione: una chiave Ed25519 resta classica.

### 1. Verifica locale

Sul controller Linux/WSL:

~~~bash
ssh -V
ssh -Q kex
~~~

Su un nodo autorizzato, dalla console locale:

~~~bash
sudo sshd -t
sudo sshd -T | grep -E '^(kexalgorithms|passwordauthentication|permitrootlogin|pubkeyauthentication) '
~~~

L'output effettivo può dipendere da Match e Include: per casi condizionali verifica anche sshd -T -C con utente, host e indirizzo reali. Non forzare un singolo KEX senza verificare tutti i client.

### 2. Verifica negoziazione

Solo con destinazione autorizzata e fingerprint verificata da console:

~~~bash
read -rp "Host SSH autorizzato: " SSH_HOST
ssh -vv -o BatchMode=yes "$SSH_HOST" true
~~~

Cerca "kex: algorithm:" nell'output. Se contiene mlkem768x25519-sha256 o un ibrido sntrup supportato, quella sessione ha negoziato un KEX ibrido. Se manca, aggiorna tramite i repository supportati e verifica eventuali override. Non disabilitare il controllo della host key. Non condividere log completi senza revisione.

### 3. Hardening senza perdere accesso

1. Mantieni aperta la console del provider e una sessione funzionante.
2. Verifica accesso con chiave per amministratore e account Ansible, e sudo previsto.
3. Valuta PasswordAuthentication no e PermitRootLogin no solo dopo i test; applica tramite configurazione gestita e valida con sshd -t prima di ricaricare il servizio.
4. Apri una seconda sessione dalla rete privata. Solo dopo verifica il firewall e valuta di rimuovere l'accesso pubblico. In caso di errore ripristina dalla console.

Proteggi chiavi private con passphrase, separa umano e automazione e conserva il recupero offline. Il ruolo attuale non impone un KEX post-quantum: questa è una procedura di verifica, non una garanzia.

Fonte: [OpenSSH post-quantum cryptography](https://www.openssh.org/pq.html).

---

<a name="chapter-11"></a>

## 11 — Utenti e permessi

### 1. Distingui le identità

Un utente Linux, un utente Proxmox e un utente Komodo sono identità diverse. Crea un'identità per persona e una separata per ogni automazione. Concedi solo i permessi necessari; verifica l'accesso prima di rimuovere quello precedente.

### 2. Linux Debian

Segui [Utenti Linux e gruppi passo per passo](#chapter-15). La guida distingue console root e utente con sudo e usa nomi di esempio già compilati. Il bootstrap NodoITC gestisce già holo e ansible: non ricrearli manualmente. Il sudo senza password di Ansible equivale a root.

### 3. Proxmox

Nella GUI: Datacenter → Permissions → Users → Add. Scegli il realm appropriato; @pve non è @pam. In Permissions assegna un ruolo al percorso della sola VM/LXC necessario. Per sola lettura valuta PVEAuditor; controlla i privilegi effettivi. Abilita MFA secondo il realm.

Esempio dalla console PVE autorizzata, per un nuovo utente locale PVE e un singolo guest già esistente:

~~~bash
read -rp "Utente PVE (senza @pve): " PVE_USER
read -rp "ID guest esistente: " GUEST_ID
pveum user add "$PVE_USER@pve"
pveum passwd "$PVE_USER@pve"
pveum acl modify "/vms/$GUEST_ID" -user "$PVE_USER@pve" -role PVEAuditor
pveum user permissions "$PVE_USER@pve" --path "/vms/$GUEST_ID"
~~~

Per API usa un token separato con privilege separation e ACL minime; conserva il valore solo nel vault. Non concedere Administrator su / per comodità.

### 4. Komodo

Crea il primo amministratore in ambiente privato come in [Komodo](#chapter-12). Per le persone usa il provider OIDC o la registrazione locale controllata; abilita i nuovi utenti singolarmente e assegna accesso ai soli resource necessari. Non condividere l'account admin. Separa chi osserva da chi può distribuire o eseguire terminali.

Con login locale abilita KOMODO_LOCAL_AUTH e lascia disabilitato KOMODO_ENABLE_NEW_USERS. La persona si registra; l'admin apre la pagina dell'utente, lo abilita e assegna i permessi alle risorse. Verifica con un login separato che non possa accedere ad altre risorse. Configura il secondo fattore dove disponibile.

Fonti: [Proxmox VE guide](https://pve.proxmox.com/pve-docs/), [Komodo authentication](https://komo.do/docs/setup/authentication), [Docker post-install](https://docs.docker.com/engine/install/linux-postinstall/).

---

<a name="chapter-12"></a>

## 12 — Komodo e Docker socket proxy

### Confini

Komodo Core gestisce risorse e utenti; Periphery esegue operazioni sui nodi Docker. Preferisci una VM dedicata per Core e database. Periphery con accesso Docker è un componente altamente privilegiato: il gruppo docker equivale sostanzialmente a root. Un socket montato con :ro non rende l'API di sola lettura.

### 1. Preparare Core

Segui la [procedura MongoDB ufficiale](https://komo.do/docs/setup/mongo) su una VM dedicata con Docker Compose recente. Scarica i tre file dalla stessa release/tag verificata, non copiare secret nel repository:

~~~bash
mkdir -p ~/komodo && chmod 700 ~/komodo
cd ~/komodo
read -rp "Tag release Komodo verificato: " TAG
curl -fsSLo mongo.compose.yaml "https://raw.githubusercontent.com/moghtech/komodo/$TAG/compose/mongo.compose.yaml"
curl -fsSLo core.env "https://raw.githubusercontent.com/moghtech/komodo/$TAG/compose/core.env"
curl -fsSLo periphery.env "https://raw.githubusercontent.com/moghtech/komodo/$TAG/compose/periphery.env"
chmod 600 core.env periphery.env
~~~

Verifica che i file corrispondano alla documentazione della release. Modifica core.env e periphery.env con un editor: password database e admin forti, KOMODO_HOST, percorso backup protetto, versione immagini verificata e chiavi di cifratura secondo la guida ufficiale. Non usare credenziali predefinite. Limita la pubblicazione di 9120 a loopback o a un IP privato esplicito nel Compose; configura TLS sul reverse proxy prima dell'accesso. Il file ufficiale può includere Periphery con socket e /proc: valuta questi privilegi prima di avviare.

~~~bash
docker compose -p komodo -f mongo.compose.yaml --env-file core.env --env-file periphery.env config --quiet
# Solo dopo revisione e autorizzazione del deployment:
docker compose -p komodo -f mongo.compose.yaml --env-file core.env --env-file periphery.env up -d
docker compose -p komodo -f mongo.compose.yaml --env-file core.env --env-file periphery.env ps
~~~

Accedi con l'admin iniziale da rete privata. Configura utenti e backup del database e della chiave di cifratura separatamente. Non pubblicare output di config o log senza controllo.

### 2. Collegare un altro nodo

In Settings → Onboard crea una chiave di onboarding. Segui [Connect More Servers](https://komo.do/docs/setup/connect-servers) per la versione installata: Periphery può collegarsi in uscita a Core via TLS. Conserva la chiave in un file protetto e rimuovila dopo l'uso. Scarica lo script dal tag della release installata:

~~~bash
read -rp "Tag release verificato: " TAG
curl -fsSLo setup-periphery.py "https://raw.githubusercontent.com/moghtech/komodo/$TAG/scripts/setup-periphery.py"
~~~

Ispeziona lo script prima di eseguirlo. Su un nuovo nodo autorizzato:

~~~bash
read -rp "URL HTTPS di Core: " CORE_URL
read -rp "Nome server in Komodo: " SERVER_NAME
read -rp "Percorso file onboarding protetto: " KEY_FILE
sudo python3 ./setup-periphery.py --core-address="$CORE_URL" --connect-as="$SERVER_NAME" --onboarding-key-file="$KEY_FILE"
~~~

Verifica stato OK e identità del server. Non installare Periphery sull'host Proxmox: usa la VM Docker autorizzata. Evita porte Periphery pubbliche.

### 3. Socket proxy: osservazione limitata

Un proxy restringe endpoint, non isola completamente Docker. Per Komodo che distribuisce servono operazioni di scrittura: non presumere che un proxy read-only supporti Stack o terminali. Mantieni Periphery su nodo fidato e separato. Per un osservatore compatibile, questo esempio non pubblica porte e consente solo ping/versione; scegli un digest verificato:

~~~yaml
services:
  socket-proxy:
    image: ${SOCKET_PROXY_IMAGE:?set a verified image digest}
    restart: unless-stopped
    volumes:
      - /var/run/docker.sock:/var/run/docker.sock:ro
    environment:
      POST: "0"
      EVENTS: "0"
      PING: "1"
      VERSION: "1"
    networks: [observe]
networks:
  observe:
    internal: true
~~~

Salva fuori da Git come compose.yml. Imposta SOCKET_PROXY_IMAGE a un riferimento tecnativa/docker-socket-proxy@sha256 con digest verificato:

~~~bash
read -rp "Riferimento immagine verificato con digest: " SOCKET_PROXY_IMAGE
export SOCKET_PROXY_IMAGE
docker compose config --quiet
# Solo dopo revisione e autorizzazione:
docker compose up -d
docker compose ps
~~~

Collega alla rete solo un client fidato compatibile; usa tcp://socket-proxy:2375 solo dentro quella rete. Non pubblicare 2375. Anche GET su endpoint container può rivelare segreti; non abilitare CONTAINERS o POST indiscriminatamente. Il proxy non è un confine sufficiente contro un client che può creare container.

Fonti: [Komodo setup](https://komo.do/docs/setup), [Socket proxy](https://github.com/Tecnativa/docker-socket-proxy), [Docker security](https://docs.docker.com/engine/security/).

---

<a name="chapter-13"></a>

## 13 — Firewall e sysctl: configurazione mirata

### Non applicare il blocco UFW indiscriminatamente

Il blocco di esempio con ufw reset e decine di porte non è una baseline sicura. Reset rimuove regole esistenti; aprire database, mail, DNS e SSH a tutti aumenta l'esposizione. Le regole senza protocollo possono aprire sia TCP sia UDP. Non usare la stessa policy su PVE, VPS e guest.

### 1. Inventario

Su un guest Debian autorizzato:

~~~bash
sudo ufw status verbose
sudo ufw status numbered
sudo ss -lntup
sysctl net.ipv4.ip_forward net.ipv6.conf.all.forwarding
~~~

Confronta servizi, interfacce e sorgenti autorizzate con le regole del provider. Non incollare output con dati sensibili. Su Proxmox valuta il firewall PVE a livello datacenter, nodo e guest: non sovrapporre UFW senza un piano.

### 2. Regole di esempio

Mantieni console e sessione di recupero aperte. Prima verifica porta SSH effettiva e subnet amministrativa. Il dry-run non applica regole:

~~~bash
read -rp "Subnet amministrativa autorizzata: " ADMIN_CIDR
read -rp "Porta TCP SSH effettiva: " SSH_PORT
sudo ufw --dry-run allow from "$ADMIN_CIDR" to any port "$SSH_PORT" proto tcp
~~~

Solo dopo approvazione applica la regola senza --dry-run. Verifica una seconda sessione prima di impostare default deny incoming o abilitare UFW. Controlla dall'esterno le porte realmente raggiungibili. Non usare reset come procedura di routine.

Docker può pubblicare porte attraverso regole NAT che aggirano le normali regole UFW. Preferisci bind su IP privato, firewall del provider e regole compatibili con il backend Docker; verifica dall'esterno. Non modificare alla cieca le catene Docker o Tailscale.

### 3. Sysctl

I file sysctl forniti sono materiale di confronto, non profili pronti. Non copiare in blocco sysctl-opt.conf o sysctl.conf.vps.conf. Forwarding serve solo ai router; rp_filter strict può rompere routing asimmetrico o VPN; buffer TCP, swappiness e BBR dipendono da carico e kernel.

~~~bash
sysctl net.ipv4.conf.all.rp_filter
sysctl net.ipv4.tcp_congestion_control
sysctl net.ipv4.tcp_available_congestion_control
~~~

Misura prima di modificare. Per un router usa un file dedicato in /etc/sysctl.d/ solo per i parametri approvati, registra i valori precedenti e verifica il recupero. Vedi [Tailscale](#chapter-09). Non eseguire sysctl --system alla cieca su PVE o VPS: carica anche altre configurazioni.

### 4. SSH e Fail2Ban

Segui [SSH](#chapter-10) prima di cambiare porte o disabilitare password. Fail2Ban è opzionale, non sostituisce chiavi e accesso privato. Se adottato, configura porta e backend coerenti con i log reali, poi verifica con fail2ban-client status sshd. Su Debian i log possono essere in journald invece di /var/log/auth.log.

Fonti: [Docker e UFW](https://docs.docker.com/engine/network/packet-filtering-firewalls/), [Linux sysctl](https://docs.kernel.org/networking/ip-sysctl.html), [UFW](https://documentation.ubuntu.com/server/how-to/security/firewalls/).

---

<a name="chapter-14"></a>

## 14 — Rete avanzata: scegliere senza sovrapporre ruoli

### Mappa del materiale Proxmox

| Materiale di partenza | Uso consigliato |
|---|---|
| Guida iniziale Proxmox | Inventario bridge, storage e backup; non sostituire la rete in esercizio. |
| Tailscale armonizzata | [Subnet, DNS, exit e relay](#chapter-09) con approvazione separata. |
| Gateway ProtonVPN / client Windows-Linux | Opzione di egress, non requisito per la LAN. |
| Cloudflare Tunnel / Traefik | Pubblicazione selettiva, distinta da DNS-01. |
| Cert / Serve / Funnel | Certificati, servizio privato e pubblicazione Internet sono funzioni diverse. |
| DERP | Relay di trasporto; non è il peer relay né un exit node. |
| Sysctl | [Valutazione per ruolo](#chapter-13), non copia integrale. |

### Cloudflare e Tailscale

Per un servizio privato preferisci Tailscale più DNS e TLS. Tailscale Serve espone a utenti autorizzati della tailnet; Funnel rende il servizio pubblico. Cloudflare Tunnel può pubblicare un'origine senza aprire porte in ingresso, ma richiede una policy di accesso esplicita. DNS-01 con token Cloudflare per certificati non richiede un tunnel. Limita il token alla zona e ai permessi DNS necessari.

Prima di pubblicare: identifica hostname, origine e utenti; configura autenticazione, TLS e log; verifica da una rete esterna autorizzata che solo il servizio previsto sia raggiungibile. Non pubblicare pannelli PVE, Docker o registry per comodità.

### ProtonVPN ed exit node

Un exit node Tailscale instrada traffico Internet; aggiungere ProtonVPN introduce una seconda politica di routing e DNS. Prima progetta route, IPv6, DNS, comportamento al guasto e isolamento. Non applicare regole NAT o cambiare default route su un host di gestione senza console e piano di rollback. Verifica che l'uso sia consentito dalla rete e dal provider. Per raggiungere Zot in LAN basta normalmente una subnet route.

### DERP e peer relay

Usa prima i relay DERP gestiti da Tailscale. Un peer relay dedicato richiede grant e UDP raggiungibile; un DERP self-hosted richiede invece dominio, TLS, manutenzione e progettazione separata. Non copiare uno script di installazione o aprire porte senza valutazione. Vedi [Tailscale](#chapter-09).

Fonti: [Tailscale Serve](https://tailscale.com/docs/features/tailscale-serve), [Funnel](https://tailscale.com/docs/features/tailscale-funnel), [Cloudflare Tunnel](https://developers.cloudflare.com/cloudflare-one/connections/connect-networks/), [DERP](https://tailscale.com/docs/reference/derp-servers).

---

<a name="chapter-15"></a>

## 15 — Utenti Linux e gruppi: passo per passo

### Prima di iniziare

Nel prompt `[root@pve ~]$` sei già root: **non usare sudo**. Il testo del prompt non va copiato. `read` attende un valore; Ctrl+C interrompe la lettura e può lasciare la variabile vuota. Per imparare usiamo il nome concreto `alice`: sostituiscilo con il nome desiderato in ogni comando.

Questi passi sono per un guest Debian autorizzato. Su Proxmox, per la sola GUI crea un utente **PVE** come in [Utenti e permessi](#chapter-11): non serve un account Linux. Un utente Linux non riceve automaticamente permessi nella GUI. Evita modifiche all'host PVE senza un piano.

### 1. Controlla la sessione

~~~bash
whoami
id
getent passwd alice
~~~

Se whoami restituisce root, usa i comandi della sezione successiva senza sudo. Se alice esiste già, fermati e verifica a chi appartiene: non ricrearla. Se sei un utente amministrativo con sudo, anteponi sudo ai comandi che modificano il sistema.

### 2. Crea l'utente dalla console root

~~~bash
adduser alice
id alice
~~~

Inserisci la password quando richiesta; non appare sullo schermo. I campi descrittivi sono facoltativi. Risultato atteso: id mostra alice e i suoi gruppi.

Esempio indicativo:

~~~text
uid=1001(alice) gid=1001(alice) groups=1001(alice)
~~~

Se compare `adduser: The user 'alice' already exists`, verifica l'account esistente invece di ripetere la creazione.

### 3. Aggiungi al gruppo appropriato

Per un gruppo applicativo condiviso, non per l'amministrazione:

~~~bash
getent group ops-shared
~~~

Se non esiste, crealo; poi aggiungi alice:

~~~bash
groupadd ops-shared
usermod -aG ops-shared alice
id alice
~~~

Se il gruppo esiste già, salta groupadd. `-aG` aggiunge senza rimuovere i gruppi esistenti. L'appartenenza da sola non concede accesso ai file: servono anche permessi o ACL sulla risorsa.

Esempio indicativo di `id alice` (gli ID variano):

~~~text
uid=1001(alice) gid=1001(alice) groups=1001(alice),1002(ops-shared)
~~~

`id alice` mostra i gruppi registrati; nella sessione di alice usa `id` dopo un nuovo login. Per Docker vedi [Docker per un nuovo utente](#chapter-18).

Per una nuova directory condivisa:

~~~bash
install -d -o root -g ops-shared -m 2770 /srv/nodoitc/shared
ls -ld /srv/nodoitc/shared
~~~

Il bit setgid mantiene il gruppo sui nuovi file; la possibilità di scriverli dipende anche da umask e ACL.

Per rimuovere solo l'appartenenza al gruppo, senza cancellare l'utente:

~~~bash
gpasswd -d alice ops-shared
id alice
~~~

Le sessioni già aperte possono mantenere i vecchi gruppi: per revocare l'accesso verifica e termina le sessioni interessate secondo la policy.

Solo per un amministratore autorizzato di un guest Debian:

~~~bash
usermod -aG sudo alice
~~~

Il gruppo sudo concede privilegi elevati secondo la policy del guest. Non aggiungere utenti a docker per comodità: su Docker rootful equivale sostanzialmente a root. Esci e accedi di nuovo perché i nuovi gruppi siano attivi; verifica con `id`.

### 4. Accesso SSH

Segui [Chiavi SSH](#chapter-16). Mantieni aperta la console finché il nuovo accesso non funziona.

### Gruppi nella GUI Proxmox

I gruppi PVE sono distinti dai gruppi Linux. In Datacenter → Permissions → Groups crea il gruppo, aggiungi l'utente e assegna una ACL al percorso del guest. Per un gruppo nuovo, dalla console PVE autorizzata:

~~~bash
pveum group add guest-auditors
pveum acl modify /vms/123 -group guest-auditors -role PVEAuditor
pveum user modify alice@pve -groups guest-auditors
pveum user permissions alice@pve --path /vms/123
~~~

Sostituisci 123 con un guest esistente. `--groups` imposta l'elenco completo: verifica e conserva gli altri gruppi già assegnati. L'esempio presuppone che alice@pve esista e non abbia altri gruppi.

---

<a name="chapter-16"></a>

## 16 — Chiavi SSH e hardening passo per passo

### 1. Crea la chiave sul controller, non sul server

Esegui in WSL Debian sul PC. Verifica prima che il nome non esista già:

~~~bash
ls -l ~/.ssh
~~~

Se i file esistono, scegli un nome nuovo. Altrimenti:

~~~bash
mkdir -p ~/.ssh
chmod 700 ~/.ssh
ssh-keygen -t ed25519 -a 64 -f ~/.ssh/nodoitc-alice -C alice-nodoitc
~~~

Inserisci una passphrase robusta al prompt. `nodoitc-alice` è la chiave privata: non copiarla sul server o in Git. `nodoitc-alice.pub` è quella pubblica.

Un messaggio come `Your public key has been saved in .../nodoitc-alice.pub` conferma la creazione. Non mostrare né condividere il file senza estensione.

### 2. Verifica il server e copia solo la pubblica

Dalla console del server autorizzato leggi la fingerprint:

~~~bash
ssh-keygen -lf /etc/ssh/ssh_host_ed25519_key.pub
~~~

Dal controller sostituisci 192.0.2.10 con l'IP reale (è un indirizzo di esempio). Al primo collegamento confronta la fingerprint con la console; se diversa, fermati. Serve un metodo di login iniziale già autorizzato:

~~~bash
ssh-copy-id -i ~/.ssh/nodoitc-alice.pub alice@192.0.2.10
ssh -o IdentitiesOnly=yes -o PreferredAuthentications=publickey -i ~/.ssh/nodoitc-alice alice@192.0.2.10
~~~

Se riesce, vedrai il prompt del server come `alice@...:~$`. Una richiesta della passphrase locale è normale; `Permission denied (publickey)` indica che la chiave non è stata accettata.

Se il login iniziale non è disponibile, usa la console: crea `/home/alice/.ssh` con proprietario alice e permessi 700, aggiungi la sola riga .pub ad authorized_keys, proprietario alice e permessi 600. Non sovrascrivere chiavi esistenti.

### 3. Gestire le chiavi

Consiglio iniziale: OpenSSH con passphrase e ssh-agent in WSL. Per caricarla nella sessione:

~~~bash
eval "$(ssh-agent -s)"
ssh-add ~/.ssh/nodoitc-alice
ssh-add -l
~~~

Bitwarden Desktop può custodire chiavi SSH e offrire un agent; verifica la compatibilità del client Windows/WSL prima di migrare. Un agent Windows non è automaticamente disponibile in WSL. Per automazioni usa una chiave separata, protetta e con permessi minimi. Conserva un backup cifrato di recupero.

### 4. Hardening del server

Prima verifica login con chiave in una seconda sessione e mantieni aperta la console. **Su un host Proxmox in cluster non disabilitare root alla cieca**: può servire alla gestione del cluster. Per un guest Debian, dopo aver verificato accesso amministrativo e recupero, dalla console root crea un file con un editor:

~~~bash
nano /etc/ssh/sshd_config.d/90-nodoitc-hardening.conf
~~~

Contenuto da valutare per il guest:

~~~text
PubkeyAuthentication yes
PasswordAuthentication no
KbdInteractiveAuthentication no
PermitRootLogin no
~~~

Verifica sintassi e configurazione effettiva prima di ricaricare:

~~~bash
sshd -t
sshd -T | grep -E '^(pubkeyauthentication|passwordauthentication|kbdinteractiveauthentication|permitrootlogin) '
~~~

Se i valori non sono quelli attesi, controlla Include e Match: l'ordine conta. Solo dopo esito corretto:

~~~bash
systemctl reload ssh
~~~

Apri una nuova sessione con la chiave. Se fallisce, ripristina il file dalla console ancora aperta e rivalida prima di ricaricare. Non cambiare porta o firewall nello stesso passaggio.

Fonti: [OpenSSH](https://www.openssh.org/manual.html), [Bitwarden SSH agent](https://bitwarden.com/help/ssh-agent/).

---

<a name="chapter-17"></a>

## 17 — Dockhand su una VM Docker

Dockhand è un'interfaccia per gestire Docker, non un gestore utenti Linux o Proxmox. È un'alternativa a [Komodo](#chapter-12): evita due controller che modificano gli stessi stack. Usa una VM Docker dedicata, non l'host Proxmox.

### 1. Preparazione

Sulla VM autorizzata verifica Docker e il gruppo del socket:

~~~bash
docker version
docker compose version
stat -c '%g' /var/run/docker.sock
~~~

Se non hai accesso, consulta l'amministratore. L'accesso al socket equivale sostanzialmente a root. Non usare chmod 666 e non esporre 2375.

### 2. Compose privato

In una nuova directory sulla VM salva questo file come compose.yml. Il bind loopback permette accesso tramite tunnel SSH; il socket concede a Dockhand controllo sul Docker locale.

~~~yaml
services:
  dockhand:
    image: ${DOCKHAND_IMAGE:?set a verified image digest}
    restart: unless-stopped
    group_add:
      - "${DOCKER_GID:?set socket group ID}"
    ports:
      - "127.0.0.1:3000:3000"
    volumes:
      - /var/run/docker.sock:/var/run/docker.sock
      - dockhand-data:/app/data
volumes:
  dockhand-data:
~~~

Sostituisci i segnaposto al prompt con immagine fnsys/dockhand fissata per digest verificato e il numero restituito da stat:

~~~bash
read -rp "Immagine Dockhand con digest: " DOCKHAND_IMAGE
read -rp "GID del socket Docker: " DOCKER_GID
export DOCKHAND_IMAGE DOCKER_GID
docker compose -f compose.yml config --quiet
~~~

Solo dopo revisione e autorizzazione:

~~~bash
docker compose -f compose.yml up -d
docker compose -f compose.yml ps
~~~

Esempio: nella colonna STATUS il servizio dovrebbe risultare `Up`. Se risulta `Exited`, controlla i log localmente con `docker compose -f compose.yml logs --tail 50` senza pubblicare eventuali segreti.

Conserva i valori non segreti per i riavvii, ad esempio in un file .env locale escluso da Git. Se il GID non basta, verifica permessi e versione dell'immagine nel manuale; non aumentare privilegi alla cieca.

### 3. Primo login

Dal PC, sostituisci alice e l'host con l'accesso SSH già verificato:

~~~bash
ssh -N -L 3000:127.0.0.1:3000 alice@192.0.2.10
~~~

Apri http://127.0.0.1:3000 sul PC. Al primo avvio l'autenticazione è disabilitata: vai subito in Settings → Authentication, abilitala e crea il primo admin. Non lasciare il servizio raggiungibile da altri utenti locali durante questa fase. In Profile abilita MFA se disponibile e salva i codici di recupero.

Per creare altri utenti usa Settings → Authentication → Users. Nell'edizione Free tutti gli utenti autenticati hanno accesso amministrativo; RBAC per ambiente richiede Enterprise. Non creare account che dovrebbero essere solo lettori nella Free.

### 4. Altri server

In Settings → Environments aggiungi un ambiente. Unix Socket è locale; Hawser Edge usa una connessione in uscita dal nodo remoto. Genera il token nell'interfaccia, conservalo nel vault e segui il manuale Hawser della stessa release con TLS verificato. Non pubblicare il socket Docker. Un proxy read-only non basta per distribuire stack.

Prima di gestire Zot o stack esistenti, censisci volumi e backup; non importare e ridistribuire alla cieca.

Fonte: [Manuale Dockhand](https://dockhand.pro/manual/).

---

<a name="chapter-18"></a>

## 18 — Docker per un nuovo utente

### 1. Scegli il livello di accesso

Su una VM Docker Debian con daemon rootful, il gruppo `docker` equivale sostanzialmente a root. Concedilo solo a un amministratore fidato. Non è necessario per usare Dockhand o Komodo via browser. Non aggiungerlo su Proxmox per comodità.

Gli esempi usano l'utente Linux esistente `alice`. Per crearlo vedi [Utenti Linux](#chapter-15). I comandi della prossima sezione sono per la console root della VM; non anteporre sudo se sei root.

### 2. Autorizzare Alice

~~~bash
getent group docker
stat -c '%U %G %a' /var/run/docker.sock
~~~

Esempio indicativo:

~~~text
docker:x:999:
root docker 660
~~~

Se il gruppo non esiste o il socket appartiene a un altro gruppo, fermati e verifica l'installazione. Se è corretto:

~~~bash
usermod -aG docker alice
id alice
~~~

Esempio: `groups=1001(alice),999(docker)`. Il numero varia. `-aG` aggiunge il gruppo senza rimuovere gli altri.

Alice deve uscire e rientrare. Nella nuova sessione di Alice:

~~~bash
id
docker ps
~~~

Un output con la sola intestazione `CONTAINER ID ...` significa che non ci sono container in esecuzione. `permission denied` indica accesso al socket non riuscito; controlla gruppi della sessione e proprietà del socket. Non usare chmod 666.

### 3. Personalizzare il client di Alice

Esegui come Alice, non come root. La configurazione è nella sua home (`~/.docker`), non modifica il daemon.

~~~bash
docker context ls
~~~

Esempio indicativo:

~~~text
NAME        DESCRIPTION                 DOCKER ENDPOINT
default *   Current DOCKER_HOST-based   unix:///var/run/docker.sock
~~~

Per un nome riconoscibile al daemon locale, solo se non esiste già quel context:

~~~bash
docker context create nodoitc-local --docker host=unix:///var/run/docker.sock
docker context use nodoitc-local
docker context show
~~~

Il risultato atteso dell'ultimo comando è `nodoitc-local`. Il context è per il client corrente; variabili come DOCKER_HOST o DOCKER_CONTEXT possono cambiare la destinazione. Verifica prima di ogni operazione.

Facoltativo: per scorciatoie nella shell Bash apri `nano ~/.bashrc` e aggiungi:

~~~text
alias dps='docker ps'
alias dimg='docker image ls'
~~~

Apri una nuova shell e prova `dps`. Questi alias non concedono permessi.

### 4. Registry privato

~~~bash
docker login registry.example.internal
~~~

Sostituisci il nome con quello reale. Inserisci le credenziali al prompt, non nella riga di comando. Configura un credential helper supportato: senza helper Docker può salvare credenziali codificate, non cifrate, in `~/.docker/config.json`. Non pubblicare quel file. Per uscire:

~~~bash
docker logout registry.example.internal
~~~

### 5. Revoca

Dalla console root:

~~~bash
gpasswd -d alice docker
~~~

Le sessioni esistenti possono mantenere il gruppo. Gestisci la chiusura delle sessioni e verifica dopo un nuovo login. La revoca non annulla modifiche già effettuate via Docker.

Fonti: [Docker post-install](https://docs.docker.com/engine/install/linux-postinstall/), [context](https://docs.docker.com/engine/manage-resources/contexts/), [login](https://docs.docker.com/reference/cli/docker/login/).

## Fonti e criteri di adattamento

- [Proxmox user management](https://github.com/proxmox/pve-docs/blob/master/pveum.adoc): ruoli, realm e ACL.
- [DevSec SSH hardening](https://github.com/dev-sec/ansible-ssh-hardening): confronto delle impostazioni; testare la role sul guest.
- [Hawser](https://github.com/Finsys/hawser): modalità Standard ed Edge; verificare release e TLS.
- [Komodo Compose](https://github.com/moghtech/komodo/blob/main/docsite/docs/deploy/compose.md): nome progetto per stack esistenti.
- [Zot](https://github.com/project-zot/zot): specifica OCI e documentazione del registry.

Sono riferimenti da verificare e adattare. Per riusare codice controllare licenza e versione del progetto originale.

---

<a name="chapter-19"></a>

## 19 — Agenti opzionali

Il ruolo `agent_host` prepara un account di sistema senza login e una directory privata: non installa né avvia un worker. L'inventario delle capacità è un esempio disabilitato, non uno stato di servizio verificato.

1. Leggi [AGENTS.md](../../AGENTS.md) e il [master prompt](../../agents/MASTER-PROMPT.md).
2. Esamina [operazioni AI](../../docs/ai-operations.md), [ruolo](../../roles/agent_host/tasks/main.yml) e [capacità di esempio](../../agents/capabilities.example.yml).
3. Sul controller Linux verifica localmente i test sotto. Per un nodo reale servono autorizzazione esplicita, inventario verificato e piano di recupero.
4. Prova prima in ambiente isolato. Registra capacità, limiti di rete e approvazioni effettivamente verificati; non inserire credenziali nell'inventario.

~~~bash
python3 -m unittest discover -s tests -v
ansible-playbook -i inventory/bootstrap.yml playbooks/agents.yml --syntax-check
~~~

Atteso: test superati e sintassi valida. Questo non prova che un agente sia installato o connesso.

<a name="chapter-20"></a>

## 20 — Verifica del rilascio

Prima di dichiarare produzione, consulta [readiness](../../docs/readiness.md). Verifica su un canary accesso e recupero, backup con restore isolato, regole di rete, segreti e monitoraggio. Registra prove e limiti per ciascun nodo. Le funzionalità opzionali richiedono una verifica propria.

Sul controller Linux isolato, se sono disponibili le dipendenze di lint:

~~~bash
bash scripts/verify.sh
~~~

Atteso: uscita zero. Se manca uno strumento o un test fallisce, registra il controllo come non verificato o fallito. La CI non sostituisce le prove sul nodo reale. Non effettuare deploy senza autorizzazione.
