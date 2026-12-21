---
type: method
title: "Method: snapshot, rules, patches, OWL export"
description: "What each step of the test cycle does, and the choices behind it."
tags: [method, snapshot, rules, patches, OWL, ROBOT]
updated: 2026-12-21
---

# Method

## 1. Selection

`selection/*.csv`: one row per QID, with our annotations (declared class, verdict, category, note).
- `candidates-2026-12-07.csv`: the 78 candidates evaluated on 2026-12-07 against the working definition of semantic artifact (2026-12-04). It records the verdict and the category: artifact, dataset, service or infrastructure.
- `cases.csv`: items studied as cases (the titolario, registers).

Each row records its provenance (`source`, `found_by`, `assessed_by`). QIDs may be discovered by any means, LLMs included; see [Selection](../selection/README.md#discovery-and-fixation) for the safeguards.

The annotations are loaded next to the snapshot with the prefix `sac:` (`https://github.com/gbergamin/sa-test-cycle/vocab#`, provisional). The snapshot says what Wikidata says; the annotations say what we say about it.

## 2. Snapshot

`scripts/snapshot.py` uses the Wikidata API (`wbgetentities`, 50 items per request, with `maxlag` and a User-Agent naming this repository). It takes the selected items and the items pinned in patches, then follows *instance of* (P31) and *subclass of* (P279) upwards until no new class appears. The API is used rather than the Query Service for two reasons: it gives the **revision** of each entity, needed to pin patches, and it does not time out on long `P279*` paths.

The snapshot (`asis.ttl`) contains:
- `wdt:P31` and `wdt:P279` truthy values: preferred rank if any, otherwise normal; never deprecated;
- `rdfs:label`, `skos:altLabel` (aliases, from 2026-12-21) and `schema:description` in English and Italian;
- `schema:version`, the revision of each entity;
- for *disjoint union of* (P2738), the statement node with its rank and its *list item* (P11260) qualifiers, in Wikidata's own RDF form (`p:`, `wds:`, `pq:`, `wikibase:rank`). Audit queries therefore run unchanged;
- the members of each disjoint union (labels only; their hierarchy is not followed).

`manifest.json` records the date, the counts, the missing items and every revision. The *snapshot* workflow publishes both files as a release, `snapshot-YYYY-MM-DD`.

## 3. Rules

A rule is a SPARQL `SELECT` in `rules/`; **each result row is a violation**. The header gives a title and a severity:

```sparql
# title: Selected items are placed in the hierarchy
# severity: block
```

- `block`: the run fails if the **to-be** snapshot has violations. Our proposal must be clean, even where Wikidata as-is is not.
- `report`: violations are listed; the run does not fail. This is used for problems inherited from Wikidata's upper levels and for cases needing review.

Each rule runs on as-is and on to-be; the summary shows both counts.

## 4. Patches

A patch is an OKF note in `patches/` (`type: patch`). It has two parts:
- the YAML front matter: id, status, author (and `drafted_with` if an LLM drafted it), date, the **pinned** references and the expected effect;
- the body: the rationale, and the change as the first `sparql` code block, written as a SPARQL Update (`INSERT DATA`, `DELETE DATA`).

Status: `proposed` → `accepted` → `applied` (done on Wikidata), or `rejected`. Every patch except rejected ones is applied to the as-is snapshot to give to-be.

Before applying a patch, `scripts/apply_patches.py` compares its pinned references with the snapshot:

| Situation | Result |
|---|---|
| revision not pinned yet | applied, with a note |
| revision unchanged | applied |
| revision changed, label and description unchanged | applied, noted for review |
| label or description changed | **not applied**, flagged for review |
| item not in the snapshot | **not applied**, flagged |

Pinning makes a change on Wikidata visible. It cannot tell by itself whether an item's meaning has changed: that is for the reviewer.

`scripts/diff.py` lists the statements added or removed between as-is and to-be.

## 5. OWL export and reasoner

`scripts/export_owl.py` turns a snapshot into OWL. `scripts/owl_checks.sh` then asks ROBOT, with the HermiT reasoner, which classes are unsatisfiable, and writes the explanations in Markdown. The export choices decide what the reasoner can find:
- every entity with P279, or used as the object of P279 or P31, is an `owl:Class`;
- P279 becomes `rdfs:subClassOf`;
- each non-deprecated *disjoint union of* becomes `owl:AllDisjointClasses`. Only the disjointness is exported, not the covering (every instance in one of the members), which an open-world reasoner could not check anyway;
- **P31 between classes (metaclasses, class order) is not exported.** OWL 2 DL cannot reason over it, so those checks stay in SPARQL;
- P31 of individuals is exported only with `--abox`, which is off by default. With it, one bad typing would make the whole ontology inconsistent instead of reporting unsatisfiable classes.

The reasoner step is report-only: the unsatisfiable classes come from Wikidata's hierarchy. Its findings can be compared with rule 3 (disjoint unions), which checks the same thing in SPARQL. On snapshot-2026-12-21 the two agree exactly: the reasoner finds 48 unsatisfiable classes, and the "as class" part of rule 3 finds the same 48.

Rule 3 keeps two cases apart. *As class*: the superclasses of an entity reach two disjoint members. *As instance*: its own types do. A path that mixes them, a class's own type (P31) together with its superclasses (P279), would confuse the classifier with the classified. Such a path would report, for example, every class that is an instance of a metaclass and also a subclass of *particular*.

## 6. Where results are kept

| What | Where | How long |
|---|---|---|
| snapshots | releases | until deleted |
| reports, to-be snapshot of each run | workflow artifacts | 90 days |
| reports behind a decision | attached to a release, or a small CSV next to the decision note | until deleted |
