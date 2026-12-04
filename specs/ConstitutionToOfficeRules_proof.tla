------------------- MODULE ConstitutionToOfficeRules_proof -------------------
(****************************************************************************)
(* TLAPS proof that Constitution.tla, read by ConstitutionToOfficeRules.tla,*)
(* is OfficeRules.tla. Nothing in the three modules is edited;              *)
(* Constitution_proof.tla is extended for TypeOK and the two pointwise      *)
(* invariants IncompatPW and DisqPW, which this module cites and does not   *)
(* prove again.                                                             *)
(*                                                                          *)
(* THEOREM                                                                  *)
(*   ConstitutionRefinesOfficeRules   Spec => K!Spec, under                 *)
(*       Mut # M_INCOMPAT, Mut # M_DQ, Mut # M_VP_RECHECK,                  *)
(*       Mut # M_CONSENT_RECHECK, Mut # M_NO_REMOVAL, Mut # M_BLOUNT        *)
(*                                                                          *)
(* Each hypothesis is a guard the kernel has, and each is a mutation TLC    *)
(* shows breaks the refinement. No other mutation of Constitution.tla is a  *)
(* hypothesis: the kernel has no vote, no term limit, no session and no     *)
(* rule that the President and Vice President are two persons.              *)
(*                                                                          *)
(* HOW. As JudiciaryToOfficeRules_proof.tla: HoldsIs and PendingIs say what *)
(* the mapped sets hold, pair by pair. A step whose newcomers are neither   *)
(* disqualified nor in Congress, and which nominates no one, is a Move      *)
(* (Moves): an election, a succession, a recess appointment, a resignation, *)
(* an adjournment. A succession seats the Vice President without asking     *)
(* anything; that the Vice President may sit is the invariant, not a guard. *)
(*                                                                          *)
(* ASSUMPTIONS: NoOneIsNoPerson, and those Constitution_proof.tla uses.     *)
(*                                                                          *)
(* NOT PROVED: that each excluded mutation breaks the refinement, and the   *)
(* witness; those are TLC's                                                 *)
(* (results/ConstitutionToOfficeRules-results-*.txt).                       *)
(****************************************************************************)
EXTENDS ConstitutionToOfficeRules, Constitution_proof

-----------------------------------------------------------------------------
(* The mapped sets, pair by pair                                            *)

LEMMA HoldsIs ==
  \A x : x \in holdsBar <=>
           \/ president # NoOne /\ x = <<president, Presidency>>
           \/ vicePresident # NoOne /\ x = <<vicePresident, VicePresidency>>
           \/ \E o \in Offices : officer[o] # NoOne /\ x = <<officer[o], Office(o)>>
BY DEF holdsBar, Present

LEMMA HoldsIsNext ==
  \A x : x \in holdsBar' <=>
           \/ president' # NoOne /\ x = <<president', Presidency>>
           \/ vicePresident' # NoOne /\ x = <<vicePresident', VicePresidency>>
           \/ \E o \in Offices : officer'[o] # NoOne /\ x = <<officer'[o], Office(o)>>
BY DEF holdsBar, Present

LEMMA PendingIs ==
  \A x : x \in pendingBar <=>
           \/ vpNominee # NoOne /\ x = <<vpNominee, VicePresidency>>
           \/ \E o \in Offices : nominee[o] # NoOne /\ x = <<nominee[o], Office(o)>>
BY DEF pendingBar, Present

LEMMA PendingIsNext ==
  \A x : x \in pendingBar' <=>
           \/ vpNominee' # NoOne /\ x = <<vpNominee', VicePresidency>>
           \/ \E o \in Offices : nominee'[o] # NoOne /\ x = <<nominee'[o], Office(o)>>
BY DEF pendingBar, Present

LEMMA OfficesDiffer ==
  /\ Presidency # VicePresidency
  /\ Presidency \in KOffices /\ VicePresidency \in KOffices
  /\ \A o \in Offices : /\ Office(o) # Presidency /\ Office(o) # VicePresidency
                        /\ Office(o) \in KOffices
  /\ \A o, q \in Offices : Office(o) = Office(q) => o = q
BY DEF Presidency, VicePresidency, Office, KOffices

LEMMA HoldsTypedNext ==
  ASSUME TypeOK' PROVE holdsBar' \subseteq K!Seats
BY HoldsIsNext, OfficesDiffer DEF TypeOK, K!Seats, Seat

-----------------------------------------------------------------------------
(* The initial state                                                        *)

LEMMA InitRefines == Init => K!Init
<1> SUFFICES ASSUME Init PROVE K!Init
  OBVIOUS
<1>1. holdsBar = {}
  BY HoldsIs DEF Init
<1>2. pendingBar = {}
  BY PendingIs DEF Init
<1> QED
  BY <1>1, <1>2 DEF Init, K!Init

-----------------------------------------------------------------------------
(* Steps that nominate no one                                               *)

LEMMA SameOffices ==
  ASSUME UNCHANGED <<execVars, apptVars, impVars>>
  PROVE  [K!Next]_K!vars
BY DEF K!vars, holdsBar, pendingBar, Present, execVars, apptVars, impVars

\* Offices are taken and left, and whoever is new may sit.
LEMMA Moves ==
  ASSUME TypeOK',
         \A x \in holdsBar' \ holdsBar : x[1] \notin disqualified /\ x[1] \notin Congress,
         pendingBar' \subseteq pendingBar,
         UNCHANGED <<impeached, disqualified>>
  PROVE  [K!Next]_K!vars
<1>1. K!Move
  BY HoldsTypedNext DEF K!Move, K!MaySit, K!Qualified, K!Compatible
<1> QED
  BY <1>1 DEF K!Next

-----------------------------------------------------------------------------
(* The refinement, step by step                                             *)

InvC == TypeOK /\ IncompatPW /\ DisqPW

LEMMA StepRefines ==
  ASSUME Mut # "M_INCOMPAT", Mut # "M_DQ", Mut # "M_VP_RECHECK",
         Mut # "M_CONSENT_RECHECK", Mut # "M_NO_REMOVAL", Mut # "M_BLOUNT"
  PROVE  InvC /\ [Next]_vars => [K!Next]_K!vars
<1> SUFFICES ASSUME InvC, [Next]_vars PROVE [K!Next]_K!vars
  OBVIOUS
<1>0. TypeOK /\ TypeOK'
  BY NextTypeOK DEF InvC
<1>t. /\ president \in Seat /\ vicePresident \in Seat /\ vpNominee \in Seat
      /\ officer \in [Offices -> Seat] /\ nominee \in [Offices -> Seat]
      /\ NoOne \notin Persons
  BY <1>0, NoOneIsNoPerson DEF TypeOK
<1>i. /\ president \notin Congress /\ vicePresident \notin Congress
      /\ \A o \in Offices : officer[o] \notin Congress
      /\ president \notin disqualified /\ vicePresident \notin disqualified
      /\ \A o \in Offices : officer[o] \notin disqualified
  BY DEF InvC, IncompatPW, DisqPW
<1> USE DEF billVars, execVars, apptVars, impVars, flagVars
<1>1. CASE UNCHANGED vars
  BY <1>1, SameOffices DEF vars
<1>2. CASE Convene \/ (\E bl \in Bills : BillStep(bl)) \/ (\E am \in Amendments : AmendStep(am))
  BY <1>2, NonExecFrame, SameOffices
<1>3. CASE Adjourn
  <2>1. \A x \in holdsBar' \ holdsBar : FALSE
    BY <1>3, <1>t, HoldsIs, HoldsIsNext DEF Adjourn
  <2>2. pendingBar' \subseteq pendingBar
    BY <1>3 DEF Adjourn, pendingBar, Present
  <2> QED
    BY <1>3, <1>0, <2>1, <2>2, Moves DEF Adjourn
<1>4. CASE ExecStep
  <2>1. ASSUME NEW p \in Persons, NEW v \in Persons, Elect(p, v)
        PROVE  [K!Next]_K!vars
    <3>1. /\ p \notin disqualified /\ p \notin Congress
          /\ v \notin disqualified /\ v \notin Congress
          /\ president' = p /\ vicePresident' = v /\ vpNominee' = NoOne
          /\ UNCHANGED <<officer, nominee, impeached, disqualified>>
      BY <2>1 DEF Elect, Qualified, Compatible
    <3>2. \A x \in holdsBar' \ holdsBar : x[1] \notin disqualified /\ x[1] \notin Congress
      BY <3>1, HoldsIs, HoldsIsNext
    <3>3. pendingBar' \subseteq pendingBar
      BY <3>1, PendingIs, PendingIsNext
    <3> QED
      BY <3>1, <3>2, <3>3, <1>0, Moves
  <2>2. CASE PresidentVacates
    <3>1. /\ president' = vicePresident /\ vicePresident' = NoOne
          /\ UNCHANGED <<vpNominee, officer, nominee, impeached, disqualified>>
      BY <2>2 DEF PresidentVacates
    <3>2. \A x \in holdsBar' \ holdsBar : x[1] \notin disqualified /\ x[1] \notin Congress
      BY <3>1, <1>i, HoldsIs, HoldsIsNext
    <3>3. pendingBar' \subseteq pendingBar
      BY <3>1 DEF pendingBar, Present
    <3> QED
      BY <3>1, <3>2, <3>3, <1>0, Moves
  <2>3. CASE VicePresidentVacates
    <3>1. /\ vicePresident' = NoOne
          /\ UNCHANGED <<president, vpNominee, officer, nominee, impeached, disqualified>>
      BY <2>3 DEF VicePresidentVacates
    <3>2. \A x \in holdsBar' \ holdsBar : FALSE
      BY <3>1, HoldsIs, HoldsIsNext
    <3>3. pendingBar' \subseteq pendingBar
      BY <3>1 DEF pendingBar, Present
    <3> QED
      BY <3>1, <3>2, <3>3, <1>0, Moves
  <2>4. CASE RejectVP
    <3>1. /\ vpNominee' = NoOne
          /\ UNCHANGED <<president, vicePresident, officer, nominee, impeached, disqualified>>
      BY <2>4 DEF RejectVP
    <3>2. \A x \in holdsBar' \ holdsBar : FALSE
      BY <3>1 DEF holdsBar, Present
    <3>3. pendingBar' \subseteq pendingBar
      BY <3>1, PendingIs, PendingIsNext
    <3> QED
      BY <3>1, <3>2, <3>3, <1>0, Moves
  <2>5. ASSUME NEW p \in Persons, NominateVP(p)
        PROVE  [K!Next]_K!vars
    <3>1. /\ p \notin disqualified /\ p \notin Congress
          /\ vpNominee = NoOne /\ vpNominee' = p /\ p # NoOne
          /\ UNCHANGED <<president, vicePresident, officer, nominee, impeached, disqualified>>
      BY <2>5, <1>t DEF NominateVP, Qualified, Compatible
    <3>2. \A x : x \in pendingBar' <=> (x \in pendingBar \/ x = <<p, VicePresidency>>)
      BY <3>1, PendingIs, PendingIsNext
    <3>3. pendingBar' = pendingBar \cup {<<p, VicePresidency>>}
      BY <3>2
    <3>4. UNCHANGED holdsBar
      BY <3>1 DEF holdsBar, Present
    <3>5. K!Nominate(p, VicePresidency)
      BY <3>1, <3>3, <3>4 DEF K!Nominate, K!MaySit, K!Qualified, K!Compatible
    <3> QED
      BY <3>5, OfficesDiffer DEF K!Next
  <2>6. ASSUME NEW h \in VotesIn("House"), NEW s \in VotesIn("Senate"), ConfirmVP(h, s)
        PROVE  [K!Next]_K!vars
    <3> DEFINE p == vpNominee
    <3>1. /\ p # NoOne /\ p \in Persons /\ p \notin disqualified
          /\ vicePresident' = p /\ vpNominee' = NoOne
          /\ UNCHANGED <<president, officer, nominee, impeached, disqualified>>
      BY <2>6, <1>t DEF ConfirmVP, Seat
    <3>2. <<p, VicePresidency>> \in pendingBar
      BY <3>1, PendingIs
    <3>3. <<p, VicePresidency>> \in holdsBar'
      BY <3>1, HoldsIsNext
    <3>4. \A x \in holdsBar' \ holdsBar : x[1] = p
      BY <3>1, HoldsIs, HoldsIsNext
    <3>5. pendingBar' \subseteq pendingBar \ {<<p, VicePresidency>>}
      BY <3>1, PendingIs, PendingIsNext, OfficesDiffer
    <3>6. K!Consent(p, VicePresidency)
      BY <3>1, <3>2, <3>3, <3>4, <3>5, <1>0, HoldsTypedNext DEF K!Consent, K!StillQualified
    <3> QED
      BY <3>1, <3>6, OfficesDiffer DEF K!Next
  <2> QED
    BY <1>4, <2>1, <2>2, <2>3, <2>4, <2>5, <2>6 DEF ExecStep
<1>5. ASSUME NEW o \in Offices, OfficeStep(o)
      PROVE  [K!Next]_K!vars
  <2>1. ASSUME NEW p \in Persons, Nominate(o, p)
        PROVE  [K!Next]_K!vars
    <3>1. /\ p \notin disqualified /\ p \notin Congress
          /\ nominee[o] = NoOne /\ nominee' = [nominee EXCEPT ![o] = p] /\ p # NoOne
          /\ UNCHANGED <<president, vicePresident, vpNominee, officer, impeached, disqualified>>
      BY <2>1, <1>t DEF Nominate, Qualified, Compatible
    <3>2. \A x : x \in pendingBar' <=> (x \in pendingBar \/ x = <<p, Office(o)>>)
      BY <3>1, <1>t, PendingIs, PendingIsNext, OfficesDiffer
    <3>3. pendingBar' = pendingBar \cup {<<p, Office(o)>>}
      BY <3>2
    <3>4. UNCHANGED holdsBar
      BY <3>1 DEF holdsBar, Present
    <3>5. K!Nominate(p, Office(o))
      BY <3>1, <3>3, <3>4 DEF K!Nominate, K!MaySit, K!Qualified, K!Compatible
    <3> QED
      BY <3>5, OfficesDiffer DEF K!Next
  <2>2. ASSUME NEW p \in Persons, RecessAppoint(o, p)
        PROVE  [K!Next]_K!vars
    <3>1. /\ p \notin disqualified /\ p \notin Congress
          /\ officer' = [officer EXCEPT ![o] = p]
          /\ UNCHANGED <<president, vicePresident, vpNominee, nominee, impeached, disqualified>>
      BY <2>2 DEF RecessAppoint, Qualified, Compatible
    <3>2. \A x \in holdsBar' \ holdsBar : x[1] \notin disqualified /\ x[1] \notin Congress
      BY <3>1, <1>t, HoldsIs, HoldsIsNext
    <3>3. pendingBar' \subseteq pendingBar
      BY <3>1 DEF pendingBar, Present
    <3> QED
      BY <3>1, <3>2, <3>3, <1>0, Moves
  <2>3. ASSUME NEW n \in VotesIn("Senate"), Consent(o, n)
        PROVE  [K!Next]_K!vars
    <3> DEFINE p == nominee[o]
    <3>1. /\ p # NoOne /\ p \in Persons /\ p \notin disqualified
          /\ officer' = [officer EXCEPT ![o] = p]
          /\ nominee' = [nominee EXCEPT ![o] = NoOne]
          /\ UNCHANGED <<president, vicePresident, vpNominee, impeached, disqualified>>
      BY <2>3, <1>t DEF Consent, Seat
    <3>2. <<p, Office(o)>> \in pendingBar
      BY <3>1, PendingIs
    <3>3. <<p, Office(o)>> \in holdsBar'
      BY <3>1, <1>t, HoldsIsNext
    <3>4. \A x \in holdsBar' \ holdsBar : x[1] = p
      BY <3>1, <1>t, HoldsIs, HoldsIsNext
    <3>5. pendingBar' \subseteq pendingBar \ {<<p, Office(o)>>}
      BY <3>1, <1>t, PendingIs, PendingIsNext, OfficesDiffer
    <3>6. K!Consent(p, Office(o))
      BY <3>1, <3>2, <3>3, <3>4, <3>5, <1>0, HoldsTypedNext DEF K!Consent, K!StillQualified
    <3> QED
      BY <3>1, <3>6, OfficesDiffer DEF K!Next
  <2>4. CASE Reject(o)
    <3>1. /\ nominee' = [nominee EXCEPT ![o] = NoOne]
          /\ UNCHANGED <<president, vicePresident, vpNominee, officer, impeached, disqualified>>
      BY <2>4 DEF Reject
    <3>2. \A x \in holdsBar' \ holdsBar : FALSE
      BY <3>1 DEF holdsBar, Present
    <3>3. pendingBar' \subseteq pendingBar
      BY <3>1, <1>t, PendingIs, PendingIsNext
    <3> QED
      BY <3>1, <3>2, <3>3, <1>0, Moves
  <2>5. CASE OfficerResigns(o)
    <3>1. /\ officer' = [officer EXCEPT ![o] = NoOne]
          /\ UNCHANGED <<president, vicePresident, vpNominee, nominee, impeached, disqualified>>
      BY <2>5 DEF OfficerResigns
    <3>2. \A x \in holdsBar' \ holdsBar : FALSE
      BY <3>1, <1>t, HoldsIs, HoldsIsNext
    <3>3. pendingBar' \subseteq pendingBar
      BY <3>1 DEF pendingBar, Present
    <3> QED
      BY <3>1, <3>2, <3>3, <1>0, Moves
  <2> QED
    BY <1>5, <2>1, <2>2, <2>3, <2>4, <2>5 DEF OfficeStep
<1>6. ASSUME NEW p \in Persons, PersonStep(p)
      PROVE  [K!Next]_K!vars
  <2>1. ASSUME NEW n \in VotesIn("House"), Impeach(p, n)
        PROVE  [K!Next]_K!vars
    <3>1. /\ p \in Officeholders /\ p \notin impeached
          /\ impeached' = impeached \cup {p}
          /\ UNCHANGED <<president, vicePresident, vpNominee, officer, nominee, disqualified>>
      BY <2>1 DEF Impeach, Impeachable
    <3>2. \E x \in holdsBar : x[1] = p
      BY <3>1, HoldsIs DEF Officeholders
    <3>3. p \in K!Holders
      BY <3>2 DEF K!Holders
    <3>4. K!Impeach(p)
      BY <3>1, <3>3 DEF K!Impeach, K!Impeachable, holdsBar, pendingBar, Present
    <3> QED
      BY <3>4 DEF K!Next
  <2>2. ASSUME NEW n \in VotesIn("Senate"), NEW dq \in BOOLEAN, Convict(p, n, dq)
        PROVE  [K!Next]_K!vars
    <3>1. /\ p \in impeached
          /\ impeached' = impeached \ {p}
          /\ disqualified' = IF dq THEN disqualified \cup {p} ELSE disqualified
          /\ president' = IF p = president
                            THEN (IF p = vicePresident THEN NoOne ELSE vicePresident)
                            ELSE president
          /\ vicePresident' = IF p = president \/ p = vicePresident THEN NoOne
                              ELSE vicePresident
          /\ officer' = [o \in Offices |-> IF officer[o] = p THEN NoOne ELSE officer[o]]
          /\ UNCHANGED <<vpNominee, nominee>>
      BY <2>2 DEF Convict, RemovedBy
    <3>2. \A x \in holdsBar' : x[1] # p
      BY <3>1, <1>t, HoldsIsNext
    <3>3. \A x \in holdsBar' \ holdsBar :
             x[1] \notin disqualified /\ x[1] \notin Congress
      BY <3>1, <1>t, <1>i, HoldsIs, HoldsIsNext
    <3>4. pendingBar' \subseteq pendingBar
      BY <3>1 DEF pendingBar, Present
    <3>5. p \notin K!Holders'
      BY <3>2 DEF K!Holders
    <3>6. K!Convict(p, dq)
      BY <3>1, <3>2, <3>3, <3>4, <3>5, <1>0, HoldsTypedNext
         DEF K!Convict, K!Removed, K!MaySit, K!Qualified, K!Compatible
    <3> QED
      BY <3>6 DEF K!Next
  <2>3. CASE Acquit(p)
    <3>1. K!Acquit(p)
      BY <2>3 DEF Acquit, K!Acquit, holdsBar, pendingBar, Present
    <3> QED
      BY <3>1 DEF K!Next
  <2> QED
    BY <1>6, <2>1, <2>2, <2>3 DEF PersonStep
<1> QED
  BY <1>1, <1>2, <1>3, <1>4, <1>5, <1>6, NextDef

-----------------------------------------------------------------------------
THEOREM ConstitutionRefinesOfficeRules ==
  ASSUME Mut # "M_INCOMPAT", Mut # "M_DQ", Mut # "M_VP_RECHECK",
         Mut # "M_CONSENT_RECHECK", Mut # "M_NO_REMOVAL", Mut # "M_BLOUNT"
  PROVE  Spec => K!Spec
<1>1. Init => InvC
  BY InitTypeOK, InitIncompatPW, InitDisqPW DEF InvC
<1>2. InvC /\ [Next]_vars => InvC'
  BY NextTypeOK, NextIncompatPW, NextDisqPW DEF InvC
<1>3. InvC /\ [Next]_vars => [K!Next]_K!vars
  BY StepRefines
<1> QED
  BY <1>1, <1>2, <1>3, InitRefines, PTL DEF Spec, K!Spec, Refines

=============================================================================
