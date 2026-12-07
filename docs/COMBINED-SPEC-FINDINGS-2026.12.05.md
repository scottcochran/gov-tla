# The three modules run together, and what proving them in company showed

**2026.12.05** · findings · follows `docs/COMBINED-SPEC-PLAN-2026.12.05.md` ·
`specs/Executive_A1.tla` (successor of `Executive.tla`), `specs/Combined.tla`
and their proof modules, each with a row list and results files dated
2026.12.05 · prepared by Claude at the maintainer's request ·
`Constitution.tla`, `Executive.tla`, `Judiciary.tla` and `OfficeRules.tla`
are instantiated or copied and not edited

---

## 1. Summary

- **`Executive.tla` has a successor that fixes three things the
  combination exposed (§2).** An incumbent can be re-elected, a Vice
  President can leave office, and impeachment no longer waits for an
  earlier trial to end. Checked and proved.
- **The three modules now run as one (§3).** `Combined.tla` instances
  `Constitution.tla`, `Executive_A1.tla` and `Judiciary.tla` over one
  President, one Vice President, one set of impeached and disqualified
  persons and one session of Congress.
- **Every safety property of every module is proved again, of the
  combined behaviour (§4).** 43 properties, each under the mutations that
  break it. The combination refines none of the three modules, so their
  own proofs did not already say this.
- **Four properties lean on another module's guard (§5).** The proofs
  name which.
- **The kernel's four office rules are proved over every office of all
  three at once (§6).** That the combination *refines* the kernel is
  checked by TLC and not proved.
- **Convicting separately breaks all four safeties (§7).** Convicting
  jointly hides two single-module mutations (§8).
- **Three things about the prover cost most of the time (§9).**

| Module | TLC rows | Obligations | Flip tests |
|---|---|---|---|
| `Executive_A1.tla` | 213, all as expected | 817, all proved | 3, all as required |
| `Combined.tla` | 55, all as expected | 1,692, all proved | 3, all as required |

The plan recommended against a successor module (its D7) and against
proving the modules in company (its D8). Both were done, at the
maintainer's instruction ("fix executive, prove the modules").

---

## 2. `Executive_A1.tla`

`Executive.tla` is frozen. `Executive_A1.tla` is a copy with three
changes, each for a finding of the plan.

| Plan | Fault in `Executive.tla` | Change | New witness (must be violated) |
|---|---|---|---|
| F3 | `Elect` asked that the person hold no office, and the Presidency is an office: no incumbent was ever re-elected | `Electable(p)`: not disqualified, not a member, in no *agency* office. The elected offices no longer bar election | `NeverReelected` |
| F1 | No step vacated the Vice Presidency | `VicePresidentVacates` | `NeverVPVacates`, `NeverActingVPVacates` |
| F4 | `Impeach` asked that no one await trial; the other two modules do not | The guard is gone | `NeverTwoTrials` |

All four witnesses are violated, so each new behaviour is reachable.

One modelling choice needs saying. When a Vice President who is acting as
President leaves, `VicePresidentVacates` sets `inability` back to
`"None"`: the executive power returns to the President. That keeps
`OneExecutive` true, and it is not what the text provides. The text's
answer is the succession statute (3 U.S.C. §19), which no module here
has. The plan's F1 is closed as a fault of `Executive.tla` in
combination; it stays open as a gap in what is modelled.

`Executive_A1_proof.tla` is `Executive_proof.tla` with one case added to
four lemmas and `Electable` in place of the old guard at `Elect`. No
invariant changed.

`ExecutiveToOfficeRules.tla` still reads `Executive.tla`. The successor is
not mapped to the kernel on its own; it reaches the kernel through
`Combined.tla` (§6).

---

## 3. `Combined.tla`

The shared variables are `president`, `vicePresident`, `impeached`,
`disqualified` and `inSession`. Every other variable belongs to one
module.

- **Joined steps.** Where two modules each have the step, the combined
  step is both at once: election, a President or Vice President leaving,
  adjournment, convening, conviction and acquittal.
- **Steps alone.** Everything else is one module's step with the others'
  variables unchanged.
- **Impeachment** is one module's step. The other two see `impeached`
  grow by one person and nothing else.
- **`ConfirmVP`** (Amend. XXV §2) is `Constitution.tla`'s alone;
  `Executive_A1.tla` has no such step and sees the Vice Presidency filled.

Its own mutation is `M_SEPARATE_TRIALS`: each module convicts alone.
Three more remove one guard in every module that states it
(`M_INCOMPAT`, `M_DQ`, `M_SAME_PERSON`). Each module's own mutations pass
through.

**It refines none of the three.** Rows `CRefines`, `XRefines` and
`JRefines` are each violated: every module takes another's impeachment
for a step it has not got. This is the plan's F2, now a row.

---

## 4. Each module's properties, proved in company

A module's own proof is of its own `Spec`, in which it alone writes the
shared variables. In `Combined.tla` the others write them too. So
`Combined_proof.tla` proves each property again, of the combined `Spec`.

The work is not done twice. The three proof modules are instanced, and
the argument has three layers:

