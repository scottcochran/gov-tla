------------------- MODULE SenateRulesToConstitution_proof -------------------
(****************************************************************************)
(* TLAPS proofs for SenateRulesToConstitution.tla. Nothing in that module,  *)
(* in SenateRules.tla or in Constitution.tla is edited; SenateRules_proof   *)
(* is extended for TypeOK and the facts about the Senate's size.            *)
(*                                                                          *)
(* THEOREMS                                                                 *)
(*   SenateRefinesConstitution  [none: every mutation]  Spec => C!Spec      *)
(*   PassIsPassChamberHolds     [Mut # M_NO_MAJORITY]   Spec =>             *)
(*                              PassIsPassChamber                           *)
(*   ConfirmIsConsentVoteHolds  [none: every mutation]  Spec =>             *)
(*                              ConfirmIsConsentVote                        *)
(*                                                                          *)
(* The first holds with M_NO_MAJORITY in force, and its proof shows why:    *)
(* the step that maps a Pass names the whole Senate as the ayes             *)
(* (PassRefines), because Constitution's Next asks only that some count     *)
(* carry. The second names the bill's own support, and needs the guard.     *)
(* The third needs no hypothesis for a different reason: a nomination's     *)
(* debate closes only by cloture, which takes at least a majority           *)
(* (ClosedNominationHasMajority), so the guard M_NO_MAJORITY removes is     *)
(* already implied where it is read.                                        *)
(*                                                                          *)
(* THE INSTANCE'S ASSUMPTIONS. Constitution.tla has eight named ASSUMEs.    *)
(* An INSTANCE does not assert them; each is proved here as it reads under  *)
(* the substitution (CMutKnown ... CFiniteBodies), from FiniteSenate and    *)
(* NoOneIsNoSenator.                                                        *)
(*                                                                          *)
(* THE INSTANCE'S FINITESETS. Constitution extends FiniteSets, so the        *)
(* instance has its own C!Cardinality and C!IsFiniteSet, which the prover   *)
(* does not identify with this module's. CCardinality and CIsFiniteSet say  *)
(* they are the same, by expanding both definitions.                        *)
(*                                                                          *)
(* ASSUMPTIONS used: FiniteSenate (the Senate is finite and not empty, so   *)
(* the whole Senate is a majority of it), KindsDisjoint (a nomination is    *)
(* not a reconciliation bill, and so is under no debate limit) and          *)
(* NoOneIsNoSenator.                                                        *)
(*                                                                          *)
(* NOT PROVED: the witnesses and M_NO_MAJORITY's counterexample to          *)
(* PassIsPassChamber, which are TLC's                                       *)
(* (results/SenateRulesToConstitution-results-*.txt).                       *)
(*                                                                          *)
(* CHECK: scripts/proof_results.py SenateRulesToConstitution; flip with     *)
(* scripts/flip_test.py SenateRulesToConstitution M_NO_MAJORITY.            *)
(****************************************************************************)
EXTENDS SenateRulesToConstitution, SenateRules_proof

-----------------------------------------------------------------------------
(* The Senate's size                                                        *)

LEMMA NPositive == N \in Nat /\ N > 0
BY FiniteSenate, FS_CardinalityType, FS_EmptySet DEF N

\* The whole Senate is a majority of it, and a count of it.
LEMMA WholeSenateCarries == N \in 0..N /\ 2 * N > N
BY NPositive

-----------------------------------------------------------------------------
(* The instance's own FiniteSets                                            *)

\* Constitution extends FiniteSets, so C has operators C!Cardinality and
\* C!IsFiniteSet. The prover takes them for new symbols; they are this
\* module's by definition, and every fact about a count crosses here.
LEMMA CCardinality == \A S : C!Cardinality(S) = Cardinality(S)
BY DEF C!Cardinality, Cardinality

LEMMA CIsFiniteSet == \A S : C!IsFiniteSet(S) = IsFiniteSet(S)
BY DEF C!IsFiniteSet, IsFiniteSet

-----------------------------------------------------------------------------
(* Constitution's assumptions, as the instance reads them                   *)

LEMMA CMutKnown == C!MutKnown
BY DEF C!MutKnown, C!Mutations

LEMMA CCongressPersons == C!CongressPersons
BY DEF C!CongressPersons

LEMMA COneChamberEach == C!OneChamberEach
BY DEF C!OneChamberEach

LEMMA CEligiblePersons == C!EligiblePersons
BY DEF C!EligiblePersons

LEMMA CRevenueAreBills == C!RevenueAreBills
BY DEF C!RevenueAreBills

LEMMA CSuffrageAreAmendments == C!SuffrageAreAmendments
BY DEF C!SuffrageAreAmendments

LEMMA CNoOneIsNoPerson == C!NoOneIsNoPerson
BY NoOneIsNoSenator DEF C!NoOneIsNoPerson

LEMMA CFiniteBodies == C!FiniteBodies
BY FiniteSenate, FS_EmptySet, CIsFiniteSet DEF C!FiniteBodies

-----------------------------------------------------------------------------
(* The initial state                                                        *)

LEMMA InitRefines == Init => C!Init
BY DEF Init, C!Init, billBar, BillAs, SenateBills, Measures

-----------------------------------------------------------------------------
(* What a step does to the mapped state                                     *)

\* A step that leaves every bill's stage alone, or moves one between two
\* stages Constitution does not tell apart, is a stutter there.
LEMMA SameBillsStutter ==
  ASSUME \A b \in SenateBills : BillAs(b)' = BillAs(b)
  PROVE  UNCHANGED C!vars
BY DEF C!vars, C!billVars, C!execVars, C!apptVars, C!impVars, C!flagVars, billBar

\* Taking a bill up is introducing it in the Senate.
LEMMA ProceedRefines ==
  ASSUME TypeOK, NEW m \in Measures, NEW n \in Counts, Proceed(m, n)
  PROVE  [C!Next]_C!vars
<1>1. CASE m \in SenateBills
  <2>a. \A b \in SenateBills :
          BillAs(b)' = IF b = m
                         THEN [status |-> "Pending", origin |-> "Senate", passed |-> {},
                               overridden |-> {}, how |-> "None"]
                         ELSE BillAs(b)
    BY <1>1 DEF Proceed, TypeOK, BillAs, SenateBills, Measures
  <2>b. BillAs(m) = [status |-> "Unintroduced", origin |-> "None", passed |-> {},
                     overridden |-> {}, how |-> "None"]
    BY DEF Proceed, BillAs
  <2>c. billBar' = [billBar EXCEPT ![m].status = "Pending", ![m].origin = "Senate"]
    BY <1>1, <2>a, <2>b DEF billBar
  <2>1. C!Introduce(m, "Senate")
    BY <1>1, <2>b, <2>c DEF C!Introduce, C!MayOriginate, billBar,
                            C!billVars, C!execVars, C!apptVars, C!impVars, C!flagVars
  <2> QED
    BY <1>1, <2>1 DEF C!Next, C!Chambers
<1>2. CASE m \notin SenateBills
  <2>1. \A b \in SenateBills : BillAs(b)' = BillAs(b)
    BY <1>2 DEF Proceed, TypeOK, BillAs, SenateBills, Measures
  <2> QED
    BY <2>1, SameBillsStutter
<1> QED
  BY <1>1, <1>2

\* Passing a bill is PassChamber for the Senate, on any count that carries.
LEMMA PassChamberOn ==
  ASSUME TypeOK, NEW m \in SenateBills, Pass(m),
         NEW n \in 0..N, 2 * n > N
  PROVE  C!PassChamber(m, "Senate", n)
<1>a. \A b \in SenateBills :
        BillAs(b)' = IF b = m
                       THEN [status |-> "Pending", origin |-> "Senate", passed |-> {"Senate"},
                             overridden |-> {}, how |-> "None"]
                       ELSE BillAs(b)
  BY DEF Pass, TypeOK, BillAs, SenateBills, Measures
<1>b. BillAs(m) = [status |-> "Pending", origin |-> "Senate", passed |-> {},
                   overridden |-> {}, how |-> "None"]
  BY DEF Pass, BillAs
<1>c. billBar' = [billBar EXCEPT ![m].passed = @ \cup {"Senate"}, ![m].status = "Pending"]
  <2> DEFINE Passed == [status |-> "Pending", origin |-> "Senate", passed |-> {"Senate"},
                        overridden |-> {}, how |-> "None"]
  <2>1. billBar[m] = BillAs(m) /\ DOMAIN billBar = SenateBills
    BY DEF billBar
  <2>2. [[BillAs(m) EXCEPT !.passed = BillAs(m).passed \cup {"Senate"}]
           EXCEPT !.status = "Pending"] = Passed
    <3>1. BillAs(m).passed \cup {"Senate"} = {"Senate"}
      BY <1>b
    <3>2. [BillAs(m) EXCEPT !.passed = {"Senate"}] = Passed
      BY <1>b DEF Passed
    <3>3. [Passed EXCEPT !.status = "Pending"] = Passed
      BY DEF Passed
    <3> QED
      BY <3>1, <3>2, <3>3
  <2>3. billBar' = [b \in SenateBills |-> IF b = m THEN Passed ELSE billBar[b]]
    BY <1>a DEF billBar
  <2>4. [billBar EXCEPT ![m].passed = @ \cup {"Senate"}, ![m].status = "Pending"]
          = [b \in SenateBills |-> IF b = m THEN Passed ELSE billBar[b]]
    BY <2>1, <2>2
  <2> QED
    BY <2>3, <2>4
<1>d. C!Majority(n, C!Members("Senate"))
  BY CCardinality DEF C!Majority, C!Members, N
<1>e. ~C!BothHouses(billBar[m].passed \cup {"Senate"})
  BY <1>b DEF C!BothHouses, C!Chambers, billBar
<1> QED
  BY <1>b, <1>c, <1>d, <1>e DEF C!PassChamber, billBar,
                                C!billVars, C!execVars, C!apptVars, C!impVars, C!flagVars

\* The count Constitution is given is the whole Senate: this is why the
\* refinement holds with the majority guard removed.
LEMMA PassRefines ==
  ASSUME TypeOK, NEW m \in Measures, Pass(m)
  PROVE  [C!Next]_C!vars
<1>1. CASE m \in SenateBills
  <2>1. C!PassChamber(m, "Senate", N)
    BY <1>1, WholeSenateCarries, PassChamberOn
  <2>2. N \in C!VotesIn("Senate")
    BY WholeSenateCarries, CCardinality DEF C!VotesIn, C!Members, N
  <2> QED
    BY <1>1, <2>1, <2>2 DEF C!Next, C!Chambers
<1>2. CASE m \notin SenateBills
  <2>1. \A b \in SenateBills : BillAs(b)' = BillAs(b)
    BY <1>2 DEF Pass, TypeOK, BillAs, SenateBills, Measures
  <2> QED
    BY <2>1, SameBillsStutter
<1> QED
  BY <1>1, <1>2

LEMMA StepRefines == TypeOK /\ [Next]_vars => [C!Next]_C!vars
<1> SUFFICES ASSUME TypeOK, [Next]_vars PROVE [C!Next]_C!vars
  OBVIOUS
<1> USE DEF ruleVars, flagVars
<1>1. CASE UNCHANGED vars
  <2>1. \A b \in SenateBills : BillAs(b)' = BillAs(b)
    BY <1>1 DEF vars, BillAs
  <2> QED
    BY <2>1, SameBillsStutter
<1>2. ASSUME NEW m \in Measures, NEW n \in Counts, Proceed(m, n) PROVE [C!Next]_C!vars
  BY <1>2, ProceedRefines
<1>3. ASSUME NEW m \in Measures, InvokeCloture(m) PROVE [C!Next]_C!vars
  <2>1. \A b \in SenateBills : BillAs(b)' = BillAs(b)
    BY <1>3 DEF InvokeCloture, TypeOK, BillAs, SenateBills, Measures
  <2> QED
    BY <2>1, SameBillsStutter
<1>4. ASSUME NEW m \in Measures, DebateExpires(m) PROVE [C!Next]_C!vars
  <2>1. \A b \in SenateBills : BillAs(b)' = BillAs(b)
    BY <1>4 DEF DebateExpires, TypeOK, BillAs, SenateBills, Measures
  <2> QED
    BY <2>1, SameBillsStutter
<1>5. ASSUME NEW m \in Measures, Pass(m) PROVE [C!Next]_C!vars
  BY <1>5, PassRefines
<1>6. ASSUME NEW m \in Measures, Reject(m) PROVE [C!Next]_C!vars
  <2>1. \A b \in SenateBills : BillAs(b)' = BillAs(b)
    BY <1>6 DEF Reject, TypeOK, BillAs, SenateBills, Measures
  <2> QED
    BY <2>1, SameBillsStutter
<1>7. ASSUME NEW m \in Measures, Nuclear(m) PROVE [C!Next]_C!vars
  <2>1. \A b \in SenateBills : BillAs(b)' = BillAs(b)
    BY <1>7 DEF Nuclear, BillAs
  <2> QED
    BY <2>1, SameBillsStutter
<1>8. ASSUME NEW k \in Kinds, NEW ayes \in Counts, NEW present \in Counts,
             AmendRule(k, ayes, present)
      PROVE  [C!Next]_C!vars
  <2>1. \A b \in SenateBills : BillAs(b)' = BillAs(b)
    BY <1>8 DEF AmendRule, BillAs
  <2> QED
    BY <2>1, SameBillsStutter
<1> QED
  BY <1>1, <1>2, <1>3, <1>4, <1>5, <1>6, <1>7, <1>8, NextCases

THEOREM SenateRefinesConstitution == Spec => C!Spec
<1>1. Spec => []TypeOK
  BY TypeOKAlways
<1> QED
  BY <1>1, InitRefines, StepRefines, PTL DEF Spec, C!Spec, Refines

-----------------------------------------------------------------------------
(* The step with its witness: the bill's own support                        *)

LEMMA NextPassIsPassChamber ==
  ASSUME Mut # "M_NO_MAJORITY", TypeOK,
         NEW m \in SenateBills, Pass(m)
  PROVE  C!PassChamber(m, "Senate", support[m])
<1>1. support[m] \in 0..N /\ 2 * support[m] > N
  BY DEF Pass, PassCarries, Majority, TypeOK, Counts, SenateBills, Measures
<1> QED
  BY <1>1, PassChamberOn

THEOREM PassIsPassChamberHolds ==
  ASSUME Mut # "M_NO_MAJORITY" PROVE Spec => PassIsPassChamber
<1>1. Spec => []TypeOK
  BY TypeOKAlways
<1>2. TypeOK => (\A m \in SenateBills : Pass(m) => C!PassChamber(m, "Senate", support[m]))
  BY NextPassIsPassChamber
<1> QED
  BY <1>1, <1>2, PTL DEF PassIsPassChamber

-----------------------------------------------------------------------------
(* A confirmation has the vote Consent requires, under every mutation       *)

\* Cloture, at either threshold, is at least a majority.
LEMMA ThresholdIsMajority ==
  ASSUME NEW t \in Thresholds, NEW n \in Counts, Meets(t, n)
  PROVE  Majority(n)
BY NPositive DEF Meets, ThreeFifths, Majority, Thresholds, Counts

\* A nomination past debate has a majority behind it, unless every measure
\* is under a debate limit.
ClosedNominationHasMajority ==
  Mut # "M_TIME_LIMIT" =>
    \A m \in Nominations : stage[m] = "Closed" => Majority(support[m])

InvN == TypeOK /\ ClosedNominationHasMajority

LEMMA InitInvN == Init => InvN
<1>1. Init => \A m \in Nominations : stage[m] = "Pending"
  BY DEF Init, Measures
<1> QED
  BY <1>1, InitTypeOK DEF InvN, ClosedNominationHasMajority

LEMMA NextInvN == InvN /\ [Next]_vars => InvN'
<1> SUFFICES ASSUME InvN, [Next]_vars PROVE InvN'
  OBVIOUS
<1>0. TypeOK /\ TypeOK'
  BY NextTypeOK DEF InvN
<1> SUFFICES ASSUME Mut # "M_TIME_LIMIT", NEW q \in Nominations, stage'[q] = "Closed"
             PROVE  Majority(support'[q])
  BY <1>0 DEF InvN, ClosedNominationHasMajority
<1>a. q \in Measures /\ (stage[q] = "Closed" => Majority(support[q]))
  BY DEF InvN, ClosedNominationHasMajority, Measures
<1> USE DEF ruleVars, flagVars
<1>1. CASE UNCHANGED vars
  BY <1>1, <1>a DEF vars
<1>2. ASSUME NEW m \in Measures, NEW n \in Counts, Proceed(m, n) PROVE Majority(support'[q])
  BY <1>2, <1>0, <1>a DEF Proceed, TypeOK
<1>3. ASSUME NEW m \in Measures, InvokeCloture(m) PROVE Majority(support'[q])
  <2>1. CASE m = q
    <3>1. Majority(support[q])
      <4>1. CASE Mut = "M_PREVIOUS_QUESTION"
        BY <1>3, <2>1, <4>1 DEF InvokeCloture, ClotureCarries
      <4>2. CASE Mut # "M_PREVIOUS_QUESTION"
        <5>1. Meets(cloture[Kind(q)], support[q])
          BY <1>3, <2>1, <4>2 DEF InvokeCloture, ClotureCarries
        <5>2. cloture[Kind(q)] \in Thresholds /\ support[q] \in Counts
          BY <1>0, <1>a, KindType DEF TypeOK
        <5> QED
          BY <5>1, <5>2, ThresholdIsMajority
      <4> QED
        BY <4>1, <4>2
    <3> QED
      BY <1>3, <3>1 DEF InvokeCloture
  <2>2. CASE m # q
    BY <1>3, <1>0, <1>a, <2>2 DEF InvokeCloture, TypeOK
  <2> QED
    BY <2>1, <2>2
<1>4. ASSUME NEW m \in Measures, DebateExpires(m) PROVE Majority(support'[q])
  <2>1. m # q
    BY <1>4, KindsDisjoint DEF DebateExpires, TimeLimited
  <2> QED
    BY <1>4, <1>0, <1>a, <2>1 DEF DebateExpires, TypeOK
<1>5. ASSUME NEW m \in Measures, Pass(m) PROVE Majority(support'[q])
  BY <1>5, <1>0, <1>a DEF Pass, TypeOK
<1>6. ASSUME NEW m \in Measures, Reject(m) PROVE Majority(support'[q])
  BY <1>6, <1>0, <1>a DEF Reject, TypeOK
<1>7. ASSUME NEW m \in Measures, Nuclear(m) PROVE Majority(support'[q])
  BY <1>7, <1>a DEF Nuclear
<1>8. ASSUME NEW k \in Kinds, NEW ayes \in Counts, NEW present \in Counts,
             AmendRule(k, ayes, present)
      PROVE  Majority(support'[q])
  BY <1>8, <1>a DEF AmendRule
<1> QED
  BY <1>1, <1>2, <1>3, <1>4, <1>5, <1>6, <1>7, <1>8, NextCases

\* Under M_TIME_LIMIT the guard on Pass is in force; under every other
\* mutation the nomination was closed by cloture.
LEMMA NextConfirmIsConsentVote ==
  ASSUME InvN, NEW m \in Nominations, Pass(m)
  PROVE  C!Majority(support[m], Senators)
<1>1. Majority(support[m])
  <2>1. CASE Mut = "M_TIME_LIMIT"
    BY <2>1 DEF Pass, PassCarries
  <2>2. CASE Mut # "M_TIME_LIMIT"
    BY <2>2 DEF Pass, InvN, ClosedNominationHasMajority
  <2> QED
    BY <2>1, <2>2
<1> QED
  BY <1>1, CCardinality DEF Majority, C!Majority, N

THEOREM ConfirmIsConsentVoteHolds == Spec => ConfirmIsConsentVote
<1>1. Spec => []InvN
  BY InitInvN, NextInvN, PTL DEF Spec
<1>2. InvN => (\A m \in Nominations : Pass(m) => C!Majority(support[m], Senators))
  BY NextConfirmIsConsentVote
<1> QED
  BY <1>1, <1>2, PTL DEF ConfirmIsConsentVote

=============================================================================
