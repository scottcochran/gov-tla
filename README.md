# gov-tla

A TLA+ model of the *procedural* core of the United States Constitution.

This is an exercise, not law. The Constitution is, for the most part, a set of
state machines gated by supermajorities. These specs model those machines,
check with TLC that every rule the text states is one the model actually
depends on, and prove with TLAPS that the rules hold.

Claude wrote the modules and the proofs, in Claude Code sessions, at the
maintainer's direction. [`docs/ASSESSMENT.md`](docs/ASSESSMENT.md) is
Claude's own reading of what they are, and are not, good for.

## What turned up

Six things the checker or the prover found while the specs were written.
They are properties of the model. Where one matches the law, a
constitutional lawyer already knows it; it is here because the model had
to reach it and could not assume it. The details, and the rest, are in
[Findings](#findings).

- **Amendment XXV closes a loop.** The first `Government.tla` claimed
  that authority is granted down one chain, with every cycle passing
  through the People or the States. TLC refuted it two steps from the
  initial state, by ratifying XXV: the President then nominates a Vice
  President, and the Vice President succeeds the President. That is Ford
  in 1974, and then Rockefeller.
- **Rejecting electors can make a majority.** The majority is of the
  electors appointed. When both Houses hold an elector not lawfully
  certified, the whole number falls, and one vote of two can elect.
- **The count can always close, and no rule says so.** Under the text's
  majority rule the two lists never give one person both offices. This
  is proved for every finite college and any number of candidates. It
  fails if a plurality carries, and it fails if an elector may name one
  person twice: Article II said "two Persons", and Amendment XII does
  not say so again.
- **The executive power is continuous because of a statute.** Without
  3 U.S.C. §19, a term that begins with nobody qualified leaves the
  office empty, perhaps for good. With it, fairness on the Vice
  President and on the statute's officer separately is still not
  enough; it has to be on the two together.
- **A check made at nomination has to be made again at confirmation.**
  In the modules as first written, TLC twice found a nominee who changed
  while pending: one convicted and disqualified, one seated on another
  court. Both were then confirmed. Each is now a mutation.
- **One the prover found and the checker had not.** With the two-persons
  check removed (`M_SAMEPERSON`), one person is both President and Vice
  President, and convicting that person passes the presidency to
  themself. A proof step failed there, and TLC confirmed the
  counterexample once it was pointed at it.

<p align="center">
  <a href="visuals/Government_authority_poster_2026.png">
    <img src="visuals/Government_authority_poster_2026.png" width="560"
         alt="Who answers to whom: the authority graph of Government.tla as amended through 2026, with the grant layer as a chain and the control layer as a cycle">
  </a>
</p>

The authority graph of `Government.tla`, as amended through 2026
([PDF](visuals/Government_authority_poster_2026.pdf),
[SVG](visuals/Government_authority_poster_2026.svg); the founding graph
of [1789](visuals/Government_authority_poster_1789.png)). Its edges come
from TLC and its headline numbers are computed from the graph; see
[`visuals/authority_poster.py`](#visualsauthority_posterpy).

## How the specs are written and checked

The modules follow the method in the `writing-tla-specs-and-proofs` skill:
write each property so that it is **local**, model-check it at small
constants, prove it, and keep the evidence in files that a script
regenerates. [Where the method comes from](#where-the-method-comes-from)
says which copy of the skill this is.

- **Local properties.** One action could break each property, and that
  action's guard decides whether it does. Each property is one of three
  kinds:
  - a state predicate whose inductive step is that guard;
  - a flag the violating step would raise (`tenDayBreach`, `payCut`,
    `warWithoutStatute`);
  - a record written once and checked against the guard of the step that
    wrote it (a case's verdict, jury and venue, recorded at trial).
- **Mutations.** Every module has a constant `Mut`. `Mut = "none"` is the
  text. Each other value removes exactly one check, and the module header
  names the property that removal must break. Where they exist, the
  mutations are real earlier law, such as the Articles of Confederation,
  *Humphrey's Executor*, *Chisholm v. Georgia* or the legislative veto
  before *Chadha*. TLC must find a counterexample for every mutation
  against every property it breaks, and none against any other.
- **Witnesses.** Each `Never…` property says that something the text
  allows never happens: a law passed over a veto, a pocket veto, a court
  abolished under a sitting judge. TLC must find each one violated, which
  shows the model reaches those states. Without witnesses, a property
  could hold only because the state it forbids is unreachable.
- **Proofs.** `<Module>_proof.tla` extends the module without editing it.
  It proves each safety property as `Spec => []P`, assuming only that the
  mutations which break `P` are absent. It also proves `SafeAlways` under
  `Mut = "none"`, and has one lemma per mutation saying what that mutation
  admits.
- **Evidence.** All of it is in `results/`, generated by `scripts/` and
  never edited. Each file is dated and names the checker or prover, and
  every module it covers, by sha256.

The words matter. **Checked** means TLC explored every reachable state at
the constants in the row list. **Proved** means TLAPS discharged every
obligation for every value of the constants the module's named
assumptions admit. **Sampled** means random simulation found no error,
and is never cited as a check. None of these is a claim about law or
practice.

| Module | TLC rows (all as expected) | Mutations | Witnesses | Proof obligations (all proved) |
|---|---|---|---|---|
| `Constitution.tla` | 302 | 19 | 14 | 1,092 |
| `Judiciary.tla` | 451 | 23 | 12 | 2,150 |
| `Executive.tla` | 209 | 14 | 19 | 814 |
| `Government.tla` | 566 | 14 | 15 | 1,563 |
| `Elections.tla` | 579 | 24 | 24 | 1,145 |
| `SenateRules.tla` | 53 | 4 | 8 | 201 |
| `NPVIC.tla` | 117 | 9 | 14 | 791 |

Every flip test fails as required: with one mutation hypothesis flipped
to `Mut = "M_X"`, each proof breaks in the lemma of the property that
mutation must break.

What is **not** proved, and why:

- **Liveness properties** (`PresentedBillsResolve`, `ActingEventuallyEnds`,
  `UnconstitutionalEdgesAreStruck`, `MajorityPrevails`, `ReconciliationPrevails`) are checked by TLC, not proved. Each is
  a leads-to quantified over bills, agencies or edges, and the pinned
  prover has no sound route for a quantified leads-to. This is the skill's
  known limit. `Elections.tla`'s `ExecutiveIsFilled` is the one leads-to
  with no quantifier, and it is proved, by one WF1 step.
- **`Government.tla`'s global reachability claims** are checked, not
  proved. They are stated over `Reach`, a recursive function the prover
  has no fixpoint theory for. Each one's local form is proved.
- **Witnesses and counterexamples** are existential, and stay with TLC.

For a self-assessment by Claude of what these specs and proofs are, and
are not, good for, see [`docs/ASSESSMENT.md`](docs/ASSESSMENT.md).

### Where the method comes from

The skill is in
[`.claude/skills/writing-tla-specs-and-proofs/`](.claude/skills/writing-tla-specs-and-proofs/SKILL.md),
where Claude Code loads it for work in this repository. It is a copy,
unchanged, of the skill's `SKILL.md` and `references/` on TOPAK's `main`:
[`skills/writing-tla-specs-and-proofs`](https://github.com/scottcochran/TOPAK/tree/main/skills/writing-tla-specs-and-proofs),
at merge commit `5ade81e` (TOPAK PR #57; the skill's last change is
`6988686`, version 0.2.2), licensed CC BY 4.0. The skill also bundles
scripts and a self-test fixture, which are not copied: this repository has
its own generators in `scripts/`. If the skill changes on TOPAK's `main`,
copy it again and update this paragraph. Where the skill and this README
differ, the README describes how this repository does it: one generic row
generator (`scripts/tlc_rows.py`) instead of a run script per module, and
pin files instead of a tracked jar.

## Modules

The modules, their `.cfg` files and the proof modules are in
[`specs/`](specs/); their row lists are in `rows/` and the results files
they produce in `results/`.

### `Constitution.tla` — Articles I, II and V, Amendments XXII and XXV

The module is three machines over one Executive and one sitting of
Congress: legislation, the Executive with appointments and impeachment,
and Article V.

| Provision | Where |
|---|---|
| Art. I §6 cl. 2 — Incompatibility | `Compatible` (in `Elect`, `NominateVP`, `Nominate`, `RecessAppoint`) |
| Art. I §7 cl. 1 — revenue bills originate in the House | `Introduce`, `MayOriginate` |
| Art. I §7 cl. 2 — both Houses (origin first), presentment | `PassChamber`, `BothHouses` |
| Art. I §7 cl. 2 — signature, return, override by two-thirds of each House | `Sign`, `Veto`, `Override`, `OverrideCarries`, `OverrideComplete`, `FailOverride` |
| Art. I §7 cl. 2 — ten-day rule, pocket veto | `BecomeLawUnsigned`, `PocketVeto` (`Lapse`) |
| Art. I §5, Art. II §2 cl. 3 — sessions; recess commissions expire | `Convene`, `Adjourn` |
| Art. I §§2–3, Art. II §4 — impeachment, two-thirds, removal, disqualification | `Impeach`, `Impeachable`, `Convict`, `ConvictionCarries`, `RemovedBy`, `Acquit` |
| Art. II §1, Amend. XII, XXII — election, two persons, two terms | `Elect`, `TwoPersons`, `TermAllowed`, `Qualified` |
| Amend. XXV §1 — succession | `PresidentVacates`, `Convict` |
| Amend. XXV §2 — VP by nomination, majority of both Houses | `NominateVP`, `ConfirmVP`, `HouseConfirms`, `RejectVP` |
| Art. II §2 cl. 2–3 — advice and consent; recess appointments | `Nominate`, `Consent`, `Reject`, `OfficerResigns`, `RecessAppoint`, `SenateInRecess` |
| Art. V — two proposal routes, three-fourths, equal suffrage | `ProposeByCongress`, `ProposeByConvention`, `Ratify`, `Ratifies` |

Abstracted: quorum, Sundays, elections themselves, judicial review, and
the age, residency and natural-born tests (folded into the constant
`Eligible`). The ten days on the President's desk are one `Lapse` step.
Congress sits and adjourns as one body, and the session gates only the
return of a bill and recess appointments. An adjourned Congress can still
pass a bill, override a veto, confirm a nomination, impeach, hold a trial
and propose an amendment.

| Mutation | Removes | Earlier text, doctrine or practice | Breaks |
|---|---|---|---|
| `M_UNICAMERAL` | presentment only after both Houses | the Articles of Confederation | `Bicameralism` |
| `M_ORIGIN` | revenue bills start in the House | the Virginia Plan | `Origination` |
| `M_OVR_ONE_HOUSE` | an override needs both Houses | — | `Presentment` |
| `M_OVR_VOTE` | two-thirds on an override | — | `Presentment` |
| `M_NO_POCKET` | the adjournment exception | — | `TenDayRule` |
| `M_POCKET_SITTING` | pocket veto only when return is prevented | rejected in *Wright* (1938), *Kennedy v. Sampson* (1974) | `TenDayRule` |
| `M_INCOMPAT` | members of Congress hold no office | ministers in Parliament | `Incompatibility`, `CongressNotImpeachable` |
| `M_BLOUNT` | only officeholders are impeachable | the Blount impeachment (1797) | `CongressNotImpeachable` |
| `M_CONVICT_VOTE` | two-thirds to convict | — | `ConvictionTwoThirds` |
| `M_XXII` | the two-term limit | the text before 1951 | `TwoTermLimit` |
| `M_DQ` | the disqualified cannot be chosen | — | `Disqualification` |
| `M_VP_RECHECK` | `ConfirmVP` re-checks disqualification | this module before commit fe3ce28 (TLC found it) | `Disqualification` |
| `M_CONSENT_RECHECK` | `Consent` re-checks disqualification | — | `Disqualification` |
| `M_NO_REMOVAL` | conviction removes from office | — | `Disqualification` |
| `M_ONE_PERSON` | President and VP are two persons | — | `PresidentNotVP` |
| `M_RATIFY_VOTE` | three-fourths of the States | — | `ArticleV` |
| `M_SUFFRAGE` | the equal-suffrage proviso | Article V before 15 September 1787 | `ArticleV` |
| `M_XXV_SENATE` | the House's XXV §2 vote | Art. II §2's Senate-only consent | `XXVBothHouses` |
| `M_PRO_FORMA` | recess appointments only in a recess | the NLRB appointments struck in *Noel Canning* (2014) | `RecessAppointmentsInRecess` |

`Safety` is the conjunction of the thirteen properties in the "Breaks"
column. Four of them are new flags (`TenDayRule`, `ConvictionTwoThirds`,
`XXVBothHouses`, `RecessAppointmentsInRecess`). Three existing ones
changed meaning:

- `Bicameralism` now covers every bill presented, returned or enacted.
- `Presentment` now includes two-thirds on each House's override vote.
- `TwoTermLimit` is no longer implied by `TypeOK`.

Witnesses (each violated):

- law by signature, by lapse and by override, and a pocket veto;
- conviction with disqualification;
- a VP nominee and an officer nominee disqualified while pending;
- a recess appointment, and a President elected twice;
- VP succession and XXV §2 confirmation;
- ratification after each proposal route, and ratification by fewer
  than every State.

**Liveness.** `FairSpec` adds `TimeRuns`, under which the ten days run
out. `PresentedBillsResolve` holds under `FairSpec`. It fails under
`Spec`, and under `SpecPresidentActs` (fairness on the President
instead), because the Presidency can be vacant. `NoBehaviour` is
violated under `FairSpec`, which shows `FairSpec` has a behaviour. No
state is terminal.

**Rows.** Each row switches on only the machine its property reads. With
all three machines on, `M_INCOMPAT` against `Bicameralism` alone is 2.8
million states. A mutation whose check lies in a machine that is
switched off does nothing in that row. The row list says so, and the
proof covers those cells, since each theorem excludes only the mutations
that break it.

### `Judiciary.tla` — Article III and every federal court

The one Supreme Court, the inferior Article III courts Congress ordains
and establishes, and Article I tribunals.

| Provision | Where |
|---|---|
| Art. III §1 — one Supreme Court, never abolished; size set by Congress, reduced only by attrition | `OneSupremeCourt`, `SetSeats`, `BenchFitsSeats` |
| Art. III §1, Art. I §8 cl. 9 — inferior courts by statute; abolition unseats judges (*Stuart v. Laird*) | `EstablishCourt`, `AbolishCourt` |
| Art. III §1 — good behaviour | `TermExpires`, `Convict`, `GoodBehaviour` (flag) |
| Art. III §1 — Compensation Clause | `SetSalary`, `CompensationClause` (flag) |
| Art. III §2 cl. 2 — original jurisdiction (*Marbury*) | `HasOriginalJurisdiction`, `OriginalJurisdiction` |
| Art. III §2 cl. 2 — Exceptions Clause, on appeal and while pending (*McCardle*) | `SetExceptions`, `Appeal`, `AppellateDecide`, `Dismiss`, `ExceptionsHonoured`, `ExceptionsBindPending` |
| Art. III §2 cl. 3 — jury and venue | `Decide`, `JuryAndVenue` |
| Art. III §3 — treason | `Decide`, `TreasonProof` |
| Art. I §6 cl. 2 — Incompatibility | `Eligible`, `JudgesAreNotInCongress` |
| Art. I §3 cl. 7 — disqualification | `Convict`, `DisqualifiedDoNotSit` |
| Art. II §2 — advice and consent, re-checked at confirmation; Chief Justice a separate office | `NominateJudge`, `ConfirmJudge`, `NominateChief`, `ConfirmChief`, `NoJudgeOnTwoCourts`, `ChiefJusticeSits` |
| Art. II §4, Art. I §§2–3 — removal only on a House impeachment and two-thirds of the Senate | `Impeach`, `Convict`, `GoodBehaviour` |
| Amend. V — no appeal from an acquittal | `Appeal`, `NoDoubleJeopardy` |
| Amend. XI | `HasOriginalJurisdiction`, `EleventhAmendment` |
| Courts of appeals try nothing; Article I courts try only public rights (*Northern Pipeline*) | `AppealsCourtsAreAppellate`, `PublicRightsOnly` |

Abstracted: the President and presentment (a "statute" is a majority of
both houses), who sits on a case, Amendments VI and VII, remand, and
senior status. No liveness is claimed: the text promises none here, and
Congress can always legislate, so no state is terminal.

| Mutation | Removes (reverts to) | Breaks |
|---|---|---|
| `M_ABOLISH_SC` | `c # SupremeCourt` in `AbolishCourt` | `OneSupremeCourt`, `ChiefJusticeSits` |
| `M_COURT_OF_UNION` | no second Supreme-tier court (the 1962 "Court of the Union") | `OneSupremeCourt` |
| `M_REESTABLISH` | `c \notin courts` in `EstablishCourt` | `OneSupremeCourt`, `ChiefJusticeSits`, `BenchFitsSeats` |
| `M_SHRINK` | reductions only by attrition (Acts of 1801, 1866) | `BenchFitsSeats` |
| `M_VACANCY_RECHECK` | the vacancy re-check at confirmation | `BenchFitsSeats` |
| `M_CONFIRM_RECHECK` | the eligibility re-check at confirmation | `NoJudgeOnTwoCourts` |
| `M_CHIEF_RECHECK` | `ConfirmChief`'s re-check (this module's earlier text) | `NoJudgeOnTwoCourts`, `BenchFitsSeats` |
| `M_INCOMPAT` | Incompatibility (Law Lords in Parliament until 2009) | `JudgesAreNotInCongress` |
| `M_DISQUAL` | disqualification honoured at appointment | `DisqualifiedDoNotSit` |
| `M_MARBURY` | original jurisdiction fixed by the text (§13 of the 1789 Act) | `OriginalJurisdiction` |
| `M_CHISHOLM` | Amend. XI (*Chisholm v. Georgia*, 1793) | `EleventhAmendment` |
| `M_CIRCUIT` | courts of appeals try nothing (the 1789–1911 circuit courts) | `AppealsCourtsAreAppellate` |
| `M_NORTHERN_PIPELINE` | public rights only (the 1978 Bankruptcy Act) | `PublicRightsOnly` |
| `M_NOJURY` | a jury for crimes (vice-admiralty courts) | `JuryAndVenue` |
| `M_VENUE` | trial in the State of the crime (the Dockyards Act 1772) | `JuryAndVenue` |
| `M_TREASON` | two witnesses or confession (before the Treason Act 1696) | `TreasonProof` |
| `M_KEPNER` | no appeal from an acquittal (*Kepner* 1904, *Palko* 1937) | `NoDoubleJeopardy` |
| `M_EXCEPTIONS` | exceptions checked at `Appeal` | `ExceptionsHonoured` |
| `M_MCCARDLE` | exceptions re-checked at judgment | `ExceptionsBindPending` |
| `M_PAYCUT` | the Compensation Clause (the Declaration's grievance) | `CompensationClause` |
| `M_TENURE` | fixed terms only for Article I courts (tenure at pleasure, before 1701) | `GoodBehaviour`, `ChiefJusticeSits` |
| `M_NOIMPEACH` | conviction only after a House impeachment | `GoodBehaviour` |
| `M_CHASE` | two-thirds to convict (Chase, 1805: 19 of 34) | `GoodBehaviour` |

Witnesses (each violated):

- `NeverUnseatedByAbolition`, `NeverDisqualified`, `NeverChiefJustice`
- `NeverEnlarged`, `NeverSalaryRaised`
- `NeverOriginalAction`, `NeverArticleITrial`, `NeverTreasonConviction`,
  `NeverAcquittal`
- `NeverReachesSupremeCourt`, `NeverStrippedWhilePending`, `NeverDismissed`

`CompensationClause` and `GoodBehaviour` are now flags rather than action
properties. `BenchFitsSeats` keeps `Cardinality`, because seats are a
number Congress sets.

**Rows.** Cases read no judge variable, so judge-side properties are
checked with no cases, and case-side properties with no persons.

### `Executive.tla` — Article II and the administrative state

The Constitution creates no bureaus. It refers to "executive Departments"
and their "principal Officer[s]", but every department, agency and
commission is a creature of statute, so `Init` has none. Congress
attempts statutes from the constant `Charters`. The rows use
`KnownCharters`, six real statutes:

- an executive department, CBO and the Sentencing Commission, which the
  checks in `Chartered` admit;
- the FTC of *Humphrey's Executor*, the FEC of 1974 and the Comptroller
  General under Gramm–Rudman–Hollings, which they refuse.

| Provision | Where |
|---|---|
| Art. II §1 — one President; the VP as Acting President has the full power | `Elect`, `Executive`, `OneExecutive` |
| Art. II §2 cl. 1 — pardons for offences against the United States, except in cases of impeachment | `Pardon`, `PardonReaches`, `PardonScope` |
| Art. II §2 cl. 2 — treaties need two-thirds of the Senate | `Negotiate`, `RatifyTreaty`, `TreatyVote`, `TreatiesByTwoThirds` |
| Art. II §2 cl. 2 — principal officers by advice and consent; inferior officers where Congress vests them (*Buckley*: never an executing officer in Congress) | `NominateHead`, `ConfirmHead`, `AppointInferior`, `Appointer`, `Chartered`, `NoCongressionalAppointment` |
| Art. II §3 — the President may convene Congress | `ConveneByPresident` |
| Art. II §4, Art. I §§2–3 — impeachment, removal and disqualification | `Impeach`, `Convict`, `Acquit`, `Disqualification` |
| Art. I §6 cl. 2 — Incompatibility Clause | `EligibleOfficer`, `Incompatibility` |
| Art. I §8 — Congress creates agencies and declares war | `CreateAgency`, `AbolishAgency`, `DeclareWar`, `WarIsCongressional` |
| Amend. XXV §§3–4 — inability, voluntary and involuntary, and the contest before Congress | `DeclareInability`, `CabinetDeclares`, `DeclareAble`, `CongressDecides` |
| *Bowsher v. Synar* (1986) — an executing officer is in the Executive branch, and Congress removes, short of impeachment, only its own officers | `Chartered`, `OwnOfficer`, `CongressRemovesHead`, `ExecutionIsExecutive`, `CongressDoesNotRemoveExecutors` |
| *Trump v. Slaughter* (2026) — no for-cause protection for a body that executes the laws | `Chartered`, `UnitaryExecutive` |
| Federal Vacancies Reform Act — acting service only in a vacant office, and time-limited | `ActAsHead`, `ActingTick`, `ActingExpires`, `ActingIsNotHead`, `ActingIsTemporary`, `ActingEventuallyEnds` |

Abstracted:

- vote counts (a vote is the strongest threshold it meets);
- presentment, and who is pardoned;
- the four- and twenty-one-day windows of Amendment XXV;
- time, apart from an acting officer's day count.

| Mutation | Check removed | Reverts to | Breaks |
|---|---|---|---|
| `M_HUMPHREY` | `Chartered`: for-cause protection only for a non-executing body | *Humphrey's Executor* (1935) until *Slaughter* (2026) | `UnitaryExecutive` |
| `M_FECA` | `Chartered`: no executing officer appointed by Congress | the FEC as first constituted (1974), struck in *Buckley* | `NoCongressionalAppointment` |
| `M_GRH` | `Chartered`: an executing body is in the Executive branch | the Comptroller General under Gramm–Rudman–Hollings (1985), struck in *Bowsher* | `ExecutionIsExecutive`, `CongressDoesNotRemoveExecutors` |
| `M_JOINTRES` | `OwnOfficer`: Congress removes only its own officers | the 1921 Act's removal by joint resolution | `CongressDoesNotRemoveExecutors` |
| `M_PREFVRA` | `WithinLimit`: the acting-service limit | the pre-1998 reading that organic statutes displace the limit | `ActingIsTemporary` |
| `M_DANBY` | `PardonReaches`: the impeachment exception | Charles II's pardon of the Earl of Danby (1679) | `PardonScope` |
| `M_PREROGATIVE` | `WarAuthorised`: only a statute changes the state of war | the Crown's prerogative of war and peace | `WarIsCongressional` |
| `M_AUG6` | `TreatyVote`: two-thirds, not a majority | the Committee of Detail's draft of 6 August 1787 | `TreatiesByTwoThirds` |
| `M_PLACEMEN` | `NotMember`: the Incompatibility check | British placemen in the Commons | `Incompatibility` |
| `M_SAMEPERSON` | `TwoPeople`: President and VP are two people | — | `OneExecutive`, `Disqualification` |
| `M_NOVP` | `VPToAct`: a §3 declaration needs a VP to act | — | `OneExecutive` |
| `M_DISQUAL` | `NotDisqualified`: the disqualification check | — | `Disqualification` |
| `M_ACTWHILEFILLED` | `OfficeVacant`: acting service only in a vacant office | — | `ActingIsNotHead` |
| `M_STATECRIME` | `PardonReaches`: federal offences only | — | `PardonScope` |

Witnesses (each violated):

- an agency created and one abolished;
- a head confirmed and one removed by the President, and Congress
  removing its own officer;
- an acting officer serving and one timing out;
- Congress appointing a non-executing body's officer, a
  for-cause-protected head, and a disqualification;
- a voluntary and an involuntary inability declaration, a contest before
  Congress sustained and one lost, and the VP succeeding;
- war declared, a treaty ratified, a pardon, and the President convening
  Congress.

Three properties changed meaning:

- `NoCongressionalAppointment` is a flag rather than true by definition,
  since Congress may now be vested with appointment, as it is for CBO's
  director.
- `WarIsCongressional` and `CongressDoesNotRemoveExecutors` are flags set
  at the violating step rather than action properties.

`TreatiesByTwoThirds` is new.

**Liveness.** `SpecLive` adds `ClockRuns` (days pass) and `LimitBinds`
(the Executive ends acting service at the limit). `ActingEventuallyEnds`
holds under `SpecLive`, and fails under `SpecNoClock` and under
`SpecNoLimit`. One row checks it under `SpecLive` with two agencies, and
it holds there too.

### `Elections.tla` — the presidential cycle

`Constitution.tla` and `Executive.tla` seat a President and a Vice
President in one `Elect` step. This module is that step, from election
day to the next election day:

- the States appoint electors, and the electors vote on one day;
- Congress counts, and announces a result or sends the choice to the
  House and the Senate;
- at noon on 20 January the old term ends, whether or not anyone was
  chosen, and someone holds or acts in the office;
- the term runs in two halves, and the next election opens.

It stands alone, like the other modules, and does not replace their
`Elect`.

| Provision | Where |
|---|---|
| Art. II §1 cl. 2 — the States appoint electors; no member of Congress or officer is one | `Appoint`, `MayBeElector`, `ElectorsHoldNoOffice` |
| Art. II §1 cl. 4, 3 U.S.C. §1 — election day, and one day for the electors' votes | `AppointmentOpen`, `PollsOpen`, `AppointedOnElectionDay`, `SameDay` |
| Amend. XII — two names on distinct ballots, one at least not an inhabitant of the elector's State | `Vote`, `TwoNames`, `Habitation`, `OneNotAnInhabitant` |
| *Chiafalo v. Washington* (2020) — a State may hold its electors to their pledge | `Faithful`, `PledgesBind` |
| Amend. XX §§1–2 — the new Congress counts | `OpenCount`, `NewCongressCounts` |
| 3 U.S.C. §15 — a vote is rejected only by both Houses; an elector held not lawfully certified leaves the whole number appointed | `Sustain`, `Appointed`, `Counted`, `CountIsCongress` |
| Amend. XII — a majority of the whole number of electors appointed, or the choice passes on | `Announce`, `PCarries`, `VCarries`, `ElectorsChoose`, `DevolvesOnlyWithoutMajority`, `CountCanClose` |
| Amend. XII — the House: the three highest, by States, a quorum of two-thirds of the States, a majority of all | `HouseChooses`, `PTop`, `ChoiceFromTheList`, `HouseVote` |
| Amend. XII — the Senate: the two highest, a quorum of two-thirds, a majority of the whole number | `SenateChooses`, `VTop`, `SenateVote` |
| Art. II §1 cl. 5, Amend. XII (last sentence), Amend. XIV §3 — who may hold either office | `VQualified`, `Qualified`, `RemoveDisability`, `Qualifications`, `Disability` |
| Amend. XX §§1, 3 — noon on 20 January; a President elect dead, unqualified or not yet chosen | `NoonInaugurates`, `NoonSucceeds`, `NoonVacant`, `Qualify`, `VPQualify`, `VPActs`, `VPElectBecomesOnlyOnDeath` |
| 3 U.S.C. §19 — the officer the statute names acts when there is neither | `SuccessorActs`, `ActingOrder` |
| Amend. XXII — elected twice; once, after more than two years of another's term | `TermAllowed`, `WithinXXII`, `TwoTermLimit` |
| Amend. XXV §1 — the Vice President becomes President | `Die` |
| Art. II §1 — President and Vice President are two persons | `TwoPersons`, `PresidentNotVP` |

Abstracted:

- the States, on the electors' side: an elector is a seat that some
  State fills, pledged to a candidate, so winner-take-all, districts and
  the popular vote are whatever pledges the seats get;
- the House's delegations: a State's vote is given, not built from its
  members;
- the calendar, apart from the order of the stages and a term in two
  halves;
- one-fifth of each House to object, competing slates, and the grounds
  of objection beyond the two that differ in effect;
- who checks a qualification: it is checked where the office is taken;
- every way an office falls vacant in a term but death;
- the statutory line, which is one person who never dies.

Three readings are fixed, and the module header says where:

- a tie for the last place on a list admits everyone tied;
- the term limit is a qualification checked at noon, so a President
  elect it bars has "failed to qualify";
- Amendment XII's last sentence is read without Amendment XXII.

| Mutation | Removes | Earlier text, doctrine or practice | Breaks |
|---|---|---|---|
| `M_OFFICER_ELECTOR` | no officer is an elector | Oregon's elector Watts, a postmaster (1876) | `ElectorsHoldNoOffice` |
| `M_FAILED_CHOICE` | appointment on election day | 3 U.S.C. §2 until 2022 | `AppointedOnElectionDay` |
| `M_LATE_VOTE` | the electors vote on one day | Wisconsin's electors, a day late in a snowstorm (1856) | `SameDay` |
| `M_HABITATION` | the inhabitant rule | — | `OneNotAnInhabitant` |
| `M_SAME_NAME` | an elector names two persons | Art. II's "two Persons", which XII does not repeat | `CountCanClose` |
| `M_FAITHLESS` | the pledge binds | *Baca* (10th Cir. 2019), reversed with *Chiafalo* | `PledgesBind` |
| `M_PRE_XX` | the new Congress counts | the text before 1933 | `NewCongressCounts` |
| `M_PRESIDING` | both Houses reject a vote | the reading 3 U.S.C. §15(b) (2022) forecloses | `CountIsCongress` |
| `M_PRE_XII` | the list for President is the ballots for President | Art. II before 1804; Jefferson and Burr in 1800 | `ElectorsChoose`; `CountCanClose` with three candidates |
| `M_PLURALITY` | a majority, not the most votes | — | `ElectorsChoose`; `CountCanClose` with three candidates |
| `M_ENTITLED` | the majority is of the electors appointed | the seats unfilled in 1789 and uncounted in 1865 | `DevolvesOnlyWithoutMajority` |
| `M_OFF_LIST` | the House and Senate choose from their lists | — | `ChoiceFromTheList` |
| `M_HOUSE_QUORUM` | a quorum of two-thirds of the States | — | `HouseVote` (five States) |
| `M_HOUSE_PRESENT` | a majority of all the States | — | `HouseVote` (four States) |
| `M_SENATE_QUORUM` | a quorum of two-thirds of the Senators | — | `SenateVote` (five Senators) |
| `M_SENATE_PRESENT` | a majority of the whole number | — | `SenateVote` (four Senators) |
| `M_ONE_PERSON` | two persons, at the announcement, in each House's choice and at every seating | — | `PresidentNotVP` |
| `M_UNQUALIFIED` | Art. II §1 cl. 5 | — | `Qualifications` |
| `M_XIV3` | Amend. XIV §3 | the text before 1868 | `Disability` |
| `M_XXII` | the term limit | the text before 1951 | `TwoTermLimit` |
| `M_XXII_SERVICE` | the two-years-of-another's-term clause | `Constitution.tla`'s `TermAllowed` | `TwoTermLimit` |
| `M_XX3_BECOMES` | the Vice President elect becomes President only on a death | — | `VPElectBecomesOnlyOnDeath` |
| `M_SPEAKER_FIRST` | the Vice President acts before the statute's officer | — | `ActingOrder` |
| `M_NO_STATUTE` | 3 U.S.C. §19 | Amend. XX §3 without the law it invites | no safety property; `ExecutiveIsFilled` |

`Safety` is the conjunction of the nineteen safety properties in the
"Breaks" column.

Witnesses (each violated):

- a President; a seat no State filled; an elector who casts no vote; an
  unbound elector departing from the pledge;
- a vote rejected, and a President elect who lacks a majority of the
  electors the States appointed, made by rejecting electors;
- a person voted for as Vice President and left off the Senate's list;
- the House and the Senate each choosing;
- noon with no President after a finished count; the Vice President
  elect becoming President; the Vice President acting; the statutory
  successor acting;
- a President elect and a Vice President elect each qualifying after
  noon; the count announced after noon; a disability removed;
- a President elect dead; succession within a term;
- a person elected President twice; more than two years of another's
  term; a President elect barred by the term limit;
- a person twice elected President becoming President again by
  succession; the next election opening.

**`CountCanClose`.** Eighteen properties are each decided by a check at
the step that could break them. This one is not. It says that whatever the ballots say, some result can
be announced: the two lists never give one person both offices, which
`Announce` could not announce. No guard says so. It holds because two
majorities of the same electors share an elector, and that elector's
ballot names two persons.

**Liveness.** `FairSpec` adds `SomeoneActs`: weak fairness on `VPActs`
and `SuccessorActs` taken together. `ExecutiveIsFilled` holds under
`FairSpec`. It fails:

- under `Spec`;
- under `SpecVPOnly` and `SpecSuccessorOnly`, which each drop one
  officer;
- under `SpecEachAlone`, weak fairness on each officer separately (see
  Findings);
- under `FairSpec` with `M_NO_STATUTE`.

`NoBehaviour` is violated under `FairSpec`. No state is terminal.

**Proof.** `Elections_proof.tla` proves the nineteen safety properties,
each under exactly the mutations that break it, and `ExecutiveIsFilled`
under `FairSpec` and `Mut # "M_NO_STATUTE"`. Eleven properties are flags
and prove at the one action that sets each. `PledgesBind` needs one
strengthening, that a ballot is cast only by an appointed elector.
`CountCanClose` is proved as valid rather than inductive: in every state
whose ballots each name two persons, some pair can be announced, by the
pigeonhole over the electors counted (`FiniteSetTheorems`). Its
hypotheses are `M_SAME_NAME`, `M_PRE_XII` and `M_PLURALITY`, and the
proof holds at every number of candidates, where the rows reach three.
`DevolvesOnlyWithoutMajority` is proved under `M_PLURALITY`, since a
majority of the whole number is also a plurality. `ExecutiveIsFilled`
has no quantifier in its leads-to, so it is one WF1 step with no measure:
while the office is vacant one of the two officers can act, and acting
changes the state. That the weaker fairness conditions do not suffice,
and that `FairSpec` has a behaviour at all, stay with TLC.

**Rows.** The defaults are the smallest constants that run a whole
election: three electors, each held to the pledge, and two candidates.
That is 38,180 states. Each mutation runs against every property at the
constants where its check binds, and `Safety` runs unmutated at each of
those sets of constants. Two rows are larger: three candidates
(1,301,661 states) and the constants of `Elections.cfg` (2,060,728).

The rows cannot reach the House's list of three excluding a fourth
person voted for, which needs seven electors.

### `SenateRules.tla` — the filibuster

Not constitutional text: the Senate's own rules under Art. I §5 cl. 2,
layered on the simple-majority passage that `Constitution.tla` models in
`PassChamber`. The module stands alone and does not extend
`Constitution.tla`. The initial state is the rules as of 1975.

| Rule | Where |
|---|---|
| Rule XXII — cloture by three-fifths of the Senators duly chosen and sworn | `InvokeCloture`, `ClotureCarries`, `ThreeFifths` |
| Rule XXII cl. 2, Rule V cl. 2 — the rule amended only by two-thirds present and voting | `AmendRule`, `RulesCarry`, `TwoThirdsOf` |
| Budget Act of 1974 §310(e) — reconciliation debate limited by statute | `DebateExpires`, `TimeLimited` |
| Precedents of 2013 and 2017 — majority cloture on nominations, by overruling the chair | `Nuclear` |
| Passage by a majority | `Pass`, `PassCarries`, `Reject` |

| Mutation | Removes | Earlier law | Breaks |
|---|---|---|---|
| `M_PREVIOUS_QUESTION` | three-fifths cloture (a majority closes debate) | the Senate's 1789 previous-question motion, dropped 1806 | `ClotureThreshold`, `ClosedOnThreeFifths` |
| `M_TIME_LIMIT` | the limit applies to reconciliation only | — | `DebateEndsByCloture`, `ClosedOnThreeFifths` |
| `M_NO_MAJORITY` | majority passage | — | `MajorityFloor` |
| `M_CONSTITUTIONAL_OPTION` | two-thirds to amend the rule | the "constitutional option" argued in 1917, 1953, 1957 and 1975 and never adopted | `RulesByTwoThirds` |

With seven Senators, a majority (four) is short of three-fifths (five).
With five, the two are the same, and the rows show that
`M_PREVIOUS_QUESTION` then removes nothing.

What it shows:

- **The filibuster is the failure of a leads-to.** `MajorityPrevails`
  says a measure a majority supports, once taken up, passes. Under
  `FairSpec`, where the floor takes every vote that would carry and the
  reconciliation clock runs, TLC finds it violated: a bill with four of
  seven votes is debated forever. It holds under `M_PREVIOUS_QUESTION`,
  under `M_TIME_LIMIT`, and for reconciliation bills.
- **It binds only a majority that declines to end it.** `MajorityPrevails`
  holds under `NuclearSpec`, which adds weak fairness on `Nuclear`. The
  witness `NeverLawOnMajority` is violated: a bill passes on a bare
  majority once a majority has lowered the threshold.
  `NeverNominationsOnly` is violated too, so the rules since 2013
  (majority for nominations, three-fifths for legislation) are reachable.

The proof (`SenateRules_proof.tla`) proves each safety property for a
Senate of any size, assuming only the mutations that break it. Four
properties are flags. `ClosedOnThreeFifths` is inductive with `TypeOK`
as stated, because a measure leaves debate only by cloture or, if it is a
reconciliation bill, by the clock, and a threshold only falls
(`ThresholdOnlyFalls`). The two leads-to properties are checked, not
proved.

**Rows.** The rows use one measure of each kind. Two more have two
measures pending at once: `MajorityPrevails` holds under `NuclearSpec`
with two bills, and `ReconciliationPrevails` holds under `FairSpec` with
two reconciliation bills.

Abstracted: who the Senators are (a measure's support is a count, fixed
when it is taken up), the motion to proceed, the thirty hours after
cloture, amendments, holds, unanimous consent, the "talking" filibuster,
vacancies, the Vice President's casting vote, the Byrd rule, and raising
the threshold again.

### `NPVIC.tla` — the National Popular Vote compact

Not constitutional text: the Agreement Among the States to Elect the
President by National Popular Vote, a manner of appointing electors that
some legislatures have directed under Art. II §1 cl. 2. It has never
governed an election. As of 29 November 2026 it is enacted in eighteen
States and the District of Columbia, 222 of 538 electoral votes, 48 short;
the last to enact was Virginia (HB 965, 13 April 2026). The module models
the compact, the electors' vote and the count, and stands alone: it does
not extend `Elections.tla`. Sections are cited as Delaware enacted them
(15 Del. C. §§4301A–4305A).

| Provision | Where |
|---|---|
| Art. III(i), IV(a) — governs a year only if, on 20 July, the members hold a majority of the electoral votes | `July20`, `Threshold`, `Majority`, `InForce` |
| Art. IV(b) — a withdrawal after 20 July waits for the next term | `Withdraw`, `EffectiveNow`, `Qualify` |
| Art. III(a)–(b) — each member's official adds the count of every State that held a popular election | `Determine`, `Reaches`, `National` |
| Art. III(d)–(e) — a State's statement by the federal day is conclusive | `StateCount`, `TheDay`, `Takes`, `Recount` |
| Art. III(c), (f) — a member appoints the national winner's slate; on a tie, its own voters' | `Appoint`, `MayAppoint`, `Own` |
| Art. II §1, Amend. XII, 3 U.S.C. 15 — the electors vote, Congress counts | `Vote`, `MayCast`, `Reject`, `Announce`, `Result` |

| Mutation | Removes | Earlier law | Breaks |
|---|---|---|---|
| `M_WINNER_TAKE_ALL` | a member appoints the national winner's slate | the law of every member today | `MembersAppointNationalWinner`, `NationalWinnerElected` |
| `M_NO_JULY20` | governed or not is fixed on 20 July | — | `DormantChangesNothing` |
| `M_ALWAYS_ON` | Article III applies only in a governed year | — | `DormantChangesNothing` |
| `M_STATES_NOT_VOTES` | the majority is of electoral votes | — | `GovernsOnlyAtMajority`, `NationalWinnerElected` |
| `M_NO_BLACKOUT` | a late withdrawal is deferred | — | `WithdrawalDeferred`, `NationalWinnerElected` |
| `M_MEMBERS_ONLY` | the total adds every State's count | — | `TotalIsOfEveryPopularElection` |
| `M_LATE_STATEMENT` | only the statement made by the day is taken | — | `ConclusiveStatements`, `OneNationalWinner` |
| `M_NO_TIE_RULE` | on a national tie, the State's own voters decide | — | `TieGoesToStateWinner` |
| `M_FAITHLESS` | electors vote as pledged | *Baca v. Colorado Department of State* (10th Cir. 2019), reversed with *Chiafalo* | `NationalWinnerElected` |

The rows use three States of four, two and one electoral votes, with two
voters, one and one: the largest alone is a majority of the votes, and
the two smaller are a majority of the States and not of the votes.

The summary table's 14 witnesses are the unmutated rows on a `Never…`
property: thirteen are violated, as a witness must be, and one is a
control, `np-leftout-all`, on which `NeverLeftOutOfTotal` holds because
every State in the rows' constants holds a popular election.

What it shows:

- **The compact's purpose is a theorem with four conditions.**
  `NationalWinnerElected` says that in a governed year in which the
  members' officials all designate one slate and Congress rejects no
  member's votes, that slate is announced. It is proved assuming the
  absence of exactly four mutations: winner-take-all, a majority counted
  in States, a withdrawal that takes effect at once, and faithless
  electors. The witness `NeverRejectedAndLost` is violated: Congress can
  reject a member's votes and the designated slate is then not announced.
- **Officials can disagree under the text as it stands.** Where a State
  holds a popular election and states no count by the day, each official
  determines that State's count for itself. `NeverOfficialsDiffer` is
  violated unmutated, and `OneNationalWinner` is stated, and proved, only
  for a year in which every such State has stated its count.
- **The day III(e) names no longer exists.** It points to the safe harbor
  of 3 U.S.C. 5 as it stood until 2022. The module reads it as the day of
  3 U.S.C. 5(a)(1), six days before the electors meet. A count revised
  after that day is not taken (`NeverRevisedNotTaken` is violated), so
  the compact's total and a certificate revised under 3 U.S.C. 5(c)(1)(B)
  can differ.

The proof (`NPVIC_proof.tla`) proves each safety property for any number
of States, of any weights and electorates, and any number of slates,
assuming only the mutations that break it. `OneNationalWinner` is not
inductive as stated; the strengthening is that each determination is the
statements themselves. `NationalWinnerElected` rests on three facts: a
governed year's members keep their majority, every member's votes are
counted for the designated slate, and no two States share an inhabitant,
so two slates cannot both carry.

Abstracted: the voters (a State's count is any count); a State's electors
(one block of the State's weight); enactment or withdrawal between
election day and the next term; the rejection of more than one State's
votes; slates of electors short or over (III(g)); reapportionment; and
everything after the announcement, which `Elections.tla` models. Not
modelled, and no claim either way: the consent of Congress under Art. I
§10 cl. 3, and whether a legislature may bind itself not to withdraw.
"The national winner" is the slate the members' officials designate, which
can differ from the slate the voters chose where a State was silent or a
count was revised.

### `Government.tla` — the authority graph

`Constitution.tla`, `Judiciary.tla` and `Executive.tla` model what each
branch does. This one models how
authority runs *between* them: a directed, labelled multigraph over the
People, the States, the Constitution, the three branches, the Vice
President, and the agencies and inferior courts Congress creates. Edges
come in two layers:

- **Grant** — where authority comes from: `Power` (vesting clauses,
  enabling acts), `Select` (elections, nomination, consent), `Amend`
  (Articles V, VII).
- **Control** — one holder acting on another's exercise of power: veto,
  override, purse, impeachment, removal, review, pardon.

Every exercise of authority is the firing of an edge in the graph at that
moment, by its holder, under its condition (a sitting Congress, a seated
President, a pending case, a presidential trial). Firing can reshape the
graph:

- statutes add and remove edges and nodes;
- amendments rewrite text edges: XVII moves the Senate from the States to
  the People, and XXV lets the President nominate a Vice President whom
  Congress confirms, and adds the inability edges;
- courts sever unconstitutional statutory edges.

The graph claims are about reachability, which no single action decides.
Each claim is therefore stated twice:

- a **local form**, which one action could break and that action's guard
  decides, proved;
- the **global form**, kept under its old name and checked by TLC, which
  follows from the local forms beside it.

| Claim | Local form (proved) | Global form (checked) |
|---|---|---|
| Outside the People, the States and the Vice Presidency the grant layer is acyclic: every grant edge but the President's nomination of a Vice President runs forward along Constitution → Congress → Vice President → Executive → Judiciary → statute | `GrantFollowsChainExceptXXV` | `GrantCyclesPassThroughPeopleStatesOrVP` |
| The President–Vice President loop is the only grant cycle among government bodies, present exactly while XXV is in force | `NominationLoopIffXXV` (with the above) | `OnlyGrantCycleIsXXV` |
| Every branch, agency and court traces back to the People | `NamedPathsFromPeople`, `EveryBodyIsCreatedByLaw` | `PowerTracesToPeople` |
| Power (as opposed to office) reaches the government from the People only through the Constitution | `PeoplePowerGoesThroughConstitution` | `ConstitutionIsTheOnlyDoor` |
| The control layer is complete among the branches, and so cyclic | `MutualChecks` | `ControlLayerIsCyclic` |
| Congress has more control edges onto each branch than it has onto Congress | `LegislativePrimacy` | — |
| Only the People and the States write the Constitution | `ConstitutionWrittenByPeopleAndStates` | — |
| Article V is always in the graph | `ArticleVStands` | — |
| The text layer is the 1789 text as amended; text edges change only by Article V | `TextFollowsArticleV`; `TextChangesOnlyByArticleV` (action property) | — |
| Statutory edges change only by presentment, override or judicial review | `StatutesChangeOnlyByLawOrCourt` (action property) | — |
| No edge touches an abolished body; only existing offices are filled; abolition unseats (*Stuart v. Laird*) | `EdgesConnectLiveNodes`, `OfficesAreLive` | — |
| The text never oversteps; only statutes do | `OnlyStatutesOverstep` | — |
| No court upholds a forbidden edge: *Buckley*, *Seila Law* / *Slaughter*, *Bowsher*, *Chadha*, *Will* | `BuckleyHonoured`, `SeilaLawHonoured`, `BowsherHonoured`, `ChadhaHonoured`, `WillHonoured` | — |
| Whatever a court severs, an officer who executes the laws stays removable | `ExecutorsAreRemovable` | — |
| Every act is an edge in the graph fired by its holder | `ActsFollowEdges`, `ActsByHolders` | — |
| Inferior-court judges leave only by resignation, impeachment or abolition | `GoodBehaviour` | — |
| No pocket-vetoed bill becomes law | `PocketVetoHonoured` | — |
| *Marbury* as a process: a forbidden statutory edge does not last | — | `UnconstitutionalEdgesAreStruck` (liveness, under `FairSpec`) |

The act and doctrine properties read two flags, `stray` and `breaches`.
The action that would breach a property sets them, and they stay empty
under `Mut = "none"`.

| Mutation | Removes | Reverts to | Breaks |
|---|---|---|---|
| `M_OFFEDGE` | `Fire` requires the edge to be in the graph | — | `ActsFollowEdges`, `GoodBehaviour` |
| `M_INACTIVE` | `Fire` requires the edge's holder to be seated | — | `ActsByHolders` |
| `M_APPLICABLE` | a bill's precondition, at passage and at enactment | — | `EdgesConnectLiveNodes` |
| `M_RECHECK` | the re-check at enactment only | — | nothing: the same reachable states as `none` (see Findings) |
| `M_NOSTUART` | abolishing a court unseats its judge | the Federalist reading *Stuart v. Laird* (1803) rejected | `OfficesAreLive` |
| `M_NOPOCKET` | a bill lapses into law only while Congress sits | no pocket veto | `PocketVetoHonoured` |
| `M_UPHOLD` | a court severs a forbidden edge it reviews | no judicial review | the five doctrine properties; liveness |
| `M_HUMPHREY` | *Seila Law* / *Slaughter* | *Humphrey's Executor* (1935) | `SeilaLawHonoured`; liveness |
| `M_PRECHADHA` | *INS v. Chadha* | the legislative veto before 1983 | `ChadhaHonoured` |
| `M_PREBUCKLEY` | *Buckley v. Valeo* | congressional appointment before 1976 | `BuckleyHonoured` |
| `M_PREBOWSHER` | *Bowsher v. Synar* | congressional removal of an executing officer before 1986 | `BowsherHonoured` |
| `M_SEVER_PLAIN` | the severance remedies | strike the edge and nothing else | `ExecutorsAreRemovable` |
| `M_CONGRESS_AMENDS` | (a constant, not a guard) XXV also gives Congress an Amend edge into the text | — | `ConstitutionWrittenByPeopleAndStates`, `GrantFollowsChainExceptXXV`, `GrantCyclesPassThroughPeopleStatesOrVP`, `OnlyGrantCycleIsXXV` |
| `M_NO_ARTV` | (a constant, not a guard) XXV also repeals Article V | — | `ArticleVStands` |

Witnesses (each violated):

- an agency created and abolished, and a court established;
- a forbidden edge enacted, and an edge of each doctrine struck;
- XVII and XXV ratified, a Vice President seated by nomination, and a
  contested inability;
- a court abolished under a sitting judge, and a bill on the desk while
  Congress is adjourned.

**Liveness.** `FairSpec` adds two weak-fairness conditions for every
challengeable edge:

- `LitigantsSue`, on `Sue(e)`: the People's obligation, since someone
  injured sues;
- `CourtsDecide`, on `Review(e)`: the Judiciary's, since a pending case
  is decided.

`SpecNoSuit` and `SpecNoRuling` each drop one of them, and the liveness
property fails under each.

**Rows.** Five configurations:

- no agency or court, with every amendment;
- one inferior court;
- one agency whose enabling act draws the forbidden edges, with and
  without the `LawRowsBound` constraint;
- that agency without the constraint and with every amendment, on which
  one row checks `Safety`: amendments move text edges while a statutory
  body exists.

Every row uses `VIEW Unrecorded`: no action reads `last`, so states that
differ only in `last` are identified. `Government.cfg` holds the full
constants, whose exhaustive state space is very large. One row samples
it.

#### A claim TLC refuted

`Government.tla` first folded the Vice President into the Executive. It
claimed that, with the People and the States set aside, the grant layer
is acyclic and runs strictly down the chain Constitution → Congress →
Executive → Judiciary. With the Vice President as a node of its own, TLC
refutes both claims in two steps:

```
State 1: <Initial predicate>
State 2: <Propose>   amendment = [XVII |-> "None", XXV |-> "Proposed"]
State 3: <Ratify>    amendment = [XVII |-> "None", XXV |-> "Ratified"]
Error: Invariant GrantCyclesPassThroughPeopleOrStates is violated.
```

Section 2 of the Twenty-fifth Amendment lets the President nominate a
Vice President, and the Vice President may succeed the President. So
Executive → Vice President → Executive is a cycle of authority that
never passes through the People or the States. It is how Gerald Ford
became President in 1974, nominated by Nixon in 1973 and confirmed by
Congress, and how Ford then chose Nelson Rockefeller. Before XXV the
claims hold: a vacant Vice Presidency simply stayed vacant.

The original properties are kept, unchanged, as
`GrantCyclesPassThroughPeopleOrStates` and `GrantFollowsChain`. The rows
`r-o-none-acyclic` and `r-o-none-chain` expect, and get, a counterexample
under `Mut = "none"`. They replace `Government_strict.cfg`.

## Findings

What TLC and the prover found while these specs were written. Each is in
a dated results file or in the module history.

**Checks made at nomination but not at confirmation.** TLC found these
while the modules were first written. Each is now a mutation that
restores the bug.

- `Constitution.tla` — a Vice-Presidential nominee could be impeached,
  convicted and disqualified while pending, then confirmed anyway
  (`M_VP_RECHECK`).
- `Judiciary.tla` — a Chief Justice nominee could be confirmed to a
  district court while pending, then confirmed as Chief Justice, and sit
  on two courts (`M_CHIEF_RECHECK`).

**Two claims the earlier `Judiciary.tla` made, which TLC refutes.**

- `ExceptionsHonoured`, as a state predicate, failed when Congress
  excepted a head while an appeal in it was pending. That is *Ex parte
  McCardle* itself. The property is now checked at the step that takes
  the appeal, with `ExceptionsBindPending` and `Dismiss` for the step
  that decides it.
- `AppealsCourtsAreAppellate` failed when a closed case's district court
  was abolished and its identifier re-established as a court of appeals.
  It now reads the tier recorded at filing.

**One the prover found.** In `Executive.tla`, `M_SAMEPERSON` (one person
as both President and Vice President) also breaks `Disqualification`.
Convicting that person passes the presidency to themself. The proof's
inductive step for `Convict` needed President ≠ VP, and TLC confirms the
counterexample.

**One mutation that changes nothing.** In `Government.tla`, `M_RECHECK`
removes the re-check of a bill's applicability at enactment. It reaches
exactly the states of `none` (the row asserts the count). The re-check
is redundant in this model, because only one bill is in flight at a time
and nothing changes its precondition between passage and enactment.

**The graph claims of 1789 and the XXV cycle**: see "A claim TLC refuted"
above.

**In `Elections.tla`**, checked; `CountCanClose` is also proved, at every
number of candidates:

- **One person can lead both lists unless the rule is a majority.**
  `CountCanClose` was added after a probe with `M_PLURALITY` and three
  candidates reached a count that could not be announced: one person
  had the most votes for President and for Vice President. `M_PRE_XII`
  does the same. Under the text's majority rule TLC finds no such state,
  with two candidates or three.
- **The count can also stall on the ballot.** Amendment XII does not
  repeat Article II's "two Persons". If an elector may name one person
  twice (`M_SAME_NAME`), a person with a majority on both lists can be
  announced for neither office.
- **The executive power is continuous because of a statute.** With
  `M_NO_STATUTE`, a term that begins with neither a President elect nor
  a Vice President elect qualified leaves the office empty until one of
  them qualifies, which may be never.
- **Weak fairness on each officer separately is not enough.** Under
  `SpecEachAlone` a vacancy lasts forever while a Vice President elect
  qualifies in one term and none does in the next: the Vice President
  and the statute's officer are each obliged only from time to time,
  and neither ever acts. The fairness that works is on the two together.
- **Rejecting electors can make a majority.** Two electors are
  appointed and one votes, so nobody has a majority. Both Houses hold
  the other not lawfully certified, the whole number appointed falls to
  one, and the one vote elects (`NeverElectedByRejection`).
- **The quorum rules bind only at some sizes.** With three or four
  States a majority of all the States is already two-thirds of them, so
  `M_HOUSE_QUORUM` changes nothing there: its rows at those sizes hold,
  with the state count of `none`. Its other rows use five States, and
  `M_HOUSE_PRESENT`'s use four. The same holds for the Senate.
- **What one reading admits.** Read without Amendment XXII, Amendment
  XII's last sentence lets a person twice elected President be elected
  Vice President and become President again
  (`NeverThirdTermBySuccession`). This is a consequence of the reading
  the module fixes, not a claim about which reading is right.

## Running

Install the pinned tools once:

```bash
./install-tla.sh            # TLC; checks tools/tla2tools.jar against tools/TLC-PIN
tools/install-tlaps.sh      # TLAPS (Linux x86_64, macOS arm64); compared with tools/TLAPS-PIN
```

Check, prove and audit a module:

```bash
python3 scripts/tlc_rows.py rows/Executive-rows.txt -j 2    # results/Executive-results-<date>.txt
python3 scripts/proof_results.py Executive --threads 2      # results/Executive-proof-results-<date>.txt
python3 scripts/flip_test.py Executive --threads 2 M_HUMPHREY M_FECA ...
python3 scripts/proof_sync.py                               # IN SYNC / STALE for every results file
```

- **`scripts/tlc_rows.py`** runs every row of a row list with `-workers 1`.
  Each row is one TLC run with a `Mut` value, a spec, a property, the
  verdict it must give, and any constants it overrides. The script writes
  the dated results file only if every row is as expected, and never
  overwrites one. A rerun that reproduces a file says so; one that
  differs is written beside it with a letter suffix.
- **`scripts/proof_results.py`** runs `tools/tlapm --cleanfp --strict`
  with a throwaway cache. It writes the proof results file only if every
  obligation is proved.
- **`scripts/flip_test.py`** flips one mutation hypothesis in a scratch
  copy of the proof. It requires the proof to fail in a statement that
  carries that hypothesis.
- **`scripts/proof_sync.py`** compares every results file's digests with
  the tree, and the checker and prover with their pins. With `--run`, it
  re-checks each stale proof.

On a 4-core machine shared with other runs, each row list took between 20
minutes and two hours at `-j 2`.

**Pins.** `tools/tlapm` refuses a prover that is not the one pinned in
`tools/TLAPS-PIN` unless `TLAPM_UNPINNED=1`, and `tlc_rows.py` does the
same for TLC with `TLC_UNPINNED=1`. The 1.6.0-pre release tag is rebuilt
upstream, so `tools/install-tlaps.sh` fetches the pinned Linux tarball
from tla-kit's kept copy, which never moves; a macOS install comes from
upstream and may not match the pin. A results file made with another
build names that build, and moving the pin is the record of the change.

**CI, in the tla-kit image.** `.github/workflows/checks.yml` reruns the
row lists and the proofs in the
[tla-kit](https://github.com/scottcochran/tla-kit) image named by digest
in `tools/TLA-KIT-PIN`, and compares each fresh file with the newest
committed one (`scripts/compare_results.py`). CI never writes to
`results/`: the generators' `--out PATH` writes the fresh file elsewhere,
and a difference fails the job, with the fresh file kept as an artifact.
Before any job uses the image, `tools/check-kit-pin.sh` verifies the
release's attestation, checks the image's jar and prover against the pin,
and checks that the jar is the one in `tools/TLC-PIN`.
`scripts/ci_plan.py` runs only the modules a change can affect, because
one row list can take two hours on a 2-CPU runner. A manual run checks
every module. The image's prover (`ff40755`) is the one in
`tools/TLAPS-PIN`: the pin moved to it on 2026.11.17, when the earlier
build (`c8ddc44`) was no longer served anywhere, and the four proof
results files were regenerated in the image, so the proofs job compares
them in full. The move needed one step of `Government_proof.tla` split
(`ShapeNamedPaths` `<1>2`): the newer prover encodes `CASE` as a choice
among every arm whose guard holds, so each node's case must cite
`PoolsAreNew` to rule out the `n \in Agencies` arm. Should the two pins
name different builds again, the proofs job runs with `TLAPM_UNPINNED=1`
and compares obligation counts only, and a results file written by an
unpinned prover names the commit and backends the binary reports, not the
pin's.

To run one module as CI does:

```bash
IMAGE=$(tools/check-kit-pin.sh | tail -1)
docker run --rm -v "$PWD:/work" -w /work "$IMAGE" python3 scripts/tlc_rows.py rows/Executive-rows.txt -j 2 --out out/Executive-results.txt
python3 scripts/compare_results.py tlc Executive out/Executive-results.txt
```

**Configs.** The `.cfg` files in [`specs/`](specs/) describe a larger model: three
Representatives, two Senators, two agencies, every amendment. They exist
for the visualization tools and ad hoc runs, and set `Mut = "none"`.
Exhaustive runs at those constants are very large (`Elections.cfg` is
the exception: the row `c-cfg-safety` checks its constants). To sample
them:

```
./tlc -simulate num=100000 -depth 40 -workers auto -config Judiciary.cfg Judiciary.tla
```

A run like this is **sampled**, not checked. Only the row lists' results
files are evidence. The `./tlc` and `./tlc-workers` wrappers run TLC in
`specs/`, so modules and configs are named without a path.

## Visualization Tools

Four scripts in [`visuals/`](visuals/), with their shared helper `tlaviz.py`
and the pictures they draw, show what the specs do. Each picture is written
twice: as a PNG, and as an SVG that is light by default and dark when the
viewer asks for it (`prefers-color-scheme: dark`, or `data-theme="dark"` on
the root element), after the method of TOPAK's diagram family: every colour
is a presentation attribute for the light theme and a CSS rule on that
attribute for the dark one. An unchanged picture regenerates byte for byte,
so `git status` after a rerun says whether the model moved under it. A tic-tac-toe board has a few
thousand states, so its whole state graph can be dumped once and drawn;
these specs have millions, so each script instead runs TLC on a small
wrapper module that bounds the run (a depth `CONSTRAINT` for breadth-first
search, a length `INVARIANT` for simulation) and parses the states TLC
prints. The modules and their `.cfg` files are used as they are; the
wrappers live in a temporary directory.

Every state is drawn as **what differs from the initial state**, with
records and functions flattened to paths such as `bill.b1.status` or
`agency.ag1.head`, and coloured by who acted to reach it:

| Color | Who acted |
|-------|-----------|
| Yellow | Initial state |
| Light Blue | Congress (either house): bills, overrides, consent, statutes |
| Orange/Salmon | The President or the executive: signing, vetoes, nominations, removals |
| Green | The courts: decisions, appeals, judicial review |
| Red/Coral | Impeachment and trial |
| Plum | The People and the States: elections, Article V, filing suit |
| Gray | Time, death, resignation |

### Setup (Required Once)

Install TLC (into `tools/`; the jar is not tracked, its pin is) and the
`./tlc` and `./tlc-workers` wrappers, which run TLC in `specs/`:

```bash
./install-tla.sh
```

You also need Java and the GraphViz system binaries:
```bash
# macOS
brew install graphviz

# Ubuntu/Debian
sudo apt install graphviz

# Windows
winget install graphviz
```

The scripts run under [uv](https://docs.astral.sh/uv/), which installs the
`graphviz` Python package from `pyproject.toml`. Each takes `--help`, and
each can be run from any directory: it finds the modules in `specs/` and
writes its pictures beside itself in `visuals/`. To look at an SVG in both
themes, `visuals/render.py` rasterizes it (light with `rsvg-convert`, dark
with headless Chrome), whole or cropped at reading zoom:

```bash
uv run python visuals/render.py visuals/Government_authority.svg
uv run python visuals/render.py visuals/Government_authority_poster_1789.svg --needle "Congress holds" --h 900 --width 1800
```

---

### visuals/visualize_states.py

Draws the state graph of one module to a limited depth: every behaviour of
up to `depth` steps from the initial state.

**Usage:**
```bash
uv run python visuals/visualize_states.py [module] [depth]
```

- `module` (optional): `Constitution` (default), `Executive`, `Judiciary` or `Government`
- `depth` (optional): steps from the initial state (default: 2 for
  `Constitution`, 1 for the others, whose fan-out is much wider)
- `--merge N`: at the deepest level, collapse `N` or more sibling states
  reached by the same action into one dashed node that lists what they
  share and which variables vary (default 4; `0` draws every state)
- `--all-edges`: also draw, dotted, edges that do not go one level deeper
- `--keep-dot`: keep TLC's raw dump as `{module}_states_depth{N}.dot`

**Examples:**
```bash
uv run python visuals/visualize_states.py                   # Constitution, 2 steps
uv run python visuals/visualize_states.py Government        # the authority graph's first moves
uv run python visuals/visualize_states.py Judiciary         # many ways to set exceptions, merged
uv run python visuals/visualize_states.py Executive 2 --merge 0   # all 43 states
```

**Output:**
- `visuals/{module}_depth{N}.png` and `.svg`, e.g. [`Constitution_depth2.png`](visuals/Constitution_depth2.png)
  and [`Government_depth1.png`](visuals/Government_depth1.png)
- Console output: states by depth, and transitions by action

| Module | Depth 1 | Depth 2 |
|--------|---------|---------|
| Constitution | 7 | 39 |
| Executive | 8 | 43 |
| Judiciary | 147 | 2,803 |
| Government | 65 | 1,182 |

(Distinct states within that many steps of the initial state, with the
configs in this repository.)

---

### visuals/simulate_trace.py

Simulates and visualizes one random behaviour. TLC chooses every step
(`-simulate` with a seed, so a run can be repeated) and stops after
`--steps` steps, or earlier if no action is enabled.

**Usage:**
```bash
uv run python visuals/simulate_trace.py [module] [seed] [--steps N]
```

- `seed` (optional): random seed for a reproducible behaviour; without
  one a seed is chosen and printed
- `--steps` (optional): length of the behaviour (default: 20)

**Examples:**
```bash
uv run python visuals/simulate_trace.py                     # random Constitution run
uv run python visuals/simulate_trace.py Constitution 42     # reproducible run
uv run python visuals/simulate_trace.py Government 3 --steps 40
```

**Output:**
- Console output showing each step, who acted, and what it changed
- `visuals/{module}_trace.png` or `visuals/{module}_trace_seed{N}.png`, and the
  `.svg` beside it, e.g.
  [`Constitution_trace_seed42.png`](visuals/Constitution_trace_seed42.png): one
  node per state, the lines changed by that step in bold and marked `▸`

**Sample console output** (`Constitution 42`):
```
Step 1: ProposeByConvention  (People and States (elections, Art. V, suits))
  amend.a1.status: None → Proposed
  amend.a1.route: None → Convention
--------------------
Step 2: Elect  (People and States (elections, Art. V, suits))
  president: NoOne → p2
  vicePresident: NoOne → p1
  terms.p2: 0 → 1
--------------------
Step 3: VicePresidentVacates  (Time, death, resignation)
  vicePresident: p1 → NoOne
```

`Government.tla`'s `Sue` and `Exercise` sit under `\E e \in edges`, which
TLC cannot split into separate actions, so it reports them as `Next`; the
scripts tell them apart by the edge recorded in `last`.

---

### visuals/authority_graph.py

`Government.tla`'s state *is* a graph, so this script draws the `edges`
variable itself: nodes for the People, the States, the Constitution, the
branches and the agencies and courts in existence; edges colored by kind
(Power blue, Select green, Amend purple, Control gray), dashed if put there
by statute rather than the Constitution.

**Usage:**
```bash
uv run python visuals/authority_graph.py [seed] [--steps N] [--layer grant|control|all]
```

- No seed: the graph of 1789, [`visuals/Government_authority.png`](visuals/Government_authority.png)
  (and `.svg`)
- With a seed: simulate `--steps` steps (default 40) and draw the graph as
  it ends, marking edges added by amendment (bold), edges repealed (dotted
  gray), statutory edges under challenge (red, ⚖) and the edge that fired
  last, e.g. [`visuals/Government_authority_seed6.png`](visuals/Government_authority_seed6.png)
  (XXV ratified and XVII proposed, an agency created, and two of its
  statutory edges challenged in court)
- `--layer` draws only the grant layer or only the control layer

---

### visuals/authority_poster.py

The same graph as a 24 × 36 in print poster, for the founding graph or for
any later year, in [`visuals/`](visuals/):
[`Government_authority_poster_1789.pdf`](visuals/Government_authority_poster_1789.pdf)
and [`Government_authority_poster_2026.pdf`](visuals/Government_authority_poster_2026.pdf)
(previews: [1789](visuals/Government_authority_poster_1789.png),
[2026](visuals/Government_authority_poster_2026.png)), and the same poster as
one themed SVG each:
[`Government_authority_poster_1789.svg`](visuals/Government_authority_poster_1789.svg),
[`Government_authority_poster_2026.svg`](visuals/Government_authority_poster_2026.svg).

**Usage:**
```bash
uv run python visuals/authority_poster.py               # 1789: the founding graph
uv run python visuals/authority_poster.py --year 2026   # as amended through 2026
```

`--year` applies every amendment in the model ratified by that year: XVII
(1913) moves the Senate's Select edge from the States to the People, and XXV
(1967) lets the President nominate a Vice President whom Congress confirms,
and adds the inability edges. What each amendment
changes comes from the model: the script compares the text edges just before
and just after the `Ratify` step in simulated behaviours. Only the years are
written into the script, in `RATIFIED`, and it stops if the model gains an
amendment that has no year there.

Instead of one tangle of edges, the poster separates the two layers.
The grant layer is drawn as a chain read top to bottom. The control layer
draws one arrow per direction between branches, its width the number of
checks, with the checks listed beside it. Headline numbers (edge counts,
Congress's checks against the other branches', grant cycles among
government bodies: none in 1789, the President–Vice President loop from 1967)
are computed from the graph, and the edges come from TLC.
The script stops if the model has an edge the poster's layout does not
place.

The footer says what the graph leaves out, and two of its statements are
tied to the build. It says federal checks on the States are left out, and
the script stops if the model gains a control edge onto the States. It says
the courts' doctrine is that of one year in every year's graph, because the
model has no year at which a doctrine begins; that year is the latest case
cited in the list of struck edges (`FORBIDDEN`).

Writes `visuals/Government_authority_poster_YEAR.html` and `.svg` (the SVG
lays the page's text out itself, wrapped with the font metrics in
`visuals/metrics.py`, and shrinks the two main figures a little if a year's
copy would otherwise run into the footer), then renders the PDF and PNG
beside them if Node.js and Playwright are installed; otherwise print the HTML
to PDF at 24 × 36 in from a browser.

---

## Ideas for next steps

- Congressional elections: seats that are filled, vacated and refilled,
  Senate classes, and each House judging its own elections. With members
  grouped by State, the House's contingent vote can be built from its
  delegations.
- `Elections.tla` in place of the one-step `Elect` in `Constitution.tla`
  and `Executive.tla`.
- Refinement mappings from `Constitution.tla`, `Executive.tla` and
  `Judiciary.tla` to `Government.tla`, so every action in the detailed
  modules is shown to be the firing of an edge in the authority graph.
- Judicial review as a holding that voids a law in `Constitution.tla`.
- Staggered Senate classes (Art. I §3 cl. 2).
- Named-member votes instead of counts, to express conflict-of-interest rules
  such as the Chief Justice presiding at a presidential trial.
- Liveness proofs. The three leads-to properties are quantified over bills,
  agencies or edges. They need either one instance at a time or a second,
  kernel-checked prover, as the skill describes.
- A fixpoint theory for `Reach`, so that `Government.tla`'s global
  reachability claims can be proved from their local forms rather than
  only checked.
- `Constitution.tla` rows with every machine on, so that every
  mutation-against-property cell is checked as well as proved. This needs
  a bigger machine: one such row is 2.8 million states.
- Print a row's `constraint=` in its results file. Today it appears only
  in the row list, which the results file names by digest.

## License

Code, specifications and tooling are Apache-2.0 ([LICENSE](LICENSE));
documentation, result transcripts and pictures are CC BY 4.0
([LICENSE-DOCS](LICENSE-DOCS)). See [NOTICE](NOTICE) for how the split
applies. The skills under `.claude/skills/` keep the licences they have in
TOPAK and tla-kit.
