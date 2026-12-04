----------------------- MODULE GovernmentNorms_proof -----------------------
(***************************************************************************)
(* Proofs for GovernmentNorms.tla. Nothing in that module or in            *)
(* Government.tla is edited; Government_proof.tla is extended for its      *)
(* lemmas and theorems, which this module cites and does not prove again.  *)
(*                                                                         *)
(* A norm is a hypothesis, as a mutation is in the other proof modules:    *)
(* a theorem that needs ComplyWithCourts assumes it is in Norms, and a     *)
(* theorem that does not, holds with the norm and without it.              *)
(*                                                                         *)
(* WITH THE NORM                                                           *)
(*   NormRefinesLaw     NormSpec => Spec: every step is a step of          *)
(*                      Government's Next or a stutter of its variables,   *)
(*                      because Defy is disabled. Every theorem of         *)
(*                      Government_proof.tla of the form Spec => F is      *)
(*                      therefore a theorem NormSpec => F.                 *)
(*   NormSafeAlways     the instance for Government's SafeAlways           *)
(*   RulingsBindAlways  no official acts on a struck provision             *)
(*                                                                         *)
(* WITH THE NORM AND WITHOUT IT                                            *)
(*   NormTypeOKAlways        the type invariant                            *)
(*   RulingsAreRecordedHolds whatever a Review step removes is in struck   *)
(*   NormTextChangesOnlyByArticleV  Government's action property on the    *)
(*                      text: a law step by its lemma there, and Defy      *)
(*                      leaves the graph alone                             *)
(*   NormStatutesChangeOnlyByLawOrCourt  the same, for its statutes        *)
(*   SafeWithoutTheNorm      under Mut = "none", every conjunct of         *)
(*                      Government_proof's LocalSafety except              *)
(*                      ActsFollowEdges, whatever Norms is. Each conjunct  *)
(*                      is first a theorem of its own (Norm...), under the *)
(*                      mutations Government_proof.tla names for it. This  *)
(*                      is the proof of the finding the rows report: a     *)
(*                      government whose officials ignore every ruling     *)
(*                      still satisfies each doctrine property, because    *)
(*                      the property is over what courts uphold.           *)
(*                                                                         *)
(* The proofs without the norm rest on one frame fact, DefyFrame: Defy     *)
(* changes last, stray and defied and nothing else. Shape, the inductive   *)
(* invariant of Government_proof.tla, reads last and stray only through    *)
(* TypeOK, so it survives a Defy step (DefyShape). FlagInv does not: its   *)
(* first conjunct is ActsFollowEdges. LawFlagInv is FlagInv without that   *)
(* conjunct, and NextLawFlags is the proof of NextFlags run on it.         *)
(*                                                                         *)
(* NOT PROVED HERE. That RulingsBind, ActsFollowEdges and EveryActIsAnEdge *)
(* fail without the norm is TLC's counterexample, in                       *)
(* results/GovernmentNorms-results-*.txt; WithoutTheNorm says which guard  *)
(* is gone. Liveness is checked by TLC under both settings and not proved  *)
(* here.                                                                   *)
(***************************************************************************)
EXTENDS GovernmentNorms, Government_proof

-----------------------------------------------------------------------------
(* What a step is                                                          *)

\* Defy touches the record of the act and nothing else.
LEMMA DefyFrame ==
  ASSUME NEW e, Defy(e)
  PROVE  /\ UNCHANGED <<edges, live, challenged, seated, nominated, trial, bill, inSession,
                        amendment, breaches, struck>>
         /\ last' = e
         /\ stray' = stray \cup {"OffGraph"}
         /\ defied' = defied \cup {e}
         /\ e \in struck
BY DEF Defy, graphVars, officeVars, lawVars

\* A step is a step of the law, or an act of defiance.
LEMMA NormStepCases ==
  ASSUME [NormNext]_normVars
  PROVE  \/ [Next]_vars
         \/ \E e \in struck : Defy(e)
<1>1. ASSUME NEW e \in challenged, NormReview(e) PROVE Next
  BY <1>1 DEF NormReview, Next
<1>2. CASE OtherLawStep
  BY <1>2 DEF OtherLawStep
<1>3. CASE UNCHANGED normVars
  BY <1>3 DEF normVars
<1> QED
  BY <1>1, <1>2, <1>3 DEF NormNext

\* With the norm, Defy is disabled.
LEMMA NormForbidsDefy ==
  ASSUME "ComplyWithCourts" \in Norms, NEW e, Defy(e)
  PROVE  FALSE
BY DEF Defy, Abides

-----------------------------------------------------------------------------
(* With the norm: the law's theorems carry over                            *)

THEOREM NormRefinesLaw ==
  ASSUME "ComplyWithCourts" \in Norms PROVE NormSpec => Spec
<1>1. NormInit => Init
  BY DEF NormInit
<1>2. [NormNext]_normVars => [Next]_vars
  BY NormStepCases, NormForbidsDefy
<1> QED
  BY <1>1, <1>2, PTL DEF NormSpec, Spec

THEOREM NormSafeAlways ==
  ASSUME Mut = "none", "ComplyWithCourts" \in Norms PROVE NormSpec => []LocalSafety
<1>1. NormSpec => Spec
  BY NormRefinesLaw
<1>2. Spec => []LocalSafety
  BY SafeAlways
<1> QED
  BY <1>1, <1>2

-----------------------------------------------------------------------------
(* The type invariant, with the norm and without it                        *)

NormTypeInv == TypeInv /\ struck \subseteq EdgeType /\ defied \subseteq struck

LEMMA InitNormTypeInv == NormInit => NormTypeInv
BY InitTypeInv DEF NormInit, NormTypeInv

LEMMA DefyTypeInv ==
  ASSUME NormTypeInv, NEW e \in struck, Defy(e)
  PROVE  NormTypeInv'
<1>1. e \in EdgeType
  BY DEF NormTypeInv
<1> QED
  BY <1>1, DefyFrame DEF NormTypeInv, TypeInv, TypeOK, BillIsReal

LEMMA NextNormTypeInv == NormTypeInv /\ [NormNext]_normVars => NormTypeInv'
<1> SUFFICES ASSUME NormTypeInv, [NormNext]_normVars PROVE NormTypeInv'
  OBVIOUS
<1>0. TypeInv /\ TypeOK /\ edges \subseteq EdgeType
  BY DEF NormTypeInv, TypeInv, TypeOK
<1>1. ASSUME NEW e \in challenged, NormReview(e) PROVE NormTypeInv'
  <2>1. TypeInv'
    BY <1>0, <1>1, NextTypeInv DEF NormReview, Next
  <2>2. struck' = struck \cup (edges \ Ruling(e)) /\ defied' = defied
    BY <1>1 DEF NormReview, RemovedBy
  <2> QED
    BY <1>0, <2>1, <2>2 DEF NormTypeInv
<1>2. CASE OtherLawStep
  <2>1. TypeInv'
    BY <1>0, <1>2, NextTypeInv DEF OtherLawStep
  <2> QED
    BY <1>2, <2>1 DEF OtherLawStep, NormTypeInv
<1>3. ASSUME NEW e \in struck, Defy(e) PROVE NormTypeInv'
  BY <1>3, DefyTypeInv
<1>4. CASE UNCHANGED normVars
  <2>1. TypeInv'
    BY <1>0, <1>4, NextTypeInv DEF normVars
  <2> QED
    BY <1>4, <2>1 DEF normVars, NormTypeInv
<1> QED
  BY <1>1, <1>2, <1>3, <1>4 DEF NormNext

LEMMA NormTypeInvAlways == NormSpec => []NormTypeInv
<1>1. NormTypeInv /\ [NormNext]_normVars => NormTypeInv'
  BY NextNormTypeInv
<1> QED
  BY InitNormTypeInv, <1>1, PTL DEF NormSpec

THEOREM NormTypeOKAlways == NormSpec => []NormTypeOK
<1>1. NormTypeInv => NormTypeOK
  BY DEF NormTypeInv, NormTypeOK, TypeInv
<1> QED
  BY NormTypeInvAlways, <1>1, PTL

-----------------------------------------------------------------------------
(* The norm's property                                                     *)

LEMMA NextRulingsBind ==
  ASSUME "ComplyWithCourts" \in Norms, RulingsBind, [NormNext]_normVars
  PROVE  RulingsBind'
<1>1. ASSUME NEW e \in challenged, NormReview(e) PROVE RulingsBind'
  BY <1>1 DEF NormReview, RulingsBind
<1>2. CASE OtherLawStep
  BY <1>2 DEF OtherLawStep, RulingsBind
<1>3. ASSUME NEW e \in struck, Defy(e) PROVE RulingsBind'
  BY <1>3, NormForbidsDefy
<1>4. CASE UNCHANGED normVars
  BY <1>4 DEF normVars, RulingsBind
<1> QED
  BY <1>1, <1>2, <1>3, <1>4 DEF NormNext

THEOREM RulingsBindAlways ==
  ASSUME "ComplyWithCourts" \in Norms PROVE NormSpec => []RulingsBind
<1>1. NormInit => RulingsBind
  BY DEF NormInit, RulingsBind
<1>2. RulingsBind /\ [NormNext]_normVars => RulingsBind'
  BY NextRulingsBind
<1> QED
  BY <1>1, <1>2, PTL DEF NormSpec

-----------------------------------------------------------------------------
(* Rulings are recorded, with the norm and without it                      *)

LEMMA RecordStep ==
  ASSUME [NormNext]_normVars
  PROVE  [(\E e \in challenged : Review(e)) => (edges \ edges') \subseteq struck']_normVars
<1>1. ASSUME NEW e \in challenged, NormReview(e) PROVE (edges \ edges') \subseteq struck'
  BY <1>1 DEF NormReview, RemovedBy, Review
<1>2. CASE OtherLawStep
  BY <1>2 DEF OtherLawStep
<1>3. ASSUME NEW e \in struck, Defy(e) PROVE (edges \ edges') \subseteq struck'
  BY <1>3, DefyFrame
<1>4. CASE UNCHANGED normVars
  BY <1>4
<1> QED
  BY <1>1, <1>2, <1>3, <1>4 DEF NormNext

THEOREM RulingsAreRecordedHolds == NormSpec => RulingsAreRecorded
<1>1. [NormNext]_normVars =>
        [(\E e \in challenged : Review(e)) => (edges \ edges') \subseteq struck']_normVars
  BY RecordStep
<1> QED
  BY <1>1, PTL DEF NormSpec, RulingsAreRecorded

-----------------------------------------------------------------------------
(* Without the norm: Government's invariants survive an act of defiance    *)

\* Shape reads last and stray only through TypeOK.
LEMMA DefyShape ==
  ASSUME Shape, NormTypeInv, NEW e \in struck, Defy(e)
  PROVE  Shape'
<1>1. TypeInv'
  BY DefyTypeInv DEF NormTypeInv
<1>2. UNCHANGED <<edges, live, challenged, amendment>>
  BY DefyFrame
<1>3. TextFollowsArticleV'
  BY <1>2 DEF Shape, TextFollowsArticleV
<1>4. StatutesShaped' /\ CasesOnStatutes' /\ BodiesCreated'
  BY <1>2 DEF Shape, StatutesShaped, CasesOnStatutes, BodiesCreated
<1> QED
  BY <1>1, <1>3, <1>4 DEF Shape

NormShape == Shape /\ NormTypeInv

LEMMA NextNormShape == NormShape /\ [NormNext]_normVars => NormShape'
<1> SUFFICES ASSUME NormShape, [NormNext]_normVars PROVE NormShape'
  OBVIOUS
<1>1. NormTypeInv'
  BY NextNormTypeInv DEF NormShape
<1>2. CASE [Next]_vars
  BY <1>1, <1>2, NextShape DEF NormShape
<1>3. ASSUME NEW e \in struck, Defy(e) PROVE NormShape'
  BY <1>1, <1>3, DefyShape DEF NormShape
<1> QED
  BY <1>2, <1>3, NormStepCases

LEMMA NormShapeAlways == NormSpec => []NormShape
<1>1. NormInit => NormShape
  BY InitShape, InitNormTypeInv DEF NormInit, NormShape
<1>2. NormShape /\ [NormNext]_normVars => NormShape'
  BY NextNormShape
<1> QED
  BY <1>1, <1>2, PTL DEF NormSpec

LEMMA ShapeAlwaysNorm == NormSpec => []Shape
<1>1. NormShape => Shape
  BY DEF NormShape
<1> QED
  BY NormShapeAlways, <1>1, PTL

\* Government_proof's FlagInv without its first conjunct, the one an act of
\* defiance breaks. The proof of its step is NextFlags's, on this invariant,
\* with FireStray cited once, in <1>0.
LawFlagInv ==
  /\ Mut # "M_INACTIVE" => "Vacant" \notin stray
  /\ Mut # "M_OFFEDGE"  => "GoodBehaviour" \notin breaches
  /\ Mut # "M_NOPOCKET" => "PocketVeto" \notin breaches
  /\ \A d \in Doctrines : (Mut # "M_UPHOLD" /\ InForce(d)) => d \notin breaches

LEMMA NextLawFlags ==
  ASSUME TypeOK, StatutesShaped, LawFlagInv, [Next]_vars
  PROVE  LawFlagInv'
\* The one place the Vacant conjunct meets its guard: Held, which M_INACTIVE removes.
<1>0. ASSUME NEW f, Fire(f)
      PROVE  Mut # "M_INACTIVE" => ("Vacant" \in stray' => "Vacant" \in stray)
  BY <1>0, FireStray
<1>1. CASE UNCHANGED <<stray, breaches>>
  BY <1>1 DEF LawFlagInv
<1>2. CASE (\E e : Fire(e)) /\ UNCHANGED breaches
  BY <1>2, <1>0 DEF LawFlagInv
<1>3. ASSUME NEW op \in Ops, Pass(op) PROVE LawFlagInv'
  BY <1>3, <1>2 DEF Pass
<1>4. CASE Sign \/ Override \/ Veto \/ PocketVeto \/ Adjourn \/ Convene \/ ConveneByPresident
           \/ ElectPresident \/ ContingentElection \/ ElectVicePresident
           \/ ContingentElectionVP \/ Succeed \/ NominateVP \/ ConfirmVP \/ RejectVP
           \/ Convict \/ Acquit
  BY <1>4, <1>2 DEF Sign, Override, Veto, PocketVeto, Adjourn, Convene, ConveneByPresident,
                    ElectPresident, ContingentElection, ElectVicePresident,
                    ContingentElectionVP, Succeed, NominateVP, ConfirmVP, RejectVP,
                    Convict, Acquit
<1>5. CASE BillFails \/ VicePresidentLeaves \/ PresidentLeaves
  BY <1>5, <1>1 DEF BillFails, VicePresidentLeaves, PresidentLeaves
<1>6. CASE Lapse
  <2>1. Fire(Txt("Congress", "Executive", "Control", "Presentment"))
    BY <1>6 DEF Lapse
  <2>2. Mut # "M_NOPOCKET" => breaches' = breaches
    BY <1>6 DEF Lapse, CanReturn
  <2>3. breaches' \subseteq breaches \cup {"PocketVeto"}
    BY <1>6 DEF Lapse
  <2> QED
    BY <2>1, <2>2, <2>3, <1>0 DEF LawFlagInv, Doctrines
<1>7. ASSUME NEW n \in Agencies \cup Courts,
             Nominate(n) \/ Consent(n) \/ Reject(n) \/ Remove(n) \/ Resign(n)
      PROVE  LawFlagInv'
  <2>1. CASE Nominate(n) \/ Consent(n) \/ Reject(n)
    BY <2>1, <1>2 DEF Nominate, Consent, Reject
  <2>2. CASE Resign(n)
    BY <2>2, <1>1 DEF Resign
  <2>3. CASE Remove(n)
    <3>1. PICK e \in RemovalEdges(n) : Fire(e)
      BY <2>3 DEF Remove
    <3>2. Mut # "M_OFFEDGE" => breaches' = breaches
      BY <2>3, <3>1, NoJudgeRemoval DEF Remove
    <3>3. breaches' \subseteq breaches \cup {"GoodBehaviour"}
      BY <2>3 DEF Remove
    <3> QED
      BY <3>1, <3>2, <3>3, <1>0 DEF LawFlagInv, Doctrines
  <2> QED
    BY <1>7, <2>1, <2>2, <2>3
<1>8. ASSUME NEW n \in Offices \cup {"Judiciary"}, Impeach(n) PROVE LawFlagInv'
  BY <1>8, <1>2 DEF Impeach
<1>9. ASSUME NEW e \in edges, Sue(e) \/ Exercise(e) PROVE LawFlagInv'
  BY <1>9, <1>2 DEF Sue, Exercise
<1>10. ASSUME NEW e \in challenged, Review(e) PROVE LawFlagInv'
  <2>1. Fire(Txt("Judiciary", "Congress", "Control", "Review"))
    BY <1>10 DEF Review
  <2>2. breaches' = IF Strikes(e) THEN breaches ELSE breaches \cup ViolatedBy(e)
    BY <1>10 DEF Review
  <2>3. \A d \in Doctrines : (Mut # "M_UPHOLD" /\ InForce(d)) => (d \in breaches' => d \in breaches)
    BY <2>2, UpheldIsLawful
  <2>4. ViolatedBy(e) \subseteq Doctrines
    BY DEF ViolatedBy
  <2> QED
    BY <2>1, <2>2, <2>3, <2>4, <1>0 DEF LawFlagInv, Doctrines
<1>11. ASSUME NEW x \in AmendIds, Propose(x) \/ Ratify(x) PROVE LawFlagInv'
  BY <1>11, <1>2 DEF Propose, Ratify
<1> QED
  BY <1>1, <1>3, <1>4, <1>5, <1>6, <1>7, <1>8, <1>9, <1>10, <1>11 DEF Next, vars

LEMMA DefyLawFlags ==
  ASSUME LawFlagInv, NEW e \in struck, Defy(e)
  PROVE  LawFlagInv'
BY DefyFrame DEF LawFlagInv

LEMMA LawFlagsAlways == NormSpec => [](NormShape /\ LawFlagInv)
<1>1. NormInit => LawFlagInv
  BY DEF NormInit, Init, LawFlagInv
<1>2. NormShape /\ LawFlagInv /\ [NormNext]_normVars => LawFlagInv'
  <2> SUFFICES ASSUME NormShape, LawFlagInv, [NormNext]_normVars PROVE LawFlagInv'
    OBVIOUS
  <2>1. TypeOK /\ StatutesShaped
    BY DEF NormShape, Shape, TypeInv
  <2>2. CASE [Next]_vars
    BY <2>1, <2>2, NextLawFlags
  <2>3. ASSUME NEW e \in struck, Defy(e) PROVE LawFlagInv'
    BY <2>3, DefyLawFlags
  <2> QED
    BY <2>2, <2>3, NormStepCases
<1>3. NormShape /\ LawFlagInv /\ [NormNext]_normVars => (NormShape /\ LawFlagInv)'
  BY <1>2, NextNormShape
<1>4. NormInit => NormShape
  BY InitShape, InitNormTypeInv DEF NormInit, NormShape
<1> QED
  BY <1>1, <1>3, <1>4, PTL DEF NormSpec

\* The three invariants with a step lemma of their own.
LEMMA DefyLiveInv ==
  ASSUME LiveInv, NEW e \in struck, Defy(e)
  PROVE  LiveInv'
BY DefyFrame DEF LiveInv, StatutesToLive, BillApplies, Precondition

LEMMA DefyOffices ==
  ASSUME OfficesAreLive, NEW e \in struck, Defy(e)
  PROVE  OfficesAreLive'
BY DefyFrame DEF OfficesAreLive

LEMMA DefyRemovable ==
  ASSUME ExecutorsAreRemovable, NEW e \in struck, Defy(e)
  PROVE  ExecutorsAreRemovable'
BY DefyFrame DEF ExecutorsAreRemovable, ExecPower

-----------------------------------------------------------------------------
(* Without the norm: the theorems. Each holds whatever Norms is, under the *)
(* mutations Government_proof.tla names for it.                            *)

THEOREM NormTextFollowsArticleV == NormSpec => []TextFollowsArticleV
<1>1. Shape => TextFollowsArticleV
  BY DEF Shape
<1> QED
  BY ShapeAlwaysNorm, <1>1, PTL

THEOREM NormEdgesConnectLiveNodes ==
  ASSUME Mut # "M_APPLICABLE" PROVE NormSpec => []EdgesConnectLiveNodes
<1>1. NormShape /\ LiveInv /\ [NormNext]_normVars => (NormShape /\ LiveInv)'
  <2> SUFFICES ASSUME NormShape, LiveInv, [NormNext]_normVars PROVE (NormShape /\ LiveInv)'
    OBVIOUS
  <2>1. NormShape'
    BY NextNormShape
  <2>2. CASE [Next]_vars
    BY <2>1, <2>2, NextLiveInv DEF NormShape
  <2>3. ASSUME NEW e \in struck, Defy(e) PROVE LiveInv'
    BY <2>3, DefyLiveInv
  <2> QED
    BY <2>1, <2>2, <2>3, NormStepCases
<1>2. NormInit => NormShape /\ LiveInv
  BY InitShape, InitNormTypeInv, InitLiveInv DEF NormInit, NormShape
<1>3. NormShape /\ LiveInv => EdgesConnectLiveNodes
  BY LiveConnects DEF NormShape
<1> QED
  BY <1>1, <1>2, <1>3, PTL DEF NormSpec

THEOREM NormOfficesAreLive ==
  ASSUME Mut # "M_NOSTUART" PROVE NormSpec => []OfficesAreLive
<1>1. NormShape /\ OfficesAreLive /\ [NormNext]_normVars => (NormShape /\ OfficesAreLive)'
  <2> SUFFICES ASSUME NormShape, OfficesAreLive, [NormNext]_normVars
               PROVE  (NormShape /\ OfficesAreLive)'
    OBVIOUS
  <2>1. NormShape'
    BY NextNormShape
  <2>2. CASE [Next]_vars
    BY <2>1, <2>2, NextOffices DEF NormShape, Shape
  <2>3. ASSUME NEW e \in struck, Defy(e) PROVE OfficesAreLive'
    BY <2>3, DefyOffices
  <2> QED
    BY <2>1, <2>2, <2>3, NormStepCases
<1>2. NormInit => NormShape /\ OfficesAreLive
  BY InitShape, InitNormTypeInv, InitOffices DEF NormInit, NormShape
<1> QED
  BY <1>1, <1>2, PTL DEF NormSpec

THEOREM NormArticleVStands ==
  ASSUME Mut # "M_NO_ARTV" PROVE NormSpec => []ArticleVStands
<1>1. Shape => ArticleVStands
  BY ShapeArticleV
<1> QED
  BY ShapeAlwaysNorm, <1>1, PTL

THEOREM NormConstitutionWritten ==
  ASSUME Mut # "M_CONGRESS_AMENDS" PROVE NormSpec => []ConstitutionWrittenByPeopleAndStates
<1>1. Shape => ConstitutionWrittenByPeopleAndStates
  BY ShapeWriters
<1> QED
  BY ShapeAlwaysNorm, <1>1, PTL

THEOREM NormGrantFollowsChainExceptXXV ==
  ASSUME Mut # "M_CONGRESS_AMENDS" PROVE NormSpec => []GrantFollowsChainExceptXXV
<1>1. Shape => GrantFollowsChainExceptXXV
  BY ShapeRanked
<1> QED
  BY ShapeAlwaysNorm, <1>1, PTL

THEOREM NormOnlyStatutesOverstep == NormSpec => []OnlyStatutesOverstep
BY ShapeAlwaysNorm, ShapeOverstep, PTL

THEOREM NormNominationLoopIffXXV == NormSpec => []NominationLoopIffXXV
BY ShapeAlwaysNorm, ShapeNominationLoop, PTL

THEOREM NormEveryBodyIsCreatedByLaw == NormSpec => []EveryBodyIsCreatedByLaw
BY ShapeAlwaysNorm, ShapeCreatedByLaw, PTL

THEOREM NormNamedPathsFromPeople == NormSpec => []NamedPathsFromPeople
BY ShapeAlwaysNorm, ShapeNamedPaths, PTL

THEOREM NormPeoplePowerGoesThroughConstitution ==
  NormSpec => []PeoplePowerGoesThroughConstitution
BY ShapeAlwaysNorm, ShapePeopleDoor, PTL

THEOREM NormMutualChecks == NormSpec => []MutualChecks
BY ShapeAlwaysNorm, ShapeMutualChecks, PTL

THEOREM NormLegislativePrimacy == NormSpec => []LegislativePrimacy
BY ShapeAlwaysNorm, ShapePrimacy, PTL

THEOREM NormExecutorsAreRemovable ==
  ASSUME Mut # "M_SEVER_PLAIN" PROVE NormSpec => []ExecutorsAreRemovable
<1>1. NormShape /\ ExecutorsAreRemovable /\ [NormNext]_normVars
        => (NormShape /\ ExecutorsAreRemovable)'
  <2> SUFFICES ASSUME NormShape, ExecutorsAreRemovable, [NormNext]_normVars
               PROVE  (NormShape /\ ExecutorsAreRemovable)'
    OBVIOUS
  <2>1. NormShape'
    BY NextNormShape
  <2>2. CASE [Next]_vars
    BY <2>1, <2>2, NextRemovable DEF NormShape
  <2>3. ASSUME NEW e \in struck, Defy(e) PROVE ExecutorsAreRemovable'
    BY <2>3, DefyRemovable
  <2> QED
    BY <2>1, <2>2, <2>3, NormStepCases
<1>2. NormInit => NormShape /\ ExecutorsAreRemovable
  BY InitShape, InitNormTypeInv, InitRemovable DEF NormInit, NormShape
<1> QED
  BY <1>1, <1>2, PTL DEF NormSpec

THEOREM NormBuckleyHonoured ==
  ASSUME Mut # "M_UPHOLD", Mut # "M_PREBUCKLEY" PROVE NormSpec => []BuckleyHonoured
<1>1. NormShape /\ LawFlagInv => BuckleyHonoured
  BY DEF LawFlagInv, BuckleyHonoured, InForce, Doctrines
<1> QED
  BY LawFlagsAlways, <1>1, PTL

THEOREM NormSeilaLawHonoured ==
  ASSUME Mut # "M_UPHOLD", Mut # "M_HUMPHREY" PROVE NormSpec => []SeilaLawHonoured
<1>1. NormShape /\ LawFlagInv => SeilaLawHonoured
  BY DEF LawFlagInv, SeilaLawHonoured, InForce, Doctrines
<1> QED
  BY LawFlagsAlways, <1>1, PTL

THEOREM NormBowsherHonoured ==
  ASSUME Mut # "M_UPHOLD", Mut # "M_PREBOWSHER" PROVE NormSpec => []BowsherHonoured
<1>1. NormShape /\ LawFlagInv => BowsherHonoured
  BY DEF LawFlagInv, BowsherHonoured, InForce, Doctrines
<1> QED
  BY LawFlagsAlways, <1>1, PTL

THEOREM NormChadhaHonoured ==
  ASSUME Mut # "M_UPHOLD", Mut # "M_PRECHADHA" PROVE NormSpec => []ChadhaHonoured
<1>1. NormShape /\ LawFlagInv => ChadhaHonoured
  BY DEF LawFlagInv, ChadhaHonoured, InForce, Doctrines
<1> QED
  BY LawFlagsAlways, <1>1, PTL

THEOREM NormWillHonoured ==
  ASSUME Mut # "M_UPHOLD" PROVE NormSpec => []WillHonoured
<1>1. NormShape /\ LawFlagInv => WillHonoured
  BY DEF LawFlagInv, WillHonoured, InForce, Doctrines
<1> QED
  BY LawFlagsAlways, <1>1, PTL

THEOREM NormActsByHolders ==
  ASSUME Mut # "M_INACTIVE" PROVE NormSpec => []ActsByHolders
<1>1. NormShape /\ LawFlagInv => ActsByHolders
  BY DEF LawFlagInv, ActsByHolders
<1> QED
  BY LawFlagsAlways, <1>1, PTL

THEOREM NormGoodBehaviour ==
  ASSUME Mut # "M_OFFEDGE" PROVE NormSpec => []GoodBehaviour
<1>1. NormShape /\ LawFlagInv => GoodBehaviour
  BY DEF LawFlagInv, GoodBehaviour
<1> QED
  BY LawFlagsAlways, <1>1, PTL

THEOREM NormPocketVetoHonoured ==
  ASSUME Mut # "M_NOPOCKET" PROVE NormSpec => []PocketVetoHonoured
<1>1. NormShape /\ LawFlagInv => PocketVetoHonoured
  BY DEF LawFlagInv, PocketVetoHonoured
<1> QED
  BY LawFlagsAlways, <1>1, PTL

\* Government_proof's LocalSafety without ActsFollowEdges: everything the
\* law's proof establishes that does not depend on the norm.
SafetyWithoutTheNorm ==
  /\ TypeOK /\ TextFollowsArticleV /\ EdgesConnectLiveNodes /\ OfficesAreLive
  /\ ArticleVStands /\ ConstitutionWrittenByPeopleAndStates /\ OnlyStatutesOverstep
  /\ GrantFollowsChainExceptXXV /\ NominationLoopIffXXV
  /\ EveryBodyIsCreatedByLaw /\ NamedPathsFromPeople /\ PeoplePowerGoesThroughConstitution
  /\ MutualChecks /\ LegislativePrimacy /\ ExecutorsAreRemovable
  /\ BuckleyHonoured /\ SeilaLawHonoured /\ BowsherHonoured /\ ChadhaHonoured /\ WillHonoured
  /\ ActsByHolders /\ GoodBehaviour /\ PocketVetoHonoured

THEOREM SafeWithoutTheNorm ==
  ASSUME Mut = "none" PROVE NormSpec => []SafetyWithoutTheNorm
<1>1. NormSpec => []TypeOK
  <2>1. NormTypeOK => TypeOK
    BY DEF NormTypeOK
  <2> QED
    BY NormTypeOKAlways, <2>1, PTL
<1>2. NormSpec => []TextFollowsArticleV
  BY NormTextFollowsArticleV
<1>3. NormSpec => []EdgesConnectLiveNodes
  BY NormEdgesConnectLiveNodes
<1>4. NormSpec => []OfficesAreLive
  BY NormOfficesAreLive
<1>5. NormSpec => []ArticleVStands
  BY NormArticleVStands
<1>6. NormSpec => []ConstitutionWrittenByPeopleAndStates
  BY NormConstitutionWritten
<1>7. NormSpec => []OnlyStatutesOverstep
  BY NormOnlyStatutesOverstep
<1>8. NormSpec => []GrantFollowsChainExceptXXV
  BY NormGrantFollowsChainExceptXXV
<1>9. NormSpec => []NominationLoopIffXXV
  BY NormNominationLoopIffXXV
<1>10. NormSpec => []EveryBodyIsCreatedByLaw
  BY NormEveryBodyIsCreatedByLaw
<1>11. NormSpec => []NamedPathsFromPeople
  BY NormNamedPathsFromPeople
<1>12. NormSpec => []PeoplePowerGoesThroughConstitution
  BY NormPeoplePowerGoesThroughConstitution
<1>13. NormSpec => []MutualChecks
  BY NormMutualChecks
<1>14. NormSpec => []LegislativePrimacy
  BY NormLegislativePrimacy
<1>15. NormSpec => []ExecutorsAreRemovable
  BY NormExecutorsAreRemovable
<1>16. NormSpec => []BuckleyHonoured
  BY NormBuckleyHonoured
<1>17. NormSpec => []SeilaLawHonoured
  BY NormSeilaLawHonoured
<1>18. NormSpec => []BowsherHonoured
  BY NormBowsherHonoured
<1>19. NormSpec => []ChadhaHonoured
  BY NormChadhaHonoured
<1>20. NormSpec => []WillHonoured
  BY NormWillHonoured
<1>21. NormSpec => []ActsByHolders
  BY NormActsByHolders
<1>22. NormSpec => []GoodBehaviour
  BY NormGoodBehaviour
<1>23. NormSpec => []PocketVetoHonoured
  BY NormPocketVetoHonoured
<1> QED
  BY <1>1, <1>2, <1>3, <1>4, <1>5, <1>6, <1>7, <1>8, <1>9, <1>10, <1>11, <1>12, <1>13,
     <1>14, <1>15, <1>16, <1>17, <1>18, <1>19, <1>20, <1>21, <1>22, <1>23,
     PTL DEF SafetyWithoutTheNorm

-----------------------------------------------------------------------------
(* Government's two action properties, whatever Norms is: a step of the    *)
(* law is covered by Government_proof's lemma, and Defy leaves edges alone *)

THEOREM NormTextChangesOnlyByArticleV == NormSpec => TextChangesOnlyByArticleV
<1>1. Shape /\ [NormNext]_normVars
        => [TextOf(edges') # TextOf(edges) => last'.label = "Ratify"]_vars
  <2> SUFFICES ASSUME Shape, [NormNext]_normVars
               PROVE  [TextOf(edges') # TextOf(edges) => last'.label = "Ratify"]_vars
    OBVIOUS
  <2>1. CASE [Next]_vars
    BY <2>1, TextStep
  <2>2. ASSUME NEW e \in struck, Defy(e) PROVE TextOf(edges') = TextOf(edges)
    BY <2>2, DefyFrame
  <2> QED
    BY <2>1, <2>2, NormStepCases
<1> QED
  BY ShapeAlwaysNorm, <1>1, PTL DEF NormSpec, TextChangesOnlyByArticleV

THEOREM NormStatutesChangeOnlyByLawOrCourt == NormSpec => StatutesChangeOnlyByLawOrCourt
<1>1. Shape /\ [NormNext]_normVars
        => [StatuteOf(edges') # StatuteOf(edges) =>
              last'.label \in {"Presentment", "Override", "Review"}]_vars
  <2> SUFFICES ASSUME Shape, [NormNext]_normVars
               PROVE  [StatuteOf(edges') # StatuteOf(edges) =>
                         last'.label \in {"Presentment", "Override", "Review"}]_vars
    OBVIOUS
  <2>1. CASE [Next]_vars
    BY <2>1, StatuteStep
  <2>2. ASSUME NEW e \in struck, Defy(e) PROVE StatuteOf(edges') = StatuteOf(edges)
    BY <2>2, DefyFrame
  <2> QED
    BY <2>1, <2>2, NormStepCases
<1> QED
  BY ShapeAlwaysNorm, <1>1, PTL DEF NormSpec, StatutesChangeOnlyByLawOrCourt

-----------------------------------------------------------------------------
(* What the norm's absence admits. The counterexamples are TLC's           *)
(* (results/GovernmentNorms-results-*.txt); this says which guard is gone. *)

LEMMA WithoutTheNorm ==
  ASSUME "ComplyWithCourts" \notin Norms PROVE Abides("ComplyWithCourts", FALSE)
BY DEF Abides

=============================================================================