1. **Step lemmas.** Every combined step is, for each module, one of: that
   module's own step or a stutter of its variables; another module's
   impeachment; and, for `Executive_A1.tla` only, `ConfirmVP`. This needs
   `Mut # M_SEPARATE_TRIALS`.
2. **Invariants in company.** Each invariant of each module's proof is
   kept by a combined step. Where the step is the module's own, its
   existing step lemma is cited. Where it is foreign, a short frame
   argument is given.
3. **Theorems**, from the initial state, layer 2 and the module's own
   "invariant implies property" lemma.

| | Properties proved in company |
|---|---|
| `Constitution.tla` | 13 |
| `Executive_A1.tla` | 12 |
| `Judiciary.tla` | 18 |

Each theorem carries the module's own mutation hypotheses, so it covers
the single-module mutations as well as the unmutated case. Three further
theorems give each module's whole `Safety` unmutated.

---

## 5. Where one module leans on another

Most properties need nothing from the other modules: a foreign step
changes nothing they read. Four do. For these the proof assumes the other
module's guard is in place, and the theorem says so in its hypotheses.

| Property | Leans on | Why |
|---|---|---|
| `Constitution.tla` `CongressNotImpeachable` | `Executive_A1.tla` and `Judiciary.tla` barring members from office | Those modules impeach only their own officers. If a member could be an agency head or a judge, impeaching him there would impeach a member |
| `Executive_A1.tla` `OneExecutive` | `Constitution.tla` keeping President and Vice President two people | `ConfirmVP` seats the Vice President; `Executive_A1.tla` never checks who |
| `Executive_A1.tla` `Incompatibility` | `Constitution.tla` barring members from nomination | The same step |
| `Executive_A1.tla` `Disqualification` | `Constitution.tla`'s two-person rule and its re-check at confirmation | The same step |

`Judiciary.tla` leans on nobody, and nobody's property but
`CongressNotImpeachable` leans on it.

These are the cross-branch dependencies the separate proofs could not
show. Each is a hypothesis in a proved theorem, not a row.

---

## 6. The kernel over every office

`K` is `OfficeRules.tla` read over the union of the three mappings: the
two elected offices, `Constitution.tla`'s appointed offices, each
agency's head, inferior and acting officer, every judgeship and the
office of Chief Justice.

- **`KSafety` is proved** (`KSafeAlways`, unmutated). No member of either
  House holds any of these offices, no one disqualified holds one, and no
  member is impeached. It follows from the three modules' `Safety`: a
  holder of any office in the union is an officeholder of one of the
  three, the Chief Justice because `ChiefJusticeSits` puts him on a bench.
- **`KRefines` is checked only.** That every combined behaviour is a
  behaviour of `OfficeRules.tla` holds at the rows' constants (468,276
  states unmutated). It is not proved. The plan's step 2 would have proved
  it; the proof here took the other route, through the modules'
  properties, because that route also answers "prove the modules".

So the statement "the three branches agree on the office rules" now has a
proof for safety and a check for refinement.

---

## 7. Convicting separately

Under `M_SEPARATE_TRIALS` one module convicts and the others do not move.
All four safeties break:

| Property | Verdict |
|---|---|
| `KSafety`, `KRefines` | violated |
| `XSafety`, `JSafety` | violated |
| `CSafety` | violated. Expected to hold; it does not |

The surprise is `Constitution.tla`. A person convicted and disqualified
as a judge stays Vice President, and `Constitution.tla`'s
`Disqualification` reads `disqualified`, which the other module has just
written. So the joint conviction is not a convenience of the model. It is
what makes "removed from office" mean every office.

---

## 8. Joining hides two mutations

Two single-module mutations break their module's refinement of the
kernel when it runs alone (the `...ToOfficeRules` rows) and do not break
it here:

| Mutation | Alone | In company | Why |
|---|---|---|---|
| `Constitution.tla` `M_NO_REMOVAL` (a conviction may leave the convicted in office) | breaks its refinement of the kernel | `KRefines` holds | Conviction is joint, and `Executive_A1.tla`'s half removes the same person from the same elected office |
| `Judiciary.tla` `M_NOIMPEACH` (the Senate convicts with no impeachment) | breaks its refinement of the kernel | `KRefines` holds | The joint conviction also asks the other two modules, which still require an impeachment |

Neither is a fault. Both say the combined model is stricter than each
part, and that a mutation row in one module is not evidence about the
combination. The first is at the base constants, which give
`Constitution.tla` no appointed office of its own; with one office
(row `o-noremoval`) `M_NO_REMOVAL` does break `KRefines`, because the
convicted officer then stays in an office only `Constitution.tla` holds.
`M_NOIMPEACH` has no such row.

---

## 9. The prover

Three things, in the order they cost time. None changes what is claimed.

1. **Two names for one thing.** `tlapm` reads `C!Next` (the instance in
   `Combined.tla`) and `CP!Next` (the instanced proof module's copy) as
   different symbols. Bridge lemmas prove them equal by expanding every
   definition on both sides, down to `Cardinality`.
2. **An instanced lemma is usable only with its module's assumptions.**
   Citing `CP!NextTypeOK` alone proves nothing. Citing it with a lemma
   that discharges `Constitution_proof.tla`'s `ASSUME`s from
   `Combined.tla`'s does. This is the sound reading (an instanced theorem
   holds where the instanced assumptions do), and a deliberately wrong
   citation was tried and fails.
