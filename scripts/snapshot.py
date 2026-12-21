#!/usr/bin/env python3
"""Build a dated snapshot of the selected Wikidata items and their class hierarchy.

Reads the QIDs in selection/*.csv, fetches them from the Wikidata API
(wbgetentities), then follows "instance of" (P31) and "subclass of" (P279)
upwards until no new class appears. Writes:

  <out>/asis.ttl       the snapshot in RDF (Turtle), Wikidata vocabulary
  <out>/manifest.json  date, counts and the revision of every entity

What the snapshot contains (see docs/snapshot.md):
  - wdt:P31 and wdt:P279 "truthy" values (best rank, as on the Query Service);
  - rdfs:label, skos:altLabel (aliases) and schema:description in English and Italian;
  - schema:version: the revision of each entity when it was fetched;
  - for "disjoint union of" (P2738): the statement node with its rank and its
    "list item" (P11260) qualifiers, in Wikidata's own RDF form
    (p:, wds:, pq:, wikibase:rank), so the audit queries run unchanged;
  - the members of each disjoint union, as entities (labels, no expansion).

Usage:
  python scripts/snapshot.py --out build/snapshot
  python scripts/snapshot.py --fixture tests/fixtures/entities.json --out build/test
"""
import argparse
import csv
import datetime as dt
import glob
import json
import sys
import time
from pathlib import Path

API = "https://www.wikidata.org/w/api.php"
USER_AGENT = "sa-test-cycle/0.1 (https://github.com/gbergamin/sa-test-cycle)"
LANGS = ["en", "it"]
UP = ["P31", "P279"]          # properties followed upwards
DISJOINT_UNION, LIST_ITEM = "P2738", "P11260"
MAX_ENTITIES = 20000          # safety stop

PREFIXES = """@prefix wd: <http://www.wikidata.org/entity/> .
@prefix wdt: <http://www.wikidata.org/prop/direct/> .
@prefix p: <http://www.wikidata.org/prop/> .
@prefix pq: <http://www.wikidata.org/prop/qualifier/> .
@prefix wds: <http://www.wikidata.org/entity/statement/> .
@prefix wikibase: <http://wikiba.se/ontology#> .
@prefix rdfs: <http://www.w3.org/2000/01/rdf-schema#> .
@prefix schema: <http://schema.org/> .
@prefix skos: <http://www.w3.org/2004/02/skos/core#> .
@prefix xsd: <http://www.w3.org/2001/XMLSchema#> .
"""
RANKS = {"preferred": "wikibase:PreferredRank", "normal": "wikibase:NormalRank",
         "deprecated": "wikibase:DeprecatedRank"}


def read_patch_pins(pattern="patches/*.md"):
    """Items pinned in patches are fetched too, so that every patch can be checked and applied."""
    import re
    qids = []
    for path in sorted(glob.glob(pattern)):
        text = open(path, encoding="utf-8").read()
        head = text.split("\n---", 2)[0] if text.startswith("---") else ""
        qids += [q for q in re.findall(r"item:\s*(Q\d+)", head) if q not in qids]
    return qids


def read_selection(pattern="selection/*.csv"):
    qids = []
    for path in sorted(glob.glob(pattern)):
        with open(path, newline="", encoding="utf-8") as f:
            for row in csv.DictReader(f):
                q = (row.get("qid") or "").strip()
                if q.startswith("Q") and q not in qids:
                    qids.append(q)
    return qids


class Fetcher:
    """Fetches entities from the Wikidata API, or from a fixture file for tests."""

    def __init__(self, fixture=None):
        self.fixture = json.load(open(fixture, encoding="utf-8")) if fixture else None
        if not fixture:
            import requests
            self.session = requests.Session()
            self.session.headers["User-Agent"] = USER_AGENT

    def get(self, ids):
        if self.fixture is not None:
            return {i: self.fixture[i] for i in ids if i in self.fixture}
        params = {"action": "wbgetentities", "ids": "|".join(ids), "format": "json",
                  "props": "info|labels|descriptions|aliases|claims", "languages": "|".join(LANGS),
                  "maxlag": "5"}
        for attempt in range(6):
            r = self.session.get(API, params=params, timeout=60)
            data = r.json() if r.ok else {}
            if r.ok and "error" not in data:
                return {k: v for k, v in data.get("entities", {}).items() if "missing" not in v}
            wait = int(r.headers.get("Retry-After", 5 * (attempt + 1)))
            print(f"  API busy ({r.status_code} {data.get('error', {}).get('code', '')}), retrying in {wait}s",
                  file=sys.stderr)
            time.sleep(wait)
        raise SystemExit("Wikidata API did not answer; try again later.")


def truthy(claims):
    """Statements Wikidata calls 'truthy': preferred if any, else normal; never deprecated."""
    pref = [c for c in claims if c.get("rank") == "preferred"]
    return pref or [c for c in claims if c.get("rank") == "normal"]


