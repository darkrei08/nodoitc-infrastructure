# nodoitc-infrastructure

Starter privato per tre VPS Debian 12/13; Debian è la base, Ansible configura
gli host, Tailscale costruisce la rete, Kestra può schedulare le esecuzioni,
Docker Compose e K3s gestiscono applicazioni differenti.

**Non applicare indiscriminatamente a VPS in produzione.** Indirizzi, tag,
gruppi e CIDR sono esempi da sostituire. Nessun segreto è incluso. Gli utenti
attesi risiedono in /home/<utente>. I playbook non migrano volumi, non cancellano
configurazioni esistenti, non applicano un firewall globale e non disabilitano
l'accesso root. Prima di ogni modifica: snapshot/backup verificato, console
di emergenza del provider e canary.

## 0. Scegliere il controller

Usare WSL Debian, una macchina amministrativa o una VM Debian separata (non
dipendere da un unico VPS gestito). Eseguire dal controller:

```bash
sudo apt update
sudo apt install -y ansible-core openssh-client git unzip
cd nodoitc-infrastructure
mkdir -p ~/.ssh
chmod 700 ~/.ssh
ssh-keygen -t ed25519 -a 64 -f ~/.ssh/nodoitc-admin -C "nodoitc-admin"
ssh-keygen -t ed25519 -a 64 -f ~/.ssh/nodoitc-automation -C "nodoitc-automation"
eval "$(ssh-agent -s)"
ssh-add ~/.ssh/nodoitc-admin ~/.ssh/nodoitc-automation
cp ~/.ssh/nodoitc-admin.pub keys/admin.pub
cp ~/.ssh/nodoitc-automation.pub keys/automation.pub
```

Chiavi con passphrase; ogni dispositivo umano può avere una chiave diversa.
Per automazione non interattiva usare un secret manager/runner dedicato.
La chiave privata automation è equivalente a root su tutti i target autorizzati:
non usarla nei processi Pi, Herdr o container generici. Non inoltrare l'agent a
host non fidati.

## 1. Accesso iniziale e inventario pubblico

Aprire la console del provider e verificare la fingerprint dell'host:

```bash
ssh-keygen -lf /etc/ssh/ssh_host_ed25519_key.pub
```

Dal controller stabilire l'accesso con la credenziale temporanea fornita dal
provider. Confrontare la fingerprint. Per esempio, con accesso root già
autorizzato e IP reale, installare la sola chiave pubblica necessaria:
```bash
ssh-copy-id -i ~/.ssh/nodoitc-admin.pub root@IP_REALE_VPS
ssh -i ~/.ssh/nodoitc-admin root@IP_REALE_VPS
```

Se il provider vieta root via SSH o usa altro utente, adattare bootstrap
prima di eseguirlo. Non abilitare root di nuovo senza necessità.
Modificare inventory/bootstrap.yml con gli IP reali.

```bash
ansible-playbook -i inventory/bootstrap.yml playbooks/bootstrap.yml \
  --private-key ~/.ssh/nodoitc-admin --limit vps-01
ssh -i ~/.ssh/nodoitc-admin holo@IP_REALE_VPS
ssh -i ~/.ssh/nodoitc-automation ansible@IP_REALE_VPS 'sudo -n id'
```

Per l'utente umano holo, assegnare (da console root o sessione root conservata)
una password locale robusta per sudo, non per l'accesso SSH:
```bash
passwd holo
```
Verificare `sudo -v` come holo. Se l'utente esiste già con una home diversa da
/home/holo, adattare il playbook. Ripetere bootstrap per vps-02 e vps-03 dopo
verifica di vps-01.

## 2. Audit e configurazione minima

```bash
ansible-playbook -i inventory/bootstrap.yml playbooks/audit.yml -u ansible \
  --private-key ~/.ssh/nodoitc-automation --limit vps-01
ansible-playbook -i inventory/bootstrap.yml playbooks/base.yml -u ansible \
  --private-key ~/.ssh/nodoitc-automation --limit vps-01 --check --diff
ansible-playbook -i inventory/bootstrap.yml playbooks/base.yml -u ansible \
  --private-key ~/.ssh/nodoitc-automation --limit vps-01
```

I pacchetti sono un minimo utile, non una lista di tutto il software possibile.
Non c'è upgrade completo o riavvio automatico. Il file APT locale mette in
funzione la politica di aggiornamento automatico; verificare gli Allowed-Origins
effettivi di unattended-upgrades. Il nome host viene modificato solo se
manage_hostname=true (evitare rinomina di server mail o servizi esistenti).
Controllare configurazioni preesistenti di rete, DNS e firewall prima di aggiungere
regole. La modalità check non simula perfettamente repository appena creati.

