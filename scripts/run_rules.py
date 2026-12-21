#!/usr/bin/env python3
"""Run every rule in rules/ on the as-is and to-be snapshots.

A rule is a SPARQL SELECT query: each result row is a violation. Its header says
its severity:
  block  -> the run fails if the TO-BE snapshot has violations
            (our proposal must be clean; Wikidata as-is may not be);
  report -> violations are listed, the run does not fail.

Writes one CSV per rule and snapshot in reports/rules/, and a summary table
(reports/summary-rules.md), also added to the GitHub job summary when present.

Usage:
  python scripts/run_rules.py --asis build/snapshot/asis.ttl --tobe build/tobe.ttl
"""
import argparse
import csv
import glob
import os
import sys
from pathlib import Path

from common import new_store, query_rows, rule_header, selection_turtle


def run(store, rule_path, out_csv):
    names, rows = query_rows(store, Path(rule_path).read_text(encoding="utf-8"))
    out_csv.parent.mkdir(parents=True, exist_ok=True)
    with open(out_csv, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(names)
        w.writerows(rows)
    return len(rows)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--asis", required=True)
    ap.add_argument("--tobe")
    ap.add_argument("--rules", default="rules/*.rq")
    ap.add_argument("--selection", default="selection/*.csv")
    ap.add_argument("--reports", default="reports")
    args = ap.parse_args()

    notes = selection_turtle(args.selection)
    stores = {"as-is": new_store(args.asis, extra_turtle=notes)}
    if args.tobe:
        stores["to-be"] = new_store(args.tobe, extra_turtle=notes)

    reports = Path(args.reports)
    lines = ["## Rules", "", "| Rule | Severity | " + " | ".join(stores) + " | Result |",
             "|---|---|" + "---|" * len(stores) + "---|"]
    failed = []
    for rule in sorted(glob.glob(args.rules)):
        meta, stem = rule_header(rule), Path(rule).stem
        counts = {name: run(store, rule, reports / "rules" / f"{stem}.{name}.csv")
                  for name, store in stores.items()}
        decisive = counts.get("to-be", counts["as-is"])
        if meta["severity"] == "block" and decisive > 0:
            result = "✗ fails"
            failed.append(stem)
        elif decisive > 0:
            result = "reported"
        else:
            result = "✓"
        lines.append(f"| {stem}<br><sub>{meta['title']}</sub> | {meta['severity']} | "
                     + " | ".join(str(counts[n]) for n in stores) + f" | {result} |")
        print(f"{result:9} {stem}: " + ", ".join(f"{n} {c}" for n, c in counts.items()), file=sys.stderr)

    text = "\n".join(lines) + "\n"
    (reports / "summary-rules.md").write_text(text, encoding="utf-8")
    if os.environ.get("GITHUB_STEP_SUMMARY"):
        with open(os.environ["GITHUB_STEP_SUMMARY"], "a", encoding="utf-8") as f:
            f.write(text + "\n")
    if failed:
        print(f"Blocking rules with violations: {', '.join(failed)}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
