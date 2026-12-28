---
type: log
title: "Log"
description: "Chronology of the test repository."
tags: [log]
updated: 2026-12-21
---

# Log

**2026-12-21**
- Repository created. Selection (78 candidates of 2026-12-07, cases), four rules, patch-001 (titolario), snapshot script (Wikidata API), patches with pinned references, diff, OWL export with ROBOT/HermiT, *snapshot* and *checks* workflows, offline tests, method and local guide. [Decision: a test cycle on files](docs/decisions/2026-12-21-test-cycle-on-files.md).

- First real snapshot (`snapshot-2026-12-21`): 84 selected items, 1,159 entities. First checks: patch-001 applied, titolario no longer isolated in to-be; registers under KOS: 7; reasoner: 48 unsatisfiable classes.
- Rule 3 corrected: it mixed a class's own type (P31) with its superclasses (P279), and so reported 713 rows on 456 entities. It now separates *as class* (117 rows, 48 entities, the same 48 classes the reasoner finds unsatisfiable) from *as instance* (183 rows, 64 entities). patch-001: revisions pinned from the snapshot.
- `index.md` added: entry point to all notes.

- Provenance and roles: `source`, `found_by`, `assessed_by` columns in the selection; the principle *discovery by any means (LLMs included), fixation with provenance and checks*; a *Roles: people and LLM* section in the README; `drafted_with` in patches.
- Rule 5 (block): the recorded label must match a label or alias on Wikidata (catches wrong QIDs). On snapshot-2026-12-21 it found 18 short-form labels from the 2026-12-07 evaluation; replaced by Wikidata labels, short forms kept in `note`. Snapshots now include aliases (`skos:altLabel`).

**2026-12-28**
- Local runner `scripts/local.sh` (setup, fetch, check, load, serve, query, all). It runs the whole cycle on your computer with Oxigraph and ROBOT, writes a single report (`reports/summary.md`) and builds three Oxigraph databases (as-is, to-be, both). Six [exploration queries](queries/README.md). Local guide rewritten around it. Tested end to end on snapshot-2026-12-21.
- [Manuale per fare i test](docs/manuale-test.md) (Italian): eleven guided exercises with results expected on snapshot-2026-12-21 (report, as-is vs to-be, diff, path to KOS, unsatisfiable classes, a blocking rule that fires, writing a patch, pinned references, a new rule, a new snapshot, proposing a change) and a troubleshooting table. Fix: labels in the diff (one row per change, English or Italian label), in `scripts/diff.py` and `queries/05-diff.rq`.