## 3. Tailscale nativo sull'host (non dentro Kubernetes)

```bash
ansible-playbook -i inventory/bootstrap.yml playbooks/tailscale-install.yml -u ansible \
  --private-key ~/.ssh/nodoitc-automation --limit vps-01
```

Collegarsi a ogni server e registrarlo:
```bash
sudo tailscale up --hostname=vps-01
tailscale ip -4
tailscale status
tailscale netcheck
```

Oppure, dopo aver definito i tag nel pannello Tailscale, generare una auth key
one-off, tagged, persistente (non ephemeral) per nodo; pre-approved se previsto.
Inserirla senza cronologia shell (rimane brevemente negli argomenti del processo):
```bash
read -rsp 'Tailscale one-off auth key: ' TS_AUTH_KEY; echo
sudo tailscale up --hostname=vps-01 --auth-key="$TS_AUTH_KEY"
unset TS_AUTH_KEY
```

Usare tag:infra e tag:relay sui VPS, assegnando tag da policy o auth key.
Non copiare /var/lib/tailscale da un altro server o da un template usato: ogni
nodo ha identità distinta. Se è già registrato, non rifare up senza capire le
impostazioni correnti. Il file policies/peer-relay.example.hujson è un esempio
da fondere con la policy esistente; non sostituire l'intero tailnet alla cieca.

Installare e autenticare Tailscale anche sul controller; in
inventory/hosts.yml sostituire MagicDNS di esempio con nomi/IP effettivi.
Su ciascun nodo eseguire il test anche via nuovo indirizzo:
```bash
ansible vps -m ping -u ansible --private-key ~/.ssh/nodoitc-automation
ansible vps -b -m command -a 'id' -u ansible --private-key ~/.ssh/nodoitc-automation
```

## 4. Peer relay + firewall

Nella console del provider consentire UDP 41641 (se effettivamente usata dal
daemon) per i collegamenti diretti e UDP 40000 per peer relay sui nodi scelti.
Se possibile restringere secondo topologia reale; non esporre TCP 22 al mondo
quando la connessione privata è verificata. Permettere traffico Tailscale in
uscita, incluse connessioni di coordinamento/DERP HTTPS e UDP.
La policy Tailscale governa i permessi sulla rete privata; per il relay servono
reachability UDP underlay e grant applicativo. Una grant per relay non
concede anche accesso ai servizi di destinazione.

Applicare a un nodo per volta (Tailscale >= 1.86 sui peer):
```bash
ansible-playbook playbooks/relays.yml -u ansible \
  --private-key ~/.ssh/nodoitc-automation --limit vps-01
# oppure direttamente sul server:
sudo tailscale set --relay-server-port=40000
sudo ss -lunp
tailscale status
tailscale ping PEER_REALE
```

I peer relay sono fallback; non aspettarsi "peer-relay" quando la connessione
è già direct. Non sono DERP personalizzati, exit node, proxy HTTP o load balancer.
Traefik può restare su 80/443 TCP, anche su 443 UDP per HTTP/3: porta relay
40000 UDP distinta.

## 5. Hardening SSH: operazione separata e manuale

Prima di qualsiasi modifica, tenere aperta una sessione funzionante, confermare
console provider, verificare sia holo sia ansible con una nuova sessione
via Tailscale e provare sudo. Solo allora creare sul server un drop-in:

```bash
sudo install -d -m 755 /etc/ssh/sshd_config.d
sudoedit /etc/ssh/sshd_config.d/00-nodoitc-access.conf
```

Contenuto (controllare che Include e regole Match non cambino il risultato):
```text
PubkeyAuthentication yes
PasswordAuthentication no
KbdInteractiveAuthentication no
PermitRootLogin no
```

```bash
sudo sshd -t
sudo sshd -T | grep -E 'pubkeyauthentication|passwordauthentication|kbdinteractiveauthentication|permitrootlogin'
sudo systemctl reload ssh
```
Aprire una nuova sessione e verificare di nuovo **prima di chiudere quella
precedente**. Controllare anche eventuali Match con sshd -T -C.
In caso di errore, dalla precedente sessione/console rimuovere soltanto
questo nuovo drop-in, validare e ricaricare. Dopo l'accesso Tailscale,
chiudere o limitare la porta pubblica 22 nel firewall del provider.
Non applicare una nuova policy UFW/nftables generica su host con Docker o K3s:
l'ordine delle catene e il traffico inoltrato vanno verificati.

