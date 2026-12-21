---
type: case
title: "The titolario di classificazione"
description: "An archival classification scheme that Wikidata leaves isolated, and that would not reach KOS even once placed."
tags: [case, titolario, records management, classification scheme, KOS]
updated: 2026-12-21
---

# The titolario di classificazione

**What it is.** The *titolario di classificazione* is the file plan (business classification scheme) of a records creator. It classifies documents and files by the functions and activities of the creator, not by subject. It is a knowledge organization system born in records management, not in libraries: a semantic artifact in the full sense. It is one tool of records management (*gestione documentale*), next to the protocol register, which is a dataset, and the retention schedule, which is normative.

**On Wikidata (checked 2026-12-19).** Q3991915 has an Italian label and a sitelink to it.wikipedia, nothing else: no description, no *instance of*, no *subclass of*. It meets the notability policy through the sitelink, but it is structurally isolated, so no class-based query finds it.

A possible superclass is *file classification scheme* (Q117283698), "a classification scheme used to categorize materials or holdings", itself a subclass of *specialised classification scheme* (Q24249534). It is not yet clear whether it means the archival file plan; if it does, the two items may be the same concept.

**What the patch shows.** [patch-001](../../patches/patch-001-titolario.md) adds *subclass of* *file classification scheme*. The titolario stops being isolated, but it still does not reach *knowledge organization system*. On Wikidata, *classification scheme* (Q5962346) is an instance of *knowledge organization system concept*, not a subclass of KOS. One correct patch reveals the deeper split between KOS and classification schemes.

**Checked by:** rule [2-isolated-selected-items](../../rules/2-isolated-selected-items.rq).
