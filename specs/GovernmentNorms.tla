-------------------------- MODULE GovernmentNorms --------------------------
(***************************************************************************)
(* Norms over the authority graph: what the law of Government.tla leaves   *)
(* to convention. The first, and the only one here, is compliance with the *)
(* courts.                                                                 *)
(*                                                                         *)
(* Government.tla is extended and not edited. In it a court that strikes   *)
(* a statutory edge takes the edge out of the graph, and an act fires only *)
(* an edge in the graph (Fire's guard OnGraph, which M_OFFEDGE removes).   *)
(* So in that module a ruling enforces itself: once Review has severed an  *)
(* edge no official can act on it. Nothing in the Constitution makes that  *)
(* so. A court has no force of its own (Federalist 78: neither sword nor   *)
(* purse); that officials stop acting on a provision a court has struck is *)
(* a practice. This module separates the two. The graph is still the law   *)
(* as the courts have declared it. Whether officials keep to it, for a     *)
(* provision a court has struck, is a norm that can be switched off.       *)
(*                                                                         *)
(* A NORM is a guard the law does not impose. Norms is the set in force.   *)
(* With a norm in Norms its guard holds; without it the act it forbids is  *)
(* possible, and the rows say which properties then fail. That is the      *)
(* mutation method of the other modules pointed the other way: a mutation  *)
(* removes a guard the law has, a norm is a guard the law lacks.           *)
(*                                                                         *)
(*   ComplyWithCourts   no official acts on a provision a court has        *)
(*                      struck. It binds whoever held the struck edge:     *)
(*                      Congress (an appointment after Buckley, a          *)
(*                      legislative veto after Chadha, a cut in a judge's  *)
(*                      pay after Will) and the President (for-cause       *)
(*                      removal after Seila Law; directing, and vesting    *)
(*                      executive power in, an officer Congress may remove *)
(*                      after Bowsher).                                    *)
(*                                                                         *)
(* STATE added to Government's:                                            *)
(*   struck   every edge a ruling has taken out of the graph. Append-only: *)
(*            it is the record of what courts have struck, and re-enacting *)
(*            an edge does not erase it.                                   *)
(*   defied   every struck edge an official has acted on while it was out  *)
(*            of the graph. Append-only; only Defy adds to it.             *)
(*                                                                         *)
(* ACTIONS. Every step of Government's Next is a step here, with struck    *)
(* and defied unchanged, except Review, which also records what its ruling *)
(* removed. One action is new:                                             *)
(*   Defy(e)  the holder of an edge that is struck and is not now in the   *)
(*            graph acts on it. Enabled only without ComplyWithCourts.     *)
(*            Like Government's Exercise it records the act and no effect  *)
(*            of it: what an unlawful appointment or removal then does is  *)
(*            not modelled.                                                *)
(*                                                                         *)
(* PROPERTIES, each local: one action could break it.                      *)
(*   NormTypeOK    the two sets are sets of edges, and defied is within    *)
(*                 struck                                                  *)
(*   RulingsBind   defied = {}: no official has acted on a struck          *)
(*                 provision. The norm's own property. It must HOLD with   *)
(*                 ComplyWithCourts and FAIL without it.                   *)
(*   RulingsAreRecorded  an action property: whatever a Review step takes  *)
(*                 out of the graph is in struck afterwards. Without it    *)
(*                 RulingsBind could hold for want of anything to defy.    *)
(* and every property of Government.tla, checked again here under both     *)
(* settings. The rows are the finding: which of Government's properties    *)
(* notice that rulings are ignored. ActsFollowEdges must (a defiant act is *)
(* off the graph), and with it EveryActIsAnEdge, its conjunction with      *)
(* ActsByHolders. The five doctrine properties and the liveness property   *)
(* UnconstitutionalEdgesAreStruck must not: each is a statement about the  *)
(* graph and about what courts uphold, so each holds of a government whose *)
(* officials ignore every ruling.                                          *)
(*                                                                         *)
(* A norm is not a mutation, and Mut keeps its meaning from Government.    *)
(* One combination is a row: under M_UPHOLD no court strikes anything, so  *)
(* RulingsBind holds even without the norm. Defiance needs a ruling.       *)
(*                                                                         *)
(* WITNESSES. Each must be VIOLATED: NeverStruck (a ruling removes an      *)
(* edge, under either setting), and without the norm one NeverDefied...    *)
(* for each kind of struck provision: AppointInferior, RemoveForCause,     *)
(* ExecutivePower, Direct, LegislativeVeto, DiminishPay.                   *)
(*                                                                         *)
(* LIVENESS. NormFairSpec is Government's FairSpec over this module's      *)
(* steps: litigants sue and courts decide, both weak. No fairness is put   *)
(* on Defy: nobody is obliged to defy a court.                             *)
(*                                                                         *)
(* ABSTRACTED. Contempt, mandamus and every other means a court has to     *)
(* enforce a ruling; the difference between a party to the case and        *)
(* everyone else the ruling's reasoning reaches (a struck edge is struck   *)
(* for all); and the effect of a defiant act. An edge that was struck,     *)
(* re-enacted and then repealed counts as struck: acting on it is recorded *)
(* as defiance, though it is the repeal that last took it out of the graph.*)
(***************************************************************************)
EXTENDS Government

CONSTANT Norms        \* the norms in force

AllNorms == {"ComplyWithCourts"}

ASSUME NormsAreKnown == Norms \subseteq AllNorms

VARIABLES
  struck,      \* edges a ruling has taken out of the graph
  defied       \* struck edges an official has acted on while out of the graph

normVars == <<vars, struck, defied>>

NormTypeOK ==
  /\ TypeOK
  /\ struck \subseteq EdgeType
  /\ defied \subseteq struck

NormInit == Init /\ struck = {} /\ defied = {}

\* A norm's guard: required while the norm is in force, and by nothing else.
Abides(n, guard) == n \in Norms => guard

-----------------------------------------------------------------------------
(* The law's steps, with the record of what courts strike                  *)

\* What the ruling on e takes out of the graph. For most doctrines that is
\* e; for Bowsher it is the officer's executive power and the President's
\* direction, and e (Congress's removal) stays.
RemovedBy(e) == edges \ Ruling(e)

NormReview(e) ==
  /\ Review(e)
  /\ struck' = struck \cup RemovedBy(e)
  /\ UNCHANGED defied

NormSue(e) == Sue(e) /\ UNCHANGED <<struck, defied>>

\* Every other step of Government's Next. The last conjunct is read with
\* every primed variable already given a value by Next.
OtherLawStep ==
  /\ Next
  /\ UNCHANGED <<struck, defied>>
  /\ ~(\E e \in challenged : Review(e))

-----------------------------------------------------------------------------
(* The act the norm forbids                                                *)

\* The holder of a struck edge acts on it as if the ruling had not been
\* made. The law gives no way to do this: the edge is not in the graph. The
\* only guard that stops it is the norm's, and it is FALSE: the norm forbids
\* the act outright.
Defy(e) ==
  /\ e \in struck
  /\ e \notin edges                       \* not re-enacted: it is off the graph
  /\ e.to \in LiveNodes                   \* the body it reaches still exists
  /\ Active(e.from)                       \* someone holds the office that acts
  /\ Abides("ComplyWithCourts", FALSE)
  /\ last' = e
  /\ stray' = stray \cup {"OffGraph"}
  /\ defied' = defied \cup {e}
  /\ UNCHANGED <<graphVars, officeVars, lawVars, amendment, breaches, struck>>

-----------------------------------------------------------------------------
NormNext ==
  \/ \E e \in challenged : NormReview(e)
  \/ OtherLawStep
  \/ \E e \in struck : Defy(e)

NormSpec == NormInit /\ [][NormNext]_normVars

\* Government's fairness, over this module's steps.
NormLitigantsSue == \A e \in Challengeable : WF_normVars(NormSue(e))
NormCourtsDecide == \A e \in Challengeable : WF_normVars(NormReview(e))

NormFairSpec == NormSpec /\ NormLitigantsSue /\ NormCourtsDecide

-----------------------------------------------------------------------------
(* The norm's property                                                     *)

RulingsBind == defied = {}

RulingsAreRecorded ==
  [][(\E e \in challenged : Review(e)) => (edges \ edges') \subseteq struck']_normVars

-----------------------------------------------------------------------------
(* Witnesses: each must be VIOLATED                                        *)

NeverStruck == struck = {}

DefiedLabels == {e.label : e \in defied}

NeverDefiedAppointInferior == "AppointInferior" \notin DefiedLabels   \* Buckley
NeverDefiedRemoveForCause  == "RemoveForCause" \notin DefiedLabels    \* Seila Law
NeverDefiedExecutivePower  == "ExecutivePower" \notin DefiedLabels    \* Bowsher
NeverDefiedDirect          == "Direct" \notin DefiedLabels            \* Bowsher
NeverDefiedLegislativeVeto == "LegislativeVeto" \notin DefiedLabels   \* Chadha
NeverDefiedDiminishPay     == "DiminishPay" \notin DefiedLabels       \* Will

-----------------------------------------------------------------------------
(* Bounds for TLC (named in rows/GovernmentNorms-rows.txt)                 *)

\* Government's VIEW, with the two sets added: states that differ only in
\* `last` are identified.
NormUnrecorded == <<Unrecorded, struck, defied>>

=============================================================================
