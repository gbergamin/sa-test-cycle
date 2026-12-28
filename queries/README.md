---
type: index
title: "Exploration queries"
description: "SPARQL queries to explore the snapshots locally with Oxigraph; unlike rules, they check nothing."
tags: [queries, Oxigraph, exploration]
updated: 2026-12-28
---

# Exploration queries

Unlike [rules](../rules/), these queries check nothing: they help you look around. Run them in the Oxigraph web page (`bash scripts/local.sh serve asis`, then paste the text) or from the terminal:

```bash
bash scripts/local.sh query queries/01-path-to-kos.rq asis
bash scripts/local.sh query queries/05-diff.rq both
```

| Query | Database | Shows |
|---|---|---|
| [01-path-to-kos](01-path-to-kos.rq) | asis / tobe | every step from an item up to *knowledge organization system* |
| [02-why-unsatisfiable](02-why-unsatisfiable.rq) | asis / tobe | which disjoint union a class violates, and through which members |
| [03-candidates-overview](03-candidates-overview.rq) | asis / tobe | the selection by category and verdict |
| [04-selected-items-and-classes](04-selected-items-and-classes.rq) | asis / tobe | each selected item, its classes on Wikidata, our category |
| [05-diff](05-diff.rq) | both | what the patches change |
| [06-who-found-and-assessed](06-who-found-and-assessed.rq) | asis / tobe | roles of people and LLM in the selection |

Change the item or class in `VALUES` to explore another case. A useful query can become a rule: add `# title:` and `# severity:` lines and move it to `rules/`.
