# Fase 1 — Identità e segreti

[Indice](README.md) · [Indietro: controller](00-configuration.md) · [English](../en/05-secrets.md) · [Avanti: canary](01-runbook.md)

**Dove:** controller; nessuna modifica remota.
**Prerequisiti:** checkout e inventari locali della fase 0.

## Identità SSH distinte

Genera entrambe le chiavi solo se non esistono; non sovrascrivere. Usa passphrase robuste. La chiave automation equivale a root tramite sudo: custodiscila su un runner dedicato, senza agent forwarding. Se le chiavi esistono già, verifica che siano quelle autorizzate e distinte. Copia soltanto i file .pub.

```bash
umask 077
mkdir -p ~/.ssh
# Only generate a missing key after inspecting its intended path:
test -e ~/.ssh/nodoitc-admin || test -e ~/.ssh/nodoitc-admin.pub || ssh-keygen -t ed25519 -a 64 -f ~/.ssh/nodoitc-admin
test -e ~/.ssh/nodoitc-automation || test -e ~/.ssh/nodoitc-automation.pub || ssh-keygen -t ed25519 -a 64 -f ~/.ssh/nodoitc-automation
eval "$(ssh-agent -s)"
ssh-add ~/.ssh/nodoitc-admin ~/.ssh/nodoitc-automation
cp -n ~/.ssh/nodoitc-admin.pub keys/admin.pub
cp -n ~/.ssh/nodoitc-automation.pub keys/automation.pub
git check-ignore keys/admin.pub keys/automation.pub
cmp ~/.ssh/nodoitc-admin.pub keys/admin.pub
cmp ~/.ssh/nodoitc-automation.pub keys/automation.pub
```

## Vault locale

Vault cifra il file a riposo. Non rende automaticamente disponibili i segreti ai servizi. Conserva la password Vault nel password manager, separata dal file. Non usare segreti reali in esempi, inventari o argomenti della shell.

```bash
umask 077
ansible-vault create ~/nodoitc-secrets.yml
ansible-vault edit ~/nodoitc-secrets.yml
```

Per un playbook che dichiara di consumare queste variabili, aggiungi `-e @~/nodoitc-secrets.yml --ask-vault-pass`. I playbook attuali non configurano automaticamente servizi da quel file. Usa `no_log: true` nei task sensibili; evita `--diff` per dati riservati.

## Chiavi e recupero

Le chiavi SSH private restano sul controller. La chiave automation ha privilegi root tramite sudo: limita accesso e mantieni una copia di recupero protetta. Password Restic e certificati TLS vanno predisposti sul nodo con permessi restrittivi, tramite un canale autorizzato.

## Rotazione

1. Revoca la credenziale esposta presso il servizio.
2. Genera una nuova credenziale e aggiorna i consumatori autorizzati.
3. Verifica l'accesso e registra l'esito senza valori segreti.
4. Rimuovi le copie obsolete secondo la policy. La sola cancellazione da Git non revoca un segreto.

**Gate:** verifica che le copie pubbliche coincidano con le identità approvate (senza sovrascrivere automaticamente); prepara fingerprint dalla console, accesso di emergenza e backup iniziale recuperabile. Non inserire IP, chiavi o password in Git. Se non hai console/backup/autorizzazione, fermati. [Prosegui al canary](01-runbook.md).
