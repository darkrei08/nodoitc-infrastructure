# Procedura operativa

Questa guida è un modello da verificare su un ambiente isolato. Nessun comando
è stato eseguito sui VPS. Sostituire gli indirizzi di esempio e ottenere
l'autorizzazione per destinazione, operazione e credenziale prima di ogni
accesso remoto. Non applicare in blocco a produzione.

## Prerequisiti e controller

Preparare console del provider funzionante, backup ripristinabile, finestra
di manutenzione e un solo nodo canary. Verificare che SSH sia raggiungibile
dalla rete amministrativa e che la fingerprint sia confermata dalla console.
Non disabilitare root o chiudere la sessione di recupero durante il bootstrap.

Su Windows, da PowerShell amministrativo, se WSL non è già presente:

```powershell
wsl --install -d Debian
wsl --list --verbose
```

Riavviare se richiesto. In Debian/WSL oppure su un controller Debian 12/13:

```bash
cat /etc/os-release
sudo apt update
sudo apt install -y ansible-core openssh-client git python3 age
cd /percorso/locale/nodoitc-infrastructure
ansible --version
```

Se la distribuzione WSL non è Debian 12/13, predisporre un controller Debian
supportato prima di procedere. Conservare le chiavi nel filesystem Linux
privato del controller, non nel repository né in una directory Windows
con permessi condivisi.

## Credenziali e inventario

```bash
umask 077
mkdir -p ~/.ssh
ssh-keygen -t ed25519 -a 64 -f ~/.ssh/nodoitc-admin -C nodoitc-admin
ssh-keygen -t ed25519 -a 64 -f ~/.ssh/nodoitc-automation -C nodoitc-automation
eval "$(ssh-agent -s)"
ssh-add ~/.ssh/nodoitc-admin ~/.ssh/nodoitc-automation
cp ~/.ssh/nodoitc-admin.pub keys/admin.pub
cp ~/.ssh/nodoitc-automation.pub keys/automation.pub
```

Non sovrascrivere chiavi esistenti: usare nomi nuovi se i file esistono.
Solo le chiavi pubbliche servono al playbook; non aggiungerle automaticamente
a Git. La chiave automation abilita sudo senza password ed è equivalente a
root. Proteggerla su un runner dedicato; non inoltrare l'agent SSH. Impostare
gli IP reali in `inventory/bootstrap.yml`, i gruppi in
`inventory/hosts.yml` e verificare `inventory/group_vars/all.yml`.
Lasciare disattivata la gestione hostname se non necessaria.

Dalla console del provider verificare la fingerprint:

```bash
ssh-keygen -lf /etc/ssh/ssh_host_ed25519_key.pub
```

Predisporre l'accesso root iniziale con la procedura del provider. Confrontare
la fingerprint al primo collegamento SSH; non disabilitare il controllo
known_hosts. Se root via SSH non è consentito, fermarsi e adattare la
procedura alla policy del provider, senza riabilitarlo automaticamente.

## Bootstrap e configurazione canary

I comandi seguenti accedono alla rete e modificano il nodo: eseguirli solo
dopo autorizzazione. `vps-01` deve essere il solo canary verificato.

```bash
ansible-inventory -i inventory/bootstrap.yml --graph
ansible-playbook -i inventory/bootstrap.yml playbooks/bootstrap.yml --syntax-check
ansible-playbook -i inventory/bootstrap.yml playbooks/bootstrap.yml \
  --limit vps-01 --private-key ~/.ssh/nodoitc-admin \
  -e confirm_automation_root=true
```

Mantenere aperta la console root. Da console assegnare una password locale
robusta a holo con `passwd holo` se necessaria per sudo. Verificare da
sessioni separate, sostituendo IP_REALE:

```bash
ssh -i ~/.ssh/nodoitc-admin holo@IP_REALE
# Nella sessione holo:
sudo -v
exit
ssh -i ~/.ssh/nodoitc-automation ansible@IP_REALE 'sudo -n id'
```

Continuare soltanto se sudo restituisce uid 0 e l'accesso umano funziona.
Il bootstrap non adotta account automation preesistenti non marcati o con
password sbloccata. Dopo un'interruzione parziale, ispezionare account,
sudoers e marker dalla console; non creare marker per aggirare il controllo.
Per audit e configurazione iniziale usare l'inventario pubblico:

