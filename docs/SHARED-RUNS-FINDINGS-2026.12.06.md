# Rows that differ only in the property now share one TLC run

> We need to reduce the runtime of the TLC. Look at
> MUTATION-MATRIX-FINDINGS-2026.11.17.md.

(The maintainer's request of 2026.12.06.)

**2026.12.06** · findings · a change to `scripts/tlc_rows.py` and a run of
every row list against its committed results file · prepared by Claude at
the maintainer's request · read against commit `8c3d1a0` on branch
`ccr-63c6b1b1-1b4b7l`, pinned TLC (`tools/TLC-PIN`)

---

## 1. What changed

`scripts/tlc_rows.py` used to launch TLC once per row. It now launches TLC
once per group of rows that can be checked together, and writes the same
results file.

Two rows are in one group when all of these hold:

- both are `INVARIANT` rows, or both are `PROPERTY` rows;
- both are expected to hold;
- they have the same mutation, the same spec, the same constants and the
  same options, apart from the expected state count.

The group's run names every row's property in one config. If TLC reports
that everything holds, each row gets `HOLDS` and the run's state count, and
each row's recorded count is checked as before. If the run reports
anything else, the runner discards it and runs each row of the group
alone, so a failure is still pinned to its own row.

Rows expected to end in a counterexample or a deadlock always run alone,
because TLC stops at the first violation. `--no-share` runs every row
alone, as before.

This is the change §6 of
[`MUTATION-MATRIX-FINDINGS-2026.11.17.md`](MUTATION-MATRIX-FINDINGS-2026.11.17.md)
describes: one launch per block of the matrix, with a fallback. No row
list, spec, proof or results file was changed.

## 2. What was checked

Every row list was run with `-j 4 --out` to a scratch path, and the output
was compared with the newest committed results file by
`scripts/compare_results.py tlc`. All 17 lists reproduce their committed
file but for the date: the same rows, verdicts and state counts.

The fallback was checked separately on `OfficeRules`: with one expectation
deliberately made wrong in a scratch copy, only that row was reported as
not as expected.

## 3. Launches and times

"Launches" is the number of TLC runs the list needs with sharing; without
sharing it equals the row count. "Here" is the wall time of the validation
run in §2, at `-j 4` on a four-core container. "CI before" is the duration
of the most recent successful `tlc (<list>)` job on GitHub before this
change, at `-j 2`, including the job's setup.

| List | Rows | Launches | Here | CI before |
|---|---:|---:|---:|---:|
| `Combined` | 55 | 50 | 49 min 2 s | 50 min 43 s |
| `GovernmentNorms` | 162 | 38 | 33 min 52 s | 43 min 36 s |
| `Executive_A1` | 213 | 76 | 16 min 30 s | 23 min 46 s |
| `Government` | 566 | 86 | 7 min 38 s | 25 min 44 s |
| `Executive` | 209 | 72 | 7 min 34 s | 16 min 19 s |
| `Elections` | 579 | 124 | 6 min 32 s | 25 min 19 s |
| `SenateRules` | 53 | 32 | 6 min 1 s | 5 min 55 s |
| `Judiciary` | 451 | 226 | 5 min 6 s | 10 min 44 s |
| `NPVIC` | 117 | 38 | 2 min 49 s | 17 min 32 s |
| `SenateRulesToConstitution` | 19 | 10 | 2 min 42 s | 4 min 8 s |
| `Constitution` | 302 | 109 | 2 min 17 s | 7 min 13 s |
| `OfficeRules` | 38 | 20 | 11 s | 45 s |
| `OfficeRulesToGovernment` | 24 | 17 | 10 s | 36 s |
| `ConstitutionToOfficeRules` | 14 | 14 | 16 s | 37 s |
| `JudiciaryToOfficeRules` | 9 | 9 | 10 s | 28 s |
| `ExecutiveToOfficeRules` | 8 | 8 | 13 s | 27 s |
| `NPVICToElections` | 7 | 6 | 5 s | 22 s |
| **Total** | **2,826** | **935** | **141 min** | **234 min** |

The two time columns are not a like-for-like comparison. They differ in
machine, in `-j`, and in whether setup is counted. The launch counts are
exact; the saving in CI will be known when CI runs this branch.

## 4. Where the time still goes

Sharing removes launches, so it helps lists made of many small rows that
hold: `Government`, `Elections`, `NPVIC`, `Constitution`.

It does little for lists dominated by a few long rows:

- **`Combined`.** Most long rows have a different mutation each, so they
  cannot share. Measured on the unmutated spec: one invariant takes 3 min
  53 s, four invariants in one run 4 min 38 s, and adding the `PROPERTY
  KRefines` check brings the run to 10 min 10 s.
- **`GovernmentNorms`.** One liveness row, `l-a-off-struck`, ran alone for
  more than 20 minutes after the other 161 rows had finished.
- **`SenateRules`.** No measurable change.

## 5. What was not done

- The Elections row `c-cfg-safety` (2.06 million states, and proved) is
  still in the list. §8 of the matrix findings suggests dropping it; that
  is the maintainer's decision.
- `INVARIANT` and `PROPERTY` rows are never mixed in one run. The runner
  passes `-fp 0` on `PROPERTY` rows only, and every results file says so;
  mixing them would make that statement false.
- Nothing was done about the long rows in §4.
- No run was made with `--no-share` on this machine; the "before" figures
  are CI's.
- CI's `-j 2` and its time limits in `.github/workflows/checks.yml` are
  unchanged.
