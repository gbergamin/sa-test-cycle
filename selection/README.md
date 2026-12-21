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

Columns: `qid` and `label`, then our annotations. `label` is the item's label on Wikidata, checked by rule 5. In the candidates file the annotations are `declared_class`, `verdict` and `category`, plus `mixed` and `note`; in the cases file, `case` and `note`. Both files then have three provenance columns:
- `source`: how the QID was found (method, query or path, date);
- `found_by`: who found it, a person or an LLM;
- `assessed_by`: who judged it (verdict, category, case analysis).

## Discovery and fixation

**Discovery: any means.** QIDs can be found with the Wikidata Query Service (v1 or query-next), an LLM with the Wikidata MCP connector, another member's selection sheet, registries such as OKG or BARTOC, or a manual search.

**Fixation: a list in this folder, with provenance and checks.** Once a QID is in a CSV here, the snapshot is reproducible whatever the discovery method was. Three safeguards apply:
1. **Provenance** is recorded in `source` and `found_by`.
2. **Every QID is checked.** The snapshot reports QIDs that do not exist (`missing_selected` in the manifest). Rule 5 blocks a QID that exists but names another item: the recorded label must match a label or alias on Wikidata. A mistyped QID, or one suggested by an LLM, is caught either way.
3. **Judgement stays with people.** An LLM may propose candidates and draft assessments. The verdict and the category are reviewed and signed by a person (`assessed_by`).

On 2026-12-21, rule 5 found 18 labels in the 2026-12-07 evaluation that were short forms written during the evaluation, not Wikidata labels (e.g. "ERIC Thesaurus" for *Education Resources Information Center Thesaurus*). They were replaced by the Wikidata labels, and the short forms were kept in `note`.

**Criterion for the verdict** (working definition of semantic artifact, 2026-12-04): an explicit conceptualization, expressed in a language according to its rules, that serves to organize, structure or represent data. The **category** separates the four things an item can be: artifact, dataset, service, infrastructure. Several categories mean the item mixes them.

The snapshot also includes the items pinned in patches, and the classes and superclasses of everything selected.
