# `SenateRules.tla` read as `Constitution.tla`: what the refinement shows

> a later refinement would show that every Pass here is a PassChamber for
> the Senate there.

(`specs/SenateRules.tla`, header, lines 13–14.)

**2026.12.04** · findings · step 1a of the composition plan · the mapping
module `specs/SenateRulesToConstitution.tla`, its 19 TLC rows and its
proof (259 obligations), all in
`results/SenateRulesToConstitution-*-2026.12.04.txt` · prepared by Claude
at the maintainer's request · `specs/SenateRules.tla` (sha256
`53c888e97fc1…`) and `specs/Constitution.tla` (sha256 `165667093029…`)
are instantiated and not edited

---

## 1. Summary

- **The refinement holds, checked and proved.** `Spec => C!Spec`, where
  `C` is `Constitution.tla` instantiated over `SenateRules.tla`'s state
  (§2). It is the repository's first use of `INSTANCE` and its first
  refinement whose mapping is not the identity.
- **It holds with the majority guard removed, so it says nothing about
  the vote (§3).** Under `M_NO_MAJORITY` a bill passes on a minority and
  the behaviour is still a behaviour of `Constitution.tla`.
- **The header's sentence is true only with its witness named (§3).**
  `PassIsPassChamber` says a `Pass` on a bill is
  `PassChamber(m, "Senate", support[m])`. That is proved under
  `Mut # "M_NO_MAJORITY"`, broken by TLC under `M_NO_MAJORITY`, and the
  flip test fails in its lemma.
- **Outside reconciliation the majority at passage is redundant (§4).**
  Cloture already took at least a majority. This was found because a row
  expected to fail did not.
- **Nominations are not mapped (§5).** `Consent` needs a President, and
  nothing here elects one.
- **Three things the proof needed that the later steps will need too
  (§6):** the instance's own `Cardinality`, the instance's assumptions,
  and record equalities taken in small steps.

---

## 2. The mapping

| `Constitution.tla` | Given as |
|---|---|
| `Mut` | `"none"` |
| `Senate`, `Persons` | `Senators` |
| `Bills` | `Legislation \cup Reconciliations` |
| `House`, `Eligible`, `States`, `Offices`, `Amendments`, `SuffrageAmendments`, `RevenueBills` | `{}` |
| `NoOne` | a new constant, with `NoOne \notin Senators` assumed by name |
| `bill` | `billBar`: Unintroduced while the stage is `"Pending"`, then Pending with origin `"Senate"`; `passed = {"Senate"}` exactly when the stage is `"Passed"` |
| the other sixteen variables | the value `Constitution.tla`'s `Init` gives each |

| Step here | Step there | Lemma |
|---|---|---|
| `Proceed(m, n)`, `m` a bill | `Introduce(m, "Senate")` | `ProceedRefines` |
| `Pass(m)`, `m` a bill | `PassChamber(m, "Senate", N)` | `PassRefines` |
| every other step | a stutter | `SameBillsStutter` |

A bill never leaves `"Pending"` in `Constitution.tla`'s sense: with no
House it is never presented. A rejected bill is Pending there for good,
because `Constitution.tla` has no step by which a House votes a bill down.

---

## 3. A refinement that survives its mutation

`Constitution.tla`'s `Next` has

```tla
\E c \in Chambers : \E n \in VotesIn(c) : PassChamber(b, c, n)
```

and `PassChamber` writes nothing that depends on `n`. The count is a
guard's witness, not a record. So for `Spec => C!Spec` it is enough that
*some* count carries, and the whole Senate always does. `PassRefines`
names `N` as the ayes and never reads the bill's support.

| Row | Mutation | Property | Verdict |
|---|---|---|---|
| `r-nomaj` | `M_NO_MAJORITY` | `Refines` | HOLDS, 56,144 states |
| `p-nomaj` | `M_NO_MAJORITY` | `PassIsPassChamber` | COUNTEREXAMPLE |
| `p-none` | `none` | `PassIsPassChamber` | HOLDS, 48,400 states |

The theorem `SenateRefinesConstitution` has no `Mut` hypothesis at all,
so there is nothing in it to flip. `PassIsPassChamberHolds` assumes
`Mut # "M_NO_MAJORITY"`, and `scripts/flip_test.py` reports 1 of 259
obligations failed, in `NextPassIsPassChamber`, as required.

**For the later steps.** Wherever the target module takes a vote as "for
some `n`", a refinement into it holds whatever the detailed module's vote
guard does. `Constitution.tla` and `Judiciary.tla` write their votes this
way. Each mutation that removes a vote guard needs
an action property that names the count, as here, or the mapping hides
it. The README should cite that property, not the refinement, when it
says a vote was honoured.

---

## 4. The majority at passage is a second check

The row `n-nomaj` was written expecting a counterexample: a nomination
confirmed on a minority under `M_NO_MAJORITY`. TLC reported HOLDS.

