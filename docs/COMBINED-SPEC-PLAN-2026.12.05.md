# Plan: the combined spec

**2026.12.05** · plan · written for the maintainer's review before any of
it is done · follows `docs/COMPOSITION-PLAN-2026.12.04.md` §10.3 and
`docs/ASSESSMENT.md` ("What would settle it", item 2) · drafted by Claude
against commit `d582acd` on `main`

**What was done (2026.12.06).** Stages 1 and 2 were carried out, and so
were two things this plan recommended against (D7, a successor of
`Executive.tla`; D8, proving the modules in company). The outcome is in
[`COMBINED-SPEC-FINDINGS-2026.12.05.md`](COMBINED-SPEC-FINDINGS-2026.12.05.md).
The plan below is as first written.

---

## 1. Goal

`Constitution.tla`, `Executive.tla` and `Judiciary.tla` each refine
`OfficeRules.tla` alone. Nothing interleaves their steps: a judge who is
also an agency head, convicted by the Senate, is not a behaviour of any
module here.

This plan writes one module, `Combined.tla` (name open), in which the
three run over shared state, and then does three things with it:

1. **Checks it** with TLC: the kernel's rules across every office at once,
   each module's own properties in company, and witnesses.
2. **Proves** that it refines `OfficeRules.tla` over the offices of all
   three modules together.
3. **Records** which of each module's proved properties survive the other
   two modules' steps, and which do not.

No existing module, proof module, row list or results file is edited.

---

## 2. What a scratch run already shows

I wrote the design of §4 as a scratch module and ran it with the pinned
jar, to find out whether the plan is feasible before proposing it. These
are **scratch runs, not rows**: no results file, `-workers 2`, and the
module is not in the tree. Each becomes a row in step 1.

Constants: four persons (one Representative, one Senator, two eligible to
be President), one agency under one charter, one court of one seat, and no
bills, amendments, cases, treaties or `Constitution.tla` offices. War,
pardons and treaties were left out of `Next`. 794,932 distinct states,
about a minute and a half on four cores.

| Checked | Verdict | Meaning |
|---|---|---|
| `K!Spec`, the kernel over every office of all three | holds | the combination refines `OfficeRules.tla` |
| `K!Safety` | holds | the four office rules hold across branches |
| the same with each module convicting alone | violated | joining the conviction is what the rules rest on |
| `Constitution.tla`'s `Safety`, all thirteen | holds | |
| `Judiciary.tla`'s `Safety`, all eighteen | holds | |
| `Executive.tla`'s `Safety` but for `OneExecutive` | holds | |
| `Executive.tla`'s `OneExecutive` | **violated** | F1 below |
| `C!Spec`, `X!Spec`, `J!Spec`, each as a property | violated, all three | F2: the combination refines none of the three |
| no incumbent President is ever re-elected | **holds** | F3 |
| one person in two branches; a judge elected President; an agency head who is Vice President; two persons awaiting trial | each reachable | F4, F5 |
| with one person in both elected offices, no step convicts them | holds | F6 |

So the design parses, the state space is small enough, the main theorem
is true at these constants, and five findings are already in hand.

---

## 3. Decisions for the reviewer

Each has a recommendation, and the plan assumes it.

