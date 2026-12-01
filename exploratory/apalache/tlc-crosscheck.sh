#!/bin/bash
# Exploratory: TLC on the hand-written fairness in SenateRulesApa.tla, so the Apalache rows
# can be compared with rows/SenateRules-rows.txt. Needs tools/tla2tools.jar (install-tla.sh).
#   exploratory/apalache/tlc-crosscheck.sh
set -eu
here="$(cd "$(dirname "$0")" && pwd)"; root="$here/../.."
work="${WORK:-$(mktemp -d)}"; mkdir -p "$work"
cp "$root/specs/SenateRules.tla" "$here/SenateRulesApa.tla" "$work/"; cd "$work"
run() { # name mut cfg-line...
  name=$1; mut=$2; shift 2
  { echo "SPECIFICATION Spec"; echo "CONSTANTS"; echo "  Mut = \"$mut\""
    echo '  Senators = {"s1","s2","s3","s4","s5","s6","s7"}'
    echo '  Legislation = {"law"}'; echo '  Nominations = {"nom"}'; echo '  Reconciliations = {"rec"}'
    for l in "$@"; do echo "$l"; done; } > "$name.cfg"
  java -XX:+UseParallelGC -jar "$root/tools/tla2tools.jar" -deadlock -workers 1 -fp 0 \
    -metadir "md-$name" -config "$name.cfg" SenateRulesApa.tla > "$name.out" 2>&1 || true
  if grep -q 'No error has been found' "$name.out"; then r=HOLDS
  elif grep -q 'Temporal properties were violated' "$name.out"; then r=COUNTEREXAMPLE
  else r=ERROR; fi
  echo "$name | Mut=$mut | $* | $r"
}
for mut in none M_PREVIOUS_QUESTION M_TIME_LIMIT; do
  run "x-$mut" "$mut" "INVARIANT EnMatches" "PROPERTIES SelfDisabling"
done
run t-fair-majority      none                "PROPERTY A_FairMajority"
run t-pq-majority        M_PREVIOUS_QUESTION "PROPERTY A_FairMajority"
run t-time-majority      M_TIME_LIMIT        "PROPERTY A_FairMajority"
run t-nuclear-majority   none                "PROPERTY A_NuclearMajority"
run t-fair-reconcile     none                "PROPERTY A_FairReconcile"
run t-noclock-reconcile  none                "PROPERTY A_NoClockReconcile"
run t-fair-nobeh         none                "PROPERTY A_FairNoBehaviour"
run t-nuclear-nobeh      none                "PROPERTY A_NuclearNoBehaviour"
