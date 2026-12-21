---
type: patch
id: patch-001
title: "titolario di classificazione is a file classification scheme"
status: proposed            # proposed / accepted / applied (on Wikidata) / rejected
author: Giovanni Bergamin
drafted_with: Claude (Anthropic)   # rationale drafted by the LLM, reviewed by the author
date: 2026-12-21
pinned:                     # checked against each snapshot before applying
  - item: Q3991915
    label: "titolario di classificazione"
    revision: 1438280939    # snapshot-2026-12-21
  - item: Q117283698
    label: "file classification scheme"
    revision: 1955509179    # snapshot-2026-12-21
expected_effect:
  rule: 2-isolated-selected-items
  change: -1
tags: [titolario, records management, classification scheme]
---

# titolario di classificazione is a file classification scheme

## Rationale

The *titolario di classificazione* (file plan, business classification scheme) is the classification scheme of the functions and activities of a records creator. It is used to classify documents and files. On Wikidata (checked 2026-12-19) Q3991915 has only an Italian label and a sitelink to it.wikipedia: no description, no *instance of*, no *subclass of*. No class-based query can find it.

*File classification scheme* (Q117283698) is described as "a classification scheme used to categorize materials or holdings". Whether it means the same as the archival file plan is still open: if it does, the two items should be merged rather than linked. Until that is clear, *subclass of* is the cautious choice.

## Change

```sparql
PREFIX wd:  <http://www.wikidata.org/entity/>
PREFIX wdt: <http://www.wikidata.org/prop/direct/>
INSERT DATA { wd:Q3991915 wdt:P279 wd:Q117283698 . }
```

## Effect

The titolario is no longer isolated. It still does not reach *knowledge organization system*: its path goes *file classification scheme* → *specialised classification scheme* → *classification scheme* → *scheme* → *abstract proposition*, because on Wikidata *classification scheme* (Q5962346) is an instance of *knowledge organization system concept*, not a subclass of KOS. One correct patch reveals a deeper problem.

## Related

- [Case: the titolario](../docs/cases/titolario.md)
- Rule [2-isolated-selected-items](../rules/2-isolated-selected-items.rq)
