# What drawing B9 and C1 to C5 found in the records

**2026.12.04** · findings · six diagrams drawn against `67e83a1` (then `corpus.PIN_COMPOSITION`), the merge of PR #40
into `main` · C1 by hand, B9 and C2 to C5 by five drawing agents, one per diagram · prepared by Claude at the
maintainer's request · no record was changed to match a diagram

A diagram is a second reading of the records. These are the places where that reading found a record loose, wrong
or out of step with another. None changes a verdict: every TLC row is as expected and every obligation is proved.
Each is drawn as the records have it, in red where two records disagree.

Items 1 to 7 were checked against the files. Items 8 and 9 are leads.

**Fixed 2026.12.05**, in commits `e94281c` and `3679df4`: items 1 to 6, the first three of item 7, and the stale sentences. Each
is marked below. The six diagrams are redrawn against that commit (`corpus.PIN_COMPOSITION`), and no longer draw
these in red. What follows is the record of what was found, in the words of the day it was found; line numbers
are those of `67e83a1`.

---

## Two records disagree

**1. Ten acts are named, nine are witnessed.** *(C5; drawn red.)* **Fixed:** a tenth witness, `NeverVicePresidentLeaves`, and row `w-vpleaves`; 24 rows, all as expected.
The eight step properties that hold in `specs/OfficeRulesToGovernment.tla` name ten acts of `Government.tla`.
`LeavingIsLeavingStep` (line 135) names `VicePresidentLeaves`, and no `Never…` property denies it: lines 218–226
define nine, with `NeverPresidentLeaves` alone for the two `…Leaves` acts. Three records say every named act has a
witness:

- the module header, lines 57–58: "one for each act the rows that hold name";
- `README.md` § `OfficeRules.tla`: "Nine witnesses show each named act is some step of the kernel's";
- `docs/OFFICE-RULES-FINDINGS-2026.12.04.md` § 5: "each named act is in fact some step of the kernel's".

A tenth witness and row would close it. C5 records the gap as `ACTS_WITHOUT_WITNESS = ["VicePresidentLeaves"]`,
so its build fails when that changes.

**2. Two records give `Pass(m)` different counts.** *(C2; drawn red.)* **Fixed:** the README and the module header now give `PassChamber(m, "Senate", n)` for some `n`.
`README.md` § `SenateRulesToConstitution.tla`, in its step table, and `specs/SenateRulesToConstitution.tla` line 19
give the step for `Pass(m)`, `m` a bill, as `PassChamber(m, "Senate", support[m])`.
`docs/SENATE-REFINEMENT-FINDINGS-2026.12.04.md` line 58 gives `PassChamber(m, "Senate", N)`, by lemma
`PassRefines`. The findings' form is what the refinement proves, under every mutation. The README's form is the
property `PassIsPassChamber`, which holds only without `M_NO_MAJORITY`. The step table therefore states the count
the refinement does not use, which is the distinction the section's own first finding draws.

**3. A citation is one line off.** *(C3; drawn red.)* **Fixed.**
`docs/NPVIC-ELECTIONS-SPIKE-FINDINGS-2026.12.04.md` line 7 cites its opening quotation as "`specs/NPVIC.tla`,
header, lines 14–16". The sentence is at lines 15–17, in the tree and at `67e83a1`. The quotation itself matches
word for word.

## A record is looser than another, or than the module

**4. "Every mutation of a guard the kernel has breaks the refinement."** *(C4.)* **Fixed** in the findings and the README: both now name the two re-checks.
`docs/OFFICE-RULES-FINDINGS-2026.12.04.md` § 1, lines 19–20, says so. Its own § 3 (lines 93–98) and the rows
`j-confirmrecheck` and `j-chiefrecheck`, both HOLDS, show two re-check mutations that leave Judiciary's refinement
standing, though the kernel has the re-check (`M_RECHECK`). `README.md` § `OfficeRules.tla` has the same
looseness: it says mutations of a rule the kernel lacks leave the refinement standing, and does not say these two
do as well.

**5. "With no use of `Spec`."** *(C5; the short form is drawn red.)* **Fixed.**
`docs/OFFICE-RULES-FINDINGS-2026.12.04.md` § 5 says "Each proved row is an implication between two states, with no
use of `Spec`". Every theorem as stated is `Spec => P`; it is the step lemmas that never name `Spec`. The proof
module's header has it exactly: "No theorem here uses Spec beyond its form".

