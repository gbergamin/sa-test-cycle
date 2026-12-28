#!/usr/bin/env bash
# Run the whole cycle on your own computer (Linux, WSL2, macOS), then explore it with Oxigraph.
#
#   bash scripts/local.sh setup          once: Python environment, Oxigraph, ROBOT (Java needed)
#   bash scripts/local.sh fetch [TAG]    download a snapshot release (default: the latest)
#   bash scripts/local.sh check          patches -> to-be, diff, rules, OWL + reasoner -> reports/
#   bash scripts/local.sh load           build the Oxigraph databases in db/
#   bash scripts/local.sh serve [asis|tobe|both]   open http://localhost:7878 (asis), :7879 (tobe), :7880 (both)
#   bash scripts/local.sh query FILE.rq [asis|tobe|both]   run a query, print CSV
#   bash scripts/local.sh all [TAG]      fetch + check + load
set -euo pipefail
cd "$(dirname "$0")/.."

REPO="gbergamin/sa-test-cycle"
ROBOT_VERSION="1.9.11"
VENV=".venv"
G="https://example.org/graph"

py()  { "$VENV/bin/python" "$@"; }
need_venv() { [ -x "$VENV/bin/python" ] || { echo "Run first: bash scripts/local.sh setup"; exit 1; }; }
oxi() { "$VENV/bin/oxigraph" "$@"; }

setup() {
  command -v python3 >/dev/null || { echo "Python 3 is needed (Ubuntu/WSL2: sudo apt install python3 python3-venv)"; exit 1; }
  [ -d "$VENV" ] || python3 -m venv "$VENV"
  "$VENV/bin/pip" install -q --upgrade pip
  "$VENV/bin/pip" install -q -r requirements.txt oxigraph
  if [ ! -f robot.jar ]; then
    echo "Downloading ROBOT $ROBOT_VERSION…"
    curl -sSL -o robot.jar "https://github.com/ontodev/robot/releases/download/v${ROBOT_VERSION}/robot.jar"
  fi
  if command -v java >/dev/null; then echo "Java: $(java -version 2>&1 | grep -i version | head -1)"
  else echo "Java not found: the reasoner step will be skipped (Ubuntu/WSL2: sudo apt install default-jre)"; fi
  echo "Ready. Next: bash scripts/local.sh all"
}

fetch() {
  local tag="${1:-}"
  if [ -z "$tag" ]; then
    tag=$(curl -s "https://api.github.com/repos/$REPO/releases" | python3 -c '
import json, sys
tags = [r["tag_name"] for r in json.load(sys.stdin) if r["tag_name"].startswith("snapshot-")]
print(sorted(tags)[-1] if tags else "")')
  fi
  [ -n "$tag" ] || { echo "No snapshot release found."; exit 1; }
  mkdir -p build/snapshot
  for f in asis.ttl manifest.json; do
    curl -sSL -o "build/snapshot/$f" "https://github.com/$REPO/releases/download/$tag/$f"
  done
  echo "$tag" > build/snapshot/TAG
  echo "Snapshot $tag in build/snapshot/ ($(wc -c < build/snapshot/asis.ttl) bytes)"
}

check() {
  need_venv
  [ -f build/snapshot/asis.ttl ] || fetch
  rm -rf reports && mkdir -p reports
  py scripts/apply_patches.py --asis build/snapshot/asis.ttl --out build/tobe.ttl --report reports/patches.md
  py scripts/diff.py --asis build/snapshot/asis.ttl --tobe build/tobe.ttl
  set +e; py scripts/run_rules.py --asis build/snapshot/asis.ttl --tobe build/tobe.ttl; rules=$?; set -e
  if command -v java >/dev/null && [ -f robot.jar ]; then
    PATH="$PWD/$VENV/bin:$PATH" ROBOT="java -jar robot.jar" bash scripts/owl_checks.sh build/snapshot/asis.ttl build/tobe.ttl \
      2>&1 | grep -v -i -E 'java_tool|_java_options' || true
  else
    echo "(reasoner skipped: Java or robot.jar missing)"
  fi
  { echo "# Report — snapshot $(cat build/snapshot/TAG 2>/dev/null || echo '?')"; echo
    cat reports/patches.md; echo; cat reports/summary-diff.md; echo; cat reports/summary-rules.md; echo
    [ -f reports/summary-owl.md ] && cat reports/summary-owl.md; } > reports/summary.md
  echo; echo "Report: reports/summary.md (CSV per rule in reports/rules/, explanations in reports/owl/)"
  [ $rules -eq 0 ] || echo "Note: a blocking rule has violations on the to-be snapshot (see reports/summary.md)."
}

load() {
  need_venv
  [ -f build/tobe.ttl ] || check
  py -c 'import sys; sys.path.insert(0, "scripts"); from common import selection_turtle; open("build/selection.ttl", "w", encoding="utf-8").write(selection_turtle())'
  rm -rf db && mkdir -p db
  for s in asis tobe; do
    f=build/snapshot/asis.ttl; [ $s = tobe ] && f=build/tobe.ttl
    oxi load --location "db/$s" --file "$f" 2>/dev/null
    oxi load --location "db/$s" --file build/selection.ttl 2>/dev/null
    oxi load --location db/both --file "$f" --graph "$G/$s" 2>/dev/null
  done
  oxi load --location db/both --file build/selection.ttl --graph "$G/selection" 2>/dev/null
  echo "Databases: db/asis, db/tobe (snapshot + our annotations), db/both (named graphs $G/asis, $G/tobe, $G/selection)"
}

serve() {
  need_venv
  local which="${1:-asis}" port=7878
  [ "$which" = tobe ] && port=7879; [ "$which" = both ] && port=7880
  [ -d "db/$which" ] || load
  echo "Open http://localhost:$port  (Ctrl+C to stop)"
  oxi serve --location "db/$which" --bind "localhost:$port"
}

query() {
  need_venv
  local file="$1" which="${2:-asis}"
  [ -d "db/$which" ] || load
  oxi query --location "db/$which" --query-file "$file" --results-format csv
}

case "${1:-help}" in
  setup) setup ;;
  fetch) fetch "${2:-}" ;;
  check) check ;;
  load)  load ;;
  serve) serve "${2:-asis}" ;;
  query) query "$2" "${3:-asis}" ;;
  all)   fetch "${2:-}"; check; load ;;
  *) sed -n '2,11p' "$0" ;;
esac
