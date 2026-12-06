# Diagrams of gov-tla, a TLA+ model of the procedural core of the United States Constitution

Fifteen generated SVG diagrams of the gov-tla corpus: the modules, their row lists, their results files and the
README that describes them. They have clickable links, adapt to light and dark, and are meant to be opened on
their own and zoomed, or printed at poster scale.

A diagram is a derived artifact. It describes the records and never decides anything. **Where a diagram and a
record disagree, the record wins.** None of it is a claim about law or practice.

Nothing here runs TLC or TLAPS. The counts and verdicts are read at build time from the results files the
repository's scripts generated, and a build fails when a file no longer parses or no longer agrees with what a
diagram checks.

## The diagrams

**Start here.**
- [A1](gov-tla/A1-evidence-chain-2026.11.25.svg) for the corpus on one page, and how each count is made
- [B6](gov-tla/B6-senate-rules-2026.11.25.svg) for the smallest module, read whole
- [B1](gov-tla/B1-constitution-2026.11.25.svg) for legislation, the Executive and Article V
- [B4](gov-tla/B4-government-2026.11.25.svg) for what is proved, checked, sampled and refuted, side by side
- [B5](gov-tla/B5-elections-2026.11.25.svg) for the one liveness property that is proved
- [B7](gov-tla/B7-npvic-2026.11.25.svg) for a module that is not constitutional text, and a purpose proved under four conditions
- [B8](gov-tla/B8-government-norms-2026.11.25.svg) for a norm, a guard the law does not impose, and what fails without it
- [C1](gov-tla/C1-how-the-modules-join-2026.11.25.svg) for how the modules join: one kernel, five mappings and a spike
- [C4](gov-tla/C4-office-rules-refinements-2026.11.25.svg) for three modules proved to agree on the office rules

Three families; the table below names each diagram.

- The corpus and its evidence: [A1](gov-tla/A1-evidence-chain-2026.11.25.svg)
- One diagram per module: [B1](gov-tla/B1-constitution-2026.11.25.svg) `Constitution.tla`,
  [B2](gov-tla/B2-judiciary-2026.11.25.svg) `Judiciary.tla`,
  [B3](gov-tla/B3-executive-2026.11.25.svg) `Executive.tla`,
  [B4](gov-tla/B4-government-2026.11.25.svg) `Government.tla`,
  [B5](gov-tla/B5-elections-2026.11.25.svg) `Elections.tla`,
  [B6](gov-tla/B6-senate-rules-2026.11.25.svg) `SenateRules.tla`,
  [B7](gov-tla/B7-npvic-2026.11.25.svg) `NPVIC.tla`,
  [B8](gov-tla/B8-government-norms-2026.11.25.svg) `GovernmentNorms.tla`,
  [B9](gov-tla/B9-office-rules-2026.11.25.svg) `OfficeRules.tla`
- The mappings between modules: [C1](gov-tla/C1-how-the-modules-join-2026.11.25.svg), all of them on one page;
  [C2](gov-tla/C2-senate-to-constitution-2026.11.25.svg) `SenateRulesToConstitution.tla`;
  [C3](gov-tla/C3-npvic-to-elections-2026.11.25.svg) `NPVICToElections.tla`, a spike;
  [C4](gov-tla/C4-office-rules-refinements-2026.11.25.svg) `ConstitutionToOfficeRules.tla`,
  `ExecutiveToOfficeRules.tla` and `JudiciaryToOfficeRules.tla`;
  [C5](gov-tla/C5-office-rules-to-government-2026.11.25.svg) `OfficeRulesToGovernment.tla`

[![How every count in the README is made](gov-tla/A1-evidence-chain-2026.11.25.svg)](gov-tla/A1-evidence-chain-2026.11.25.svg)

