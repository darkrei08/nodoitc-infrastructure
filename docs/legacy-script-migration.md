# Classificazione degli script preesistenti

| Funzione | Destinazione | Decisione iniziale |
| --- | --- | --- |
| Utenti, chiavi, sudo | bootstrap.yml | Chiavi pubbliche, utenti separati, non copia intera ~/.ssh |
| Hostname/timezone/pacchetti | base | Hostname opt-in; niente pacchetti superflui |
| Tailscale | tailscale + relays | Enrollment separato e policy versionata |
| Hardening SSH e firewall | runbook | Una macchina per volta; console e accesso alternativo |
| Docker Engine | docker | Repository ufficiale, senza purge |
| LazyDocker | workstation/host a richiesta | Accesso Docker è root-equivalente |
| Traefik | Compose esistente oppure ingress K3s | Un unico proprietario per 80/443 su ogni nodo |
| Dokploy | solo host dedicati Compose | Non sovrapporre orchestratori senza progetto |
| Sysctl / BBR | futuro role tuning | Misurazione e profilo per RAM/kernel, niente valori universali |
| cpufreq | specifico dell'hardware | Su molte VPS il governor non è controllabile dal guest |
| ZFS | provisioning dedicato, backup e test | Non migrare o formattare dischi automaticamente |
| DNS e registry Zot | futuro role registry | TLS valido, evitare IP GitHub hardcoded e insecure registries |
| Docker data-root | change plan separato | Fermare i workload, copiare e verificare; niente rm automatico |
| NFS/CIFS | storage per ruolo | Valutare I/O, failure mode; no NFS soft per DB, no password in Compose |
| Backup | restic + backup nativi DB | Offsite, retention e restore test; tar live non garantisce consistenza DB |
| SMTP/Postfix/Exim | profilo mail | Non rimuovere servizi senza accertare dipendenze |
| Pi/Herdr/repo e sessioni | futuro role agent_host | Host nativo e workspace per repo; commit/push, non NFS condiviso per .git |
| CLIProxyAPI | futuro workload | Istanze separate/HA solo con coordinamento credenziali, quota e stato verificato |
