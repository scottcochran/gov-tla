---------------------------- MODULE NPVIC_proof ----------------------------
(****************************************************************************)
(* TLAPS proofs of the safety properties of NPVIC.tla. The base module is   *)
(* extended, never edited; the proof results file names it by digest.       *)
(*                                                                          *)
(* THEOREMS, each Spec => []P under exactly the mutations that break P in   *)
(* the TLC results file (results/NPVIC-results-*.txt):                      *)
(*   GovernsOnlyAtMajorityAlways   [Mut # M_STATES_NOT_VOTES]               *)
(*   WithdrawalDeferredAlways      [Mut # M_NO_BLACKOUT]                    *)
(*   DormantChangesNothingAlways   [Mut # M_NO_JULY20, Mut # M_ALWAYS_ON]   *)
(*   TotalIsOfEveryPopularElectionAlways  [Mut # M_MEMBERS_ONLY]            *)
(*   ConclusiveStatementsAlways    [Mut # M_LATE_STATEMENT]                 *)
(*   MembersAppointNationalWinnerAlways   [Mut # M_WINNER_TAKE_ALL]         *)
(*   TieGoesToStateWinnerAlways    [Mut # M_NO_TIE_RULE]                    *)
(*   OneNationalWinnerAlways       [Mut # M_LATE_STATEMENT]                 *)
(*   NationalWinnerElectedAlways   [Mut # M_WINNER_TAKE_ALL,                *)
(*                                  Mut # M_STATES_NOT_VOTES,               *)
(*                                  Mut # M_NO_BLACKOUT, Mut # M_FAITHLESS] *)
(*   TypeOKAlways                  [none: every mutation]                   *)
(*   SafeAlways                    [Mut = "none"]: Spec => []Safety         *)
(* and one lemma per mutation (Mut...Admits) saying what it lets through.   *)
(*                                                                          *)
(* ASSUMPTIONS: the base module's named ASSUMEs StatesWF (finitely many     *)
(* States, each finite, no two sharing an inhabitant), PopularWF and        *)
(* SlatesWF. MutOK is not used. So the theorems hold for any number of      *)
(* States, of any weights and electorates, and any number of slates.        *)
(*                                                                          *)
(* INDUCTIVE STRENGTHENING, in prose:                                       *)
(*  - TypeOK, and two facts about the year, under every mutation. Fresh:    *)
(*    before the day passes no official has determined and no State has     *)
(*    appointed, and in spring no year is governed. Filled: once the voters *)
(*    have voted every State holding a popular election has a count, and a  *)
(*    stated count is a count.                                              *)
(*  - GovernsOnlyAtMajority, WithdrawalDeferred and ConclusiveStatements    *)
(*    are flags set by one action each (July20, Withdraw, Determine), each  *)
(*    inductive alone: the flag's condition is the negation of the guard    *)
(*    its mutation removes.                                                 *)
(*  - Held: a governed year's members hold a majority of the electoral      *)
(*    votes. It is fixed on 20 July and kept because a member cannot leave  *)
(*    before the next term (Mut # M_NO_BLACKOUT) and enactment only adds    *)
(*    votes (EVMono). From it, under every mutation: a governed year is one *)
(*    in which Article III is in force (GovernedInForce).                   *)
(*  - The three properties over the appointments are inductive with those:  *)
(*    Appoint writes a State's record once, from MayAppoint, and 20 July    *)
(*    and Qualify move governs only while there are no records (Fresh).     *)
(*  - TotalIsOfEveryPopularElection: with Filled, what Takes admits.        *)
(*  - OneNationalWinner is not inductive. Uniform is: where every State     *)
(*    holding a popular election has stated, each determination is the      *)
(*    statements themselves, so any two are one function.                   *)
(*  - NationalWinnerElected, the flag of Announce. Carried to the count     *)
(*    (invariant: a record's leaders are its official's; a record's         *)
(*    asMember is membership now; the electors voted as appointed), every   *)
(*    member's votes are counted for the designated slate. The members      *)
(*    hold a majority of all the electoral votes (Held), the whole number   *)
(*    appointed is no more, and two slates' votes are of different States   *)
(*    (EVDisjoint), so that slate and no other carries (Winner).            *)
(*                                                                          *)
(* NOT PROVED: reachability (the Never... witnesses) and the mutations'     *)
(* counterexamples: existential, so TLC's.                                  *)
(*                                                                          *)
(* CHECK: scripts/proof_results.py NPVIC; flip a hypothesis with            *)
(* scripts/flip_test.py NPVIC M_X.                                          *)
(****************************************************************************)
EXTENDS NPVIC, FiniteSetTheorems, TLAPS

-----------------------------------------------------------------------------
(* Facts about the constants and the definitions                            *)

LEMMA LeadersSub == \A c, V : Leaders(c, V) \subseteq Slates
BY DEF Leaders

LEMMA MayAppointSub == \A s : MayAppoint(s) \subseteq Slates /\ Own(s) \subseteq Slates
BY LeadersSub DEF MayAppoint, Own, National

LEMMA BlankType == Blank \in Counts
BY DEF Blank, Counts, Marks

LEMMA NoApptType == NoAppt \in Appts
BY DEF NoAppt, Appts, Marks

LEMMA VotersIn == \A s \in States : Voters(s) \subseteq AllVoters
BY DEF Voters, AllVoters, People

LEMMA VoterSomewhere == \A v \in AllVoters : \E s \in States : v \in Voters(s)
BY DEF Voters, AllVoters, People

LEMMA ResultType == Result \in Marks
BY DEF Result, Marks

\* The electoral votes of a set of States: a number, and no fewer for more
\* States.
LEMMA EVMono ==
  ASSUME NEW M \in SUBSET States, NEW K \in SUBSET M
  PROVE  /\ EV(M) \in Nat /\ EV(K) \in Nat
         /\ EV(K) <= EV(M)
<1>1. IsFiniteSet(M)
  BY StatesWF, FS_Subset
<1>2. IsFiniteSet(UNION M)
  BY <1>1, StatesWF, FS_UNION
<1>3. IsFiniteSet((UNION M) \cap Seats)
  BY <1>2, FS_Intersection
<1>4. (UNION K) \cap Seats \in SUBSET ((UNION M) \cap Seats)
  OBVIOUS
<1>5. /\ IsFiniteSet((UNION K) \cap Seats)
      /\ Cardinality((UNION K) \cap Seats) <= Cardinality((UNION M) \cap Seats)
  BY <1>3, <1>4, FS_Subset
<1> QED
  BY <1>3, <1>5, FS_CardinalityType DEF EV

\* No two States share an inhabitant, so the votes of two disjoint sets of
\* States are no more together than the votes of any set holding both.
LEMMA EVDisjoint ==
  ASSUME NEW M \in SUBSET States, NEW K \in SUBSET M, NEW J \in SUBSET M,
         K \cap J = {}
  PROVE  EV(K) + EV(J) <= EV(M)
<1> DEFINE A == (UNION K) \cap Seats
           B == (UNION J) \cap Seats
           C == (UNION M) \cap Seats
<1>1. IsFiniteSet(C)
  <2>1. IsFiniteSet(M)
    BY StatesWF, FS_Subset
  <2>2. IsFiniteSet(UNION M)
    BY <2>1, StatesWF, FS_UNION
  <2> QED
    BY <2>2, FS_Intersection
<1>2. A \in SUBSET C /\ B \in SUBSET C /\ A \cup B \in SUBSET C
  OBVIOUS
<1>3. A \cap B = {}
  <2> SUFFICES ASSUME NEW p \in A \cap B PROVE FALSE
    OBVIOUS
  <2>1. PICK s \in K : p \in s
    OBVIOUS
  <2>2. PICK t \in J : p \in t
    OBVIOUS
  <2>3. s # t /\ s \in States /\ t \in States
    BY <2>1, <2>2
  <2> QED
    BY <2>1, <2>2, <2>3, StatesWF
<1>4. IsFiniteSet(A) /\ IsFiniteSet(B)
  BY <1>1, <1>2, FS_Subset
<1>5. Cardinality(A \cup B) = Cardinality(A) + Cardinality(B) - Cardinality(A \cap B)
  BY <1>4, FS_Union
<1>6. Cardinality(A \cup B) <= Cardinality(C)
  BY <1>1, <1>2, FS_Subset
<1>7. /\ Cardinality(A) \in Nat /\ Cardinality(B) \in Nat /\ Cardinality(C) \in Nat
      /\ Cardinality(A \cup B) \in Nat /\ Cardinality(A \cap B) = 0
  BY <1>1, <1>2, <1>3, <1>4, FS_Subset, FS_CardinalityType, FS_EmptySet
<1> HIDE DEF A, B, C
<1>8. Cardinality(A) + Cardinality(B) <= Cardinality(C)
  BY <1>5, <1>6, <1>7
<1> QED
  BY <1>8 DEF EV, A, B, C

-----------------------------------------------------------------------------
(* The steps of Next                                                        *)

LEMMA NextCases ==
  ASSUME [Next]_vars
  PROVE  \/ UNCHANGED vars
         \/ \E s \in States : Enact(s)
         \/ \E s \in States : Withdraw(s)
         \/ \E s \in States : StateCount(s)
         \/ \E s \in States : Determine(s)
         \/ \E s \in States : Appoint(s)
         \/ \E s \in States : \E v \in Voters(s) : \E x \in Slates : Recount(s, v, x)
         \/ \E s \in States : \E g \in Grounds : Reject(s, g)
         \/ July20 \/ ElectionDay \/ TheDay \/ Vote \/ Announce \/ Qualify
BY DEF Next

-----------------------------------------------------------------------------
(* The type invariant, under every mutation                                 *)

LEMMA InitTypeOK == Init => TypeOK
BY BlankType, NoApptType DEF Init, NewYear, TypeOK, Stages, Marks, Grounds

LEMMA NextTypeOK == TypeOK /\ [Next]_vars => TypeOK'
<1> SUFFICES ASSUME TypeOK, [Next]_vars PROVE TypeOK'
  OBVIOUS
<1> USE DEF yearVars, flagVars
<1>1. CASE UNCHANGED vars
  BY <1>1 DEF vars, TypeOK
<1>2. ASSUME NEW s \in States, Enact(s) PROVE TypeOK'
  BY <1>2 DEF Enact, TypeOK
<1>3. ASSUME NEW s \in States, Withdraw(s) PROVE TypeOK'
  BY <1>3 DEF Withdraw, TypeOK
<1>4. ASSUME NEW s \in States, StateCount(s) PROVE TypeOK'
  BY <1>4 DEF StateCount, TypeOK, Counts
<1>5. ASSUME NEW s \in States, Determine(s) PROVE TypeOK'
  BY <1>5 DEF Determine, TypeOK
<1>6. ASSUME NEW s \in States, Appoint(s) PROVE TypeOK'
  <2>1. PICK x \in MayAppoint(s) :
          appt' = [appt EXCEPT ![s] =
                     [slate |-> x, own |-> Own(s),
                      leaders |-> IF s \in member /\ InForce
                                  THEN National(seen[s]) ELSE {},
                      asMember |-> s \in member,
                      applied |-> s \in member /\ InForce]]
    BY <1>6 DEF Appoint
  <2>2. /\ x \in Marks /\ Own(s) \in SUBSET Slates
        /\ National(seen[s]) \in SUBSET Slates
    BY MayAppointSub, LeadersSub DEF Marks, National
  <2>3. appt' \in [States -> Appts]
    BY <2>1, <2>2 DEF TypeOK, Appts
  <2> QED
    BY <1>6, <2>3 DEF Appoint, TypeOK
<1>7. ASSUME NEW s \in States, NEW v \in Voters(s), NEW x \in Slates, Recount(s, v, x)
      PROVE  TypeOK'
  BY <1>7 DEF Recount, TypeOK, Counts, Marks
<1>8. ASSUME NEW s \in States, NEW g \in Grounds, Reject(s, g) PROVE TypeOK'
  BY <1>8 DEF Reject, TypeOK
<1>9. CASE July20
  <2>1. Threshold(member) \in BOOLEAN
    BY DEF Threshold, Majority
  <2> QED
    BY <1>9, <2>1 DEF July20, TypeOK, Stages
<1>10. CASE ElectionDay
  BY <1>10 DEF ElectionDay, TypeOK, Stages
<1>11. CASE TheDay
  BY <1>11 DEF TheDay, TypeOK, Stages
<1>12. CASE Vote
  <2>1. cast' \in [States -> Marks]
    BY <1>12 DEF Vote, MayCast, TypeOK, Appts, Marks
  <2> QED
    BY <1>12, <2>1 DEF Vote, TypeOK, Stages
<1>13. CASE Announce
  BY <1>13, ResultType DEF Announce, TypeOK, Stages
<1>14. CASE Qualify
  BY <1>14, BlankType, NoApptType DEF Qualify, TypeOK, Stages, Marks, Grounds
<1> QED
  BY <1>1, <1>2, <1>3, <1>4, <1>5, <1>6, <1>7, <1>8, <1>9, <1>10, <1>11, <1>12,
     <1>13, <1>14, NextCases

THEOREM TypeOKAlways == Spec => []TypeOK
BY InitTypeOK, NextTypeOK, PTL DEF Spec

-----------------------------------------------------------------------------
(* Two facts about the year, under every mutation                           *)

\* Before the day passes no official has determined and no State has
\* appointed; in spring no year is governed.
Fresh ==
  /\ stage \in {"spring", "summer", "canvass"} =>
       (determined = {} /\ \A s \in States : appt[s] = NoAppt)
  /\ stage = "spring" => ~governs

\* Once the voters have voted, every State holding a popular election has a
\* count; a stated count is a count.
Filled ==
  /\ stage \notin {"spring", "summer"} =>
       \A s \in Popular : \A v \in Voters(s) : tally[v] \in Slates
  /\ \A s \in stated : \A v \in Voters(s) : stmt[v] \in Slates

LEMMA InitFresh == Init => Fresh /\ Filled
BY DEF Init, NewYear, Fresh, Filled

LEMMA NextFresh == TypeOK /\ Fresh /\ [Next]_vars => Fresh'
<1> SUFFICES ASSUME TypeOK, Fresh, [Next]_vars PROVE Fresh'
  OBVIOUS
<1> USE DEF Fresh, yearVars, flagVars
<1>1. CASE UNCHANGED vars
  BY <1>1 DEF vars
<1>2. ASSUME NEW s \in States, Enact(s) PROVE Fresh'
  BY <1>2 DEF Enact
<1>3. ASSUME NEW s \in States, Withdraw(s) PROVE Fresh'
  BY <1>3 DEF Withdraw
<1>4. ASSUME NEW s \in States, StateCount(s) PROVE Fresh'
  BY <1>4 DEF StateCount
<1>5. ASSUME NEW s \in States, Determine(s) PROVE Fresh'
  BY <1>5 DEF Determine
<1>6. ASSUME NEW s \in States, Appoint(s) PROVE Fresh'
  BY <1>6 DEF Appoint
<1>7. ASSUME NEW s \in States, NEW v \in Voters(s), NEW x \in Slates, Recount(s, v, x)
      PROVE  Fresh'
  BY <1>7 DEF Recount
<1>8. ASSUME NEW s \in States, NEW g \in Grounds, Reject(s, g) PROVE Fresh'
  BY <1>8 DEF Reject
<1>9. CASE July20
  BY <1>9 DEF July20
<1>10. CASE ElectionDay
  BY <1>10 DEF ElectionDay
<1>11. CASE TheDay
  BY <1>11 DEF TheDay
<1>12. CASE Vote
  BY <1>12 DEF Vote
<1>13. CASE Announce
  BY <1>13 DEF Announce
<1>14. CASE Qualify
  BY <1>14 DEF Qualify
<1> QED
  BY <1>1, <1>2, <1>3, <1>4, <1>5, <1>6, <1>7, <1>8, <1>9, <1>10, <1>11, <1>12,
     <1>13, <1>14, NextCases

LEMMA NextFilled == TypeOK /\ Filled /\ [Next]_vars => Filled'
<1> SUFFICES ASSUME TypeOK, Filled, [Next]_vars PROVE Filled'
  OBVIOUS
<1> USE DEF Filled, yearVars, flagVars
<1>1. CASE UNCHANGED vars
  BY <1>1 DEF vars
<1>2. ASSUME NEW s \in States, Enact(s) PROVE Filled'
  BY <1>2 DEF Enact
<1>3. ASSUME NEW s \in States, Withdraw(s) PROVE Filled'
  BY <1>3 DEF Withdraw
<1>4. ASSUME NEW s \in States, StateCount(s) PROVE Filled'
  <2>1. \A t \in stated' : \A v \in Voters(t) : stmt'[v] \in Slates
    <3> SUFFICES ASSUME NEW t \in stated', NEW v \in Voters(t) PROVE stmt'[v] \in Slates
      OBVIOUS
    <3>1. t \in States /\ v \in AllVoters
      BY <1>4, VotersIn, PopularWF DEF StateCount, TypeOK
    <3>2. stmt'[v] = IF v \in Voters(s) THEN tally[v] ELSE stmt[v]
      BY <1>4, <3>1 DEF StateCount
    <3>3. CASE v \in Voters(s)
      BY <1>4, <3>2, <3>3 DEF StateCount
    <3>4. CASE v \notin Voters(s)
      BY <1>4, <3>2, <3>4 DEF StateCount
    <3> QED
      BY <3>3, <3>4
  <2> QED
    BY <1>4, <2>1 DEF StateCount
<1>5. ASSUME NEW s \in States, Determine(s) PROVE Filled'
  BY <1>5 DEF Determine
<1>6. ASSUME NEW s \in States, Appoint(s) PROVE Filled'
  BY <1>6 DEF Appoint
<1>7. ASSUME NEW s \in States, NEW v \in Voters(s), NEW x \in Slates, Recount(s, v, x)
      PROVE  Filled'
  <2>1. v \in AllVoters
    BY VotersIn
  <2>2. \A w \in AllVoters : tally'[w] = IF w = v THEN x ELSE tally[w]
    BY <1>7, <2>1 DEF Recount, TypeOK, Counts
  <2>3. \A t \in Popular : \A w \in Voters(t) : w \in AllVoters
    BY VotersIn, PopularWF
  <2> QED
    BY <1>7, <2>2, <2>3 DEF Recount
<1>8. ASSUME NEW s \in States, NEW g \in Grounds, Reject(s, g) PROVE Filled'
  BY <1>8 DEF Reject
<1>9. CASE July20
  BY <1>9 DEF July20
<1>10. CASE ElectionDay
  <2>1. \A s \in Popular : \A v \in Voters(s) : tally'[v] \in Slates
    BY <1>10, PopularWF DEF ElectionDay
  <2> QED
    BY <1>10, <2>1 DEF ElectionDay
<1>11. CASE TheDay
  BY <1>11 DEF TheDay
<1>12. CASE Vote
  BY <1>12 DEF Vote
<1>13. CASE Announce
  BY <1>13 DEF Announce
<1>14. CASE Qualify
  BY <1>14 DEF Qualify
<1> QED
  BY <1>1, <1>2, <1>3, <1>4, <1>5, <1>6, <1>7, <1>8, <1>9, <1>10, <1>11, <1>12,
     <1>13, <1>14, NextCases

THEOREM FreshAlways == Spec => [](TypeOK /\ Fresh /\ Filled)
BY InitTypeOK, NextTypeOK, InitFresh, NextFresh, NextFilled, PTL DEF Spec

-----------------------------------------------------------------------------
(* The flags of July20, Withdraw and Determine                              *)

LEMMA NextGovernsOnlyAtMajority ==
  ASSUME Mut # "M_STATES_NOT_VOTES"
  PROVE  GovernsOnlyAtMajority /\ [Next]_vars => GovernsOnlyAtMajority'
<1> SUFFICES ASSUME GovernsOnlyAtMajority, [Next]_vars PROVE GovernsOnlyAtMajority'
  OBVIOUS
<1> USE DEF GovernsOnlyAtMajority, yearVars, flagVars, vars
<1>1. CASE July20
  BY <1>1 DEF July20, Threshold
<1> QED
  BY <1>1, NextCases DEF Enact, Withdraw, StateCount, Determine, Appoint, Recount,
     Reject, ElectionDay, TheDay, Vote, Announce, Qualify

THEOREM GovernsOnlyAtMajorityAlways ==
  ASSUME Mut # "M_STATES_NOT_VOTES"
  PROVE  Spec => []GovernsOnlyAtMajority
<1>1. Init => GovernsOnlyAtMajority
  BY DEF Init, GovernsOnlyAtMajority
<1> QED
  BY <1>1, NextGovernsOnlyAtMajority, PTL DEF Spec

LEMMA NextWithdrawalDeferred ==
  ASSUME Mut # "M_NO_BLACKOUT"
  PROVE  WithdrawalDeferred /\ [Next]_vars => WithdrawalDeferred'
<1> SUFFICES ASSUME WithdrawalDeferred, [Next]_vars PROVE WithdrawalDeferred'
  OBVIOUS
<1> USE DEF WithdrawalDeferred, yearVars, flagVars, vars
<1>1. ASSUME NEW s \in States, Withdraw(s) PROVE WithdrawalDeferred'
  BY <1>1 DEF Withdraw, EffectiveNow
<1> QED
  BY <1>1, NextCases DEF Enact, StateCount, Determine, Appoint, Recount, Reject,
     July20, ElectionDay, TheDay, Vote, Announce, Qualify

THEOREM WithdrawalDeferredAlways ==
  ASSUME Mut # "M_NO_BLACKOUT"
  PROVE  Spec => []WithdrawalDeferred
<1>1. Init => WithdrawalDeferred
  BY DEF Init, WithdrawalDeferred
<1> QED
  BY <1>1, NextWithdrawalDeferred, PTL DEF Spec

LEMMA NextConclusiveStatements ==
  ASSUME Mut # "M_LATE_STATEMENT"
  PROVE  TypeOK /\ ConclusiveStatements /\ [Next]_vars => ConclusiveStatements'
<1> SUFFICES ASSUME TypeOK, ConclusiveStatements, [Next]_vars
             PROVE  ConclusiveStatements'
  OBVIOUS
<1> USE DEF ConclusiveStatements, yearVars, flagVars, vars
<1>1. ASSUME NEW m \in States, Determine(m) PROVE ConclusiveStatements'
  <2>1. PICK c \in Counts :
          /\ \A s \in States : \A v \in Voters(s) : Takes(c, s, v)
          /\ tookLate' = (tookLate \/ \E s \in stated : \E v \in Voters(s) :
                                        c[v] # NoSlate /\ c[v] # stmt[v])
    BY <1>1 DEF Determine
  <2>2. \A s \in stated : \A v \in Voters(s) : c[v] = NoSlate \/ c[v] = stmt[v]
    BY <2>1, PopularWF DEF Takes, TypeOK
  <2> QED
    BY <2>1, <2>2
<1> QED
  BY <1>1, NextCases DEF Enact, Withdraw, StateCount, Appoint, Recount, Reject,
     July20, ElectionDay, TheDay, Vote, Announce, Qualify

THEOREM ConclusiveStatementsAlways ==
  ASSUME Mut # "M_LATE_STATEMENT"
  PROVE  Spec => []ConclusiveStatements
<1>1. Init => ConclusiveStatements
  BY DEF Init, ConclusiveStatements
<1> QED
  BY <1>1, NextConclusiveStatements, TypeOKAlways, PTL DEF Spec

-----------------------------------------------------------------------------
(* A governed year's members hold the majority, and Article III is in force *)

Held == governs => Majority(member)

LEMMA NextHeld ==
  ASSUME Mut # "M_STATES_NOT_VOTES", Mut # "M_NO_BLACKOUT"
  PROVE  TypeOK /\ Fresh /\ Held /\ [Next]_vars => Held'
<1> SUFFICES ASSUME TypeOK, Fresh, Held, [Next]_vars PROVE Held'
  OBVIOUS
<1> USE DEF Held, yearVars, flagVars, vars
<1>1. ASSUME NEW s \in States, Enact(s) PROVE Held'
  <2>1. member \in SUBSET member' /\ member' \in SUBSET States
    BY <1>1, PopularWF DEF Enact, TypeOK
  <2>2. /\ EV(member) \in Nat /\ EV(member') \in Nat /\ EV(States) \in Nat
        /\ EV(member) <= EV(member')
    BY <2>1, EVMono
  <2>3. Majority(member) => Majority(member')
    BY <2>2 DEF Majority
  <2> QED
    BY <1>1, <2>3 DEF Enact
<1>2. ASSUME NEW s \in States, Withdraw(s) PROVE Held'
  BY <1>2 DEF Withdraw, EffectiveNow, Fresh
<1>3. CASE July20
  BY <1>3 DEF July20, Threshold
<1>4. CASE Qualify
  BY <1>4 DEF Qualify
<1> QED
  BY <1>1, <1>2, <1>3, <1>4, NextCases DEF StateCount, Determine, Appoint, Recount,
     Reject, ElectionDay, TheDay, Vote, Announce

THEOREM HeldAlways ==
  ASSUME Mut # "M_STATES_NOT_VOTES", Mut # "M_NO_BLACKOUT"
  PROVE  Spec => []Held
<1>1. Init => Held
  BY DEF Init, Held
<1> QED
  BY <1>1, NextHeld, FreshAlways, PTL DEF Spec

GovernedInForce == governs => InForce

THEOREM GovernedInForceAlways == Spec => []GovernedInForce
<1>1. CASE Mut = "M_NO_JULY20"
  <2>1. Held => GovernedInForce
    BY <1>1 DEF Held, GovernedInForce, InForce, Threshold
  <2>2. Spec => []Held
    BY <1>1, HeldAlways
  <2> QED
    BY <2>1, <2>2, PTL
<1>2. CASE Mut # "M_NO_JULY20"
  <2>1. GovernedInForce
    BY <1>2 DEF GovernedInForce, InForce
  <2> QED
    BY <2>1, PTL
<1> QED
  BY <1>1, <1>2

-----------------------------------------------------------------------------
(* The appointments                                                         *)

\* What Appoint writes for s, and that it writes nothing else.
LEMMA AppointWrites ==
  ASSUME TypeOK, NEW s \in States, Appoint(s)
  PROVE  /\ \E x \in MayAppoint(s) :
              appt'[s] = [slate |-> x, own |-> Own(s),
                          leaders |-> IF s \in member /\ InForce
                                      THEN National(seen[s]) ELSE {},
                          asMember |-> s \in member,
                          applied |-> s \in member /\ InForce]
         /\ \A t \in States : t # s => appt'[t] = appt[t]
         /\ (s \in member /\ InForce) => s \in determined
         /\ appt[s] = NoAppt /\ stage = "determine"
         /\ UNCHANGED <<stage, member, leaving, governs, tally, stated, stmt,
                        determined, seen, cast, rejected, elect, flagVars>>
BY DEF Appoint, TypeOK

\* Where no State has appointed, none has after a step that leaves appt alone.
LEMMA NoneAppointed ==
  ASSUME \A s \in States : appt[s] = NoAppt
  PROVE  Appointed = {}
BY DEF Appointed

LEMMA NextDormant ==
  ASSUME Mut # "M_NO_JULY20", Mut # "M_ALWAYS_ON"
  PROVE  TypeOK /\ Fresh /\ DormantChangesNothing /\ [Next]_vars
           => DormantChangesNothing'
<1> SUFFICES ASSUME TypeOK, Fresh, DormantChangesNothing, [Next]_vars
             PROVE  DormantChangesNothing'
  OBVIOUS
<1> USE DEF DormantChangesNothing, yearVars, flagVars, vars
<1>1. ASSUME NEW s \in States, Appoint(s) PROVE DormantChangesNothing'
  <2>1. PICK x \in MayAppoint(s) :
          appt'[s] = [slate |-> x, own |-> Own(s),
                      leaders |-> IF s \in member /\ InForce
                                  THEN National(seen[s]) ELSE {},
                      asMember |-> s \in member,
                      applied |-> s \in member /\ InForce]
    BY <1>1, AppointWrites
  <2>2. (s \in Popular /\ ~governs) => x \in Own(s)
    BY DEF MayAppoint, InForce
  <2> SUFFICES ASSUME NEW t \in Appointed' \cap Popular, ~governs'
               PROVE  appt'[t].slate \in appt'[t].own
    OBVIOUS
  <2>3. governs' = governs
    BY <1>1, AppointWrites
  <2>4. CASE t = s
    BY <2>1, <2>2, <2>3, <2>4
  <2>5. CASE t # s
    <3>1. appt'[t] = appt[t] /\ t \in States
      BY <1>1, <2>5, AppointWrites DEF Appointed
    <3> QED
      BY <3>1, <2>3 DEF Appointed
  <2> QED
    BY <2>4, <2>5
<1>2. CASE July20
  <2>1. Appointed' = {}
    BY <1>2, NoneAppointed DEF July20, Fresh, Appointed
  <2> QED
    BY <2>1
<1>3. CASE Qualify
  <2>1. Appointed' = {}
    BY <1>3 DEF Qualify, Appointed
  <2> QED
    BY <2>1
<1> QED
  BY <1>1, <1>2, <1>3, NextCases DEF Enact, Withdraw, StateCount, Determine,
     Recount, Reject, ElectionDay, TheDay, Vote, Announce, Appointed

THEOREM DormantChangesNothingAlways ==
  ASSUME Mut # "M_NO_JULY20", Mut # "M_ALWAYS_ON"
  PROVE  Spec => []DormantChangesNothing
<1>1. Init => DormantChangesNothing
  BY DEF Init, NewYear, DormantChangesNothing, Appointed
<1> QED
  BY <1>1, NextDormant, FreshAlways, PTL DEF Spec

LEMMA NextMembersAppoint ==
  ASSUME Mut # "M_WINNER_TAKE_ALL"
  PROVE  TypeOK /\ Fresh /\ GovernedInForce /\ MembersAppointNationalWinner
           /\ [Next]_vars => MembersAppointNationalWinner'
<1> SUFFICES ASSUME TypeOK, Fresh, GovernedInForce, MembersAppointNationalWinner,
                    [Next]_vars
             PROVE  MembersAppointNationalWinner'
  OBVIOUS
<1> USE DEF MembersAppointNationalWinner, yearVars, flagVars, vars
<1>1. ASSUME NEW s \in States, Appoint(s) PROVE MembersAppointNationalWinner'
  <2>1. PICK x \in MayAppoint(s) :
          appt'[s] = [slate |-> x, own |-> Own(s),
                      leaders |-> IF s \in member /\ InForce
                                  THEN National(seen[s]) ELSE {},
                      asMember |-> s \in member,
                      applied |-> s \in member /\ InForce]
    BY <1>1, AppointWrites
  <2>2. (s \in member /\ InForce /\ Sole(National(seen[s]))) => x \in National(seen[s])
    BY DEF MayAppoint, TypeOK
  <2>3. governs' = governs
    BY <1>1, AppointWrites
  <2> SUFFICES ASSUME NEW t \in Appointed', governs', appt'[t].asMember
               PROVE  /\ appt'[t].applied
                      /\ Sole(appt'[t].leaders) => appt'[t].slate \in appt'[t].leaders
    OBVIOUS
  <2>4. CASE t = s
    BY <2>1, <2>2, <2>3, <2>4 DEF GovernedInForce
  <2>5. CASE t # s
    <3>1. appt'[t] = appt[t] /\ t \in States
      BY <1>1, <2>5, AppointWrites DEF Appointed
    <3> QED
      BY <3>1, <2>3 DEF Appointed
  <2> QED
    BY <2>4, <2>5
<1>2. CASE July20
  <2>1. Appointed' = {}
    BY <1>2, NoneAppointed DEF July20, Fresh, Appointed
  <2> QED
    BY <2>1
<1>3. CASE Qualify
  <2>1. Appointed' = {}
    BY <1>3 DEF Qualify, Appointed
  <2> QED
    BY <2>1
<1> QED
  BY <1>1, <1>2, <1>3, NextCases DEF Enact, Withdraw, StateCount, Determine,
     Recount, Reject, ElectionDay, TheDay, Vote, Announce, Appointed

THEOREM MembersAppointNationalWinnerAlways ==
  ASSUME Mut # "M_WINNER_TAKE_ALL"
  PROVE  Spec => []MembersAppointNationalWinner
<1>1. Init => MembersAppointNationalWinner
  BY DEF Init, NewYear, MembersAppointNationalWinner, Appointed
<1> QED
  BY <1>1, NextMembersAppoint, FreshAlways, GovernedInForceAlways, PTL DEF Spec

LEMMA NextTieGoes ==
  ASSUME Mut # "M_NO_TIE_RULE"
  PROVE  TypeOK /\ Fresh /\ TieGoesToStateWinner /\ [Next]_vars
           => TieGoesToStateWinner'
<1> SUFFICES ASSUME TypeOK, Fresh, TieGoesToStateWinner, [Next]_vars
             PROVE  TieGoesToStateWinner'
  OBVIOUS
<1> USE DEF TieGoesToStateWinner, yearVars, flagVars, vars
<1>1. ASSUME NEW s \in States, Appoint(s) PROVE TieGoesToStateWinner'
  <2>1. PICK x \in MayAppoint(s) :
          appt'[s] = [slate |-> x, own |-> Own(s),
                      leaders |-> IF s \in member /\ InForce
                                  THEN National(seen[s]) ELSE {},
                      asMember |-> s \in member,
                      applied |-> s \in member /\ InForce]
    BY <1>1, AppointWrites
  <2>2. (s \in member /\ InForce /\ ~Sole(National(seen[s]))) => x \in Own(s)
    BY DEF MayAppoint, TypeOK
  <2>3. governs' = governs
    BY <1>1, AppointWrites
  <2> SUFFICES ASSUME NEW t \in Appointed', governs', appt'[t].asMember,
                      appt'[t].applied, ~Sole(appt'[t].leaders)
               PROVE  appt'[t].slate \in appt'[t].own
    OBVIOUS
  <2>4. CASE t = s
    BY <2>1, <2>2, <2>4
  <2>5. CASE t # s
    <3>1. appt'[t] = appt[t] /\ t \in States
      BY <1>1, <2>5, AppointWrites DEF Appointed
    <3> QED
      BY <3>1, <2>3 DEF Appointed
  <2> QED
    BY <2>4, <2>5
<1>2. CASE July20
  <2>1. Appointed' = {}
    BY <1>2, NoneAppointed DEF July20, Fresh, Appointed
  <2> QED
    BY <2>1
<1>3. CASE Qualify
  <2>1. Appointed' = {}
    BY <1>3 DEF Qualify, Appointed
  <2> QED
    BY <2>1
<1> QED
  BY <1>1, <1>2, <1>3, NextCases DEF Enact, Withdraw, StateCount, Determine,
     Recount, Reject, ElectionDay, TheDay, Vote, Announce, Appointed

THEOREM TieGoesToStateWinnerAlways ==
  ASSUME Mut # "M_NO_TIE_RULE"
  PROVE  Spec => []TieGoesToStateWinner
<1>1. Init => TieGoesToStateWinner
  BY DEF Init, NewYear, TieGoesToStateWinner, Appointed
<1> QED
  BY <1>1, NextTieGoes, FreshAlways, PTL DEF Spec

-----------------------------------------------------------------------------
(* The determinations                                                       *)

\* What Determine writes for m, and that it writes nothing else.
LEMMA DetermineWrites ==
  ASSUME TypeOK, NEW m \in States, Determine(m)
  PROVE  /\ \E c \in Counts :
              /\ \A s \in States : \A v \in Voters(s) : Takes(c, s, v)
              /\ seen'[m] = c
         /\ \A n \in States : n # m => seen'[n] = seen[n]
         /\ determined' = determined \cup {m} /\ m \notin determined
         /\ stage = "determine"
         /\ UNCHANGED <<stage, member, leaving, governs, tally, stated, stmt, appt,
                        cast, rejected, elect>>
BY DEF Determine, TypeOK

LEMMA NextTotal ==
  ASSUME Mut # "M_MEMBERS_ONLY"
  PROVE  TypeOK /\ Filled /\ TotalIsOfEveryPopularElection /\ [Next]_vars
           => TotalIsOfEveryPopularElection'
<1> SUFFICES ASSUME TypeOK, Filled, TotalIsOfEveryPopularElection, [Next]_vars
             PROVE  TotalIsOfEveryPopularElection'
  OBVIOUS
<1> USE DEF TotalIsOfEveryPopularElection, yearVars, flagVars, vars
<1>1. ASSUME NEW m \in States, Determine(m) PROVE TotalIsOfEveryPopularElection'
  <2>1. PICK c \in Counts :
          /\ \A s \in States : \A v \in Voters(s) : Takes(c, s, v)
          /\ seen'[m] = c
    BY <1>1, DetermineWrites
  <2>2. \A s \in States : \A v \in Voters(s) : (c[v] # NoSlate) <=> (s \in Popular)
    <3> SUFFICES ASSUME NEW s \in States, NEW v \in Voters(s)
                 PROVE  (c[v] # NoSlate) <=> (s \in Popular)
      OBVIOUS
    <3>1. Takes(c, s, v) /\ stage = "determine"
      BY <1>1, <2>1, DetermineWrites
    <3>2. CASE s \notin Popular
      BY <3>1, <3>2 DEF Takes, Reaches
    <3>3. CASE s \in Popular
      <4>1. c[v] \in Slates
        BY <3>1, <3>3 DEF Takes, Reaches, Filled
      <4> QED
        BY <4>1, <3>3, SlatesWF
    <3> QED
      BY <3>2, <3>3
  <2> SUFFICES ASSUME NEW n \in determined', NEW s \in States, NEW v \in Voters(s)
               PROVE  (seen'[n][v] # NoSlate) <=> (s \in Popular)
    BY DEF TypeOK
  <2>3. CASE n = m
    BY <2>1, <2>2, <2>3
  <2>4. CASE n # m
    <3>1. n \in determined /\ n \in States /\ seen'[n] = seen[n]
      BY <1>1, <2>4, DetermineWrites DEF TypeOK
    <3> QED
      BY <3>1
  <2> QED
    BY <2>3, <2>4
<1>2. CASE Qualify
  BY <1>2 DEF Qualify
<1> QED
  BY <1>1, <1>2, NextCases DEF Enact, Withdraw, StateCount, Appoint, Recount,
     Reject, July20, ElectionDay, TheDay, Vote, Announce

THEOREM TotalIsOfEveryPopularElectionAlways ==
  ASSUME Mut # "M_MEMBERS_ONLY"
  PROVE  Spec => []TotalIsOfEveryPopularElection
<1>1. Init => TotalIsOfEveryPopularElection
  BY DEF Init, NewYear, TotalIsOfEveryPopularElection
<1> QED
  BY <1>1, NextTotal, FreshAlways, PTL DEF Spec

\* Where every State holding a popular election has stated, a determination
\* is the statements themselves.
Uniform ==
  Popular \subseteq stated =>
    \A m \in determined : \A s \in States : \A v \in Voters(s) :
      seen[m][v] = IF Reaches(s) THEN stmt[v] ELSE NoSlate

LEMMA NextUniform ==
  ASSUME Mut # "M_LATE_STATEMENT"
  PROVE  TypeOK /\ Fresh /\ Uniform /\ [Next]_vars => Uniform'
<1> SUFFICES ASSUME TypeOK, Fresh, Uniform, [Next]_vars PROVE Uniform'
  OBVIOUS
<1> USE DEF Uniform, yearVars, flagVars, vars
<1>1. ASSUME NEW m \in States, Determine(m) PROVE Uniform'
  <2>1. PICK c \in Counts :
          /\ \A s \in States : \A v \in Voters(s) : Takes(c, s, v)
          /\ seen'[m] = c
    BY <1>1, DetermineWrites
  <2>2. UNCHANGED <<member, stated, stmt>>
    BY <1>1, DetermineWrites
  <2>3. \A s \in States : Reaches(s)' = Reaches(s)
    BY <2>2 DEF Reaches
  <2> SUFFICES ASSUME Popular \subseteq stated,
                      NEW n \in determined', NEW s \in States, NEW v \in Voters(s)
               PROVE  seen'[n][v] = IF Reaches(s) THEN stmt[v] ELSE NoSlate
    BY <2>2, <2>3
  <2>4. CASE n = m
    <3>1. Takes(c, s, v)
      BY <2>1
    <3>2. Reaches(s) => s \in stated
      BY DEF Reaches
    <3> QED
      BY <2>1, <2>4, <3>1, <3>2 DEF Takes
  <2>5. CASE n # m
    <3>1. n \in determined /\ n \in States /\ seen'[n] = seen[n]
      BY <1>1, <2>5, DetermineWrites DEF TypeOK
    <3> QED
      BY <3>1
  <2> QED
    BY <2>4, <2>5
<1>2. ASSUME NEW s \in States, Enact(s) PROVE Uniform'
  BY <1>2 DEF Enact, Fresh
<1>3. ASSUME NEW s \in States, Withdraw(s) PROVE Uniform'
  BY <1>3 DEF Withdraw, Fresh
<1>4. ASSUME NEW s \in States, StateCount(s) PROVE Uniform'
  BY <1>4 DEF StateCount, Fresh
<1>5. ASSUME NEW s \in States, NEW v \in Voters(s), NEW x \in Slates, Recount(s, v, x)
      PROVE  Uniform'
  BY <1>5 DEF Recount, Reaches
<1>6. CASE Qualify
  BY <1>6 DEF Qualify
<1> QED
  BY <1>1, <1>2, <1>3, <1>4, <1>5, <1>6, NextCases DEF Appoint, Reject, July20,
     ElectionDay, TheDay, Vote, Announce, Reaches

LEMMA UniformOne == TypeOK /\ Uniform => OneNationalWinner
<1> SUFFICES ASSUME TypeOK, Uniform, Popular \subseteq stated,
                    NEW m \in determined, NEW n \in determined
             PROVE  National(seen[m]) = National(seen[n])
  BY DEF OneNationalWinner
<1>1. seen[m] \in [AllVoters -> Marks] /\ seen[n] \in [AllVoters -> Marks]
  BY DEF TypeOK, Counts
<1>2. \A v \in AllVoters : seen[m][v] = seen[n][v]
  BY VoterSomewhere DEF Uniform
<1>3. seen[m] = seen[n]
  BY <1>1, <1>2
<1> QED
  BY <1>3

THEOREM OneNationalWinnerAlways ==
  ASSUME Mut # "M_LATE_STATEMENT"
  PROVE  Spec => []OneNationalWinner
<1>1. Init => Uniform
  BY DEF Init, NewYear, Uniform
<1> QED
  BY <1>1, NextUniform, UniformOne, FreshAlways, PTL DEF Spec

-----------------------------------------------------------------------------
(* The count                                                                *)

\* The appointments carried to the count: a record's leaders are its
\* official's; a record's asMember is membership now; the electors voted as
\* they were appointed.
Carried ==
  /\ \A s \in Appointed : appt[s].applied =>
       (s \in determined /\ appt[s].leaders = National(seen[s]))
  /\ stage \in {"determine", "voted"} =>
       \A s \in Appointed : appt[s].asMember <=> s \in member
  /\ stage = "voted" =>
       \A s \in States : s \in Appointed /\ cast[s] = appt[s].slate

LEMMA NextCarried ==
  ASSUME Mut # "M_FAITHLESS"
  PROVE  TypeOK /\ Fresh /\ Carried /\ [Next]_vars => Carried'
<1> SUFFICES ASSUME TypeOK, Fresh, Carried, [Next]_vars PROVE Carried'
  OBVIOUS
<1> USE DEF Carried, yearVars, flagVars, vars
<1>1. ASSUME NEW s \in States, Appoint(s) PROVE Carried'
  <2>1. PICK x \in MayAppoint(s) :
          appt'[s] = [slate |-> x, own |-> Own(s),
                      leaders |-> IF s \in member /\ InForce
                                  THEN National(seen[s]) ELSE {},
                      asMember |-> s \in member,
                      applied |-> s \in member /\ InForce]
    BY <1>1, AppointWrites
  <2>2. /\ \A t \in States : t # s => appt'[t] = appt[t]
        /\ (s \in member /\ InForce) => s \in determined
        /\ stage = "determine"
        /\ UNCHANGED <<stage, member, determined, seen>>
    BY <1>1, AppointWrites
  <2>3. \A t \in Appointed' : t # s => t \in Appointed
    BY <2>2 DEF Appointed
  <2> QED
    BY <2>1, <2>2, <2>3 DEF Appointed
<1>2. ASSUME NEW m \in States, Determine(m) PROVE Carried'
  <2>1. /\ \A n \in States : n # m => seen'[n] = seen[n]
        /\ determined' = determined \cup {m} /\ m \notin determined
        /\ UNCHANGED <<stage, member, appt, cast>>
    BY <1>2, DetermineWrites
  <2> QED
    BY <2>1 DEF Appointed
<1>3. CASE Vote
  <2>1. /\ stage' = "voted" /\ UNCHANGED <<member, determined, seen, appt>>
        /\ \A s \in States : appt[s] # NoAppt
        /\ cast' = [s \in States |-> appt[s].slate]
        /\ stage = "determine"
    BY <1>3 DEF Vote, MayCast
  <2> QED
    BY <2>1 DEF Appointed
<1>4. CASE Qualify
  <2>1. Appointed' = {} /\ stage' = "spring"
    BY <1>4 DEF Qualify, Appointed
  <2> QED
    BY <2>1
<1>5. CASE July20 \/ ElectionDay \/ TheDay
  <2>1. Appointed = {} /\ appt' = appt /\ stage' # "voted"
    BY <1>5, NoneAppointed DEF July20, ElectionDay, TheDay, Fresh
  <2>2. Appointed' = {}
    BY <2>1 DEF Appointed
  <2> QED
    BY <2>2, <2>1
<1>6. ASSUME NEW s \in States, Enact(s) \/ Withdraw(s) \/ StateCount(s)
      PROVE  Carried'
  <2>1. Appointed = {} /\ appt' = appt /\ stage' = stage /\ stage # "voted"
        /\ stage # "determine"
    BY <1>6, NoneAppointed DEF Enact, Withdraw, StateCount, Fresh
  <2>2. Appointed' = {}
    BY <2>1 DEF Appointed
  <2> QED
    BY <2>2, <2>1
<1>7. CASE Announce
  BY <1>7 DEF Announce, Appointed
<1> QED
  BY <1>1, <1>2, <1>3, <1>4, <1>5, <1>6, <1>7, NextCases DEF Recount, Reject,
     Appointed

THEOREM CarriedAlways ==
  ASSUME Mut # "M_FAITHLESS"
  PROVE  Spec => []Carried
<1>1. Init => Carried
  BY DEF Init, NewYear, Carried, Appointed
<1> QED
  BY <1>1, NextCarried, FreshAlways, PTL DEF Spec

\* At the count of a governed year: if the members' officials all designate
\* x and no member's votes are rejected, x carries and nothing else does.
LEMMA Winner ==
  ASSUME TypeOK, Held, MembersAppointNationalWinner, Carried,
         stage = "voted", governs,
         \A m \in member : rejected[m] = "no",
         NEW x \in Slates,
         \A m \in member : m \in determined /\ National(seen[m]) = {x}
  PROVE  Result = x
<1>1. member \in SUBSET Counted(x)
  <2> SUFFICES ASSUME NEW m \in member PROVE m \in Counted(x)
    OBVIOUS
  <2>1. m \in States
    BY PopularWF DEF TypeOK
  <2>2. m \in Appointed /\ cast[m] = appt[m].slate /\ appt[m].asMember
    BY <2>1 DEF Carried
  <2>3. /\ appt[m].applied
        /\ Sole(appt[m].leaders) => appt[m].slate \in appt[m].leaders
    BY <2>2 DEF MembersAppointNationalWinner
  <2>4. appt[m].leaders = {x}
    BY <2>2, <2>3 DEF Carried
  <2>5. Sole({x})
    BY DEF Sole
  <2>6. cast[m] = x
    BY <2>2, <2>3, <2>4, <2>5
  <2> QED
    BY <2>1, <2>6 DEF Counted
<1>2. Counted(x) \in SUBSET Whole /\ Whole \in SUBSET States
  BY DEF Counted, Whole
<1>3. Majority(member)
  BY DEF Held
<1>4. /\ EV(member) \in Nat /\ EV(Counted(x)) \in Nat /\ EV(Whole) \in Nat
      /\ EV(States) \in Nat
      /\ EV(member) <= EV(Counted(x)) /\ EV(Whole) <= EV(States)
  <2>1. Counted(x) \in SUBSET States /\ member \in SUBSET Counted(x)
    BY <1>1, <1>2
  <2>2. EV(member) \in Nat /\ EV(Counted(x)) \in Nat /\ EV(member) <= EV(Counted(x))
    BY <2>1, EVMono
  <2>3. EV(Whole) \in Nat /\ EV(States) \in Nat /\ EV(Whole) <= EV(States)
    BY <1>2, EVMono
  <2> QED
    BY <2>2, <2>3
<1>5. Carries(x)
  BY <1>3, <1>4 DEF Carries, Majority
<1>6. ASSUME NEW y \in Slates, y # x, Carries(y) PROVE FALSE
  <2>1. Counted(y) \in SUBSET Whole /\ Counted(x) \cap Counted(y) = {}
    BY <1>6 DEF Counted, Whole
  <2>2. EV(Counted(x)) + EV(Counted(y)) <= EV(Whole)
    BY <1>2, <2>1, EVDisjoint
  <2>3. EV(Counted(y)) \in Nat
    BY <1>2, <2>1, EVMono
  <2> QED
    BY <1>3, <1>4, <1>6, <2>2, <2>3 DEF Carries, Majority
<1>7. \A y \in Slates : Carries(y) => y = x
  BY <1>6
<1> QED
  BY <1>5, <1>7 DEF Result

LEMMA NextNationalWinnerElected ==
  TypeOK /\ Held /\ MembersAppointNationalWinner /\ Carried
    /\ NationalWinnerElected /\ [Next]_vars => NationalWinnerElected'
<1> SUFFICES ASSUME TypeOK, Held, MembersAppointNationalWinner, Carried,
                    NationalWinnerElected, [Next]_vars
             PROVE  NationalWinnerElected'
  OBVIOUS
<1> USE DEF NationalWinnerElected, yearVars, flagVars, vars
<1>1. CASE Announce
  <2>1. /\ stage = "voted"
        /\ winnerLost' =
             (winnerLost \/
              (/\ governs
               /\ \A m \in member : rejected[m] = "no"
               /\ \E x \in Slates :
                    /\ \A m \in member : m \in determined /\ National(seen[m]) = {x}
                    /\ Result # x))
    BY <1>1 DEF Announce
  <2>2. ASSUME governs, \A m \in member : rejected[m] = "no",
               NEW x \in Slates,
               \A m \in member : m \in determined /\ National(seen[m]) = {x}
        PROVE  Result = x
    BY <2>1, <2>2, Winner
  <2> QED
    BY <2>1, <2>2
<1> QED
  BY <1>1, NextCases DEF Enact, Withdraw, StateCount, Determine, Appoint, Recount,
     Reject, July20, ElectionDay, TheDay, Vote, Qualify

THEOREM NationalWinnerElectedAlways ==
  ASSUME Mut # "M_WINNER_TAKE_ALL", Mut # "M_STATES_NOT_VOTES",
         Mut # "M_NO_BLACKOUT", Mut # "M_FAITHLESS"
  PROVE  Spec => []NationalWinnerElected
<1>1. Init => NationalWinnerElected
  BY DEF Init, NationalWinnerElected
<1>2. Spec => []Held
  BY HeldAlways
<1>3. Spec => []MembersAppointNationalWinner
  BY MembersAppointNationalWinnerAlways
<1>4. Spec => []Carried
  BY CarriedAlways
<1> QED
  BY <1>1, <1>2, <1>3, <1>4, NextNationalWinnerElected, TypeOKAlways, PTL DEF Spec

-----------------------------------------------------------------------------
(* Safety, unmutated                                                        *)

THEOREM SafeAlways ==
  ASSUME Mut = "none"
  PROVE  Spec => []Safety
<1>1. Spec => []GovernsOnlyAtMajority
  BY GovernsOnlyAtMajorityAlways
<1>2. Spec => []WithdrawalDeferred
  BY WithdrawalDeferredAlways
<1>3. Spec => []DormantChangesNothing
  BY DormantChangesNothingAlways
<1>4. Spec => []TotalIsOfEveryPopularElection
  BY TotalIsOfEveryPopularElectionAlways
<1>5. Spec => []ConclusiveStatements
  BY ConclusiveStatementsAlways
<1>6. Spec => []MembersAppointNationalWinner
  BY MembersAppointNationalWinnerAlways
<1>7. Spec => []TieGoesToStateWinner
  BY TieGoesToStateWinnerAlways
<1>8. Spec => []OneNationalWinner
  BY OneNationalWinnerAlways
<1>9. Spec => []NationalWinnerElected
  BY NationalWinnerElectedAlways
<1> QED
  BY <1>1, <1>2, <1>3, <1>4, <1>5, <1>6, <1>7, <1>8, <1>9, PTL DEF Safety

-----------------------------------------------------------------------------
(* What each mutation admits                                                *)

LEMMA MutWinnerTakeAllAdmits ==
  ASSUME Mut = "M_WINNER_TAKE_ALL"
  PROVE  \A s \in Popular : MayAppoint(s) = Own(s)
BY DEF MayAppoint

LEMMA MutNoJuly20Admits ==
  ASSUME Mut = "M_NO_JULY20"
  PROVE  InForce = Majority(member)
BY DEF InForce, Threshold

LEMMA MutAlwaysOnAdmits ==
  ASSUME Mut = "M_ALWAYS_ON"
  PROVE  InForce
BY DEF InForce

LEMMA MutStatesNotVotesAdmits ==
  ASSUME Mut = "M_STATES_NOT_VOTES"
  PROVE  \A M : Threshold(M) = (2 * Cardinality(M) > Cardinality(States))
BY DEF Threshold

LEMMA MutNoBlackoutAdmits ==
  ASSUME Mut = "M_NO_BLACKOUT"
  PROVE  EffectiveNow
BY DEF EffectiveNow

LEMMA MutMembersOnlyAdmits ==
  ASSUME Mut = "M_MEMBERS_ONLY"
  PROVE  \A s \in Popular \ member : ~Reaches(s)
BY DEF Reaches

LEMMA MutLateStatementAdmits ==
  ASSUME Mut = "M_LATE_STATEMENT"
  PROVE  \A c \in Counts : \A s \in Popular \cap stated : \A v \in Voters(s) :
           c[v] = tally[v] => Takes(c, s, v)
BY DEF Takes, Reaches

LEMMA MutNoTieRuleAdmits ==
  ASSUME Mut = "M_NO_TIE_RULE"
  PROVE  \A s \in member \cap Popular :
           (InForce /\ ~Sole(National(seen[s]))) => MayAppoint(s) = National(seen[s])
BY DEF MayAppoint

LEMMA MutFaithlessAdmits ==
  ASSUME Mut = "M_FAITHLESS"
  PROVE  MayCast = [States -> Slates]
BY DEF MayCast
=============================================================================