| Id | Diagram | What it shows |
|---|---|---|
| A1 | [How every count in the README is made](gov-tla/A1-evidence-chain-2026.11.25.svg) | The pipeline from a module to its two results files (generators that write, audits that only read), the method's five rules, the README's summary table drawn whole beside the same counts read from the fourteen named results files, every TLC row by kind and verdict, what is not proved, and the flip tests' two records side by side. **Builds only if** every README count equals its results file's, each named file is the newest of its kind, and every digest matches the current specs. |
| B1 | [Constitution.tla: legislation, the Executive and Article V](gov-tla/B1-constitution-2026.11.25.svg) | The three machines over one Executive and one sitting of Congress, each with numbered action arrows and a key of guards, mutations and flags; the thirteen properties as the header states them; how each row switches on only the machine its property reads, with the inert cells checked against state counts; the README's provisions and mutation tables whole beside the header, the Expected: line, the counterexamples and the proof hypotheses; the 20 × 15 matrix with distinct states; 14 witnesses; the liveness and deadlock rows; 14 theorems with their hypotheses; the README's findings and the session-gate finding. |
| B2 | [Judiciary.tla: one Supreme Court, the courts Congress makes, their judges and their cases](gov-tla/B2-judiciary-2026.11.25.svg) | Congress, judges, courts and cases with seven numbered arrows and the guard each mutation removes; the four flags; the README's provisions and mutation tables whole beside the header, the rows comments, the counterexamples and the proof hypotheses (`M_REESTABLISH` drawn red: the header omits `BenchFitsSeats`); the judge-side and case-side profiles; the 24 × 20 matrix with distinct states; witnesses; the two deadlock rows (no liveness); 21 theorems, 23 mutation lemmas; what TLC found in the earlier text. |
| B3 | [Executive.tla: Article II and the administrative state](gov-tla/B3-executive-2026.11.25.svg) | Three machines over one President, one Congress and the agencies it charters: the Amendment XXV inability machine (arrows ①–⑧ with a key); agencies from the six `KnownCharters` (the three `Chartered` checks evaluated at build time), head appointment, three removals and the FVRA acting chain; eligibility, impeachment, pardon, treaties, war and sessions. The README's provisions and mutation tables whole beside the header, the Expected: line, the counterexamples and the proof hypotheses; the matrix over 14 properties; 19 witnesses; the liveness rows (`ActingEventuallyEnds`: checked, not proved; one row with two agencies); 14 theorems with their hypotheses. |
| B4 | [Government.tla: the authority graph](gov-tla/B4-government-2026.11.25.svg) | The grant layer read from the module's edge sets (`Founding`, `Adds`, `Drops`, `AgencyEdges`, `CourtEdges`), nodes in `Rank` order, the edges that run back drawn below; the control layer as a holder × target table; every edge and every action of `Next` as the module writes them; the README's claims and mutation tables whole, joined to theorems and rows; the five configurations; the mutation × configuration matrix; witnesses; the liveness rows (`UnconstitutionalEdgesAreStruck`: checked, not proved); the five `Reach` claims checked, not proved, their local forms proved; the one sampled row drawn sampled; 27 theorems; the claim TLC **refuted**, with its trace; one band from `SESSION-GATE-FINDINGS-2026.11.17.md` § 5. |
| B5 | [Elections.tla: the presidential cycle](gov-tla/B5-elections-2026.11.25.svg) | The `stage` and `clock` lanes, and who acts at each stage with the guard each mutation removes (ten numbered arrows and a key); the README's provisions and mutation tables whole beside the header and the counterexamples; the matrix with one line per mutation and set of constants (529 rows on `Spec`); 24 witnesses; the liveness rows, with `ExecutiveIsFilled` **proved** by one WF1 step; 22 theorems with their hypotheses; the 24 `Mut…Admits` lemmas, inside the module and proved (until PR #16 they followed the module's first end-of-module line, and the diagram drew them red); `Elections.cfg` beside `c-cfg-safety`; one band from `MUTATION-MATRIX-FINDINGS-2026.11.17.md`. |
| B6 | [SenateRules.tla: the filibuster](gov-tla/B6-senate-rules-2026.11.25.svg) | The floor (stages, numbered steps) and each kind's cloture threshold, which only falls; the vote ladder at seven and five Senators (the diagram's arithmetic, checked against the operators at build time); the README's rule and mutation tables whole beside the module header; the mutation × property matrix with the seven- and five-Senator rows apart; the eight witnesses; the temporal rows (`MajorityPrevails`, `ReconciliationPrevails`, `NoBehaviour`: checked, not proved; two rows with two measures of a kind); the seven theorems with their hypotheses; the three TLC results files, and what differs between them. |
| B7 | [NPVIC.tla: the National Popular Vote compact](gov-tla/B7-npvic-2026.11.25.svg) | The year as a lane of six stages, with the step that leaves each and the steps taken within it; every action of `Next` with the comment above it, the stage its guard names, the flags it sets and the checks it names; the seven operators that name a mutation; the nine properties as the header states them, each a flag or a state predicate as its definition reads; the README's provisions and mutation tables whole beside the header and the counterexamples; the header's six fixed readings; the 10 × 10 matrix with distinct states; the 14 unmutated `Never…` rows, thirteen violated and one control that holds; 15 theorems with their hypotheses, four of them invariants of the proof module; the README's three findings; why there are two TLC results files dated 2026.11.29. |
| B8 | [GovernmentNorms.tla: norms over the authority graph](gov-tla/B8-government-norms-2026.11.25.svg) | A ruling, the record of what it struck, and the act on a struck edge that only the norm forbids, as three cards and two arrows; every disjunct of `NormNext` as the module writes it, with what each changes; the README's norm table and its table of what the module adds, whole, beside the module header; every property the rows run, 34 of them, by configuration (one agency, one court) and by setting (the norm in force, or not), with verdicts and distinct states, the three that fail without the norm drawn red; the `M_UPHOLD` rows, the deadlock rows and the liveness rows (`UnconstitutionalEdgesAreStruck`: checked, not proved); 10 witnesses; 30 theorems with their hypotheses, those that assume the norm apart from those that hold whatever `Norms` is, each beside `Government_proof.tla`'s theorem on the same formula; the README's three findings and what is abstracted. |
| B9 | [OfficeRules.tla: who may hold an office](gov-tla/B9-office-rules-2026.11.25.svg) | The kernel's state as five cards (`pending` and `holds`, relations of person–office pairs; `impeached`, `disqualified`; the flag `keptOffice`) with numbered arrows, the removal at `Convict` and `Acquit` dashed; every action as the module writes it beside the findings' table of what it requires and leaves open, and the guard each mutation removes; the README's property table whole beside the header, the definitions, the counterexamples and the theorems; the five mutations; the mutation × property matrix with distinct states; all 40 rows; 9 witnesses, one of them an action property; 6 theorems with their hypotheses and the 5 mutation lemmas; the two points of the proof (`Incompatibility` is not inductive as stated); the flip tests as recorded in prose only; where the mappings are drawn; what is abstracted. |
| C1 | [How the modules join](gov-tla/C1-how-the-modules-join-2026.11.25.svg) | The map: each module read, the mapping that extends it, and the module it is read as, every arrow an `EXTENDS` and an `INSTANCE` line read from `specs/`; four refinements and the table proved, the spike red and dashed. The README's sentence on the kernel, its mapping table whole and its sentence on the spike beside the same counts read from the thirteen named results files; every TLC row by kind and verdict; every theorem with its hypotheses beside the mutations under which TLC breaks the same property, and those under which it holds; each findings document's summary, bullet by bullet; what is not here (no combined spec, no liveness). **Builds only if** every README count equals its results file's, each named file is the newest of its kind, every digest matches, and each theorem assumes away exactly the mutations whose rows are counterexamples. |
| C2 | [SenateRulesToConstitution.tla: the Senate's rules read as Article I §7](gov-tla/C2-senate-to-constitution-2026.11.25.svg) | The mapping as a picture: `SenateRules.tla`'s constants and variables on the left, and one arrow for each of the 29 lines of the `WITH` clause into `Constitution.tla`'s 12 constants and 17 variables, each variable marked as held at its `Init` value or moving (`bill` alone moves). The README's step table whole beside the module header's and the findings', with a note on the row for `Pass(m)`: the README and the header give `PassChamber(m, "Senate", n)` for some `n`, the findings give `N`, the count `PassRefines` proves it with; every case of the proof's `StepRefines`; the README's property table beside the rows' verdicts; the three properties under each mutation; all 19 rows; 3 witnesses; 3 theorems with their hypotheses; the finding as two cards (`Pass(m)` is a `PassChamber` for some count, proved; with the bill's own count, a counterexample under `M_NO_MAJORITY`); `Constitution.tla`'s eight assumptions each with the lemma that proves it, and the two `Cardinality` bridge lemmas; what is not shown. |
| C3 | [NPVICToElections.tla: a spike](gov-tla/C3-npvic-to-elections-2026.11.25.svg) | Its status first: 7 rows checked, no proof module, not a refinement, nothing proved. The instance as a picture, one arrow per line of the 42-line substitution, sorted as read from `NPVIC.tla`, set by the reading, or not mapped. Where the appointment is not a step: one `Appoint(s)` of `NPVIC.tla` against two `Appoint(e, c)` of `Elections.tla`, with the state between that nothing maps to; and the calendar, with readings A, B and F. Both `Appoint` actions as written; the findings' tables whole beside the verdicts read; every row, drawn as holding, a counterexample on purpose, or the witness; the `PROOF-GAPS.txt` line whole; the findings' options and what was not checked. |
| C4 | [The three refinements into the kernel](gov-tla/C4-office-rules-refinements-2026.11.25.svg) | `ConstitutionToOfficeRules.tla`, `ExecutiveToOfficeRules.tla` and `JudiciaryToOfficeRules.tla` side by side: the counts in three records; the kernel's four constants and five variables with the three mappings proved up into it; each `WITH` clause line for line with `holdsBar`, `pendingBar` and the office names as written; each header's table of which step is which kernel step; all 31 rows, grouped as the mutations that break `Refines` (each a hypothesis of the theorem) and those that leave it standing; the findings' § 3 table whole and its three unexpected entries; the witnesses, and `KSafety` checked, not proved here; the three theorems; `HoldsIs` and `PendingIs`; where the modules differ (§ 4, whole); the `UNION` fault the prover caught and all nine rows passed (§ 6); what is not here. |
| C5 | [OfficeRulesToGovernment.tla: a table, not a refinement](gov-tla/C5-office-rules-to-government-2026.11.25.svg) | The table as a picture: for each of the eight proved rows, the kernel step in its simple case, an arrow carrying the row and its theorem, and the act of `Government.tla` with the edge it fires. The six rows violated on purpose, red and dashed, each with why there is no act, and the findings' four reasons no refinement exists. Every substitution of `G0` and `G(e, x25)`; all 24 rows in three groups; the ten witnesses, one for each act the holding rows name; the eight theorems, each its step lemma and one step of temporal logic; the findings' two tables whole. |