**6. "Debate on a bill or a nomination closes only by cloture."** *(C2.)* **Fixed:** the README now says what happens under `M_TIME_LIMIT`.
`README.md` § `SenateRulesToConstitution.tla`, third finding. Under `M_TIME_LIMIT` every measure is time-limited
and `DebateExpires` closes debate without a vote. The proof allows for it: `ClosedNominationHasMajority` is
conditioned on `Mut # "M_TIME_LIMIT"`. The module header and the row list carry the qualifier "one mutation is in
force at a time"; the README sentence does not. Its conclusion is right and its reason incomplete.

**7. Smaller ones.** The first three are **fixed**; the last two are left, one because both descriptions are true
and one because the label is the script's.

- *(B9.)* Findings § 2's table gives `Impeach(p)` as requiring "`p` holds an office". The module also requires
  `p \notin impeached` (`specs/OfficeRules.tla` line 149).
- *(B9.)* The README's "Abstracted" paragraph for the kernel is shorter than the module header's, which also lists
  the rule that the President and Vice President are two persons.
- *(C3.)* `specs/NPVICToElections.tla` line 28 heads its properties "each an action property over Appoint(s)";
  `OnElectionDayF` is a state predicate, and its row is an INVARIANT row. Line 16 says the three readings "differ
  in two places only"; the instance has three parameters and reading F differs from A in all three.
- *(C4.)* `specs/ExecutiveToOfficeRules.tla` line 18 tabulates `ConfirmHead` as "Consent, and also Move"; the
  proof argues it only as a `Move`. Both are quoted.
- *(C5.)* The proof results file heads its TLC line "the mutations' counterexamples and the witnesses"; this
  module's rows run no mutation. The label is the script's.

## Leads, not checked

**8. Flip tests have no results file.** *(B9, C1, C2, C4.)*
The counts are in prose only: `docs/OFFICE-RULES-FINDINGS-2026.12.04.md` § 1 (5, 6, 3, 3 and none) and
`docs/SENATE-REFINEMENT-FINDINGS-2026.12.04.md` § 3 (1 of 259). `scripts/flip_test.py` writes nothing to the tree,
by design, so no diagram can read a flip at build time. A1 says the same of the eight modules. For the three
refinements the count equals the number of hypotheses, which C4 checks; for `OfficeRules.tla` it is 5, the number
of mutations, where the theorems carry 7 `Mut # …` hypotheses.

**9. A cross-reference no record makes.** *(C4; drawn as the diagram's own.)*
`Constitution.tla`'s `M_ONE_PERSON` and `Executive.tla`'s `M_SAMEPERSON` both let one person be elected to both
offices. `c-oneperson` HOLDS and `x-sameperson` is a COUNTEREXAMPLE. The cause is in the modules:
`Constitution.tla`'s `Convict` empties the Vice Presidency of the convicted before succession, and
`Executive.tla`'s lets `vicePresident` succeed as it stands. No record sets the two side by side.

## Sentences these diagrams make stale

**Fixed:** both sentences now say when they were true, and the diagrams no longer carry the note.

Two dated findings documents say no poster draws these modules: `docs/OFFICE-RULES-FINDINGS-2026.12.04.md` § 7
("No poster draws these modules") and `docs/SENATE-REFINEMENT-FINDINGS-2026.12.04.md` § 7 ("no poster draws it
yet"). Both were true at `67e83a1`. B9, C2 and C4 quote them with a note saying so.

## About the drawing

- The light renders (`rsvg-convert`) drop the space between a bold run and a code run, and the indentation of
  quoted code lines. A browser shows both. The SVGs are right; it is the rasteriser.
- `Canvas.table` draws its column rules through a group row's label when the label is longer than the first
  column.
- The library has no anchored region. B9, C2, C4 and C5 call `open_anchor` and `close_anchor` around several
  primitives; C2 also reorders the canvas's output list to put a region behind its contents.
- A table row whose first cell is one code name is anchored by it. On C2 that anchors `Mut`, `Bills`, `NoOne` and
  `bill` from a findings table, so code runs naming `bill` open that row and not `Constitution.tla`'s declaration.