def item_value(claim):
    snak = claim.get("mainsnak", {})
    if snak.get("snaktype") != "value":
        return None
    v = snak.get("datavalue", {}).get("value", {})
    return v.get("id") if isinstance(v, dict) else None


def lit(text):
    return json.dumps(text, ensure_ascii=False)


def collect(fetcher, seeds):
    """Breadth-first walk up P31/P279; returns {id: entity json}."""
    entities, queue, members = {}, list(seeds), set()
    while queue:
        batch = []
        while queue and len(batch) < 50:
            q = queue.pop(0)
            if q not in entities and q not in batch:
                batch.append(q)
        if not batch:
            continue
        got = fetcher.get(batch)
        for qid, ent in got.items():
            entities[qid] = ent
            for prop in UP:
                for c in truthy(ent.get("claims", {}).get(prop, [])):
                    v = item_value(c)
                    if v and v not in entities:
                        queue.append(v)
            for c in ent.get("claims", {}).get(DISJOINT_UNION, []):
                for qs in c.get("qualifiers", {}).get(LIST_ITEM, []):
                    v = qs.get("datavalue", {}).get("value", {}).get("id")
                    if v:
                        members.add(v)
        for q in batch:
            entities.setdefault(q, None)          # missing entities are remembered as None
        if len(entities) > MAX_ENTITIES:
            raise SystemExit(f"More than {MAX_ENTITIES} entities: check the selection.")
        print(f"  {len(entities)} entities, {len(queue)} queued", file=sys.stderr)
    extra = [m for m in members if m not in entities]
    for i in range(0, len(extra), 50):           # members: labels only, no expansion
        for qid, ent in fetcher.get(extra[i:i + 50]).items():
            entities[qid] = ent
    return {k: v for k, v in entities.items() if v is not None}


def to_turtle(entities):
    out = [PREFIXES]
    for qid in sorted(entities, key=lambda q: int(q[1:])):
        ent = entities[qid]
        s = f"wd:{qid}"
        lines = []
        for lang in LANGS:
            if lang in ent.get("labels", {}):
                lines.append(f"rdfs:label {lit(ent['labels'][lang]['value'])}@{lang}")
            for alias in ent.get("aliases", {}).get(lang, []):
                lines.append(f"skos:altLabel {lit(alias['value'])}@{lang}")
            if lang in ent.get("descriptions", {}):
                lines.append(f"schema:description {lit(ent['descriptions'][lang]['value'])}@{lang}")
        if "lastrevid" in ent:
            lines.append(f'schema:version "{ent["lastrevid"]}"^^xsd:integer')
        for prop in UP:
            for c in truthy(ent.get("claims", {}).get(prop, [])):
                v = item_value(c)
                if v:
                    lines.append(f"wdt:{prop} wd:{v}")
        stmts = []
        for c in ent.get("claims", {}).get(DISJOINT_UNION, []):
            sid = "wds:" + c["id"].replace("$", "-")
            lines.append(f"p:{DISJOINT_UNION} {sid}")
            items = [qs["datavalue"]["value"]["id"] for qs in c.get("qualifiers", {}).get(LIST_ITEM, [])
                     if qs.get("datavalue")]
            parts = [f"wikibase:rank {RANKS.get(c.get('rank'), 'wikibase:NormalRank')}"]
            parts += [f"pq:{LIST_ITEM} wd:{i}" for i in items]
            stmts.append(f"{sid} " + " ;\n    ".join(parts) + " .")
        if lines:
            out.append(f"{s} " + " ;\n    ".join(lines) + " .")
        out.extend(stmts)
    return "\n\n".join(out) + "\n"


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--out", default="build/snapshot")
    ap.add_argument("--fixture", help="JSON file standing in for the Wikidata API (tests)")
    ap.add_argument("--selection", default="selection/*.csv")
    ap.add_argument("--patches", default="patches/*.md")
    args = ap.parse_args()

    seeds = read_selection(args.selection)
    pins = [q for q in read_patch_pins(args.patches) if q not in seeds]
    print(f"{len(seeds)} selected items, {len(pins)} more pinned in patches", file=sys.stderr)
    seeds += pins
    entities = collect(Fetcher(args.fixture), seeds)
    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    (out / "asis.ttl").write_text(to_turtle(entities), encoding="utf-8")
    missing = [q for q in seeds if q not in entities]
    manifest = {
        "created": dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds"),
        "source": "fixture" if args.fixture else API,
        "selected": len(seeds) - len(pins),
        "pinned_in_patches": pins,
        "entities": len(entities),
        "missing_selected": missing,
        "revisions": {q: e.get("lastrevid") for q, e in sorted(entities.items())},
    }
    (out / "manifest.json").write_text(json.dumps(manifest, indent=1), encoding="utf-8")
    print(f"Snapshot: {len(entities)} entities in {out}/asis.ttl"
          + (f"; missing: {', '.join(missing)}" if missing else ""), file=sys.stderr)


if __name__ == "__main__":
    main()
