# Fase 7 — Accettazione e replica

[Indice](README.md) · [Indietro: AI distribuita](07-distributed-ai.md) · [English](../en/08-release.md)

**Dove:** repository, laboratorio e, solo se autorizzato, canary.
Non confondere il completamento della documentazione con la produzione.

## Gate dipendenti

```mermaid
flowchart LR
  A["#1 Debian"] --> B["#2 Rete"]
  A --> C["#3 Restore"]
  B --> D["#4 Piattaforma"]
  C --> D
  B --> E["#5 AI"]
  C --> E
  D --> F["#6 Accettazione"]
  E --> F
```

Rivalida la [mappa issue live](https://github.com/darkrei08/nodoitc-infrastructure/issues);
non dedurre stato o dipendenze dalla sola presenza di file.

## Checklist

- [ ] SHA e branch candidati; CI completa sullo stesso SHA; review e ticket pertinenti.
- [ ] Bootstrap due volte su Debian 12/13; baseline/systemd e casi negativi in lab.
- [ ] Console, backup iniziale, SSH pubblico/privato, policy e percorso di rollback verificati.
- [ ] Restore isolati, consistenza DB, RPO/RTO, dati applicativi e replica off-site provati.
- [ ] Componenti scelti: versioni, TLS/porte, GitOps, perdita nodo e limiti registrati.
- [ ] AI/Kestra: isolamento, autenticazione, quota e ripresa misurati se pertinenti.
- [ ] Modifiche al canary e replica nodo per nodo approvate separatamente; piano di arresto.
- [ ] Documentazione IT/EN allineata al codice e prove, niente credenziali o inventari reali.

Registra esattamente host logico, revisione, autorizzazione, operazioni,
esito (PASS/FAIL/BLOCKED/NOT RUN), riferimento di prova e rollback.
Se un gate non è pertinente, motivarlo; non mascherare un gate mancante.

**Gate finale:** [#6](https://github.com/darkrei08/nodoitc-infrastructure/issues/6)
solo con criteri di [readiness](../../docs/readiness.md) provati e approvazione
di rilascio. Nessun server deve essere dichiarato funzionante senza verifica
autorizzata. Torna all'[indice](README.md) per il prossimo intervento.
