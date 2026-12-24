# Collegare la Wiki nativa di GitHub / Native Wiki bridge

La fonte operativa è [wiki/README.md](README.md) nel repository, pubblicata
insieme al codice mediante PR. Non duplicare procedure, comandi o credenziali
nel repository Wiki separato.

## Attivazione facoltativa / Optional activation

Al momento dell'audit (19 dicembre 2026), il repository privato aveva
`has_wiki: false`. Non rendere pubblico il progetto per abilitare la Wiki.
GitHub rende le Wiki private disponibili sui piani compatibili:
[documentazione ufficiale](https://docs.github.com/en/communities/documenting-your-project-with-wikis/editing-wiki-content).

Se il piano lo consente, il proprietario può abilitare **Wikis** nelle
impostazioni del repository e creare la pagina Home. Incollare soltanto
questo indice (i collegamenti puntano a `main`, la linea stabile, dopo
l'integrazione dei file):

```markdown
# NodoITC Infrastructure

- [Wiki operativa](https://github.com/darkrei08/nodoitc-infrastructure/blob/main/wiki/README.md)
- [Italiano — percorso progressivo](https://github.com/darkrei08/nodoitc-infrastructure/blob/main/wiki/it/README.md)
- [English — progressive guide](https://github.com/darkrei08/nodoitc-infrastructure/blob/main/wiki/en/README.md)
- [AGENTS.md](https://github.com/darkrei08/nodoitc-infrastructure/blob/main/AGENTS.md)
- [Master prompt](https://github.com/darkrei08/nodoitc-infrastructure/blob/main/agents/MASTER-PROMPT.md)
- [Stato del progetto](https://github.com/darkrei08/nodoitc-infrastructure/issues)
```

Verificare i collegamenti con un account autorizzato dopo la promozione a
`main`. Per lo sviluppo usare l'indice sul ramo `dev`. Il ponte non richiede
PAT, job di sincronizzazione o copie di documenti. Se la Wiki nativa non è
disponibile, il README e la directory `wiki/` svolgono la stessa funzione
di navigazione, mantenendo il repository privato.

**EN:** If supported by the repository plan, enable Wikis in repository
settings and create Home with the index above. Keep the checked-in wiki as
the only source; do not publish duplicate commands or private data. This
file provides the bridge, not evidence that the separate Wiki was enabled.
