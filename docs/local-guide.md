---
type: guide
title: "Local guide"
description: "Running the cycle on your own computer (Linux, WSL2 on Windows, macOS) and querying the snapshots with Oxigraph."
tags: [guide, Oxigraph, WSL2, local]
updated: 2026-12-21
---

# Local guide

The same files and scripts run on your computer. GitHub Actions does nothing you cannot do locally.

## 1. Once: get the repository and the tools

In a terminal (on Windows: Ubuntu in WSL2). Work in your Linux home, not under `/mnt/c`, which is much slower.

```bash
cd ~
git clone https://github.com/gbergamin/sa-test-cycle.git
cd sa-test-cycle
python3 -m venv .venv            # on Ubuntu, first: sudo apt install python3-venv
source .venv/bin/activate
pip install -r requirements.txt  # includes pyoxigraph; for the server: pip install oxigraph
```

For the reasoner step you also need Java and ROBOT:

```bash
sudo apt install default-jre
curl -L -o robot.jar https://github.com/ontodev/robot/releases/download/v1.9.11/robot.jar
```

## 2. Get a snapshot

Download `asis.ttl` from the latest release (*Releases*, on the right of the repository page) into `build/snapshot/`. With the GitHub CLI:

```bash
gh release download --pattern asis.ttl --dir build/snapshot   # latest release
```

Or make a fresh one (it calls Wikidata):

```bash
python scripts/snapshot.py --out build/snapshot
```

## 3. Run the cycle

```bash
python scripts/apply_patches.py --asis build/snapshot/asis.ttl --out build/tobe.ttl
python scripts/diff.py         --asis build/snapshot/asis.ttl --tobe build/tobe.ttl
python scripts/run_rules.py    --asis build/snapshot/asis.ttl --tobe build/tobe.ttl
ROBOT="java -jar robot.jar" bash scripts/owl_checks.sh build/snapshot/asis.ttl build/tobe.ttl
```

The results are in `reports/`: `summary-*.md`, one CSV per rule and snapshot (`reports/rules/`), `diff.csv`, and the reasoner's explanations (`reports/owl/`).

Offline tests (no network): `python -m pytest -q tests`.

## 4. Query the snapshots in the browser

```bash
pip install oxigraph
oxigraph load --location db --file build/snapshot/asis.ttl --graph https://example.org/graph/asis
oxigraph load --location db --file build/tobe.ttl          --graph https://example.org/graph/tobe
oxigraph serve --location db
```

Open <http://localhost:7878>. With `GRAPH <https://example.org/graph/asis> { … }` or `GRAPH <https://example.org/graph/tobe> { … }` a query reads one snapshot or the other. Without `GRAPH`, it reads the default graph, which here is empty. To query a single snapshot without `GRAPH`, load it without `--graph` into another database (`--location db-asis`).

Differences from the Wikidata Query Service:
- prefixes must be declared (see the `rules/*.rq` files);
- there is no `SERVICE wikibase:label`: use `rdfs:label`;
- only what is in the snapshot can be found.

The message *"Some files like Wikidata dumps contain invalid IRIs…"* printed by `oxigraph load` is a notice, not an error.

## 5. Try a rule or a patch

- **New rule:** write the query in the browser, then save it as `rules/N-name.rq` with a `# title:` and a `# severity:` line, and rerun `run_rules.py`.
- **New patch:** copy `patches/patch-001-titolario.md`, change the front matter, the rationale and the `sparql` block, and rerun from `apply_patches.py`.

When it works, propose it with a pull request: the *checks* workflow runs it for everyone.
