---
type: selection
title: "Selection"
description: "The QIDs the snapshot starts from, with our annotations and the criteria."
tags: [selection, criteria]
updated: 2026-12-21
---

# Selection

| File | Content |
|---|---|
| `candidates-2026-12-07.csv` | 78 candidates (items whose direct class is among authority file, thesaurus, controlled vocabulary, ontology, classification scheme, medical classification, KOS, decimal classification, universal classification scheme, bio-ontology, glossary), evaluated on 2026-12-07 |
| `cases.csv` | items studied as cases ([titolario](../docs/cases/titolario.md), [registers](../docs/cases/registers.md)) |

Columns: `qid`, `label` (as recorded, for humans; the snapshot has the current label), then our annotations. In the candidates file these are `declared_class`, `verdict` and `category`, plus `mixed` and `note`. In the cases file they are `case` and `note`.

**Criterion for the verdict** (working definition of semantic artifact, 2026-12-04): an explicit conceptualization, expressed in a language according to its rules, that serves to organize, structure or represent data. The **category** separates the four things an item can be: artifact, dataset, service, infrastructure. Several categories mean the item mixes them.

The snapshot also includes the items pinned in patches, and the classes and superclasses of everything selected.
