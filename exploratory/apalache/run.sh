#!/bin/bash
# Exploratory: SenateRules liveness rows in Apalache. Not part of CI and not a results file.
#   APALACHE=/path/to/apalache-mc exploratory/apalache/run.sh [row-name ...]
# Works in a scratch directory ($WORK, default a fresh mktemp -d) holding a copy of
# specs/SenateRules.tla with two comment-only type annotations and the wrapper
# SenateRulesApa.tla. Prints one line per row: name | cinit | property | length | exit | seconds.
# Apalache exit codes: OK = no error up to the length; ERROR (12) = counterexample.
set -eu
here="$(cd "$(dirname "$0")" && pwd)"; root="$here/../.."
: "${APALACHE:=apalache-mc}"
work="${WORK:-$(mktemp -d)}"; mkdir -p "$work"
sed 's|^ruleVars == |\\* @type: <<Str -> Str, Str -> Str>>;\nruleVars == |
     s|^flagVars == |\\* @type: <<Bool, Bool, Bool, Bool>>;\nflagVars == |' \
  "$root/specs/SenateRules.tla" > "$work/SenateRules.tla"
cp "$here/SenateRulesApa.tla" "$work/"
cd "$work"

# name cinit property length. Length 13 (three measures) and 7 (one bill): at most 11
# (resp. 5) steps change vars, then the behaviour only stutters.
ROWS="
a-fair-majority      CNone  A_FairMajority       13
a-noclock-reconcile  CNone  A_NoClockReconcile   13
a-fair-nobeh         CNone  A_FairNoBehaviour    13
a-nuclear-nobeh      CNone  A_NuclearNoBehaviour 13
a-fair-reconcile     CNone  A_FairReconcile      13
a-pq-majority        CPQ    A_FairMajority       13
a-time-majority      CTime  A_FairMajority       13
a-nuclear-majority   CNone  A_NuclearMajority    13
a1-fair-majority     C1None A1_FairMajority      7
a1-pq-majority       C1PQ   A1_FairMajority      7
a1-time-majority     C1Time A1_FairMajority      7
a1-nuclear-majority  C1None A1_NuclearMajority   7
"
echo "$ROWS" | while read -r name cinit prop len; do
  [ -n "$name" ] || continue
  if [ $# -gt 0 ]; then case " $* " in *" $name "*) ;; *) continue ;; esac; fi
  start=$(date +%s)
  "$APALACHE" check --cinit="$cinit" --next=NextStutter --temporal="$prop" --length="$len" \
    --out-dir="out-$name" SenateRulesApa.tla > "$name.log" 2>&1 || true
  echo "$name | $cinit | $prop | length $len | $(grep -E '^EXITCODE' "$name.log") | $(( $(date +%s) - start ))s"
done
