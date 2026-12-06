----------------------------- MODULE OfficeRules -----------------------------
(***************************************************************************)
(* The rules about who may hold an office that Constitution.tla,           *)
(* Executive.tla and Judiciary.tla each state for themselves: persons, the *)
(* offices they hold, pending nominations, impeachment and                 *)
(* disqualification. Nothing else. Each of those modules is read as this   *)
(* one by a mapping (the ...ToOfficeRules modules), so that the three      *)
(* agree on these rules by a checked relation and not by parallel wording. *)
(* Safety is proved in OfficeRules_proof.tla. Elections.tla is not mapped: *)
(* it has no impeachment, and the disability it follows is Amend. XIV      *)
(* s.3's, which Congress may remove, not the judgment of Art. I s.3 cl.7.  *)
(*                                                                         *)
(* EVERY ACTION IS THE WEAKEST STEP THE TEXT REQUIRES. This module does    *)
(* not say how an office is filled: by election, by nomination and         *)
(* consent, in a recess, by succession. It says what must be true of       *)
(* whoever comes to hold one. So Move lets any set of persons take or      *)
(* leave any offices in one step, provided each newcomer may sit; a        *)
(* detailed module's election, succession, resignation and adjournment are *)
(* all Moves. Convict removes the convicted from every office and may      *)
(* seat others in the same step, because the text itself makes one step of *)
(* it where the Vice President succeeds a President removed.               *)
(*                                                                         *)
(* PROPERTIES                                                              *)
(*   Incompatibility   Art. I s.6 cl.2: no member of either House holds an *)
(*                     office. State predicate; the guard is MaySit, at    *)
(*                     every step that seats or nominates.                 *)
(*   Disqualification  Art. I s.3 cl.7: no one disqualified holds an       *)
(*                     office. State predicate; the guards are MaySit, the *)
(*                     re-check at Consent, and removal at Convict.        *)
(*   ConvictionRemoves Art. II s.4: no one convicted holds an office after *)
(*                     the step that convicts. Flag keptOffice, set by     *)
(*                     Convict.                                            *)
(*   OnlyOfficersTried Art. II s.4, and the Senate's dismissal of the      *)
(*                     Blount articles (1799): no member of either House   *)
(*                     is impeached. State predicate; the guard is on      *)
(*                     Impeach.                                            *)
(*                                                                         *)
(* MUTATIONS (Mut; each removes one guard)                                 *)
(*   M_INCOMPAT    a member may be nominated and seated. Breaks            *)
(*                 Incompatibility and OnlyOfficersTried.                  *)
(*   M_DQ          the disqualified may be nominated and seated. Breaks    *)
(*                 Disqualification.                                       *)
(*   M_RECHECK     Consent does not ask again whether the nominee has been *)
(*                 disqualified since nomination. Breaks Disqualification. *)
(*   M_NO_REMOVAL  Convict may leave the convicted in office. Breaks       *)
(*                 ConvictionRemoves and Disqualification.                 *)
(*   M_BLOUNT      anyone may be impeached. Breaks OnlyOfficersTried.      *)
(*                                                                         *)
(* WITNESSES, each to be VIOLATED                                          *)
(*   NeverSeated, NeverNominated, NeverDisqualified                        *)
(*   NeverTwoOffices     one person holds two offices. The text bars only  *)
(*                       members of Congress from office; it does not bar  *)
(*                       one person from two (Jay and Marshall each held   *)
(*                       executive office while Chief Justice).            *)
(*   NeverNomineeBarred  a nominee is disqualified while the nomination is *)
(*                       pending: what the re-check is for.                *)
(*   NeverTwoTrials      two persons await trial at once.                  *)
(*   NeverTriedAfterLeaving  someone awaits trial who holds no office (he  *)
(*                       resigned after the House impeached: Belknap,      *)
(*                       1876, is the nearest case).                       *)
(*   NeverImpeachedInOffice  someone awaits trial and still holds an       *)
(*                       office: impeachment alone removes no one.         *)
(*   NeverConvictedOfTwo a step convicts someone who holds two offices at  *)
(*                       once, the case in which "removed from Office" is  *)
(*                       read as every office. An action property.         *)
(*                                                                         *)
(* ABSTRACTED. How an office is filled, and by whom (no President is       *)
(* needed to nominate); votes; sessions and recess appointments (a recess  *)
(* appointment is a Move); terms, death and inability; what an office is   *)
(* (Offices is a constant: nothing creates or abolishes one); who the      *)
(* members of Congress are (Legislators is a constant, so nobody is elected to *)
(* Congress while holding an office: the other half of Art. I s.6 cl.2 is  *)
(* not expressed); the rule that the President and Vice President are two  *)
(* persons.                                                                *)
(***************************************************************************)
EXTENDS Naturals

CONSTANTS
  Mut,       \* "none", or the one guard removed
  Persons,   \* everyone who might hold an office or sit in Congress
  Legislators,   \* the members of both Houses
  Offices    \* every office under the United States the model follows

Muts == {"none", "M_INCOMPAT", "M_DQ", "M_RECHECK", "M_NO_REMOVAL", "M_BLOUNT"}

ASSUME MutOK     == Mut \in Muts
ASSUME LegislatorsWF == Legislators \subseteq Persons

Seats == Persons \X Offices      \* <<p, o>>: p holds, or is nominated to, o

VARIABLES
  holds,         \* who holds what
  pending,       \* nominations not yet acted on
  impeached,     \* impeached by the House, awaiting trial
  disqualified,  \* convicted and barred from office
  keptOffice     \* a conviction left the convicted in an office

vars == <<holds, pending, impeached, disqualified, keptOffice>>

TypeOK ==
  /\ holds \subseteq Seats
  /\ pending \subseteq Seats
  /\ impeached \subseteq Persons
  /\ disqualified \subseteq Persons
  /\ keptOffice \in BOOLEAN

Init ==
  /\ holds = {} /\ pending = {}
  /\ impeached = {} /\ disqualified = {}
  /\ keptOffice = FALSE

Holders == {x[1] : x \in holds}

(* ---- The checks each mutation removes -------------------------------- *)

Qualified(p)  == Mut = "M_DQ" \/ p \notin disqualified
Compatible(p) == Mut = "M_INCOMPAT" \/ p \notin Legislators
MaySit(p)     == Qualified(p) /\ Compatible(p)
StillQualified(p) == Mut = "M_RECHECK" \/ p \notin disqualified
Impeachable(p)    == Mut = "M_BLOUNT" \/ p \in Holders
Removed(p)        == Mut = "M_NO_REMOVAL" \/ p \notin Holders'

(* ---- Steps ------------------------------------------------------------ *)

\* Offices are taken and left: an election, a succession, a recess
\* appointment, a resignation, a term or a commission running out. Whoever
\* newly holds one may sit. A nomination may lapse in the same step.
Move ==
  /\ holds' \in SUBSET Seats
  /\ \A x \in holds' \ holds : MaySit(x[1])
  /\ pending' \in SUBSET pending
  /\ UNCHANGED <<impeached, disqualified, keptOffice>>

Nominate(p, o) ==
  /\ MaySit(p)
  /\ pending' = pending \cup {<<p, o>>}
  /\ UNCHANGED <<holds, impeached, disqualified, keptOffice>>

\* Art. II s.2 cl.2 (and Amend. XXV s.2): the nominee takes the office, and
\* may take another with it (a Chief Justice from outside the Court takes a
\* seat on it too). No one else comes to hold anything; whoever held the
\* office may leave it.
Consent(p, o) ==
  /\ <<p, o>> \in pending
  /\ StillQualified(p)
  /\ holds' \in SUBSET Seats
  /\ <<p, o>> \in holds'
  /\ \A x \in holds' \ holds : x[1] = p
  /\ pending' \in SUBSET (pending \ {<<p, o>>})
  /\ UNCHANGED <<impeached, disqualified, keptOffice>>

Impeach(p) ==
  /\ Impeachable(p)
  /\ p \notin impeached
  /\ impeached' = impeached \cup {p}
  /\ UNCHANGED <<holds, pending, disqualified, keptOffice>>

\* Art. I s.3 cl.7, Art. II s.4: removal from office, and disqualification
\* if the Senate so votes (dq). Others may come to hold an office in the
\* same step (the Vice President, a President's); the convicted may not.
Convict(p, dq) ==
  /\ p \in impeached
  /\ impeached' = impeached \ {p}
  /\ disqualified' = IF dq THEN disqualified \cup {p} ELSE disqualified
  /\ holds' \in SUBSET Seats
  /\ \A x \in holds' \ holds : x[1] # p /\ MaySit(x[1])
  /\ Removed(p)
  /\ pending' \in SUBSET pending
  /\ keptOffice' = (keptOffice \/ p \in Holders')

Acquit(p) ==
  /\ p \in impeached
  /\ impeached' = impeached \ {p}
  /\ UNCHANGED <<holds, pending, disqualified, keptOffice>>

Next ==
  \/ Move
  \/ \E p \in Persons, o \in Offices : Nominate(p, o) \/ Consent(p, o)
  \/ \E p \in Persons : Impeach(p) \/ Acquit(p)
  \/ \E p \in Persons, dq \in BOOLEAN : Convict(p, dq)

Spec == Init /\ [][Next]_vars

(* ---- Safety ----------------------------------------------------------- *)

Incompatibility   == Holders \cap Legislators = {}
Disqualification  == Holders \cap disqualified = {}
ConvictionRemoves == ~keptOffice
OnlyOfficersTried == impeached \cap Legislators = {}

Safety == /\ Incompatibility /\ Disqualification
          /\ ConvictionRemoves /\ OnlyOfficersTried

(* ---- Witnesses: each must be violated --------------------------------- *)

NeverSeated        == holds = {}
NeverNominated     == pending = {}
NeverDisqualified  == disqualified = {}
NeverTwoOffices    == \A x, y \in holds : x[1] = y[1] => x[2] = y[2]
NeverNomineeBarred == \A x \in pending : x[1] \notin disqualified
NeverTwoTrials     == \A p, q \in impeached : p = q
NeverTriedAfterLeaving == impeached \subseteq Holders
NeverImpeachedInOffice == impeached \cap Holders = {}
HoldsTwo(p) == \E x, y \in holds : x[1] = p /\ y[1] = p /\ x[2] # y[2]
NeverConvictedOfTwo ==
  [][\A p \in Persons, dq \in BOOLEAN : ~(Convict(p, dq) /\ HoldsTwo(p))]_vars

\* TLC only: a nomination is made once, so the rows' state space is finite
\* in practice (it is finite anyway; this cuts it).
OnePending == \A x, y \in pending : x = y

=============================================================================
