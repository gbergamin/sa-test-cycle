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
