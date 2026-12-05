# Is `NPVIC.tla`'s `Appoint` the `Appoint` of `Elections.tla`?

> The module stands alone and does not extend Elections.tla, which is
> cited by digest and frozen; a later refinement would show that every
> Appoint here is an Appoint there.

(`specs/NPVIC.tla`, header, lines 15–17.)

**2026.12.04** · findings · step 1b of the composition plan, a spike ·
`specs/NPVICToElections.tla` and its seven TLC rows
(`results/NPVICToElections-results-2026.12.04.txt`); no proof ·
prepared by Claude at the maintainer's request · `specs/NPVIC.tla` and
`specs/Elections.tla` are instantiated and not edited

---

## 1. Summary

- **As written, the sentence is false for any State with more than one
  elector (§2).** `NPVIC.tla` appoints a State's electors in one step.
  `Elections.tla` appoints one elector per step. A refinement mapping
  allows one step or none.
- **What does hold is a block (§2).** An `Appoint(s)` step does what one
  `Elections` `Appoint` for each of the State's seats would do, taken
  together.
- **Whether even that is an appointment "on election day" depends on a
  choice the mapping has to make, and it is the compact's own legal
  question (§3).** Read by the calendar, a compact appointment is what
  `Elections.tla` calls a late one.
- **Recommendation: do not write the refinement (§4).** Correct the
  sentence in `NPVIC.tla`'s header when that module is next changed, and
  decide §3 as a question about the two modules, not about a mapping.

Only the appointment is mapped. `NPVIC.tla` also has the electors' vote,
the count and the next term, and none of that is compared with
`Elections.tla` here.

---

## 2. One step there is several here

```tla
\* NPVIC.tla                      \* Elections.tla
Appoint(s) ==                     Appoint(e, c) ==
  ...                               ...
  appt' = [appt EXCEPT ![s] = ...]  pledge' = [pledge EXCEPT ![e] = c]
```

With electors as the seats and an elector's pledge as the slate the
elector's State appointed:

| Row | Constants | Property | Verdict |
|---|---|---|---|
| `s-onestep` | two States, one seat each | `OneStepA`: an `Appoint(s)` step is one `E!Appoint(e, c)` | HOLDS, 3,377 states |
| `a-onestep` | a State of two seats and one of one | the same | COUNTEREXAMPLE |
| `a-block-a` | the same | `BlockA`: the step does what an `E!Appoint` for each seat would | HOLDS, 4,275 states |

`BlockA` says: the appointment is open, each of the State's seats is
unfilled and may be filled, and afterwards each is pledged to the one
slate. That is the conjunction of the guards and effects of the
single-seat steps. It is not a step of `Elections.tla`'s `Next`.

To make it a refinement, one of three things would have to give:

1. `Elections.tla` gets an action that fills several seats at once: a
   successor module.
2. The mapping module adds a stuttering variable to `NPVIC.tla`'s spec,
   so that one `Appoint(s)` is followed by enough silent steps. This is
   sound, and it is a good deal of machinery to show what `BlockA`
   already says.
3. The theorem assumes every State has one seat. That is no State.

---

## 3. Is a compact appointment made on election day?

`Elections.tla`'s `Appoint` requires its stage to be `"Appointing"`, which
is election day, and sets `lateAppointment` otherwise. Its mutation
`M_FAILED_CHOICE` (3 U.S.C. §2 as it stood until 2022) lets a State
appoint afterwards, and breaks `AppointedOnElectionDay`.

`NPVIC.tla` appoints at stage `"determine"`: after its `ElectionDay`,
after the day by which counts are stated (`TheDay`), and after each
member's official has added up the national total (`Determine`). The
slate a member appoints is not known until then.

| Reading | `NPVIC`'s `"determine"` is `Elections`' | Row | Verdict |
|---|---|---|---|
| A | `"Appointing"` | `a-block-a`: `BlockA` | HOLDS |
| B, the calendar | `"Voting"`: election day ended when `NPVIC`'s did | `a-block-b`: `BlockB` | COUNTEREXAMPLE: the appointment is closed |
| F, the calendar with `M_FAILED_CHOICE` | `"Voting"` | `a-block-f`: `BlockF` | HOLDS |
| F | | `a-late-f`: `Elections`' `AppointedOnElectionDay` | COUNTEREXAMPLE |

Reading A makes the sentence true by deciding that the compact's
appointment is on election day. Reading B says it is not an
`Elections.tla` appointment at all. Reading F says it is one that
`Elections.tla` allows only under the law as it stood before 2022.

TLC cannot choose among them; each is a way of lining up two calendars.
The legal position that would support A is that a State's electors are
appointed on election day by the votes cast then, and that everything
after is ascertainment. `Elections.tla` has no ascertainment step: its
`Appoint` is the popular election and its result at once. `NPVIC.tla` has
the pieces (`ElectionDay`, `StateCount`, `TheDay`, `Determine`), and its
`Appoint` comes last. So the two modules mean different things by the
same action name, and no mapping of states repairs that: at `NPVIC`'s
`ElectionDay` the slate a member will appoint is not yet a function of the
state.

Neither module is wrong by its own header. Neither module says which of
A, B or F it intends about the other.

---

## 4. Options

| Option | Costs | Gets |
|---|---|---|
| **1. Stop here** (recommended) | this document; one sentence of `NPVIC.tla`'s header to correct when the module next changes | the relation stated accurately: a block, under a stated reading of the calendar |
| 2. Decide §3, then split `Elections.tla`'s `Appoint` into the election and its ascertainment | a successor to `Elections.tla` (929 lines, 1,524 of proof, 579 rows) | the two modules agreeing on what an appointment is; then a mapping is possible |
| 3. Refinement with a stuttering variable, under reading A | a mapping of all 27 of `Elections.tla`'s variables and a proof | a theorem whose content is the choice of reading A |

Option 3 proves the least for the most. Option 2 is real work on the
model and should be chosen for its own sake, if at all, not to make a
mapping go through.

---

## 5. What was not checked

- Anything after the appointment: the electors' vote, objections, the
  count, the contingent election and the term.
- `Elections.tla`'s other guards on an elector (`MayBeElector`) beyond
  the trivial case: the mapping gives it no officers.
- More than two States, or a State without a popular election.
- The constants' assumptions under the substitution. They are not proved
  here, as they are for `SenateRulesToConstitution.tla`.

---

## Appendix. Reproducing

```bash
uv run python scripts/tlc_rows.py rows/NPVICToElections-rows.txt -j 4   # about ten seconds
```

The module uses a parameterized instance, `E(mut, stg, late) == INSTANCE
Elections WITH ...`, so that the three readings share one substitution.
TLC accepts it. Whether the pinned prover does was not tried.

---

**Corrected 2026.12.05**: the line numbers of the opening quotation. The
same day two sentences of the spike's header were reworded, and its rows
run again with the same verdicts and counts; the newest file in
`results/` is the one to read.
