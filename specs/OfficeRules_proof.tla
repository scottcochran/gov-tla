-------------------------- MODULE OfficeRules_proof --------------------------
(****************************************************************************)
(* TLAPS proofs of the safety properties of OfficeRules.tla. The base       *)
(* module is extended, never edited; the proof results file names it by    *)
(* digest.                                                                  *)
(*                                                                          *)
(* THEOREMS, each Spec => []P under exactly the mutations that break P in   *)
(* the TLC results file (results/OfficeRules-results-*.txt):                *)
(*   TypeOKAlways             [none: every mutation]                        *)
(*   IncompatibilityAlways    [Mut # M_INCOMPAT]                            *)
(*   DisqualificationAlways   [Mut # M_DQ, Mut # M_RECHECK,                 *)
(*                             Mut # M_NO_REMOVAL]                          *)
(*   ConvictionRemovesAlways  [Mut # M_NO_REMOVAL]                          *)
(*   OnlyOfficersTriedAlways  [Mut # M_INCOMPAT, Mut # M_BLOUNT]            *)
(*   SafeAlways               [Mut = "none"]: Spec => []Safety              *)
(* and one lemma per mutation (Mut...Admits) saying what it lets through.   *)
(*                                                                          *)
(* ASSUMPTIONS: none. MutOK and LegislatorsWF are not used, so the theorems *)
(* hold for any persons, any offices and any set of legislators.            *)
(*                                                                          *)
(* INDUCTIVE STRENGTHENING, in prose:                                       *)
(*  - Incompatibility is not inductive as stated: Consent seats a nominee   *)
(*    without asking again whether the nominee sits in Congress. It needs   *)
(*    that no nominee does (NomineesCompatible), which Nominate's guard     *)
(*    gives. InvI is the two together.                                      *)
(*  - Disqualification is inductive as stated. Whoever newly holds an       *)
(*    office was not disqualified before the step (MaySit at Move and       *)
(*    Convict, the re-check at Consent), and is not the person a Convict    *)
(*    step disqualifies; and that person holds nothing afterwards.          *)
(*  - ConvictionRemoves is a flag set by Convict alone.                     *)
(*  - OnlyOfficersTried needs Incompatibility: Impeach's guard is that the  *)
(*    person holds an office, and no legislator does. InvT is InvI and the  *)
(*    property.                                                             *)
(*                                                                          *)
(* NOT PROVED: the witnesses and the mutations' counterexamples, which are  *)
(* TLC's.                                                                   *)
(*                                                                          *)
(* CHECK: scripts/proof_results.py OfficeRules; flip a hypothesis with      *)
(* scripts/flip_test.py OfficeRules M_X.                                    *)
(****************************************************************************)
EXTENDS OfficeRules, TLAPS

-----------------------------------------------------------------------------
(* What a step is                                                           *)

LEMMA NextCases ==
  ASSUME [Next]_vars
  PROVE  \/ UNCHANGED vars
         \/ Move
         \/ \E p \in Persons, o \in Offices : Nominate(p, o)
         \/ \E p \in Persons, o \in Offices : Consent(p, o)
         \/ \E p \in Persons : Impeach(p)
         \/ \E p \in Persons : Acquit(p)
         \/ \E p \in Persons, dq \in BOOLEAN : Convict(p, dq)
BY DEF Next

-----------------------------------------------------------------------------
(* The type invariant, under every mutation                                 *)

LEMMA InitTypeOK == Init => TypeOK
BY DEF Init, TypeOK

LEMMA NextTypeOK == TypeOK /\ [Next]_vars => TypeOK'
<1> SUFFICES ASSUME TypeOK, [Next]_vars PROVE TypeOK'
  OBVIOUS
<1>1. CASE UNCHANGED vars
  BY <1>1 DEF vars, TypeOK
<1>2. CASE Move
  BY <1>2 DEF Move, TypeOK
<1>3. ASSUME NEW p \in Persons, NEW o \in Offices, Nominate(p, o) PROVE TypeOK'
  BY <1>3 DEF Nominate, TypeOK, Seats
<1>4. ASSUME NEW p \in Persons, NEW o \in Offices, Consent(p, o) PROVE TypeOK'
  BY <1>4 DEF Consent, TypeOK
<1>5. ASSUME NEW p \in Persons, Impeach(p) PROVE TypeOK'
  BY <1>5 DEF Impeach, TypeOK
<1>6. ASSUME NEW p \in Persons, Acquit(p) PROVE TypeOK'
  BY <1>6 DEF Acquit, TypeOK
<1>7. ASSUME NEW p \in Persons, NEW dq \in BOOLEAN, Convict(p, dq) PROVE TypeOK'
  BY <1>7 DEF Convict, TypeOK
<1> QED
  BY <1>1, <1>2, <1>3, <1>4, <1>5, <1>6, <1>7, NextCases

THEOREM TypeOKAlways == Spec => []TypeOK
BY InitTypeOK, NextTypeOK, PTL DEF Spec

-----------------------------------------------------------------------------
(* Who holds an office, pair by pair                                        *)

\* Holders is an image; the proofs read it through the pairs.
LEMMA HoldersAre == \A p : p \in Holders <=> \E x \in holds : x[1] = p
BY DEF Holders

LEMMA HoldersAreNext == \A p : p \in Holders' <=> \E x \in holds' : x[1] = p
BY DEF Holders

-----------------------------------------------------------------------------
(* Incompatibility                                                          *)

NomineesCompatible == \A x \in pending : x[1] \notin Legislators

InvI == Incompatibility /\ NomineesCompatible

LEMMA InitInvI == Init => InvI
BY DEF Init, InvI, Incompatibility, NomineesCompatible, Holders

LEMMA NextInvI ==
  ASSUME Mut # "M_INCOMPAT"
  PROVE  InvI /\ [Next]_vars => InvI'
<1> SUFFICES ASSUME InvI, [Next]_vars PROVE InvI'
  OBVIOUS
<1>a. \A x \in holds : x[1] \notin Legislators
  BY HoldersAre DEF InvI, Incompatibility
<1>b. \A x \in pending : x[1] \notin Legislators
  BY DEF InvI, NomineesCompatible
<1> SUFFICES /\ \A x \in holds' : x[1] \notin Legislators
             /\ \A x \in pending' : x[1] \notin Legislators
  BY HoldersAreNext DEF InvI, Incompatibility, NomineesCompatible
<1>1. CASE UNCHANGED vars
  BY <1>1, <1>a, <1>b DEF vars
<1>2. CASE Move
  BY <1>2, <1>a, <1>b DEF Move, MaySit, Compatible
<1>3. ASSUME NEW p \in Persons, NEW o \in Offices, Nominate(p, o)
      PROVE  /\ \A x \in holds' : x[1] \notin Legislators
             /\ \A x \in pending' : x[1] \notin Legislators
  BY <1>3, <1>a, <1>b DEF Nominate, MaySit, Compatible
<1>4. ASSUME NEW p \in Persons, NEW o \in Offices, Consent(p, o)
      PROVE  /\ \A x \in holds' : x[1] \notin Legislators
             /\ \A x \in pending' : x[1] \notin Legislators
  <2>1. p \notin Legislators
    BY <1>4, <1>b DEF Consent
  <2> QED
    BY <1>4, <1>a, <1>b, <2>1 DEF Consent
<1>5. ASSUME NEW p \in Persons, Impeach(p)
      PROVE  /\ \A x \in holds' : x[1] \notin Legislators
             /\ \A x \in pending' : x[1] \notin Legislators
  BY <1>5, <1>a, <1>b DEF Impeach
<1>6. ASSUME NEW p \in Persons, Acquit(p)
      PROVE  /\ \A x \in holds' : x[1] \notin Legislators
             /\ \A x \in pending' : x[1] \notin Legislators
  BY <1>6, <1>a, <1>b DEF Acquit
<1>7. ASSUME NEW p \in Persons, NEW dq \in BOOLEAN, Convict(p, dq)
      PROVE  /\ \A x \in holds' : x[1] \notin Legislators
             /\ \A x \in pending' : x[1] \notin Legislators
  BY <1>7, <1>a, <1>b DEF Convict, MaySit, Compatible
<1> QED
  BY <1>1, <1>2, <1>3, <1>4, <1>5, <1>6, <1>7, NextCases

THEOREM IncompatibilityAlways ==
  ASSUME Mut # "M_INCOMPAT" PROVE Spec => []Incompatibility
<1>1. InvI /\ [Next]_vars => InvI'
  BY NextInvI
<1>2. InvI => Incompatibility
  BY DEF InvI
<1> QED
  BY <1>1, <1>2, InitInvI, PTL DEF Spec

-----------------------------------------------------------------------------
(* Disqualification                                                         *)

LEMMA InitDisqualification == Init => Disqualification
BY DEF Init, Disqualification, Holders

LEMMA NextDisqualification ==
  ASSUME Mut # "M_DQ", Mut # "M_RECHECK", Mut # "M_NO_REMOVAL"
  PROVE  Disqualification /\ [Next]_vars => Disqualification'
<1> SUFFICES ASSUME Disqualification, [Next]_vars PROVE Disqualification'
  OBVIOUS
<1>a. \A x \in holds : x[1] \notin disqualified
  BY HoldersAre DEF Disqualification
<1> SUFFICES \A x \in holds' : x[1] \notin disqualified'
  BY HoldersAreNext DEF Disqualification
<1>1. CASE UNCHANGED vars
  BY <1>1, <1>a DEF vars
<1>2. CASE Move
  BY <1>2, <1>a DEF Move, MaySit, Qualified
<1>3. ASSUME NEW p \in Persons, NEW o \in Offices, Nominate(p, o)
      PROVE  \A x \in holds' : x[1] \notin disqualified'
  BY <1>3, <1>a DEF Nominate
<1>4. ASSUME NEW p \in Persons, NEW o \in Offices, Consent(p, o)
      PROVE  \A x \in holds' : x[1] \notin disqualified'
  BY <1>4, <1>a DEF Consent, StillQualified
<1>5. ASSUME NEW p \in Persons, Impeach(p)
      PROVE  \A x \in holds' : x[1] \notin disqualified'
  BY <1>5, <1>a DEF Impeach
<1>6. ASSUME NEW p \in Persons, Acquit(p)
      PROVE  \A x \in holds' : x[1] \notin disqualified'
  BY <1>6, <1>a DEF Acquit
<1>7. ASSUME NEW p \in Persons, NEW dq \in BOOLEAN, Convict(p, dq)
      PROVE  \A x \in holds' : x[1] \notin disqualified'
  <2>1. \A x \in holds' : x[1] # p
    BY <1>7, HoldersAreNext DEF Convict, Removed
  <2>2. \A x \in holds' : x[1] \notin disqualified
    BY <1>7, <1>a DEF Convict, MaySit, Qualified
  <2>3. disqualified' \subseteq disqualified \cup {p}
    BY <1>7 DEF Convict
  <2> QED
    BY <2>1, <2>2, <2>3
<1> QED
  BY <1>1, <1>2, <1>3, <1>4, <1>5, <1>6, <1>7, NextCases

THEOREM DisqualificationAlways ==
  ASSUME Mut # "M_DQ", Mut # "M_RECHECK", Mut # "M_NO_REMOVAL"
  PROVE  Spec => []Disqualification
<1>1. Disqualification /\ [Next]_vars => Disqualification'
  BY NextDisqualification
<1> QED
  BY <1>1, InitDisqualification, PTL DEF Spec

-----------------------------------------------------------------------------
(* Conviction removes                                                       *)

LEMMA NextConvictionRemoves ==
  ASSUME Mut # "M_NO_REMOVAL"
  PROVE  ConvictionRemoves /\ [Next]_vars => ConvictionRemoves'
<1> SUFFICES ASSUME ConvictionRemoves, [Next]_vars PROVE ConvictionRemoves'
  OBVIOUS
<1> USE DEF ConvictionRemoves
<1>1. ASSUME NEW p \in Persons, NEW dq \in BOOLEAN, Convict(p, dq)
      PROVE  ConvictionRemoves'
  BY <1>1 DEF Convict, Removed
<1> QED
  BY <1>1, NextCases DEF vars, Move, Nominate, Consent, Impeach, Acquit

THEOREM ConvictionRemovesAlways ==
  ASSUME Mut # "M_NO_REMOVAL" PROVE Spec => []ConvictionRemoves
<1>1. ConvictionRemoves /\ [Next]_vars => ConvictionRemoves'
  BY NextConvictionRemoves
<1>2. Init => ConvictionRemoves
  BY DEF Init, ConvictionRemoves
<1> QED
  BY <1>1, <1>2, PTL DEF Spec

-----------------------------------------------------------------------------
(* Only officers are tried                                                  *)

InvT == InvI /\ OnlyOfficersTried

LEMMA InitInvT == Init => InvT
BY InitInvI DEF Init, InvT, OnlyOfficersTried

LEMMA NextInvT ==
  ASSUME Mut # "M_INCOMPAT", Mut # "M_BLOUNT"
  PROVE  InvT /\ [Next]_vars => InvT'
<1> SUFFICES ASSUME InvT, [Next]_vars PROVE InvT'
  OBVIOUS
<1>0. InvI'
  BY NextInvI DEF InvT
<1>a. impeached \cap Legislators = {} /\ Holders \cap Legislators = {}
  BY DEF InvT, InvI, OnlyOfficersTried, Incompatibility
<1> SUFFICES impeached' \cap Legislators = {}
  BY <1>0 DEF InvT, OnlyOfficersTried
<1>1. CASE UNCHANGED vars
  BY <1>1, <1>a DEF vars
<1>2. CASE Move
  BY <1>2, <1>a DEF Move
<1>3. ASSUME NEW p \in Persons, NEW o \in Offices, Nominate(p, o)
      PROVE  impeached' \cap Legislators = {}
  BY <1>3, <1>a DEF Nominate
<1>4. ASSUME NEW p \in Persons, NEW o \in Offices, Consent(p, o)
      PROVE  impeached' \cap Legislators = {}
  BY <1>4, <1>a DEF Consent
<1>5. ASSUME NEW p \in Persons, Impeach(p)
      PROVE  impeached' \cap Legislators = {}
  BY <1>5, <1>a DEF Impeach, Impeachable
<1>6. ASSUME NEW p \in Persons, Acquit(p)
      PROVE  impeached' \cap Legislators = {}
  BY <1>6, <1>a DEF Acquit
<1>7. ASSUME NEW p \in Persons, NEW dq \in BOOLEAN, Convict(p, dq)
      PROVE  impeached' \cap Legislators = {}
  BY <1>7, <1>a DEF Convict
<1> QED
  BY <1>1, <1>2, <1>3, <1>4, <1>5, <1>6, <1>7, NextCases

THEOREM OnlyOfficersTriedAlways ==
  ASSUME Mut # "M_INCOMPAT", Mut # "M_BLOUNT" PROVE Spec => []OnlyOfficersTried
<1>1. InvT /\ [Next]_vars => InvT'
  BY NextInvT
<1>2. InvT => OnlyOfficersTried
  BY DEF InvT
<1> QED
  BY <1>1, <1>2, InitInvT, PTL DEF Spec

-----------------------------------------------------------------------------
THEOREM SafeAlways ==
  ASSUME Mut = "none" PROVE Spec => []Safety
<1>1. Spec => []Incompatibility
  BY IncompatibilityAlways
<1>2. Spec => []Disqualification
  BY DisqualificationAlways
<1>3. Spec => []ConvictionRemoves
  BY ConvictionRemovesAlways
<1>4. Spec => []OnlyOfficersTried
  BY OnlyOfficersTriedAlways
<1> QED
  BY <1>1, <1>2, <1>3, <1>4, PTL DEF Safety

-----------------------------------------------------------------------------
(* What each mutation admits                                                *)

\* A legislator may sit, and be nominated.
LEMMA MutIncompatAdmits ==
  ASSUME Mut = "M_INCOMPAT" PROVE \A p : Compatible(p)
BY DEF Compatible

\* The disqualified may sit, and be nominated.
LEMMA MutDQAdmits ==
  ASSUME Mut = "M_DQ" PROVE \A p : Qualified(p)
BY DEF Qualified

\* Consent does not ask again.
LEMMA MutRecheckAdmits ==
  ASSUME Mut = "M_RECHECK" PROVE \A p : StillQualified(p)
BY DEF StillQualified

\* A conviction need not remove.
LEMMA MutNoRemovalAdmits ==
  ASSUME Mut = "M_NO_REMOVAL" PROVE \A p : Removed(p)
BY DEF Removed

\* Anyone may be impeached.
LEMMA MutBlountAdmits ==
  ASSUME Mut = "M_BLOUNT" PROVE \A p : Impeachable(p)
BY DEF Impeachable

=============================================================================
