"""Shared helpers: selection annotations, stores, rule headers, patch files."""
import csv
import glob
import json
import re
from pathlib import Path

import yaml
from pyoxigraph import DefaultGraph, RdfFormat, Store

SAC = "https://github.com/gbergamin/sa-test-cycle/vocab#"
WD = "http://www.wikidata.org/entity/"
FIELDS = {"label": "recordedLabel", "declared_class": "declaredClass", "verdict": "verdict",
          "category": "category", "mixed": "mixed", "note": "note", "case": "case",
          "source": "source", "found_by": "foundBy", "assessed_by": "assessedBy"}


def selection_turtle(pattern="selection/*.csv"):
    """Our annotations on the selected items, as Turtle (prefix sac:).

    Kept apart from the snapshot: the snapshot says what Wikidata says,
    the annotations say what we say about it."""
    lines = [f"@prefix sac: <{SAC}> .", f"@prefix wd: <{WD}> ."]
    for path in sorted(glob.glob(pattern)):
        source = Path(path).name
        with open(path, newline="", encoding="utf-8") as f:
            for row in csv.DictReader(f):
                q = (row.get("qid") or "").strip()
                if not q.startswith("Q"):
                    continue
                parts = ["sac:selected true", f"sac:selectionFile {json.dumps(source)}"]
                for col, prop in FIELDS.items():
                    v = (row.get(col) or "").strip()
                    if v:
                        parts.append(f"sac:{prop} {json.dumps(v, ensure_ascii=False)}")
                lines.append(f"wd:{q} " + " ;\n    ".join(parts) + " .")
    return "\n".join(lines) + "\n"


def new_store(*turtle_files, extra_turtle=None):
    store = Store()
    for path in turtle_files:
        store.load(path=str(path), format=RdfFormat.TURTLE, to_graph=DefaultGraph())
    if extra_turtle:
        store.load(extra_turtle.encode("utf-8"), format=RdfFormat.TURTLE, to_graph=DefaultGraph())
    return store


def dump_turtle(store, path):
    store.dump(str(path), format=RdfFormat.TURTLE, from_graph=DefaultGraph())


def rule_header(path):
    """Reads '# key: value' lines at the top of a rule file."""
    meta = {}
    for line in Path(path).read_text(encoding="utf-8").splitlines():
        m = re.match(r"#\s*(\w[\w-]*):\s*(.*)", line)
        if m:
            meta[m.group(1)] = m.group(2).strip()
        elif line.strip() and not line.startswith("#"):
            break
    meta.setdefault("severity", "report")
    meta.setdefault("title", Path(path).stem)
    return meta


def query_rows(store, sparql):
    """Runs a SELECT query; returns (variables, rows as lists of strings)."""
    result = store.query(sparql)
    names = [v.value for v in result.variables]
    rows = []
    for sol in result:
        rows.append(["" if sol[n] is None else sol[n].value for n in names])
    return names, rows


def read_patch(path):
    """A patch is an OKF Markdown note: YAML front matter + a ```sparql block (the change)."""
    text = Path(path).read_text(encoding="utf-8")
    m = re.match(r"^---\n(.*?)\n---\n(.*)$", text, re.S)
    if not m:
        raise ValueError(f"{path}: no YAML front matter")
    meta = yaml.safe_load(m.group(1)) or {}
    body = m.group(2)
    code = re.search(r"```sparql\n(.*?)```", body, re.S)
    if not code:
        raise ValueError(f"{path}: no ```sparql block")
    meta["change"] = code.group(1)
    meta["path"] = str(path)
    return meta
