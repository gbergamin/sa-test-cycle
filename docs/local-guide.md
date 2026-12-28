---
type: guide
title: "Local guide"
description: "Running the cycle on your own computer (Linux, WSL2 on Windows, macOS) and querying the snapshots with Oxigraph."
tags: [guide, Oxigraph, WSL2, local]
updated: 2026-12-28
---

# Local guide

The same files and scripts run on your computer. GitHub Actions does nothing you cannot do locally.

## The short way: `scripts/local.sh`

In a terminal (on Windows: Ubuntu in WSL2). Work in your Linux home, not under `/mnt/c`, which is much slower.

```bash
cd ~
git clone https://github.com/gbergamin/sa-test-cycle.git
cd sa-test-cycle

sudo apt install python3-venv default-jre   # once, on Ubuntu / WSL2 (Java is for the reasoner)
bash scripts/local.sh setup                 # once: .venv with Python packages and Oxigraph, robot.jar
bash scripts/local.sh all                   # latest snapshot + checks + Oxigraph databases
```

`all` does three things:
1. **fetch**: downloads the latest snapshot release into `build/snapshot/`, from the public release page; no GitHub account needed;
2. **check**: applies the patches (to-be), lists the diff, runs the rules on as-is and to-be, exports both to OWL and runs the reasoner (ROBOT, HermiT). It writes everything in `reports/`, with a single readable report in `reports/summary.md`;
3. **load**: builds the Oxigraph databases in `db/`:
   - `db/asis`: the as-is snapshot with our annotations;
   - `db/tobe`: the to-be snapshot with our annotations;
   - `db/both`: named graphs `https://example.org/graph/asis`, `…/tobe` and `…/selection`.

Then explore:

```bash
bash scripts/local.sh serve asis     # http://localhost:7878
bash scripts/local.sh serve tobe     # http://localhost:7879 (in another terminal)
bash scripts/local.sh serve both     # http://localhost:7880, for comparisons with GRAPH
bash scripts/local.sh query queries/01-path-to-kos.rq asis    # CSV in the terminal
```

On WSL2 the pages open in the Windows browser: `localhost` is forwarded. To stop a server, press `Ctrl+C`. Ready-made [exploration queries](../queries/) are in `queries/`; guided exercises with expected results are in the [Manuale per fare i test](manuale-test.md) (in Italian).

Other commands:
- `bash scripts/local.sh fetch snapshot-2026-12-21` takes a given snapshot;
- `check` reruns the checks after you edit a rule or a patch;
- `load` rebuilds the databases.

## What each step runs (the long way)

If you prefer to run the steps one by one:

```bash
source .venv/bin/activate
python scripts/apply_patches.py --asis build/snapshot/asis.ttl --out build/tobe.ttl
python scripts/diff.py         --asis build/snapshot/asis.ttl --tobe build/tobe.ttl
python scripts/run_rules.py    --asis build/snapshot/asis.ttl --tobe build/tobe.ttl
ROBOT="java -jar robot.jar" bash scripts/owl_checks.sh build/snapshot/asis.ttl build/tobe.ttl
```

To make a fresh snapshot from Wikidata, which takes a few minutes: `python scripts/snapshot.py --out build/snapshot`. Offline tests (no network): `python -m pytest -q tests`.

## Differences from the Wikidata Query Service

- prefixes must be declared (see the `.rq` files);
- there is no `SERVICE wikibase:label`: use `rdfs:label`;
- only what is in the snapshot can be found;
- the message *"Some files like Wikidata dumps contain invalid IRIs…"* printed by `oxigraph load` is a notice, not an error.

## Try a rule or a patch

- **New rule:** write the query in the browser, save it as `rules/N-name.rq` with a `# title:` and a `# severity:` line, then run `bash scripts/local.sh check`.
- **New patch:** copy `patches/patch-001-titolario.md`, change the front matter, the rationale and the `sparql` block, then run `check`, and `load` to explore the new to-be.

When it works, propose it with a pull request: the *checks* workflow runs it for everyone.
