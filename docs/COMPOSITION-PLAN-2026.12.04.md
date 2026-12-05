# Plan: composition by refinement, in three steps

**2026.12.04** · plan · written for the maintainer's review before any
of it was done; **§10, added 2026.12.05, says what was done** · follows `docs/ASSESSMENT.md` ("Do refinement mappings into
`Government.tla` fix limit 5?") and the first item of `docs/TODO.md` ·
drafted by Claude against commit `0f749f3` on `main`

---

## 1. Goal

Today one module relates to another by proof: `GovernmentNorms.tla`
extends `Government.tla`, and `NormRefinesLaw` proves `NormSpec => Spec`
with the identity mapping. No module uses `INSTANCE`, and no proof maps
one module's state onto another's. Seven modules stand alone.

This plan connects them in three steps, smallest first:

1. **`SenateRules.tla` refines `Constitution.tla`**, the relation its
   header promises. Then, behind a gate, `NPVIC.tla` into `Elections.tla`.
2. **A shared kernel**: one small module of persons, offices, nomination,
   impeachment and disqualification, which `Constitution.tla`,
   `Executive.tla`, `Judiciary.tla` and `Elections.tla` each refine.
3. **The kernel refines `Government.tla`**, so an act in a detailed module
   is, through the kernel, the firing of an edge.

No existing module, proof module, row list or results file is edited by
steps 1 and 2. Every new claim lives in a new module that instantiates
frozen ones. Step 3 may need a successor module; §6 says where.

**Reading the actions while drafting this turned up mismatches that are
already findings.** They are listed in each step as "expected findings".
Several mean a step will not prove as its one-line description suggests,
and the plan says what the deliverable is in that case.

---

## 2. Decisions for the reviewer

Each has a recommendation, and the plan below assumes it.

| # | Decision | Recommendation | Why |
|---|---|---|---|
| D1 | Where does a refinement live? | **A new module per relation**, for example `SenateRulesToConstitution.tla`, that `EXTENDS` the detailed module and holds `C == INSTANCE Constitution WITH ...`; its proof in `..._proof.tla` | Neither frozen module's digest changes. The mapping is itself a text the evidence cites by digest. |
| D2 | TLC before the prover? | **Yes, always.** Each mapping is first a `PROPERTY` row (`C!Spec`), and no proof is started on a mapping TLC rejects | A wrong mapping fails in TLC in seconds with a trace. In `tlapm` it fails as an unprovable step that says nothing. |
| D3 | Step 1: what about nominations? | **Bills only refine; nominations get an action lemma** | `Consent` needs a nominee, `Nominate` needs a President, and `SenateRules.tla` has neither. See §4.3. |
| D4 | Step 1b (`NPVIC` into `Elections`): in or out? | **A TLC-only spike, then decide** | One `Appoint(s)` there is several `Appoint(e, c)` here. It may not be a refinement at all. See §4.6. |
| D5 | Does the kernel carry `inSession`? | **No, not in its first version** | `Judiciary.tla` and `Elections.tla` have no sessions, and `Constitution.tla` and `Government.tla` already disagree on what a session gates (`SESSION-GATE-FINDINGS`). No cross-module property proposed here reads it. |
| D6 | Does the kernel forbid one person holding offices in two branches? | **No. State it as a witness that must be VIOLATED** | The text bars only members of Congress (Art. I s.6 cl.2). Jay and Marshall each held executive office while Chief Justice. `ASSESSMENT.md` lists it as a property to check; as law it is not one. |
| D7 | When is the kernel frozen? | **After all five mappings pass TLC**: four in, one out to `Government` | Step 3's needs constrain the kernel (§6). Freezing it after step 2 alone means writing it twice. |
| D8 | What if step 3 fails as a refinement? | **Deliver the action-level table**: which kernel acts are edge firings, proved; which are not, recorded with the reason | That is the README's stated aim ("every action ... is the firing of an edge"), and it does not need the initial states to agree. |
| D9 | What goes into the tree? | **Each step's modules, rows, results and README rows; a findings doc per step; not this plan** | As `SESSION-GATE-PLAN` D4. |

---

## 3. Before step 1: the scripts follow `INSTANCE`

`scripts/tlc_rows.py` builds a module's dependency list with
`extends_chain`, which reads the `EXTENDS` line only. `proof_results.py`,
`proof_sync.py` and `ci_plan.py` describe the same chain. A module that
reaches `Constitution.tla` through `INSTANCE` would print no digest for
it, `proof_sync.py` would call the refinement `IN SYNC` after
`Constitution.tla` changed, and `ci_plan.py` would not select it.

- Make the chain follow `INSTANCE <Module>` as well as `EXTENDS`, in one
  shared function, and print instanced modules on the `Modules:` line.
- Check it on a scratch module before any evidence depends on it: edit the
  instanced module, and `proof_sync.py` must report `STALE`.
- No existing results file changes, because no existing module has an
  `INSTANCE`. Confirm by regenerating one small module (`SenateRules`) and
  diffing.

This is one small pull request of its own.

---

## 4. Step 1: `SenateRules.tla` refines `Constitution.tla`

### 4.1 The mapping

`specs/SenateRulesToConstitution.tla` extends `SenateRules`, declares one
new constant (`NoOne`, with a named `ASSUME NoOne \notin Senators`), and
instantiates `Constitution`:

| `Constitution` | Substituted by |
|---|---|
| `Mut` | `"none"` |
| `Senate`, `Persons` | `Senators` |
| `House`, `Eligible`, `States`, `Offices`, `Amendments`, `SuffrageAmendments`, `RevenueBills` | `{}` |
| `Bills` | `Legislation \cup Reconciliations` |
| `bill` | `[b \in Bills |->` unintroduced while `stage[b] = "Pending"`; otherwise pending, origin `"Senate"`, and `passed = {"Senate"}` exactly when `stage[b] = "Passed"` `]` |
| the other sixteen variables | their values in `Constitution`'s `Init` |

| `SenateRules` step | `Constitution` step |
|---|---|
| `Proceed(m, n)`, `m` a bill | `Introduce(m, "Senate")` |
| `Pass(m)`, `m` a bill | `PassChamber(m, "Senate", support[m])` |
| `InvokeCloture`, `DebateExpires`, `Reject`, `Nuclear`, `AmendRule` | a stutter |
| any step on a nomination | a stutter (§4.3) |

The bill stays `"Pending"` after the Senate passes it, because the House
has not. With `House = {}` it never will: the mapping covers what the
Senate does to a measure that starts there, and nothing after.

### 4.2 What is proved

`Constitution`'s eight named assumptions, each as a lemma under the
substitution. All are immediate except `FiniteBodies`, which is
`FiniteSenate`.

Then two theorems, and the difference between them is the main thing this
step teaches:

- **`SenateRefinesConstitution`**: `Spec => C!Spec`, under **every**
  mutation.
- **`PassIsPassChamber`**: under `Mut # "M_NO_MAJORITY"`, a `Pass(m)` step
  on a bill is `C!PassChamber(m, "Senate", support[m])`, with the Senate's
  own count as the ayes.

**Expected finding F1: the refinement does not discriminate.**
`Constitution`'s `Next` reads `\E n \in VotesIn(c) : PassChamber(b, c, n)`
and records no count. Under `M_NO_MAJORITY` a measure passes on a
minority, and the mapped step is still a `PassChamber`: for some other
`n`. So `Spec => C!Spec` holds with the guard removed, and a flip test on
it would not fail. `PassIsPassChamber` names the witness and does fail.
The header's sentence, "every Pass here is a PassChamber for the Senate
there", is true in the sense of the second theorem and nearly empty in
the sense of the first. The findings doc should say so, and steps 2 and 3
should expect the same wherever the target abstracts a vote.

### 4.3 Nominations

A confirmed nomination should be `Constitution`'s `Consent(o, ayes)`.
`Consent` requires `nominee[o] # NoOne`; `Nominate` requires
`president # NoOne`; `Init` has no President; and no `SenateRules` step
can be an `Elect`. A state mapping cannot supply the President.

So nominations map to stutters, and the step proves one lemma for them:
`Pass(m)` on a nomination implies `Majority(support[m], Senators)`, which
is `Consent`'s vote guard. The findings doc records the gap. It closes
only when the Senate's floor and the appointment share a state, which is
step 2's subject.

### 4.4 Evidence

- `rows/SenateRulesToConstitution-rows.txt`:
  - `C!Spec` as a `PROPERTY` row under `none` and under each of the four
    mutations: `HOLDS` (five rows, and F1 is the row under
    `M_NO_MAJORITY`).
  - `PassIsPassChamber` as an action property: `HOLDS` under `none` and
    the three mutations that leave `Pass` alone, `COUNTEREXAMPLE` under
    `M_NO_MAJORITY`.
  - Two witnesses, each `COUNTEREXAMPLE`: some mapped bill reaches
    `passed = {"Senate"}`, and some mapped step is not a stutter. Without
    them the refinement could hold of a mapping that never moves.
  - Constants as `rows/SenateRules-rows.txt`, seven Senators included, so
    a majority and three-fifths differ.
- The proof module extends `SenateRulesToConstitution` and
  `SenateRules_proof` (for `TypeOK`).
- `scripts/flip_test.py` on `M_NO_MAJORITY`: the failure must be in
  `PassIsPassChamber`.
- Results files, the README table row, `proof_sync.py`.

### 4.5 Gate

Before writing the full proof, prove one obligation through the instance
with the pinned `tlapm`: `Init => C!Init`. The skill's own note is that
its cheap proofs come from modules without `INSTANCE`. If definitions
under substitution do not expand as expected, find that out on a
ten-line lemma. If the pinned prover cannot do it, step 1 stops at
"checked" and the plan is revisited before step 2 depends on it.

### 4.6 Step 1b: `NPVIC.tla` into `Elections.tla` (a spike)

From a first reading, to be confirmed by the spike:

- **F2.** `NPVIC`'s `Appoint(s)` appoints a State's whole slate in one
  step. `Elections`' `Appoint(e, c)` fills one seat. One step there is as
  many steps here as the State has seats, and a refinement mapping allows
  one or none. It holds as written only where every State has one seat.
- **F3.** `NPVIC` appoints at stage `"determine"`, after the day and the
  officials' totals. `Elections` sets `lateAppointment` on any
  appointment outside stage `"Appointing"`. Whether a compact appointment
  is "on election day" in `Elections`' sense is a question about the
  mapping of stages, and it is the legal question the compact raises.
- A slate is one value; an `Elections` pledge is to one candidate and a
  ballot names two.

The spike is the mapping module and its TLC rows, no proof. Its result is
a findings doc that says which of F2 and F3 are real. Only then decide
whether a proof, a stuttering variable in the mapping module, or a
recorded "not a refinement, and here is why" is the right end. It does not
block step 2.

---

## 5. Step 2: the shared kernel

### 5.1 The module

`specs/Offices.tla` (name open), written by the skill's method: `Mut`,
guards, flags, witnesses, a proof module, rows.

**State**

- `holds`: a set of `<<person, office>>` pairs. A relation, not a function
  from offices, because `Judiciary`'s `bench[c]` is a set and an
  `Executive` agency has a head, an acting head and an inferior officer.
- `nominee`: offices to a person or `NoOne`.
- `impeached`, `disqualified`: sets of persons.
- flags for the properties below, and whatever step 3 needs (§6.2).

**Actions**, each the weakest step the text requires, so that a detailed
module may do more in the same step where the text says so:

`Elect`, `Nominate`, `Consent`, `Reject`, `Leave`, `Impeach`, `Convict`,
`Acquit`.

**Properties**, each local and each with a mutation that breaks it:

| Property | Text | Carried over from |
|---|---|---|
| `Incompatibility` | Art. I s.6 cl.2 | `M_INCOMPAT`, `M_PLACEMEN` |
| `DisqualificationHonoured`, at nomination and again at consent | Art. I s.3 cl.7 | `M_DQ`, `M_DISQUAL`, `M_CONSENT_RECHECK` |
| `ConvictionRemoves`: after `Convict(p)`, `p` holds nothing | Art. II s.4 | `M_NO_REMOVAL` |
| `OnlyOfficersImpeached` | Art. II s.4; Blount | `M_BLOUNT` |

**Witnesses**, each to be VIOLATED: a person holding offices in two
branches (D6); a nominee convicted before consent; two persons awaiting
trial at once.

### 5.2 The refinements in

One mapping module per detailed module, each with rows and then a proof,
in this order: `Constitution`, `Executive`, `Judiciary`, `Elections`.
`Elections` maps `Elect` and `Leave` only and can be dropped without loss
to the others.

For each: `Spec => K!Spec`, and for each kernel action whose guard a
mutation removes, the witnessed action lemma of §4.2. F1 applies here
too.

Each detailed module's own mutations are then rows against the kernel's
properties. `M_DQ` in `Constitution.tla` must break the kernel's
`DisqualificationHonoured` through the mapping, or the mapping hides it.

### 5.3 Expected findings

- **F4. Trials.** `Constitution` and `Judiciary` hold a set of impeached
  persons. `Executive`'s `Impeach` requires `impeached = {}`: one trial at
  a time. The kernel must allow the set, and `Executive` then refines it
  as the stricter module. Which is the law's reading is not settled by
  the mapping, and the findings doc should say the modules differ.
- **F5. Conviction and succession.** `Executive`'s `Convict` of a
  President seats the Vice President in the same step and clears
  `inability`. That is a `Convict` and an `Elect`-like step at once. The
  kernel's `Convict` must permit devolution in the same step, or
  `Executive` does not refine it.
- **F6. `Judiciary` has no President.** Its header says nominations "just
  happen". If the kernel's `Nominate` requires a seated President,
  `Judiciary` does not refine it. If it does not, step 3 fails at
  `Government`'s `Held` guard (§6.2). One of the two must give.
- **F7. Members of Congress are constants** in every module, so
  `Incompatibility` is checked against a fixed membership. The kernel
  inherits that limit and should state it.

### 5.4 What the kernel does not show

Each module agrees with the shared rules. It does not show that the
modules' steps, interleaved, are safe: a nominee in `Executive.tla`
convicted by a step of `Constitution.tla` is not a behaviour of anything
here. That needs a combined spec of at least the pair involved, and is
§8's first item.

---

## 6. Step 3: the kernel refines `Government.tla`

### 6.1 The mapping

`seated` is the set of offices someone holds; `nominated` the offices with
a nominee; `trial` the office of the person awaiting trial. `edges`,
`live`, `challenged`, `bill`, `amendment` and `inSession` are constants
of the mapping: the kernel passes no bill and ratifies nothing.

### 6.2 Expected findings

These come from `Government.tla`'s actions as they stand, and each is a
reason the plain theorem `KSpec => G!Spec` fails:

- **F8. Nothing is live at `Init`.** `Government` starts with
  `live = {}`, and `Nominate(n)` requires `n \in live`. An office comes
  alive through `Pass` and then `Sign`: two steps. The kernel's offices
  are constants. So either the theorem is step simulation from a
  `Government` state in which those offices are live (with a TLC witness
  that the state is reachable), or the first version covers the President
  and Vice President only, which need no statute.
- **F9. `last` and `stray`.** Every `Government` act is `Fire(e)`, which
  writes the edge to `last`. For `last` to be a function of the kernel's
  state, the kernel must record its own last act. That is the "whatever
  step 3 needs" of §5.1, and one reason for D7.
- **F10. `Held`.** `Nominate` fires an edge from `"Executive"`, so a
  President must be seated. This is the other half of F6.
- **F11. One trial, of an office.** `Impeach` requires `trial = "None"`,
  and `Convict` vacates one office. The kernel allows several persons
  awaiting trial (F4), and a person holding two offices loses both. The
  choices: a `Government` successor with a set; a theorem under the
  hypothesis that at most one person is impeached; or a recorded
  disagreement.
- **F12. Elections.** `ElectPresident` requires the office vacant and
  seats one office. `Constitution`'s `Elect(p, v)` seats both, over an
  incumbent. The kernel's `Elect` has to be shaped so both are images of
  it, or one module gives.
- **F13. XXV.** `Government` has the `NominateVP` edge only after the
  amendment is ratified; the kernel has no amendments. Already in
  `ASSESSMENT.md`.

### 6.3 The deliverable

1. The mapping module and its TLC rows, written **during step 2** (D7), so
   F8 to F13 are met while the kernel can still change.
2. For each kernel action that TLC shows is an edge firing: the action
   lemma, proved. Together these are `EveryActIsAnEdge` carried to the
   kernel, and through step 2 to each detailed module.
3. For each that is not: a row that is `COUNTEREXAMPLE`, and a paragraph
   in the findings doc with the choice taken.
4. `KSpec => G!Spec` itself only if F8 and F11 are resolved without a
   hypothesis that empties it. Any hypothesis it carries gets a flip test
   or a witness row.

If F11 or F12 is resolved by changing `Government.tla`, that is a
successor module with its own proof and results, and
`GovernmentNorms.tla` extends it. That is the largest single cost in this
plan and should be its own decision when reached.

---

## 7. Order, branches and stop rules

| # | Work | Branch and pull request | Stop if |
|---|---|---|---|
| 0 | Scripts follow `INSTANCE` (§3) | `scripts-instance-chain` | an existing results file changes |
| 1a | `SenateRulesToConstitution`: mapping, rows, gate (§4.5), proof | `senate-refines-constitution` | the pinned `tlapm` cannot prove through an instance |
| 1b | `NPVIC` spike, TLC only (§4.6) | `npvic-elections-spike` | never blocks |
| 2a | Kernel draft; five mappings in TLC, no proofs | `offices-kernel` (draft) | more than one detailed module needs a successor to refine it |
| 2b | Freeze the kernel; its own proof; the refinements in, one pull request each | one branch per module | — |
| 3 | The action lemmas out to `Government`; the theorem if it survives | `kernel-to-government` | resolving F11 or F12 needs a `Government` successor: decide first |

`main`'s rulesets require a pull request, signed commits and custodian
review, so each row ends with the maintainer signing and merging.
Regenerate in the tla-kit image, as `SESSION-GATE-PLAN` §4.

The stop rule at 2a matters most. If the kernel can only be refined by
rewriting the modules it is meant to connect, the kernel approach has
failed cheaply, and the combined spec of `ASSESSMENT.md` is the remaining
route.

---

## 8. Not in this plan

- **A combined spec** in which the modules' steps interleave on shared
  variables. The kernel is designed to be its state, so step 2 is not
  wasted if it follows.
- **`Elections.tla` in place of `Elect`** in `Constitution.tla` and
  `Executive.tla` (README, "Ideas for next steps").
- **`Judiciary`'s "statute"** as `Constitution`'s presentment. The kernel
  has no bills.
- **Sessions** (D5), and each House sitting separately.
- **Liveness.** Every theorem here is safety. A refinement of a fair spec
  needs the fairness conditions mapped too.
- **`GovernmentNorms.tla`**, unless step 3 produces a `Government`
  successor.

---

## 9. Risks

- **The prover and `INSTANCE`.** Unmeasured here. §4.5 measures it first.
- **Mappings that hide what they should expose.** A mapping that sends
  awkward steps to stutters proves a refinement of nothing. Every mapping
  module carries witnesses that its mapped state moves, and every
  detailed mutation is a row against the target's property (§5.2).
- **Refinement where the target does not record the fact** (F1). The
  theorem holds and says little. The witnessed action lemma is the claim;
  the README must use the right one.
- **The kernel grows.** F9 adds a record of the last act, F8 may add
  establishment, F12 shapes `Elect`. If it reaches the size of
  `Constitution.tla` it is a fifth detailed module, not a kernel. A rough
  bound: under 250 lines and under ten variables.
- **State space.** A `PROPERTY` row checks an implication on every step
  and is slower than an invariant row. `Constitution`'s rows with every
  machine on are already 2.8 million states; the refinement rows should
  start from the one-machine configurations.
- **Line references and action shapes** in this plan are as read at
  `0f749f3`. F2 and F3 are from a first reading of two long modules and
  are the least certain.

---

## 10. What was done

Added 2026.12.05, after the work. §§1 to 9 are the plan as it was
reviewed and are not changed; where this section and they differ, this
section is what happened. The plan itself is committed after all, against
D9, as the record of what was intended.

All three steps were carried out on 2026.12.04 and 2026.12.05, in six
pull requests:

| # | Pull request | What it holds |
|---|---|---|
| 0 | #37 `scripts-instance-chain` | the scripts follow `INSTANCE`; a `--timeout` for `tlc_rows.py`; Python 3.12 by `uv` |
| 1a | #38 `senate-refines-constitution` | `SenateRulesToConstitution.tla`, checked and proved |
| 1b | #39 `npvic-elections-spike` | `NPVICToElections.tla`, TLC only |
| 2, 3 | #40 `offices-kernel` | `OfficeRules.tla`, three mappings into it, and the table out to `Government.tla` |
| — | #41 `composition-posters` | diagrams B9 and C1 to C5 |
| — | #42 `fix-records-from-poster-findings` | what the diagrams found in the records, corrected |

No stop rule fired. No existing module, proof module, row list or results
file was edited, and no successor module was needed.

| Module | TLC rows | Obligations |
|---|---|---|
| `SenateRulesToConstitution.tla` | 19 | 259 |
| `NPVICToElections.tla` | 7 | no proof |
| `OfficeRules.tla` | 38 | 217 |
| `ConstitutionToOfficeRules.tla` | 14 | 339 |
| `ExecutiveToOfficeRules.tla` | 8 | 253 |
| `JudiciaryToOfficeRules.tla` | 9 | 329 |
| `OfficeRulesToGovernment.tla` | 24 | 134 |

The findings are in three documents, and this section does not repeat
them: `SENATE-REFINEMENT-FINDINGS`, `NPVIC-ELECTIONS-SPIKE-FINDINGS` and
`OFFICE-RULES-FINDINGS`, each dated 2026.12.04.

### 10.1 Step by step

**Step 0** went as §3 says. The shared function is `module_chain`. It
ignores comments and the contents of strings, which a first version did
not.

**Step 1a** went as §4 says, and F1 was confirmed: `Spec => C!Spec` holds
with the majority guard removed, and `PassIsPassChamber` is the claim
that depends on it. The gate of §4.5 passed. Three things differ from the
plan:

- There are three witnesses, not two.
- A third property, `ConfirmIsConsentVote`, is the lemma §4.3 asks for.
  Its row under `M_NO_MAJORITY` was expected to fail and held: cloture
  had already taken at least a majority. It is proved with no hypothesis.
- The proof needed two lemmas the plan did not foresee, saying that the
  instance's `Cardinality` and `IsFiniteSet` are this module's.

**Step 1b** found F2 and F3 both real. The spike's recommendation is not
to write the refinement, and none was written.

**Step 2** produced the kernel, with these differences from §5:

- It is `OfficeRules.tla`, and its constant for the members of Congress
  is `Legislators`. An `INSTANCE ... WITH X <- e` does not parse where the
  enclosing module defines `X`, which ruled out the first names tried.
- `Elect`, `Reject` and `Leave` are one action, `Move`: any persons take
  or leave any offices, provided each newcomer may sit.
- Pending nominations are a relation, `pending`, as `holds` is, and not a
  function from offices.
- It has 203 lines and five variables, inside §9's bound.
- **`Elections.tla` is not mapped.** It has no impeachment, and the
  disability it follows is one Congress may remove. A mapping would have
  held of anything.
- The three mappings and their proofs went in one pull request with the
  kernel, not one each (§7, row 2b).

F4, F5 and F7 were as expected, and the kernel allows for each. F6 was
settled on the kernel's side: its `Nominate` asks for no President.

**Step 3** took D8: the deliverable is the table, not the theorem.
Eight kinds of kernel step are proved to be named acts on named edges, and
six rows are violated on purpose. For the Presidency and the Vice
Presidency only, as F8 allowed. What became of the rest:

| Finding | Outcome |
|---|---|
| F9 | the kernel records no act; each row reads `last` as the edge it names, through a parameterized instance |
| F10 | a violated row: a nomination with no President seated is no act |
| F11 | violated rows for impeachment, conviction and acquittal in general; no `Government` successor |
| F12 | a violated row: both offices filled in one step |
| F13 | the instance takes the text as a parameter, 1789 or with Amend. XXV |

### 10.2 What the plan did not expect

- **`M_SAMEPERSON` breaks the Executive refinement**, though it removes no
  guard of the kernel's.
- **Two re-check mutations do not break the Judiciary refinement**, though
  the kernel has a re-check.
- **The prover caught a fault in a mapping that every TLC row passed**: an
  operator precedence in `JudiciaryToOfficeRules.tla`'s `holdsBar`.
- **The diagrams found seven things the records said loosely or wrongly**
  (`diagrams/FINDINGS-2026.12.04.md`). One was substantive: a tenth act
  the proved rows named had no witness. It has one now.

### 10.3 Still not done

Everything in §8, unchanged. Of it, the combined spec is the natural next
step: the kernel shows each module agrees with the shared rules alone, and
nothing here interleaves two modules' steps.

Also open:

- The header of `NPVIC.tla` still says a later refinement would show every
  `Appoint` there is an `Appoint` of `Elections.tla`. The spike shows it
  would not. The module is frozen by digest; the sentence waits for its
  next change.
- Flip tests are recorded in prose only. No results file holds one.