3. **Two steps passed in a working run and failed in a clean one** on a
   loaded machine. Each was split into a step that says what changed and
   a step that concludes from it. The results file is from a clean run.

`Combined_proof.tla` was generated by a script and is kept by hand from
here; its `DEF` lists are each definition's closure, which is why they
are long.

---

## 10. Status of the evidence

| Evidence | Status |
|---|---|
| `results/Executive_A1-results-2026.12.05.txt` | 213 rows, all as expected |
| `results/Executive_A1-proof-results-2026.12.05.txt` | 817 obligations, all proved |
| `results/Combined-results-2026.12.06b.txt` | 55 rows, all as expected |
| `results/Combined-proof-results-2026.12.07.txt` | 1,692 obligations, all proved |
| Flip tests, `Executive_A1_proof.tla` | 3 run, all as required |
| Flip tests, `Combined_proof.tla` | 3 run, all as required |

**Rows of `Combined.tla`** (base constants: 468,276 states unmutated).

- `KRefines`, `KSafety`, `CSafety`, `XSafety` and `JSafety` hold
  unmutated. `CRefines`, `XRefines` and `JRefines` are violated.
- `M_SEPARATE_TRIALS` breaks all four safeties and `KRefines` (§7).
  `M_INCOMPAT` and `M_DQ` break `KSafety` and `KRefines`.
  `M_SAME_PERSON` keeps both and breaks `XSafety` and `CSafety`.
- Of the twelve single-module mutations run against `KRefines`,
  `M_VP_RECHECK` and `M_BLOUNT` break it and ten keep it. Eight of the
  ten mutate a rule the kernel does not have; `M_NO_REMOVAL` and
  `M_NOIMPEACH` are the two of §8.
- With one appointed office and no agency (214,074 states): `KRefines`
  and `KSafety` hold; `M_CONSENT_RECHECK` and `M_NO_REMOVAL` break
  `KRefines`; `M_PRO_FORMA` keeps it.
- All fifteen witnesses are reached, among them a person in two branches,
  a judge who is President, an agency head who is Vice President, two
  trials open at once, and trials of officers of different modules open
  together.
- `NeverConvictsBoth` holds, unmutated and under `M_SAME_PERSON`: one
  person holding both elected offices is never convicted. The two
  modules disagree on who succeeds, so the joint step is never enabled.
  This is the plan's F6, now a row. It is a gap in the model, not a rule.

Three expectations in the row list were wrong when first written and
were corrected from a dry run before the results file was generated:
`CSafety` under `M_SEPARATE_TRIALS` (§7), and `M_NO_REMOVAL` and
`M_NOIMPEACH` at the base constants (§8).

The one-office rows were first written with the agency kept. Each then
explored about five million states (`KSafety` held there, 5,059,572
states, in a dry run), and the list could not finish in one run. They
now drop the agency. No committed row has an appointed office and an
agency together.

**Flip tests.** A flip turns one `Mut # "M_X"` hypothesis into
`Mut = "M_X"` and requires the proof to fail in a statement that carried
it.

- `Executive_A1_proof.tla`: `M_SAMEPERSON`, `M_PLACEMEN` and `M_DISQUAL`,
  each as required.
- `Combined_proof.tla`: three run, each as required. `M_SEPARATE_TRIALS`
  (94 hypotheses) fails in the three step lemmas `StepC`, `StepX` and
  `StepJ`, on which everything else rests. `M_INCOMPAT` (8) fails in
  `C_IncompatPW`, `C_CongressNotImpeachable` and `J_InvCongress`.
  `M_DQ` (2) fails in `C_DisqPW`. Each also fails in the `Mut = "none"`
  corollaries, as any flip does.

Flip tests print a line and write no file, as for every module here.

---

## 11. Not done

- **`KRefines` is not proved** (§6).
- **Nothing is proved under `M_SEPARATE_TRIALS`.** It breaks the step
  lemmas, and the rows say it breaks the properties.
- **`Executive_A1.tla` is not mapped to `OfficeRules.tla` on its own**
  (§2).
- **The plan's F5 is unchanged.** "No other office" is still per module:
  an agency head can be confirmed Vice President and stay head, and a
  judge can be elected President. The kernel allows both.
- **No succession statute** (§2).
- **`Elections.tla`, `SenateRules.tla` and `NPVIC.tla` are not in the
  combination.** Election is one step.
- **No liveness** is stated for the combination.
- **The rows' constants are small**: one Representative, one Senator, two
  eligible persons, one agency, one court of one seat, and no bills,
  amendments, treaties or cases. The proofs do not depend on them; the
  refinement check and the witnesses do.
- **`README.md` lists the two modules but has no section for either**,
  as it has for the others.
- **Most mutations of the three modules have no flip test here**, and
  the one-office rows have no agency (§10).
