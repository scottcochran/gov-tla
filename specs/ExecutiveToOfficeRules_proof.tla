-------------------- MODULE ExecutiveToOfficeRules_proof --------------------
(****************************************************************************)
(* TLAPS proof that Executive.tla, read by ExecutiveToOfficeRules.tla, is   *)
(* OfficeRules.tla. Nothing in the three modules is edited;                 *)
(* Executive_proof.tla is extended for TypeOK, for its two invariants that  *)
(* no member of Congress and no one disqualified is in office, and for      *)
(* ConvictRemoves, which this module cites and does not prove again.        *)
(*                                                                          *)
(* THEOREM                                                                  *)
(*   ExecutiveRefinesOfficeRules  [Mut # M_PLACEMEN, Mut # M_DISQUAL,       *)
(*                                 Mut # M_SAMEPERSON]   Spec => K!Spec     *)
(*                                                                          *)
(* M_PLACEMEN and M_DISQUAL remove guards the kernel has. M_SAMEPERSON      *)
(* does not, and is a hypothesis all the same: with one person elected to   *)
(* both offices a conviction leaves that person President (the Vice         *)
(* President succeeds), and the kernel's Convict removes the convicted from *)
(* every office. TLC shows each of the three breaks the refinement.         *)
(*                                                                          *)
(* HOW. The persons in holdsBar are exactly those Executive.tla's InOffice  *)
(* admits (HoldersInOffice, OfficersHold). Executive_proof.tla already      *)
(* proves that no one in office sits in Congress or is disqualified, in     *)
(* every state. So after any step, whoever holds an office may sit: no      *)
(* step's newcomers need to be found. A step that changes no one's          *)
(* impeachment or disqualification and nominates no one is therefore a      *)
(* Move (Moves), ConfirmHead among them. Only NominateHead, Impeach,        *)
(* Convict and Acquit are argued on their own.                              *)
(*                                                                          *)
(* ASSUMPTIONS: NoOneWF and CongressWF, with those Executive_proof.tla      *)
(* uses.                                                                    *)
(*                                                                          *)
(* NOT PROVED: that each excluded mutation breaks the refinement, and the   *)
(* witness; those are TLC's                                                 *)
(* (results/ExecutiveToOfficeRules-results-*.txt).                          *)
(****************************************************************************)
EXTENDS ExecutiveToOfficeRules, Executive_proof

-----------------------------------------------------------------------------
(* The mapped sets, pair by pair                                            *)

LEMMA HoldsIs ==
  \A x : x \in holdsBar <=>
           \/ president # NoOne /\ x = <<president, Presidency>>
           \/ vicePresident # NoOne /\ x = <<vicePresident, VicePresidency>>
           \/ \E a \in Agencies :
                /\ Live(a)
                /\ \/ agency[a].head # NoOne /\ x = <<agency[a].head, Head(a)>>
                   \/ agency[a].inferior # NoOne /\ x = <<agency[a].inferior, Inferior(a)>>
                   \/ agency[a].acting # NoOne /\ x = <<agency[a].acting, ActingHead(a)>>
BY DEF holdsBar, Present, LiveAgencies

LEMMA HoldsIsNext ==
  \A x : x \in holdsBar' <=>
           \/ president' # NoOne /\ x = <<president', Presidency>>
           \/ vicePresident' # NoOne /\ x = <<vicePresident', VicePresidency>>
           \/ \E a \in Agencies :
                /\ Live(a)'
                /\ \/ agency'[a].head # NoOne /\ x = <<agency'[a].head, Head(a)>>
                   \/ agency'[a].inferior # NoOne /\ x = <<agency'[a].inferior, Inferior(a)>>
                   \/ agency'[a].acting # NoOne /\ x = <<agency'[a].acting, ActingHead(a)>>
BY DEF holdsBar, Present, LiveAgencies, Live

LEMMA PendingIs ==
  \A x : x \in pendingBar <=>
           \E a \in Agencies : /\ agency[a].headNominee # NoOne
                               /\ x = <<agency[a].headNominee, Head(a)>>
BY DEF pendingBar, Present

LEMMA PendingIsNext ==
  \A x : x \in pendingBar' <=>
           \E a \in Agencies : /\ agency'[a].headNominee # NoOne
                               /\ x = <<agency'[a].headNominee, Head(a)>>
BY DEF pendingBar, Present

LEMMA OfficesIn ==
  /\ Presidency \in KOffices /\ VicePresidency \in KOffices
  /\ \A a \in Agencies : /\ Head(a) \in KOffices /\ Inferior(a) \in KOffices
                         /\ ActingHead(a) \in KOffices
  /\ \A a, b \in Agencies : Head(a) = Head(b) => a = b
BY DEF Presidency, VicePresidency, Head, Inferior, ActingHead, KOffices

\* Whoever holds an office here is a person in office there, and conversely.
LEMMA HoldersInOfficeNext ==
  ASSUME TypeOK'
  PROVE  \A x \in holdsBar' : x \in K!Seats /\ x[1] \in Persons /\ InOffice(x[1])'
BY HoldsIsNext, OfficesIn DEF TypeOK, AgencyRecord, Seat, K!Seats, InOffice, Live

LEMMA OfficersHold ==
  ASSUME NEW p \in Persons, InOffice(p)
  PROVE  p \in K!Holders
<1>1. p # NoOne
  BY NoOneWF
<1>2. \E x \in holdsBar : x[1] = p
  BY <1>1, HoldsIs DEF InOffice
<1> QED
  BY <1>2 DEF K!Holders

-----------------------------------------------------------------------------
(* The initial state                                                        *)

LEMMA InitRefines == Init => K!Init
<1> SUFFICES ASSUME Init PROVE K!Init
  OBVIOUS
<1>1. holdsBar = {}
  BY HoldsIs DEF Init, Blank, Live
<1>2. pendingBar = {}
  BY PendingIs DEF Init, Blank
<1> QED
  BY <1>1, <1>2 DEF Init, K!Init

-----------------------------------------------------------------------------
(* Steps that nominate no one and try no one                                *)

LEMMA SameOffices ==
  ASSUME UNCHANGED <<execVars, agency, impVars>>
  PROVE  [K!Next]_K!vars
BY DEF K!vars, holdsBar, pendingBar, Present, LiveAgencies, Live, execVars, impVars

\* After the step no one in office sits in Congress or is disqualified, so
\* whoever is new may sit.
LEMMA Moves ==
  ASSUME TypeOK', NotIn(Congress)', NotIn(disqualified)',
         pendingBar' \subseteq pendingBar,
         UNCHANGED <<impeached, disqualified>>
  PROVE  [K!Next]_K!vars
<1>1. \A x \in holdsBar' : x \in K!Seats /\ x[1] \notin Congress /\ x[1] \notin disqualified
  BY HoldersInOfficeNext DEF NotIn
<1>2. K!Move
  BY <1>1 DEF K!Move, K!MaySit, K!Qualified, K!Compatible
<1> QED
  BY <1>2 DEF K!Next

\* A step that leaves each agency's nomination alone, or drops it.
LEMMA NominationsShrink ==
  ASSUME \A b \in Agencies : agency'[b].headNominee \in {agency[b].headNominee, NoOne}
  PROVE  pendingBar' \subseteq pendingBar
BY PendingIs, PendingIsNext

-----------------------------------------------------------------------------
(* The refinement, step by step                                             *)

InvX == InvInc /\ InvDis

LEMMA StepRefines ==
  ASSUME Mut # "M_PLACEMEN", Mut # "M_DISQUAL", Mut # "M_SAMEPERSON"
  PROVE  InvX /\ [Next]_vars => [K!Next]_K!vars
<1> SUFFICES ASSUME InvX, [Next]_vars PROVE [K!Next]_K!vars
  OBVIOUS
<1>0. TypeOK /\ TypeOK' /\ DistinctOffices
  BY NextTypeOK DEF InvX, InvInc, InvDis
<1>i. NotIn(Congress)' /\ NotIn(disqualified)'
  <2>1. InvInc'
    BY NextInvInc DEF InvX
  <2>2. InvDis'
    BY NextInvDis DEF InvX
  <2> QED
    BY <2>1, <2>2 DEF InvInc, InvDis
<1> USE DEF execVars, sideVars, impVars, flagVars
<1>1. CASE UNCHANGED vars
  BY <1>1, SameOffices DEF vars
<1>2. CASE OtherSteps
  <2>1. UNCHANGED <<execVars, agency, impVars>>
    BY <1>2 DEF OtherSteps, DeclareWar, Adjourn, Convene, ConveneByPresident, Pardon,
                Negotiate, RatifyTreaty, RejectTreaty
  <2> QED
    BY <2>1, SameOffices
<1>3. CASE OfficeSteps
  <2>1. UNCHANGED <<agency, impeached, disqualified>>
    BY <1>3 DEF OfficeSteps, Elect, DeclareInability, CabinetDeclares, DeclareAble,
                CongressDecides, PresidentVacates
  <2>2. pendingBar' \subseteq pendingBar
    BY <2>1 DEF pendingBar, Present
  <2> QED
    BY <2>1, <2>2, <1>0, <1>i, Moves
<1>4. CASE AgencySteps
  <2>0. UNCHANGED <<impeached, disqualified>>
    BY <1>4 DEF AgencySteps, CreateAgency, AbolishAgency, NominateHead, ConfirmHead,
                RejectHead, AppointInferior, ActAsHead, ActingTick, ActingExpires,
                PresidentRemovesHead, PresidentRemovesInferior, CongressRemovesHead, Resign
  <2>t. agency \in [Agencies -> AgencyRecord]
    BY <1>0 DEF TypeOK
  <2> DEFINE Shrink == \A b \in Agencies :
                         agency'[b].headNominee \in {agency[b].headNominee, NoOne}
  <2>s. ASSUME Shrink PROVE [K!Next]_K!vars
    BY <2>s, <2>0, <1>0, <1>i, NominationsShrink, Moves
  <2>1. ASSUME NEW a \in Agencies, NEW c \in Charters, CreateAgency(a, c)
        PROVE  [K!Next]_K!vars
    <3>1. Shrink
      BY <2>1, <2>t DEF CreateAgency, Blank, AgencyRecord
    <3> QED
      BY <3>1, <2>s
  <2>2. ASSUME NEW a \in Agencies, AbolishAgency(a)
        PROVE  [K!Next]_K!vars
    <3>1. Shrink
      BY <2>2, <2>t DEF AbolishAgency, Blank, AgencyRecord
    <3> QED
      BY <3>1, <2>s
  <2>3. ASSUME NEW a \in Agencies, NEW p \in Persons, NominateHead(a, p)
        PROVE  [K!Next]_K!vars
    <3>1. /\ p \notin disqualified /\ p \notin Congress /\ p # NoOne
          /\ agency[a].headNominee = NoOne
          /\ agency' = [agency EXCEPT ![a].headNominee = p]
      BY <2>3, NoOneWF DEF NominateHead, EligibleOfficer, NotDisqualified, NotMember
    <3>2. \A b \in Agencies :
            /\ agency'[b].head = agency[b].head /\ agency'[b].inferior = agency[b].inferior
            /\ agency'[b].acting = agency[b].acting /\ agency'[b].exists = agency[b].exists
            /\ agency'[b].headNominee = IF b = a THEN p ELSE agency[b].headNominee
      BY <3>1, <2>t DEF AgencyRecord
    <3>3. \A x : x \in pendingBar' <=> (x \in pendingBar \/ x = <<p, Head(a)>>)
      BY <3>1, <3>2, PendingIs, PendingIsNext
    <3>4. pendingBar' = pendingBar \cup {<<p, Head(a)>>}
      BY <3>3
    <3>5. \A x : x \in holdsBar' <=> x \in holdsBar
      BY <2>3, <3>2, HoldsIs, HoldsIsNext DEF NominateHead, Live
    <3>6. holdsBar' = holdsBar
      BY <3>5
    <3>7. K!Nominate(p, Head(a))
      BY <3>1, <3>4, <3>6, <2>0 DEF K!Nominate, K!MaySit, K!Qualified, K!Compatible
    <3> QED
      BY <3>7, OfficesIn DEF K!Next
  <2>4. ASSUME NEW a \in Agencies, ConfirmHead(a)
        PROVE  [K!Next]_K!vars
    <3>1. Shrink
      BY <2>4, <2>t DEF ConfirmHead, AgencyRecord
    <3> QED
      BY <3>1, <2>s
  <2>5. ASSUME NEW a \in Agencies, RejectHead(a)
        PROVE  [K!Next]_K!vars
    <3>1. Shrink
      BY <2>5, <2>t DEF RejectHead, AgencyRecord
    <3> QED
      BY <3>1, <2>s
  <2>6. ASSUME NEW a \in Agencies, NEW p \in Persons, AppointInferior(a, p)
        PROVE  [K!Next]_K!vars
    <3>1. Shrink
      BY <2>6, <2>t DEF AppointInferior, AgencyRecord
    <3> QED
      BY <3>1, <2>s
  <2>7. ASSUME NEW a \in Agencies, ActAsHead(a)
        PROVE  [K!Next]_K!vars
    <3>1. Shrink
      BY <2>7, <2>t DEF ActAsHead, AgencyRecord
    <3> QED
      BY <3>1, <2>s
  <2>8. ASSUME NEW a \in Agencies, ActingTick(a)
        PROVE  [K!Next]_K!vars
    <3>1. Shrink
      BY <2>8, <2>t DEF ActingTick, AgencyRecord
    <3> QED
      BY <3>1, <2>s
  <2>9. ASSUME NEW a \in Agencies, ActingExpires(a)
        PROVE  [K!Next]_K!vars
    <3>1. Shrink
      BY <2>9, <2>t DEF ActingExpires, AgencyRecord
    <3> QED
      BY <3>1, <2>s
  <2>10. ASSUME NEW a \in Agencies, NEW c \in BOOLEAN, PresidentRemovesHead(a, c)
         PROVE  [K!Next]_K!vars
    <3>1. Shrink
      BY <2>10, <2>t DEF PresidentRemovesHead, AgencyRecord
    <3> QED
      BY <3>1, <2>s
  <2>11. ASSUME NEW a \in Agencies, PresidentRemovesInferior(a)
         PROVE  [K!Next]_K!vars
    <3>1. Shrink
      BY <2>11, <2>t DEF PresidentRemovesInferior, AgencyRecord
    <3> QED
      BY <3>1, <2>s
  <2>12. ASSUME NEW a \in Agencies, CongressRemovesHead(a)
         PROVE  [K!Next]_K!vars
    <3>1. Shrink
      BY <2>12, <2>t DEF CongressRemovesHead, AgencyRecord
    <3> QED
      BY <3>1, <2>s
  <2>13. ASSUME NEW a \in Agencies, Resign(a)
         PROVE  [K!Next]_K!vars
    <3>1. Shrink
      BY <2>13, <2>t DEF Resign, AgencyRecord
    <3> QED
      BY <3>1, <2>s
  <2> QED
    BY <1>4, <2>1, <2>2, <2>3, <2>4, <2>5, <2>6, <2>7, <2>8, <2>9, <2>10, <2>11, <2>12,
       <2>13 DEF AgencySteps
<1>5. CASE TrialSteps
  <2>1. ASSUME NEW p \in Persons, Impeach(p)
        PROVE  [K!Next]_K!vars
    <3>1. /\ InOffice(p) /\ impeached = {} /\ impeached' = {p}
          /\ UNCHANGED <<execVars, agency, disqualified>>
      BY <2>1 DEF Impeach, Officers
    <3>2. p \in K!Holders
      BY <3>1, OfficersHold
    <3>3. K!Impeach(p)
      BY <3>1, <3>2 DEF K!Impeach, K!Impeachable, holdsBar, pendingBar, Present,
                        LiveAgencies, Live
    <3> QED
      BY <3>3 DEF K!Next
  <2>2. ASSUME NEW p \in Persons, NEW dq \in BOOLEAN, Convict(p, dq)
        PROVE  [K!Next]_K!vars
    <3>1. /\ p \in impeached
          /\ impeached' = impeached \ {p}
          /\ disqualified' = IF dq THEN disqualified \cup {p} ELSE disqualified
          /\ agency' = [a \in Agencies |-> Purge(agency[a], p)]
      BY <2>2 DEF Convict
    <3>2. ~InOffice(p)'
      BY <2>2, <1>0, ConvictRemoves
    <3>3. \A x \in holdsBar' :
            /\ x \in K!Seats /\ x[1] # p
            /\ x[1] \notin Congress /\ x[1] \notin disqualified
      BY <3>1, <3>2, <1>0, <1>i, HoldersInOfficeNext DEF NotIn
    <3>4. \A b \in Agencies : agency'[b].headNominee \in {agency[b].headNominee, NoOne}
      BY <3>1, <1>0 DEF Purge, TypeOK, AgencyRecord
    <3>5. pendingBar' \subseteq pendingBar
      BY <3>4, NominationsShrink
    <3>6. p \notin K!Holders'
      BY <3>3 DEF K!Holders
    <3>7. K!Convict(p, dq)
      BY <3>1, <3>3, <3>5, <3>6 DEF K!Convict, K!Removed, K!MaySit, K!Qualified, K!Compatible
    <3> QED
      BY <3>7 DEF K!Next
  <2>3. ASSUME NEW p \in Persons, Acquit(p)
        PROVE  [K!Next]_K!vars
    <3>1. K!Acquit(p)
      BY <2>3 DEF Acquit, K!Acquit, holdsBar, pendingBar, Present, LiveAgencies, Live
    <3> QED
      BY <3>1 DEF K!Next
  <2> QED
    BY <1>5, <2>1, <2>2, <2>3 DEF TrialSteps
<1> QED
  BY <1>1, <1>2, <1>3, <1>4, <1>5 DEF Next

-----------------------------------------------------------------------------
THEOREM ExecutiveRefinesOfficeRules ==
  ASSUME Mut # "M_PLACEMEN", Mut # "M_DISQUAL", Mut # "M_SAMEPERSON"
  PROVE  Spec => K!Spec
<1>1. Init => InvX
  BY InitInvInc, InitInvDis DEF InvX
<1>2. InvX /\ [Next]_vars => InvX'
  BY NextInvInc, NextInvDis DEF InvX
<1>3. InvX /\ [Next]_vars => [K!Next]_K!vars
  BY StepRefines
<1> QED
  BY <1>1, <1>2, <1>3, InitRefines, PTL DEF Spec, K!Spec, Refines

=============================================================================
