# What TLC rows at medium constants cost, and which are worth having

> Is it worth doing TLC runs with medium or realistic cfg vars?
> time a few medium rows
> write up the findings in docs when the second batch finishes

(The maintainer's requests of 2026.11.29.)

**2026.11.29** · findings · the timing of 15 scratch TLC rows at constants
larger than the row lists use, not a change to the tree · prepared by
Claude (Claude Code, model `claude-fable-5-2`) at the maintainer's request ·
read against commit `2228189` on `main`: `specs/Constitution.tla` (sha256
`165667093029…`), `specs/Executive.tla` (`8c1d836f4408…`),
`specs/Government.tla` (`36200c8223b9…`), `specs/SenateRules.tla`
(`53c888e97fc1…`), their row lists in `rows/` and their latest results
files in `results/`

---

## 1. Summary

- **Realistic constants are not worth running.** Every safety property is
  proved for every value of the constants the named assumptions admit. A
  larger exhaustive run adds nothing to those claims, and at 100 senators
  TLC would not finish.
- **A few medium rows are worth having**, for the claims only TLC carries:
  the unproved liveness properties, `Government.tla`'s global claims over
  `Reach`, and behaviours that need two things pending at once.
- **Five of them are cheap.** In `Executive.tla` and `SenateRules.tla` a
  second agency or a second bill costs 2.5 to 5 minutes a row here, and
  each held. `Government.tla` with one agency and both amendments
  proposable costs 5 minutes, and held.
- **`Government.tla` is the expensive module.** An agency with a court
  took 23 minutes for `Safety`. Two agencies did not finish in 40 minutes.
  Its medium liveness rows did not finish in 10.
- **`Constitution.tla` does not scale by bills.** A second bill takes
  `Safety` past 13.6 million states without finishing in 10 minutes.
- **Senate size is free in `Constitution.tla`, and under `Mut = "none"`
  it shows nothing new.** Five Representatives and five Senators give
  exactly the baseline's 634,620 states.
- **No row found a counterexample.** Nine of the fifteen finished and
  held. Six were stopped at a cap and are not results.

These are scratch runs. Nothing was written to `results/` or to a row
list, so none of this is evidence in the repository's sense until a row
list carries the rows and `scripts/tlc_rows.py` writes the file.

## 2. Why the question has two answers

The README's words: **checked** is TLC over every reachable state at the
constants of a row; **proved** is TLAPS for every value the assumptions
admit. A larger constant matters only where the claim is checked and not
proved. There are three such places.

- **Liveness.** `PresentedBillsResolve`, `ActingEventuallyEnds`,
  `UnconstitutionalEdgesAreStruck`, `MajorityPrevails` and
  `ReconciliationPrevails` are leads-to properties quantified over bills,
  agencies or edges, and are checked only. Their rows use one agency, one
  court, or one measure of each kind. `Constitution.tla` already has a
  two-bill row (`l-fair-resolve-2bills`, 313,668 states).
- **`Government.tla`'s global claims.** They are stated over `Reach`, and
  only their local forms are proved. The rows use no body, one court, or
  one agency, never an agency and a court together. `Government.cfg`'s
  own constants (two agencies, one court) appear only in a `SIMULATE`
  row, which is a sample.
- **Two things pending at once.** `ASSESSMENT.md` says the findings with
  real content all involve something changing while something else is
  pending. A model with one bill, one case or one agency has few ways to
  reach such a state.

## 3. What was run

Each row is `Mut = "none"`, expected to hold, and changes one dimension
from its module's row-list defaults. Seven baseline rows from the
existing row lists ran beside them, to calibrate the times.

The rows ran with the flags `scripts/tlc_rows.py` uses: the pinned jar
(TLC 2.19, `tools/TLC-PIN` v1.7.4), `-workers 1`, a 2 GB heap,
`-deadlock`, and `-fp 0` for temporal properties. A scratch driver built
each config as that script does and added a wall-clock cap, which the
script does not have. Every baseline reproduced the state count in its
committed results file.

| Module | Row | What is raised | Result | Time | Distinct states |
|---|---|---|---|---|---|
| Constitution | `s-none-safety` (baseline) | | holds | 29 s | 634,620 |
| Constitution | `l-fair-resolve-2bills` (baseline) | | holds | 31 s | 313,668 |
| Constitution | `Safety` | 3 Senators | holds | 38 s | 634,620 |
| Constitution | `Safety` | 5 Representatives, 5 Senators | holds | 66 s | 634,620 |
| Constitution | `Safety` | 2 bills | capped, 10 min | | over 13,605,385 |
| Constitution | `PresentedBillsResolve` | 3 bills | capped, 10 min | | over 4,116,258 |
| Executive | `x-none-safety` (baseline) | | holds | 9 s | 94,248 |
| Executive | `l-live-acting` (baseline) | | holds | 8 s | 31,416 |
| Executive | `Safety` | 2 agencies | holds | 3 min 22 s | 3,593,688 |
| Executive | `ActingEventuallyEnds` | 2 agencies | holds | 4 min 46 s | 1,197,896 |
| SenateRules | `l-fair-reconciliation` (baseline) | | holds | 8 s | 48,400 |
| SenateRules | `Safety` | 9 Senators | holds | 9 s | 93,775 |
| SenateRules | `MajorityPrevails`, `NuclearSpec` | 2 bills | holds | 3 min 54 s | 855,800 |
| SenateRules | `ReconciliationPrevails` | 2 reconciliation bills | holds | 2 min 29 s | 1,210,000 |
| Government | `af-none-safety` (baseline) | | holds | 28 s | 31,840 |
| Government | `l-a-none-struck` (baseline) | | holds | 62 s | 15,936 |
| Government | `Safety` | agency, both amendments proposable | holds | 5 min 9 s | 382,080 |
| Government | `Safety` | agency and court | holds | 23 min 22 s | 1,424,000 |
| Government | `Safety` | 2 agencies | capped, 40 min | | over 2,672,845 |
| Government | `Safety` | `Government.cfg`'s constants | capped, 10 min | | over 1,153,984 |
| Government | `UnconstitutionalEdgesAreStruck` | agency and court | capped, 10 min | | over 151,766 |
| Government | `UnconstitutionalEdgesAreStruck` | 2 agencies | capped, 10 min | | over 99,984 |

A capped row is not a result. TLC had found no error in the states it
had reached, and that is neither a check nor a sample.

## 4. What the numbers say

### 4.1 Executive and SenateRules: affordable, and new

A second agency multiplies `Executive.tla`'s states by 38, and a second
measure multiplies `SenateRules.tla`'s by 18 to 25. All four rows still
finish in under five minutes.

Three of them are liveness rows the row lists do not have:
`ActingEventuallyEnds` with two agencies, `ReconciliationPrevails` with
two reconciliation bills, and `MajorityPrevails` under `NuclearSpec` with
two bills. Each held. These are the rows where a second pending item
could have starved the first, and it did not.

### 4.2 Government: slow per state, and it grows fast

TLC found about 60 to 70 thousand distinct states a minute in the medium
`Safety` rows, against about a million a minute in `Constitution.tla`.
Liveness rows ran at about 10 to 13 thousand a minute.

- **Agency and both amendments:** 12 times the baseline's states, 5
  minutes. This is the one configuration where amendments move text edges
  while a statutory body exists.
- **Agency and court:** 45 times the baseline's states, 23 minutes. It
  held. The row lists have no exhaustive run of the mixed graph.
- **Two agencies:** not finished at 40 minutes, with 987,942 states still
  queued and the queue larger than it was at 10 minutes.
- **`Government.cfg`'s constants:** at 10 minutes the queue was growing
  by about 100 thousand states a minute. An exhaustive run there is not
  in reach with these flags.
- **Medium liveness:** neither row finished in 10 minutes. The agency and
  court row had reached 151,766 states; its `Safety` row, which allows
  one more way of removing the head, has 1,424,000.

### 4.3 Constitution: bills are the costly dimension, members are not

- **Bills.** The baseline has one bill. With two, `Safety` passed 13.6
  million states in 10 minutes with 861,611 queued. Three-bill liveness
  passed 4.1 million; two bills is 313,668.
- **Members.** A vote is a count chosen when the vote is taken, and only
  the flags it raises are stored. So the state count does not depend on
  the size of either House: 634,620 at one member each, at three
  Senators, and at five and five. Time doubles at five and five, because
  each vote has more counts to try.
- **What five members would buy.** At one member, and at three, a
  majority and two-thirds are the same count. At five they are 3 and 4.
  Under `Mut = "none"` that shows nothing, since `Safety` holds either
  way and the theorems already cover every size. It would matter for a
  mutation that lowers two-thirds to a majority. The module has none: its
  threshold mutations drop the threshold altogether.

## 5. Which rows are worth having

| Row | Cost here | Worth adding | Why |
|---|---|---|---|
| Executive `ActingEventuallyEnds`, 2 agencies | 5 min | yes | liveness with two bodies pending |
| SenateRules `ReconciliationPrevails`, 2 bills | 2.5 min | yes | liveness with two measures |
| SenateRules `MajorityPrevails` (nuclear), 2 bills | 4 min | yes | the same |
| Government `Safety`, agency and amendments | 5 min | yes | the `Reach` claims with both kinds of change |
| Executive `Safety`, 2 agencies | 3.5 min | optional | proved; a second route to the invariants |
| Government `Safety`, agency and court | 23 min | scheduled or by hand | the `Reach` claims on the mixed graph; too long per PR |
| Constitution `Safety`, 5 and 5 | 1 min | only with a mutation that lowers a threshold | see 4.3 |
| Government, 2 agencies; `Government.cfg`; medium liveness | not finished | no | out of reach with these flags |
| Constitution, 2-bill `Safety`; 3-bill liveness | not finished | no | size unknown, over 10 minutes |

The first four would add about 16 minutes of TLC on this machine. A
2-CPU CI runner will take longer, by an amount not measured here. They
should be `none` rows only: running the mutation matrix at these sizes
would multiply each by the number of mutations, and the grid is already
what `Elections` spends its 71 minutes on
([`MUTATION-MATRIX-FINDINGS-2026.11.17.md`](MUTATION-MATRIX-FINDINGS-2026.11.17.md)).

Adding them means new rows in three row lists, a regenerated results
file for each, and the README's row counts. None of that is done here.

**Added later on 2026.11.29.** The first four are now rows, under these
names, and each holds with the state count of section 3:

| Row list | Row |
|---|---|
| `rows/Executive-rows.txt` | `l-live-acting-2agencies` |
| `rows/SenateRules-rows.txt` | `l-fair-reconciliation-2bills` |
| `rows/SenateRules-rows.txt` | `l-nuclear-majority-2bills` |
| `rows/Government-rows.txt` | `afp-none-safety` |

The results files of 2026.11.29 for the three modules carry them, and
their proof results files were regenerated to cite those files.

## 6. What was not checked

- **No mutation and no witness** was run at medium constants. Every row
  is `Mut = "none"`.
- **`Judiciary.tla` and `Elections.tla`** were not run. Neither has an
  unproved liveness property, and `Elections` is already the most
  expensive row list.
- **The capped rows' sizes are unknown.** Each count is a lower bound.
- **The times are rough.** Up to five rows ran at once, on an Apple M4
  Pro (12 cores, 24 GB, macOS 26.6.2, OpenJDK 25.0.1). In the first batch
  the machine slept for 15 minutes; the two finished rows that spanned
  the sleep were run again, awake, and those times are the ones given.
  The capped rows' caps are of time awake.
- **Nothing that might make `Government.tla` affordable was tried**: more
  workers, a constraint such as `LawRowsBound`, or a symmetry set.
- **Nothing was run on CI**, and nothing through `scripts/tlc_rows.py`
  itself, though the configs and flags are its own.

## Appendix A. Reproducing the rows

Each module's rows go in a scratch row file under that module's
`# module:` line and a copy of the `# const:` and `# cfg:` lines of its
row list in `rows/`. Run it with
`scripts/tlc_rows.py <file> -j 4 --out <path>`. The script has no cap: a
row marked capped above must be stopped by hand.

Constitution:

    m-safety-3senators  none Spec     INVARIANT Safety HOLDS Persons={h1,s1,s2,s3,p1,p2} Senate={s1,s2,s3}
    m-safety-5-and-5    none Spec     INVARIANT Safety HOLDS Persons={h1,h2,h3,h4,h5,s1,s2,s3,s4,s5,p1,p2} House={h1,h2,h3,h4,h5} Senate={s1,s2,s3,s4,s5}
    m-safety-2bills     none Spec     INVARIANT Safety HOLDS Bills={b1,b2}
    m-live-3bills       none FairSpec PROPERTY  PresentedBillsResolve HOLDS Offices={} Amendments={} SuffrageAmendments={} Bills={b1,b2,b3}

Executive:

    m-safety-2agencies  none Spec     INVARIANT Safety HOLDS Treaties={t1} Agencies={a1,a2}
    m-live-2agencies    none SpecLive PROPERTY  ActingEventuallyEnds HOLDS Agencies={a1,a2}

SenateRules:

    m-safety-9senators  none Spec        INVARIANT Safety HOLDS Senators={s1,s2,s3,s4,s5,s6,s7,s8,s9}
    m-live-nuclear-2law none NuclearSpec PROPERTY  MajorityPrevails HOLDS Legislation={law,law2}
    m-live-2reconcile   none FairSpec    PROPERTY  ReconciliationPrevails HOLDS Reconciliations={rec,rec2}

Government:

    m-safety-agency-amend none Spec     INVARIANT Safety HOLDS Proposable={"XVII","XXV"}
    m-safety-agency-court none Spec     INVARIANT Safety HOLDS Courts={ct1}
    m-safety-2agencies    none Spec     INVARIANT Safety HOLDS Agencies={ag1,ag2}
    m-live-agency-court   none FairSpec PROPERTY  UnconstitutionalEdgesAreStruck HOLDS RemoverOptions={"PresidentForCause"} Courts={ct1}
    m-live-2agencies      none FairSpec PROPERTY  UnconstitutionalEdgesAreStruck HOLDS RemoverOptions={"PresidentForCause"} Agencies={ag1,ag2}

The row at `Government.cfg`'s constants is `s-gov-none-safety` in
`rows/Government-rows.txt` with `SIMULATE` changed to `INVARIANT`,
`NO-ERROR-SAMPLED` to `HOLDS`, and `num`, `depth` and `seed` removed.