## 6. Docker Compose (facoltativo)

Se serve per servizi esistenti, assegnare il nodo a docker_hosts.
```bash
ansible-playbook playbooks/docker.yml -u ansible \
  --private-key ~/.ssh/nodoitc-automation --limit vps-01 \
  -e confirm_docker_install=true
```

Questo role non purga pacchetti o dati e non cambia daemon.json; rifiuta alcune
installazioni runtime incompatibili invece di sostituirle. Revisionare prima
repository/sorgenti preesistenti. Non aggiunge utenti al gruppo docker.
Per una rete proxy, solo se necessaria:
```bash
sudo docker network inspect proxy >/dev/null 2>&1 || sudo docker network create proxy
sudo docker info --format '{{.DockerRootDir}}'
sudo docker compose version
```

Non esporre 2375, non usare registri insecure/TLS disabilitato. Docker può
pubblicare porte aggirando UFW: non usare UFW da solo per presumere isolamento.
Gestire Docker da un utente esplicitamente autorizzato (gruppo docker = accesso
equivalente a root). La migrazione di data-root va eseguita separatamente con
backup, downtime, verifica ed eventuale rollback.

## 7. Kubernetes leggero: K3s standalone per sito (facoltativo)

Decisione di esempio: se i VPS sono distribuiti su WAN/provider diversi,
usare inizialmente cluster indipendenti, non etcd distribuito fra sedi.
K3s raccomanda di collocare i server embedded-etcd nella medesima sede.
Un singolo cluster multi-sito con un server e agenti remoti resta un lab
senza HA del control plane. In produzione, HA in una sede con 3 server
privati a bassa latenza; GitOps multi-cluster per replica delle configurazioni.
Una installazione standalone non rende HA il database né i dati.

K3s usa containerd integrato: Docker non è un prerequisito. Il role disattiva
Traefik e ServiceLB per evitare conflitti con ingress host già attivi.
Controllare CIDR rispetto a LAN/VPN/altre reti e risorse/disk I/O prima di installare.
Non esporre porte Kubernetes (6443, 2379/2380, 8472, 10250, NodePort) su Internet;
per cluster standalone autorizzare 6443 solo al controller via tailnet.
K3s non effettua routing delle porte pubbliche attraverso Traefik automaticamente.

Scegliere una versione precisa verificata dalle release ufficiali K3s;
non usare un valore generico o una stringa placeholder:
```bash
curl -fsSL https://api.github.com/repos/k3s-io/k3s/releases/latest | jq -r .tag_name
read -rp 'Versione K3s verificata (vX.Y.Z+k3sN): ' K3S_VERSION
ansible-playbook playbooks/k3s-single.yml -u ansible \
  --private-key ~/.ssh/nodoitc-automation --limit vps-02 \
  -e confirm_k3s_install=true -e "k3s_version=$K3S_VERSION"
```

Il ruolo scarica lo script ufficiale di installazione, fissa la versione del
binario e non adotta/aggiorna installazioni preesistenti. Prima di usarlo su un
host reale, revisionare lo script ufficiale; in un ambiente regolamentato
fissarne anche il digest e verificare la provenienza. Se l'installazione fallisce
dopo aver creato la config, analizzare il file e i log prima di ritentare.
Verificare restart a freddo con Tailscale online prima di dichiarare operativo il sito.

Da una sessione sul nodo:
```bash
sudo k3s kubectl get nodes -o wide
sudo k3s kubectl get pods -A
sudo k3s kubectl get svc -A
```
Dal controller (kubeconfig amministrativo = segreto; non sovrascrivere quello
abituale; indirizzi e host da sostituire):
```bash
install -d -m 700 ~/.kube
(umask 077; ssh -i ~/.ssh/nodoitc-automation ansible@IP_TAILSCALE_VPS02 \
  'sudo -n cat /etc/rancher/k3s/k3s.yaml' > ~/.kube/nodoitc-vps02.yaml)
sed -i 's|https://127.0.0.1:6443|https://IP_TAILSCALE_VPS02:6443|' ~/.kube/nodoitc-vps02.yaml
kubectl --kubeconfig ~/.kube/nodoitc-vps02.yaml get nodes
kubectl --kubeconfig ~/.kube/nodoitc-vps02.yaml apply -f kubernetes/smoke.yaml
kubectl --kubeconfig ~/.kube/nodoitc-vps02.yaml -n infra-smoke rollout status deployment/smoke
kubectl --kubeconfig ~/.kube/nodoitc-vps02.yaml -n infra-smoke port-forward svc/smoke 8080:80
# in a second terminal: curl http://127.0.0.1:8080
# cleanup: kubectl --kubeconfig ~/.kube/nodoitc-vps02.yaml delete namespace infra-smoke
```
Serve kubectl sul controller. La configurazione amministrativa copiata va
rinnovata/ruotata quando necessario e protetta. Acquisire credenziali più
limitate per CI/GitOps. L'immagine nginx:alpine serve solo al test temporaneo.

