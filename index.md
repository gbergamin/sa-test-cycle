---
type: index
title: "Index"
description: "Entry point to the notes of the sa-test-cycle repository."
tags: [index]
updated: 2026-12-21
---

# Index

## Start here

- [README](README.md): what the repository tests, how to use it, layout
- [Log](log.md): chronology

## Method

- [Method](docs/method.md): what a snapshot contains; rules and severity; patches and pinned references; OWL export choices; where results are kept
- [Local guide](docs/local-guide.md): the same cycle on your own computer (WSL2, Linux, macOS) with `scripts/local.sh`: Oxigraph and ROBOT
- [Manuale per fare i test](docs/manuale-test.md) (in Italian): guided exercises with expected results
- [Exploration queries](queries/README.md): paths to KOS, why a class is unsatisfiable, the selection, the diff, roles

## Decisions

- [A test cycle on files, without Wikibase instances](docs/decisions/2026-12-21-test-cycle-on-files.md) (2026-12-21)

## Cases

- [The titolario di classificazione](docs/cases/titolario.md): a records classification scheme left isolated on Wikidata
- [Registers under knowledge organization system](docs/cases/registers.md): registers of facts and registries of vocabularies

## Selection, rules, patches

- [Selection](selection/README.md): the 78 candidates of 2026-12-07, the case items, the criteria
- [Rules](rules/README.md): four SPARQL rules (two blocking, two report-only)
- [Patches](patches/README.md): proposed changes, tested on the snapshot
  - [patch-001](patches/patch-001-titolario.md): *titolario di classificazione* subclass of *file classification scheme*

## Data

Snapshots are published as releases (`snapshot-YYYY-MM-DD`), each with `asis.ttl` and `manifest.json`. Reports of each check are attached to the workflow run (*Actions*), and kept for 90 days.
