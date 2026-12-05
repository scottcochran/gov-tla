# A kernel of office rules, and what refining it showed

**2026.12.04** · findings · steps 2 and 3 of the composition plan ·
`specs/OfficeRules.tla`, three mappings into it and one table out of it,
each with a row list, a proof and results files dated 2026.12.04 ·
prepared by Claude at the maintainer's request · `Constitution.tla`,
`Executive.tla`, `Judiciary.tla` and `Government.tla` are instantiated or
extended and not edited

---

## 1. Summary

- **Three modules now agree on the office rules by proof (§2, §3).**
  `Constitution.tla`, `Executive.tla` and `Judiciary.tla` each refine
  `OfficeRules.tla`, checked and proved, under the mutations that TLC
  shows break each refinement.
- **These refinements discriminate (§3).** Step 1a's refinement survived
  its mutation, because its target recorded no vote. Here every mutation
  of a guard the kernel has breaks the refinement, but for two re-checks
  of `Judiciary.tla`'s that guard a case the kernel allows (§3), and
  every flip test fails in the refinement's lemma.
- **The modules differ in four places the kernel had to allow for (§4).**
  None makes a module wrong; each is now written down.
- **The way out to `Government.tla` is a table, not a refinement (§5).**
  Eight kinds of step are proved to be named acts on named edges. Six
  rows are violated on purpose, and they are the reasons no refinement
  exists as the modules stand.
- **The prover found a fault TLC's rows had not (§6).**
- **`Elections.tla` is not mapped (§7).**

| Module | TLC rows | Obligations | Flip tests |
|---|---|---|---|
| `OfficeRules.tla` | 38 | 217 | 5, all as required |
| `ConstitutionToOfficeRules.tla` | 14 | 339 | 6, all as required |
| `ExecutiveToOfficeRules.tla` | 8 | 253 | 3, all as required |
| `JudiciaryToOfficeRules.tla` | 9 | 329 | 3, all as required |
| `OfficeRulesToGovernment.tla` | 24 | 134 | none: no theorem has a `Mut` hypothesis |

---

## 2. The kernel

State: `holds` and `pending`, sets of `<<person, office>>` pairs;
`impeached` and `disqualified`, sets of persons; one flag.

`holds` is a relation and not a function from offices, because a bench is
several persons in one office and one person may hold several offices.

Every action is the weakest step the text requires:

| Action | Requires | Leaves open |
|---|---|---|
| `Move` | each newcomer may sit: not disqualified, not in Congress | who takes and leaves what; a nomination may lapse |
| `Nominate(p, o)` | `p` may sit | who nominates |
| `Consent(p, o)` | the nomination is pending; `p` is still not disqualified; no one but `p` is new | what else `p` takes; who leaves |
| `Impeach(p)` | `p` holds an office and is not already impeached | — |
| `Convict(p, dq)` | `p` is impeached; `p` holds nothing after; newcomers may sit and are not `p` | who succeeds in the same step |
| `Acquit(p)` | `p` is impeached | — |

Two points of its proof are worth keeping:

- `Incompatibility` is not inductive as stated. `Consent` does not ask
  again whether the nominee sits in Congress, so the invariant has to say
  that no nominee does.
- `Disqualification` is inductive as stated, which is why the re-check at
  `Consent` and the removal at `Convict` are both guards: drop either and
  it fails.

---

## 3. The refinements, and what breaks them

| Mapping | `Spec => K!Spec` assumes `Mut` is none of | Other mutations run, which hold |
|---|---|---|
| `Constitution` | `M_INCOMPAT`, `M_DQ`, `M_VP_RECHECK`, `M_CONSENT_RECHECK`, `M_NO_REMOVAL`, `M_BLOUNT` | `M_ONE_PERSON`, `M_XXII`, `M_CONVICT_VOTE`, `M_XXV_SENATE`, `M_PRO_FORMA` |
| `Executive` | `M_PLACEMEN`, `M_DISQUAL`, `M_SAMEPERSON` | `M_NOVP`, `M_ACTWHILEFILLED` |
| `Judiciary` | `M_INCOMPAT`, `M_DISQUAL`, `M_NOIMPEACH` | `M_CHASE`, `M_CONFIRM_RECHECK`, `M_CHIEF_RECHECK` |

