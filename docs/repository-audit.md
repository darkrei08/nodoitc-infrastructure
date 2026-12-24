# Audit repository — 2026-12-19

Baseline: `e8a9d37a40a9142c69773e92e5acc3af90591a42` (main e dev, al
momento della lettura). CI Validate infrastructure [run 50513393602](https://github.com/darkrei08/nodoitc-infrastructure/actions/runs/50513393602)
e [run 50513390837](https://github.com/darkrei08/nodoitc-infrastructure/actions/runs/50513390837)
risultavano success sullo stesso SHA. Sei issue aperte, nessuna PR aperta;
la Wiki nativa era disattivata, il repository privato e i due rami
risultavano non protetti. Non è stato svolto
alcun accesso ai VPS. Stato e dipendenze devono essere riletti a ogni missione.

## Interventi documentali e di governance

| Riscontro | Intervento |
|---|---|
| Mancava AGENTS.md; contratto solo nella wiki | Contratto root, master prompt copiabile, mappa percorsi, limiti ed evidenza |
| Guide bilingui e localizzate sovrapposte | Wiki IT/EN canonica, vecchi URL compatibili, riferimenti tecnici separati |
| Configurazione rete privata prima del suo presupposto | Controller locale → segreti → canary/rete → prova restore → piattaforma opzionale |
| Guide talvolta proponevano inventari tracciati | Copie locali ignorate, `--limit`, nessuna mutazione senza approvazione |
| `platform.local.yml` non ignorato | Ignore esplicito, valori non segreti soltanto |
| Wiki nativa non abilitata | Ponte Home verso il repo versionato, nessuna duplicazione o PAT |
| Rami senza protezione osservata | Proporre PR obbligatorie e check richiesti su dev/main dopo verifica dei nomi effettivi; nessuna modifica alle impostazioni in questa PR |
| Nessun gate di navigazione per documenti | Test link relativi, simmetria IT/EN e compatibilità per indice/contratto |

## Miglioramenti ancora da verificare

| Priorità / issue | Prova già esistente | Prossima prova/decisione |
|---|---|---|
| P0 [#1](https://github.com/darkrei08/nodoitc-infrastructure/issues/1) | CI esegue bootstrap due volte in container Debian 12/13; test guardie | Negative case e VM con systemd per baseline; recap di idempotenza, recupero account preesistenti; dipendenze/immagini CI riproducibili |
| P0 [#2](https://github.com/darkrei08/nodoitc-infrastructure/issues/2) | Ruoli e opt-in relay; policy esempio | Traffico peer relay reale in lab, grants, firewall e rollback SSH; separare UDP relay e proprietario 443/TCP |
| P0 [#3](https://github.com/darkrei08/nodoitc-infrastructure/issues/3) | Restic e snapshot SQLite con timer | Restore isolato, DB nativi/TrueNAS, indisponibilità mount/destinazione, RPO/RTO |
| P1 [#4](https://github.com/darkrei08/nodoitc-infrastructure/issues/4) | Compose/standalone K3s e Argo CD opt-in | Validazione reale IPv4 del bind (regex attuale controlla il formato, non gli ottetti), TLS/registry, immagini pin, installazione ed upgrade; scelta HA solo dopo misura WAN, quorum e failover |
| P1 [#5](https://github.com/darkrei08/nodoitc-infrastructure/issues/5) | Account agent_host, esempi Kestra | Verifica compatibilità ufficiale Herdr/Pi/CLIProxyAPI, storage e concorrenza quota/auth/usage, recovery sessione e runner senza root |
| P2 [#6](https://github.com/darkrei08/nodoitc-infrastructure/issues/6) | Criteri readiness e CI | Evidenze runtime dei gate, approvazione canary e replica, workflow release verificabile |

Il chart Argo CD è il percorso documentato; Flux rimane solamente un'opzione
da valutare, non un'installazione alternativa già implementata. Non aggiungere
un cluster WAN o un servizio di sync fra Wiki senza prima provare che
necessità e capacità lo giustifichino.

## Sequenza

L'ordine osservato era #1 → #2 e #3 → #4 e #5 → #6.
Rispettare il grafo live; non chiudere ticket con sola documentazione o
spostare il ramo stabile per nascondere prove mancanti. Il
[contratto agenti](../AGENTS.md) e il [master prompt](../agents/MASTER-PROMPT.md)
rendono ripetibile l'audit; la [Wiki](../wiki/README.md) descrive i passi
per operatore. Questo audit non certifica alcuna installazione.
