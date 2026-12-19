# Gestione dei segreti

Non inserire chiavi SSH, token, password o file di stato nel repository. Usare
credenziali dedicate per ambiente e privilegi minimi; conservare le copie di
recupero in un gestore di segreti con accesso controllato.

## Ansible Vault

Creare un file cifrato locale con `ansible-vault create secrets.yml` e aprirlo
con `ansible-vault edit secrets.yml`. Usare `--ask-vault-pass` quando il
playbook include il file tramite `-e @secrets.yml`. Non mettere la password
Vault nella cronologia, nel repository o negli argomenti del comando. Per
l'automazione, fornire la password tramite un meccanismo protetto esterno e
limitare i permessi del file eventualmente usato con `--vault-password-file`.
Non usare il file di esempio come deposito di segreti reali.

Vault protegge i dati a riposo, non i valori decifrati durante l'esecuzione.
Applicare `no_log: true` alle attività che trattano segreti, evitare `debug`
e verificare log, artefatti, backup e output di Kestra. Usare un backend di
segreti separato per Kestra; non passare segreti come input dei workflow.

In caso di esposizione revocare e ruotare la credenziale presso il servizio,
verificare gli accessi e aggiornare i consumatori autorizzati. La sola rimozione
dal file o dalla cronologia Git non annulla la compromissione.

Riferimento: [Ansible Vault](https://docs.ansible.com/projects/ansible/latest/vault_guide/vault.html).
