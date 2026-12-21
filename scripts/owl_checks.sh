#!/usr/bin/env bash
# Export each snapshot to OWL and ask ROBOT (HermiT) which classes are unsatisfiable, and why.
# Report-only: the unsatisfiable classes come from Wikidata's hierarchy.
# Usage: scripts/owl_checks.sh build/snapshot/asis.ttl [build/tobe.ttl]
# ROBOT is run as $ROBOT (default: java -jar robot.jar).
set -euo pipefail
ROBOT=${ROBOT:-"java -jar robot.jar"}
mkdir -p build/owl reports/owl
summary="reports/summary-owl.md"
printf '## OWL export and reasoner (ROBOT, HermiT)\n\n| Snapshot | Classes | Disjointness axioms | Unsatisfiable classes |\n|---|---|---|---|\n' > "$summary"
for snap in "$@"; do
  name=$(basename "$snap" .ttl)
  info=$(python3 scripts/export_owl.py --snapshot "$snap" --out "build/owl/$name.owl")
  classes=$(echo "$info" | sed -E 's/.*: ([0-9]+) classes.*/\1/')
  axioms=$(echo "$info" | sed -E 's/.*, ([0-9]+) disjointness.*/\1/')
  $ROBOT explain --input "build/owl/$name.owl" --reasoner HermiT --mode unsatisfiability \
    --unsatisfiable all --explanation "reports/owl/unsatisfiable-$name.md" || true
  unsat=$(grep -c 'SubClassOf \[Nothing\]' "reports/owl/unsatisfiable-$name.md" || true)
  echo "| $name | $classes | $axioms | $unsat |" >> "$summary"
  echo "$name: $classes classes, $axioms disjointness axioms, $unsat unsatisfiable"
done
echo -e "\nExplanations: \`reports/owl/unsatisfiable-*.md\`." >> "$summary"
if [ -n "${GITHUB_STEP_SUMMARY:-}" ]; then cat "$summary" >> "$GITHUB_STEP_SUMMARY"; fi
