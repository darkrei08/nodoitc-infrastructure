# Publish and improve the English-only NodoITC documentation

Objective: integrate PR #7 and the unified guide into `dev`, then `main`, while preserving existing content and producing an English-only, step-by-step operations guide.
Branch: historical `docs/unified-wiki-agent-guide`; current reconciliation `docs/english-topic-refactor` based on `origin/dev`.
Delivery: PR #7 → `dev`, PR #8 → `dev`, PR #9 → `main`.
Test runner: `py -3 -m unittest discover -s tests -v`; `bash scripts/verify.sh` where Linux dependencies are available.

## Specs

S1. Proceed with the previously authorized GitHub integration using the authenticated GitHub session.

S2. Analyze and improve the documentation, making the operational guide English-only and explicit, step by step.

S3. Preserve all useful existing content from PR #7 and the unified guide; do not overwrite unrelated commits or secrets.

S4. Assess `actions/runner-images`, `deboste/agent-readiness`, Doco-CD, Komodo, and Compose-to-Kubernetes conversion; distinguish verified repository facts from optional recommendations.

S5. Run several agents under an orchestrator, assigning each task to a suitable role, model, and effort.

S6. Analyze and improve the documentation, make it English-only with clear step-by-step instructions, and review the supplied references.

## Tasks

- T1 S1: Merge PR #7 into `dev`; status complete, commit `e47bb305af65a90b1f34d9332874f0165967db3b`.
- T2 S2-S3: Reconcile PR #7 with the unified guide and produce the English documentation; status complete, commit `afe04f16199a21237ecfedb1e50038ffa88fef86`, PR #8 merge `ad9a9ede86e18020aa4d90a7c6d69ebb8e30a578`.
- T3 S4: Review supplied references and document applicable tradeoffs; status complete in `wiki/en/21-external-solutions.md` and `docs/repository-audit.md`.
- T4 S1-S3: Validate and merge the reconciled result into `dev`, then promote `dev` to `main`; status complete, PR #9 merge `1d806b2e9056f8e354f88a44d02e0a87ef6f923a`.
- T5 S5-S6: Correct source-backed external-solution guidance, translate the native wiki bridge and expose supporting English references while temporarily retaining localized compatibility pages; complete after 4 focused wiki tests passed, commit pending.
- T6 S5-S6: At that checkpoint, the full Python suite passed 17 tests, `git diff --check` passed, and independent PiWorkflow standards/spec reviews completed. Herdr transport was not used because the session lacked `HERDR_ENV` and pane IDs; commit pending.
- T7 S2/S6: Supersede T5's temporary compatibility retention with an English-only topic index, focused pages 00–20, retained page 21, removal of `wiki/it`, and updated entrypoints/tests. Implementation and local verification were complete at that checkpoint; branch remained uncommitted with no push or merge.
- T8 S2/S6: Reconcile the topic refactor with the current English-only scope, translate historical task/report notes into English, preserve previous evidence as historical records, and rerun documentation checks. Complete locally: the focused agent-host tests (2), full Python suite (17), node-guard tests (4), Bash syntax check and `git diff --check` passed. The full `scripts/verify.sh` gate remains unavailable because `python3` resolves to the Microsoft Store alias and Ansible, yamllint and ansible-lint are missing. A local commit was created on the task branch; no push or merge.

## Log

L1: The requester authorized integration of the existing work into `dev` and then `main`, including reconciliation of PR #7 without losing useful content.
L2: The requester authorized analysis and improvement of the documentation, an English-only step-by-step guide, and review of the supplied references.
L3: PR #7 was merged into `dev` before reconciliation. PR #8 then merged the unified English documentation into `dev`; PR #9 promoted the validated `dev` branch into `main`.
L4: Local tests: 12 passed. GitHub Actions on PR #8 and PR #9 passed validation and Debian 12/13 syntax checks. `scripts/verify.sh` ran repository tests but could not run Ansible checks because `ansible-playbook` was unavailable on the Windows controller.
L5: Four read-only, source-domain reviews found that runner-images describes hosted images rather than a ready self-hosted runner; agent-readiness can write reports even when it does not edit code; Doco-CD's reconciliation and secret-artifact defaults need stronger safeguards; Komodo docs need explicit version and restore boundaries; Kompose output needs offline generation and manual platform-policy/storage review; and `wiki/GITHUB-WIKI.md` still contained non-English prose. No agent changed repository files.
L6: At the initial external-solutions update checkpoint, the focused wiki suite passed 4 tests and `git diff --check` passed with only Git's existing LF-to-CRLF working-copy warnings; the full suite and review were still pending at that time.
L7: The later English-only topic refactor split pages 00–20, retained page 21, removed `wiki/it`, preserved the root learning-path bookmark, centralized release/platform navigation and guarded local inventory/key copies. At that checkpoint, the full suite passed 17 tests and `git diff --check` exited 0 with a working-copy line-ending warning. Independent PiWorkflow standards/spec reviews completed; findings were resolved. Herdr transport was not used in that session (`HERDR_ENV` and pane IDs were absent). No commit, push or merge occurred.
L8: The current reconciliation translated the remaining historical request text in both ODD task files, retained the English-only index and removed Italian wiki paths, and expanded the optional-agent topic from the role and safety tests. Current local checks: 2 focused agent-host tests, 17 full Python tests, 4 node-guard tests, `bash -n scripts/verify.sh` and `git diff --check` passed. The full verification script could not progress past the Windows `python3` alias; Ansible, yamllint and ansible-lint are unavailable. Remote links and live hosts were not checked. No push or merge occurred.
