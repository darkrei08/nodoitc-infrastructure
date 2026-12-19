# Gestire i segreti

[Indice](README.md) · [Recupero](04-recovery.md)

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