## 8. Git e Kestra

```bash
git init -b main
git add .
git diff --cached --stat
git commit -m "Initial Debian infrastructure baseline"
# creare prima un repository PRIVATO, poi usare la propria URL:
git remote add origin git@github.com:darkrei08/nodoitc-infrastructure.git
git push -u origin main
```

Git contiene inventari, manifest, policy, playbook e configurazioni prive di
segreti. Non contiene /var/lib/tailscale, chiavi private, password, kubeconfig,
docker volumes o dump. Per dati sensibili variabili: Ansible Vault oppure
SOPS+age, password/master key fuori da Git. Tenere privato anche l'inventario.

Kestra è uno scheduler/orchestratore, non il motore di configurazione. Prima
eseguire localmente i playbook. Poi configurare un runner con accesso tailnet,
known_hosts verificato, una chiave automation nel secret store e un checkout
privato/commit fissato. Usare il plugin AnsibleCLI oppure AnsibleRunner.
Una job deve eseguire audit/check o apply su un nodo per volta e interrompersi
al primo errore; niente applicazioni concorrenti sullo stesso host o riavvii
massivi. Non automatizzare la modifica di identità SSH, storage e rete in modo
non presidiato.

## 9. Verifica e prossimo passo

Prima di aggiungere VPS02/VPS03 verificare VPS01:
- due identità SSH funzionanti, sudo di ansible non interattivo;
- accesso tailnet e relay abilitabile, rete diretta preferita;
- porte pubbliche coerenti con il firewall e servizi desiderati;
- nessuna perdita applicativa, backup e ripristino provati;
- seconda esecuzione dei ruoli dichiarativi: nessuna modifica inattesa.
- K3s (se opt-in): node Ready, DNS/pod/restart e prova applicativa.

I playbook sono uno starter da verificare su un VPS sandbox. Non sono stati
eseguiti contro l'infrastruttura reale. Il ruolo relay riapplica la stessa
impostazione e segnala changed a ogni run; K3s non effettua aggiornamenti né
riconcilia la config di cluster già installati. Il firewall è intenzionalmente
fuori dall'automazione iniziale.

Fonti ufficiali:
- https://tailscale.com/docs/features/peer-relay
- https://tailscale.com/docs/features/access-control/auth-keys
- https://dl.tailscale.com/stable/
- https://docs.k3s.io/networking/distributed-multicloud
- https://docs.k3s.io/installation/requirements
- https://docs.k3s.io/installation/configuration
- https://docs.k3s.io/cluster-access
- https://docs.docker.com/engine/install/debian/
- https://kestra.io/plugins/plugin-ansible

### Kestra: primo flow di audit

Il file kestra/audit.example.yml è un esempio per il plugin AnsibleCLI.
Prima dell'importazione installare/versionare il plugin compatibile con la
propria installazione Kestra. Verificare che il task runner possa risolvere
MagicDNS e raggiungere gli IP tailscale; un container su un host Tailscale
non eredita automaticamente in ogni configurazione reachability e DNS.
Sincronizzare Namespace Files dal commit approvato (inventory/**,
playbooks/audit.yml e un file known_hosts contenente fingerprint verificate dei
nomi o IP effettivi). Configurare il secret backend: l'esempio usa una chiave
SSH dedicata non interattiva codificata base64, denominata
ANSIBLE_SSH_PRIVATE_KEY_B64. Base64 non è cifratura. Non riutilizzare la chiave
personale, né incollarla nel flow o nelle variabili Git. Configurare il runner
isolato e senza tracing shell; non esportare il file della chiave negli artifact.
Se non si dispone di un backend segreti adeguato, restare su Ansible dal
controller. Il flow dimostrativo fa solo audit di vps-01, senza trigger
automatico. Testarlo manualmente prima di configurare uno schedule.
