---
type: decision
title: "A test cycle on files, without Wikibase instances"
description: "Why this repository tests selection → snapshot → rules → patches → report on files, leaving Wikibase instances for later."
tags: [decision, method, Wikibase, Oxigraph, GitHub Actions]
updated: 2026-12-21
status: adopted (for this test repository)
---

# A test cycle on files, without Wikibase instances

**Date:** 2026-12-21. **Author:** Giovanni Bergamin. To be discussed with the working group.

## Context

- 2026-12-16: the group decided to start from Wikidata as it is, replicating the entities of interest, with no "to be" model for now.
- Andrea Rigodanzo's repository and checks plan covers several pieces: snapshots, an OWL export, ROBOT, SPARQL rules and patches, two Wikibase instances (as-is and to-be) kept in step with Wikidata every week, and GitHub Actions. It was inspired by the Ontology Development Kit (ODK).
- Steve Hedden created two repositories in the group's organization: `wikidata-semantic-artifacts` for the Wikidata work, and `semantic-artifacts` for the publishable ontology.

## Decision

Test the core of the plan in a personal public repository, **on files**, before proposing it to the group:
1. selection;
2. dated snapshot from Wikidata;
3. SPARQL rules (blocking or report-only);
4. patches as OKF notes, applied to the snapshot;
5. diff between as-is and to-be;
6. OWL export and reasoner (ROBOT);
7. reports in GitHub Actions;
8. the same files and scripts locally, with Oxigraph.

## Why not Wikibase instances (yet)

- **Identifiers.** Each instance assigns its own P/Q numbers, which differ from Wikidata's and from one instance to another. Queries must be rewritten and results translated across three numberings. Files keep Wikidata's identifiers.
- **Critical path.** If the checks read from an instance, they depend on its query service: its lag, its availability, its rebuild costs.
- **Credentials.** The checks need none. Credentials are needed only to load an instance.

Wikibase instances remain useful **as a showcase**. They can be loaded in a batch from a release every two or three months, for people who want to browse the proposal.

## Why the ODK is not used here

The ODK is built to develop and release an ontology, with the ontology file as the source. Here the source is Wikidata as it is. The ODK's core tool, ROBOT, is used directly. The ODK suits the `semantic-artifacts` repository, if the group publishes its own ontology.

## Consequences

- Snapshots are releases; reports are workflow artifacts (90 days); Git holds only small text files.
- Patches carry their rationale, their pinned references and their measured effect, so they document the path.
- If the test works, the layout can move to `wikidata-semantic-artifacts`.

## Related

- [Method](../method.md)
- [Local guide](../local-guide.md)
