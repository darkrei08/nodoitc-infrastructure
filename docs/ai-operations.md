# Operazioni AI opzionali

I file in `agents/` sono esempi, non worker attivi. `capabilities.example.yml`
è un inventario manuale: registrare solo capacità effettivamente verificate,
repository consentiti, accesso di rete e necessità di approvazione. Non contiene
credenziali. Nessun servizio viene abilitato automaticamente.

## Preparazione del nodo

Solo dopo autorizzazione esplicita, aggiungere il nodo al gruppo `agent_hosts`
in un inventario controllato. Verificare l'identità SSH e il piano prima di usare
`ansible-playbook -i inventory/hosts.yml playbooks/agents.yml --limit <host> --check -e agent_host_confirm_setup=true`.
Per applicare, ripetere senza `--check` e con
`-e agent_host_confirm_setup=true` soltanto dopo l'approvazione. Il ruolo crea
un account di sistema senza login e una directory privata; non installa software,
non configura sudo, non distribuisce chiavi e non avvia agenti.
Alla prima esecuzione il controllo può segnalare che l'account o il gruppo non
esiste ancora: la modalità check non li crea realmente.

`codex-review.service.example` è un modello systemd non installato. Richiede
Codex installato e verificato in `/usr/local/bin/codex`, un checkout dedicato in
`/srv/nodoitc-review` leggibile dall'account, autenticazione autorizzata e
configurazione di rete separata. Il modello non configura firewall né segreti.
Verificare versione e percorsi, limiti di risorse, configurazione Codex e server
MCP prima dell'uso. Il sandbox di Codex non sostituisce l'isolamento del sistema;
il servizio può richiedere accesso al provider. Non concedere accesso a sistemi
di produzione. Il servizio è oneshot e non ha un timer automatico.

## Kestra

`kestra/validate.example.yml` esegue un controllo sintattico manuale senza
collegarsi ai nodi. Importare in un namespace controllato con il plugin Ansible
e file di namespace corrispondenti alla revisione verificata. `audit.example.yml`
richiede invece accesso SSH autorizzato, known_hosts verificato e il segreto
dedicato indicato nel flusso. Il suo output può contenere informazioni operative:
limitare accesso, conservazione e registrazione. Non attivare trigger o audit
su produzione senza autorizzazione esplicita. Verificare le versioni dei plugin
e l'immagine del runner prima dell'importazione; fissare versioni approvate.

Non è stata verificata un'installazione reale di Kestra o Codex. Prima di abilitare
un worker, provare su un ambiente isolato e registrare esito e limiti nell'inventario.
In caso di incidente interrompere il servizio autorizzato, revocare le credenziali
interessate e conservare soltanto evidenze prive di segreti.

Riferimenti: [Codex non-interactive](https://developers.openai.com/codex/noninteractive/),
[Codex CLI](https://developers.openai.com/codex/cli/reference/),
[Kestra AnsibleCLI](https://kestra.io/plugins/plugin-ansible/ansible-cli/io.kestra.plugin.ansible.cli.ansiblecli).
