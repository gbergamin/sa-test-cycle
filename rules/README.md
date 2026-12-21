---
type: index
title: "Rules"
description: "SPARQL rules run on the as-is and to-be snapshots."
tags: [rules, SPARQL]
updated: 2026-12-21
---

# Rules

Each rule is a SPARQL `SELECT`: **every result row is a violation**. Header lines give `# title:` and `# severity:` (`block` fails the run if the to-be snapshot has violations; `report` only lists them). See [Method](../docs/method.md#3-rules).

| Rule | Severity | Checks |
|---|---|---|
| [1-annotations-consistent](1-annotations-consistent.rq) | block | our own annotations: a "yes" verdict has an artifact category |
| [2-isolated-selected-items](2-isolated-selected-items.rq) | block | selected items have *instance of* or *subclass of* |
| [3-disjoint-union-violations](3-disjoint-union-violations.rq) | report | no entity under two members of the same *disjoint union of* (audit query 16), as class or as instance |
| [4-registers-under-kos](4-registers-under-kos.rq) | report | registers that are also KOS: case-by-case review |
| [5-selected-labels-match](5-selected-labels-match.rq) | block | the recorded label matches a label or alias on Wikidata: catches a wrong QID (mistyped, or suggested by an LLM) |
