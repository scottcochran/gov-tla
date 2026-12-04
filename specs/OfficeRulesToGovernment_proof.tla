-------------------- MODULE OfficeRulesToGovernment_proof --------------------
(****************************************************************************)
(* TLAPS proofs for OfficeRulesToGovernment.tla: the eight rows of its      *)
(* table that hold. Each says that a step of OfficeRules.tla of one kind,   *)
(* in its simple case, is a named act of Government.tla, the firing of a    *)
(* named edge of the text. Nothing in the three modules is edited.          *)
(*                                                                          *)
(* THEOREMS, each Spec => P, under OfficesAre (the kernel's offices are     *)
(* Government's "Executive" and "VicePresident") and no hypothesis on Mut:  *)
(*   SeatingIsElectionHolds, LeavingIsLeavingHolds,                         *)
(*   SuccessionIsSucceedHolds, VPNominationUnderXXVHolds,                   *)
(*   VPConsentIsConfirmHolds, FirstImpeachmentHolds,                        *)
(*   SimpleConvictionHolds, SimpleAcquittalHolds                            *)
(*                                                                          *)
(* No theorem here uses Spec beyond its form. Each step formula is proved   *)
(* of any two states, because its antecedent says all that is needed of     *)
(* them; so none depends on a mutation of the kernel, and none says the     *)
(* step is reachable. That the steps occur is the rows' witnesses and the   *)
(* six rows of the table that are violated, which are TLC's                 *)
(* (results/OfficeRulesToGovernment-results-*.txt).                         *)
(*                                                                          *)
(* WHAT EACH PROOF RESTS ON. The edge is in the text (Text1789, TextXXV),   *)
(* which is a membership in Government's Founding and Adds; and its holder  *)
(* is active: the States and Congress always, the Vice President and the    *)
(* President when the antecedent says they are seated. `last` is read as    *)
(* the edge named, so that conjunct of Fire holds by the reading.           *)
(*                                                                          *)
(* The instance is parameterized (G(e, x25)), and the prover says so once:  *)
(* Government.tla's assumptions become parametric axioms that it hides.     *)
(* None is used.                                                            *)
(****************************************************************************)
EXTENDS OfficeRulesToGovernment, TLAPS

OfficesAre == Offices = {"Executive", "VicePresident"}

-----------------------------------------------------------------------------
(* The edges are in the text                                                *)

LEMMA Text1789 ==
  /\ Electors("Executive") \in G0!TextFor(Am(FALSE))
  /\ Electors("VicePresident") \in G0!TextFor(Am(FALSE))
  /\ Succession \in G0!TextFor(Am(FALSE))
  /\ G0!ImpeachEdge("Executive") \in G0!TextFor(Am(FALSE))
  /\ G0!ImpeachEdge("VicePresident") \in G0!TextFor(Am(FALSE))
BY DEF Electors, Succession, Am, G0!ImpeachEdge, G0!TextFor, G0!Applied, G0!Founding,
       G0!Txt, G0!Law, G0!Edge, G0!Drops, G0!Adds, G0!AmendIds, G0!ArticleV

LEMMA TextXXV ==
  /\ NominateEdge \in G0!TextFor(Am(TRUE))
  /\ ConfirmEdge \in G0!TextFor(Am(TRUE))
<1>1. Am(TRUE)["XXV"] = "Ratified"
  BY DEF Am, G0!AmendIds
<1>2. NominateEdge \in G0!Adds("XXV") /\ ConfirmEdge \in G0!Adds("XXV")
  BY DEF NominateEdge, ConfirmEdge, G0!Adds, G0!Txt, G0!Edge
<1>3. G0!Applied(Am(TRUE), "XXV", G0!Adds("XXV")) = G0!Adds("XXV")
  BY <1>1 DEF G0!Applied
<1> QED
  BY <1>2, <1>3 DEF G0!TextFor

-----------------------------------------------------------------------------
(* Which office is on trial                                                 *)

LEMMA NoTrial == Tried = {} => trialBar = "None"
BY DEF trialBar

LEMMA NoTrialNext == Tried' = {} => trialBar' = "None"
BY DEF trialBar

LEMMA OneTrial == \A o : Tried = {o} => trialBar = o
BY DEF trialBar

LEMMA OneTrialNext == \A o : Tried' = {o} => trialBar' = o
BY DEF trialBar

-----------------------------------------------------------------------------
(* Filling and leaving an office                                            *)

LEMMA SeatingStep == ASSUME OfficesAre PROVE SeatingIsElectionStep
<1> SUFFICES ASSUME NEW o \in Offices,
                    Move, o \notin seatedBar, Only(seatedBar \cup {o})
             PROVE  IF o = "Executive" THEN G(Electors(o), FALSE)!ElectPresident
                                       ELSE G(Electors(o), FALSE)!ElectVicePresident
  BY DEF SeatingIsElectionStep
<1> USE DEF OfficesAre, Only, G!Fire, G!OnGraph, G!Held, G!StrayOf, G!Active, G!Offices,
            G!graphVars, G!lawVars, G!Txt, G!Edge, G0!Txt, G0!Edge, Electors
<1>1. CASE o = "Executive"
  BY <1>1, Text1789 DEF G!ElectPresident
<1>2. CASE o = "VicePresident"
  BY <1>2, Text1789 DEF G!ElectVicePresident
<1> QED
  BY <1>1, <1>2

THEOREM SeatingIsElectionHolds == ASSUME OfficesAre PROVE Spec => SeatingIsElection
<1>1. SeatingIsElectionStep
  BY SeatingStep
<1> QED
  BY <1>1, PTL DEF SeatingIsElection

LEMMA LeavingStep == ASSUME OfficesAre PROVE LeavingIsLeavingStep
<1> SUFFICES ASSUME NEW o \in Offices,
                    Move, o \in seatedBar, Only(seatedBar \ {o})
             PROVE  IF o = "Executive" THEN G(G0!NoEdge, FALSE)!PresidentLeaves
                                       ELSE G(G0!NoEdge, FALSE)!VicePresidentLeaves
  BY DEF LeavingIsLeavingStep
<1> USE DEF OfficesAre, Only, G!graphVars, G!lawVars, G!NoEdge, G!Edge, G0!NoEdge, G0!Edge
<1>1. CASE o = "Executive"
  BY <1>1 DEF G!PresidentLeaves
<1>2. CASE o = "VicePresident"
  BY <1>2 DEF G!VicePresidentLeaves
<1> QED
  BY <1>1, <1>2

THEOREM LeavingIsLeavingHolds == ASSUME OfficesAre PROVE Spec => LeavingIsLeaving
<1>1. LeavingIsLeavingStep
  BY LeavingStep
<1> QED
  BY <1>1, PTL DEF LeavingIsLeaving

LEMMA SuccessionStep == ASSUME OfficesAre PROVE SuccessionIsSucceedStep
<1> SUFFICES ASSUME Move, "VicePresident" \in seatedBar, "Executive" \notin seatedBar,
                    Only({"Executive"})
             PROVE  G(Succession, FALSE)!Succeed
  BY DEF SuccessionIsSucceedStep
<1>1. seatedBar \subseteq {"Executive", "VicePresident"}
  BY DEF seatedBar, OfficesAre
<1> QED
  BY <1>1, Text1789 DEF OfficesAre, Only, G!Succeed, G!Fire, G!OnGraph, G!Held, G!StrayOf,
                        G!Active, G!Offices, G!graphVars, G!lawVars, G!Txt, G!Edge,
                        G0!Txt, G0!Edge, Succession

THEOREM SuccessionIsSucceedHolds == ASSUME OfficesAre PROVE Spec => SuccessionIsSucceed
<1>1. SuccessionIsSucceedStep
  BY SuccessionStep
<1> QED
  BY <1>1, PTL DEF SuccessionIsSucceed

-----------------------------------------------------------------------------
(* The Vice Presidency filled under Amend. XXV                              *)

LEMMA VPNominationStep == ASSUME OfficesAre PROVE VPNominationUnderXXVStep
<1> SUFFICES ASSUME NEW p \in Persons, VPNomination(p), "Executive" \in seatedBar
             PROVE  G(NominateEdge, TRUE)!NominateVP
  BY DEF VPNominationUnderXXVStep
<1>1. /\ pending' = pending \cup {<<p, "VicePresident">>}
      /\ UNCHANGED <<holds, impeached>>
      /\ "VicePresident" \notin seatedBar \cup nominatedBar
  BY DEF VPNomination, Nominate
<1>2. nominatedBar' = nominatedBar \cup {"VicePresident"}
  BY <1>1 DEF nominatedBar, OfficesAre
<1>3. UNCHANGED <<seatedBar, trialBar>>
  BY <1>1 DEF seatedBar, trialBar, Tried
<1> QED
  BY <1>1, <1>2, <1>3, TextXXV DEF G!NominateVP, G!Fire, G!OnGraph, G!Held, G!StrayOf,
       G!Active, G!Offices, G!graphVars, G!lawVars, G!Txt, G!Edge, G0!Txt, G0!Edge,
       NominateEdge

THEOREM VPNominationUnderXXVHolds == ASSUME OfficesAre PROVE Spec => VPNominationUnderXXV
<1>1. VPNominationUnderXXVStep
  BY VPNominationStep
<1> QED
  BY <1>1, PTL DEF VPNominationUnderXXV

LEMMA VPConsentStep == ASSUME OfficesAre PROVE VPConsentIsConfirmStep
<1> SUFFICES ASSUME NEW p \in Persons, Consent(p, "VicePresident"),
                    "VicePresident" \notin seatedBar,
                    seatedBar' = seatedBar \cup {"VicePresident"},
                    nominatedBar' = nominatedBar \ {"VicePresident"},
                    trialBar' = trialBar
             PROVE  G(ConfirmEdge, TRUE)!ConfirmVP
  BY DEF VPConsentIsConfirmStep
<1>1. "VicePresident" \in nominatedBar
  BY DEF Consent, nominatedBar, OfficesAre
<1> QED
  BY <1>1, TextXXV DEF G!ConfirmVP, G!Fire, G!OnGraph, G!Held, G!StrayOf, G!Active,
       G!Offices, G!graphVars, G!lawVars, G!Txt, G!Edge, G0!Txt, G0!Edge, ConfirmEdge

THEOREM VPConsentIsConfirmHolds == ASSUME OfficesAre PROVE Spec => VPConsentIsConfirm
<1>1. VPConsentIsConfirmStep
  BY VPConsentStep
<1> QED
  BY <1>1, PTL DEF VPConsentIsConfirm

-----------------------------------------------------------------------------
(* Impeachment, where one office is tried and its one holder                *)

\* The edge Government fires to impeach, try and acquit the holder of o.
LEMMA ImpeachEdgeFacts ==
  ASSUME OfficesAre, NEW o \in Offices
  PROVE  /\ G0!ImpeachEdge(o) \in G0!TextFor(Am(FALSE))
         /\ G0!ImpeachEdge(o) = G0!Txt("Congress", o, "Control", "Impeach")
         /\ o # "None"
BY Text1789 DEF OfficesAre, G0!ImpeachEdge

LEMMA ImpeachStep == ASSUME OfficesAre PROVE FirstImpeachmentStep
<1> SUFFICES ASSUME NEW p \in Persons, NEW o \in Offices,
                    Impeach(p), impeached = {}, HeldBy(p) = {o}
             PROVE  ImpeachOf(o)
  BY DEF FirstImpeachmentStep
<1>1. impeached' = {p} /\ UNCHANGED <<holds, pending>>
  BY DEF Impeach
<1>2. Tried = {} /\ Tried' = {o}
  BY <1>1 DEF Tried, HeldBy
<1>3. trialBar = "None" /\ trialBar' = o
  BY <1>2, NoTrial, OneTrialNext
<1>4. o \in seatedBar /\ UNCHANGED <<seatedBar, nominatedBar>>
  BY <1>1 DEF seatedBar, nominatedBar, HeldBy
<1> QED
  BY <1>3, <1>4, ImpeachEdgeFacts
     DEF ImpeachOf, G!Impeach, G!ImpeachEdge, G!Fire, G!OnGraph, G!Held, G!StrayOf, G!Active,
         G!Offices, G!graphVars, G!lawVars, G!Txt, G!Law, G!Edge, G0!Txt, G0!Edge, OfficesAre

THEOREM FirstImpeachmentHolds == ASSUME OfficesAre PROVE Spec => FirstImpeachment
<1>1. FirstImpeachmentStep
  BY ImpeachStep
<1> QED
  BY <1>1, PTL DEF FirstImpeachment

LEMMA ConvictStep == ASSUME OfficesAre PROVE SimpleConvictionStep
<1> SUFFICES ASSUME NEW p \in Persons, NEW dq \in BOOLEAN, NEW o \in Offices,
                    Convict(p, dq), impeached = {p}, HeldBy(p) = {o},
                    \A q \in Persons : <<q, o>> \in holds => q = p,
                    holds' = holds \ {<<p, o>>}, pending' = pending
             PROVE  ConvictOf(o)
  BY DEF SimpleConvictionStep
<1>1. impeached' = {}
  BY DEF Convict
<1>2. Tried = {o} /\ Tried' = {}
  BY <1>1 DEF Tried, HeldBy
<1>3. trialBar = o /\ trialBar' = "None"
  BY <1>2, OneTrial, NoTrialNext
<1>4. seatedBar' = seatedBar \ {o} /\ UNCHANGED nominatedBar
  BY DEF seatedBar, nominatedBar, HeldBy
<1> QED
  BY <1>3, <1>4, ImpeachEdgeFacts
     DEF ConvictOf, G!Convict, G!ImpeachEdge, G!Fire, G!OnGraph, G!Held, G!StrayOf, G!Active,
         G!Offices, G!graphVars, G!lawVars, G!Txt, G!Law, G!Edge, G0!Txt, G0!Edge, OfficesAre

THEOREM SimpleConvictionHolds == ASSUME OfficesAre PROVE Spec => SimpleConviction
<1>1. SimpleConvictionStep
  BY ConvictStep
<1> QED
  BY <1>1, PTL DEF SimpleConviction

LEMMA AcquitStep == ASSUME OfficesAre PROVE SimpleAcquittalStep
<1> SUFFICES ASSUME NEW p \in Persons, NEW o \in Offices,
                    Acquit(p), impeached = {p}, HeldBy(p) = {o}
             PROVE  AcquitOf(o)
  BY DEF SimpleAcquittalStep
<1>1. impeached' = {} /\ UNCHANGED <<holds, pending>>
  BY DEF Acquit
<1>2. Tried = {o} /\ Tried' = {}
  BY <1>1 DEF Tried, HeldBy
<1>3. trialBar = o /\ trialBar' = "None"
  BY <1>2, OneTrial, NoTrialNext
<1>4. UNCHANGED <<seatedBar, nominatedBar>>
  BY <1>1 DEF seatedBar, nominatedBar
<1> QED
  BY <1>3, <1>4, ImpeachEdgeFacts
     DEF AcquitOf, G!Acquit, G!ImpeachEdge, G!Fire, G!OnGraph, G!Held, G!StrayOf, G!Active,
         G!Offices, G!graphVars, G!lawVars, G!Txt, G!Law, G!Edge, G0!Txt, G0!Edge, OfficesAre

THEOREM SimpleAcquittalHolds == ASSUME OfficesAre PROVE Spec => SimpleAcquittal
<1>1. SimpleAcquittalStep
  BY AcquitStep
<1> QED
  BY <1>1, PTL DEF SimpleAcquittal

=============================================================================
