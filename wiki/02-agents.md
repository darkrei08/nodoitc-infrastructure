# Contratto agenti / Agent contract

## Scopo / Purpose

**IT:** Guida per agenti LLM che consultano o propongono modifiche a NodoITC. Non conferisce autorizzazione operativa. Le istruzioni dell'utente e le policy applicabili hanno precedenza.
**EN:** Guidance for LLM agents reading or proposing changes to NodoITC. It grants no operational authority. User instructions and applicable policies take precedence.

## Sequenza / Sequence

1. **IT:** Leggi [indice](README.md), [runbook](01-runbook.md), inventario e playbook interessato. Verifica branch e diff. **EN:** Read the index, runbook, inventory and relevant playbook. Check branch and diff.
2. **IT:** Distingui lettura, simulazione e modifica. Prima di accessi remoti richiedi destinazione, operazione e credenziale autorizzate. **EN:** Distinguish read, simulation and mutation. Require authorization for remote destination, operation and credential.
3. **IT:** Non stampare secret, output di debug sensibile, kubeconfig o chiavi. Non usare credenziali ambientali. **EN:** Never print secrets, sensitive debug output, kubeconfigs or keys. Do not reuse ambient credentials.
4. **IT:** Usa un solo canary e verifica accesso di recupero. Non aggirare guardie, controlli SSH o conferme. **EN:** Use one canary and verify recovery access. Never bypass guards, SSH checks or confirmations.
5. **IT:** Esegui verifiche locali pertinenti; separa risultati osservati da ipotesi e attività non eseguite. **EN:** Run relevant local checks; separate observed results from assumptions and unexecuted work.

```bash
git status --short --branch
git diff --stat
ansible-inventory -i inventory/bootstrap.yml --graph
ansible-playbook -i inventory/bootstrap.yml playbooks/bootstrap.yml --syntax-check
```

## Handoff / Passaggio di consegne

```yaml
scope: local-read-only
git_revision: "<commit>"
target: "<logical-host-or-none>"
authorization: "<reference-or-none>"
checks:
  - command: "<non-secret command>"
    result: "passed | failed | not-run"
changes: []
risks: []
next_step: "<specific action>"
```

**IT:** Non includere valori segreti nel report. Se un controllo fallisce, ferma il rollout e descrivi il blocco. Un check verde non dimostra un restore. **EN:** Never include secret values in reports. If a check fails, stop rollout and describe the blocker. A green check does not prove a restore.
