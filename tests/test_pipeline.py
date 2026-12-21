"""Offline tests: the whole cycle on a small hand-made fixture (no network)."""
import csv
import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
FIX = ROOT / "tests" / "fixtures"
sys.path.insert(0, str(ROOT / "scripts"))


def run(*args):
    subprocess.run([sys.executable, *args], cwd=ROOT, check=False, capture_output=True, text=True)


def rows(path):
    with open(path, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def build(tmp):
    snap = tmp / "snapshot"
    run("scripts/snapshot.py", "--fixture", str(FIX / "entities.json"), "--selection", str(FIX / "selection.csv"),
        "--patches", str(FIX / "patches" / "*.md"), "--out", str(snap))
    run("scripts/apply_patches.py", "--asis", str(snap / "asis.ttl"), "--out", str(tmp / "tobe.ttl"),
        "--patches", str(FIX / "patches" / "*.md"), "--report", str(tmp / "reports" / "patches.md"))
    run("scripts/run_rules.py", "--asis", str(snap / "asis.ttl"), "--tobe", str(tmp / "tobe.ttl"),
        "--selection", str(FIX / "selection.csv"), "--reports", str(tmp / "reports"))
    run("scripts/diff.py", "--asis", str(snap / "asis.ttl"), "--tobe", str(tmp / "tobe.ttl"),
        "--reports", str(tmp / "reports"))
    return snap, tmp / "reports"


def test_snapshot_follows_hierarchy_and_pins(tmp_path):
    snap, _ = build(tmp_path)
    manifest = json.loads((snap / "manifest.json").read_text())
    assert manifest["pinned_in_patches"] == ["Q117283698"]
    ttl = (snap / "asis.ttl").read_text()
    assert "wd:Q6423319" in ttl                      # KOS reached from the selection
    assert "pq:P11260 wd:Q141183644" in ttl          # disjoint union kept with its members


def test_deprecated_statements_are_ignored(tmp_path):
    snap, _ = build(tmp_path)
    from common import new_store, query_rows
    store = new_store(snap / "asis.ttl")
    _, r = query_rows(store, "SELECT * WHERE { <http://www.wikidata.org/entity/Q17152639> "
                             "<http://www.wikidata.org/prop/direct/P279> "
                             "<http://www.wikidata.org/entity/Q141642605> }")
    assert r == []


def test_patch_fixes_isolated_item_and_diff_shows_it(tmp_path):
    _, reports = build(tmp_path)
    assert len(rows(reports / "rules" / "2-isolated-selected-items.as-is.csv")) == 1
    assert len(rows(reports / "rules" / "2-isolated-selected-items.to-be.csv")) == 0
    diff = rows(reports / "diff.csv")
    assert [(d["change"], d["subject"], d["object"]) for d in diff] == [("added", "wd:Q3991915", "wd:Q117283698")]


def test_report_rules_find_known_cases(tmp_path):
    _, reports = build(tmp_path)
    disjoint = rows(reports / "rules" / "3-disjoint-union-violations.as-is.csv")
    assert {d["entity"] for d in disjoint} == {"http://www.wikidata.org/entity/Q7211"}   # taxonomy
    registers = rows(reports / "rules" / "4-registers-under-kos.as-is.csv")
    assert {r["item"] for r in registers} == {"http://www.wikidata.org/entity/Q17000999"}


def test_pin_mismatch_blocks_patch(tmp_path):
    from common import new_store
    from apply_patches import check_pins
    snap, _ = build(tmp_path)
    store = new_store(snap / "asis.ttl")
    ok, notes = check_pins(store, {"pinned": [{"item": "Q117283698", "label": "something else"}]})
    assert not ok and "review" in notes[0]


def test_owl_export(tmp_path):
    from export_owl import export
    snap, _ = build(tmp_path)
    graph, n_classes, n_unions, n_ind = export(str(snap / "asis.ttl"))
    assert n_unions == 1 and n_ind == 0 and n_classes > 10


def test_wrong_qid_is_caught_by_label_rule(tmp_path):
    """A QID that exists but points to another item (e.g. mistyped, or suggested by an LLM)."""
    snap, _ = build(tmp_path)
    sel = tmp_path / "selection.csv"
    sel.write_text("qid,label\nQ2352616,register\nQ19386377,register\n", encoding="utf-8")
    run("scripts/run_rules.py", "--asis", str(snap / "asis.ttl"), "--selection", str(sel),
        "--reports", str(tmp_path / "rep5"))
    wrong = rows(tmp_path / "rep5" / "rules" / "5-selected-labels-match.as-is.csv")
    assert [w["item"] for w in wrong] == ["http://www.wikidata.org/entity/Q2352616"]   # that is "catalog"