A nomination reaches `"Closed"` only through `InvokeCloture`, whose guard
is the threshold in force, and both thresholds are at least a majority
(`ThresholdIsMajority`; three-fifths is, for any Senate that is not
empty). Its support does not change afterwards. So `Pass`'s own majority
guard is implied where it is read, and removing it changes nothing for a
nomination. The same holds for an ordinary bill. Only a reconciliation
bill reaches `"Closed"` without a vote, by `DebateExpires`.

- `ConfirmIsConsentVoteHolds` is proved with no `Mut` hypothesis, by the
  invariant `ClosedNominationHasMajority`.
- The row `p-nomaj-norec` checks the bill's side: with
  `Reconciliations = {}`, `PassIsPassChamber` HOLDS under `M_NO_MAJORITY`
  (1,936 states). That is checked, not proved.
- `M_TIME_LIMIT` and `M_NO_MAJORITY` together would break both, and one
  mutation is in force at a time.

This is a fact about `SenateRules.tla` that its own rows do not show:
`M_NO_MAJORITY` breaks `MajorityFloor` there, but only through the
reconciliation bill. It does not make anything in that module wrong.

---

## 5. What is not mapped

- **Nominations.** A confirmation should be `Consent(o, ayes)`. `Consent`
  requires `nominee[o] # NoOne`, `Nominate` requires
  `president # NoOne`, `Init` has `president = NoOne`, and no step of
  `SenateRules.tla` can be an `Elect`. No function of this module's state
  supplies the President. A nomination's steps are stutters, and
  `ConfirmIsConsentVote` covers the vote alone. Closing this needs the
  Senate's floor and the appointment in one state, which is step 2's
  subject.
- **The House, presentment and everything after.** `House = {}`.
- **Bills from the House, and revenue bills.** Every mapped bill
  originates in the Senate, and `RevenueBills = {}`.
- **`Constitution.tla`'s mutations.** The instance is `Mut = "none"`.
- **Liveness.** No fairness condition is mapped.

---

## 6. What the proof needed

1. **The instance has its own `FiniteSets`.** `Constitution.tla` extends
   `FiniteSets`, so the prover sees `C!Cardinality` and `C!IsFiniteSet` as
   new symbols. Most of the first run's six failed obligations were this. Two
   lemmas (`CCardinality`, `CIsFiniteSet`) identify them with this
   module's by expanding both definitions, and every fact about a count
   cites one.
2. **The instance's assumptions are not asserted.** `Constitution.tla`'s
   eight named `ASSUME`s are proved here as they read under the
   substitution (`CMutKnown` to `CFiniteBodies`).
3. **Record and function equalities go in small steps.** `bill' = [bill
   EXCEPT ![b].passed = @ \cup {c}, ![b].status = ...]` under the
   substitution was not closed in one step. It is proved pointwise: what
   `BillAs(b)` becomes for each `b`, the record that results, and then
   the two functions equal.
4. **The scripts had to follow `INSTANCE`** (commit `a0fb3e9`): without it
   TLC had no copy of `Constitution.tla` to parse.

The prover gate of the plan (§4.5) passed at the first run: 209 of 215
obligations, 50 seconds in the pinned image under emulation. The finished
proof is 259 obligations.

---

## 7. What was not checked

- Constants other than the row list's: seven Senators and one measure of
  each kind (none of one kind in `p-nomaj-norec`). The proof covers every
  Senate that is finite and not empty.
- That a bill is never presented, as a row. It follows from `House = {}`
  and is not stated as a property.
- The posters. `diagrams/` reads the README's summary table and requires
  its eight modules exactly, so this module is in a table of its own
  below it. No poster drew it when this was written; C2 does since. The
  generator reproduces the committed diagrams with this change.

---

## Appendix. Reproducing

```bash
IMAGE=$(tools/check-kit-pin.sh | tail -1)
uv run python scripts/tlc_rows.py rows/SenateRulesToConstitution-rows.txt -j 4
docker run --rm --user "$(id -u):$(id -g)" -e HOME=/tmp -v "$PWD:/work" -w /work "$IMAGE" \
  python3 scripts/proof_results.py SenateRulesToConstitution --threads 4
docker run --rm --user "$(id -u):$(id -g)" -e HOME=/tmp -v "$PWD:/work" -w /work "$IMAGE" \
  python3 scripts/flip_test.py SenateRulesToConstitution --threads 4 M_NO_MAJORITY
uv run python scripts/proof_sync.py
```

The row list takes about two minutes at `-j 4`; the proof about one.

---

**Corrected 2026.12.05**: §7's entry on posters. The same day the README's
step table and the module header were brought into line with §2's table:
a `Pass` on a bill is `PassChamber(m, "Senate", n)` for some `n`
(`diagrams/FINDINGS-2026.12.04.md`, item 2). The header is a comment, but
the module's digest moved with it, so the rows and the proof were run
again: `results/SenateRulesToConstitution-*-2026.12.05.txt`, with the same
verdicts, state counts and obligations. §1's fourth point holds with one
mutation in force at a time and that mutation not `M_TIME_LIMIT`, as §4
says.