| # | Decision | Recommendation | Why |
|---|---|---|---|
| D1 | How is the combined spec built? | **By `INSTANCE` of the three frozen modules over shared variables.** Its `Next` is made of their actions, verbatim | Every guard and mutation comes along unrewritten. A hand-written fourth statement of the rules would have no checked relation to the three. |
| D2 | Which variables are shared? | `president`, `vicePresident`, `impeached`, `disqualified`, `inSession` | The first four are the kernel's subject. The two modules with sessions set `inSession` the same way. |
| D3 | How are steps joined? | **A step that several modules have is taken by all of them at once; a step one module has is taken alone** (§4.2) | It is the only rule under which a conviction removes from every office. The scratch mutation shows it is load-bearing. |
| D4 | How is `Impeach` joined? | **Alone, by whichever module knows the person as an officer** | Each module's guard asks that the person hold one of *its* offices. Joined, only a person holding office in all three could be impeached. |
| D5 | What is the main theorem? | **`Spec => K!Spec`**, into the kernel | `Spec => C!Spec` and its two siblings are false (F2). The kernel was designed to be this module's state. |
| D6 | One `Mut` or three? | **One**, with a table from each of its values to a mutation of each instance | The method runs one mutation at a time. The same guard is stated three times (`M_INCOMPAT`, `M_PLACEMEN`, `M_INCOMPAT`), and removing it everywhere is one mutation. |
| D7 | What happens to a module property that breaks in company? | **A `COUNTEREXAMPLE` row and a paragraph in the findings doc.** No successor module in this plan | As the composition plan's D8. A successor of `Executive.tla` is its own decision (§8). |
| D8 | Are the modules' surviving properties proved again? | **No. Checked only**, except what the kernel theorem needs | Forty-odd properties, each needing a lemma per foreign step. §7 says what it would take. |
| D9 | `Constitution.tla`'s own `Offices`? | **Empty in the base rows; one office in a second profile** | `Executive.tla` and `Judiciary.tla` supply offices in detail. One generic office keeps recess appointments and the consent re-check in play. |
| D10 | Is every action of every module in `Next`? | **Yes.** Bills, amendments, cases and treaties are switched off by constants in the rows; war and pardons by a `CONSTRAINT` | The module is then the whole of the three, and a later profile can turn a machine on without a new module. |

---

## 4. The module

### 4.1 State and instances

`Combined.tla` declares the five shared variables once and each module's
other variables under their own names. Two names collide and are renamed
here: `nominee` (`cNominee`, `jNominee`) and `Mut`.

```tla
C == INSTANCE Constitution WITH Mut <- CMut, nominee <- cNominee
X == INSTANCE Executive    WITH Mut <- XMut
J == INSTANCE Judiciary    WITH Mut <- JMut, nominee <- jNominee

Init == C!Init /\ X!Init /\ J!Init
```

`CMut`, `XMut` and `JMut` are definitions over this module's one `Mut`
(D6). About forty variables and 250 lines.

### 4.2 The steps

| Step | Taken by | Note |
|---|---|---|
| `Elect(p, v)` | `C` and `X` together | |
| `PresidentVacates` | `C` and `X` together | |
| `Convict(p, dq)` | all three together | each removes `p` from its own offices; the votes are quantified separately |
| `Acquit(p)` | all three together | |
| `Adjourn`, `Convene` | `C` and `X` together | `X!ConveneByPresident` joins `C!Convene` |
| `Impeach(p)` | one of the three, alone | D4 |
| `VicePresidentVacates`, `NominateVP`, `ConfirmVP`, `RejectVP` | `C` alone | `Executive.tla` has no such step |
| everything else | its module alone | |

"Alone" means the other modules' own variables are unchanged. A joined
step is the conjunction of the frozen actions, so where two modules
disagree on the next value of a shared variable the step is simply not
enabled. That is why every joined step needs a witness that it happens.

### 4.3 Mutations and witnesses

- **Its own mutation:** `M_SEPARATE_TRIALS`, each module convicts alone.
  It must break `KRefines` and `KSafety`.
- **The modules' mutations**, through the table: the three guards stated
  in more than one module, removed everywhere at once (incompatibility,
  disqualification, two persons for two elected offices); and each
  single-module mutation the three mapping row lists already run.
- **Witnesses**, each to be violated: one for each joined step; one person
  in two branches; a judge elected President; two trials at once; a
  nominee in one module convicted through another.

---

## 5. Step 1: the module and its rows (TLC only)

Deliverables: `specs/Combined.tla`, `rows/Combined-rows.txt`, a results
file, a line in `PROOF-GAPS.txt` until step 2 lands, the README row, and
`docs/COMBINED-SPEC-FINDINGS-<date>.md`.

