----------------------- MODULE OfficeRulesToGovernment -----------------------
(***************************************************************************)
(* DRAFT (composition plan, steps 2a and 3): which steps of OfficeRules    *)
(* are acts of Government.tla, the firing of an edge of the authority      *)
(* graph. Checked by TLC; no proof. Neither module is edited.              *)
(*                                                                         *)
(* THIS IS NOT A REFINEMENT, and the rows show why it cannot be one as the *)
(* two modules stand. It is a table: for each kind of step here, the act   *)
(* there, where there is one, and a counterexample where there is not.     *)
(*                                                                         *)
(* THE MAPPING, for the two offices the text itself creates. The kernel's  *)
(* Offices are Government's nodes "Executive" and "VicePresident" (the     *)
(* rows set them so); no agency and no inferior court exists, because      *)
(* Government creates one only by a bill passed and signed, and the kernel *)
(* passes no bill. An office is seated if someone holds it and nominated   *)
(* if someone is nominated to it. Government tries an office and the       *)
(* kernel a person: trial is read as an office the person impeached holds, *)
(* which is one of the things the rows test. The graph is the text of      *)
(* 1789, or the text with Amend. XXV ratified (x25). Government records    *)
(* the edge an act fired in `last`; the kernel records no act, so each     *)
(* property names the edge and `last` is read as that edge.                *)
(*                                                                         *)
(* PROPERTIES, each an action property. "HOLDS" and "VIOLATED" below are   *)
(* what the rows expect.                                                   *)
(*   SeatingIsElection   a Move that fills one vacant office, and nothing  *)
(*                       else, is ElectPresident or ElectVicePresident.    *)
(*                       HOLDS.                                            *)
(*   LeavingIsLeaving    a Move that vacates one office is PresidentLeaves *)
(*                       or VicePresidentLeaves. HOLDS.                    *)
(*   SuccessionIsSucceed a Move by which the Vice Presidency empties and   *)
(*                       the vacant Presidency fills is Succeed. HOLDS.    *)
(*   TwoSeatedAtOnce     a Move that fills both offices at once is some    *)
(*                       step of Government's. VIOLATED: Government elects *)
(*                       a President and a Vice President in two steps,    *)
(*                       Constitution.tla's Elect in one.                  *)
(*   VPNominationIn1789  nominating a Vice President is NominateVP on the  *)
(*                       graph of 1789. VIOLATED: the edge is Amend. XXV's.*)
(*   VPNominationUnderXXV  the same with XXV ratified and a President      *)
(*                       seated. HOLDS.                                    *)
(*   VPNominationNoPresident  the same with XXV ratified, whether or not   *)
(*                       there is a President. VIOLATED: the edge is the   *)
(*                       President's, and the kernel does not ask for one  *)
(*                       (Judiciary.tla has none to ask for).              *)
(*   VPConsentIsConfirm  a Consent that seats the nominee in the vacant    *)
(*                       Vice Presidency is ConfirmVP, XXV ratified. HOLDS.*)
(*   FirstImpeachment    impeaching the holder of one office, no one else  *)
(*                       awaiting trial, is Impeach of that office. HOLDS. *)
(*   AnyImpeachment      every Impeach here is an Impeach there. VIOLATED: *)
(*                       Government tries one office at a time.            *)
(*   SimpleConviction    convicting the only person impeached, who holds   *)
(*                       one office alone and loses it, nothing else       *)
(*                       changing, is Convict. HOLDS. ("Alone" matters:    *)
(*                       the kernel lets several persons hold one office,  *)
(*                       as a bench needs, and Government's office is      *)
(*                       then still seated.)                               *)
(*   AnyConviction       every Convict here is a Convict there. VIOLATED:  *)
(*                       the convicted may hold two offices, or none by    *)
(*                       then, or another may succeed in the same step.    *)
(*   SimpleAcquittal, AnyAcquittal   the same for Acquit.                  *)
(*                                                                         *)
(* NOT ASKED: any office created by statute (an agency head, an inferior   *)
(* judge), and so nomination and consent in general, removal, and every    *)
(* edge Government draws by an enabling act.                               *)
(***************************************************************************)
EXTENDS OfficeRules

\* Government's constant-level operators (Txt, TextFor, NoEdge ...), read
\* from an instance whose variables are never used.
G0 == INSTANCE Government WITH
        Agencies <- {}, Courts <- {}, Mut <- "none", Proposable <- {},
        Standing <- {}, ExecOptions <- {}, RemoverOptions <- {}, VestingOptions <- {},
        edges <- {}, live <- {}, seated <- {}, nominated <- {}, trial <- {},
        bill <- {}, inSession <- {}, amendment <- {}, challenged <- {},
        last <- {}, stray <- {}, breaches <- {}

seatedBar    == {o \in Offices : \E p \in Persons : <<p, o>> \in holds}
nominatedBar == {o \in Offices : \E p \in Persons : <<p, o>> \in pending}
HeldBy(p)    == {o \in Offices : <<p, o>> \in holds}
Tried        == {o \in Offices : \E p \in impeached : <<p, o>> \in holds}
trialBar     == IF Tried = {} THEN "None" ELSE CHOOSE o \in Tried : TRUE

Am(x25) == [x \in G0!AmendIds |-> IF x = "XXV" /\ x25 THEN "Ratified" ELSE "None"]

\* Government, with `last` read as e and the text as amended or not.
G(e, x25) ==
  INSTANCE Government WITH
    Agencies <- {}, Courts <- {}, Mut <- "none", Proposable <- {},
    Standing <- {}, ExecOptions <- {}, RemoverOptions <- {}, VestingOptions <- {},
    edges      <- G0!TextFor(Am(x25)),
    live       <- {},
    seated     <- seatedBar,
    nominated  <- nominatedBar,
    trial      <- trialBar,
    bill       <- G0!NoBill,
    inSession  <- TRUE,
    amendment  <- Am(x25),
    challenged <- {},
    last       <- e,
    stray      <- {},
    breaches   <- {}

Text(x25) == G0!TextFor(Am(x25)) \cup {G0!NoEdge}
SomeAct(x25) == \E e \in Text(x25) : G(e, x25)!Next

Electors(o)  == G0!Txt("States", o, "Select", "AppointElectors")
Succession   == G0!Txt("VicePresident", "Executive", "Select", "Succession")
NominateEdge == G0!Txt("Executive", "VicePresident", "Select", "NominateVP")
ConfirmEdge  == G0!Txt("Congress", "VicePresident", "Select", "ConfirmVP")

\* The rest of what Government sees is as it was.
Only(seatedNow) ==
  /\ seatedBar' = seatedNow
  /\ nominatedBar' = nominatedBar
  /\ trialBar' = trialBar

-----------------------------------------------------------------------------
SeatingIsElection ==
  [][\A o \in Offices :
       (Move /\ o \notin seatedBar /\ Only(seatedBar \cup {o})) =>
         IF o = "Executive" THEN G(Electors(o), FALSE)!ElectPresident
                            ELSE G(Electors(o), FALSE)!ElectVicePresident]_vars

LeavingIsLeaving ==
  [][\A o \in Offices :
       (Move /\ o \in seatedBar /\ Only(seatedBar \ {o})) =>
         IF o = "Executive" THEN G(G0!NoEdge, FALSE)!PresidentLeaves
                            ELSE G(G0!NoEdge, FALSE)!VicePresidentLeaves]_vars

SuccessionIsSucceed ==
  [][(/\ Move
      /\ "VicePresident" \in seatedBar /\ "Executive" \notin seatedBar
      /\ Only({"Executive"}))
       => G(Succession, FALSE)!Succeed]_vars

TwoSeatedAtOnce ==
  [][(Move /\ seatedBar = {} /\ Only({"Executive", "VicePresident"}))
       => SomeAct(TRUE)]_vars

VPNomination(p) ==
  /\ Nominate(p, "VicePresident")
  /\ "VicePresident" \notin seatedBar \cup nominatedBar

VPNominationIn1789 ==
  [][\A p \in Persons :
       (VPNomination(p) /\ "Executive" \in seatedBar) => G(NominateEdge, FALSE)!NominateVP]_vars

VPNominationUnderXXV ==
  [][\A p \in Persons :
       (VPNomination(p) /\ "Executive" \in seatedBar) => G(NominateEdge, TRUE)!NominateVP]_vars

VPNominationNoPresident ==
  [][\A p \in Persons : VPNomination(p) => G(NominateEdge, TRUE)!NominateVP]_vars

VPConsentIsConfirm ==
  [][\A p \in Persons :
       (/\ Consent(p, "VicePresident")
        /\ "VicePresident" \notin seatedBar
        /\ seatedBar' = seatedBar \cup {"VicePresident"}
        /\ nominatedBar' = nominatedBar \ {"VicePresident"}
        /\ trialBar' = trialBar)
         => G(ConfirmEdge, TRUE)!ConfirmVP]_vars

ImpeachOf(o) == G(G0!ImpeachEdge(o), FALSE)!Impeach(o)

FirstImpeachment ==
  [][\A p \in Persons, o \in Offices :
       (Impeach(p) /\ impeached = {} /\ HeldBy(p) = {o}) => ImpeachOf(o)]_vars

AnyImpeachment ==
  [][\A p \in Persons : Impeach(p) => \E o \in Offices : ImpeachOf(o)]_vars

ConvictOf(o) == G(G0!ImpeachEdge(o), FALSE)!Convict
AcquitOf(o)  == G(G0!ImpeachEdge(o), FALSE)!Acquit

SimpleConviction ==
  [][\A p \in Persons, dq \in BOOLEAN, o \in Offices :
       (/\ Convict(p, dq) /\ impeached = {p} /\ HeldBy(p) = {o}
        /\ \A q \in Persons : <<q, o>> \in holds => q = p
        /\ holds' = holds \ {<<p, o>>} /\ pending' = pending)
         => ConvictOf(o)]_vars

AnyConviction ==
  [][\A p \in Persons, dq \in BOOLEAN :
       Convict(p, dq) => \E o \in Offices : ConvictOf(o)]_vars

SimpleAcquittal ==
  [][\A p \in Persons, o \in Offices :
       (Acquit(p) /\ impeached = {p} /\ HeldBy(p) = {o}) => AcquitOf(o)]_vars

AnyAcquittal ==
  [][\A p \in Persons : Acquit(p) => \E o \in Offices : AcquitOf(o)]_vars

=============================================================================
