# Classification of legacy scripts

| Function | Destination | Initial decision |
|---|---|---|
| Users, keys, sudo | `bootstrap.yml` | Public keys and separate users; never copy an entire `~/.ssh` |
| Hostname, timezone, packages | `base` | Hostname opt-in; no unnecessary packages |
| Tailscale | `tailscale` + `relays` | Separate enrollment and versioned policy |
| SSH hardening and firewall | Runbook | One machine at a time with console and alternate access |
| Docker Engine | `docker` | Official repository without purging existing workloads |
| LazyDocker | On-demand workstation/host | Docker access is root-equivalent |
| Traefik | Existing Compose or K3s ingress | One owner for ports 80/443 per node |
| Dokploy | Dedicated Compose hosts only | Do not overlap orchestrators without a design |
| Sysctl / BBR | Future tuning role | Measure and select a RAM/kernel profile; no universal values |
| cpufreq | Hardware-specific | Many VPS guests cannot control the governor |
| ZFS | Dedicated provisioning, backup and tests | Never migrate or format disks automatically |
| DNS and Zot registry | Future registry role | Valid TLS; avoid hard-coded GitHub IPs and insecure registries |
| Docker data-root | Separate change plan | Stop workloads, copy and verify; no automatic removal |
| NFS/CIFS | Storage role | Evaluate I/O and failure mode; no soft NFS for databases and no passwords in Compose |
| Backup | Restic plus native database backups | Off-site copy, retention and restore test; a live tar does not guarantee database consistency |
| SMTP/Postfix/Exim | Mail profile | Do not remove services before checking dependencies |
| Pi/Herdr/repositories/sessions | Future `agent_host` role | Native host and per-repository workspace; commit/push rather than shared NFS `.git` |
| CLIProxyAPI | Future workload | Separate/HA instances only after credential, quota and state coordination is verified |
