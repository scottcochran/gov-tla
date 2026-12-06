------------------------------ MODULE Combined ------------------------------
(***************************************************************************)
(* Constitution.tla, Executive_A1.tla and Judiciary.tla run together over  *)
(* shared state. Each is instantiated, none is edited, and every step here *)
(* is made of their actions as written, so every guard and every mutation  *)
(* of theirs comes along unrewritten. Proved in Combined_proof.tla.        *)
(*                                                                         *)
(* SHARED. Five variables are one variable for every module that has them: *)
(* president, vicePresident and inSession (Constitution, Executive),       *)
(* impeached and disqualified (all three). Every other variable belongs to *)
(* one module (cOwn, xOwn, jOwn). Two names collide and are renamed here:  *)
(* nominee (cNominee, jNominee) and Mut (CMut, XMut, JMut, below).         *)
(*                                                                         *)
(* THE RULE FOR A STEP. A step that several modules have is taken by all   *)
(* of them at once: the conjunction of their actions. A step one module    *)
(* has is taken by it alone: its action, and the other modules' own        *)
(* variables unchanged.                                                    *)
(*   together, C and X     Elect, PresidentVacates, VicePresidentVacates,  *)
(*                         Adjourn, Convene (the President convening is    *)
(*                         X's ConveneByPresident with C's Convene)        *)
(*   together, all three   Convict, Acquit                                 *)
(*   alone                 Impeach, by whichever module knows the person   *)
(*                         as an officer: each module's Impeach asks that  *)
(*                         the person hold one of its own offices, so      *)
(*                         taken together only someone in office in all    *)
(*                         three could be impeached                        *)
(*   alone                 every other action of each module               *)
(* Where two modules joined in a step disagree about a shared variable the *)
(* step is not enabled, and nothing says so: hence a witness for every     *)
(* joined step.                                                            *)
(*                                                                         *)
(* Each "alone" group repeats, as a conjunct, what its actions already     *)
(* imply about the shared variables (UNCHANGED shared, or the one change   *)
(* an impeachment or a Vice Presidential confirmation makes). The          *)
(* conjuncts restrict nothing: Combined_proof.tla proves each is implied   *)
(* (the Frame... lemmas). They are there so that a proof about one module  *)
(* need not open the actions of another.                                   *)
(*                                                                         *)
(* PROPERTIES                                                              *)
(*   KSafety   OfficeRules.tla's four properties (Art. I s.6 cl.2, s.3     *)
(*             cl.7, Art. II s.4) over every office of all three modules   *)
(*             at once: K is OfficeRules.tla instantiated on the union of  *)
(*             the three mappings (the ...ToOfficeRules modules).          *)
(*   KRefines  K!Spec: every behaviour here, so read, is a behaviour of    *)
(*             OfficeRules.tla. Checked by TLC; not proved (Combined_proof *)
(*             proves KSafety from the modules' own properties instead).   *)
(*   CSafety, XSafety, JSafety   each module's own Safety, in company. A   *)
(*             module's own proof is of its own Spec, in which it alone    *)
(*             writes the shared variables; here the others write them     *)
(*             too. Combined_proof.tla proves each conjunct again for this *)
(*             Spec.                                                       *)
(*   CRefines, XRefines, JRefines   C!Spec, X!Spec, J!Spec. Each must be   *)
(*             VIOLATED: this module refines none of the three, because    *)
(*             each takes the others' impeachments (and X the Vice         *)
(*             President C's ConfirmVP seats) for a step it has not got.   *)
(*                                                                         *)
(* MUTATIONS (Mut; one at a time)                                          *)
(*   M_SEPARATE_TRIALS  this module's own: each module convicts alone.     *)
(*                      Breaks KSafety (Disqualification) and KRefines: a  *)
(*                      judge who heads an agency, convicted as a judge,   *)
(*                      keeps the agency.                                  *)
(*   M_INCOMPAT         the guard of Art. I s.6 cl.2 removed in all three  *)
(*                      (C M_INCOMPAT, X M_PLACEMEN, J M_INCOMPAT).        *)
(*   M_DQ               the disqualification guard removed in all three    *)
(*                      (C M_DQ, X M_DISQUAL, J M_DISQUAL).                *)
(*   M_SAME_PERSON      one person may be elected to both offices          *)
(*                      (C M_ONE_PERSON, X M_SAMEPERSON). The two modules  *)
(*                      disagree on who then succeeds that person          *)
(*                      convicted, so no step convicts them:               *)
(*                      NeverConvictsBoth HOLDS.                           *)
(*   any other mutation of one module, under its own name: it is in force  *)
(*   in that module and the others run unmutated.                          *)
(*                                                                         *)
(* WITNESSES, each to be VIOLATED unless marked                            *)
(*   NeverElected, NeverReelected, NeverSucceeded, NeverVPVacates,         *)
(*   NeverAdjourned, NeverPresidentConvenes, NeverConvicted,               *)
(*   NeverAcquitted          each joined step happens                      *)
(*   NeverTwoBranches        one person in an executive and a judicial     *)
(*                           office (the text bars only members of         *)
(*                           Congress; Jay and Marshall)                   *)
(*   NeverJudgePresident     a sitting judge elected President             *)
(*   NeverHeadIsVP           an agency head confirmed Vice President by    *)
(*                           C's ConfirmVP, and still head                 *)
(*   NeverTwoTrials          two persons await trial                       *)
(*   NeverMixedTrials        of whom one is a judge and one is not         *)
(*   NeverJudgeNoPresident   a judge nominated with the Presidency vacant: *)
(*                           Judiciary.tla's nominations ask for no        *)
(*                           President                                     *)
(*   NeverNomineeConvicted   a pending nominee of one module disqualified  *)
(*   NeverConvictsBoth       HOLDS, under M_SAME_PERSON too (above)        *)
(*                                                                         *)
(* ABSTRACTED. Whatever each module abstracts. No office is in two         *)
(* modules: Constitution.tla's Offices are a pool beside the agencies and  *)
(* the courts. Judiciary.tla does not assume that members of Congress are  *)
(* among Persons; the other two do, and so does this module (CongressWF).  *)
(* Elections.tla, SenateRules.tla and NPVIC.tla are not here: Elect is one *)
(* step.                                                                   *)
(***************************************************************************)
EXTENDS Naturals, FiniteSets

CONSTANTS
  Mut,
  Persons, House, Senate, Eligible, NoOne, States,
  \* Constitution.tla
  Bills, RevenueBills, Offices, Amendments, SuffrageAmendments,
  \* Executive_A1.tla
  Agencies, Treaties, Charters, ActingLimit,
  \* Judiciary.tla
  CourtIds, SupremeCourt, Cases, Kinds, MaxSeats, MaxSalary

VARIABLES
  president, vicePresident, impeached, disqualified, inSession,
  \* Constitution.tla's own
  bill, terms, vpNominee, officer, cNominee, recess, amend,
  shortOverride, tenDayBreach, shortConviction, vpWithoutHouse, recessWhileSitting,
  \* Executive_A1.tla's own
  inability, atWar, agency, treaty, pardoned,
  congressAppointed, congressRemoved, warWithoutStatute, treatyShort,
  \* Judiciary.tla's own
  courts, tier, location, seats, salary, exceptions, bench, jNominee,
  chiefJustice, chiefNominee, unseated, case,
  payCut, offBenchOtherwise, exceptedTaken, exceptedDecided

shared == <<president, vicePresident, impeached, disqualified, inSession>>
cOwn == <<bill, terms, vpNominee, officer, cNominee, recess, amend,
          shortOverride, tenDayBreach, shortConviction, vpWithoutHouse, recessWhileSitting>>
xOwn == <<inability, atWar, agency, treaty, pardoned,
          congressAppointed, congressRemoved, warWithoutStatute, treatyShort>>
jOwn == <<courts, tier, location, seats, salary, exceptions, bench, jNominee,
          chiefJustice, chiefNominee, unseated, case,
          payCut, offBenchOtherwise, exceptedTaken, exceptedDecided>>
vars == <<shared, cOwn, xOwn, jOwn>>

(* ---- One Mut, and what it is in each module --------------------------- *)

COnly == {"M_UNICAMERAL", "M_ORIGIN", "M_OVR_ONE_HOUSE", "M_OVR_VOTE", "M_NO_POCKET",
          "M_POCKET_SITTING", "M_BLOUNT", "M_CONVICT_VOTE", "M_XXII", "M_VP_RECHECK",
          "M_CONSENT_RECHECK", "M_NO_REMOVAL", "M_RATIFY_VOTE", "M_SUFFRAGE",
          "M_XXV_SENATE", "M_PRO_FORMA"}
XOnly == {"M_NOVP", "M_ACTWHILEFILLED", "M_PREFVRA", "M_FECA", "M_GRH", "M_JOINTRES",
          "M_HUMPHREY", "M_DANBY", "M_STATECRIME", "M_PREROGATIVE", "M_AUG6"}
JOnly == {"M_ABOLISH_SC", "M_CHASE", "M_CHIEF_RECHECK", "M_CHISHOLM", "M_CIRCUIT",
          "M_CONFIRM_RECHECK", "M_COURT_OF_UNION", "M_EXCEPTIONS", "M_KEPNER", "M_MARBURY",
          "M_MCCARDLE", "M_NOIMPEACH", "M_NOJURY", "M_NORTHERN_PIPELINE", "M_PAYCUT",
          "M_REESTABLISH", "M_SHRINK", "M_TENURE", "M_TREASON", "M_VACANCY_RECHECK",
          "M_VENUE"}
Muts == {"none", "M_SEPARATE_TRIALS", "M_INCOMPAT", "M_DQ", "M_SAME_PERSON"}
        \cup COnly \cup XOnly \cup JOnly

CMut == IF Mut = "M_SAME_PERSON" THEN "M_ONE_PERSON"
        ELSE IF Mut \in COnly \cup {"M_INCOMPAT", "M_DQ"} THEN Mut ELSE "none"
XMut == IF Mut = "M_INCOMPAT" THEN "M_PLACEMEN"
        ELSE IF Mut = "M_DQ" THEN "M_DISQUAL"
        ELSE IF Mut = "M_SAME_PERSON" THEN "M_SAMEPERSON"
        ELSE IF Mut \in XOnly THEN Mut ELSE "none"
JMut == IF Mut = "M_DQ" THEN "M_DISQUAL"
        ELSE IF Mut \in JOnly \cup {"M_INCOMPAT"} THEN Mut ELSE "none"

C == INSTANCE Constitution WITH Mut <- CMut, nominee <- cNominee
X == INSTANCE Executive_A1 WITH Mut <- XMut
J == INSTANCE Judiciary    WITH Mut <- JMut, nominee <- jNominee

\* The three modules' assumptions on the constants, named here so that TLC
\* checks each configuration against them and the proof cites them.
ASSUME MutKnown       == Mut \in Muts
ASSUME CongressWF     == /\ House \subseteq Persons /\ Senate \subseteq Persons
                         /\ House \cap Senate = {}
ASSUME EligibleWF     == Eligible \subseteq Persons
ASSUME NoOneWF        == NoOne \notin Persons
ASSUME RevenueWF      == RevenueBills \subseteq Bills
ASSUME SuffrageWF     == SuffrageAmendments \subseteq Amendments
ASSUME FiniteWF       == /\ IsFiniteSet(House) /\ IsFiniteSet(Senate)
                         /\ IsFiniteSet(States) /\ IsFiniteSet(Persons)
ASSUME ChartersWF     == Charters \subseteq X!CharterRecord
ASSUME ActingLimitWF  == ActingLimit \in Nat
ASSUME SupremeCourtWF == SupremeCourt \in CourtIds
ASSUME KindsWF        == Kinds \subseteq J!AllKinds

\* For the rows: Executive's six statutes, or one department alone.
KnownCharters == X!KnownCharters
OneDepartment ==
  {[branch |-> "Executive", executesLaw |-> TRUE, removal |-> "AtWill", vesting |-> "Head"]}

Init == C!Init /\ X!Init /\ J!Init

(* ---- Steps taken together ---------------------------------------------- *)

trial == <<impeached, disqualified>>

Elect(p, v) ==
  C!Elect(p, v) /\ X!Elect(p, v) /\ UNCHANGED <<jOwn, trial>>

PresidentVacates ==
  C!PresidentVacates /\ X!PresidentVacates /\ UNCHANGED <<jOwn, trial>>

VicePresidentVacates ==
  C!VicePresidentVacates /\ X!VicePresidentVacates /\ UNCHANGED <<jOwn, trial>>

Adjourn == C!Adjourn /\ X!Adjourn /\ UNCHANGED <<jOwn, trial>>

Convene == C!Convene /\ X!Convene /\ UNCHANGED <<jOwn, trial>>

ConveneByPresident ==
  C!Convene /\ X!ConveneByPresident /\ UNCHANGED <<jOwn, trial>>

\* Each module removes the convicted from its own offices. The Senate votes
\* once; the modules count it differently, so each count is its own.
ConvictTogether(p, dq) ==
  /\ \E n \in C!VotesIn("Senate") : C!Convict(p, n, dq)
  /\ X!Convict(p, dq)
  /\ \E n \in J!SenateVotes : J!Convict(p, n, dq)

ConvictApart(p, dq) ==
  \/ (\E n \in C!VotesIn("Senate") : C!Convict(p, n, dq)) /\ UNCHANGED <<xOwn, jOwn>>
  \/ X!Convict(p, dq) /\ UNCHANGED <<cOwn, jOwn>>
  \/ /\ \E n \in J!SenateVotes : J!Convict(p, n, dq)
     /\ UNCHANGED <<cOwn, xOwn, president, vicePresident, inSession>>

Convict(p, dq) ==
  IF Mut = "M_SEPARATE_TRIALS" THEN ConvictApart(p, dq) ELSE ConvictTogether(p, dq)

Acquit(p) == C!Acquit(p) /\ X!Acquit(p) /\ J!Acquit(p)

(* ---- Steps taken alone -------------------------------------------------- *)

\* What an impeachment does to the shared variables, whoever impeaches.
Impeaches(p) ==
  /\ impeached' = impeached \cup {p}
  /\ UNCHANGED <<president, vicePresident, disqualified, inSession>>

ImpeachC(p) ==
  /\ \E n \in C!VotesIn("House") : C!Impeach(p, n)
  /\ Impeaches(p) /\ UNCHANGED <<xOwn, jOwn>>
ImpeachX(p) ==
  /\ X!Impeach(p)
  /\ Impeaches(p) /\ UNCHANGED <<cOwn, jOwn>>
ImpeachJ(p) ==
  /\ \E n \in J!HouseVotes : J!Impeach(p, n)
  /\ Impeaches(p) /\ UNCHANGED <<cOwn, xOwn>>

Impeach(p) == ImpeachC(p) \/ ImpeachX(p) \/ ImpeachJ(p)

\* Amend. XXV s.2 is Constitution.tla's alone; Executive_A1.tla sees the
\* Vice Presidency filled.
ConfirmVP ==
  /\ \E h \in C!VotesIn("House"), s \in C!VotesIn("Senate") : C!ConfirmVP(h, s)
  /\ vicePresident' = vpNominee
  /\ UNCHANGED <<president, impeached, disqualified, inSession>>
  /\ UNCHANGED <<xOwn, jOwn>>

CAlone ==
  /\ \/ \E b \in Bills :
          \/ \E c \in C!Chambers : C!Introduce(b, c)
          \/ \E c \in C!Chambers : \E n \in C!VotesIn(c) : C!PassChamber(b, c, n)
          \/ C!Sign(b) \/ C!Veto(b)
          \/ C!BecomeLawUnsigned(b) \/ C!PocketVeto(b) \/ C!FailOverride(b)
          \/ \E c \in C!Chambers : \E n \in C!VotesIn(c) : C!Override(b, c, n)
     \/ C!RejectVP
     \/ \E p \in Persons : C!NominateVP(p)
     \/ \E o \in Offices :
          \/ \E p \in Persons : C!Nominate(o, p) \/ C!RecessAppoint(o, p)
          \/ \E n \in C!VotesIn("Senate") : C!Consent(o, n)
          \/ C!Reject(o) \/ C!OfficerResigns(o)
     \/ \E a \in Amendments :
          \/ \E h \in C!VotesIn("House"), s \in C!VotesIn("Senate") :
               C!ProposeByCongress(a, h, s)
          \/ \E n \in C!StateVotes : C!ProposeByConvention(a, n)
          \/ \E n \in C!StateVotes : C!Ratify(a, n)
  /\ UNCHANGED shared
  /\ UNCHANGED <<xOwn, jOwn>>

XAlone ==
  /\ \/ X!DeclareInability \/ X!CabinetDeclares \/ X!DeclareAble
     \/ \E v \in X!Votes : X!CongressDecides(v)
     \/ X!AgencySteps
     \/ \E v \in X!Votes : X!DeclareWar(v)
     \/ \E k \in X!Offences : X!Pardon(k)
     \/ \E t \in Treaties : X!Negotiate(t)
     \/ \E t \in Treaties, v \in X!Votes : X!RatifyTreaty(t, v)
     \/ \E t \in Treaties : X!RejectTreaty(t)
  /\ UNCHANGED shared
  /\ UNCHANGED <<cOwn, jOwn>>

JAlone ==
  /\ \/ \E c \in CourtIds, t \in J!Tiers, st \in States \cup {"None"},
           h \in J!HouseVotes, s \in J!SenateVotes : J!EstablishCourt(c, t, st, h, s)
     \/ \E c \in CourtIds, h \in J!HouseVotes, s \in J!SenateVotes : J!AbolishCourt(c, h, s)
     \/ \E c \in CourtIds, n \in 1..MaxSeats, h \in J!HouseVotes, s \in J!SenateVotes :
           J!SetSeats(c, n, h, s)
     \/ \E c \in CourtIds, n \in 0..MaxSalary, h \in J!HouseVotes, s \in J!SenateVotes :
           J!SetSalary(c, n, h, s)
     \/ \E E \in SUBSET Kinds, h \in J!HouseVotes, s \in J!SenateVotes :
           J!SetExceptions(E, h, s)
     \/ \E c \in CourtIds, p \in Persons : J!NominateJudge(c, p)
     \/ \E c \in CourtIds, n \in J!SenateVotes : J!ConfirmJudge(c, n)
     \/ \E c \in CourtIds : J!RejectJudge(c)
     \/ \E p \in Persons : J!NominateChief(p)
     \/ \E n \in J!SenateVotes : J!ConfirmChief(n)
     \/ J!RejectChief
     \/ \E c \in CourtIds, p \in Persons : J!Resign(c, p)
     \/ \E c \in CourtIds, p \in Persons : J!TermExpires(c, p)
     \/ \E x \in Cases, k \in Kinds, c \in CourtIds, st \in States \cup {"None"} :
           J!File(x, k, c, st)
     \/ \E x \in Cases, j \in BOOLEAN, w \in 0..2, conf \in BOOLEAN, v \in J!Verdicts :
           J!Decide(x, j, w, conf, v)
     \/ \E x \in Cases, c \in CourtIds : J!Appeal(x, c)
     \/ \E x \in Cases, v \in J!Verdicts : J!AppellateDecide(x, v)
     \/ \E x \in Cases : J!Dismiss(x)
     \/ \E x \in Cases : J!Close(x)
  /\ UNCHANGED shared
  /\ UNCHANGED <<cOwn, xOwn>>

Next ==
  \/ \E p, v \in Persons : Elect(p, v)
  \/ PresidentVacates \/ VicePresidentVacates
  \/ Adjourn \/ Convene \/ ConveneByPresident
  \/ \E p \in Persons : Impeach(p) \/ Acquit(p)
  \/ \E p \in Persons, dq \in BOOLEAN : Convict(p, dq)
  \/ ConfirmVP
  \/ CAlone \/ XAlone \/ JAlone

Spec == Init /\ [][Next]_vars

(* ---- OfficeRules.tla over every office ---------------------------------- *)

Presidency     == <<"elected", "President">>
VicePresidency == <<"elected", "VicePresident">>
Office(o)      == <<"appointed", o>>
Head(a)        == <<"head", a>>
Inferior(a)    == <<"inferior", a>>
ActingHead(a)  == <<"acting", a>>
Judgeship(c)   == <<"judge", c>>
ChiefOffice    == <<"chief", SupremeCourt>>

KOffices ==
  {Presidency, VicePresidency} \cup {Office(o) : o \in Offices}
  \cup {Head(a) : a \in Agencies} \cup {Inferior(a) : a \in Agencies}
  \cup {ActingHead(a) : a \in Agencies}
  \cup {Judgeship(c) : c \in CourtIds} \cup {ChiefOffice}

Present(S) == {x \in S : x[1] # NoOne}
LiveAgencies == {a \in Agencies : X!Live(a)}

holdsBar ==
  Present({<<president, Presidency>>, <<vicePresident, VicePresidency>>,
           <<chiefJustice, ChiefOffice>>}
          \cup {<<officer[o], Office(o)>> : o \in Offices}
          \cup {<<agency[a].head, Head(a)>> : a \in LiveAgencies}
          \cup {<<agency[a].inferior, Inferior(a)>> : a \in LiveAgencies}
          \cup {<<agency[a].acting, ActingHead(a)>> : a \in LiveAgencies})
  \cup (UNION {{<<p, Judgeship(c)>> : p \in bench[c]} : c \in CourtIds})

pendingBar ==
  Present({<<vpNominee, VicePresidency>>, <<chiefNominee, ChiefOffice>>}
          \cup {<<cNominee[o], Office(o)>> : o \in Offices}
          \cup {<<agency[a].headNominee, Head(a)>> : a \in Agencies}
          \cup {<<jNominee[c], Judgeship(c)>> : c \in CourtIds})

Legislators == House \cup Senate

K == INSTANCE OfficeRules WITH
       Mut          <- "none",
       Offices      <- KOffices,
       holds        <- holdsBar,
       pending      <- pendingBar,
       keptOffice   <- FALSE

KRefines == K!Spec
KSafety  == K!Safety
CSafety  == C!Safety
XSafety  == X!Safety
JSafety  == J!Safety
CRefines == C!Spec
XRefines == X!Spec
JRefines == J!Spec

(* ---- Witnesses ---------------------------------------------------------- *)

NeverElected    == president = NoOne
NeverReelected  == [][\A p, v \in Persons : ~(president = p /\ Elect(p, v))]_vars
NeverSucceeded  == [][~PresidentVacates]_vars
NeverVPVacates  == [][~VicePresidentVacates]_vars
NeverAdjourned  == inSession
NeverPresidentConvenes == [][~ConveneByPresident]_vars
NeverConvicted  == [][\A p \in Persons, dq \in BOOLEAN : ~Convict(p, dq)]_vars
NeverAcquitted  == [][\A p \in Persons : ~Acquit(p)]_vars

IsJudge(p)    == J!IsJudge(p) \/ p = chiefJustice
NeverTwoBranches    == \A p \in Persons : ~(X!InOffice(p) /\ IsJudge(p))
NeverJudgePresident == president = NoOne \/ ~IsJudge(president)
NeverHeadIsVP ==
  \A a \in Agencies : ~(X!Live(a) /\ agency[a].head # NoOne /\ agency[a].head = vicePresident)
NeverTwoTrials   == \A p, q \in impeached : p = q
NeverMixedTrials == \A p, q \in impeached : IsJudge(p) = IsJudge(q)
NeverJudgeNoPresident ==
  [][\A c \in CourtIds, p \in Persons : ~(president = NoOne /\ J!NominateJudge(c, p))]_vars
NeverNomineeConvicted == \A x \in pendingBar : x[1] \notin disqualified
NeverConvictsBoth ==
  [][\A p \in Persons, dq \in BOOLEAN :
       ~(p = president /\ p = vicePresident /\ Convict(p, dq))]_vars

\* TLC only. Constitution.tla's bound on elections (it binds under M_XXII),
\* and the parts of Executive_A1.tla with no constant to switch them off.
Bound      == C!ElectionsBound
QuietBound == Bound /\ ~atWar /\ pardoned = {}
DaysBound  == X!DaysBound
=============================================================================