```bash
ansible-playbook -i inventory/bootstrap.yml playbooks/audit.yml -u ansible \
  --private-key ~/.ssh/nodoitc-automation --limit vps-01
ansible-playbook -i inventory/bootstrap.yml playbooks/base.yml -u ansible \
  --private-key ~/.ssh/nodoitc-automation --limit vps-01 --check --diff
ansible-playbook -i inventory/bootstrap.yml playbooks/base.yml -u ansible \
  --private-key ~/.ssh/nodoitc-automation --limit vps-01
ansible-playbook -i inventory/bootstrap.yml playbooks/tailscale-install.yml -u ansible \
  --private-key ~/.ssh/nodoitc-automation --limit vps-01
```

Il check non simula completamente l'installazione di pacchetti. Verificare
l'esito e le modifiche prima di procedere al nodo successivo. Non eseguire
un upgrade di distribuzione come parte del bootstrap.

## Rete privata

Dalla sessione autorizzata del canary eseguire `sudo tailscale up` e completare
l'autenticazione interattiva con l'identità approvata. Non incollare auth key
nei comandi o nei log. Controllare:

```bash
tailscale status
tailscale ip -4
```

Assegnare tag autorizzati nella console Tailscale. Unire soltanto le regole
necessarie da `policies/peer-relay.example.hujson` alla policy esistente;
non sostituirla. Verificare accesso SSH sulla rete privata prima di cambiare
inventario o regole del firewall. Aggiornare `inventory/hosts.yml` con i nomi
reali e limitare il gruppo `relays` agli host previsti. Per i peer relay
servono client compatibili (almeno 1.86), grant appropriati e porta UDP
raggiungibile dai peer. Dopo approvazione del firewall e della policy:

```bash
ansible-playbook playbooks/relays.yml -u ansible \
  --private-key ~/.ssh/nodoitc-automation --limit vps-01 \
  -e confirm_relay_config=true
```

Controllare `sudo tailscale debug prefs` sul nodo (output sensibile) e
`tailscale status` sui peer durante traffico di prova. Una connessione diretta
è preferibile e non dimostra l'uso del relay. Conservare l'accesso pubblico
di recupero finché il percorso privato non è verificato.

## Segreti e servizi opzionali

Non committare chiavi private, token, kubeconfig o password. Per valori
Ansible cifrati usare un file esterno al repository:

```bash
ansible-vault create ~/nodoitc-secrets.yml
ansible-vault edit ~/nodoitc-secrets.yml
# Solo per un playbook che necessita di queste variabili:
ansible-playbook playbooks/audit.yml -u ansible \
  --private-key ~/.ssh/nodoitc-automation --limit vps-01 \
  -e @~/nodoitc-secrets.yml --ask-vault-pass
```

Vault cifra a riposo, non durante l'esecuzione. Usare un secret manager
separato per runner e Kestra; limitare log e accesso agli artefatti. Non
passare segreti come argomenti o input dei workflow. In caso di esposizione
revocare e ruotare presso il servizio, non limitarsi a cancellare il file.

Docker, K3s, Compose e backup sono opt-in separati: leggere
[platform.md](platform.md) prima di applicarli. Per esempio, dopo verifica
dei pacchetti e autorizzazione specifica sul gruppo docker_hosts:

```bash
ansible-playbook playbooks/docker.yml -u ansible \
  --private-key ~/.ssh/nodoitc-automation --limit vps-01 \
  -e confirm_docker_install=true
```

Per K3s servono `confirm_k3s_install=true`, una versione esatta approvata
in `k3s_version` e CIDR/DNS verificati per ciascun host. Compose richiede
`platform_compose_confirm=true`, immagini con digest, IP di bind e
certificati/file di autenticazione già predisposti. Non attivare servizi
senza piano di backup e ripristino verificato.

## Verifica e rollback

Ripetere audit e controllare il recap Ansible sul canary. Verificare sudo,
SSH pubblico e privato, servizi e accesso applicativo. Registrare risultati
senza segreti. Se un controllo fallisce, fermare il rollout e usare la console
conservata. Non rimuovere chiavi o modificare SSH alla cieca.

Per disabilitare il relay, dalla sessione autorizzata sul solo nodo interessato:

```bash
sudo tailscale set --relay-server-port=""
tailscale status
```

Rimuovere dalla policy solo i grant introdotti e ripristinare la regola
firewall precedente dopo aver verificato il percorso di recupero.
Per base/bootstrap, confrontare con il backup prima di ripristinare file APT,
hostname o sudoers: validare sudoers con `visudo -cf` prima di sostituirlo.
Non rimuovere l'accesso automation finché un amministratore indipendente non
ha verificato sudo. Il rollback di dati o cluster richiede una procedura
specifica, non una reinstallazione; verificare il ripristino in isolamento
come descritto in [platform.md](platform.md). Nessun rollback automatico è
garantito dai playbook.