Rows, roughly sixty:

- `KRefines` and `KSafety`: hold unmutated.
- `M_SEPARATE_TRIALS`: breaks both.
- Each mutation of a guard the kernel has: breaks `KRefines`. Each of a
  rule it lacks: does not. The expectations are the three mapping row
  lists', and any that differs in company is a finding.
- `C!Spec`, `X!Spec`, `J!Spec`: three rows, each `COUNTEREXAMPLE` (F2).
- Each conjunct of each module's `Safety`, one row each, forty-three in
  all. Expected: all hold but `OneExecutive`.
- The witnesses of §4.3.
- The rows that record F3 and F6, which are expected to hold.
- A second profile with one `Constitution.tla` office (D9), for
  `KRefines`, `KSafety` and the witnesses only.

---

## 6. Step 2: the combination refines the kernel, proved

`specs/Combined_proof.tla` proves

```tla
THEOREM CombinedRefinesOfficeRules ==
    ASSUME Mut \notin {...the mutations TLC shows break it...}
    PROVE  Spec => K!Spec
```

and the kernel's four properties follow from `OfficeRules_proof.tla`'s
theorems through the instance.

- **The mapping** is the union of the three mappings' `holdsBar` and
  `pendingBar`; `impeached` and `disqualified` are themselves.
- **The invariant** is what the three mapping proofs each carry, now over
  the combined `Next`: whoever holds any office is neither in Congress nor
  disqualified, and no nominee sits in Congress. `Executive_proof.tla`
  proves its half for `Executive.tla`'s steps only, so it is proved again
  here against the other modules' steps.
- **Size.** The three mapping proofs are 921 obligations together. Expect
  between 1,000 and 1,500, about the size of `Constitution_proof.tla`.
- **Flip tests** on each hypothesis, and on `M_SEPARATE_TRIALS`.

### Gates, before the full proof

1. `Init => K!Init`, and the joined `Convict` as one step lemma, through
   three instances in the pinned `tlapm`. If definitions under three
   substitutions do not expand, step 2 stops at "checked".
2. One lemma of `Executive_proof.tla` cited through an instance of the
   proof module. If that works, each module's own step lemmas can be
   reused and the estimate falls by perhaps half. If not, they are
   re-argued, as the mapping proofs did.

---

## 7. Step 3: what each module's proofs still mean in company

Each module's proof is of `Spec => []P` for that module's `Spec`. In the
combination the other modules write the shared variables, so those
theorems do not carry over (F2). What can be said is rely and guarantee:

- For each module, write down in the findings doc the **foreign steps** it
  sees: which shared variables another module changes, and how. From
  §4.2 the list is short. `Judiciary.tla` sees persons who are not judges
  impeached. `Constitution.tla` sees the same for persons it does not
  know. `Executive.tla` sees that, and the Vice Presidency vacated and
  filled.
- The forty-three rows of step 1 say which properties are stable under
  those steps at the rows' constants. That is the deliverable: **checked,
  and labelled as checked**.
- Proving stability is one lemma per property per foreign step. It is not
  in this plan (D8). The findings doc should name the properties worth it,
  which will be those that read a shared variable.

---

## 8. Findings

Confirmed in scratch (§2), to be confirmed as rows:

- **F1. A Vice President acting as President can leave, and nobody then
  holds the executive power.** `Executive.tla` has no step that vacates
  the Vice Presidency, and `OneExecutive` says an acting President
  exists. `Constitution.tla`'s `VicePresidentVacates` takes that step
  while `inability` is set. Three steps: elect, declare inability, the
  Vice President leaves. The text's answer is the succession statute,
  which no module here has.
- **F2. Each module is closed.** Each assumes it alone writes `impeached`,
  `disqualified` and the two elected offices. So the combination refines
  none of them, and the relation is to the kernel instead.