Every excluded mutation is a `COUNTEREXAMPLE` row against `Refines`, and
every mutation in the right-hand column a `HOLDS` row. The right-hand
column is the same lesson as step 1a: a vote (`M_CONVICT_VOTE`,
`M_XXV_SENATE`, `M_CHASE`) is invisible to a target that records none.

Three entries were not what I expected when I wrote the rows:

- **`M_SAMEPERSON` breaks the Executive refinement.** It removes no guard
  the kernel has. With one person elected President and Vice President,
  `Executive.tla`'s `Convict` sets `president' = vicePresident`, which is
  the convicted. The kernel's `Convict` says the convicted holds nothing
  afterwards. `docs/ASSESSMENT.md` already singles out `M_SAMEPERSON` as
  the one single-step finding; the kernel found it again without being
  told.
- **`M_CONFIRM_RECHECK` and `M_CHIEF_RECHECK` do not break the Judiciary
  refinement.** `Judiciary.tla`'s `Convict` withdraws the convicted's
  nominations, so no pending nominee is ever disqualified
  (`NomineesNotDisqualified`, already in `Judiciary_proof.tla`). The
  re-checks there guard a nominee seated on another court meanwhile,
  which the kernel allows.
- **`M_PREFVRA` cannot be run.** Without the acting limit the day count
  is unbounded. The row was dropped; `Executive.tla`'s own rows bound it.

The Executive proof is the shortest because `Executive_proof.tla` already
proves that no one in office sits in Congress or is disqualified, in
every state. Whoever holds an office after any step may therefore sit,
and only four actions are argued one by one.

---

## 4. Where the modules differ

| | `Constitution` | `Executive` | `Judiciary` | Kernel |
|---|---|---|---|---|
| One person, two offices | allowed | barred (`EligibleOfficer` asks `p \notin Officers`) | barred for two judgeships (`~IsJudge(p)`), allowed for a justice made Chief | allowed |
| Persons awaiting trial | any number | one (`Impeach` asks `impeached = {}`) | any number | any number |
| A nominee convicted before consent | the nomination stands; `Consent` re-checks | the nomination is purged, and `ConfirmHead` re-checks | the nomination is withdrawn | the nomination may lapse; `Consent` re-checks |
| A President convicted | the Vice President succeeds in the same step | the same | — | allowed in the same step |

Each stricter module refines the kernel, so none of these is an error.
They are the places where a combined spec would have to choose.

Two further things the kernel had to allow:

- **A Chief Justice from outside the Court takes two offices in one
  `Consent`.** The first draft let `Consent` seat only the pair
  nominated. It now lets the nominee, and no one else, take more.
- **`Executive.tla` counts an agency's offices only while the agency
  exists.** The mapping does the same, so that the persons in `holdsBar`
  are exactly those `InOffice` admits.

---

## 5. Out to `Government.tla`: a table

For the Presidency and Vice Presidency, with the kernel's offices named
as `Government.tla`'s nodes.

| Kernel step, in its simple case | Act of `Government.tla` | Edge | Row |
|---|---|---|---|
| a `Move` filling one vacant office | `ElectPresident`, `ElectVicePresident` | States → office, `AppointElectors` | holds, proved |
| a `Move` vacating one office | `PresidentLeaves`, `VicePresidentLeaves` | none (`NoEdge`) | holds, proved |
| a `Move` emptying the Vice Presidency and filling the Presidency | `Succeed` | VicePresident → Executive, `Succession` | holds, proved |
| `Nominate` to the Vice Presidency, a President seated, XXV ratified | `NominateVP` | Executive → VicePresident, `NominateVP` | holds, proved |
| `Consent` seating that nominee | `ConfirmVP` | Congress → VicePresident, `ConfirmVP` | holds, proved |
| `Impeach`, no one else awaiting trial, of the holder of one office | `Impeach` | Congress → office, `Impeach` | holds, proved |
| `Convict` of the only person impeached, who holds one office alone | `Convict` | the same | holds, proved |
| `Acquit` likewise | `Acquit` | the same | holds, proved |

| Row that is violated | Why there is no act |
|---|---|
| both offices filled in one step | `Government.tla` seats one office a step; `Constitution.tla`'s `Elect(p, v)` seats two |
| a Vice Presidential nomination on the text of 1789 | the edge is Amend. XXV's |
| the same with no President seated | the edge is the President's; the kernel asks for none, and `Judiciary.tla` has none to ask for |
| any impeachment | `Government.tla` tries one office at a time |
| any conviction | the convicted may hold two offices, or none by then, or share one; another may succeed in the same step |
| any acquittal | the same |

What stands between this and a refinement:

1. **`Government.tla` has no persons.** Re-electing a President over an
   incumbent, or one judge replacing another, is no step there.
2. **It records the edge fired in `last`.** The kernel records no act.
   Each row reads `last` as the edge it names; a refinement would need a
   history variable added to every detailed module's spec.
3. **It tries an office; the kernel tries a person.** Once the impeached
   has left the office there is nothing to map the trial to.
4. **Every other office is created by a bill passed and signed.** The
   kernel's offices are a constant. That is why the table stops at the
   two offices the text creates.

Each proved row rests on an implication between two states. Its theorem
is `Spec => P` in form only: no step lemma names `Spec`. The ten
`Never...` witnesses show that each named act is in fact some step of the
kernel's.

---

## 6. What the prover caught

`JudiciaryToOfficeRules.tla` first defined

```tla
holdsBar == UNION {{<<p, Judgeship(c)>> : p \in bench[c]} : c \in CourtIds}
            \cup Present({<<chiefJustice, ChiefOffice>>})