A release is a version tag; each one carries every diagram as a file, with checksums and the pins it was drawn
from, so a diagram can be cited by release and fetched after the tree has moved on: see
[the releases](https://github.com/scottcochran/gov-tla/releases). One release at a time is served at
<https://scottcochran.github.io/gov-tla/>, where a diagram opens as an SVG with its links and its style.
**GitHub's file viewer shows an SVG as an image, without its links or its style**, and so does the embed above.

## An additional visualization

[Who answers to whom: the authority graph of 2026](../visuals/Government_authority_poster_2026.svg) is a
24 × 36 in print poster of the authority graph of `Government.tla`, as amended through 2026: 40 edges of authority
among the People, the States, the text and the government. It draws the graph's two layers apart. The grant layer
(18 edges, where authority comes from) is a chain read top to bottom, from the Constitution to the courts. The
control layer (22 edges, how the branches check each other) is one arrow per direction between branches, its width
the number of checks, with the checks listed beside it. Below them are the two amendments in the model that move
text edges (XVII and XXV), and the edges that statutes add and courts strike.

It is not one of the fifteen diagrams, and nothing under "What is checked", below, covers it.
[`visuals/authority_poster.py`](../visuals/authority_poster.py) writes it, not this generator: the edges come from
TLC, the layout and the plain names of the edges from the script, which stops if the model has an edge the layout
does not place. It has no links, and it adapts to light and dark as the diagrams do. It is not a release asset: the
Pages site serves it from the tree at the release's tag, at `visuals/…`. B4 draws the same module from its edge
sets, with its rows and theorems. The root README says
[how the poster is made](../README.md#visualsauthority_posterpy).

## Where the content comes from

The corpus is the tracked tree of this repository at one commit, the state of record: the diagrams are drawn
against `main` at `d3c9aed` (2026.11.20), tracked files only. The records are the modules and proof modules in
`specs/`, the row lists in `rows/`, the results files in `results/`, the root README, the findings in `docs/` and
`PROOF-GAPS.txt`. Every statement on a diagram traces to one of them, cited on the card or in the table, and each
diagram's footer lists its sources. Untracked files are not records and are never drawn from.

Counts, verdicts, mutation-by-property matrices, theorems and their hypotheses are read at build time through
[`gov-tla/src/corpus.py`](gov-tla/src/corpus.py), so they are the files' and not copied numbers. The results file
each module's diagram reads is named in `corpus.RESULTS`, never chosen as the newest: a new results file changes no
diagram until `corpus.RESULTS` names it, and A1 fails to build until it does.

Where a record has a table, the diagram draws all of it: every row and every column. Where two records disagree (a
README table and a results file, a module header and the README), the diagram draws what each says, marks the
disagreement red, and does not reconcile them. A cross-reference the records do not make is headed as the diagram's
own, and a number no record states is labelled illustrative.

The statuses are the README's words: *checked*, *proved*, *sampled* and *refuted*, with *checked, not proved* for
liveness and `Reach` claims. A liveness property, a global `Reach` claim or a witness is never drawn as proved, and
a sampled row is never drawn as checked.

**Drawn 2026.11.25**: seven diagrams, A1 by hand and B1–B6 by six drawing agents in parallel, one per module, each reviewed in both themes and its reported inconsistencies checked against the files. Drawing surfaced ten verified findings and seven unchecked leads, none of which changes a verdict: see [FINDINGS-2026.11.25.md](FINDINGS-2026.11.25.md). No record was changed to match a diagram.

**Amended 2026.11.25** for the Elections proof fix (PR #16, `a6e724e`; [`docs/ELECTIONS-PROOF-TERMINATOR-FINDINGS-2026.11.25.md`](../docs/ELECTIONS-PROOF-TERMINATOR-FINDINGS-2026.11.25.md)). `Elections_proof.tla` now ends after its 24 mutation lemmas, and `results/Elections-proof-results-2026.11.26.txt` proves 1,145 obligations. `corpus.RESULTS` names that file, and two diagrams are amended against `a6e724e`: their footers say so, and their links out open that commit (`corpus.PIN_ELECTIONS_FIX`). **A1** counts 1,145 for Elections and 6,965 in all. **B5** draws the lemmas inside the module and proved. B1–B4 and B6 read nothing that changed, and were deliberately not amended then: they regenerated byte for byte. Finding 1 of [FINDINGS-2026.11.25.md](FINDINGS-2026.11.25.md) is marked fixed.

**Amended 2026.11.29** for four TLC rows at medium constants (`e2f07a5`; [`docs/MEDIUM-CONSTANTS-FINDINGS-2026.11.29.md`](../docs/MEDIUM-CONSTANTS-FINDINGS-2026.11.29.md) § 5). The Executive row list gained one row, Government's one and SenateRules' two; each holds. `scripts/tlc_rows.py` wrote the three modules' results files of 2026.11.29, and their proof results files were regenerated to cite them: no spec or proof module changed, and every obligation count is the same. `corpus.RESULTS` names the six files, and four diagrams are amended against `e2f07a5`: their footers say so, and their links out open that commit (`corpus.PIN_MEDIUM_ROWS`). **A1** counts 209, 566 and 53 rows, and 2,160 in all; it carries both amendments and links at `e2f07a5`, which holds the Elections fix too. **B3** draws `l-live-acting-2agencies` among the liveness rows, and says that the proof module's header, which is older, still speaks of one agency. **B4** draws a fifth configuration, afp, with its one row on `Safety`. **B6** draws the two rows with two measures of a kind, and the named results file beside the two of 2026.11.19. B1, B2 and B5 read nothing that changed: they regenerate byte for byte; B1 and B2 keep `d3c9aed`, and B5 `a6e724e`.

**Drawn and amended 2026.11.29** for `NPVIC.tla` (PR #24). **B7** is new, drawn against `6229dd1`, the merge of `main` into the pull request: it holds the module, its proof, its results files and its README section, and the results files of 2026.11.29 that the amendment above names; its file name carries the family's date, 2026.11.25. `corpus.MODULES` and `corpus.RESULTS` name the seventh module, and two diagrams are amended against the same commit (`corpus.PIN_NPVIC`), their footers saying so, each beside its earlier amendments. **A1** draws seven modules and fourteen results files, and counts 2,277 rows and 7,756 obligations in all. **B4** quotes the opening of README § `Government.tla`, which now names `Constitution.tla`, `Judiciary.tla` and `Executive.tla` where it said "The other three modules". B1–B3, B5 and B6 read nothing that NPVIC changed: they regenerate byte for byte and keep their pins. Drawing B7 stopped the build once: the README's summary table counted 13 witnesses for NPVIC where the results file has 14 unmutated `Never…` rows, one of them a control that holds. The README was corrected, and says which row it is.

**Drawn and amended 2026.12.04** for `GovernmentNorms.tla` (PR #36). **B8** is new, drawn by one drawing agent against `c11baa1`, the commit of the pull request that holds the module, its proof, its row list, its newest results files of 2026.12.04 and its README section; its file name carries the family's date, 2026.11.25. It was reviewed in both themes. `corpus.MODULES` and `corpus.RESULTS` name the eighth module, and one diagram is amended against the same commit (`corpus.PIN_NORMS`), its footer saying so beside its earlier amendments. **A1** draws eight modules and sixteen results files, and counts 2,439 rows and 8,302 obligations in all. B1–B7 read nothing that the module changed: they regenerate byte for byte and keep their pins; B4 reads README § `Government.tla`, which is unchanged and now ends at the new section's heading. `GovernmentNorms.tla` extends `Government.tla` and edits nothing in it, so B4's records did not move. Drawing B8 stopped the build before it began: the diagrams' reader takes only lowercase row names, and the module's first row list carried property names in capitals. The rows were renamed and run again, with the same verdicts and state counts. Drawing B8 then found two things the records said loosely, and both records were corrected before the diagram was pinned: the module header and the proof header named `ActsFollowEdges` as failing without the norm and not `EveryActIsAnEdge`, its conjunction with `ActsByHolders`; and the proof header and the README said `Government.tla`'s two action properties were checked here and not proved, where with the norm they followed from the refinement. The headers name all three properties now, and the two action properties are theorems of the proof module, whatever `Norms` is. Each correction made new results files, so `results/` holds three TLC files and three proof results files for the module; B8 and A1 read the newest of each, and the earlier ones are not drawn.

**Drawn 2026.12.04** for the kernel, the mappings and the spike (PRs #37 to #40). **B9** and **C1** to **C5** are new, first drawn against `67e83a1`, the merge of PR #40 into `main`: it holds `OfficeRules.tla`, the five mappings and `NPVICToElections.tla`, with their proofs, row lists, results files of 2026.12.04, README sections and findings. C1 was drawn by hand and the other five by five drawing agents in parallel, one per diagram, each looked at in both themes; their file names carry the family's date, 2026.11.25. C is a new family, of mappings between modules, and C1 is its gate as A1 is the corpus's: the README lists these seven modules below its summary table, so A1 does not draw them, and `corpus.MODULES` is unchanged. `corpus.RESULTS` names their thirteen results files, and `corpus.KERNEL`, `MAPPINGS` and `SPIKES` the modules. A1 and B1 to B8 read nothing that changed and regenerate byte for byte. Drawing found seven things the records say loosely or wrongly, none of which changes a verdict; each is drawn as the records have it, in red where two records disagree, and no record was changed: see [FINDINGS-2026.12.04.md](FINDINGS-2026.12.04.md).

**Redrawn 2026.12.05** against the corrected records. Commits `e94281c` and `3679df4` fixed what the drawing had found: a tenth witness in `OfficeRulesToGovernment.tla` (24 rows), the count in the Senate mapping's step table, a citation, and several sentences of the README and the three findings documents; the three modules whose text changed have results files of 2026.12.05. `corpus.PIN_COMPOSITION` and `corpus.RESULTS` moved to the second of them and to those files, and B9 and C1 to C5 are drawn against it: what they drew in red is gone, and C5 draws ten witnesses. No release held the first drawing, so these are not marked as amended. A1 and B1 to B8 read nothing that changed and regenerate byte for byte.

**Amended 2026.12.05** for `PROOF-GAPS.txt`. **A1** reads that file, which gained its one line with the spike (PR #39): A1 has said since then that it lists one module without a proof module, where it said none, while its footer and its links stayed at `c11baa1`, which has no such line. A1 is now amended against `3679df4` (`corpus.PIN_COMPOSITION`): its footer says so, its links out open that commit, and the sentence names the module, `NPVICToElections.tla`, which opens C3. Nothing else on A1 changed: its eight modules, sixteen results files and every count are the same. B1 to B8 regenerate byte for byte.

**Amended 2026.12.06** for two witnesses in `OfficeRules.tla`. The module gained `NeverImpeachedInOffice` (someone awaits trial and still holds an office) and `NeverConvictedOfTwo` (a step convicts someone who holds two offices at once), the two cases the claim register had listed as checked by no row. No action, guard, property or theorem changed, but the module's digest did, so the kernel and the four modules that instantiate it have results files of 2026.12.06. `corpus.RESULTS` names those ten files, and **B9**, **C1**, **C4** and **C5** are amended against `07b7d9c` (`corpus.PIN_KERNEL_WITNESSES`), the commit that holds them: each footer says so and each link out opens that commit. **B9** draws 40 rows and 9 witnesses. `NeverConvictedOfTwo` is an action property, so its row is a `PROPERTY` row with no state count, the kernel's only one; B9 expected every row to be an `INVARIANT` row, and now records the exception by name (`ACTION_WITNESSES`). **C1** gives the kernel 40 rows, as the findings' § 1 table now does. **C4** and **C5** draw nothing new: their results files and digests moved and every count is the same. A1, B1 to B8, C2 and C3 read nothing that changed and regenerate byte for byte.

**Read through 2026.12.05.** B9 and C1 to C5 were each read whole at full size in both themes, by one reader per diagram that had not drawn it, and what read badly was fixed in the diagram's own module: sentences that said the opposite of what they meant or miscounted, labels cut by a table's rules, words orphaned on a line, cards left half empty. No check was loosened and no record changed. In these six diagrams a table's column rules now stop at its group rows (`Canvas.group_rules`); A1 and B1 to B8 are drawn as before and regenerate byte for byte.

## What is checked

The diagrams are a second reading of the records, and the generator is strict about it. Every reader in
`corpus.py` and in a diagram's module parses strictly and raises on a shape it does not expect, so the generator
prints `ERROR` and the build fails, the way a gate fails. A1 is the gate for the corpus as a whole.

| Diagram | What must hold, or the build fails |
|---|---|
| A1 | every count in the README's summary table equals the count read from the module's named results files; each named results file is the newest committed one of its kind (the rule of `scripts/compare_results.py`); every digest on a results file's `Modules:` line is the sha256 of that file in `specs/` now, and its `Rows:` digest that of the row list; each proof results file names the module's TLC results file by its sha256; every TLC row is as expected, and of a kind and verdict the table draws |
| B1 | the README section parses in the shape drawn (its two tables, the Abstracted and Safety paragraphs, the witness list, the Liveness and Rows paragraphs); the module header's `MUTATIONS` list gives a "Breaks" clause for each mutation, and the thirteen properties are those of the module's `Safety`; the rows header's sentence on inert cells reads as drawn |
| B2 | the results files, the README section (both tables, Abstracted, the witness list, Rows), the module header (`PROPERTIES`, `MUTATIONS`, `WITNESSES`, `ABSTRACTED`, `LIVENESS`), the row list's section comments and the proof module's `Inv…` definitions and `Mut…` lemmas all parse in the shape drawn |
| B3 | every row is as expected; the results files' digests are those of `specs/` and `rows/` now, and the proof results file names the TLC results file by its sha256; the README section's tables and lists parse in the shape drawn; the module header and the `Expected:` line name a broken property for every mutation the results file runs; `KnownCharters` holds six charter records of the shape drawn; every liveness row's constant overrides are ones the diagram explains, one row alone overrides `Agencies`, and the proof module's sentence on the rows that check liveness reads as quoted |
| B4 | the named results files are the newest of their kind, with the digests of `specs/` and the row list now, and every row as expected; every row's configuration, from its name, matches its constants, `constraint=LawRowsBound` is on exactly the `a-` rows, and every row falls in exactly one band drawn; the module's edge sets, `Rank`, `Fixed`, `Challengeable`, `IsInert` and the `Fire(…)` argument of every action parse, and `Next` names exactly the actions drawn; in the README section, every local form has a theorem and no global form has one; `SESSION-GATE-FINDINGS-2026.11.17.md` § 5 and the two spec lines it cites read as drawn |
| B5 | the results files, the README section and its findings, the module header's `MUTATIONS`, its `Stages` and `Clocks`, the `CONSTANTS` of `Elections.cfg` and the row list's `# const:` block all parse in the shape drawn |
| B6 | every row is as expected and none is sampled; the README summary table's `SenateRules` counts equal those read from the results files; the results files' digests are those of the files in the tree now, and the proof results file names the TLC results file by its sha256; the README section parses in the shape drawn; the witnesses the module header names are the witness rows of the results file; the threshold operators drawn as arithmetic are defined in the module as drawn; the two temporal rows with two measures of a kind carry the override and the expectation quoted, and no other temporal row has an override; the named TLC results file holds every row of the later file of 2026.11.19, with the same verdict and state count, and those two rows more |
| B7 | every row is as expected, and none is temporal or sampled; the README summary table's `NPVIC` counts equal those read from the results files; the results files' digests are those of the files in the tree now, and the proof results file names the TLC results file by its sha256; the README section has the blocks `README_SHAPE` records, in order; the module's `Stages` are `STAGES`, the actions `Next` names are `ACTIONS`, the steps that move `stage` run the lane in order and return, and the operators that name a mutation are `CHECKS`, each with those mutations; the mutations of the results file, the header and the README table are the same; `Safety` conjoins the header's properties; the unmutated `Never…` rows are violated and holding as `WITNESS_SPLIT` records, and the README's sentence on them reads as drawn |
| B8 | every row is as expected and none is sampled; the README summary table's `GovernmentNorms` counts equal those read from the results files; the results files' digests are those of the files in the tree now, and the proof results file names the TLC results file by its sha256; the README section has the blocks `README_SHAPE` records, in order, and the module header and the proof header the paragraphs `HEADER_SHAPE` and `PROOF_HEADER_SHAPE` record; the disjuncts of `NormNext` are `ACTIONS`, `Defy` alone names `Abides`, and `struck` and `defied` are primed only where drawn; the row list's sections are `ROW_SECTIONS`, and each row's name matches its constants, mutation, spec and section; with the norm every property holds, and without it the counterexamples are exactly `FAILS_WITHOUT_NORM`, in both configurations, as the README's first finding names them; the witnesses are all violated, and the `M_UPHOLD`, deadlock and liveness rows are as recorded; the theorems that assume the norm are `THEOREMS_WITH_NORM`; `SafetyWithoutTheNorm` is `Government_proof.tla`'s `LocalSafety` without `NOT_WITHOUT_NORM`; the README's sentence that no claim is made about any official reads as quoted |
| B9 | every row is as expected, none sampled; the README's sentence on the kernel gives the counts read from the results files, and the findings' § 1 row the same; the digests are those of the tree now and the proof results file names the TLC results file by its sha256; `Next` names exactly `ACTIONS`, each action names the guards in `ACTION_GUARDS` and each mutation is the first disjunct of the one guard in `GUARD_OF`; the header, the README table, the row list and the results file give the same five mutations, four properties and nine witnesses; the row list's rows are the results file's in order; every theorem is `Spec => []P`, and there is one `Mut…Admits` lemma per mutation; findings § 2 gives `Impeach` the requirement `IMPEACH_REQUIRES` records, which the module's two conjuncts bear out; the README section, the two headers and findings §§ 1, 2 and 7 have the blocks recorded |
| C1 | the README's sentence on the kernel, its mapping table and its sentence on the spike give the counts read from each module's named results files; each named file is the newest committed one of its kind; every digest on a `Modules:` or `Rows:` line is that of the file in the tree now, and each proof results file names the module's TLC results file by its sha256; every row is as expected, and of a kind and verdict the table draws; each of the six modules `EXTENDS` the one module and `INSTANCE`s the other as `JOINS` records, no other module of `specs/` has an `INSTANCE`, and each results file's `Modules:` line covers both modules joined; a refinement states `Refines == X!Spec` and has a theorem `Spec => X!Spec` (`KIND`); the spike has no proof module and is `PROOF-GAPS.txt`'s one line; each theorem's `Mut` hypotheses are exactly the mutations under which a row breaks the property it proves; the findings documents' summaries have the bullets counted and still hold the sentences quoted |
| C2 | every row is as expected; the README mapping table's row equals the results files; the digests and the proof results file's citation as above; the `WITH` clause is `WITH`, line for line, and its targets are every constant then every variable `Constitution.tla` declares, in order; every variable but `MOVES` is given the value `Constitution.tla`'s `Init` gives it; the README's step table is the module header's in its first row; for `Pass(m)` the README's cell is `README_PASS` and the header's `HEADER_PASS`, both opening with `STEP_PASS`, and the findings' is `STEP_PASS_PROOF`; the cases of `StepRefines` are `STEP_CASES`; each of `PROPS` runs once under each of `MUTS`, and the rows that do not hold are exactly `FAILS`; the README property table's third column equals the rows' verdicts under `M_NO_MAJORITY`; the theorems' hypotheses are `THEOREM_HYPS` in three records; `Constitution.tla`'s named assumptions are `ASSUMPTIONS`, each proved; the findings' § 3 table equals the results file |
| C3 | every row is as expected, none sampled or mutated; `corpus.RESULTS` names no proof results file, `PROOF-GAPS.txt` names this module alone, and there is no proof module; the README's count of rows equals the results file's; the `Modules:` line is the three modules at the tree's digests; the substitution is `SUBSTITUTION`, line for line, over `Elections.tla`'s constants and variables in declared order, and every unmapped variable equals its `Init` value; the holding, counterexample and witness rows are `HOLD`, `COUNTER` and `WITNESS`; the diagram's evaluation of `AppointmentOpen` under each reading agrees with its row's verdict; the module header's sentence on how the readings differ is `HEADER_DIFFER`; the findings document has its blocks in order, its closing note included, and its quotation is `NPVIC.tla`'s header word for word, at the lines it cites |
| C4 | for each of the three: every row is as expected, the digests and the citation as above, the README mapping table's row and findings § 1's row equal the results files; the one theorem proves `Spec => K!Spec` under hypotheses that are, in order, exactly the COUNTEREXAMPLE rows on `Refines`, the README second table's list and findings § 3's first list, and § 3's "which hold" list is exactly the HOLDS rows; each `WITH` clause is `WITH`, line for line, over the kernel's constants and variables in declared order; findings § 3's three unexpected entries are borne out by the rows, and the README's first "What it shows" entry and findings § 1 each end with the recorded sentence on Judiciary's two re-check mutations; § 6's code block is `FIRST_DRAFT`, and the module's `holdsBar` now is that with one pair of parentheses and nothing else; the headers, the README section and findings §§ 1, 3, 4, 6 and 7 have the blocks recorded |
| C5 | every row is as expected, unmutated, a PROPERTY row of `Spec`; the README mapping table's row and findings § 1's row equal the results files; the digests and the citation as above; the rows fall into exactly `HOLDING`, `VIOLATED` and `WITNESSES`, of the sizes the README states in words; each holding step property has a theorem under `OfficesAre` alone, and no violated row or witness has one; the acts and edge each holding step formula names equal findings § 5's first table, cell by cell; each witness denies the act recorded, and the acts no witness denies are exactly `ACTS_WITHOUT_WITNESS`, which is empty; `G0` and `G(e, x25)` substitute for every constant and variable `Government.tla` declares, in its order |

A disagreement between two records is not a failure of the build. It is drawn, as above, and reported in
[FINDINGS-2026.11.25.md](FINDINGS-2026.11.25.md) and [FINDINGS-2026.12.04.md](FINDINGS-2026.12.04.md).

The generator also prints a `WARNING`, which CI and the regression check treat as a failure, if:

- two lines of text overlap, a line leaves the canvas, or two cards or tables overlap without one holding the
  other;
- an `id` is drawn twice on one diagram;
- a link names an anchor its diagram does not draw, a diagram the manifest does not list, an anchor the manifest
  does not list for that diagram, or another diagram with no anchor at all;
- a link out is not to a file of this repository at the diagram's pinned commit;
- link markup is left as text in an output.

And it prints a `NOTE` and exits 1 when a diagram's anchors moved and the committed manifest was stale (see
Links, below).

## The diagrams in detail

Each B diagram opens with a status strip: the module with its TLC status (rows, all as expected), its proof status
(obligations, all proved) and what is checked but not proved. Below it are the module's machines as a picture, the
README's tables whole beside the module header, the mutation × property matrix, the witnesses, the liveness and
deadlock rows, the theorems with their hypotheses, and the findings.

The colours mean the same on every diagram: blue is proved, and the text as written (`Mut = "none"`); teal the
mechanism, and checked; green a witness; amber checked, not proved; violet a mutation; red a counterexample, a gap
or a refuted claim; brown the People, the States and electors; pink a finding; grey what is abstracted, external
or sampled. A solid arrow carries authority or data. A dashed arrow is a removal, a denial, or a path that only
removes authority: a veto, a removal, a court striking a law.

Each diagram adapts to light and dark themes (`prefers-color-scheme`; renderers without CSS fall back to light).
In the light theme the page behind the cards is a grey matched to the mean luminance of the content, `#ececec`, as
in riemann-diagrams; [PAGE.md](PAGE.md) records how that was measured and how to measure it again.

The diagrams embed no fonts. Text is set in Helvetica, Arial or Liberation Sans and code in DejaVu Sans Mono, Menlo
or Consolas, whichever the reader's machine has, and is wrapped and boxed by the advance widths of Liberation Sans
in [`metrics.py`](gov-tla/src/metrics.py).

## Links

The diagrams link to each other and to the sources they draw, following the `linking-posters` method of the
proof-posters plugin (`plugins/proof-posters/skills/linking-posters/` in riemann-diagrams). Open a diagram on its
own in a browser, as the Pages site serves it, to follow them. Inside an `<img>`, as this README embeds A1, or in
GitHub's file viewer, a diagram draws the same and links nowhere.

**What a link opens.** Names are linked, not prose: a name in code font, and A1's counts.

| From | To |
|---|---|
| A name a diagram anchors (a mutation, a property, a theorem, a row, an action's card) | that row or card, on the same diagram |
| Any other name the diagram's module declares or defines, or a row name of its row list | its line in the module, proof module or row list, at the pinned commit |
| A module's file name (`Executive.tla`) | that module's diagram, at its top; on its own diagram, the file at the pin |
| A file name (`scripts/tlc_rows.py`, `results/…`, `README.md`) | the file at the pinned commit |
| A B diagram's header label (`GOV-TLA · B3`) | that module's row in A1's summary table; for B9 and C2 to C5, whose modules A1 does not draw, the module's row in C1's table, or C1's top |
| A1: a module name; its mutation, witness and theorem counts | the module's diagram: its top, its mutation table, witness table, theorem table |
| A1: a row or obligation count | the results file that lists the rows or states the count, at the pin |

A module diagram links a name only within its own module. The modules are independent, and a name declared in two
of them (`president`, `Senators`, `Elect`) is two things, so it is never linked from one module's diagram to
another's. A1, which is no one module's, links a name to the one diagram that anchors it, or to the one module
that defines it; it looks among B1 to B8, as it did before there were others, and C1 among all of them.

A mapping's diagram may also link a name into the modules the mapping reads (`lib.POSTER_READS`), where only one
of them has the name and the mapping does not. C4 is a diagram of three modules (`lib.POSTER_MODULES`): a name is
theirs where only one of the three has it.

**Anchors.** Every diagram's header is `#top`. A card titled with one code-font name, and a table row whose first
cell is one, take that name as their id: `B1-constitution-2026.11.25.svg#M_ORIGIN`. Where a name is drawn twice,
the first drawn keeps it. Each B diagram also anchors four lists by name: `#mutations`, `#matrix`, `#witnesses`
and `#theorems`. The ids are the sources' own names, so a link stays good when a layout changes.

**The pin.** Every link out is to `github.com/scottcochran/gov-tla/blob/<PIN_COMMIT>/…`, where
`corpus.PIN_COMMIT` is the commit `lib.STATE` names (`d3c9aed`). Line numbers are read from the file at that
commit (`git show`), not from the tree, so a link lands on the line the diagram drew even after the file moves on.
An amended diagram's links open the commit it is amended against instead: B5's open `corpus.PIN_ELECTIONS_FIX`
(`a6e724e`), and A1's, B3's, B4's and B6's open `corpus.PIN_MEDIUM_ROWS` (`e2f07a5`). A1's, B9's and C1's to C5's open
`corpus.PIN_COMPOSITION` (`3679df4`), the commit they are drawn against, but for B9, C1, C4 and C5, amended since:
theirs open `corpus.PIN_KERNEL_WITNESSES` (`07b7d9c`).

**The manifest and the second run.** `gov-tla/manifest.json` lists every diagram's anchors and its links by kind.
A diagram links to another's anchor only when the committed manifest lists it. When a run moves any diagram's
anchors, the generator updates the manifest, prints a `NOTE` line and exits 1. Run it again, and the links follow.
A run whose anchors did not move needs no second run.

**Where you land.** The target is framed when it opens: a card or list shows an amber halo, and a row is
recoloured amber. The frame pulses three times and then stays. Under `prefers-reduced-motion` it does not pulse.
A renderer that runs no CSS shows the diagram exactly as before: the light and dark renders are pixel-identical to
the unlinked diagrams.

```bash
# Every link lands: parse every output, no duplicate id, every target exists and is framed, every link out pinned.
# It reads proof-posters.toml at the root of the repository.
uv run --no-project --python 3.12 python <riemann-diagrams>/plugins/proof-posters/skills/linking-posters/scripts/check-links.py
```

The generator makes the same checks and prints a `WARNING` for any failure, so the regression check fails on a
link that lands nowhere.

## Regenerating

```bash
# Generate (all, or by id). The interpreter is pinned: Python 3.12 changed sum() over floats, which moves
# coordinates, so the family is generated under 3.9 and regenerates byte for byte only under it.
uv run --no-project --python 3.9 python diagrams/gen-gov-tla-family.py [A1 B1 ...]

# Render both themes, whole or cropped, to look at (light: rsvg-convert; dark: headless Chrome)
SK=<TOPAK>/skills/generating-corpus-diagrams/skills/generating-corpus-diagrams
uv run $SK/scripts/render.py A1 --family-dir diagrams/gov-tla
uv run $SK/scripts/render.py A1 --family-dir diagrams/gov-tla --needle "The flip tests" --h 900 --width 1800

# The regression check: regenerate everything; any change not declared with --expect is a finding
uv run $SK/scripts/regen_check.py --generator diagrams/gen-gov-tla-family.py --family-dir diagrams/gov-tla [--expect B5]
```

The generator needs only the standard library. The output is deterministic under the pinned interpreter: unchanged
inputs give unchanged bytes, so a diff in an SVG after regenerating means something a diagram reads has moved
under it. Any `ERROR`, `WARNING` or `NOTE` line is a failure. After a change, look at the result in both themes.

A change that the regression check reports as **unexpected** means something a diagram reads has moved: a
results file, a row list, a spec, the README's tables, or the library. Read the diff before amending or restoring.
A diagram that changes because its input moved is a finding until someone decides to amend it. An amended diagram
says so in its footer and links out at the commit it is amended against.

## CI, releases and the Pages site

Three workflows, adapted from riemann-diagrams':

- **`diagrams.yml`** runs on every pull request and push to `main`. It regenerates the family under Python 3.9
  and fails on any `WARNING`, `ERROR` or `NOTE` line. It also fails on any difference from the committed SVGs and
  manifest, and on any link `check-links.py` rejects. The script is fetched from riemann-diagrams at a pinned
  commit and checked by its sha256.
- **`release.yml`** runs when the custodian pushes an annotated `vMAJOR.MINOR.PATCH` tag on `main`. It runs
  `diagrams.yml` on the tag, then creates a GitHub release. The release holds the SVGs and `pins.json`, which
  records the tag, the state-of-record commit, the generator's commit and the run. It also holds `SHA256SUMS`
  over all of them, and notes that open with the tag's message. Then it calls `pages.yml`.
- **`pages.yml`** publishes one release to GitHub Pages. It checks the tag's SVGs against the release's
  `SHA256SUMS` before it deploys, so the diagrams on the site are the release's. It serves the SVGs at
  `diagrams/gov-tla/…`, the paths they have in the tree, and an index: this README, rendered, above the list of
  diagrams. It also serves the one additional visualization, the authority poster, at
  `visuals/Government_authority_poster_2026.svg`: the file at the tag, which no release holds and `SHA256SUMS` does
  not sum. It ends by reading `pins.json` back from the site, and fails unless the site names the tag. Run it by
  hand from `main` with an existing tag to republish a release.

To release, tag `main` and push the tag. The message says what changed and which diagrams a reader must re-read:

```bash
git tag -s v0.1.0 -m "v0.1.0: …" && git push origin v0.1.0
```

Two scripts of the proof-posters plugin's `cutting-releases` skill read the same `proof-posters.toml`. Before a
tag, `release-facts.py` prints what moved since the last one (the pins, the manifest's link counts, the names
`[build].expected_names` lists, the commits) and suggests MINOR or PATCH. After the release, `verify-release.py`
checks each SVG named in the release's `SHA256SUMS` against the tree at the tag, and that `pins.json`, in the
release and on the site, names the tag. It does not check the authority poster.

```bash
CR=<riemann-diagrams>/plugins/proof-posters/skills/cutting-releases/scripts
uv run --no-project --python 3.12 python $CR/release-facts.py            # from the last tag to HEAD
uv run --no-project --python 3.12 python $CR/verify-release.py v0.1.4
```

The site holds one release at a time; every release stays on its release page. Diagrams opened from the site
are served as `image/svg+xml`, so their links and target frames work there.

## Files

| File | What it is |
|---|---|
| `gen-gov-tla-family.py` | the generator; writes the diagrams and `gov-tla/manifest.json` |
| `gov-tla/*.svg` | the fifteen diagrams, named `<id>-<slug>-<date>.svg` |
| `gov-tla/manifest.json` | one entry per diagram: its file, title, anchors and counts of links within it, to other diagrams and out to the sources; the registry the links between diagrams are resolved against, and the list the Pages index is written from |
| `gov-tla/src/lib.py` | the drawing library: measured and wrapped text, cards, tables, arrows, two themes, anchors and links, the overlap and link checks |
| `gov-tla/src/metrics.py` | the advance widths of Liberation Sans that text is measured by |
| `gov-tla/src/corpus.py` | the build-time reads: the results files, the row lists, the README's summary table; `RESULTS`, the results file each module's diagram reads; `KERNEL`, `MAPPINGS` and `SPIKES`, the modules below that table, with readers for the README's sentences and mapping table; `PIN_COMMIT` and the later pins, the commits the links out open |
| `gov-tla/src/d_a1_evidence_chain.py` | A1, and the checks that make it the gate |
| `gov-tla/src/d_b1_constitution.py` … `gov-tla/src/d_b9_office_rules.py` | B1 to B9: one module per diagram, holding its reads, its checks and its layout |
| `gov-tla/src/d_c1_how_the_modules_join.py` | C1, and the checks that make it the gate for the kernel, the mappings and the spike |
| `gov-tla/src/d_c2_senate_to_constitution.py` … `gov-tla/src/d_c5_office_rules_to_government.py` | C2 to C5: one module per diagram of a mapping |
| [`gov-tla/src/AUTHORING.md`](gov-tla/src/AUTHORING.md) | the family's binding rules: the records, the vocabulary of claims, the visual language, the library's calls |
| [`../proof-posters.toml`](../proof-posters.toml) | at the root of the repository: where the proof-posters plugin's `check-links.py`, `release-facts.py` and `verify-release.py` find this family's outputs, manifest, pins and releases |
| [`PAGE.md`](PAGE.md), `measure-page.py` | how the light page's grey was chosen, and the script that measures it |
| [`FINDINGS-2026.11.25.md`](FINDINGS-2026.11.25.md) | what drawing the family found in the records |
| [`FINDINGS-2026.12.04.md`](FINDINGS-2026.12.04.md) | what drawing B9 and C1 to C5 found in the records |

## Attribution

* **The records** the diagrams draw are this repository's: the modules, proofs, row lists, results files, README
  and findings. The text of the United States Constitution that the modules state is in the public domain
  ([NOTICE](../NOTICE)).
* **The method** is TOPAK's `generating-corpus-diagrams` skill
  (`skills/generating-corpus-diagrams/skills/generating-corpus-diagrams/` on TOPAK's `main`), whose `render.py`
  and `regen_check.py` the commands above run. The family's binding rules are
  [`gov-tla/src/AUTHORING.md`](gov-tla/src/AUTHORING.md).
* **The drawing library** ([`lib.py`](gov-tla/src/lib.py), [`metrics.py`](gov-tla/src/metrics.py)) is ported from
  TOPAK's `diagrams/topak/src/` (the same author, at TOPAK commit `e25dcf4`).
* **The links** follow the `linking-posters` method of the proof-posters plugin in riemann-diagrams (the same
  author), and are checked by its `check-links.py`.
* **The light page's grey** is chosen by riemann-diagrams' method, with its `tools/measure-page.py` extended to
  pool several diagrams ([PAGE.md](PAGE.md)).
* **The workflows** are adapted from riemann-diagrams'.
