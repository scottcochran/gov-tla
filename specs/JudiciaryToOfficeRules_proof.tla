-------------------- MODULE JudiciaryToOfficeRules_proof --------------------
(****************************************************************************)
(* TLAPS proof that Judiciary.tla, read by JudiciaryToOfficeRules.tla, is   *)
(* OfficeRules.tla. Nothing in the three modules is edited;                 *)
(* Judiciary_proof.tla is extended for Shape and for the two invariants     *)
(* about judges and nominees, which this module cites and does not prove    *)
(* again.                                                                   *)
(*                                                                          *)
(* THEOREM                                                                  *)
(*   JudiciaryRefinesOfficeRules  [Mut # M_INCOMPAT, Mut # M_DISQUAL,       *)
(*                                 Mut # M_NOIMPEACH]   Spec => K!Spec      *)
(*                                                                          *)
(* Each hypothesis is a guard the kernel has: who may be nominated          *)
(* (M_INCOMPAT, M_DISQUAL) and that only the impeached are convicted        *)
(* (M_NOIMPEACH). The re-check mutations M_CONFIRM_RECHECK and              *)
(* M_CHIEF_RECHECK are not hypotheses: the kernel's re-check at Consent is  *)
(* that the nominee is not disqualified, and here no pending nominee ever   *)
(* is (NomineesNotDisqualified, from Judiciary_proof.tla), because a        *)
(* conviction withdraws the convicted's nominations.                        *)
(*                                                                          *)
(* HOW. holdsBar and pendingBar are sets built from bench, chiefJustice,    *)
(* nominee and chiefNominee. HoldsIs and PendingIs say what their members   *)
(* are, pair by pair, and every step is argued from those. A step that      *)
(* seats and nominates no one is a Move (Shrinks); the two nominations are  *)
(* Nominate; the two confirmations are Consent; Impeach, Convict and Acquit *)
(* are the kernel's.                                                        *)
(*                                                                          *)
(* ASSUMPTIONS: NoOneWF, through Judiciary_proof.tla.                       *)
(*                                                                          *)
(* NOT PROVED: that each excluded mutation breaks the refinement, and the   *)
(* witness; those are TLC's                                                 *)
(* (results/JudiciaryToOfficeRules-results-*.txt).                          *)
(****************************************************************************)
EXTENDS JudiciaryToOfficeRules, Judiciary_proof

-----------------------------------------------------------------------------
(* The mapped sets, pair by pair                                            *)

LEMMA HoldsIs ==
  \A x : x \in holdsBar <=>
           \/ \E c \in CourtIds : \E p \in bench[c] : x = <<p, Judgeship(c)>>
           \/ chiefJustice # NoOne /\ x = <<chiefJustice, ChiefOffice>>
<1> DEFINE Bench(c) == {<<p, Judgeship(c)>> : p \in bench[c]}
<1> DEFINE A == UNION {Bench(c) : c \in CourtIds}
<1> DEFINE B == Present({<<chiefJustice, ChiefOffice>>})
<1>1. \A x : x \in A
               <=> \E c \in CourtIds : \E p \in bench[c] : x = <<p, Judgeship(c)>>
  <2> SUFFICES ASSUME NEW x
               PROVE  x \in UNION {Bench(c) : c \in CourtIds}
                        <=> \E c \in CourtIds : \E p \in bench[c] : x = <<p, Judgeship(c)>>
    OBVIOUS
  <2>1. x \in UNION {Bench(c) : c \in CourtIds} <=> \E c \in CourtIds : x \in Bench(c)
    OBVIOUS
  <2>2. \A c \in CourtIds : x \in Bench(c) <=> \E p \in bench[c] : x = <<p, Judgeship(c)>>
    OBVIOUS
  <2> QED
    BY <2>1, <2>2
<1>2. \A x : x \in B
               <=> chiefJustice # NoOne /\ x = <<chiefJustice, ChiefOffice>>
  BY DEF Present
<1>3. holdsBar = A \cup B
  BY DEF holdsBar
<1> HIDE DEF A, B, Bench
<1> QED
  BY <1>1, <1>2, <1>3

LEMMA HoldsIsNext ==
  \A x : x \in holdsBar' <=>
           \/ \E c \in CourtIds : \E p \in bench'[c] : x = <<p, Judgeship(c)>>
           \/ chiefJustice' # NoOne /\ x = <<chiefJustice', ChiefOffice>>
<1> DEFINE Bench(c) == {<<p, Judgeship(c)>> : p \in bench'[c]}
<1> DEFINE A == UNION {Bench(c) : c \in CourtIds}
<1> DEFINE B == Present({<<chiefJustice', ChiefOffice>>})
<1>1. \A x : x \in A
               <=> \E c \in CourtIds : \E p \in bench'[c] : x = <<p, Judgeship(c)>>
  <2> SUFFICES ASSUME NEW x
               PROVE  x \in UNION {Bench(c) : c \in CourtIds}
                        <=> \E c \in CourtIds : \E p \in bench'[c] : x = <<p, Judgeship(c)>>
    OBVIOUS
  <2>1. x \in UNION {Bench(c) : c \in CourtIds} <=> \E c \in CourtIds : x \in Bench(c)
    OBVIOUS
  <2>2. \A c \in CourtIds : x \in Bench(c) <=> \E p \in bench'[c] : x = <<p, Judgeship(c)>>
    OBVIOUS
  <2> QED
    BY <2>1, <2>2
<1>2. \A x : x \in B
               <=> chiefJustice' # NoOne /\ x = <<chiefJustice', ChiefOffice>>
  BY DEF Present
<1>3. holdsBar' = A \cup B
  BY DEF holdsBar
<1> HIDE DEF A, B, Bench
<1> QED
  BY <1>1, <1>2, <1>3

LEMMA PendingIs ==
  \A x : x \in pendingBar <=>
           \/ \E c \in CourtIds : nominee[c] # NoOne /\ x = <<nominee[c], Judgeship(c)>>
           \/ chiefNominee # NoOne /\ x = <<chiefNominee, ChiefOffice>>
BY DEF pendingBar, Present

LEMMA PendingIsNext ==
  \A x : x \in pendingBar' <=>
           \/ \E c \in CourtIds : nominee'[c] # NoOne /\ x = <<nominee'[c], Judgeship(c)>>
           \/ chiefNominee' # NoOne /\ x = <<chiefNominee', ChiefOffice>>
BY DEF pendingBar, Present

\* A judgeship is not the Chief Justiceship, and courts' judgeships differ.
LEMMA OfficesDiffer ==
  /\ \A c \in CourtIds : Judgeship(c) # ChiefOffice /\ Judgeship(c) \in KOffices
  /\ \A c, d \in CourtIds : Judgeship(c) = Judgeship(d) => c = d
  /\ ChiefOffice \in KOffices
BY DEF Judgeship, ChiefOffice, KOffices

LEMMA HoldsTypedNext ==
  ASSUME JudgeTypes' PROVE holdsBar' \subseteq K!Seats
BY HoldsIsNext, OfficesDiffer DEF JudgeTypes, K!Seats, Seat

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
(* Steps that seat and nominate no one                                      *)

LEMMA SameOffices ==
  ASSUME UNCHANGED <<bench, nominee, chiefJustice, chiefNominee, impeached, disqualified>>
  PROVE  [K!Next]_K!vars
BY DEF K!vars, holdsBar, pendingBar, Present

LEMMA Shrinks ==
  ASSUME JudgeTypes',
         holdsBar' \subseteq holdsBar, pendingBar' \subseteq pendingBar,
         UNCHANGED <<impeached, disqualified>>
  PROVE  [K!Next]_K!vars
<1>1. K!Move
  BY HoldsTypedNext DEF K!Move
<1> QED
  BY <1>1 DEF K!Next

-----------------------------------------------------------------------------
(* The refinement, step by step                                             *)

InvJ == InvCongress /\ InvDisq

LEMMA StepRefines ==
  ASSUME Mut # "M_INCOMPAT", Mut # "M_DISQUAL", Mut # "M_NOIMPEACH"
  PROVE  InvJ /\ [Next]_vars => [K!Next]_K!vars
<1> SUFFICES ASSUME InvJ, [Next]_vars PROVE [K!Next]_K!vars
  OBVIOUS
<1>0. JudgeTypes /\ JudgeTypes'
  BY NextShape DEF InvJ, InvCongress, Shape
<1>n. NomineesNotInCongress /\ NomineesNotDisqualified
  BY DEF InvJ, InvCongress, InvDisq
<1> USE DEF courtVars, judgeVars, impVars, flagVars
<1>1. CASE UNCHANGED vars
  BY <1>1, SameOffices DEF vars
<1>2. CASE CaseStep
  BY <1>2, CaseStepFrame, SameOffices
<1>3. CASE CongressStep
  <2>1. ASSUME NEW c \in CourtIds, NEW t \in Tiers, NEW st \in States \cup {"None"},
               NEW h \in HouseVotes, NEW s \in SenateVotes, EstablishCourt(c, t, st, h, s)
        PROVE  [K!Next]_K!vars
    BY <2>1, SameOffices DEF EstablishCourt
  <2>2. ASSUME NEW c \in CourtIds, NEW h \in HouseVotes, NEW s \in SenateVotes,
               AbolishCourt(c, h, s)
        PROVE  [K!Next]_K!vars
    <3>1. holdsBar' \subseteq holdsBar
      BY <2>2, <1>0, HoldsIs, HoldsIsNext DEF AbolishCourt, JudgeTypes
    <3>2. pendingBar' \subseteq pendingBar
      BY <2>2, <1>0, PendingIs, PendingIsNext DEF AbolishCourt, JudgeTypes
    <3> QED
      BY <2>2, <1>0, <3>1, <3>2, Shrinks DEF AbolishCourt
  <2>3. ASSUME NEW c \in CourtIds, NEW n \in 1..MaxSeats, NEW h \in HouseVotes,
               NEW s \in SenateVotes, SetSeats(c, n, h, s)
        PROVE  [K!Next]_K!vars
    BY <2>3, SameOffices DEF SetSeats
  <2>4. ASSUME NEW c \in CourtIds, NEW n \in 0..MaxSalary, NEW h \in HouseVotes,
               NEW s \in SenateVotes, SetSalary(c, n, h, s)
        PROVE  [K!Next]_K!vars
    BY <2>4, SameOffices DEF SetSalary
  <2>5. ASSUME NEW E \in SUBSET Kinds, NEW h \in HouseVotes, NEW s \in SenateVotes,
               SetExceptions(E, h, s)
        PROVE  [K!Next]_K!vars
    BY <2>5, SameOffices DEF SetExceptions
  <2> QED
    BY <1>3, <2>1, <2>2, <2>3, <2>4, <2>5 DEF CongressStep
<1>4. CASE JudgeStep
  <2>1. ASSUME NEW c \in CourtIds, NEW p \in Persons, NominateJudge(c, p)
        PROVE  [K!Next]_K!vars
    <3>1. K!MaySit(p)
      BY <2>1 DEF NominateJudge, Eligible, NotDisqualified, NotInCongress,
                  K!MaySit, K!Qualified, K!Compatible
    <3>2. p # NoOne /\ nominee[c] = NoOne /\ nominee' = [nominee EXCEPT ![c] = p]
      BY <2>1, NoOneWF DEF NominateJudge
    <3>3. \A x : x \in pendingBar' <=> (x \in pendingBar \/ x = <<p, Judgeship(c)>>)
      BY <2>1, <3>2, <1>0, PendingIs, PendingIsNext, OfficesDiffer
         DEF NominateJudge, JudgeTypes
    <3>4. pendingBar' = pendingBar \cup {<<p, Judgeship(c)>>}
      BY <3>3
    <3>5. UNCHANGED <<holdsBar, impeached, disqualified>>
      BY <2>1 DEF NominateJudge, holdsBar, Present
    <3>6. K!Nominate(p, Judgeship(c))
      BY <3>1, <3>4, <3>5 DEF K!Nominate
    <3> QED
      BY <3>6, OfficesDiffer DEF K!Next
  <2>2. ASSUME NEW c \in CourtIds, NEW n \in SenateVotes, ConfirmJudge(c, n)
        PROVE  [K!Next]_K!vars
    <3> DEFINE p == nominee[c]
    <3>1. p \in Persons /\ p # NoOne /\ p \notin disqualified
      BY <2>2, <1>0, <1>n DEF ConfirmJudge, JudgeTypes, Seat, NomineesNotDisqualified
    <3>2. /\ bench' = [bench EXCEPT ![c] = @ \cup {p}]
          /\ nominee' = [nominee EXCEPT ![c] = NoOne]
          /\ UNCHANGED <<chiefJustice, chiefNominee, impeached, disqualified>>
      BY <2>2 DEF ConfirmJudge
    <3>3. <<p, Judgeship(c)>> \in pendingBar
      BY <3>1, PendingIs
    <3>4. <<p, Judgeship(c)>> \in holdsBar'
      BY <3>2, <1>0, HoldsIsNext DEF JudgeTypes
    <3>5. \A x \in holdsBar' \ holdsBar : x[1] = p
      BY <3>2, <1>0, HoldsIs, HoldsIsNext DEF JudgeTypes
    <3>6. pendingBar' \subseteq pendingBar \ {<<p, Judgeship(c)>>}
      BY <3>2, <1>0, PendingIs, PendingIsNext, OfficesDiffer DEF JudgeTypes
    <3>7. K!Consent(p, Judgeship(c))
      BY <3>1, <3>2, <3>3, <3>4, <3>5, <3>6, <1>0, HoldsTypedNext
         DEF K!Consent, K!StillQualified
    <3> QED
      BY <3>1, <3>7, OfficesDiffer DEF K!Next
  <2>3. ASSUME NEW c \in CourtIds, RejectJudge(c)
        PROVE  [K!Next]_K!vars
    <3>1. holdsBar' \subseteq holdsBar
      BY <2>3 DEF RejectJudge, holdsBar, Present
    <3>2. pendingBar' \subseteq pendingBar
      BY <2>3, <1>0, PendingIs, PendingIsNext DEF RejectJudge, JudgeTypes
    <3> QED
      BY <2>3, <1>0, <3>1, <3>2, Shrinks DEF RejectJudge
  <2>4. ASSUME NEW p \in Persons, NominateChief(p)
        PROVE  [K!Next]_K!vars
    <3>1. K!MaySit(p)
      BY <2>4 DEF NominateChief, NotDisqualified, NotInCongress,
                  K!MaySit, K!Qualified, K!Compatible
    <3>2. p # NoOne /\ chiefNominee = NoOne /\ chiefNominee' = p /\ UNCHANGED nominee
      BY <2>4, NoOneWF DEF NominateChief
    <3>3. \A x : x \in pendingBar' <=> (x \in pendingBar \/ x = <<p, ChiefOffice>>)
      BY <3>2, PendingIs, PendingIsNext
    <3>4. pendingBar' = pendingBar \cup {<<p, ChiefOffice>>}
      BY <3>3
    <3>5. UNCHANGED <<holdsBar, impeached, disqualified>>
      BY <2>4 DEF NominateChief, holdsBar, Present
    <3>6. K!Nominate(p, ChiefOffice)
      BY <3>1, <3>4, <3>5 DEF K!Nominate
    <3> QED
      BY <3>6, OfficesDiffer DEF K!Next
  <2>5. ASSUME NEW n \in SenateVotes, ConfirmChief(n)
        PROVE  [K!Next]_K!vars
    <3> DEFINE p == chiefNominee
    <3>1. p \in Persons /\ p # NoOne /\ p \notin disqualified
      BY <2>5, <1>0, <1>n DEF ConfirmChief, JudgeTypes, Seat, NomineesNotDisqualified
    <3>2. /\ bench' = [bench EXCEPT ![SupremeCourt] = @ \cup {p}]
          /\ chiefJustice' = p /\ chiefNominee' = NoOne
          /\ UNCHANGED <<nominee, impeached, disqualified>>
      BY <2>5 DEF ConfirmChief
    <3>3. <<p, ChiefOffice>> \in pendingBar
      BY <3>1, PendingIs
    <3>4. <<p, ChiefOffice>> \in holdsBar'
      BY <3>1, <3>2, HoldsIsNext
    <3>5. \A x \in holdsBar' \ holdsBar : x[1] = p
      BY <3>2, <1>0, SupremeCourtWF, HoldsIs, HoldsIsNext DEF JudgeTypes
    <3>6. pendingBar' \subseteq pendingBar \ {<<p, ChiefOffice>>}
      BY <3>2, PendingIs, PendingIsNext, OfficesDiffer
    <3>7. K!Consent(p, ChiefOffice)
      BY <3>1, <3>2, <3>3, <3>4, <3>5, <3>6, <1>0, HoldsTypedNext
         DEF K!Consent, K!StillQualified
    <3> QED
      BY <3>1, <3>7, OfficesDiffer DEF K!Next
  <2>6. CASE RejectChief
    <3>1. holdsBar' \subseteq holdsBar
      BY <2>6 DEF RejectChief, holdsBar, Present
    <3>2. pendingBar' \subseteq pendingBar
      BY <2>6, PendingIs, PendingIsNext DEF RejectChief
    <3> QED
      BY <2>6, <1>0, <3>1, <3>2, Shrinks DEF RejectChief
  <2>7. ASSUME NEW c \in CourtIds, NEW p \in Persons, Resign(c, p)
        PROVE  [K!Next]_K!vars
    <3>1. holdsBar' \subseteq holdsBar
      BY <2>7, <1>0, HoldsIs, HoldsIsNext DEF Resign, JudgeTypes
    <3>2. pendingBar' \subseteq pendingBar
      BY <2>7 DEF Resign, pendingBar, Present
    <3> QED
      BY <2>7, <1>0, <3>1, <3>2, Shrinks DEF Resign
  <2>8. ASSUME NEW c \in CourtIds, NEW p \in Persons, TermExpires(c, p)
        PROVE  [K!Next]_K!vars
    <3>1. holdsBar' \subseteq holdsBar
      BY <2>8, <1>0, HoldsIs, HoldsIsNext DEF TermExpires, JudgeTypes
    <3>2. pendingBar' \subseteq pendingBar
      BY <2>8 DEF TermExpires, pendingBar, Present
    <3> QED
      BY <2>8, <1>0, <3>1, <3>2, Shrinks DEF TermExpires
  <2>9. ASSUME NEW p \in Persons, NEW n \in HouseVotes, Impeach(p, n)
        PROVE  [K!Next]_K!vars
    <3>1. p \in K!Holders
      <4>1. PICK c \in CourtIds : p \in bench[c]
        BY <2>9 DEF Impeach, IsJudge
      <4>2. <<p, Judgeship(c)>> \in holdsBar
        BY <4>1, HoldsIs
      <4> QED
        BY <4>2 DEF K!Holders
    <3>2. K!Impeach(p)
      BY <2>9, <3>1 DEF Impeach, K!Impeach, K!Impeachable, holdsBar, pendingBar, Present
    <3> QED
      BY <3>2 DEF K!Next
  <2>10. ASSUME NEW p \in Persons, NEW n \in SenateVotes, NEW dq \in BOOLEAN,
                Convict(p, n, dq)
         PROVE  [K!Next]_K!vars
    <3>1. /\ p \in impeached
          /\ impeached' = impeached \ {p}
          /\ disqualified' = IF dq THEN disqualified \cup {p} ELSE disqualified
          /\ bench' = [cv \in CourtIds |-> bench[cv] \ {p}]
          /\ chiefJustice' = IF p = chiefJustice THEN NoOne ELSE chiefJustice
          /\ nominee' = [cv \in CourtIds |-> IF nominee[cv] = p THEN NoOne ELSE nominee[cv]]
          /\ chiefNominee' = IF chiefNominee = p THEN NoOne ELSE chiefNominee
      BY <2>10 DEF Convict, Impeached
    <3>2. holdsBar' \subseteq holdsBar /\ \A x \in holdsBar' : x[1] # p
      BY <3>1, <1>0, HoldsIs, HoldsIsNext DEF JudgeTypes
    <3>3. pendingBar' \subseteq pendingBar
      BY <3>1, <1>0, PendingIs, PendingIsNext DEF JudgeTypes
    <3>4. p \notin K!Holders'
      BY <3>2 DEF K!Holders
    <3>5. K!Convict(p, dq)
      BY <3>1, <3>2, <3>3, <3>4, <1>0, HoldsTypedNext DEF K!Convict, K!Removed
    <3> QED
      BY <3>5 DEF K!Next
  <2>11. ASSUME NEW p \in Persons, Acquit(p)
         PROVE  [K!Next]_K!vars
    <3>1. K!Acquit(p)
      BY <2>11 DEF Acquit, K!Acquit, holdsBar, pendingBar, Present
    <3> QED
      BY <3>1 DEF K!Next
  <2> QED
    BY <1>4, <2>1, <2>2, <2>3, <2>4, <2>5, <2>6, <2>7, <2>8, <2>9, <2>10, <2>11
       DEF JudgeStep
<1> QED
  BY <1>1, <1>2, <1>3, <1>4, NextSplit

-----------------------------------------------------------------------------
THEOREM JudiciaryRefinesOfficeRules ==
  ASSUME Mut # "M_INCOMPAT", Mut # "M_DISQUAL", Mut # "M_NOIMPEACH"
  PROVE  Spec => K!Spec
<1>1. Init => InvJ
  BY InitInvCongress, InitInvDisq DEF InvJ
<1>2. InvJ /\ [Next]_vars => InvJ'
  BY NextInvCongress, NextInvDisq DEF InvJ
<1>3. InvJ /\ [Next]_vars => [K!Next]_K!vars
  BY StepRefines
<1> QED
  BY <1>1, <1>2, <1>3, InitRefines, PTL DEF Spec, K!Spec, Refines

=============================================================================
