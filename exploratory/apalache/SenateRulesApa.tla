--------------------------- MODULE SenateRulesApa ---------------------------
(***************************************************************************)
(* Exploratory wrapper for checking SenateRules.tla's liveness rows with   *)
(* Apalache (tried with 0.63.0). Not cited by any results file. See        *)
(* README.md beside it for what was run and what came back.                *)
(***************************************************************************)
EXTENDS Naturals, FiniteSets

CONSTANTS
  \* @type: Str;
  Mut,
  \* @type: Set(Str);
  Senators,
  \* @type: Set(Str);
  Legislation,
  \* @type: Set(Str);
  Nominations,
  \* @type: Set(Str);
  Reconciliations

VARIABLES
  \* @type: Str -> Str;
  stage,
  \* @type: Str -> Int;
  support,
  \* @type: Str -> Str;
  cloture,
  \* @type: Str -> Str;
  changedBy,
  \* @type: Bool;
  shortCloture,
  \* @type: Bool;
  debateCut,
  \* @type: Bool;
  minorityPassage,
  \* @type: Bool;
  shortRulesChange

INSTANCE SenateRules

Base ==
  /\ Senators = {"s1", "s2", "s3", "s4", "s5", "s6", "s7"}
  /\ Legislation = {"law"} /\ Nominations = {"nom"} /\ Reconciliations = {"rec"}
CNone == Base /\ Mut = "none"
CPQ   == Base /\ Mut = "M_PREVIOUS_QUESTION"
CTime == Base /\ Mut = "M_TIME_LIMIT"

NextStutter == Next \/ UNCHANGED vars

(* ---- Fairness by hand: Apalache 0.63.0 does not handle WF/SF/ENABLED ---- *)
\* ENABLED <<A(m)>>_vars for each fair action: its guard (every step of it
\* changes vars). Each of these actions disables itself, so
\*   WF_vars(A(m))  <=>  []<>~ENABLED <<A(m)>>_vars.
EnCloture(m) == stage[m] = "Debate" /\ m \notin Reconciliations /\ ClotureCarries(m)
EnExpire(m)  == stage[m] = "Debate" /\ TimeLimited(m)
EnPass(m)    == stage[m] = "Closed" /\ PassCarries(m)
EnNuclear(m) == /\ stage[m] = "Debate" /\ m \notin Reconciliations
                /\ cloture[Kind(m)] = "ThreeFifths" /\ Majority(support[m])

\* What TLC checks, to tie the hand-written guards to the module's actions.
EnMatches == \A m \in Measures :
  /\ EnCloture(m) = ENABLED <<InvokeCloture(m)>>_vars
  /\ EnExpire(m)  = ENABLED <<DebateExpires(m)>>_vars
  /\ EnPass(m)    = ENABLED <<Pass(m)>>_vars
  /\ EnNuclear(m) = ENABLED <<Nuclear(m)>>_vars
SelfDisabling == [][\A m \in Measures :
  /\ InvokeCloture(m) => ~EnCloture(m)'
  /\ DebateExpires(m) => ~EnExpire(m)'
  /\ Pass(m)          => ~EnPass(m)'
  /\ Nuclear(m)       => ~EnNuclear(m)']_vars
\* The agreement of the two forms, stated but checked by neither tool: TLC
\* 2.19 "cannot handle the temporal formula" (see FairnessAgrees, UnrollAgrees).
HFloorVotes == \A m \in Measures : []<>~EnCloture(m) /\ []<>~EnPass(m)
HClockRuns  == \A m \in Measures : []<>~EnExpire(m)
HNuclear    == \A m \in Measures : []<>~EnNuclear(m)
FairnessAgrees == /\ FloorVotes <=> HFloorVotes
                  /\ ClockRuns <=> HClockRuns
                  /\ MajorityGoesNuclear <=> HNuclear

\* The liveness rows, as one temporal formula each (Apalache takes no fair
\* Spec), and with the quantifier over measures written out: 0.63.0 rejects a
\* temporal operator under \A m ("SubstRule: Variable m is not assigned").
UFloor(m)   == []<>~EnCloture(m) /\ []<>~EnPass(m)
UClock(m)   == []<>~EnExpire(m)
UNuke(m)    == []<>~EnNuclear(m)
UPrevail(m) == Backed(m) ~> (stage[m] = "Passed")
UFloorVotes == UFloor("law") /\ UFloor("nom") /\ UFloor("rec")
UClockRuns  == UClock("law") /\ UClock("nom") /\ UClock("rec")
UNuclear    == UNuke("law") /\ UNuke("nom") /\ UNuke("rec")
UMajorityPrevails == UPrevail("law") /\ UPrevail("nom") /\ UPrevail("rec")
UReconciliationPrevails == UPrevail("rec")
UnrollAgrees == /\ HFloorVotes <=> UFloorVotes
                /\ HClockRuns <=> UClockRuns
                /\ HNuclear <=> UNuclear
                /\ MajorityPrevails <=> UMajorityPrevails
                /\ ReconciliationPrevails <=> UReconciliationPrevails

A_FairMajority       == (UFloorVotes /\ UClockRuns) => UMajorityPrevails
A_NuclearMajority    == (UFloorVotes /\ UClockRuns /\ UNuclear) => UMajorityPrevails
A_FairReconcile      == (UFloorVotes /\ UClockRuns) => UReconciliationPrevails
A_NoClockReconcile   == UFloorVotes => UReconciliationPrevails
A_FairNoBehaviour    == (UFloorVotes /\ UClockRuns) => NoBehaviour
A_NuclearNoBehaviour == (UFloorVotes /\ UClockRuns /\ UNuclear) => NoBehaviour

\* One bill only: at most 5 steps change vars (3 for the bill, 2 thresholds).
One == /\ Senators = {"s1", "s2", "s3", "s4", "s5", "s6", "s7"}
       /\ Legislation = {"law"} /\ Nominations = {} /\ Reconciliations = {}
C1None == One /\ Mut = "none"
C1PQ   == One /\ Mut = "M_PREVIOUS_QUESTION"
C1Time == One /\ Mut = "M_TIME_LIMIT"
A1_FairMajority    == (UFloor("law") /\ UClock("law")) => UPrevail("law")
A1_NuclearMajority == (UFloor("law") /\ UClock("law") /\ UNuke("law")) => UPrevail("law")

\* The module's own properties, fairness as written there. Apalache 0.63.0
\* refuses these: "Handling fairness is not supported yet!"
FairMajority    == (FloorVotes /\ ClockRuns) => MajorityPrevails
NuclearMajority == (FloorVotes /\ ClockRuns /\ MajorityGoesNuclear) => MajorityPrevails
=============================================================================
