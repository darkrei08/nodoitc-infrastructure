# Kestra: orchestrazione opzionale

I file `kestra/*.example.yml` sono modelli da importare manualmente. Non hanno
trigger e non sono distribuiti automaticamente. `operations.yml` è il playbook
di supporto, non un flow: eseguirlo sempre con `--tags` esplicito. Non eseguirlo
senza tag: contiene attività di aggiornamento e riavvio protette da conferma.

## Preparazione

Installare e verificare in un ambiente isolato il plugin Ansible e, solo per le
notifiche, il plugin Slack. Fissare versioni approvate di Kestra, plugin e immagine
del runner. Pubblicare nel namespace `nodoitc.infrastructure` i file della stessa
revisione: `inventory/`, `playbooks/`, `roles/base/`, `ansible.cfg` e
`kestra/operations.yml`. Verificare che il runner isolato abbia accesso SSH solo
ai nodi autorizzati, con chiave dedicata montata in sola lettura in
`/run/secrets/nodoitc_ssh_key` e host key verificate in
`/run/secrets/nodoitc_known_hosts`. Questi mount non sono creati dai flow:
configurarli sul runner effettivo, non soltanto sul server Kestra. Non inserire
chiavi nei file di namespace. Configurare il segreto `SLACK_WEBHOOK_URL` nel
backend Kestra solo se si desiderano notifiche. Limitare accesso ai log: audit
e output Ansible possono contenere dati operativi.

## Flussi

- `observe.example.yml`: audit, confronto della configurazione base in check mode,
  verifica integrità Restic e stato systemd. Il drift non è una verifica completa
  di tutti i ruoli; esaminare il riepilogo delle modifiche previste.
- `maintenance.example.yml`: richiede approvazione manuale, verifica Restic,
  aggiorna un nodo alla volta e controlla la salute dopo ciascun nodo. Prima di
  approvare verificare disponibilità dei backup e che la configurazione
  `unattended-upgrades` su ciascun nodo consenta **solo** le origini di sicurezza
  desiderate. Il flow non verifica automaticamente tale configurazione e non
  garantisce che ogni aggiornamento sia di sicurezza. Se un controllo fallisce,
  il flusso si arresta: valutare lo stato prima di riprovare. `notify` abilita
  notifiche Slack di successo o errore; è disattivato per impostazione predefinita.
- `reboot.example.yml`: richiede una nuova approvazione e riavvia soltanto
  `vps-01`, attendendo il ritorno e verificando systemd. Per altri nodi creare un
  flow revisionato con un target fisso diverso, uno alla volta. Non riavviare
  senza finestra di manutenzione e backup verificato.
- `recovery.example.yml`: raccoglie audit, integrità Restic e salute; non esegue
  ripristini o riparazioni. In caso di errore esaminare i risultati disponibili
  e intervenire manualmente solo dopo autorizzazione. `restic check` non prova
  un ripristino: effettuare prove di restore isolate e documentarle separatamente.

La pausa scade con errore; una risposta assente o negativa non autorizza la
mutazione. Limitare i permessi di ripresa dei flow agli operatori autorizzati.
I modelli non sono stati verificati su un'istanza Kestra o su server di produzione.

Riferimenti: [AnsibleCLI](https://kestra.io/plugins/plugin-ansible/v1.6.8/io.kestra.plugin.ansible.cli.ansiblecli),
[Pause e ripresa](https://kestra.io/docs/how-to-guides/pause-resume),
[Esempio Slack](https://kestra.io/blueprints/getting-started-automation).