- **F3. No incumbent is re-elected.** `Executive.tla`'s `Elect` asks that
  the person hold no office, and the Presidency is an office. From
  reading, `Executive.tla` alone cannot re-elect a President either (not
  run). Joined to
  `Constitution.tla` it removes re-election from the combination, and
  `TwoTermLimit` is reached only by a President who left and came back.
  This is a fault in `Executive.tla` that the combination exposed; the fix
  is a successor module, as a separate decision.
- **F4. One trial at a time binds only some.** `Executive.tla`'s `Impeach`
  asks that no one await trial. The other two do not. So an agency head
  cannot be impeached while a judge awaits trial, and a judge can be while
  an agency head does. Scratch shows two trials at once are reachable; the
  asymmetry is from reading.
- **F5. "No other office" is per module.** An agency head can be confirmed
  Vice President by `Constitution.tla`'s step and stay head; a judge can
  be elected President. The kernel allows both (the text bars only
  members of Congress), but `Executive.tla` means to bar the first.
- **F6. The two modules disagree on who succeeds one person convicted in
  both elected offices.** `Constitution.tla` leaves the Presidency vacant;
  `Executive.tla` seats the convicted. Joined, the conviction cannot
  happen at all. Only under the same-person mutation.

Expected from reading, not yet run:

- **F7. `Judiciary.tla`'s nominations need no President**, and now there
  is a `president` variable beside them. A judge is nominated with the
  office vacant. A witness row records it.
- **F8. A nominee is treated three ways on conviction** (the nomination
  stands, is purged, is withdrawn), each for its own module's offices.
  Nothing conflicts, since no office is in two modules.
- **F9. `Judiciary.tla` does not assume members of Congress are among
  `Persons`**; the other two do. The combined module assumes it and says
  so.

---

## 9. Order, branches and stop rules

| # | Work | Branch | Stop if |
|---|---|---|---|
| 1 | `Combined.tla`, rows, results, findings doc, README row | `combined-spec` | a base row exceeds ten million states or an hour; or `KRefines` fails unmutated at any profile |
| 2a | The two gates of §6 | `combined-refines-kernel` | gate 1 fails: stay at "checked", revisit |
| 2b | `Combined_proof.tla`, flip tests, results | the same | — |
| 3 | The rely and guarantee section of the findings doc | with 1, revised after 2 | — |

Each ends with the maintainer signing and merging. Regenerate in the
tla-kit image.

---

## 10. Not in this plan

- **A successor of `Executive.tla`** for F1, F3 or F5.
- **The combination refined into `Government.tla`.** The four obstacles
  in `OFFICE-RULES-FINDINGS` §5 stand. One is easier now: a new module can
  carry the record of the last act that `Government.tla`'s `last` needs.
- **`Elections.tla`, `SenateRules.tla`, `NPVIC.tla`** in the combination.
  `Elect` stays one step.
- **Stability proofs** for each module's properties (§7).
- **Liveness.**
- **Posters** of the new module.

---

## 11. Risks

- **State space.** The scratch profile is the smallest that exercises all
  three modules. A second agency or court, or one bill, may multiply it
  beyond a row's patience. `PROPERTY` rows are the slow ones.
- **A joined step that is silently never enabled.** The conjunction of two
  actions that disagree is `FALSE` with no error. Hence a witness per
  joined step, and F6 is this risk seen once already.
- **A step left out of `Next`.** `Next` lists each module's actions by
  name, and nothing checks the list is complete. The step-1 pull request
  should include a count of each module's actions against the list.
- **The prover through three instances** is unmeasured. Gate 1 measures
  it.
- **The scratch runs are not evidence.** Every verdict in §2 may differ at
  the row list's constants or once war and pardons are in `Next`.
- **Parallel TLC starts collided** in scratch: three runs started
  together, and one failed to parse. `tlc_rows.py -j` has not shown this,
  but the first full run should be watched for it.