```

`UNION` binds more loosely than `\cup`, so this is the `UNION` of both
operands, and the Chief Justiceship was not mapped as an office. All nine
TLC rows gave their expected verdicts with the fault in place. The proof
would not go through: the obligation `holdsBar = A \cup B` failed, and
the prover's printout of `holdsBar` showed the parenthesisation. With the
parentheses added the rows give the same verdicts and the proof closes.

The rows could not see it because nothing in them distinguished the Chief
Justiceship from a seat on the Court. A row list checks the cases
someone thought to write.

Other things the proofs needed, beyond step 1a's list:

- **Name clashes.** An `INSTANCE ... WITH X <- e` fails to parse when the
  enclosing module defines an operator `X`. The kernel was renamed from
  `Offices` and its constant from `Members` and then `InCongress` for
  this reason; it is `OfficeRules` with `Legislators`.
- **Set-valued mappings are argued pair by pair.** Each mapping proof
  starts with `HoldsIs` and `PendingIs`: what the members of the mapped
  sets are. Every step then cites those and never expands the sets.
- **A parameterized instance works in the pinned prover**, with one
  warning: the instanced module's assumptions become axioms it hides.

---

## 7. What is not here

- **`Elections.tla`.** It has no impeachment. The disability it follows
  is Amend. XIV §3's, which Congress may remove by two-thirds; the
  kernel's `disqualified` only grows. A mapping would send both kernel
  sets to `{}` and hold of anything.
- **Interleaving.** Each module refines the kernel alone. A nominee in
  `Executive.tla` convicted by a step of `Constitution.tla` is not a
  behaviour of any module here.
- **Offices created by statute, in the table.** An agency head and an
  inferior judge need `Government.tla`'s enabling acts.
- **Sessions and recess appointments** in the kernel: a recess
  appointment is a `Move`.
- **Liveness.** Every theorem is safety.
- **Posters.** None drew these modules when this was written; B9 and C1
  to C5 do since (`diagrams/README.md`). The README still lists them
  outside the summary table that A1 reads.

---

## Appendix. Reproducing

```bash
IMAGE=$(tools/check-kit-pin.sh | tail -1)
for m in OfficeRules ConstitutionToOfficeRules ExecutiveToOfficeRules \
         JudiciaryToOfficeRules OfficeRulesToGovernment; do
  uv run python scripts/tlc_rows.py rows/$m-rows.txt -j 6
  docker run --rm --user "$(id -u):$(id -g)" -e HOME=/tmp -v "$PWD:/work" -w /work "$IMAGE" \
    python3 scripts/proof_results.py $m --threads 4
done
uv run python scripts/proof_sync.py
```

Each row list runs in under a minute and each proof in one to three
minutes in the image under emulation.

---

**Corrected 2026.12.05**, after the diagrams were drawn
(`diagrams/FINDINGS-2026.12.04.md`): §1's sentence on which mutations
break a refinement, and its row count for `OfficeRulesToGovernment.tla`,
now 24 with a tenth witness, `NeverVicePresidentLeaves`; §2's requirement
of `Impeach`; §5's closing paragraph; §7's entry on posters.
