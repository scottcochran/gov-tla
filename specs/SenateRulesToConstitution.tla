---------------------- MODULE SenateRulesToConstitution ----------------------
(***************************************************************************)
(* SenateRules.tla read as Constitution.tla: the relation SenateRules'     *)
(* header promises, "every Pass here is a PassChamber for the Senate       *)
(* there". Neither module is edited. SenateRules is extended, and          *)
(* Constitution is instantiated as C with every constant and variable      *)
(* given as an expression over SenateRules' own. Checked by TLC here;      *)
(* proved in SenateRulesToConstitution_proof.tla.                          *)
(*                                                                         *)
(* THE MAPPING. Constitution's Senate, and everyone in it, is Senators.    *)
(* Its bills are SenateRules' bills and reconciliation bills. It has no    *)
(* House, no States, no offices and no amendments, and nobody is elected:  *)
(* every variable but bill keeps the value Constitution's Init gives it.   *)
(* A bill is Unintroduced until the Senate takes it up, and then Pending,  *)
(* originated in the Senate; the Senate is in its `passed` set exactly     *)
(* when its stage here is "Passed".                                        *)
(*                                                                         *)
(*   Proceed(m, n), m a bill    Introduce(m, "Senate")                     *)
(*   Pass(m), m a bill          PassChamber(m, "Senate", n) for some n:    *)
(*                              the refinement fixes no count. That n      *)
(*                              is support[m] is PassIsPassChamber,        *)
(*                              below, and needs the majority guard        *)
(*   every other step           no step of Constitution's (a stutter):     *)
(*                              cloture, the debate limit, a rejection, a  *)
(*                              change of threshold, and every step on a   *)
(*                              nomination                                 *)
(*                                                                         *)
(* PROPERTIES                                                              *)
(*   Refines            C!Spec: every behaviour of Spec, so read, is a     *)
(*                      behaviour of Constitution's. It HOLDS under every  *)
(*                      mutation, M_NO_MAJORITY among them, and that is    *)
(*                      the finding: Constitution's Next takes the count   *)
(*                      as "for some n" and records none, so a bill passed *)
(*                      here on a minority is still a PassChamber there,   *)
(*                      for some other count. Refinement into a module     *)
(*                      that does not record a vote says nothing about the *)
(*                      vote.                                              *)
(*   PassIsPassChamber  an action property: a Pass step on a bill is       *)
(*                      C!PassChamber for that bill, the Senate, and the   *)
(*                      support the bill has here. This is the header's    *)
(*                      sentence with its witness named. M_NO_MAJORITY     *)
(*                      must break it, and no other mutation may. The      *)
(*                      counterexample is a reconciliation bill: the one   *)
(*                      measure whose debate ends without a vote.          *)
(*   ConfirmIsConsentVote  an action property: a Pass step on a nomination *)
(*                      is carried by a majority of Constitution's Senate, *)
(*                      which is the vote Consent requires there. It HOLDS *)
(*                      under every mutation, M_NO_MAJORITY among them:    *)
(*                      debate on a nomination closes only by cloture, and *)
(*                      cloture takes at least a majority, so the majority *)
(*                      at passage is a second check of the same count.    *)
(*                      Only M_NO_MAJORITY and M_TIME_LIMIT together would *)
(*                      break it, and one mutation is in force at a time.  *)
(*                                                                         *)
(* WITNESSES, each to be VIOLATED, so that the mapping is not one that     *)
(* never moves:                                                            *)
(*   NeverIntroduced    some bill is Pending there                         *)
(*   NeverSenatePassed  the Senate is in some bill's `passed` set there    *)
(*   NeverMoves         some step here changes Constitution's state        *)
(*                                                                         *)
(* NOT SHOWN.                                                              *)
(*   Nominations. A confirmation should be Constitution's Consent, but     *)
(*   Consent needs a nominee, Nominate needs a President, Constitution's   *)
(*   Init has none, and no step here is an election. No function of this   *)
(*   module's state supplies the President, so a nomination's steps are    *)
(*   stutters and ConfirmIsConsentVote is the whole of what is said.       *)
(*   The House. With House = {} no bill passes it, so a bill is never      *)
(*   Presented: the mapping covers what the Senate does to a measure that  *)
(*   starts there, and nothing after. A bill that comes from the House is  *)
(*   not expressed, and neither is a revenue bill (RevenueBills = {}; one  *)
(*   could not originate in the Senate, Art. I s.7 cl.1).                  *)
(*   Constitution's mutations. C is the module as specified, Mut = "none". *)
(*   Liveness. Refines is a safety property; no fairness is mapped.        *)
(*                                                                         *)
(* CONSTANT added: NoOne, Constitution's vacancy marker, which SenateRules *)
(* has no use for. It is no Senator.                                       *)
(***************************************************************************)
EXTENDS SenateRules

CONSTANT NoOne      \* Constitution's vacancy marker

ASSUME NoOneIsNoSenator == NoOne \notin Senators

\* Constitution's bills: what Rule XXII calls a measure, less nominations.
SenateBills == Legislation \cup Reconciliations

\* A bill as Constitution records it.
BillAs(b) ==
  [status     |-> IF stage[b] = "Pending" THEN "Unintroduced" ELSE "Pending",
   origin     |-> IF stage[b] = "Pending" THEN "None" ELSE "Senate",
   passed     |-> IF stage[b] = "Passed" THEN {"Senate"} ELSE {},
   overridden |-> {},
   how        |-> "None"]

billBar == [b \in SenateBills |-> BillAs(b)]

C == INSTANCE Constitution WITH
       Mut                <- "none",
       Persons            <- Senators,
       House              <- {},
       Senate             <- Senators,
       Eligible           <- {},
       States             <- {},
       Bills              <- SenateBills,
       RevenueBills       <- {},
       Offices            <- {},
       Amendments         <- {},
       SuffrageAmendments <- {},
       NoOne              <- NoOne,
       bill               <- billBar,
       inSession          <- TRUE,
       president          <- NoOne,
       vicePresident      <- NoOne,
       terms              <- [p \in Senators |-> 0],
       vpNominee          <- NoOne,
       officer            <- [o \in {} |-> NoOne],
       nominee            <- [o \in {} |-> NoOne],
       recess             <- [o \in {} |-> FALSE],
       impeached          <- {},
       disqualified       <- {},
       amend              <- [a \in {} |-> [status |-> "None", route |-> "None",
                                            ratifications |-> 0]],
       shortOverride      <- FALSE,
       tenDayBreach       <- FALSE,
       shortConviction    <- FALSE,
       vpWithoutHouse     <- FALSE,
       recessWhileSitting <- FALSE

-----------------------------------------------------------------------------
(* Properties                                                              *)

Refines == C!Spec

PassIsPassChamber ==
  [][\A m \in SenateBills : Pass(m) => C!PassChamber(m, "Senate", support[m])]_vars

ConfirmIsConsentVote ==
  [][\A m \in Nominations : Pass(m) => C!Majority(support[m], Senators)]_vars

-----------------------------------------------------------------------------
(* Witnesses: each must be violated                                        *)

NeverIntroduced   == \A b \in SenateBills : billBar[b].status = "Unintroduced"
NeverSenatePassed == \A b \in SenateBills : billBar[b].passed = {}
NeverMoves        == [][UNCHANGED C!vars]_vars

=============================================================================
