#!/usr/bin/env python3
"""List the statements that differ between the as-is and to-be snapshots.

Usage:
  python scripts/diff.py --asis build/snapshot/asis.ttl --tobe build/tobe.ttl
"""
import argparse
import csv
import os
from pathlib import Path

from pyoxigraph import NamedNode, RdfFormat, Store

ASIS, TOBE = NamedNode("https://example.org/graph/asis"), NamedNode("https://example.org/graph/tobe")
DIFF = """PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>
SELECT ?change ?s ?sLabel ?p ?o ?oLabel WHERE {
  { GRAPH <%(a)s> { ?s ?p ?o } FILTER NOT EXISTS { GRAPH <%(b)s> { ?s ?p ?o } } BIND("removed" AS ?change) }
  UNION
  { GRAPH <%(b)s> { ?s ?p ?o } FILTER NOT EXISTS { GRAPH <%(a)s> { ?s ?p ?o } } BIND("added" AS ?change) }
  OPTIONAL { GRAPH <%(a)s> { ?s rdfs:label ?sEn FILTER(LANG(?sEn) = "en") } }
  OPTIONAL { GRAPH <%(a)s> { ?s rdfs:label ?sIt FILTER(LANG(?sIt) = "it") } }
  OPTIONAL { GRAPH <%(a)s> { ?o rdfs:label ?oEn FILTER(LANG(?oEn) = "en") } }
  OPTIONAL { GRAPH <%(a)s> { ?o rdfs:label ?oIt FILTER(LANG(?oIt) = "it") } }
  BIND (COALESCE(?sEn, ?sIt) AS ?sLabel)
  BIND (COALESCE(?oEn, ?oIt) AS ?oLabel)
} ORDER BY ?change ?s""" % {"a": ASIS.value, "b": TOBE.value}


def short(term):
    v = term.value if term is not None else ""
    for prefix, short_ in (("http://www.wikidata.org/entity/", "wd:"),
                           ("http://www.wikidata.org/prop/direct/", "wdt:")):
        if v.startswith(prefix):
            return short_ + v[len(prefix):]
    return v


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--asis", required=True)
    ap.add_argument("--tobe", required=True)
    ap.add_argument("--reports", default="reports")
    args = ap.parse_args()

    store = Store()
    store.load(path=args.asis, format=RdfFormat.TURTLE, to_graph=ASIS)
    store.load(path=args.tobe, format=RdfFormat.TURTLE, to_graph=TOBE)
    rows = []
    for sol in store.query(DIFF):
        rows.append([sol["change"].value, short(sol["s"]), sol["sLabel"].value if sol["sLabel"] else "",
                     short(sol["p"]), short(sol["o"]), sol["oLabel"].value if sol["oLabel"] else ""])
    rep = Path(args.reports)
    rep.mkdir(parents=True, exist_ok=True)
    with open(rep / "diff.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["change", "subject", "subject label", "property", "object", "object label"])
        w.writerows(rows)
    lines = ["## Diff (as-is → to-be)", ""]
    if rows:
        lines += ["| Change | Subject | Property | Object |", "|---|---|---|---|"]
        lines += [f"| {c} | {s} {sl} | {p} | {o} {ol} |" for c, s, sl, p, o, ol in rows[:50]]
        if len(rows) > 50:
            lines.append(f"\n…and {len(rows) - 50} more (see diff.csv).")
    else:
        lines.append("No differences.")
    text = "\n".join(lines) + "\n"
    (rep / "summary-diff.md").write_text(text, encoding="utf-8")
    if os.environ.get("GITHUB_STEP_SUMMARY"):
        with open(os.environ["GITHUB_STEP_SUMMARY"], "a", encoding="utf-8") as f:
            f.write(text + "\n")


if __name__ == "__main__":
    main()
