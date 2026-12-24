# Note operative e rollback

Per la sequenza eseguibile, usa la [Wiki italiana](../wiki/it/README.md)
o [inglese](../wiki/en/README.md). Questo documento preserva le note
tecniche di accesso, baseline, relay e rollback senza duplicare i comandi
delle fasi.

## Prerequisiti e controller

Vedi [fase 0](../wiki/it/00-configuration.md). I comandi di applicazione
richiedono una destinazione, operazione, credenziale e finestra autorizzate,
backup recuperabile e console del provider funzionante. Non operare in
blocco. Con WSL conserva chiavi nel filesystem Linux privato, non su directory
Windows con permessi condivisi.

## Credenziali e inventario

Vedi [fase 1](../wiki/it/05-secrets.md). La chiave automation è root-equivalente.
Predisponi l'accesso iniziale con la procedura del provider. Confronta la
fingerprint SSH dalla console; se root via SSH non è previsto, fermati e
adatta la procedura alla policy del provider, senza riabilitarlo automaticamente.
Non committare inventari reali; usa `inventory/bootstrap.local.yml` e
`inventory/hosts.local.yml`.

## Bootstrap e configurazione canary

Vedi [fase 2](../wiki/it/01-runbook.md) e [riferimento nodi](nodes.md).
Il bootstrap non adotta account automation preesistenti non marcati o con
password sbloccata. Dopo un'interruzione parziale, ispeziona account, sudoers
e marker dalla console; non creare marker per aggirare il controllo.
Il check mode non simula completamente l'installazione di pacchetti e
non autorizza accessi remoti. Non eseguire un upgrade di distribuzione
come parte del bootstrap.

## Rete privata

Vedi [fase 2](../wiki/it/01-runbook.md). Assegna tag autorizzati nella console
Tailscale, integra solo i grant necessari dalla
[policy di esempio](../policies/peer-relay.example.hujson), non sostituire
quella esistente. Per peer relay verificare compatibilità client/versioni,
grant e porta UDP sulla documentazione ufficiale Tailscale prima di applicare.

Controlla `sudo tailscale debug prefs` sul nodo (output sensibile) e
`tailscale status` sui peer durante traffico di prova. Una connessione diretta
è preferibile e non dimostra l'uso del relay. Conserva l'accesso pubblico di
recupero finché il percorso privato non è verificato; la configurazione della
porta relay non apre automaticamente il firewall del provider.

## Segreti e servizi opzionali

[Vedi segreti](secrets.md), [backup](backup-recovery.md),
[scelta servizi](../wiki/it/03-services.md), [platform](platform.md) e
[GitOps](gitops.md). Vault cifra a riposo, non durante l'esecuzione:
limita log e accesso agli artefatti. Non passare segreti come argomenti o input
nei workflow. Revoca e ruota credenziali esposte presso il servizio.

## Verifica e rollback

Ripeti audit autorizzato e controlla il recap Ansible sul canary. Verifica
sudo, SSH pubblico e privato, servizi e accesso applicativo. Registra risultati
senza segreti. Se un controllo fallisce, ferma il rollout e usa la console
conservata. Non rimuovere chiavi o modificare SSH alla cieca.

Per disabilitare **solo il relay**, dalla sessione autorizzata sul solo nodo
interessato, dopo verifica del percorso di recupero:

```bash
sudo tailscale set --relay-server-port=""
tailscale status
```

Rimuovi dalla policy solo i grant introdotti e ripristina la regola firewall
precedente dopo aver verificato il percorso di recupero. Per base/bootstrap,
confronta con il backup prima di ripristinare file APT, hostname o sudoers:
valida sudoers con `visudo -cf` prima di sostituirlo. Non rimuovere l'accesso
automation finché un amministratore indipendente non ha verificato sudo.
Il rollback di dati o cluster richiede una procedura specifica, non una
reinstallazione; verifica il ripristino in isolamento come descritto in
[platform.md](platform.md). Nessun rollback automatico è garantito.
