------------------------------- MODULE NPVIC -------------------------------
(****************************************************************************)
(* The Agreement Among the States to Elect the President by National        *)
(* Popular Vote, and the electors' vote and the count that follow it.       *)
(*                                                                          *)
(* This is not constitutional text. Art. II s.1 cl.2 has each State appoint *)
(* its electors "in such Manner as the Legislature thereof may direct";     *)
(* the compact is a manner some legislatures have directed, to apply once   *)
(* the States that have enacted it hold a majority of the electoral votes.  *)
(* It has never governed an election. As of 29 November 2026 it is enacted  *)
(* in eighteen States and the District of Columbia, 222 of 538 electoral    *)
(* votes, 48 short; the last to enact was Virginia (HB 965, 13 April 2026). *)
(* Sections are cited as Delaware enacted them (15 Del. C. ss.4301A-4305A,  *)
(* 82 Del. Laws c.7): "III(e)" is Article III, subsection (e) there.        *)
(* The module stands alone and does not extend Elections.tla, which is      *)
(* cited by digest and frozen; a later refinement would show that every     *)
(* Appoint here is an Appoint there.                                        *)
(*                                                                          *)
(* ONE ELECTION, THEN THE NEXT. No State has enacted (Init). States enact   *)
(* and withdraw; on 20 July the year is fixed as governed or not; each      *)
(* State holding a statewide popular election counts, and states its count  *)
(* or does not; the federal day passes; each member's chief election        *)
(* official adds the counts and so designates a national winner; every      *)
(* State appoints; the electors vote; Congress rejects votes or does not,   *)
(* and announces; a President qualifies, and deferred withdrawals take      *)
(* effect.                                                                  *)
(*                                                                          *)
(* PROPERTIES (safety; each an invariant, local as noted)                   *)
(*   GovernsOnlyAtMajority  III(i), IV(a): Article III governs a year only  *)
(*                       if, on 20 July, the compact is in effect in States *)
(*                       holding a majority of the electoral votes. Flag    *)
(*                       set by July20.                                     *)
(*   WithdrawalDeferred  IV(b): no withdrawal made after 20 July takes      *)
(*                       effect before a President or Vice President has    *)
(*                       qualified for the next term. Flag set by Withdraw. *)
(*   DormantChangesNothing  III(i): in a year the compact does not govern,  *)
(*                       every State holding a popular election appoints    *)
(*                       the slate its own voters chose. Over the           *)
(*                       appointments, each written once by Appoint.        *)
(*   TotalIsOfEveryPopularElection  III(a): an official's total adds the    *)
(*                       count of every State "in which votes have been     *)
(*                       cast in a statewide popular election", member or   *)
(*                       not, and of no other. Over the determinations,     *)
(*                       each written once by Determine.                    *)
(*   ConclusiveStatements  III(e): an official takes as a State's count     *)
(*                       the statement that State made by the federal day,  *)
(*                       where it made one. Flag set by Determine.          *)
(*   MembersAppointNationalWinner  III(c): in a governed year a member      *)
(*                       appoints the slate its official designated the     *)
(*                       national winner. Over the appointments.            *)
(*   TieGoesToStateWinner  III(f): on a tie for the largest national total, *)
(*                       a member appoints the slate its own voters chose.  *)
(*                       Over the appointments.                             *)
(*   OneNationalWinner   where every State holding a popular election       *)
(*                       stated its count by the day, every member's        *)
(*                       official designates the same winner. A             *)
(*                       consequence, not a rule, and no one guard decides  *)
(*                       it: each official adds the same statements. State  *)
(*                       predicate.                                         *)
(*   NationalWinnerElected  the compact's purpose: in a governed year in    *)
(*                       which the members' officials all designate one     *)
(*                       slate and Congress rejects no member's votes, that *)
(*                       slate is announced. A consequence: the members     *)
(*                       hold a majority of the electoral votes the States  *)
(*                       are entitled to, hence of the electors appointed   *)
(*                       (Amend. XII). Flag set by Announce.                *)
(*   Safety              the conjunction of the nine.                       *)
(*                                                                          *)
(* MUTATIONS (Mut; one check each; "breaks" is what TLC must show). The     *)
(* compact has never been in force, so none is earlier law but the first.   *)
(*   M_WINNER_TAKE_ALL   a member appoints its own voters' slate in a       *)
(*                       governed year: the law of every member today.      *)
(*                       Breaks MembersAppointNationalWinner and            *)
(*                       NationalWinnerElected.                             *)
(*   M_NO_JULY20         governed or not is decided when the member's       *)
(*                       official acts, not on 20 July. Breaks              *)
(*                       DormantChangesNothing (a State enacts in August).  *)
(*   M_ALWAYS_ON         a member applies Article III below the majority.   *)
(*                       Breaks DormantChangesNothing.                      *)
(*   M_STATES_NOT_VOTES  a majority of the States, not of the electoral     *)
(*                       votes. Breaks GovernsOnlyAtMajority and            *)
(*                       NationalWinnerElected.                             *)
(*   M_NO_BLACKOUT       a withdrawal takes effect when made. Breaks        *)
(*                       WithdrawalDeferred and NationalWinnerElected (a    *)
(*                       member leaves after election day and the members   *)
(*                       left hold no majority).                            *)
(*   M_MEMBERS_ONLY      the total adds the members' counts alone. Breaks   *)
(*                       TotalIsOfEveryPopularElection.                     *)
(*   M_LATE_STATEMENT    an official may take a count revised after the day *)
(*                       (a recount; a certificate revised under 3 U.S.C.   *)
(*                       5(c)(1)(B)). Breaks ConclusiveStatements and       *)
(*                       OneNationalWinner.                                 *)
(*   M_NO_TIE_RULE       on a national tie a member appoints any tied       *)
(*                       slate. Breaks TieGoesToStateWinner.                *)
(*   M_FAITHLESS         a State's electors vote against the slate's        *)
(*                       pledge: Baca v. Colorado Department of State (10th *)
(*                       Cir. 2019), reversed with Chiafalo v. Washington   *)
(*                       (2020). Breaks NationalWinnerElected.              *)
(* Every other (mutation, property) pair must HOLD.                         *)
(*                                                                          *)
(* DEADLOCK: no state is terminal; each stage can be closed and Qualify     *)
(* opens the next election, so TLC's -deadlock flag hides nothing.          *)
(*                                                                          *)
(* REACHABILITY WITNESSES (Never..., each must be VIOLATED under "none"):   *)
(* a governed year; an ungoverned year; a slate announced; the choice       *)
(* devolving; a member appointing a slate its own voters rejected; the      *)
(* national winner not announced in an ungoverned year (2000, 2016); a      *)
(* State that holds no popular election, left out of the total (Colorado,   *)
(* 1876; needs Popular # States); a State holding one that states no count  *)
(* by the day; two officials designating different winners; a count         *)
(* revised after the day and not taken; a withdrawal deferred; a national   *)
(* tie; Congress rejecting a member's votes and the national winner not     *)
(* announced.                                                               *)
(*                                                                          *)
(* ABSTRACTED: the States (a State is the set of its inhabitants the model  *)
(* follows: its Seats, one per electoral vote, and its voters); the voters  *)
(* (a State's count is any count); a State's electors (they vote as one     *)
(* block of the State's weight; Elections.tla has them one by one); a       *)
(* member's own duty to state its count six days before (III(d)): it is     *)
(* performed, and the day does not pass until it is; a State that appoints  *)
(* no electors (every State appoints before the electors vote); slates of   *)
(* electors short or over (III(g)); the 24-hour notice (III(d)) and the     *)
(* notices between governors (IV(c)); release to the public (III(h));       *)
(* reapportionment (a State's weight is constant); enactment in             *)
(* "substantially the same form" (IV(a)); termination and severability      *)
(* (IV(d)-(e)); enactment or withdrawal between election day and the next   *)
(* term (Enact and Withdraw are steps of the months before election day; a  *)
(* withdrawal in August is deferred as one in November would be); the       *)
(* grounds of rejection beyond the two that differ in effect (3 U.S.C.      *)
(* 15(e)(2), as in Elections.tla), and the rejection of more than one       *)
(* State's votes; everything after the announcement that Elections.tla      *)
(* models (the House and Senate choosing, noon, succession): with no        *)
(* majority the module records only that no slate was announced, and        *)
(* Qualify is the one step to the next term.                                *)
(* Readings fixed, each stated where it is used:                            *)
(*  1. III(e)'s "day established by federal law for making a state's final  *)
(*     determination conclusive" was the safe harbor of 3 U.S.C. 5 as it    *)
(*     stood until 2022. The section no longer has such a day; it is read   *)
(*     as the day of 3 U.S.C. 5(a)(1), six days before the electors meet.   *)
(*  2. Where a State holding a popular election states no count by the day, *)
(*     each official determines that State's count for itself (III(a)), and *)
(*     officials may differ.                                                *)
(*  3. Art. I s.10 cl.3 (consent of Congress to a compact) is not modelled; *)
(*     the module is the compact operating as its text says, and is no      *)
(*     claim that it may. U.S. Steel v. Multistate Tax Commission (1978).   *)
(*  4. Whether a legislature may bind itself not to withdraw (IV(b))        *)
(*     against Art. II s.1 cl.2 is likewise not modelled.                   *)
(*  5. A tie within a State, for its own voters' slate, is broken by State  *)
(*     law: any tied slate.                                                 *)
(*  6. "The national winner" in NationalWinnerElected is the slate the      *)
(*     members' officials designate, not the slate the voters chose: where  *)
(*     a State was silent or a count was revised the two can differ.        *)
(*                                                                          *)
(* CONSTANTS are unconstrained beyond the named ASSUMEs.                    *)
(****************************************************************************)
EXTENDS Naturals, FiniteSets

CONSTANTS
  Mut,       \* "none", or the one check removed
  States,    \* each State is the set of its inhabitants the model follows
  Seats,     \* the inhabitants who stand for an electoral vote; the rest vote
  Popular,   \* the States that hold a statewide popular election
  Slates,    \* presidential slates (V(6))
  NoSlate    \* no slate: a vote not counted, a State not yet appointing

Muts == {"none", "M_WINNER_TAKE_ALL", "M_NO_JULY20", "M_ALWAYS_ON",
         "M_STATES_NOT_VOTES", "M_NO_BLACKOUT", "M_MEMBERS_ONLY",
         "M_LATE_STATEMENT", "M_NO_TIE_RULE", "M_FAITHLESS"}

People    == UNION States
AllVoters == People \ Seats
Voters(s) == s \ Seats

ASSUME MutOK      == Mut \in Muts
ASSUME StatesWF   == /\ IsFiniteSet(States) /\ \A s \in States : IsFiniteSet(s)
                     /\ \A s, t \in States : s # t => s \cap t = {}
ASSUME PopularWF  == Popular \subseteq States
ASSUME SlatesWF   == IsFiniteSet(Slates) /\ Slates # {} /\ NoSlate \notin Slates

\* The electoral votes of a set of States, and the two majorities.
EV(M)        == Cardinality((UNION M) \cap Seats)
Majority(M)  == 2 * EV(M) > EV(States)                     \* III(i), IV(a)
Threshold(M) == IF Mut = "M_STATES_NOT_VOTES"
                THEN 2 * Cardinality(M) > Cardinality(States)
                ELSE Majority(M)

\* A count: the slate each voter's vote is counted for, or NoSlate.
Marks  == Slates \cup {NoSlate}
Counts == [AllVoters -> Marks]
Blank  == [v \in AllVoters |-> NoSlate]

Total(c, V, x) == Cardinality({v \in V : c[v] = x})
Leaders(c, V)  == {x \in Slates : \A y \in Slates : Total(c, V, y) <= Total(c, V, x)}
National(c)    == Leaders(c, AllVoters)                    \* III(a)-(b)
Sole(L)        == \E x \in Slates : L = {x}

Stages  == {"spring", "summer", "canvass", "determine", "voted", "announced"}
Grounds == {"no", "uncertified", "irregular"}              \* 3 U.S.C. 15(e)(2)
\* An appointment: the slate, and what decided it - the slates the State's
\* own voters chose, whether it was a member, whether Article III was applied
\* and, if so, the slates its official found with the largest national total.
Appts   == [slate : Marks, own : SUBSET Slates, leaders : SUBSET Slates,
            asMember : BOOLEAN, applied : BOOLEAN]
NoAppt  == [slate |-> NoSlate, own |-> {}, leaders |-> {}, asMember |-> FALSE,
            applied |-> FALSE]

VARIABLES
  stage,          \* where the year stands
  member,         \* the States in which the compact is in effect
  leaving,        \* members whose withdrawal waits for the next term (IV(b))
  governs,        \* fixed on 20 July: Article III governs this year (III(i))
  tally,          \* the votes as each State now counts them
  stated,         \* the States that stated a count by the day
  stmt,           \* the counts so stated
  determined,     \* the members whose official has determined the totals
  seen,           \* the counts each such official took
  appt,           \* each State's appointment, with what decided it
  cast,           \* the slate each State's electors voted for
  rejected,       \* whether, and how, Congress rejected a State's votes
  elect,          \* the slate announced, if the electors made a choice
  shortGoverns,   \* a year was fixed as governed without the majority
  brokeBlackout,  \* a withdrawal after 20 July took effect at once
  tookLate,       \* an official took a count other than the one stated
  winnerLost      \* the designated winner was not announced (see the property)

yearVars == <<tally, stated, stmt, determined, seen, appt, cast, rejected, elect>>
flagVars == <<shortGoverns, brokeBlackout, tookLate, winnerLost>>
vars     == <<stage, member, leaving, governs, yearVars, flagVars>>

TypeOK ==
  /\ stage \in Stages
  /\ member \subseteq Popular /\ leaving \subseteq member
  /\ governs \in BOOLEAN
  /\ tally \in Counts /\ stmt \in Counts
  /\ stated \subseteq Popular
  /\ determined \subseteq States
  /\ seen \in [States -> Counts]
  /\ appt \in [States -> Appts]
  /\ cast \in [States -> Marks]
  /\ rejected \in [States -> Grounds]
  /\ elect \in Marks
  /\ shortGoverns \in BOOLEAN /\ brokeBlackout \in BOOLEAN
  /\ tookLate \in BOOLEAN /\ winnerLost \in BOOLEAN

NewYear ==
  /\ tally = Blank /\ stmt = Blank /\ stated = {}
  /\ determined = {} /\ seen = [s \in States |-> Blank]
  /\ appt = [s \in States |-> NoAppt]
  /\ cast = [s \in States |-> NoSlate]
  /\ rejected = [s \in States |-> "no"]
  /\ elect = NoSlate

Init ==
  /\ stage = "spring" /\ member = {} /\ leaving = {} /\ governs = FALSE
  /\ NewYear
  /\ shortGoverns = FALSE /\ brokeBlackout = FALSE
  /\ tookLate = FALSE /\ winnerLost = FALSE

----------------------------------------------------------------------------
\* The checks the mutations remove.

\* IV(b): a withdrawal takes effect at once only before 20 July.
EffectiveNow == IF Mut = "M_NO_BLACKOUT" THEN TRUE ELSE stage = "spring"

\* III(i): whether Article III governs is what 20 July fixed.
InForce == IF Mut = "M_NO_JULY20" THEN Threshold(member)
           ELSE IF Mut = "M_ALWAYS_ON" THEN TRUE
           ELSE governs

\* III(a): the States an official's total reaches.
Reaches(s) == IF Mut = "M_MEMBERS_ONLY" THEN s \in Popular \cap member
              ELSE s \in Popular

\* III(e): a State's statement is conclusive. Reading 2: a State that made
\* none is counted as the official determines.
Takes(c, s, v) ==
  IF ~Reaches(s) THEN c[v] = NoSlate
  ELSE IF s \in stated
       THEN c[v] = stmt[v] \/ (Mut = "M_LATE_STATEMENT" /\ c[v] = tally[v])
       ELSE c[v] \in Slates

\* The slate a State's own voters chose (reading 5: any, if they tied).
Own(s) == Leaders(IF s \in stated THEN stmt ELSE tally, Voters(s))

\* III(c), III(f): the slates a State may appoint.
MayAppoint(s) ==
  LET L == National(seen[s]) IN
  IF s \notin Popular THEN Slates              \* its legislature chooses
  ELSE IF ~(s \in member /\ InForce) THEN Own(s)
  ELSE IF Sole(L) THEN (IF Mut = "M_WINNER_TAKE_ALL" THEN Own(s) ELSE L)
  ELSE (IF Mut = "M_NO_TIE_RULE" THEN L ELSE Own(s))

\* The pledge (Chiafalo).
MayCast == IF Mut = "M_FAITHLESS" THEN [States -> Slates]
           ELSE {[s \in States |-> appt[s].slate]}

\* Amend. XII: a majority of the whole number of electors appointed.
Counted(x) == {s \in States : rejected[s] = "no" /\ cast[s] = x}
Whole      == {s \in States : rejected[s] # "uncertified"}
Carries(x) == 2 * EV(Counted(x)) > EV(Whole)
Result     == IF \E x \in Slates : Carries(x)
              THEN CHOOSE x \in Slates : Carries(x) ELSE NoSlate

----------------------------------------------------------------------------
\* Actions

\* Art. I, Art. II: a State enacts; a member holds a popular election.
Enact(s) ==
  /\ stage \in {"spring", "summer"} /\ s \in Popular \ member
  /\ member' = member \cup {s}
  /\ UNCHANGED <<stage, leaving, governs, yearVars, flagVars>>

\* IV(b)
Withdraw(s) ==
  /\ stage \in {"spring", "summer"} /\ s \in member \ leaving
  /\ member' = IF EffectiveNow THEN member \ {s} ELSE member
  /\ leaving' = IF EffectiveNow THEN leaving ELSE leaving \cup {s}
  /\ brokeBlackout' = (brokeBlackout \/ (EffectiveNow /\ stage # "spring"))
  /\ UNCHANGED <<stage, governs, yearVars, shortGoverns, tookLate, winnerLost>>

\* III(i)
July20 ==
  /\ stage = "spring" /\ stage' = "summer"
  /\ governs' = Threshold(member)
  /\ shortGoverns' = (shortGoverns \/ (Threshold(member) /\ ~Majority(member)))
  /\ UNCHANGED <<member, leaving, yearVars, brokeBlackout, tookLate, winnerLost>>

\* The voters vote where there is a statewide popular election.
ElectionDay ==
  /\ stage = "summer" /\ stage' = "canvass"
  /\ \E c \in Counts :
       /\ \A s \in States : \A v \in Voters(s) :
            IF s \in Popular THEN c[v] \in Slates ELSE c[v] = NoSlate
       /\ tally' = c
  /\ UNCHANGED <<member, leaving, governs, stated, stmt, determined, seen,
                 appt, cast, rejected, elect, flagVars>>

\* III(d), 3 U.S.C. 5(a)(1): a State states its count.
StateCount(s) ==
  /\ stage = "canvass" /\ s \in Popular \ stated
  /\ stated' = stated \cup {s}
  /\ stmt' = [v \in AllVoters |-> IF v \in Voters(s) THEN tally[v] ELSE stmt[v]]
  /\ UNCHANGED <<stage, member, leaving, governs, tally, determined, seen,
                 appt, cast, rejected, elect, flagVars>>

\* The day passes (reading 1); every member has stated (III(d)).
TheDay ==
  /\ stage = "canvass" /\ member \subseteq stated
  /\ stage' = "determine"
  /\ UNCHANGED <<member, leaving, governs, yearVars, flagVars>>

\* A stated count is revised after the day: once a year, before any
\* official has determined.
Recount(s, v, x) ==
  /\ stage = "determine" /\ determined = {}
  /\ \A t \in stated : \A w \in Voters(t) : tally[w] = stmt[w]
  /\ s \in stated /\ v \in Voters(s) /\ x \in Slates /\ x # tally[v]
  /\ tally' = [tally EXCEPT ![v] = x]
  /\ UNCHANGED <<stage, member, leaving, governs, stated, stmt, determined,
                 seen, appt, cast, rejected, elect, flagVars>>

\* III(a), (b), (e): a member's chief election official determines.
Determine(m) ==
  /\ stage = "determine" /\ m \in member \ determined /\ InForce
  /\ \E c \in Counts :
       /\ \A s \in States : \A v \in Voters(s) : Takes(c, s, v)
       /\ seen' = [seen EXCEPT ![m] = c]
       /\ tookLate' = (tookLate \/ \E s \in stated : \E v \in Voters(s) :
                                     c[v] # NoSlate /\ c[v] # stmt[v])
  /\ determined' = determined \cup {m}
  /\ UNCHANGED <<stage, member, leaving, governs, tally, stated, stmt, appt,
                 cast, rejected, elect, shortGoverns, brokeBlackout, winnerLost>>

\* III(c), (f); Art. II s.1 cl.2.
Appoint(s) ==
  /\ stage = "determine" /\ appt[s] = NoAppt
  /\ (s \in member /\ InForce) => s \in determined
  /\ \E x \in MayAppoint(s) :
       appt' = [appt EXCEPT ![s] =
                  [slate |-> x, own |-> Own(s),
                   leaders |-> IF s \in member /\ InForce
                               THEN National(seen[s]) ELSE {},
                   asMember |-> s \in member,
                   applied |-> s \in member /\ InForce]]
  /\ UNCHANGED <<stage, member, leaving, governs, tally, stated, stmt,
                 determined, seen, cast, rejected, elect, flagVars>>

\* Art. II s.1 cl.4, Amend. XII: the electors vote, every State having appointed.
Vote ==
  /\ stage = "determine" /\ \A s \in States : appt[s] # NoAppt
  /\ stage' = "voted"
  /\ cast' \in MayCast
  /\ UNCHANGED <<member, leaving, governs, tally, stated, stmt, determined,
                 seen, appt, rejected, elect, flagVars>>

\* 3 U.S.C. 15: both Houses reject a State's votes (one State's, at most).
Reject(s, g) ==
  /\ stage = "voted" /\ g \in Grounds \ {"no"}
  /\ \A t \in States : rejected[t] = "no"
  /\ rejected' = [rejected EXCEPT ![s] = g]
  /\ UNCHANGED <<stage, member, leaving, governs, tally, stated, stmt,
                 determined, seen, appt, cast, elect, flagVars>>

\* Amend. XII
Announce ==
  /\ stage = "voted" /\ stage' = "announced"
  /\ elect' = Result
  /\ winnerLost' =
       (winnerLost \/
        (/\ governs
         /\ \A m \in member : rejected[m] = "no"
         /\ \E x \in Slates :
              /\ \A m \in member : m \in determined /\ National(seen[m]) = {x}
              /\ Result # x))
  /\ UNCHANGED <<member, leaving, governs, tally, stated, stmt, determined,
                 seen, appt, cast, rejected, shortGoverns, brokeBlackout,
                 tookLate>>

\* A President or Vice President qualifies for the next term (IV(b)).
Qualify ==
  /\ stage = "announced" /\ stage' = "spring"
  /\ member' = member \ leaving /\ leaving' = {}
  /\ governs' = FALSE
  /\ tally' = Blank /\ stmt' = Blank /\ stated' = {}
  /\ determined' = {} /\ seen' = [s \in States |-> Blank]
  /\ appt' = [s \in States |-> NoAppt]
  /\ cast' = [s \in States |-> NoSlate]
  /\ rejected' = [s \in States |-> "no"]
  /\ elect' = NoSlate
  /\ UNCHANGED flagVars

Next ==
  \/ \E s \in States : Enact(s) \/ Withdraw(s) \/ StateCount(s) \/ Determine(s)
                       \/ Appoint(s)
  \/ \E s \in States : \E v \in Voters(s) : \E x \in Slates : Recount(s, v, x)
  \/ \E s \in States : \E g \in Grounds : Reject(s, g)
  \/ July20 \/ ElectionDay \/ TheDay \/ Vote \/ Announce \/ Qualify

Spec == Init /\ [][Next]_vars

----------------------------------------------------------------------------
\* Properties

Appointed == {s \in States : appt[s] # NoAppt}

GovernsOnlyAtMajority == ~shortGoverns
WithdrawalDeferred    == ~brokeBlackout
ConclusiveStatements  == ~tookLate
NationalWinnerElected == ~winnerLost

DormantChangesNothing ==
  \A s \in Appointed \cap Popular : ~governs => appt[s].slate \in appt[s].own

TotalIsOfEveryPopularElection ==
  \A m \in determined : \A s \in States : \A v \in Voters(s) :
    (seen[m][v] # NoSlate) <=> (s \in Popular)

MembersAppointNationalWinner ==
  \A s \in Appointed : (governs /\ appt[s].asMember) =>
    /\ appt[s].applied
    /\ Sole(appt[s].leaders) => appt[s].slate \in appt[s].leaders

TieGoesToStateWinner ==
  \A s \in Appointed :
    (governs /\ appt[s].asMember /\ appt[s].applied /\ ~Sole(appt[s].leaders))
      => appt[s].slate \in appt[s].own

OneNationalWinner ==
  Popular \subseteq stated =>
    \A m, n \in determined : National(seen[m]) = National(seen[n])

Safety ==
  /\ GovernsOnlyAtMajority /\ WithdrawalDeferred /\ DormantChangesNothing
  /\ TotalIsOfEveryPopularElection /\ ConclusiveStatements
  /\ MembersAppointNationalWinner /\ TieGoesToStateWinner
  /\ OneNationalWinner /\ NationalWinnerElected

----------------------------------------------------------------------------
\* Reachability witnesses: each must be VIOLATED under Mut = "none".

Announced == stage = "announced"
\* The members' officials all designate x.
Designated(x) == \A m \in member : m \in determined /\ National(seen[m]) = {x}

NeverGoverned   == ~governs
NeverUngoverned == ~(stage = "summer" /\ ~governs)
NeverAnnounced  == ~(Announced /\ elect # NoSlate)
NeverDevolved   == ~(Announced /\ elect = NoSlate)
NeverAgainstOwnVoters ==
  \A s \in Appointed \cap Popular : appt[s].slate \in appt[s].own
NeverPopularWinnerLoses ==
  ~(Announced /\ ~governs /\ Popular = stated
    /\ \E x \in Slates : National(stmt) = {x} /\ elect # NoSlate /\ elect # x)
NeverLeftOutOfTotal ==
  \A m \in determined : \A v \in AllVoters : seen[m][v] # NoSlate
NeverSilent == ~(stage = "determine" /\ stated # Popular)
NeverOfficialsDiffer ==
  \A m, n \in determined : National(seen[m]) = National(seen[n])
NeverRevisedNotTaken ==
  ~(determined # {} /\ \E v \in AllVoters : tally[v] # stmt[v] /\ stmt[v] # NoSlate)
NeverDeferred == leaving = {}
NeverNationalTie == \A m \in determined : Sole(National(seen[m]))
NeverRejectedAndLost ==
  ~(Announced /\ governs /\ (\E m \in member : rejected[m] # "no")
    /\ \E x \in Slates : Designated(x) /\ elect # x)
=============================================================================
