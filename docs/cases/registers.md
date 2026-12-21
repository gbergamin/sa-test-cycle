---
type: case
title: "Registers under knowledge organization system"
description: "Why registers reach KOS on Wikidata, and why they need case-by-case review rather than one patch."
tags: [case, register, registry, catalog, KOS]
updated: 2026-12-21
---

# Registers under knowledge organization system

**The path (checked 2026-12-19).** *Organ donor register* (Q136719929) → *health registry* → *catalog* → *knowledge organization system*. A second route runs through *register* → *catalog*. On Wikidata *register* (Q19386377) is a subclass of *catalog*, and it is also declared only *partially coincident with* *catalog* (P1382), which contradicts the subclass link.

**Why it matters.** Following the same route, the Australian Organ Donor Register is "a knowledge organization system". A register records facts or decisions for administrative and legal purposes, as evidence. A catalogue describes items so that they can be found and selected. The form is the same (ordered entries); the function differs.

**Why not one patch.** Wikidata's *register* mixes two things:
- registers of facts (civil status, organ donors, lobbies): datasets;
- registries of codes, terms or schemas (e.g. *EU INSPIRE Registry*, metadata registries, ontology registries), which can be, or contain, semantic artifacts.

In a local test on a small snapshot of the KOS branch (October 2026, depth 3), removing *register* subclass of *catalog* brought the registers under KOS from 79 down to 54. The other 54 reach KOS through other paths. Each case needs review.

**Checked by:** rule [4-registers-under-kos](../../rules/4-registers-under-kos.rq) (report-only).
