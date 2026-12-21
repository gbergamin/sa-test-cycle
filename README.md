---
type: readme
title: "sa-test-cycle"
description: "A test of the full cycle selection → snapshot → rules → patches → report for the Wikidata Semantic Artifacts project, on files, without Wikibase instances."
tags: [Wikidata, semantic artifacts, SPARQL, OWL, ROBOT, GitHub Actions]
updated: 2026-12-21
---

# sa-test-cycle

A personal test repository for the [Wikidata Semantic Artifacts](https://github.com/wikidata-ontology-working-group/wikidata-semantic-artifacts) working group. It tries out, end to end and on files, the cycle the group has discussed:

```
selection ──► snapshot (as-is) ──► patches ──► snapshot (to-be)
 (QIDs)       from Wikidata,        (OKF notes,
              dated release          SPARQL Update)
                    │                                   │
                    └──────────► rules (SPARQL) ◄───────┘
                                 OWL + reasoner (ROBOT)
                                 diff as-is / to-be
                                       │
                                       ▼
                                 report (GitHub Actions)
```

No Wikibase instance is involved. Instances use their own P/Q numbering, so the work stays on Wikidata's identifiers (`wd:Q324254`, `wdt:P279`). The same queries run on Wikidata, on the snapshots and in the checks. Wikibase instances can later be loaded from a release, as a showcase.

**Status:** test. Nothing here edits Wikidata.

## How to use it

1. **Take a snapshot.** Open *Actions* → *snapshot* → *Run workflow*. GitHub fetches the selected items and their class hierarchy from Wikidata, and publishes them as a release (`snapshot-YYYY-MM-DD`).
2. **Check.** The *checks* workflow runs on every pull request and every change to `main`, or by hand. It takes the latest snapshot and then:
   - applies the patches, giving the to-be snapshot;
   - runs the rules on as-is and to-be;
   - lists the differences;
   - exports both snapshots to OWL and asks the reasoner which classes are unsatisfiable, and why.

   The results appear on the run's page (*Summary*), and the full reports can be downloaded as an artifact.
3. **Propose a change.** Add a patch in `patches/` with a pull request. The checks show its effect before anyone merges it.
4. **Work locally.** The same files and scripts run on your computer with Oxigraph: see [docs/local-guide.md](docs/local-guide.md).

## Layout

| Folder | Content |
|---|---|
| [`selection/`](selection/) | the selected QIDs (CSV) and our annotations on them; criteria |
| [`rules/`](rules/) | SPARQL rules, one per file; each result row is a violation |
| [`patches/`](patches/) | proposed changes, one OKF note per patch |
| [`scripts/`](scripts/) | snapshot, apply patches, run rules, diff, OWL export |
| [`docs/`](docs/) | method, local guide, decisions, cases |
| [`tests/`](tests/) | offline tests on a small hand-made fixture |
| [`.github/workflows/`](.github/workflows/) | *snapshot* (by hand) and *checks* (automatic) |

What is kept where:
- **In Git:** small text files only (selection, rules, patches, scripts, notes).
- **In releases**, which do not expire: snapshots.
- **In workflow artifacts**, kept 90 days: reports and to-be snapshots of each run.

## Notes in OKF

Notes follow the Open Knowledge Format: Markdown with a YAML front matter whose `type` says what the note is (`readme`, `index`, `method`, `guide`, `decision`, `case`, `selection`, `patch`, `log`). [index.md](index.md) is the entry point; [log.md](log.md) records the chronology.

## Documentation

- [Method](docs/method.md): what a snapshot contains, how rules, patches and the OWL export work
- [Local guide](docs/local-guide.md) (WSL2 / Linux / macOS)
- [Decision: a test cycle on files](docs/decisions/2026-12-21-test-cycle-on-files.md)
- Cases: [the titolario](docs/cases/titolario.md), [registers](docs/cases/registers.md)

## Credits

Giovanni Bergamin, for the Wikidata Semantic Artifacts working group (Andrea Rigodanzo, Ben Rode, Steve Hedden). The cycle follows Andrea Rigodanzo's repository and checks plan. Scripts and documentation were written with the assistance of Claude (Anthropic).

No license has been chosen yet.
