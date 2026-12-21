#!/usr/bin/env python3
"""Apply the patches in patches/ to the as-is snapshot, giving the to-be snapshot.

Each patch is checked first against the snapshot ("pinned" references):
  - revision not pinned (null)           -> applied, with a warning;
  - revision unchanged                   -> applied;
  - revision changed, label and description unchanged
                                         -> applied, noted for review;
  - label or description changed         -> NOT applied, flagged for review;
  - item missing from the snapshot       -> NOT applied, flagged.
Patches with status "rejected" are skipped.

Usage:
  python scripts/apply_patches.py --asis build/snapshot/asis.ttl --out build/tobe.ttl \
      --report reports/patches.md
"""
import argparse
import glob
import sys
from pathlib import Path

from common import dump_turtle, new_store, query_rows, read_patch

WD = "http://www.wikidata.org/entity/"


def snapshot_facts(store, qid):
    q = f"""PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#> PREFIX schema: <http://schema.org/>
    SELECT ?rev ?labelEn ?labelIt ?desc WHERE {{
      OPTIONAL {{ <{WD}{qid}> schema:version ?rev }}
      OPTIONAL {{ <{WD}{qid}> rdfs:label ?labelEn FILTER(LANG(?labelEn) = "en") }}
      OPTIONAL {{ <{WD}{qid}> rdfs:label ?labelIt FILTER(LANG(?labelIt) = "it") }}
      OPTIONAL {{ <{WD}{qid}> schema:description ?desc FILTER(LANG(?desc) = "en") }}
    }}"""
    _, rows = query_rows(store, q)
    rev, en, it, desc = rows[0] if rows else ("", "", "", "")
    if not (rev or en or it):
        return None
    return {"revision": int(rev) if rev else None, "labels": {en, it} - {""}, "description": desc}


def check_pins(store, patch):
    """Returns (apply: bool, notes: list of str)."""
    notes, apply = [], True
    for pin in patch.get("pinned") or []:
        qid = pin.get("item")
        facts = snapshot_facts(store, qid)
        if facts is None:
            return False, [f"{qid} is not in the snapshot"]
        label, desc, rev = pin.get("label"), pin.get("description"), pin.get("revision")
        changed = []
        if label and label not in facts["labels"]:
            changed.append(f"label now {sorted(facts['labels'])}")
        if desc and desc.strip() != facts["description"]:
            changed.append(f"description now \"{facts['description']}\"")
        if changed:
            apply = False
            notes.append(f"{qid}: " + "; ".join(changed) + " -> review")
        elif rev is None:
            notes.append(f"{qid}: revision not pinned (snapshot has {facts['revision']})")
        elif rev != facts["revision"]:
            notes.append(f"{qid}: revision {rev} -> {facts['revision']}, label and description unchanged")
    return apply, notes


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--asis", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--patches", default="patches/*.md")
    ap.add_argument("--report", default="reports/patches.md")
    args = ap.parse_args()

    store = new_store(args.asis)
    lines = ["## Patches", "", "| Patch | Status | Applied | Notes |", "|---|---|---|---|"]
    for path in sorted(glob.glob(args.patches)):
        if Path(path).name.lower() in ("readme.md", "index.md"):
            continue
        patch = read_patch(path)
        pid, status = patch.get("id", Path(path).stem), patch.get("status", "proposed")
        if status == "rejected":
            lines.append(f"| {pid} | {status} | no | rejected |")
            continue
        ok, notes = check_pins(store, patch)
        if ok:
            store.update(patch["change"])
        lines.append(f"| {pid} | {status} | {'yes' if ok else '**no**'} | {'<br>'.join(notes) or ''} |")
        print(f"{pid}: {'applied' if ok else 'NOT applied'}" + (f" ({'; '.join(notes)})" if notes else ""),
              file=sys.stderr)
    Path(args.out).parent.mkdir(parents=True, exist_ok=True)
    dump_turtle(store, args.out)
    Path(args.report).parent.mkdir(parents=True, exist_ok=True)
    Path(args.report).write_text("\n".join(lines) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
