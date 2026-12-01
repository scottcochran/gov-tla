# Apalache on SenateRules liveness (exploratory)

A trial of Apalache's bounded liveness checking on the filibuster rows of `specs/SenateRules.tla`,
run 2026.11.30. Nothing here is a results file, nothing is run by CI, and `specs/SenateRules.tla`
is unchanged. The checked results remain the TLC rows in `results/`.

- Apalache 0.63.0, `apalache.tgz` sha256 `0d135c7a5756a0bb47174a6767ca05dbebbc6ad3e2254f0f19fa574ea86d4da8`
- `specs/SenateRules.tla` sha256 `53c888e97fc16c7f11e6d4243dc15692496bb6ead9abad4d3de3e08f5cc15e81`
- TLC for the cross-check: the jar in `tools/TLC-PIN`
- 4 cores, 15 GB; up to four rows ran at once, so the times are rough

## Files

- `SenateRulesApa.tla`: typed constants and variables, `INSTANCE SenateRules`, fairness written by hand,
  the liveness rows as single temporal formulas.
- `run.sh`: makes an annotated copy of the module in a scratch directory and runs the Apalache rows.
- `tlc-crosscheck.sh`: TLC on the hand-written fairness.

## What had to change

1. **Fairness.** Apalache refuses `WF_`: "Handling fairness is not supported yet!". Each
   `WF_vars(A(m))` is replaced by `[]<>~En(m)`, where `En(m)` is the action's guard. The two are
   equivalent when `En(m) = ENABLED <<A(m)>>_vars` and every `A(m)` step makes `En(m)` false.
   TLC checks both conditions (`EnMatches`, `SelfDisabling`). The equivalence itself is a pencil
   argument: TLC "cannot handle the temporal formula" `WF <=> []<>~En`.
2. **Type annotations.** `ruleVars` and `flagVars` each need a `@type` comment, or the type checker
   cannot tell a tuple from a sequence. The comments would change the module's digest, so `run.sh`
   adds them to a copy.
3. **Quantifiers.** A temporal operator under `\A m \in Measures` fails with "SubstRule: Variable m
   is not assigned a value". The properties are written out per measure by name.
4. **Stuttering.** `--next=NextStutter` (`Next \/ UNCHANGED vars`): the filibuster counterexample is a
   stutter loop, and Apalache finds only loops made of next-state steps.

## What "no error" means

Apalache searches for looping counterexamples up to `--length`. In this module at most 11 steps
change `vars` with three measures (3 each, and 2 threshold changes), and at most 5 with one bill;
after that a behaviour only stutters. Lengths 13 and 7 were chosen to cover that. The bound is an
argument, not something a tool checked.

## Apalache rows

Seven Senators throughout. Rows `a-`: one bill, one nomination, one reconciliation bill, length 13.
Rows `a1-`: one bill only, length 7.

| Row | Constants | Property | TLC row it mirrors | Expected | Apalache | Time |
|---|---|---|---|---|---|---|
| a-fair-majority | Mut=none | A_FairMajority | l-fair-majority | COUNTEREXAMPLE | counterexample | 27s |
| a-noclock-reconcile | Mut=none | A_NoClockReconcile | l-noclock-reconciliation | COUNTEREXAMPLE | counterexample | 25s |
| a-fair-nobeh | Mut=none | A_FairNoBehaviour | l-fair-nobehaviour | COUNTEREXAMPLE | counterexample | 22s |
| a-nuclear-nobeh | Mut=none | A_NuclearNoBehaviour | l-nuclear-nobehaviour | COUNTEREXAMPLE | counterexample | 23s |
| a-fair-reconcile | Mut=none | A_FairReconcile | l-fair-reconciliation | HOLDS | no error to length 13 | 5099s |
| a-pq-majority | Mut=M_PREVIOUS_QUESTION | A_FairMajority | l-pq-majority | HOLDS | NOT FINISHED, stopped at step 9 after about 85 min | |
| a-time-majority | Mut=M_TIME_LIMIT | A_FairMajority | l-time-majority | HOLDS | NOT FINISHED, stopped at step 9 after about 85 min | |
| a-nuclear-majority | Mut=none | A_NuclearMajority | l-nuclear-majority | HOLDS | NOT FINISHED, stopped at step 9 after about 85 min | |
| a1-fair-majority | Mut=none | A1_FairMajority | (none) | COUNTEREXAMPLE | counterexample | 24s |
| a1-pq-majority | Mut=M_PREVIOUS_QUESTION | A1_FairMajority | (none) | HOLDS | no error to length 7 | 37s |
| a1-time-majority | Mut=M_TIME_LIMIT | A1_FairMajority | (none) | HOLDS | no error to length 7 | 41s |
| a1-nuclear-majority | Mut=none | A1_NuclearMajority | (none) | HOLDS | no error to length 7 | 40s |

The a-fair-majority trace: the nomination is taken up with 4 of 7 in support, the bill with 3, and
the behaviour then stutters with both in debate under three-fifths cloture. The a-noclock-reconcile
trace: the reconciliation bill is taken up with 4 of 7 and stays in debate. The other
counterexample traces were not read.

A bounded safety run (`--inv=Safety --length=14`, no stuttering) was also started and stopped
unfinished at step 12 after about 10 minutes. TLC does that row over 48400 states in seconds.

## TLC cross-check (output of `tlc-crosscheck.sh`)

```
x-none | Mut=none | INVARIANT EnMatches PROPERTIES SelfDisabling | HOLDS
x-M_PREVIOUS_QUESTION | Mut=M_PREVIOUS_QUESTION | INVARIANT EnMatches PROPERTIES SelfDisabling | HOLDS
x-M_TIME_LIMIT | Mut=M_TIME_LIMIT | INVARIANT EnMatches PROPERTIES SelfDisabling | HOLDS
t-fair-majority | Mut=none | PROPERTY A_FairMajority | COUNTEREXAMPLE
t-pq-majority | Mut=M_PREVIOUS_QUESTION | PROPERTY A_FairMajority | HOLDS
t-time-majority | Mut=M_TIME_LIMIT | PROPERTY A_FairMajority | HOLDS
t-nuclear-majority | Mut=none | PROPERTY A_NuclearMajority | HOLDS
t-fair-reconcile | Mut=none | PROPERTY A_FairReconcile | HOLDS
t-noclock-reconcile | Mut=none | PROPERTY A_NoClockReconcile | COUNTEREXAMPLE
t-fair-nobeh | Mut=none | PROPERTY A_FairNoBehaviour | COUNTEREXAMPLE
t-nuclear-nobeh | Mut=none | PROPERTY A_NuclearNoBehaviour | COUNTEREXAMPLE
```

The eight `t-` rows give the verdicts the corresponding `l-` rows have in
`results/SenateRules-results-2026.11.29.txt`.

## Not tried

Other SMT encodings (`--smt-encoding=arrays`), replacing `Cardinality(Senators)` by a constant,
five Senators, two bills, and any module other than SenateRules.
