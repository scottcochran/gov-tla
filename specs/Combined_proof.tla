--------------------------- MODULE Combined_proof ---------------------------
(***************************************************************************)
(* TLAPS proofs for Combined.tla: every safety property of                 *)
(* Constitution.tla, Executive_A1.tla and Judiciary.tla, of the Spec in    *)
(* which the three run together, and from them OfficeRules.tla's Safety    *)
(* over every office of the three at once.                                 *)
(*                                                                         *)
(* WHY THE MODULES' OWN PROOFS DO NOT ALREADY SAY THIS. Each module's      *)
(* proof is of its own Spec, in which it alone writes president,           *)
(* vicePresident, impeached, disqualified and inSession. In Combined.tla   *)
(* the others write them too, and Combined.tla's Spec implies none of the  *)
(* three Specs (rows CRefines, XRefines, JRefines: each VIOLATED). So each *)
(* property is proved again here. The work is not done again: the modules' *)
(* proof modules are instanced (CP, XP, JP) and their step lemmas cited.   *)
(*                                                                         *)
(* METHOD.                                                                 *)
(*  - Bridges. tlapm reads C!X (Combined.tla's instance of the module) and *)
(*    CP!X (the proof module's own copy) as two symbols. BridgeC, BridgeX  *)
(*    and BridgeJ say Init, Next and vars are the same, by expanding both. *)
(*  - Step lemmas (StepC, StepX, StepJ). Every step of this module is, for *)
(*    each of the three, one of: a step of that module or a stutter of its *)
(*    variables; another module's impeachment (impeached grows by one      *)
(*    person, nothing else of the module's changes); and, for              *)
(*    Executive_A1.tla alone, ConfirmVP (the Vice Presidency is filled     *)
(*    under Amend. XXV s.2, which Executive_A1.tla does not have). This    *)
(*    needs Mut # M_SEPARATE_TRIALS: under it a conviction by one module   *)
(*    is no step of the others.                                            *)
(*  - In company (C_..., X_..., J_...). Each invariant of each module's    *)
(*    proof is preserved by [Next]_vars: by the module's own step lemma    *)
(*    where the step is the module's, and by a frame argument for the      *)
(*    foreign steps. Where the frame argument needs another module's       *)
(*    invariant, it is a hypothesis (the state it is assumed of is the     *)
(*    current one, so the induction closes): the person another module     *)
(*    impeaches is in no House because that module's own Incompatibility   *)
(*    holds; the person ConfirmVP seats is not the President, a member or  *)
(*    disqualified because Constitution.tla's invariants hold.             *)
(*  - Theorems, by PTL from Init, the lemmas in company, and the module's  *)
(*    own "invariant implies property" lemma.                              *)
(*                                                                         *)
(* THEOREMS, each Spec => []P for Combined.tla's Spec. The hypotheses are  *)
(* on CMut, XMut and JMut (what Combined.tla's Mut makes of each module's  *)
(* Mut), so each theorem covers the module-only mutations Combined.tla     *)
(* passes through as well as its own. Every theorem assumes                *)
(* Mut # M_SEPARATE_TRIALS; the further hypotheses are:                    *)
(*   CBicameralismAlways [CMut # M_UNICAMERAL]                             *)
(*   COriginationAlways [CMut # M_ORIGIN]                                  *)
(*   CPresentmentAlways [CMut # M_OVR_ONE_HOUSE, CMut # M_OVR_VOTE]        *)
(*   CTenDayRuleAlways [CMut # M_NO_POCKET, CMut # M_POCKET_SITTING]       *)
(*   CConvictionTwoThirdsAlways [CMut # M_CONVICT_VOTE]                    *)
(*   CTwoTermLimitAlways [CMut # M_XXII]                                   *)
(*   CXXVBothHousesAlways [CMut # M_XXV_SENATE]                            *)
(*   CRecessAppointmentsInRecessAlways [CMut # M_PRO_FORMA]                *)
(*   CArticleVAlways [CMut # M_RATIFY_VOTE, CMut # M_SUFFRAGE]             *)
(*   CIncompatibilityAlways [CMut # M_INCOMPAT]                            *)
(*   CDisqualificationAlways [CMut # M_DQ, CMut # M_VP_RECHECK, CMut #     *)
(*       M_CONSENT_RECHECK, CMut # M_NO_REMOVAL]                           *)
(*   CPresidentNotVPAlways [CMut # M_ONE_PERSON]                           *)
(*   CCongressNotImpeachableAlways [CMut # M_INCOMPAT, XMut # M_PLACEMEN,  *)
(*       JMut # M_INCOMPAT, CMut # M_BLOUNT]                               *)
(*   XOneExecutiveAlways [CMut # M_ONE_PERSON, XMut # M_SAMEPERSON, XMut   *)
(*       # M_NOVP]                                                         *)
(*   XIncompatibilityAlways [CMut # M_INCOMPAT, XMut # M_PLACEMEN]         *)
(*   XDisqualificationAlways [CMut # M_ONE_PERSON, XMut # M_DISQUAL, XMut  *)
(*       # M_SAMEPERSON, CMut # M_VP_RECHECK]                              *)
(*   XActingIsNotHeadAlways [XMut # M_ACTWHILEFILLED]                      *)
(*   XActingIsTemporaryAlways [XMut # M_PREFVRA]                           *)
(*   XExecutionIsExecutiveAlways [XMut # M_GRH]                            *)
(*   XUnitaryExecutiveAlways [XMut # M_HUMPHREY]                           *)
(*   XNoCongressionalAppointmentAlways [XMut # M_FECA]                     *)
(*   XCongressDoesNotRemoveExecutorsAlways [XMut # M_JOINTRES, XMut #      *)
(*       M_GRH]                                                            *)
(*   XPardonScopeAlways [XMut # M_DANBY, XMut # M_STATECRIME]              *)
(*   XWarIsCongressionalAlways [XMut # M_PREROGATIVE]                      *)
(*   XTreatiesByTwoThirdsAlways [XMut # M_AUG6]                            *)
(*   JOneSupremeCourtAlways [JMut # M_ABOLISH_SC, JMut #                   *)
(*       M_COURT_OF_UNION, JMut # M_REESTABLISH]                           *)
(*   JCourtsAreEstablishedAlways [none further]                            *)
(*   JBenchFitsSeatsAlways [JMut # M_REESTABLISH, JMut # M_SHRINK, JMut #  *)
(*       M_VACANCY_RECHECK, JMut # M_CHIEF_RECHECK]                        *)
(*   JNoJudgeOnTwoCourtsAlways [JMut # M_CONFIRM_RECHECK, JMut #           *)
(*       M_CHIEF_RECHECK]                                                  *)
(*   JJudgesAreNotInCongressAlways [JMut # M_INCOMPAT]                     *)
(*   JDisqualifiedDoNotSitAlways [JMut # M_DISQUAL]                        *)
(*   JChiefJusticeSitsAlways [JMut # M_ABOLISH_SC, JMut # M_REESTABLISH,   *)
(*       JMut # M_TENURE]                                                  *)
(*   JCompensationClauseAlways [JMut # M_PAYCUT]                           *)
(*   JGoodBehaviourAlways [JMut # M_TENURE, JMut # M_NOIMPEACH, JMut #     *)
(*       M_CHASE]                                                          *)
(*   JOriginalJurisdictionAlways [JMut # M_MARBURY]                        *)
(*   JEleventhAmendmentAlways [JMut # M_CHISHOLM]                          *)
(*   JAppealsCourtsAreAppellateAlways [JMut # M_CIRCUIT]                   *)
(*   JPublicRightsOnlyAlways [JMut # M_NORTHERN_PIPELINE]                  *)
(*   JJuryAndVenueAlways [JMut # M_NOJURY, JMut # M_VENUE]                 *)
(*   JTreasonProofAlways [JMut # M_TREASON]                                *)
(*   JNoDoubleJeopardyAlways [JMut # M_KEPNER]                             *)
(*   JExceptionsHonouredAlways [JMut # M_EXCEPTIONS]                       *)
(*   JExceptionsBindPendingAlways [JMut # M_MCCARDLE]                      *)
(*   CSafeAlways, XSafeAlways, JSafeAlways  [Mut = "none"]: each module's  *)
(*                             Safety, whole.                              *)
(*   CTypeOKAlways             [none further]                              *)
(*   KSafeAlways               [Mut = "none"]: Spec => []K!Safety, from    *)
(*                             the three Safeties (KSafetyFromModules: a   *)
(*                             holder of any office in the union is an     *)
(*                             Officeholder of Constitution.tla, an        *)
(*                             Officer of Executive_A1.tla, or on a bench  *)
(*                             of Judiciary.tla, the Chief Justice by      *)
(*                             ChiefJusticeSits).                          *)
(*                                                                         *)
(* A hypothesis on another module's Mut in a theorem's list is a finding,  *)
(* not slack: it says the property, in company, leans on that module's     *)
(* guard. Rows of rows/Combined-rows.txt check the ones Combined.tla's Mut *)
(* can reach.                                                              *)
(*                                                                         *)
(* NOT PROVED. KRefines (Spec => K!Spec), checked by TLC only. Nothing     *)
(* under M_SEPARATE_TRIALS, which breaks the step lemmas (and KSafety: see *)
(* the rows). Liveness: none is stated.                                    *)
(*                                                                         *)
(* ASSUMPTIONS: Combined.tla's named ASSUMEs, which are the three modules' *)
(* own (CAssumptions, XAssumptions and JAssumptions discharge the          *)
(* instanced proof modules' ASSUMEs from them). The rows' constants and    *)
(* the bounds Bound, QuietBound and DaysBound are TLC's business and are   *)
(* not assumed.                                                            *)
(*                                                                         *)
(* This file is generated in three parts by one script and then kept by    *)
(* hand: the DEF lists are each definition's closure in its module, which  *)
(* is why they are long.                                                   *)
(***************************************************************************)
EXTENDS Combined, TLAPS

CP == INSTANCE Constitution_proof WITH Mut <- CMut, nominee <- cNominee
XP == INSTANCE Executive_A1_proof WITH Mut <- XMut
JP == INSTANCE Judiciary_proof    WITH Mut <- JMut, nominee <- jNominee

LEMMA BridgeC ==
  /\ C!Next = CP!Next
  /\ C!Init = CP!Init
  /\ C!vars = CP!vars
  /\ C!vars' = CP!vars'
<1>1. C!Next = CP!Next
  BY DEF
        C!Acquit, CP!Acquit, C!Adjourn, CP!Adjourn, C!AmendRec, CP!AmendRec, C!ArticleV,
        CP!ArticleV, C!BecomeLawUnsigned, CP!BecomeLawUnsigned, C!Bicameralism, CP!Bicameralism,
        C!BillRec, CP!BillRec, C!BillStatus, CP!BillStatus, C!BothHouses, CP!BothHouses,
        C!Chambers, CP!Chambers, C!Compatible, CP!Compatible, C!ConfirmVP, CP!ConfirmVP,
        C!Congress, CP!Congress, C!CongressNotImpeachable, CP!CongressNotImpeachable, C!Consent,
        CP!Consent, C!Convene, CP!Convene, C!Convict, CP!Convict, C!ConvictionCarries,
        CP!ConvictionCarries, C!ConvictionTwoThirds, CP!ConvictionTwoThirds, C!Disqualification,
        CP!Disqualification, C!Elect, CP!Elect, C!ElectionsBound, CP!ElectionsBound,
        C!FailOverride, CP!FailOverride, C!FairSpec, CP!FairSpec, C!HouseConfirms,
        CP!HouseConfirms, C!Hows, CP!Hows, C!Impeach, CP!Impeach, C!Impeachable, CP!Impeachable,
        C!Incompatibility, CP!Incompatibility, C!Init, CP!Init, C!Introduce, CP!Introduce,
        C!Lapse, CP!Lapse, C!Majority, CP!Majority, C!MayOriginate, CP!MayOriginate, C!Members,
        CP!Members, C!Mutations, CP!Mutations, C!NeverDisqualified, CP!NeverDisqualified,
        C!NeverLawByLapse, CP!NeverLawByLapse, C!NeverLawByOverride, CP!NeverLawByOverride,
        C!NeverLawBySignature, CP!NeverLawBySignature, C!NeverNomineeDisqualified,
        CP!NeverNomineeDisqualified, C!NeverPocketVeto, CP!NeverPocketVeto,
        C!NeverRatifiedByFewerThanAll, CP!NeverRatifiedByFewerThanAll,
        C!NeverRatifiedFromCongress, CP!NeverRatifiedFromCongress,
        C!NeverRatifiedFromConvention, CP!NeverRatifiedFromConvention, C!NeverRecessAppointment,
        CP!NeverRecessAppointment, C!NeverReelected, CP!NeverReelected, C!NeverSuccession,
        CP!NeverSuccession, C!NeverVPNomineeDisqualified, CP!NeverVPNomineeDisqualified,
        C!NeverXXVConfirmation, CP!NeverXXVConfirmation, C!Next, CP!Next, C!NoBehaviour,
        CP!NoBehaviour, C!Nominate, CP!Nominate, C!NominateVP, CP!NominateVP, C!Officeholders,
        CP!Officeholders, C!OfficerResigns, CP!OfficerResigns, C!Origination, CP!Origination,
        C!Override, CP!Override, C!OverrideCarries, CP!OverrideCarries, C!OverrideComplete,
        CP!OverrideComplete, C!PassChamber, CP!PassChamber, C!PocketVeto, CP!PocketVeto,
        C!PresentedBillsResolve, CP!PresentedBillsResolve, C!Presentment, CP!Presentment,
        C!PresidentActs, CP!PresidentActs, C!PresidentNotVP, CP!PresidentNotVP,
        C!PresidentVacates, CP!PresidentVacates, C!ProposeByCongress, CP!ProposeByCongress,
        C!ProposeByConvention, CP!ProposeByConvention, C!Qualified, CP!Qualified, C!Ratifies,
        CP!Ratifies, C!Ratify, CP!Ratify, C!RecessAppoint, CP!RecessAppoint,
        C!RecessAppointmentsInRecess, CP!RecessAppointmentsInRecess, C!Reject, CP!Reject,
        C!RejectVP, CP!RejectVP, C!RemovedBy, CP!RemovedBy, C!Safety, CP!Safety, C!Seat,
        CP!Seat, C!SenateInRecess, CP!SenateInRecess, C!Sign, CP!Sign, C!Spec, CP!Spec,
        C!SpecPresidentActs, CP!SpecPresidentActs, C!StateVotes, CP!StateVotes, C!TenDayRule,
        CP!TenDayRule, C!TermAllowed, CP!TermAllowed, C!ThreeQuarters, CP!ThreeQuarters,
        C!TimeRuns, CP!TimeRuns, C!TwoPersons, CP!TwoPersons, C!TwoTermLimit, CP!TwoTermLimit,
        C!TwoThirds, CP!TwoThirds, C!TypeOK, CP!TypeOK, C!Veto, CP!Veto, C!VicePresidentVacates,
        CP!VicePresidentVacates, C!VotesIn, CP!VotesIn, C!XXVBothHouses, CP!XXVBothHouses,
        C!apptVars, CP!apptVars, C!billVars, CP!billVars, C!execVars, CP!execVars, C!flagVars,
        CP!flagVars, C!impVars, CP!impVars, C!vars, CP!vars, C!Cardinality, CP!Cardinality,
        C!IsFiniteSet, CP!IsFiniteSet
<1>2. C!Init = CP!Init
  BY DEF
        C!Acquit, CP!Acquit, C!Adjourn, CP!Adjourn, C!AmendRec, CP!AmendRec, C!ArticleV,
        CP!ArticleV, C!BecomeLawUnsigned, CP!BecomeLawUnsigned, C!Bicameralism, CP!Bicameralism,
        C!BillRec, CP!BillRec, C!BillStatus, CP!BillStatus, C!BothHouses, CP!BothHouses,
        C!Chambers, CP!Chambers, C!Compatible, CP!Compatible, C!ConfirmVP, CP!ConfirmVP,
        C!Congress, CP!Congress, C!CongressNotImpeachable, CP!CongressNotImpeachable, C!Consent,
        CP!Consent, C!Convene, CP!Convene, C!Convict, CP!Convict, C!ConvictionCarries,
        CP!ConvictionCarries, C!ConvictionTwoThirds, CP!ConvictionTwoThirds, C!Disqualification,
        CP!Disqualification, C!Elect, CP!Elect, C!ElectionsBound, CP!ElectionsBound,
        C!FailOverride, CP!FailOverride, C!FairSpec, CP!FairSpec, C!HouseConfirms,
        CP!HouseConfirms, C!Hows, CP!Hows, C!Impeach, CP!Impeach, C!Impeachable, CP!Impeachable,
        C!Incompatibility, CP!Incompatibility, C!Init, CP!Init, C!Introduce, CP!Introduce,
        C!Lapse, CP!Lapse, C!Majority, CP!Majority, C!MayOriginate, CP!MayOriginate, C!Members,
        CP!Members, C!Mutations, CP!Mutations, C!NeverDisqualified, CP!NeverDisqualified,
        C!NeverLawByLapse, CP!NeverLawByLapse, C!NeverLawByOverride, CP!NeverLawByOverride,
        C!NeverLawBySignature, CP!NeverLawBySignature, C!NeverNomineeDisqualified,
        CP!NeverNomineeDisqualified, C!NeverPocketVeto, CP!NeverPocketVeto,
        C!NeverRatifiedByFewerThanAll, CP!NeverRatifiedByFewerThanAll,
        C!NeverRatifiedFromCongress, CP!NeverRatifiedFromCongress,
        C!NeverRatifiedFromConvention, CP!NeverRatifiedFromConvention, C!NeverRecessAppointment,
        CP!NeverRecessAppointment, C!NeverReelected, CP!NeverReelected, C!NeverSuccession,
        CP!NeverSuccession, C!NeverVPNomineeDisqualified, CP!NeverVPNomineeDisqualified,
        C!NeverXXVConfirmation, CP!NeverXXVConfirmation, C!Next, CP!Next, C!NoBehaviour,
        CP!NoBehaviour, C!Nominate, CP!Nominate, C!NominateVP, CP!NominateVP, C!Officeholders,
        CP!Officeholders, C!OfficerResigns, CP!OfficerResigns, C!Origination, CP!Origination,
        C!Override, CP!Override, C!OverrideCarries, CP!OverrideCarries, C!OverrideComplete,
        CP!OverrideComplete, C!PassChamber, CP!PassChamber, C!PocketVeto, CP!PocketVeto,
        C!PresentedBillsResolve, CP!PresentedBillsResolve, C!Presentment, CP!Presentment,
        C!PresidentActs, CP!PresidentActs, C!PresidentNotVP, CP!PresidentNotVP,
        C!PresidentVacates, CP!PresidentVacates, C!ProposeByCongress, CP!ProposeByCongress,
        C!ProposeByConvention, CP!ProposeByConvention, C!Qualified, CP!Qualified, C!Ratifies,
        CP!Ratifies, C!Ratify, CP!Ratify, C!RecessAppoint, CP!RecessAppoint,
        C!RecessAppointmentsInRecess, CP!RecessAppointmentsInRecess, C!Reject, CP!Reject,
        C!RejectVP, CP!RejectVP, C!RemovedBy, CP!RemovedBy, C!Safety, CP!Safety, C!Seat,
        CP!Seat, C!SenateInRecess, CP!SenateInRecess, C!Sign, CP!Sign, C!Spec, CP!Spec,
        C!SpecPresidentActs, CP!SpecPresidentActs, C!StateVotes, CP!StateVotes, C!TenDayRule,
        CP!TenDayRule, C!TermAllowed, CP!TermAllowed, C!ThreeQuarters, CP!ThreeQuarters,
        C!TimeRuns, CP!TimeRuns, C!TwoPersons, CP!TwoPersons, C!TwoTermLimit, CP!TwoTermLimit,
        C!TwoThirds, CP!TwoThirds, C!TypeOK, CP!TypeOK, C!Veto, CP!Veto, C!VicePresidentVacates,
        CP!VicePresidentVacates, C!VotesIn, CP!VotesIn, C!XXVBothHouses, CP!XXVBothHouses,
        C!apptVars, CP!apptVars, C!billVars, CP!billVars, C!execVars, CP!execVars, C!flagVars,
        CP!flagVars, C!impVars, CP!impVars, C!vars, CP!vars, C!Cardinality, CP!Cardinality,
        C!IsFiniteSet, CP!IsFiniteSet
<1>3. C!vars = CP!vars /\ C!vars' = CP!vars'
  BY DEF
        C!Acquit, CP!Acquit, C!Adjourn, CP!Adjourn, C!AmendRec, CP!AmendRec, C!ArticleV,
        CP!ArticleV, C!BecomeLawUnsigned, CP!BecomeLawUnsigned, C!Bicameralism, CP!Bicameralism,
        C!BillRec, CP!BillRec, C!BillStatus, CP!BillStatus, C!BothHouses, CP!BothHouses,
        C!Chambers, CP!Chambers, C!Compatible, CP!Compatible, C!ConfirmVP, CP!ConfirmVP,
        C!Congress, CP!Congress, C!CongressNotImpeachable, CP!CongressNotImpeachable, C!Consent,
        CP!Consent, C!Convene, CP!Convene, C!Convict, CP!Convict, C!ConvictionCarries,
        CP!ConvictionCarries, C!ConvictionTwoThirds, CP!ConvictionTwoThirds, C!Disqualification,
        CP!Disqualification, C!Elect, CP!Elect, C!ElectionsBound, CP!ElectionsBound,
        C!FailOverride, CP!FailOverride, C!FairSpec, CP!FairSpec, C!HouseConfirms,
        CP!HouseConfirms, C!Hows, CP!Hows, C!Impeach, CP!Impeach, C!Impeachable, CP!Impeachable,
        C!Incompatibility, CP!Incompatibility, C!Init, CP!Init, C!Introduce, CP!Introduce,
        C!Lapse, CP!Lapse, C!Majority, CP!Majority, C!MayOriginate, CP!MayOriginate, C!Members,
        CP!Members, C!Mutations, CP!Mutations, C!NeverDisqualified, CP!NeverDisqualified,
        C!NeverLawByLapse, CP!NeverLawByLapse, C!NeverLawByOverride, CP!NeverLawByOverride,
        C!NeverLawBySignature, CP!NeverLawBySignature, C!NeverNomineeDisqualified,
        CP!NeverNomineeDisqualified, C!NeverPocketVeto, CP!NeverPocketVeto,
        C!NeverRatifiedByFewerThanAll, CP!NeverRatifiedByFewerThanAll,
        C!NeverRatifiedFromCongress, CP!NeverRatifiedFromCongress,
        C!NeverRatifiedFromConvention, CP!NeverRatifiedFromConvention, C!NeverRecessAppointment,
        CP!NeverRecessAppointment, C!NeverReelected, CP!NeverReelected, C!NeverSuccession,
        CP!NeverSuccession, C!NeverVPNomineeDisqualified, CP!NeverVPNomineeDisqualified,
        C!NeverXXVConfirmation, CP!NeverXXVConfirmation, C!Next, CP!Next, C!NoBehaviour,
        CP!NoBehaviour, C!Nominate, CP!Nominate, C!NominateVP, CP!NominateVP, C!Officeholders,
        CP!Officeholders, C!OfficerResigns, CP!OfficerResigns, C!Origination, CP!Origination,
        C!Override, CP!Override, C!OverrideCarries, CP!OverrideCarries, C!OverrideComplete,
        CP!OverrideComplete, C!PassChamber, CP!PassChamber, C!PocketVeto, CP!PocketVeto,
        C!PresentedBillsResolve, CP!PresentedBillsResolve, C!Presentment, CP!Presentment,
        C!PresidentActs, CP!PresidentActs, C!PresidentNotVP, CP!PresidentNotVP,
        C!PresidentVacates, CP!PresidentVacates, C!ProposeByCongress, CP!ProposeByCongress,
        C!ProposeByConvention, CP!ProposeByConvention, C!Qualified, CP!Qualified, C!Ratifies,
        CP!Ratifies, C!Ratify, CP!Ratify, C!RecessAppoint, CP!RecessAppoint,
        C!RecessAppointmentsInRecess, CP!RecessAppointmentsInRecess, C!Reject, CP!Reject,
        C!RejectVP, CP!RejectVP, C!RemovedBy, CP!RemovedBy, C!Safety, CP!Safety, C!Seat,
        CP!Seat, C!SenateInRecess, CP!SenateInRecess, C!Sign, CP!Sign, C!Spec, CP!Spec,
        C!SpecPresidentActs, CP!SpecPresidentActs, C!StateVotes, CP!StateVotes, C!TenDayRule,
        CP!TenDayRule, C!TermAllowed, CP!TermAllowed, C!ThreeQuarters, CP!ThreeQuarters,
        C!TimeRuns, CP!TimeRuns, C!TwoPersons, CP!TwoPersons, C!TwoTermLimit, CP!TwoTermLimit,
        C!TwoThirds, CP!TwoThirds, C!TypeOK, CP!TypeOK, C!Veto, CP!Veto, C!VicePresidentVacates,
        CP!VicePresidentVacates, C!VotesIn, CP!VotesIn, C!XXVBothHouses, CP!XXVBothHouses,
        C!apptVars, CP!apptVars, C!billVars, CP!billVars, C!execVars, CP!execVars, C!flagVars,
        CP!flagVars, C!impVars, CP!impVars, C!vars, CP!vars, C!Cardinality, CP!Cardinality,
        C!IsFiniteSet, CP!IsFiniteSet
<1> QED
  BY <1>1, <1>2, <1>3

LEMMA BridgeX ==
  /\ X!Next = XP!Next
  /\ X!Init = XP!Init
  /\ X!vars = XP!vars
  /\ X!vars' = XP!vars'
<1>1. X!Next = XP!Next
  BY DEF
        X!AbolishAgency, XP!AbolishAgency, X!Acquit, XP!Acquit, X!ActAsHead, XP!ActAsHead,
        X!Acting, XP!Acting, X!ActingEventuallyEnds, XP!ActingEventuallyEnds, X!ActingExpires,
        XP!ActingExpires, X!ActingIsNotHead, XP!ActingIsNotHead, X!ActingIsTemporary,
        XP!ActingIsTemporary, X!ActingTick, XP!ActingTick, X!Adjourn, XP!Adjourn,
        X!AgencyRecord, XP!AgencyRecord, X!AgencySteps, XP!AgencySteps, X!AppointInferior,
        XP!AppointInferior, X!Appointer, XP!Appointer, X!Blank, XP!Blank, X!Branches,
        XP!Branches, X!Cabinet, XP!Cabinet, X!CabinetDeclares, XP!CabinetDeclares,
        X!CharterRecord, XP!CharterRecord, X!Chartered, XP!Chartered, X!ClockRuns, XP!ClockRuns,
        X!ConfirmHead, XP!ConfirmHead, X!Congress, XP!Congress, X!CongressDecides,
        XP!CongressDecides, X!CongressDoesNotRemoveExecutors, XP!CongressDoesNotRemoveExecutors,
        X!CongressRemovesHead, XP!CongressRemovesHead, X!Convene, XP!Convene,
        X!ConveneByPresident, XP!ConveneByPresident, X!Convict, XP!Convict, X!CreateAgency,
        XP!CreateAgency, X!DaysBound, XP!DaysBound, X!DeclareAble, XP!DeclareAble,
        X!DeclareInability, XP!DeclareInability, X!DeclareWar, XP!DeclareWar,
        X!Disqualification, XP!Disqualification, X!Elect, XP!Elect, X!Electable, XP!Electable,
        X!EligibleOfficer, XP!EligibleOfficer, X!ExecutionIsExecutive, XP!ExecutionIsExecutive,
        X!Executive, XP!Executive, X!Impeach, XP!Impeach, X!InAgencyOffice, XP!InAgencyOffice,
        X!InOffice, XP!InOffice, X!Inability, XP!Inability, X!Incompatibility,
        XP!Incompatibility, X!Init, XP!Init, X!KnownCharters, XP!KnownCharters, X!LimitBinds,
        XP!LimitBinds, X!Live, XP!Live, X!Majority, XP!Majority, X!Mutations, XP!Mutations,
        X!Negotiate, XP!Negotiate, X!NeverAbolished, XP!NeverAbolished, X!NeverActing,
        XP!NeverActing, X!NeverActingExpires, XP!NeverActingExpires, X!NeverActingVPVacates,
        XP!NeverActingVPVacates, X!NeverAgency, XP!NeverAgency, X!NeverCabinetDeclared,
        XP!NeverCabinetDeclared, X!NeverCongressAppoints, XP!NeverCongressAppoints,
        X!NeverCongressRemoves, XP!NeverCongressRemoves, X!NeverCongressRestores,
        XP!NeverCongressRestores, X!NeverCongressSustains, XP!NeverCongressSustains,
        X!NeverDisqualified, XP!NeverDisqualified, X!NeverHead, XP!NeverHead, X!NeverPardon,
        XP!NeverPardon, X!NeverPresidentConvenes, XP!NeverPresidentConvenes,
        X!NeverPresidentRemoves, XP!NeverPresidentRemoves, X!NeverProtectedHead,
        XP!NeverProtectedHead, X!NeverReelected, XP!NeverReelected, X!NeverSelfDeclared,
        XP!NeverSelfDeclared, X!NeverSuccession, XP!NeverSuccession, X!NeverTreaty,
        XP!NeverTreaty, X!NeverTwoTrials, XP!NeverTwoTrials, X!NeverVPVacates,
        XP!NeverVPVacates, X!NeverWar, XP!NeverWar, X!Next, XP!Next, X!NoBehaviour,
        XP!NoBehaviour, X!NoCongressionalAppointment, XP!NoCongressionalAppointment,
        X!NominateHead, XP!NominateHead, X!NotDisqualified, XP!NotDisqualified, X!NotMember,
        XP!NotMember, X!Offences, XP!Offences, X!OfficeSteps, XP!OfficeSteps, X!OfficeVacant,
        XP!OfficeVacant, X!Officers, XP!Officers, X!OneExecutive, XP!OneExecutive, X!OtherSteps,
        XP!OtherSteps, X!OwnOfficer, XP!OwnOfficer, X!Pardon, XP!Pardon, X!PardonReaches,
        XP!PardonReaches, X!PardonScope, XP!PardonScope, X!PresidentRemovesHead,
        XP!PresidentRemovesHead, X!PresidentRemovesInferior, XP!PresidentRemovesInferior,
        X!PresidentVacates, XP!PresidentVacates, X!Purge, XP!Purge, X!RatifyTreaty,
        XP!RatifyTreaty, X!RejectHead, XP!RejectHead, X!RejectTreaty, XP!RejectTreaty,
        X!Removal, XP!Removal, X!Resign, XP!Resign, X!Safety, XP!Safety, X!Seat, XP!Seat,
        X!Spec, XP!Spec, X!SpecLive, XP!SpecLive, X!SpecNoClock, XP!SpecNoClock, X!SpecNoLimit,
        XP!SpecNoLimit, X!TreatiesByTwoThirds, XP!TreatiesByTwoThirds, X!TreatyStates,
        XP!TreatyStates, X!TreatyVote, XP!TreatyVote, X!TrialSteps, XP!TrialSteps, X!TwoPeople,
        XP!TwoPeople, X!TwoThirds, XP!TwoThirds, X!TypeOK, XP!TypeOK, X!UnitaryExecutive,
        XP!UnitaryExecutive, X!VPToAct, XP!VPToAct, X!Vestings, XP!Vestings,
        X!VicePresidentVacates, XP!VicePresidentVacates, X!Votes, XP!Votes, X!WarAuthorised,
        XP!WarAuthorised, X!WarIsCongressional, XP!WarIsCongressional, X!WithinLimit,
        XP!WithinLimit, X!execVars, XP!execVars, X!flagVars, XP!flagVars, X!impVars, XP!impVars,
        X!sideVars, XP!sideVars, X!vars, XP!vars
<1>2. X!Init = XP!Init
  BY DEF
        X!AbolishAgency, XP!AbolishAgency, X!Acquit, XP!Acquit, X!ActAsHead, XP!ActAsHead,
        X!Acting, XP!Acting, X!ActingEventuallyEnds, XP!ActingEventuallyEnds, X!ActingExpires,
        XP!ActingExpires, X!ActingIsNotHead, XP!ActingIsNotHead, X!ActingIsTemporary,
        XP!ActingIsTemporary, X!ActingTick, XP!ActingTick, X!Adjourn, XP!Adjourn,
        X!AgencyRecord, XP!AgencyRecord, X!AgencySteps, XP!AgencySteps, X!AppointInferior,
        XP!AppointInferior, X!Appointer, XP!Appointer, X!Blank, XP!Blank, X!Branches,
        XP!Branches, X!Cabinet, XP!Cabinet, X!CabinetDeclares, XP!CabinetDeclares,
        X!CharterRecord, XP!CharterRecord, X!Chartered, XP!Chartered, X!ClockRuns, XP!ClockRuns,
        X!ConfirmHead, XP!ConfirmHead, X!Congress, XP!Congress, X!CongressDecides,
        XP!CongressDecides, X!CongressDoesNotRemoveExecutors, XP!CongressDoesNotRemoveExecutors,
        X!CongressRemovesHead, XP!CongressRemovesHead, X!Convene, XP!Convene,
        X!ConveneByPresident, XP!ConveneByPresident, X!Convict, XP!Convict, X!CreateAgency,
        XP!CreateAgency, X!DaysBound, XP!DaysBound, X!DeclareAble, XP!DeclareAble,
        X!DeclareInability, XP!DeclareInability, X!DeclareWar, XP!DeclareWar,
        X!Disqualification, XP!Disqualification, X!Elect, XP!Elect, X!Electable, XP!Electable,
        X!EligibleOfficer, XP!EligibleOfficer, X!ExecutionIsExecutive, XP!ExecutionIsExecutive,
        X!Executive, XP!Executive, X!Impeach, XP!Impeach, X!InAgencyOffice, XP!InAgencyOffice,
        X!InOffice, XP!InOffice, X!Inability, XP!Inability, X!Incompatibility,
        XP!Incompatibility, X!Init, XP!Init, X!KnownCharters, XP!KnownCharters, X!LimitBinds,
        XP!LimitBinds, X!Live, XP!Live, X!Majority, XP!Majority, X!Mutations, XP!Mutations,
        X!Negotiate, XP!Negotiate, X!NeverAbolished, XP!NeverAbolished, X!NeverActing,
        XP!NeverActing, X!NeverActingExpires, XP!NeverActingExpires, X!NeverActingVPVacates,
        XP!NeverActingVPVacates, X!NeverAgency, XP!NeverAgency, X!NeverCabinetDeclared,
        XP!NeverCabinetDeclared, X!NeverCongressAppoints, XP!NeverCongressAppoints,
        X!NeverCongressRemoves, XP!NeverCongressRemoves, X!NeverCongressRestores,
        XP!NeverCongressRestores, X!NeverCongressSustains, XP!NeverCongressSustains,
        X!NeverDisqualified, XP!NeverDisqualified, X!NeverHead, XP!NeverHead, X!NeverPardon,
        XP!NeverPardon, X!NeverPresidentConvenes, XP!NeverPresidentConvenes,
        X!NeverPresidentRemoves, XP!NeverPresidentRemoves, X!NeverProtectedHead,
        XP!NeverProtectedHead, X!NeverReelected, XP!NeverReelected, X!NeverSelfDeclared,
        XP!NeverSelfDeclared, X!NeverSuccession, XP!NeverSuccession, X!NeverTreaty,
        XP!NeverTreaty, X!NeverTwoTrials, XP!NeverTwoTrials, X!NeverVPVacates,
        XP!NeverVPVacates, X!NeverWar, XP!NeverWar, X!Next, XP!Next, X!NoBehaviour,
        XP!NoBehaviour, X!NoCongressionalAppointment, XP!NoCongressionalAppointment,
        X!NominateHead, XP!NominateHead, X!NotDisqualified, XP!NotDisqualified, X!NotMember,
        XP!NotMember, X!Offences, XP!Offences, X!OfficeSteps, XP!OfficeSteps, X!OfficeVacant,
        XP!OfficeVacant, X!Officers, XP!Officers, X!OneExecutive, XP!OneExecutive, X!OtherSteps,
        XP!OtherSteps, X!OwnOfficer, XP!OwnOfficer, X!Pardon, XP!Pardon, X!PardonReaches,
        XP!PardonReaches, X!PardonScope, XP!PardonScope, X!PresidentRemovesHead,
        XP!PresidentRemovesHead, X!PresidentRemovesInferior, XP!PresidentRemovesInferior,
        X!PresidentVacates, XP!PresidentVacates, X!Purge, XP!Purge, X!RatifyTreaty,
        XP!RatifyTreaty, X!RejectHead, XP!RejectHead, X!RejectTreaty, XP!RejectTreaty,
        X!Removal, XP!Removal, X!Resign, XP!Resign, X!Safety, XP!Safety, X!Seat, XP!Seat,
        X!Spec, XP!Spec, X!SpecLive, XP!SpecLive, X!SpecNoClock, XP!SpecNoClock, X!SpecNoLimit,
        XP!SpecNoLimit, X!TreatiesByTwoThirds, XP!TreatiesByTwoThirds, X!TreatyStates,
        XP!TreatyStates, X!TreatyVote, XP!TreatyVote, X!TrialSteps, XP!TrialSteps, X!TwoPeople,
        XP!TwoPeople, X!TwoThirds, XP!TwoThirds, X!TypeOK, XP!TypeOK, X!UnitaryExecutive,
        XP!UnitaryExecutive, X!VPToAct, XP!VPToAct, X!Vestings, XP!Vestings,
        X!VicePresidentVacates, XP!VicePresidentVacates, X!Votes, XP!Votes, X!WarAuthorised,
        XP!WarAuthorised, X!WarIsCongressional, XP!WarIsCongressional, X!WithinLimit,
        XP!WithinLimit, X!execVars, XP!execVars, X!flagVars, XP!flagVars, X!impVars, XP!impVars,
        X!sideVars, XP!sideVars, X!vars, XP!vars
<1>3. X!vars = XP!vars /\ X!vars' = XP!vars'
  BY DEF
        X!AbolishAgency, XP!AbolishAgency, X!Acquit, XP!Acquit, X!ActAsHead, XP!ActAsHead,
        X!Acting, XP!Acting, X!ActingEventuallyEnds, XP!ActingEventuallyEnds, X!ActingExpires,
        XP!ActingExpires, X!ActingIsNotHead, XP!ActingIsNotHead, X!ActingIsTemporary,
        XP!ActingIsTemporary, X!ActingTick, XP!ActingTick, X!Adjourn, XP!Adjourn,
        X!AgencyRecord, XP!AgencyRecord, X!AgencySteps, XP!AgencySteps, X!AppointInferior,
        XP!AppointInferior, X!Appointer, XP!Appointer, X!Blank, XP!Blank, X!Branches,
        XP!Branches, X!Cabinet, XP!Cabinet, X!CabinetDeclares, XP!CabinetDeclares,
        X!CharterRecord, XP!CharterRecord, X!Chartered, XP!Chartered, X!ClockRuns, XP!ClockRuns,
        X!ConfirmHead, XP!ConfirmHead, X!Congress, XP!Congress, X!CongressDecides,
        XP!CongressDecides, X!CongressDoesNotRemoveExecutors, XP!CongressDoesNotRemoveExecutors,
        X!CongressRemovesHead, XP!CongressRemovesHead, X!Convene, XP!Convene,
        X!ConveneByPresident, XP!ConveneByPresident, X!Convict, XP!Convict, X!CreateAgency,
        XP!CreateAgency, X!DaysBound, XP!DaysBound, X!DeclareAble, XP!DeclareAble,
        X!DeclareInability, XP!DeclareInability, X!DeclareWar, XP!DeclareWar,
        X!Disqualification, XP!Disqualification, X!Elect, XP!Elect, X!Electable, XP!Electable,
        X!EligibleOfficer, XP!EligibleOfficer, X!ExecutionIsExecutive, XP!ExecutionIsExecutive,
        X!Executive, XP!Executive, X!Impeach, XP!Impeach, X!InAgencyOffice, XP!InAgencyOffice,
        X!InOffice, XP!InOffice, X!Inability, XP!Inability, X!Incompatibility,
        XP!Incompatibility, X!Init, XP!Init, X!KnownCharters, XP!KnownCharters, X!LimitBinds,
        XP!LimitBinds, X!Live, XP!Live, X!Majority, XP!Majority, X!Mutations, XP!Mutations,
        X!Negotiate, XP!Negotiate, X!NeverAbolished, XP!NeverAbolished, X!NeverActing,
        XP!NeverActing, X!NeverActingExpires, XP!NeverActingExpires, X!NeverActingVPVacates,
        XP!NeverActingVPVacates, X!NeverAgency, XP!NeverAgency, X!NeverCabinetDeclared,
        XP!NeverCabinetDeclared, X!NeverCongressAppoints, XP!NeverCongressAppoints,
        X!NeverCongressRemoves, XP!NeverCongressRemoves, X!NeverCongressRestores,
        XP!NeverCongressRestores, X!NeverCongressSustains, XP!NeverCongressSustains,
        X!NeverDisqualified, XP!NeverDisqualified, X!NeverHead, XP!NeverHead, X!NeverPardon,
        XP!NeverPardon, X!NeverPresidentConvenes, XP!NeverPresidentConvenes,
        X!NeverPresidentRemoves, XP!NeverPresidentRemoves, X!NeverProtectedHead,
        XP!NeverProtectedHead, X!NeverReelected, XP!NeverReelected, X!NeverSelfDeclared,
        XP!NeverSelfDeclared, X!NeverSuccession, XP!NeverSuccession, X!NeverTreaty,
        XP!NeverTreaty, X!NeverTwoTrials, XP!NeverTwoTrials, X!NeverVPVacates,
        XP!NeverVPVacates, X!NeverWar, XP!NeverWar, X!Next, XP!Next, X!NoBehaviour,
        XP!NoBehaviour, X!NoCongressionalAppointment, XP!NoCongressionalAppointment,
        X!NominateHead, XP!NominateHead, X!NotDisqualified, XP!NotDisqualified, X!NotMember,
        XP!NotMember, X!Offences, XP!Offences, X!OfficeSteps, XP!OfficeSteps, X!OfficeVacant,
        XP!OfficeVacant, X!Officers, XP!Officers, X!OneExecutive, XP!OneExecutive, X!OtherSteps,
        XP!OtherSteps, X!OwnOfficer, XP!OwnOfficer, X!Pardon, XP!Pardon, X!PardonReaches,
        XP!PardonReaches, X!PardonScope, XP!PardonScope, X!PresidentRemovesHead,
        XP!PresidentRemovesHead, X!PresidentRemovesInferior, XP!PresidentRemovesInferior,
        X!PresidentVacates, XP!PresidentVacates, X!Purge, XP!Purge, X!RatifyTreaty,
        XP!RatifyTreaty, X!RejectHead, XP!RejectHead, X!RejectTreaty, XP!RejectTreaty,
        X!Removal, XP!Removal, X!Resign, XP!Resign, X!Safety, XP!Safety, X!Seat, XP!Seat,
        X!Spec, XP!Spec, X!SpecLive, XP!SpecLive, X!SpecNoClock, XP!SpecNoClock, X!SpecNoLimit,
        XP!SpecNoLimit, X!TreatiesByTwoThirds, XP!TreatiesByTwoThirds, X!TreatyStates,
        XP!TreatyStates, X!TreatyVote, XP!TreatyVote, X!TrialSteps, XP!TrialSteps, X!TwoPeople,
        XP!TwoPeople, X!TwoThirds, XP!TwoThirds, X!TypeOK, XP!TypeOK, X!UnitaryExecutive,
        XP!UnitaryExecutive, X!VPToAct, XP!VPToAct, X!Vestings, XP!Vestings,
        X!VicePresidentVacates, XP!VicePresidentVacates, X!Votes, XP!Votes, X!WarAuthorised,
        XP!WarAuthorised, X!WarIsCongressional, XP!WarIsCongressional, X!WithinLimit,
        XP!WithinLimit, X!execVars, XP!execVars, X!flagVars, XP!flagVars, X!impVars, XP!impVars,
        X!sideVars, XP!sideVars, X!vars, XP!vars
<1> QED
  BY <1>1, <1>2, <1>3

LEMMA BridgeJ ==
  /\ J!Next = JP!Next
  /\ J!Init = JP!Init
  /\ J!vars = JP!vars
  /\ J!vars' = JP!vars'
<1>1. J!Next = JP!Next
  BY DEF
        J!AbolishCourt, JP!AbolishCourt, J!Abolishable, JP!Abolishable, J!Acquit, JP!Acquit,
        J!AllKinds, JP!AllKinds, J!Appeal, JP!Appeal, J!AppealsCourtsAreAppellate,
        JP!AppealsCourtsAreAppellate, J!AppealsOriginal, JP!AppealsOriginal, J!AppellateDecide,
        JP!AppellateDecide, J!ArticleIII, JP!ArticleIII, J!BenchFitsSeats, JP!BenchFitsSeats,
        J!ByAttrition, JP!ByAttrition, J!CaseRecord, JP!CaseRecord, J!ChiefJusticeSits,
        JP!ChiefJusticeSits, J!ChiefStillFits, JP!ChiefStillFits, J!Close, JP!Close,
        J!CompensationClause, JP!CompensationClause, J!ConfirmChief, JP!ConfirmChief,
        J!ConfirmJudge, JP!ConfirmJudge, J!Congress, JP!Congress, J!Convict, JP!Convict,
        J!ConvictionVote, JP!ConvictionVote, J!CourtsAreEstablished, JP!CourtsAreEstablished,
        J!Criminal, JP!Criminal, J!Decide, JP!Decide, J!Dismiss, JP!Dismiss,
        J!DisqualifiedDoNotSit, JP!DisqualifiedDoNotSit, J!EleventhAmendment,
        JP!EleventhAmendment, J!Eligible, JP!Eligible, J!EstablishCourt, JP!EstablishCourt,
        J!EstablishableTiers, JP!EstablishableTiers, J!ExceptionsBindPending,
        JP!ExceptionsBindPending, J!ExceptionsHonoured, JP!ExceptionsHonoured, J!File, JP!File,
        J!FixedTerm, JP!FixedTerm, J!GoodBehaviour, JP!GoodBehaviour, J!HasOriginalJurisdiction,
        JP!HasOriginalJurisdiction, J!HasVacancy, JP!HasVacancy, J!HouseVotes, JP!HouseVotes,
        J!Impeach, JP!Impeach, J!Impeached, JP!Impeached, J!InferiorTiers, JP!InferiorTiers,
        J!Init, JP!Init, J!IsJudge, JP!IsJudge, J!JudgesAreNotInCongress,
        JP!JudgesAreNotInCongress, J!JuryAndVenue, JP!JuryAndVenue, J!Majority, JP!Majority,
        J!NeverAcquittal, JP!NeverAcquittal, J!NeverArticleITrial, JP!NeverArticleITrial,
        J!NeverChiefJustice, JP!NeverChiefJustice, J!NeverDismissed, JP!NeverDismissed,
        J!NeverDisqualified, JP!NeverDisqualified, J!NeverEnlarged, JP!NeverEnlarged,
        J!NeverOriginalAction, JP!NeverOriginalAction, J!NeverReachesSupremeCourt,
        JP!NeverReachesSupremeCourt, J!NeverSalaryRaised, JP!NeverSalaryRaised,
        J!NeverStrippedWhilePending, JP!NeverStrippedWhilePending, J!NeverTreasonConviction,
        JP!NeverTreasonConviction, J!NeverUnseatedByAbolition, JP!NeverUnseatedByAbolition,
        J!NewCourt, JP!NewCourt, J!Next, JP!Next, J!NoCase, JP!NoCase, J!NoDoubleJeopardy,
        JP!NoDoubleJeopardy, J!NoJudgeOnTwoCourts, JP!NoJudgeOnTwoCourts, J!NominateChief,
        JP!NominateChief, J!NominateJudge, JP!NominateJudge, J!NotAcquitted, JP!NotAcquitted,
        J!NotDisqualified, JP!NotDisqualified, J!NotExcepted, JP!NotExcepted, J!NotInCongress,
        JP!NotInCongress, J!OnArticleIIIBench, JP!OnArticleIIIBench, J!OneSupremeCourt,
        JP!OneSupremeCourt, J!OriginalJurisdiction, JP!OriginalJurisdiction, J!OriginalKinds,
        JP!OriginalKinds, J!PayProtected, JP!PayProtected, J!PublicRights, JP!PublicRights,
        J!PublicRightsOnly, JP!PublicRightsOnly, J!RejectChief, JP!RejectChief, J!RejectJudge,
        JP!RejectJudge, J!Resign, JP!Resign, J!Safety, JP!Safety, J!Seat, JP!Seat,
        J!SenateVotes, JP!SenateVotes, J!SetExceptions, JP!SetExceptions, J!SetSalary,
        JP!SetSalary, J!SetSeats, JP!SetSeats, J!Spec, JP!Spec, J!Status, JP!Status, J!Statute,
        JP!Statute, J!StillEligible, JP!StillEligible, J!StillHeard, JP!StillHeard,
        J!StillVacant, JP!StillVacant, J!SuableState, JP!SuableState, J!SupremeOriginal,
        JP!SupremeOriginal, J!TermExpires, JP!TermExpires, J!Tiers, JP!Tiers, J!TreasonProof,
        JP!TreasonProof, J!TreasonProven, JP!TreasonProven, J!TrialByJury, JP!TrialByJury,
        J!TriedWhereCommitted, JP!TriedWhereCommitted, J!TwoThirds, JP!TwoThirds, J!TypeOK,
        JP!TypeOK, J!Verdicts, JP!Verdicts, J!courtVars, JP!courtVars, J!flagVars, JP!flagVars,
        J!impVars, JP!impVars, J!judgeVars, JP!judgeVars, J!vars, JP!vars, J!Cardinality,
        JP!Cardinality, J!IsFiniteSet, JP!IsFiniteSet
<1>2. J!Init = JP!Init
  BY DEF
        J!AbolishCourt, JP!AbolishCourt, J!Abolishable, JP!Abolishable, J!Acquit, JP!Acquit,
        J!AllKinds, JP!AllKinds, J!Appeal, JP!Appeal, J!AppealsCourtsAreAppellate,
        JP!AppealsCourtsAreAppellate, J!AppealsOriginal, JP!AppealsOriginal, J!AppellateDecide,
        JP!AppellateDecide, J!ArticleIII, JP!ArticleIII, J!BenchFitsSeats, JP!BenchFitsSeats,
        J!ByAttrition, JP!ByAttrition, J!CaseRecord, JP!CaseRecord, J!ChiefJusticeSits,
        JP!ChiefJusticeSits, J!ChiefStillFits, JP!ChiefStillFits, J!Close, JP!Close,
        J!CompensationClause, JP!CompensationClause, J!ConfirmChief, JP!ConfirmChief,
        J!ConfirmJudge, JP!ConfirmJudge, J!Congress, JP!Congress, J!Convict, JP!Convict,
        J!ConvictionVote, JP!ConvictionVote, J!CourtsAreEstablished, JP!CourtsAreEstablished,
        J!Criminal, JP!Criminal, J!Decide, JP!Decide, J!Dismiss, JP!Dismiss,
        J!DisqualifiedDoNotSit, JP!DisqualifiedDoNotSit, J!EleventhAmendment,
        JP!EleventhAmendment, J!Eligible, JP!Eligible, J!EstablishCourt, JP!EstablishCourt,
        J!EstablishableTiers, JP!EstablishableTiers, J!ExceptionsBindPending,
        JP!ExceptionsBindPending, J!ExceptionsHonoured, JP!ExceptionsHonoured, J!File, JP!File,
        J!FixedTerm, JP!FixedTerm, J!GoodBehaviour, JP!GoodBehaviour, J!HasOriginalJurisdiction,
        JP!HasOriginalJurisdiction, J!HasVacancy, JP!HasVacancy, J!HouseVotes, JP!HouseVotes,
        J!Impeach, JP!Impeach, J!Impeached, JP!Impeached, J!InferiorTiers, JP!InferiorTiers,
        J!Init, JP!Init, J!IsJudge, JP!IsJudge, J!JudgesAreNotInCongress,
        JP!JudgesAreNotInCongress, J!JuryAndVenue, JP!JuryAndVenue, J!Majority, JP!Majority,
        J!NeverAcquittal, JP!NeverAcquittal, J!NeverArticleITrial, JP!NeverArticleITrial,
        J!NeverChiefJustice, JP!NeverChiefJustice, J!NeverDismissed, JP!NeverDismissed,
        J!NeverDisqualified, JP!NeverDisqualified, J!NeverEnlarged, JP!NeverEnlarged,
        J!NeverOriginalAction, JP!NeverOriginalAction, J!NeverReachesSupremeCourt,
        JP!NeverReachesSupremeCourt, J!NeverSalaryRaised, JP!NeverSalaryRaised,
        J!NeverStrippedWhilePending, JP!NeverStrippedWhilePending, J!NeverTreasonConviction,
        JP!NeverTreasonConviction, J!NeverUnseatedByAbolition, JP!NeverUnseatedByAbolition,
        J!NewCourt, JP!NewCourt, J!Next, JP!Next, J!NoCase, JP!NoCase, J!NoDoubleJeopardy,
        JP!NoDoubleJeopardy, J!NoJudgeOnTwoCourts, JP!NoJudgeOnTwoCourts, J!NominateChief,
        JP!NominateChief, J!NominateJudge, JP!NominateJudge, J!NotAcquitted, JP!NotAcquitted,
        J!NotDisqualified, JP!NotDisqualified, J!NotExcepted, JP!NotExcepted, J!NotInCongress,
        JP!NotInCongress, J!OnArticleIIIBench, JP!OnArticleIIIBench, J!OneSupremeCourt,
        JP!OneSupremeCourt, J!OriginalJurisdiction, JP!OriginalJurisdiction, J!OriginalKinds,
        JP!OriginalKinds, J!PayProtected, JP!PayProtected, J!PublicRights, JP!PublicRights,
        J!PublicRightsOnly, JP!PublicRightsOnly, J!RejectChief, JP!RejectChief, J!RejectJudge,
        JP!RejectJudge, J!Resign, JP!Resign, J!Safety, JP!Safety, J!Seat, JP!Seat,
        J!SenateVotes, JP!SenateVotes, J!SetExceptions, JP!SetExceptions, J!SetSalary,
        JP!SetSalary, J!SetSeats, JP!SetSeats, J!Spec, JP!Spec, J!Status, JP!Status, J!Statute,
        JP!Statute, J!StillEligible, JP!StillEligible, J!StillHeard, JP!StillHeard,
        J!StillVacant, JP!StillVacant, J!SuableState, JP!SuableState, J!SupremeOriginal,
        JP!SupremeOriginal, J!TermExpires, JP!TermExpires, J!Tiers, JP!Tiers, J!TreasonProof,
        JP!TreasonProof, J!TreasonProven, JP!TreasonProven, J!TrialByJury, JP!TrialByJury,
        J!TriedWhereCommitted, JP!TriedWhereCommitted, J!TwoThirds, JP!TwoThirds, J!TypeOK,
        JP!TypeOK, J!Verdicts, JP!Verdicts, J!courtVars, JP!courtVars, J!flagVars, JP!flagVars,
        J!impVars, JP!impVars, J!judgeVars, JP!judgeVars, J!vars, JP!vars, J!Cardinality,
        JP!Cardinality, J!IsFiniteSet, JP!IsFiniteSet
<1>3. J!vars = JP!vars /\ J!vars' = JP!vars'
  BY DEF
        J!AbolishCourt, JP!AbolishCourt, J!Abolishable, JP!Abolishable, J!Acquit, JP!Acquit,
        J!AllKinds, JP!AllKinds, J!Appeal, JP!Appeal, J!AppealsCourtsAreAppellate,
        JP!AppealsCourtsAreAppellate, J!AppealsOriginal, JP!AppealsOriginal, J!AppellateDecide,
        JP!AppellateDecide, J!ArticleIII, JP!ArticleIII, J!BenchFitsSeats, JP!BenchFitsSeats,
        J!ByAttrition, JP!ByAttrition, J!CaseRecord, JP!CaseRecord, J!ChiefJusticeSits,
        JP!ChiefJusticeSits, J!ChiefStillFits, JP!ChiefStillFits, J!Close, JP!Close,
        J!CompensationClause, JP!CompensationClause, J!ConfirmChief, JP!ConfirmChief,
        J!ConfirmJudge, JP!ConfirmJudge, J!Congress, JP!Congress, J!Convict, JP!Convict,
        J!ConvictionVote, JP!ConvictionVote, J!CourtsAreEstablished, JP!CourtsAreEstablished,
        J!Criminal, JP!Criminal, J!Decide, JP!Decide, J!Dismiss, JP!Dismiss,
        J!DisqualifiedDoNotSit, JP!DisqualifiedDoNotSit, J!EleventhAmendment,
        JP!EleventhAmendment, J!Eligible, JP!Eligible, J!EstablishCourt, JP!EstablishCourt,
        J!EstablishableTiers, JP!EstablishableTiers, J!ExceptionsBindPending,
        JP!ExceptionsBindPending, J!ExceptionsHonoured, JP!ExceptionsHonoured, J!File, JP!File,
        J!FixedTerm, JP!FixedTerm, J!GoodBehaviour, JP!GoodBehaviour, J!HasOriginalJurisdiction,
        JP!HasOriginalJurisdiction, J!HasVacancy, JP!HasVacancy, J!HouseVotes, JP!HouseVotes,
        J!Impeach, JP!Impeach, J!Impeached, JP!Impeached, J!InferiorTiers, JP!InferiorTiers,
        J!Init, JP!Init, J!IsJudge, JP!IsJudge, J!JudgesAreNotInCongress,
        JP!JudgesAreNotInCongress, J!JuryAndVenue, JP!JuryAndVenue, J!Majority, JP!Majority,
        J!NeverAcquittal, JP!NeverAcquittal, J!NeverArticleITrial, JP!NeverArticleITrial,
        J!NeverChiefJustice, JP!NeverChiefJustice, J!NeverDismissed, JP!NeverDismissed,
        J!NeverDisqualified, JP!NeverDisqualified, J!NeverEnlarged, JP!NeverEnlarged,
        J!NeverOriginalAction, JP!NeverOriginalAction, J!NeverReachesSupremeCourt,
        JP!NeverReachesSupremeCourt, J!NeverSalaryRaised, JP!NeverSalaryRaised,
        J!NeverStrippedWhilePending, JP!NeverStrippedWhilePending, J!NeverTreasonConviction,
        JP!NeverTreasonConviction, J!NeverUnseatedByAbolition, JP!NeverUnseatedByAbolition,
        J!NewCourt, JP!NewCourt, J!Next, JP!Next, J!NoCase, JP!NoCase, J!NoDoubleJeopardy,
        JP!NoDoubleJeopardy, J!NoJudgeOnTwoCourts, JP!NoJudgeOnTwoCourts, J!NominateChief,
        JP!NominateChief, J!NominateJudge, JP!NominateJudge, J!NotAcquitted, JP!NotAcquitted,
        J!NotDisqualified, JP!NotDisqualified, J!NotExcepted, JP!NotExcepted, J!NotInCongress,
        JP!NotInCongress, J!OnArticleIIIBench, JP!OnArticleIIIBench, J!OneSupremeCourt,
        JP!OneSupremeCourt, J!OriginalJurisdiction, JP!OriginalJurisdiction, J!OriginalKinds,
        JP!OriginalKinds, J!PayProtected, JP!PayProtected, J!PublicRights, JP!PublicRights,
        J!PublicRightsOnly, JP!PublicRightsOnly, J!RejectChief, JP!RejectChief, J!RejectJudge,
        JP!RejectJudge, J!Resign, JP!Resign, J!Safety, JP!Safety, J!Seat, JP!Seat,
        J!SenateVotes, JP!SenateVotes, J!SetExceptions, JP!SetExceptions, J!SetSalary,
        JP!SetSalary, J!SetSeats, JP!SetSeats, J!Spec, JP!Spec, J!Status, JP!Status, J!Statute,
        JP!Statute, J!StillEligible, JP!StillEligible, J!StillHeard, JP!StillHeard,
        J!StillVacant, JP!StillVacant, J!SuableState, JP!SuableState, J!SupremeOriginal,
        JP!SupremeOriginal, J!TermExpires, JP!TermExpires, J!Tiers, JP!Tiers, J!TreasonProof,
        JP!TreasonProof, J!TreasonProven, JP!TreasonProven, J!TrialByJury, JP!TrialByJury,
        J!TriedWhereCommitted, JP!TriedWhereCommitted, J!TwoThirds, JP!TwoThirds, J!TypeOK,
        JP!TypeOK, J!Verdicts, JP!Verdicts, J!courtVars, JP!courtVars, J!flagVars, JP!flagVars,
        J!impVars, JP!impVars, J!judgeVars, JP!judgeVars, J!vars, JP!vars, J!Cardinality,
        JP!Cardinality, J!IsFiniteSet, JP!IsFiniteSet
<1> QED
  BY <1>1, <1>2, <1>3

-----------------------------------------------------------------------------
(* The three modules' assumptions on the constants, as each instance reads *)
(* them. The prover takes an instanced module's ASSUMEs as given; these    *)
(* lemmas show that each follows from this module's own.                   *)

LEMMA FSOps ==
  /\ \A S : CP!IsFiniteSet(S) = IsFiniteSet(S)
  /\ \A S : JP!IsFiniteSet(S) = IsFiniteSet(S)
BY DEF CP!IsFiniteSet, JP!IsFiniteSet, IsFiniteSet

LEMMA CAssumptions ==
  /\ CP!MutKnown /\ CP!CongressPersons /\ CP!OneChamberEach /\ CP!EligiblePersons
  /\ CP!RevenueAreBills /\ CP!SuffrageAreAmendments /\ CP!NoOneIsNoPerson /\ CP!FiniteBodies
BY MutKnown, CongressWF, EligibleWF, RevenueWF, SuffrageWF, NoOneWF, FiniteWF, FSOps
   DEF CP!MutKnown, CP!CongressPersons, CP!OneChamberEach, CP!EligiblePersons,
       CP!RevenueAreBills, CP!SuffrageAreAmendments, CP!NoOneIsNoPerson, CP!FiniteBodies,
       CP!Mutations, CMut, COnly, Muts

LEMMA XAssumptions ==
  /\ XP!MutKnown /\ XP!CongressWF /\ XP!EligibleWF /\ XP!NoOneWF /\ XP!ChartersWF
  /\ XP!ActingLimitWF
<1>1. X!CharterRecord = XP!CharterRecord
  BY DEF X!CharterRecord, XP!CharterRecord, X!Branches, XP!Branches, X!Removal, XP!Removal,
         X!Vestings, XP!Vestings
<1> QED
  BY <1>1, MutKnown, CongressWF, EligibleWF, NoOneWF, ChartersWF, ActingLimitWF
     DEF XP!MutKnown, XP!CongressWF, XP!EligibleWF, XP!NoOneWF, XP!ChartersWF,
         XP!ActingLimitWF, XP!Mutations, XMut, XOnly, Muts

LEMMA JAssumptions ==
  /\ JP!SupremeCourtWF /\ JP!NoOneWF /\ JP!PersonsFinite /\ JP!CongressWF /\ JP!KindsWF
<1>1. J!AllKinds = JP!AllKinds
  BY DEF J!AllKinds, JP!AllKinds
<1> QED
  BY <1>1, SupremeCourtWF, NoOneWF, FiniteWF, CongressWF, KindsWF, FSOps
     DEF JP!SupremeCourtWF, JP!NoOneWF, JP!PersonsFinite, JP!CongressWF, JP!KindsWF

-----------------------------------------------------------------------------
(* The repeated conjuncts restrict nothing: each "alone" group's actions   *)
(* already leave the shared variables as the group says.                   *)

LEMMA FrameCAlone ==
  ASSUME \/ \E b \in Bills :
              \/ \E c \in C!Chambers : C!Introduce(b, c)
              \/ \E c \in C!Chambers : \E n \in C!VotesIn(c) : C!PassChamber(b, c, n)
              \/ C!Sign(b) \/ C!Veto(b)
              \/ C!BecomeLawUnsigned(b) \/ C!PocketVeto(b) \/ C!FailOverride(b)
              \/ \E c \in C!Chambers : \E n \in C!VotesIn(c) : C!Override(b, c, n)
         \/ C!RejectVP
         \/ \E p \in Persons : C!NominateVP(p)
         \/ \E o \in Offices :
              \/ \E p \in Persons : C!Nominate(o, p) \/ C!RecessAppoint(o, p)
              \/ \E n \in C!VotesIn("Senate") : C!Consent(o, n)
              \/ C!Reject(o) \/ C!OfficerResigns(o)
         \/ \E a \in Amendments :
              \/ \E h \in C!VotesIn("House"), s \in C!VotesIn("Senate") :
                   C!ProposeByCongress(a, h, s)
              \/ \E n \in C!StateVotes : C!ProposeByConvention(a, n)
              \/ \E n \in C!StateVotes : C!Ratify(a, n)
  PROVE  UNCHANGED shared
BY DEF shared, C!Introduce, C!PassChamber, C!Sign, C!Veto, C!BecomeLawUnsigned, C!PocketVeto,
       C!FailOverride, C!Override, C!RejectVP, C!NominateVP, C!Nominate, C!RecessAppoint,
       C!Consent, C!Reject, C!OfficerResigns, C!ProposeByCongress, C!ProposeByConvention,
       C!Ratify, C!billVars, C!execVars, C!apptVars, C!impVars, C!flagVars

LEMMA FrameXAlone ==
  ASSUME \/ X!DeclareInability \/ X!CabinetDeclares \/ X!DeclareAble
         \/ \E v \in X!Votes : X!CongressDecides(v)
         \/ X!AgencySteps
         \/ \E v \in X!Votes : X!DeclareWar(v)
         \/ \E k \in X!Offences : X!Pardon(k)
         \/ \E t \in Treaties : X!Negotiate(t)
         \/ \E t \in Treaties, v \in X!Votes : X!RatifyTreaty(t, v)
         \/ \E t \in Treaties : X!RejectTreaty(t)
  PROVE  UNCHANGED shared
BY DEF shared, X!DeclareInability, X!CabinetDeclares, X!DeclareAble, X!CongressDecides,
       X!AgencySteps, X!CreateAgency, X!AbolishAgency, X!NominateHead, X!ConfirmHead,
       X!RejectHead, X!AppointInferior, X!ActAsHead, X!ActingTick, X!ActingExpires,
       X!PresidentRemovesHead, X!PresidentRemovesInferior, X!CongressRemovesHead, X!Resign,
       X!DeclareWar, X!Pardon, X!Negotiate, X!RatifyTreaty, X!RejectTreaty,
       X!execVars, X!sideVars, X!impVars, X!flagVars

LEMMA FrameJAlone ==
  /\ \A c \in CourtIds, t \in J!Tiers, st \in States \cup {"None"},
        h \in J!HouseVotes, s \in J!SenateVotes :
        J!EstablishCourt(c, t, st, h, s) => UNCHANGED trial
  /\ \A c \in CourtIds, h \in J!HouseVotes, s \in J!SenateVotes :
        J!AbolishCourt(c, h, s) => UNCHANGED trial
  /\ \A c \in CourtIds, n \in 1..MaxSeats, h \in J!HouseVotes, s \in J!SenateVotes :
        J!SetSeats(c, n, h, s) => UNCHANGED trial
  /\ \A c \in CourtIds, n \in 0..MaxSalary, h \in J!HouseVotes, s \in J!SenateVotes :
        J!SetSalary(c, n, h, s) => UNCHANGED trial
  /\ \A E \in SUBSET Kinds, h \in J!HouseVotes, s \in J!SenateVotes :
        J!SetExceptions(E, h, s) => UNCHANGED trial
  /\ \A c \in CourtIds, p \in Persons : J!NominateJudge(c, p) => UNCHANGED trial
  /\ \A c \in CourtIds, n \in J!SenateVotes : J!ConfirmJudge(c, n) => UNCHANGED trial
  /\ \A c \in CourtIds : J!RejectJudge(c) => UNCHANGED trial
  /\ \A p \in Persons : J!NominateChief(p) => UNCHANGED trial
  /\ \A n \in J!SenateVotes : J!ConfirmChief(n) => UNCHANGED trial
  /\ J!RejectChief => UNCHANGED trial
  /\ \A c \in CourtIds, p \in Persons : J!Resign(c, p) => UNCHANGED trial
  /\ \A c \in CourtIds, p \in Persons : J!TermExpires(c, p) => UNCHANGED trial
  /\ \A x \in Cases, k \in Kinds, c \in CourtIds, st \in States \cup {"None"} :
        J!File(x, k, c, st) => UNCHANGED trial
  /\ \A x \in Cases, j \in BOOLEAN, w \in 0..2, conf \in BOOLEAN, v \in J!Verdicts :
        J!Decide(x, j, w, conf, v) => UNCHANGED trial
  /\ \A x \in Cases, c \in CourtIds : J!Appeal(x, c) => UNCHANGED trial
  /\ \A x \in Cases, v \in J!Verdicts : J!AppellateDecide(x, v) => UNCHANGED trial
  /\ \A x \in Cases : J!Dismiss(x) => UNCHANGED trial
  /\ \A x \in Cases : J!Close(x) => UNCHANGED trial
<1> USE DEF trial, J!courtVars, J!judgeVars, J!impVars, J!flagVars
<1>1. \A c \in CourtIds, t \in J!Tiers, st \in States \cup {"None"},
        h \in J!HouseVotes, s \in J!SenateVotes :
        J!EstablishCourt(c, t, st, h, s) => UNCHANGED trial
  BY DEF J!EstablishCourt
<1>2. \A c \in CourtIds, h \in J!HouseVotes, s \in J!SenateVotes :
        J!AbolishCourt(c, h, s) => UNCHANGED trial
  BY DEF J!AbolishCourt
<1>3. \A c \in CourtIds, n \in 1..MaxSeats, h \in J!HouseVotes, s \in J!SenateVotes :
        J!SetSeats(c, n, h, s) => UNCHANGED trial
  BY DEF J!SetSeats
<1>4. \A c \in CourtIds, n \in 0..MaxSalary, h \in J!HouseVotes, s \in J!SenateVotes :
        J!SetSalary(c, n, h, s) => UNCHANGED trial
  BY DEF J!SetSalary
<1>5. \A E \in SUBSET Kinds, h \in J!HouseVotes, s \in J!SenateVotes :
        J!SetExceptions(E, h, s) => UNCHANGED trial
  BY DEF J!SetExceptions
<1>6. \A c \in CourtIds, p \in Persons : J!NominateJudge(c, p) => UNCHANGED trial
  BY DEF J!NominateJudge
<1>7. \A c \in CourtIds, n \in J!SenateVotes : J!ConfirmJudge(c, n) => UNCHANGED trial
  BY DEF J!ConfirmJudge
<1>8. \A c \in CourtIds : J!RejectJudge(c) => UNCHANGED trial
  BY DEF J!RejectJudge
<1>9. \A p \in Persons : J!NominateChief(p) => UNCHANGED trial
  BY DEF J!NominateChief
<1>10. \A n \in J!SenateVotes : J!ConfirmChief(n) => UNCHANGED trial
  BY DEF J!ConfirmChief
<1>11. J!RejectChief => UNCHANGED trial
  BY DEF J!RejectChief
<1>12. \A c \in CourtIds, p \in Persons : J!Resign(c, p) => UNCHANGED trial
  BY DEF J!Resign
<1>13. \A c \in CourtIds, p \in Persons : J!TermExpires(c, p) => UNCHANGED trial
  BY DEF J!TermExpires
<1>14. \A x \in Cases, k \in Kinds, c \in CourtIds, st \in States \cup {"None"} :
        J!File(x, k, c, st) => UNCHANGED trial
  BY DEF J!File
<1>15. \A x \in Cases, j \in BOOLEAN, w \in 0..2, conf \in BOOLEAN, v \in J!Verdicts :
        J!Decide(x, j, w, conf, v) => UNCHANGED trial
  BY DEF J!Decide
<1>16. \A x \in Cases, c \in CourtIds : J!Appeal(x, c) => UNCHANGED trial
  BY DEF J!Appeal
<1>17. \A x \in Cases, v \in J!Verdicts : J!AppellateDecide(x, v) => UNCHANGED trial
  BY DEF J!AppellateDecide
<1>18. \A x \in Cases : J!Dismiss(x) => UNCHANGED trial
  BY DEF J!Dismiss
<1>19. \A x \in Cases : J!Close(x) => UNCHANGED trial
  BY DEF J!Close
<1> QED
  BY <1>1, <1>2, <1>3, <1>4, <1>5, <1>6, <1>7, <1>8, <1>9, <1>10, <1>11, <1>12, <1>13,
     <1>14, <1>15, <1>16, <1>17, <1>18, <1>19

LEMMA FrameTogether ==
  /\ \A p, v \in Persons : C!Elect(p, v) => UNCHANGED trial
  /\ C!PresidentVacates => UNCHANGED trial
  /\ C!VicePresidentVacates => UNCHANGED trial
  /\ C!Adjourn => UNCHANGED trial
  /\ C!Convene => UNCHANGED trial
BY DEF trial, C!Elect, C!PresidentVacates, C!VicePresidentVacates, C!Adjourn, C!Convene,
       C!impVars

LEMMA FrameImpeach ==
  ASSUME NEW p \in Persons
  PROVE  /\ \A n \in C!VotesIn("House") : C!Impeach(p, n) => Impeaches(p)
         /\ X!Impeach(p) => Impeaches(p)
         /\ \A n \in J!HouseVotes :
              J!Impeach(p, n) => /\ impeached' = impeached \cup {p}
                                 /\ UNCHANGED <<disqualified, jOwn>>
<1>1. \A n \in C!VotesIn("House") : C!Impeach(p, n) => Impeaches(p)
  BY DEF Impeaches, C!Impeach, C!execVars, C!billVars
<1>2. X!Impeach(p) => Impeaches(p)
  BY DEF Impeaches, X!Impeach, X!execVars, X!sideVars
<1>3. \A n \in J!HouseVotes :
         J!Impeach(p, n) => /\ impeached' = impeached \cup {p}
                            /\ UNCHANGED <<disqualified, jOwn>>
  BY DEF J!Impeach, jOwn, J!courtVars, J!judgeVars, J!flagVars
<1> QED
  BY <1>1, <1>2, <1>3

LEMMA FrameConfirmVP ==
  \A h \in C!VotesIn("House"), s \in C!VotesIn("Senate") :
     C!ConfirmVP(h, s) => /\ vicePresident' = vpNominee
                          /\ UNCHANGED <<president, impeached, disqualified, inSession>>
BY DEF C!ConfirmVP, C!billVars, C!impVars

-----------------------------------------------------------------------------
(* What a step of this module is to each of the three: a step of its own,  *)
(* a stutter, or one of the few steps of another module that write a       *)
(* shared variable.                                                        *)

LEMMA StepC ==
  ASSUME Mut # "M_SEPARATE_TRIALS", [Next]_vars
  PROVE  \/ [CP!Next]_CP!vars
         \/ \E p \in Persons : ImpeachX(p) \/ ImpeachJ(p)
<1> USE DEF shared, cOwn, xOwn, jOwn, trial
<1>1. ASSUME UNCHANGED vars PROVE UNCHANGED C!vars
  BY <1>1 DEF vars, C!vars, C!billVars, C!execVars, C!apptVars, C!impVars, C!flagVars
<1>2. ASSUME NEW p \in Persons, NEW v \in Persons, Elect(p, v) PROVE C!Next
  BY <1>2 DEF Elect, C!Next
<1>3. ASSUME PresidentVacates \/ VicePresidentVacates \/ Adjourn \/ Convene
             \/ ConveneByPresident
      PROVE  C!Next
  BY <1>3 DEF PresidentVacates, VicePresidentVacates, Adjourn, Convene, ConveneByPresident,
              C!Next
<1>4. ASSUME NEW p \in Persons, Impeach(p) PROVE C!Next \/ ImpeachX(p) \/ ImpeachJ(p)
  BY <1>4 DEF Impeach, ImpeachC, C!Next
<1>5. ASSUME NEW p \in Persons, Acquit(p) PROVE C!Next
  BY <1>5 DEF Acquit, C!Next
<1>6. ASSUME NEW p \in Persons, NEW dq \in BOOLEAN, Convict(p, dq) PROVE C!Next
  BY <1>6 DEF Convict, ConvictTogether, C!Next
<1>7. ASSUME ConfirmVP PROVE C!Next
  BY <1>7 DEF ConfirmVP, C!Next
<1>8. ASSUME CAlone PROVE C!Next
  BY <1>8 DEF CAlone, C!Next
<1>9. ASSUME XAlone \/ JAlone PROVE UNCHANGED C!vars
  BY <1>9 DEF XAlone, JAlone, C!vars, C!billVars, C!execVars, C!apptVars, C!impVars,
              C!flagVars
<1>10. \/ [C!Next]_C!vars
       \/ \E p \in Persons : ImpeachX(p) \/ ImpeachJ(p)
  BY <1>1, <1>2, <1>3, <1>4, <1>5, <1>6, <1>7, <1>8, <1>9 DEF Next
<1> QED
  BY <1>10, BridgeC

LEMMA StepX ==
  ASSUME Mut # "M_SEPARATE_TRIALS", [Next]_vars
  PROVE  \/ [XP!Next]_XP!vars
         \/ ConfirmVP
         \/ \E p \in Persons : ImpeachC(p) \/ ImpeachJ(p)
<1> USE DEF shared, cOwn, xOwn, jOwn, trial
<1>1. ASSUME UNCHANGED vars PROVE UNCHANGED X!vars
  BY <1>1 DEF vars, X!vars, X!execVars, X!sideVars, X!impVars, X!flagVars
<1>2. ASSUME NEW p \in Persons, NEW v \in Persons, Elect(p, v) PROVE X!Next
  BY <1>2 DEF Elect, X!Next, X!OfficeSteps
<1>3. ASSUME PresidentVacates \/ VicePresidentVacates \/ Adjourn \/ Convene
             \/ ConveneByPresident
      PROVE  X!Next
  BY <1>3 DEF PresidentVacates, VicePresidentVacates, Adjourn, Convene, ConveneByPresident,
              X!Next, X!OfficeSteps, X!OtherSteps
<1>4. ASSUME NEW p \in Persons, Impeach(p) PROVE X!Next \/ ImpeachC(p) \/ ImpeachJ(p)
  BY <1>4 DEF Impeach, ImpeachX, X!Next, X!TrialSteps
<1>5. ASSUME NEW p \in Persons, Acquit(p) PROVE X!Next
  BY <1>5 DEF Acquit, X!Next, X!TrialSteps
<1>6. ASSUME NEW p \in Persons, NEW dq \in BOOLEAN, Convict(p, dq) PROVE X!Next
  BY <1>6 DEF Convict, ConvictTogether, X!Next, X!TrialSteps
<1>7. ASSUME XAlone PROVE X!Next
  BY <1>7 DEF XAlone, X!Next, X!OfficeSteps, X!OtherSteps
<1>8. ASSUME CAlone \/ JAlone PROVE UNCHANGED X!vars
  BY <1>8 DEF CAlone, JAlone, X!vars, X!execVars, X!sideVars, X!impVars, X!flagVars
<1>9. \/ [X!Next]_X!vars
      \/ ConfirmVP
      \/ \E p \in Persons : ImpeachC(p) \/ ImpeachJ(p)
  BY <1>1, <1>2, <1>3, <1>4, <1>5, <1>6, <1>7, <1>8 DEF Next
<1> QED
  BY <1>9, BridgeX

LEMMA StepJ ==
  ASSUME Mut # "M_SEPARATE_TRIALS", [Next]_vars
  PROVE  \/ [JP!Next]_JP!vars
         \/ \E p \in Persons : ImpeachC(p) \/ ImpeachX(p)
<1> USE DEF shared, cOwn, xOwn, jOwn, trial
<1>1. ASSUME UNCHANGED vars PROVE UNCHANGED J!vars
  BY <1>1 DEF vars, J!vars, J!courtVars, J!judgeVars, J!impVars, J!flagVars
<1>2. ASSUME NEW p \in Persons, NEW v \in Persons, Elect(p, v) PROVE UNCHANGED J!vars
  BY <1>2 DEF Elect, J!vars, J!courtVars, J!judgeVars, J!impVars, J!flagVars
<1>3. ASSUME PresidentVacates \/ VicePresidentVacates \/ Adjourn \/ Convene
             \/ ConveneByPresident \/ ConfirmVP \/ CAlone \/ XAlone
      PROVE  UNCHANGED J!vars
  BY <1>3 DEF PresidentVacates, VicePresidentVacates, Adjourn, Convene, ConveneByPresident,
              ConfirmVP, CAlone, XAlone, J!vars, J!courtVars, J!judgeVars, J!impVars,
              J!flagVars
<1>4. ASSUME NEW p \in Persons, Impeach(p) PROVE J!Next \/ ImpeachC(p) \/ ImpeachX(p)
  BY <1>4 DEF Impeach, ImpeachJ, J!Next
<1>5. ASSUME NEW p \in Persons, Acquit(p) PROVE J!Next
  BY <1>5 DEF Acquit, J!Next
<1>6. ASSUME NEW p \in Persons, NEW dq \in BOOLEAN, Convict(p, dq) PROVE J!Next
  BY <1>6 DEF Convict, ConvictTogether, J!Next
<1>7. ASSUME JAlone PROVE J!Next
  BY <1>7 DEF JAlone, J!Next
<1>8. \/ [J!Next]_J!vars
      \/ \E p \in Persons : ImpeachC(p) \/ ImpeachX(p)
  BY <1>1, <1>2, <1>3, <1>4, <1>5, <1>6, <1>7 DEF Next
<1> QED
  BY <1>8, BridgeJ

LEMMA InitAll == Init => CP!Init /\ XP!Init /\ JP!Init
BY BridgeC, BridgeX, BridgeJ DEF Init

-----------------------------------------------------------------------------
(* Constitution.tla in company. Each lemma is the module's own step lemma  *)
(* where the step is the module's, and a frame argument where another      *)
(* module impeaches: nothing of Constitution.tla's changes but impeached.  *)

LEMMA C_TypeOK ==
  ASSUME Mut # "M_SEPARATE_TRIALS",
         CP!TypeOK,
         [Next]_vars
  PROVE  CP!TypeOK'
<1>1. ASSUME [CP!Next]_CP!vars PROVE CP!TypeOK'
  BY <1>1, CP!NextTypeOK, CAssumptions
<1>2. ASSUME NEW p \in Persons, ImpeachX(p) \/ ImpeachJ(p) PROVE CP!TypeOK'
  BY <1>2 DEF ImpeachX, ImpeachJ, Impeaches, cOwn,
        CP!BillRec, CP!Hows, CP!Override, CP!TypeOK, CP!apptVars, CP!execVars, CP!impVars
<1> QED
  BY <1>1, <1>2, StepC

LEMMA C_Bicameralism ==
  ASSUME Mut # "M_SEPARATE_TRIALS",
         CMut # "M_UNICAMERAL",
         CP!TypeOK,
         CP!Bicameralism,
         [Next]_vars
  PROVE  CP!Bicameralism'
<1>1. ASSUME [CP!Next]_CP!vars PROVE CP!Bicameralism'
  BY <1>1, CP!NextBicameralism, CAssumptions
<1>2. ASSUME NEW p \in Persons, ImpeachX(p) \/ ImpeachJ(p) PROVE CP!Bicameralism'
  BY <1>2 DEF ImpeachX, ImpeachJ, Impeaches, cOwn,
        CP!Bicameralism
<1> QED
  BY <1>1, <1>2, StepC

LEMMA C_Origination ==
  ASSUME Mut # "M_SEPARATE_TRIALS",
         CMut # "M_ORIGIN",
         CP!TypeOK,
         CP!Origination,
         [Next]_vars
  PROVE  CP!Origination'
<1>1. ASSUME [CP!Next]_CP!vars PROVE CP!Origination'
  BY <1>1, CP!NextOrigination, CAssumptions
<1>2. ASSUME NEW p \in Persons, ImpeachX(p) \/ ImpeachJ(p) PROVE CP!Origination'
  BY <1>2 DEF ImpeachX, ImpeachJ, Impeaches, cOwn,
        CP!Origination
<1> QED
  BY <1>1, <1>2, StepC

LEMMA C_Presentment ==
  ASSUME Mut # "M_SEPARATE_TRIALS",
         CMut # "M_OVR_ONE_HOUSE",
         CMut # "M_OVR_VOTE",
         CP!TypeOK,
         CP!Presentment,
         [Next]_vars
  PROVE  CP!Presentment'
<1>1. ASSUME [CP!Next]_CP!vars PROVE CP!Presentment'
  BY <1>1, CP!NextPresentment, CAssumptions
<1>2. ASSUME NEW p \in Persons, ImpeachX(p) \/ ImpeachJ(p) PROVE CP!Presentment'
  BY <1>2 DEF ImpeachX, ImpeachJ, Impeaches, cOwn,
        CP!Override, CP!Presentment, CP!apptVars, CP!execVars, CP!impVars
<1> QED
  BY <1>1, <1>2, StepC

LEMMA C_TenDayRule ==
  ASSUME Mut # "M_SEPARATE_TRIALS",
         CMut # "M_NO_POCKET",
         CMut # "M_POCKET_SITTING",
         CP!TypeOK,
         CP!TenDayRule,
         [Next]_vars
  PROVE  CP!TenDayRule'
<1>1. ASSUME [CP!Next]_CP!vars PROVE CP!TenDayRule'
  BY <1>1, CP!NextTenDayRule, CAssumptions
<1>2. ASSUME NEW p \in Persons, ImpeachX(p) \/ ImpeachJ(p) PROVE CP!TenDayRule'
  BY <1>2 DEF ImpeachX, ImpeachJ, Impeaches, cOwn,
        CP!TenDayRule
<1> QED
  BY <1>1, <1>2, StepC

LEMMA C_ConvictionTwoThirds ==
  ASSUME Mut # "M_SEPARATE_TRIALS",
         CMut # "M_CONVICT_VOTE",
         CP!TypeOK,
         CP!ConvictionTwoThirds,
         [Next]_vars
  PROVE  CP!ConvictionTwoThirds'
<1>1. ASSUME [CP!Next]_CP!vars PROVE CP!ConvictionTwoThirds'
  BY <1>1, CP!NextConvictionTwoThirds, CAssumptions
<1>2. ASSUME NEW p \in Persons, ImpeachX(p) \/ ImpeachJ(p) PROVE CP!ConvictionTwoThirds'
  BY <1>2 DEF ImpeachX, ImpeachJ, Impeaches, cOwn,
        CP!ConvictionTwoThirds
<1> QED
  BY <1>1, <1>2, StepC

LEMMA C_TwoTermLimit ==
  ASSUME Mut # "M_SEPARATE_TRIALS",
         CMut # "M_XXII",
         CP!TypeOK,
         CP!TwoTermLimit,
         [Next]_vars
  PROVE  CP!TwoTermLimit'
<1>1. ASSUME [CP!Next]_CP!vars PROVE CP!TwoTermLimit'
  BY <1>1, CP!NextTwoTermLimit, CAssumptions
<1>2. ASSUME NEW p \in Persons, ImpeachX(p) \/ ImpeachJ(p) PROVE CP!TwoTermLimit'
  BY <1>2 DEF ImpeachX, ImpeachJ, Impeaches, cOwn,
        CP!TwoTermLimit
<1> QED
  BY <1>1, <1>2, StepC

LEMMA C_XXVBothHouses ==
  ASSUME Mut # "M_SEPARATE_TRIALS",
         CMut # "M_XXV_SENATE",
         CP!TypeOK,
         CP!XXVBothHouses,
         [Next]_vars
  PROVE  CP!XXVBothHouses'
<1>1. ASSUME [CP!Next]_CP!vars PROVE CP!XXVBothHouses'
  BY <1>1, CP!NextXXVBothHouses, CAssumptions
<1>2. ASSUME NEW p \in Persons, ImpeachX(p) \/ ImpeachJ(p) PROVE CP!XXVBothHouses'
  BY <1>2 DEF ImpeachX, ImpeachJ, Impeaches, cOwn,
        CP!XXVBothHouses
<1> QED
  BY <1>1, <1>2, StepC

LEMMA C_RecessAppointmentsInRecess ==
  ASSUME Mut # "M_SEPARATE_TRIALS",
         CMut # "M_PRO_FORMA",
         CP!TypeOK,
         CP!RecessAppointmentsInRecess,
         [Next]_vars
  PROVE  CP!RecessAppointmentsInRecess'
<1>1. ASSUME [CP!Next]_CP!vars PROVE CP!RecessAppointmentsInRecess'
  BY <1>1, CP!NextRecessAppointmentsInRecess, CAssumptions
<1>2. ASSUME NEW p \in Persons, ImpeachX(p) \/ ImpeachJ(p) PROVE CP!RecessAppointmentsInRecess'
  BY <1>2 DEF ImpeachX, ImpeachJ, Impeaches, cOwn,
        CP!RecessAppointmentsInRecess
<1> QED
  BY <1>1, <1>2, StepC

LEMMA C_ArticleV ==
  ASSUME Mut # "M_SEPARATE_TRIALS",
         CMut # "M_RATIFY_VOTE",
         CMut # "M_SUFFRAGE",
         CP!TypeOK,
         CP!ArticleV,
         [Next]_vars
  PROVE  CP!ArticleV'
<1>1. ASSUME [CP!Next]_CP!vars PROVE CP!ArticleV'
  BY <1>1, CP!NextArticleV, CAssumptions
<1>2. ASSUME NEW p \in Persons, ImpeachX(p) \/ ImpeachJ(p) PROVE CP!ArticleV'
  BY <1>2 DEF ImpeachX, ImpeachJ, Impeaches, cOwn,
        CP!ArticleV
<1> QED
  BY <1>1, <1>2, StepC

LEMMA C_IncompatPW ==
  ASSUME Mut # "M_SEPARATE_TRIALS",
         CMut # "M_INCOMPAT",
         CP!TypeOK,
         CP!IncompatPW,
         [Next]_vars
  PROVE  CP!IncompatPW'
<1>1. ASSUME [CP!Next]_CP!vars PROVE CP!IncompatPW'
  BY <1>1, CP!NextIncompatPW, CAssumptions
<1>2. ASSUME NEW p \in Persons, ImpeachX(p) \/ ImpeachJ(p) PROVE CP!IncompatPW'
  BY <1>2 DEF ImpeachX, ImpeachJ, Impeaches, cOwn,
        CP!IncompatPW
<1> QED
  BY <1>1, <1>2, StepC

LEMMA C_DisqPW ==
  ASSUME Mut # "M_SEPARATE_TRIALS",
         CMut # "M_DQ",
         CMut # "M_VP_RECHECK",
         CMut # "M_CONSENT_RECHECK",
         CMut # "M_NO_REMOVAL",
         CP!TypeOK,
         CP!DisqPW,
         [Next]_vars
  PROVE  CP!DisqPW'
<1>1. ASSUME [CP!Next]_CP!vars PROVE CP!DisqPW'
  BY <1>1, CP!NextDisqPW, CAssumptions
<1>2. ASSUME NEW p \in Persons, ImpeachX(p) \/ ImpeachJ(p) PROVE CP!DisqPW'
  BY <1>2 DEF ImpeachX, ImpeachJ, Impeaches, cOwn,
        CP!DisqPW
<1> QED
  BY <1>1, <1>2, StepC

LEMMA C_PresidentNotVPInv ==
  ASSUME Mut # "M_SEPARATE_TRIALS",
         CMut # "M_ONE_PERSON",
         CP!TypeOK,
         CP!PresidentNotVPInv,
         [Next]_vars
  PROVE  CP!PresidentNotVPInv'
<1>1. ASSUME [CP!Next]_CP!vars PROVE CP!PresidentNotVPInv'
  BY <1>1, CP!NextPresidentNotVPInv, CAssumptions
<1>2. ASSUME NEW p \in Persons, ImpeachX(p) \/ ImpeachJ(p) PROVE CP!PresidentNotVPInv'
  BY <1>2 DEF ImpeachX, ImpeachJ, Impeaches, cOwn,
        CP!PresidentNotVP, CP!PresidentNotVPInv
<1> QED
  BY <1>1, <1>2, StepC

-----------------------------------------------------------------------------
(* Judiciary.tla in company: the same, and no property of it reads         *)
(* impeached but through its own Convict.                                  *)

LEMMA J_Shape ==
  ASSUME Mut # "M_SEPARATE_TRIALS",
         JP!Shape,
         [Next]_vars
  PROVE  JP!Shape'
<1>1. ASSUME [JP!Next]_JP!vars PROVE JP!Shape'
  BY <1>1, JP!NextShape, JAssumptions
<1>2. ASSUME NEW p \in Persons, ImpeachC(p) \/ ImpeachX(p) PROVE JP!Shape'
  BY <1>2 DEF ImpeachC, ImpeachX, Impeaches, jOwn,
        JP!CaseTypes, JP!FiledInCourt, JP!JudgeTypes, JP!Shape
<1> QED
  BY <1>1, <1>2, StepJ

LEMMA J_InvOne ==
  ASSUME Mut # "M_SEPARATE_TRIALS",
         JMut # "M_ABOLISH_SC",
         JMut # "M_COURT_OF_UNION",
         JMut # "M_REESTABLISH",
         JP!InvOne,
         [Next]_vars
  PROVE  JP!InvOne'
<1>1. ASSUME [JP!Next]_JP!vars PROVE JP!InvOne'
  BY <1>1, JP!NextInvOne, JAssumptions
<1>2. ASSUME NEW p \in Persons, ImpeachC(p) \/ ImpeachX(p) PROVE JP!InvOne'
  BY <1>2 DEF ImpeachC, ImpeachX, Impeaches, jOwn,
        JP!CaseTypes, JP!FiledInCourt, JP!InvOne, JP!JudgeTypes, JP!OneSupremeCourt, JP!Shape
<1> QED
  BY <1>1, <1>2, StepJ

LEMMA J_InvEstab ==
  ASSUME Mut # "M_SEPARATE_TRIALS",
         JP!InvEstab,
         [Next]_vars
  PROVE  JP!InvEstab'
<1>1. ASSUME [JP!Next]_JP!vars PROVE JP!InvEstab'
  BY <1>1, JP!NextInvEstab, JAssumptions
<1>2. ASSUME NEW p \in Persons, ImpeachC(p) \/ ImpeachX(p) PROVE JP!InvEstab'
  BY <1>2 DEF ImpeachC, ImpeachX, Impeaches, jOwn,
        JP!CaseTypes, JP!CourtsAreEstablished, JP!FiledInCourt, JP!InvEstab, JP!JudgeTypes,
        JP!Shape
<1> QED
  BY <1>1, <1>2, StepJ

LEMMA J_InvSeats ==
  ASSUME Mut # "M_SEPARATE_TRIALS",
         JMut # "M_REESTABLISH",
         JMut # "M_SHRINK",
         JMut # "M_VACANCY_RECHECK",
         JMut # "M_CHIEF_RECHECK",
         JP!InvSeats,
         [Next]_vars
  PROVE  JP!InvSeats'
<1>1. ASSUME [JP!Next]_JP!vars PROVE JP!InvSeats'
  BY <1>1, JP!NextInvSeats, JAssumptions
<1>2. ASSUME NEW p \in Persons, ImpeachC(p) \/ ImpeachX(p) PROVE JP!InvSeats'
  BY <1>2 DEF ImpeachC, ImpeachX, Impeaches, jOwn,
        JP!BenchFitsSeats, JP!CaseTypes, JP!EmptyWhenAbsent, JP!FiledInCourt, JP!InvSeats,
        JP!JudgeTypes, JP!Shape
<1> QED
  BY <1>1, <1>2, StepJ

LEMMA J_InvTwo ==
  ASSUME Mut # "M_SEPARATE_TRIALS",
         JMut # "M_CONFIRM_RECHECK",
         JMut # "M_CHIEF_RECHECK",
         JP!InvTwo,
         [Next]_vars
  PROVE  JP!InvTwo'
<1>1. ASSUME [JP!Next]_JP!vars PROVE JP!InvTwo'
  BY <1>1, JP!NextInvTwo, JAssumptions
<1>2. ASSUME NEW p \in Persons, ImpeachC(p) \/ ImpeachX(p) PROVE JP!InvTwo'
  BY <1>2 DEF ImpeachC, ImpeachX, Impeaches, jOwn,
        JP!CaseTypes, JP!FiledInCourt, JP!InvTwo, JP!JudgeTypes, JP!NoJudgeOnTwoCourts, JP!Shape
<1> QED
  BY <1>1, <1>2, StepJ

LEMMA J_InvCongress ==
  ASSUME Mut # "M_SEPARATE_TRIALS",
         JMut # "M_INCOMPAT",
         JP!InvCongress,
         [Next]_vars
  PROVE  JP!InvCongress'
<1>1. ASSUME [JP!Next]_JP!vars PROVE JP!InvCongress'
  BY <1>1, JP!NextInvCongress, JAssumptions
<1>2. ASSUME NEW p \in Persons, ImpeachC(p) \/ ImpeachX(p) PROVE JP!InvCongress'
  BY <1>2 DEF ImpeachC, ImpeachX, Impeaches, jOwn,
        JP!CaseTypes, JP!FiledInCourt, JP!InvCongress, JP!JudgeTypes, JP!JudgesAreNotInCongress,
        JP!NomineesNotInCongress, JP!Shape
<1> QED
  BY <1>1, <1>2, StepJ

LEMMA J_InvDisq ==
  ASSUME Mut # "M_SEPARATE_TRIALS",
         JMut # "M_DISQUAL",
         JP!InvDisq,
         [Next]_vars
  PROVE  JP!InvDisq'
<1>1. ASSUME [JP!Next]_JP!vars PROVE JP!InvDisq'
  BY <1>1, JP!NextInvDisq, JAssumptions
<1>2. ASSUME NEW p \in Persons, ImpeachC(p) \/ ImpeachX(p) PROVE JP!InvDisq'
  BY <1>2 DEF ImpeachC, ImpeachX, Impeaches, jOwn,
        JP!CaseTypes, JP!DisqualifiedDoNotSit, JP!FiledInCourt, JP!InvDisq, JP!JudgeTypes,
        JP!NomineesNotDisqualified, JP!Shape
<1> QED
  BY <1>1, <1>2, StepJ

LEMMA J_InvChief ==
  ASSUME Mut # "M_SEPARATE_TRIALS",
         JMut # "M_ABOLISH_SC",
         JMut # "M_REESTABLISH",
         JMut # "M_TENURE",
         JP!InvChief,
         [Next]_vars
  PROVE  JP!InvChief'
<1>1. ASSUME [JP!Next]_JP!vars PROVE JP!InvChief'
  BY <1>1, JP!NextInvChief, JAssumptions
<1>2. ASSUME NEW p \in Persons, ImpeachC(p) \/ ImpeachX(p) PROVE JP!InvChief'
  BY <1>2 DEF ImpeachC, ImpeachX, Impeaches, jOwn,
        JP!CaseTypes, JP!ChiefJusticeSits, JP!FiledInCourt, JP!InvChief, JP!JudgeTypes, JP!Shape
<1> QED
  BY <1>1, <1>2, StepJ

LEMMA J_InvPay ==
  ASSUME Mut # "M_SEPARATE_TRIALS",
         JMut # "M_PAYCUT",
         JP!InvPay,
         [Next]_vars
  PROVE  JP!InvPay'
<1>1. ASSUME [JP!Next]_JP!vars PROVE JP!InvPay'
  BY <1>1, JP!NextInvPay, JAssumptions
<1>2. ASSUME NEW p \in Persons, ImpeachC(p) \/ ImpeachX(p) PROVE JP!InvPay'
  BY <1>2 DEF ImpeachC, ImpeachX, Impeaches, jOwn,
        JP!CaseTypes, JP!CompensationClause, JP!FiledInCourt, JP!InvPay, JP!JudgeTypes, JP!Shape
<1> QED
  BY <1>1, <1>2, StepJ

LEMMA J_InvTenure ==
  ASSUME Mut # "M_SEPARATE_TRIALS",
         JMut # "M_TENURE",
         JMut # "M_NOIMPEACH",
         JMut # "M_CHASE",
         JP!InvTenure,
         [Next]_vars
  PROVE  JP!InvTenure'
<1>1. ASSUME [JP!Next]_JP!vars PROVE JP!InvTenure'
  BY <1>1, JP!NextInvTenure, JAssumptions
<1>2. ASSUME NEW p \in Persons, ImpeachC(p) \/ ImpeachX(p) PROVE JP!InvTenure'
  BY <1>2 DEF ImpeachC, ImpeachX, Impeaches, jOwn,
        JP!CaseTypes, JP!FiledInCourt, JP!GoodBehaviour, JP!InvTenure, JP!JudgeTypes, JP!Shape
<1> QED
  BY <1>1, <1>2, StepJ

LEMMA J_InvOrig ==
  ASSUME Mut # "M_SEPARATE_TRIALS",
         JMut # "M_MARBURY",
         JP!InvOrig,
         [Next]_vars
  PROVE  JP!InvOrig'
<1>1. ASSUME [JP!Next]_JP!vars PROVE JP!InvOrig'
  BY <1>1, JP!NextInvOrig, JAssumptions
<1>2. ASSUME NEW p \in Persons, ImpeachC(p) \/ ImpeachX(p) PROVE JP!InvOrig'
  BY <1>2 DEF ImpeachC, ImpeachX, Impeaches, jOwn,
        JP!CaseTypes, JP!FiledInCourt, JP!InvOrig, JP!JudgeTypes, JP!OriginalJurisdiction,
        JP!Shape
<1> QED
  BY <1>1, <1>2, StepJ

LEMMA J_InvXI ==
  ASSUME Mut # "M_SEPARATE_TRIALS",
         JMut # "M_CHISHOLM",
         JP!InvXI,
         [Next]_vars
  PROVE  JP!InvXI'
<1>1. ASSUME [JP!Next]_JP!vars PROVE JP!InvXI'
  BY <1>1, JP!NextInvXI, JAssumptions
<1>2. ASSUME NEW p \in Persons, ImpeachC(p) \/ ImpeachX(p) PROVE JP!InvXI'
  BY <1>2 DEF ImpeachC, ImpeachX, Impeaches, jOwn,
        JP!CaseTypes, JP!EleventhAmendment, JP!FiledInCourt, JP!InvXI, JP!JudgeTypes, JP!Shape
<1> QED
  BY <1>1, <1>2, StepJ

LEMMA J_InvAppell ==
  ASSUME Mut # "M_SEPARATE_TRIALS",
         JMut # "M_CIRCUIT",
         JP!InvAppell,
         [Next]_vars
  PROVE  JP!InvAppell'
<1>1. ASSUME [JP!Next]_JP!vars PROVE JP!InvAppell'
  BY <1>1, JP!NextInvAppell, JAssumptions
<1>2. ASSUME NEW p \in Persons, ImpeachC(p) \/ ImpeachX(p) PROVE JP!InvAppell'
  BY <1>2 DEF ImpeachC, ImpeachX, Impeaches, jOwn,
        JP!AppealsCourtsAreAppellate, JP!CaseTypes, JP!FiledInCourt, JP!InvAppell,
        JP!JudgeTypes, JP!Shape
<1> QED
  BY <1>1, <1>2, StepJ

LEMMA J_InvPublic ==
  ASSUME Mut # "M_SEPARATE_TRIALS",
         JMut # "M_NORTHERN_PIPELINE",
         JP!InvPublic,
         [Next]_vars
  PROVE  JP!InvPublic'
<1>1. ASSUME [JP!Next]_JP!vars PROVE JP!InvPublic'
  BY <1>1, JP!NextInvPublic, JAssumptions
<1>2. ASSUME NEW p \in Persons, ImpeachC(p) \/ ImpeachX(p) PROVE JP!InvPublic'
  BY <1>2 DEF ImpeachC, ImpeachX, Impeaches, jOwn,
        JP!CaseTypes, JP!FiledInCourt, JP!InvPublic, JP!JudgeTypes, JP!PublicRightsOnly,
        JP!Shape
<1> QED
  BY <1>1, <1>2, StepJ

LEMMA J_InvJury ==
  ASSUME Mut # "M_SEPARATE_TRIALS",
         JMut # "M_NOJURY",
         JMut # "M_VENUE",
         JP!InvJury,
         [Next]_vars
  PROVE  JP!InvJury'
<1>1. ASSUME [JP!Next]_JP!vars PROVE JP!InvJury'
  BY <1>1, JP!NextInvJury, JAssumptions
<1>2. ASSUME NEW p \in Persons, ImpeachC(p) \/ ImpeachX(p) PROVE JP!InvJury'
  BY <1>2 DEF ImpeachC, ImpeachX, Impeaches, jOwn,
        JP!CaseTypes, JP!FiledInCourt, JP!InvJury, JP!JudgeTypes, JP!JuryAndVenue, JP!Shape
<1> QED
  BY <1>1, <1>2, StepJ

LEMMA J_InvTreason ==
  ASSUME Mut # "M_SEPARATE_TRIALS",
         JMut # "M_TREASON",
         JP!InvTreason,
         [Next]_vars
  PROVE  JP!InvTreason'
<1>1. ASSUME [JP!Next]_JP!vars PROVE JP!InvTreason'
  BY <1>1, JP!NextInvTreason, JAssumptions
<1>2. ASSUME NEW p \in Persons, ImpeachC(p) \/ ImpeachX(p) PROVE JP!InvTreason'
  BY <1>2 DEF ImpeachC, ImpeachX, Impeaches, jOwn,
        JP!CaseTypes, JP!FiledInCourt, JP!InvTreason, JP!JudgeTypes, JP!Shape, JP!TreasonProof
<1> QED
  BY <1>1, <1>2, StepJ

LEMMA J_InvJeopardy ==
  ASSUME Mut # "M_SEPARATE_TRIALS",
         JMut # "M_KEPNER",
         JP!InvJeopardy,
         [Next]_vars
  PROVE  JP!InvJeopardy'
<1>1. ASSUME [JP!Next]_JP!vars PROVE JP!InvJeopardy'
  BY <1>1, JP!NextInvJeopardy, JAssumptions
<1>2. ASSUME NEW p \in Persons, ImpeachC(p) \/ ImpeachX(p) PROVE JP!InvJeopardy'
  BY <1>2 DEF ImpeachC, ImpeachX, Impeaches, jOwn,
        JP!CaseTypes, JP!FiledInCourt, JP!InvJeopardy, JP!JudgeTypes, JP!NoDoubleJeopardy,
        JP!Shape
<1> QED
  BY <1>1, <1>2, StepJ

LEMMA J_InvExcept ==
  ASSUME Mut # "M_SEPARATE_TRIALS",
         JMut # "M_EXCEPTIONS",
         JP!InvExcept,
         [Next]_vars
  PROVE  JP!InvExcept'
<1>1. ASSUME [JP!Next]_JP!vars PROVE JP!InvExcept'
  BY <1>1, JP!NextInvExcept, JAssumptions
<1>2. ASSUME NEW p \in Persons, ImpeachC(p) \/ ImpeachX(p) PROVE JP!InvExcept'
  BY <1>2 DEF ImpeachC, ImpeachX, Impeaches, jOwn,
        JP!CaseTypes, JP!ExceptionsHonoured, JP!FiledInCourt, JP!InvExcept, JP!JudgeTypes,
        JP!Shape
<1> QED
  BY <1>1, <1>2, StepJ

LEMMA J_InvPending ==
  ASSUME Mut # "M_SEPARATE_TRIALS",
         JMut # "M_MCCARDLE",
         JP!InvPending,
         [Next]_vars
  PROVE  JP!InvPending'
<1>1. ASSUME [JP!Next]_JP!vars PROVE JP!InvPending'
  BY <1>1, JP!NextInvPending, JAssumptions
<1>2. ASSUME NEW p \in Persons, ImpeachC(p) \/ ImpeachX(p) PROVE JP!InvPending'
  BY <1>2 DEF ImpeachC, ImpeachX, Impeaches, jOwn,
        JP!CaseTypes, JP!ExceptionsBindPending, JP!FiledInCourt, JP!InvPending, JP!JudgeTypes,
        JP!Shape
<1> QED
  BY <1>1, <1>2, StepJ

-----------------------------------------------------------------------------
(* Executive_A1.tla in company. Besides impeachments it sees the Vice      *)
(* Presidency filled by Constitution.tla's ConfirmVP, and what it needs of *)
(* the nominee it takes from Constitution.tla's invariants: a person or    *)
(* no one (TypeOK), not the President (PresidentNotVPInv), not a member    *)
(* (IncompatPW), and at ConfirmVP's own re-check not disqualified.         *)

LEMMA X_TypeOK ==
  ASSUME Mut # "M_SEPARATE_TRIALS",
         CP!TypeOK,
         XP!TypeOK,
         [Next]_vars
  PROVE  XP!TypeOK'
<1>1. ASSUME [XP!Next]_XP!vars PROVE XP!TypeOK'
  BY <1>1, XP!NextTypeOK, XAssumptions
<1>2. ASSUME ConfirmVP PROVE XP!TypeOK'
  <2>1. PICK h \in C!VotesIn("House"), s \in C!VotesIn("Senate") : C!ConfirmVP(h, s)
    BY <1>2 DEF ConfirmVP
  <2>2. /\ vpNominee # NoOne
        /\ CMut = "M_VP_RECHECK" \/ vpNominee \notin disqualified
    BY <2>1 DEF C!ConfirmVP
  <2>3. /\ vicePresident' = vpNominee /\ vpNominee \in Persons
        /\ UNCHANGED <<president, impeached, disqualified, inSession, xOwn>>
    BY <1>2, <2>2 DEF ConfirmVP, CP!TypeOK, CP!Seat
  <2> QED
    BY <2>2, <2>3 DEF xOwn, XP!Seat,
        XP!Acting, XP!AgencyRecord, XP!Branches, XP!Executive, XP!TypeOK
<1>3. ASSUME NEW p \in Persons, ImpeachC(p) \/ ImpeachJ(p) PROVE XP!TypeOK'
  <2>1. /\ impeached' = impeached \cup {p}
        /\ UNCHANGED <<president, vicePresident, disqualified, inSession, xOwn>>
    BY <1>3 DEF ImpeachC, ImpeachJ, Impeaches, xOwn
  <2> QED
    BY <2>1 DEF xOwn,
        XP!Acting, XP!AgencyRecord, XP!Branches, XP!Executive, XP!TypeOK
<1> QED
  BY <1>1, <1>2, <1>3, StepX

LEMMA X_InvOE ==
  ASSUME Mut # "M_SEPARATE_TRIALS",
         XMut # "M_SAMEPERSON",
         XMut # "M_NOVP",
         CP!TypeOK,
         CP!PresidentNotVPInv,
         XP!InvOE,
         [Next]_vars
  PROVE  XP!InvOE'
<1>1. ASSUME [XP!Next]_XP!vars PROVE XP!InvOE'
  BY <1>1, XP!NextInvOE, XAssumptions
<1>2. ASSUME ConfirmVP PROVE XP!InvOE'
  <2>1. PICK h \in C!VotesIn("House"), s \in C!VotesIn("Senate") : C!ConfirmVP(h, s)
    BY <1>2 DEF ConfirmVP
  <2>2. /\ vpNominee # NoOne
        /\ CMut = "M_VP_RECHECK" \/ vpNominee \notin disqualified
    BY <2>1 DEF C!ConfirmVP
  <2>3. /\ vicePresident' = vpNominee /\ vpNominee \in Persons
        /\ UNCHANGED <<president, impeached, disqualified, inSession, xOwn>>
    BY <1>2, <2>2 DEF ConfirmVP, CP!TypeOK, CP!Seat
  <2> QED
    BY <2>2, <2>3 DEF xOwn, XP!Seat, CP!PresidentNotVPInv,
        XP!Acting, XP!ActingSeated, XP!AgencyRecord, XP!Branches, XP!DistinctOffices,
        XP!Executive, XP!InvOE, XP!TypeOK
<1>3. ASSUME NEW p \in Persons, ImpeachC(p) \/ ImpeachJ(p) PROVE XP!InvOE'
  <2>1. /\ impeached' = impeached \cup {p}
        /\ UNCHANGED <<president, vicePresident, disqualified, inSession, xOwn>>
    BY <1>3 DEF ImpeachC, ImpeachJ, Impeaches, xOwn
  <2> QED
    BY <2>1 DEF xOwn,
        XP!Acting, XP!ActingSeated, XP!AgencyRecord, XP!Branches, XP!DistinctOffices,
        XP!Executive, XP!InvOE, XP!TypeOK
<1> QED
  BY <1>1, <1>2, <1>3, StepX

LEMMA X_InvInc ==
  ASSUME Mut # "M_SEPARATE_TRIALS",
         XMut # "M_PLACEMEN",
         CP!TypeOK,
         CP!IncompatPW,
         XP!InvInc,
         [Next]_vars
  PROVE  XP!InvInc'
<1>1. ASSUME [XP!Next]_XP!vars PROVE XP!InvInc'
  BY <1>1, XP!NextInvInc, XAssumptions
<1>2. ASSUME ConfirmVP PROVE XP!InvInc'
  <2>1. PICK h \in C!VotesIn("House"), s \in C!VotesIn("Senate") : C!ConfirmVP(h, s)
    BY <1>2 DEF ConfirmVP
  <2>2. /\ vpNominee # NoOne
        /\ CMut = "M_VP_RECHECK" \/ vpNominee \notin disqualified
    BY <2>1 DEF C!ConfirmVP
  <2>3. /\ vicePresident' = vpNominee /\ vpNominee \in Persons
        /\ UNCHANGED <<president, impeached, disqualified, inSession, xOwn>>
    BY <1>2, <2>2 DEF ConfirmVP, CP!TypeOK, CP!Seat
  <2> QED
    BY <2>2, <2>3 DEF xOwn, XP!Seat, CP!IncompatPW, CP!Congress, XP!Congress,
        XP!Acting, XP!AgencyRecord, XP!Branches, XP!Executive, XP!InOffice, XP!InvInc, XP!Live,
        XP!NotIn, XP!TypeOK
<1>3. ASSUME NEW p \in Persons, ImpeachC(p) \/ ImpeachJ(p) PROVE XP!InvInc'
  <2>1. /\ impeached' = impeached \cup {p}
        /\ UNCHANGED <<president, vicePresident, disqualified, inSession, xOwn>>
    BY <1>3 DEF ImpeachC, ImpeachJ, Impeaches, xOwn
  <2> QED
    BY <2>1 DEF xOwn,
        XP!Acting, XP!AgencyRecord, XP!Branches, XP!Executive, XP!InOffice, XP!InvInc, XP!Live,
        XP!NotIn, XP!TypeOK
<1> QED
  BY <1>1, <1>2, <1>3, StepX

LEMMA X_InvDis ==
  ASSUME Mut # "M_SEPARATE_TRIALS",
         XMut # "M_DISQUAL",
         XMut # "M_SAMEPERSON",
         CMut # "M_VP_RECHECK",
         CP!TypeOK,
         CP!PresidentNotVPInv,
         XP!InvDis,
         [Next]_vars
  PROVE  XP!InvDis'
<1>1. ASSUME [XP!Next]_XP!vars PROVE XP!InvDis'
  BY <1>1, XP!NextInvDis, XAssumptions
<1>2. ASSUME ConfirmVP PROVE XP!InvDis'
  <2>1. PICK h \in C!VotesIn("House"), s \in C!VotesIn("Senate") : C!ConfirmVP(h, s)
    BY <1>2 DEF ConfirmVP
  <2>2. /\ vpNominee # NoOne
        /\ CMut = "M_VP_RECHECK" \/ vpNominee \notin disqualified
    BY <2>1 DEF C!ConfirmVP
  <2>3. /\ vicePresident' = vpNominee /\ vpNominee \in Persons
        /\ UNCHANGED <<president, impeached, disqualified, inSession, xOwn>>
    BY <1>2, <2>2 DEF ConfirmVP, CP!TypeOK, CP!Seat
  <2> QED
    BY <2>2, <2>3 DEF xOwn, XP!Seat, CP!PresidentNotVPInv,
        XP!Acting, XP!AgencyRecord, XP!Branches, XP!DistinctOffices, XP!Executive, XP!InOffice,
        XP!InvDis, XP!Live, XP!NotIn, XP!TypeOK
<1>3. ASSUME NEW p \in Persons, ImpeachC(p) \/ ImpeachJ(p) PROVE XP!InvDis'
  <2>1. /\ impeached' = impeached \cup {p}
        /\ UNCHANGED <<president, vicePresident, disqualified, inSession, xOwn>>
    BY <1>3 DEF ImpeachC, ImpeachJ, Impeaches, xOwn
  <2> QED
    BY <2>1 DEF xOwn,
        XP!Acting, XP!AgencyRecord, XP!Branches, XP!DistinctOffices, XP!Executive, XP!InOffice,
        XP!InvDis, XP!Live, XP!NotIn, XP!TypeOK
<1> QED
  BY <1>1, <1>2, <1>3, StepX

LEMMA X_InvANH ==
  ASSUME Mut # "M_SEPARATE_TRIALS",
         XMut # "M_ACTWHILEFILLED",
         CP!TypeOK,
         XP!InvANH,
         [Next]_vars
  PROVE  XP!InvANH'
<1>1. ASSUME [XP!Next]_XP!vars PROVE XP!InvANH'
  BY <1>1, XP!NextInvANH, XAssumptions
<1>2. ASSUME ConfirmVP PROVE XP!InvANH'
  <2>1. PICK h \in C!VotesIn("House"), s \in C!VotesIn("Senate") : C!ConfirmVP(h, s)
    BY <1>2 DEF ConfirmVP
  <2>2. /\ vpNominee # NoOne
        /\ CMut = "M_VP_RECHECK" \/ vpNominee \notin disqualified
    BY <2>1 DEF C!ConfirmVP
  <2>3. /\ vicePresident' = vpNominee /\ vpNominee \in Persons
        /\ UNCHANGED <<president, impeached, disqualified, inSession, xOwn>>
    BY <1>2, <2>2 DEF ConfirmVP, CP!TypeOK, CP!Seat
  <2> QED
    BY <2>2, <2>3 DEF xOwn, XP!Seat,
        XP!Acting, XP!ActingIsNotHead, XP!AgencyRecord, XP!Branches, XP!Executive, XP!InvANH,
        XP!Live, XP!TypeOK
<1>3. ASSUME NEW p \in Persons, ImpeachC(p) \/ ImpeachJ(p) PROVE XP!InvANH'
  <2>1. /\ impeached' = impeached \cup {p}
        /\ UNCHANGED <<president, vicePresident, disqualified, inSession, xOwn>>
    BY <1>3 DEF ImpeachC, ImpeachJ, Impeaches, xOwn
  <2> QED
    BY <2>1 DEF xOwn,
        XP!Acting, XP!ActingIsNotHead, XP!AgencyRecord, XP!Branches, XP!Executive, XP!InvANH,
        XP!Live, XP!TypeOK
<1> QED
  BY <1>1, <1>2, <1>3, StepX

LEMMA X_InvAT ==
  ASSUME Mut # "M_SEPARATE_TRIALS",
         XMut # "M_PREFVRA",
         CP!TypeOK,
         XP!InvAT,
         [Next]_vars
  PROVE  XP!InvAT'
<1>1. ASSUME [XP!Next]_XP!vars PROVE XP!InvAT'
  BY <1>1, XP!NextInvAT, XAssumptions
<1>2. ASSUME ConfirmVP PROVE XP!InvAT'
  <2>1. PICK h \in C!VotesIn("House"), s \in C!VotesIn("Senate") : C!ConfirmVP(h, s)
    BY <1>2 DEF ConfirmVP
  <2>2. /\ vpNominee # NoOne
        /\ CMut = "M_VP_RECHECK" \/ vpNominee \notin disqualified
    BY <2>1 DEF C!ConfirmVP
  <2>3. /\ vicePresident' = vpNominee /\ vpNominee \in Persons
        /\ UNCHANGED <<president, impeached, disqualified, inSession, xOwn>>
    BY <1>2, <2>2 DEF ConfirmVP, CP!TypeOK, CP!Seat
  <2> QED
    BY <2>2, <2>3 DEF xOwn, XP!Seat,
        XP!Acting, XP!ActingIsTemporary, XP!AgencyRecord, XP!Branches, XP!Executive, XP!InvAT,
        XP!TypeOK
<1>3. ASSUME NEW p \in Persons, ImpeachC(p) \/ ImpeachJ(p) PROVE XP!InvAT'
  <2>1. /\ impeached' = impeached \cup {p}
        /\ UNCHANGED <<president, vicePresident, disqualified, inSession, xOwn>>
    BY <1>3 DEF ImpeachC, ImpeachJ, Impeaches, xOwn
  <2> QED
    BY <2>1 DEF xOwn,
        XP!Acting, XP!ActingIsTemporary, XP!AgencyRecord, XP!Branches, XP!Executive, XP!InvAT,
        XP!TypeOK
<1> QED
  BY <1>1, <1>2, <1>3, StepX

LEMMA X_InvEE ==
  ASSUME Mut # "M_SEPARATE_TRIALS",
         XMut # "M_GRH",
         CP!TypeOK,
         XP!InvEE,
         [Next]_vars
  PROVE  XP!InvEE'
<1>1. ASSUME [XP!Next]_XP!vars PROVE XP!InvEE'
  BY <1>1, XP!NextInvEE, XAssumptions
<1>2. ASSUME ConfirmVP PROVE XP!InvEE'
  <2>1. PICK h \in C!VotesIn("House"), s \in C!VotesIn("Senate") : C!ConfirmVP(h, s)
    BY <1>2 DEF ConfirmVP
  <2>2. /\ vpNominee # NoOne
        /\ CMut = "M_VP_RECHECK" \/ vpNominee \notin disqualified
    BY <2>1 DEF C!ConfirmVP
  <2>3. /\ vicePresident' = vpNominee /\ vpNominee \in Persons
        /\ UNCHANGED <<president, impeached, disqualified, inSession, xOwn>>
    BY <1>2, <2>2 DEF ConfirmVP, CP!TypeOK, CP!Seat
  <2> QED
    BY <2>2, <2>3 DEF xOwn, XP!Seat,
        XP!Acting, XP!AgencyRecord, XP!Branches, XP!ExecutionIsExecutive, XP!Executive,
        XP!InvEE, XP!Live, XP!TypeOK
<1>3. ASSUME NEW p \in Persons, ImpeachC(p) \/ ImpeachJ(p) PROVE XP!InvEE'
  <2>1. /\ impeached' = impeached \cup {p}
        /\ UNCHANGED <<president, vicePresident, disqualified, inSession, xOwn>>
    BY <1>3 DEF ImpeachC, ImpeachJ, Impeaches, xOwn
  <2> QED
    BY <2>1 DEF xOwn,
        XP!Acting, XP!AgencyRecord, XP!Branches, XP!ExecutionIsExecutive, XP!Executive,
        XP!InvEE, XP!Live, XP!TypeOK
<1> QED
  BY <1>1, <1>2, <1>3, StepX

LEMMA X_InvUE ==
  ASSUME Mut # "M_SEPARATE_TRIALS",
         XMut # "M_HUMPHREY",
         CP!TypeOK,
         XP!InvUE,
         [Next]_vars
  PROVE  XP!InvUE'
<1>1. ASSUME [XP!Next]_XP!vars PROVE XP!InvUE'
  BY <1>1, XP!NextInvUE, XAssumptions
<1>2. ASSUME ConfirmVP PROVE XP!InvUE'
  <2>1. PICK h \in C!VotesIn("House"), s \in C!VotesIn("Senate") : C!ConfirmVP(h, s)
    BY <1>2 DEF ConfirmVP
  <2>2. /\ vpNominee # NoOne
        /\ CMut = "M_VP_RECHECK" \/ vpNominee \notin disqualified
    BY <2>1 DEF C!ConfirmVP
  <2>3. /\ vicePresident' = vpNominee /\ vpNominee \in Persons
        /\ UNCHANGED <<president, impeached, disqualified, inSession, xOwn>>
    BY <1>2, <2>2 DEF ConfirmVP, CP!TypeOK, CP!Seat
  <2> QED
    BY <2>2, <2>3 DEF xOwn, XP!Seat,
        XP!Acting, XP!AgencyRecord, XP!Branches, XP!Executive, XP!InvUE, XP!Live, XP!TypeOK,
        XP!UnitaryExecutive
<1>3. ASSUME NEW p \in Persons, ImpeachC(p) \/ ImpeachJ(p) PROVE XP!InvUE'
  <2>1. /\ impeached' = impeached \cup {p}
        /\ UNCHANGED <<president, vicePresident, disqualified, inSession, xOwn>>
    BY <1>3 DEF ImpeachC, ImpeachJ, Impeaches, xOwn
  <2> QED
    BY <2>1 DEF xOwn,
        XP!Acting, XP!AgencyRecord, XP!Branches, XP!Executive, XP!InvUE, XP!Live, XP!TypeOK,
        XP!UnitaryExecutive
<1> QED
  BY <1>1, <1>2, <1>3, StepX

LEMMA X_InvNCA ==
  ASSUME Mut # "M_SEPARATE_TRIALS",
         XMut # "M_FECA",
         CP!TypeOK,
         XP!InvNCA,
         [Next]_vars
  PROVE  XP!InvNCA'
<1>1. ASSUME [XP!Next]_XP!vars PROVE XP!InvNCA'
  BY <1>1, XP!NextInvNCA, XAssumptions
<1>2. ASSUME ConfirmVP PROVE XP!InvNCA'
  <2>1. PICK h \in C!VotesIn("House"), s \in C!VotesIn("Senate") : C!ConfirmVP(h, s)
    BY <1>2 DEF ConfirmVP
  <2>2. /\ vpNominee # NoOne
        /\ CMut = "M_VP_RECHECK" \/ vpNominee \notin disqualified
    BY <2>1 DEF C!ConfirmVP
  <2>3. /\ vicePresident' = vpNominee /\ vpNominee \in Persons
        /\ UNCHANGED <<president, impeached, disqualified, inSession, xOwn>>
    BY <1>2, <2>2 DEF ConfirmVP, CP!TypeOK, CP!Seat
  <2> QED
    BY <2>2, <2>3 DEF xOwn, XP!Seat,
        XP!Acting, XP!AgencyRecord, XP!Branches, XP!Congress, XP!CongressVestingOK,
        XP!Executive, XP!Inability, XP!InvNCA, XP!NoCongressionalAppointment, XP!Offences,
        XP!Removal, XP!TreatyStates, XP!TypeOK, XP!VestOK, XP!Vestings
<1>3. ASSUME NEW p \in Persons, ImpeachC(p) \/ ImpeachJ(p) PROVE XP!InvNCA'
  <2>1. /\ impeached' = impeached \cup {p}
        /\ UNCHANGED <<president, vicePresident, disqualified, inSession, xOwn>>
    BY <1>3 DEF ImpeachC, ImpeachJ, Impeaches, xOwn
  <2> QED
    BY <2>1 DEF xOwn,
        XP!Acting, XP!AgencyRecord, XP!Branches, XP!Congress, XP!CongressVestingOK,
        XP!Executive, XP!Inability, XP!InvNCA, XP!NoCongressionalAppointment, XP!Offences,
        XP!Removal, XP!Seat, XP!TreatyStates, XP!TypeOK, XP!VestOK, XP!Vestings
<1> QED
  BY <1>1, <1>2, <1>3, StepX

LEMMA X_InvCDR ==
  ASSUME Mut # "M_SEPARATE_TRIALS",
         XMut # "M_JOINTRES",
         XMut # "M_GRH",
         CP!TypeOK,
         XP!InvCDR,
         [Next]_vars
  PROVE  XP!InvCDR'
<1>1. ASSUME [XP!Next]_XP!vars PROVE XP!InvCDR'
  BY <1>1, XP!NextInvCDR, XAssumptions
<1>2. ASSUME ConfirmVP PROVE XP!InvCDR'
  <2>1. PICK h \in C!VotesIn("House"), s \in C!VotesIn("Senate") : C!ConfirmVP(h, s)
    BY <1>2 DEF ConfirmVP
  <2>2. /\ vpNominee # NoOne
        /\ CMut = "M_VP_RECHECK" \/ vpNominee \notin disqualified
    BY <2>1 DEF C!ConfirmVP
  <2>3. /\ vicePresident' = vpNominee /\ vpNominee \in Persons
        /\ UNCHANGED <<president, impeached, disqualified, inSession, xOwn>>
    BY <1>2, <2>2 DEF ConfirmVP, CP!TypeOK, CP!Seat
  <2> QED
    BY <2>2, <2>3 DEF xOwn, XP!Seat,
        XP!Acting, XP!AgencyRecord, XP!Branches, XP!CongressDoesNotRemoveExecutors,
        XP!ExecutionIsExecutive, XP!Executive, XP!InvCDR, XP!Live, XP!TypeOK
<1>3. ASSUME NEW p \in Persons, ImpeachC(p) \/ ImpeachJ(p) PROVE XP!InvCDR'
  <2>1. /\ impeached' = impeached \cup {p}
        /\ UNCHANGED <<president, vicePresident, disqualified, inSession, xOwn>>
    BY <1>3 DEF ImpeachC, ImpeachJ, Impeaches, xOwn
  <2> QED
    BY <2>1 DEF xOwn,
        XP!Acting, XP!AgencyRecord, XP!Branches, XP!CongressDoesNotRemoveExecutors,
        XP!ExecutionIsExecutive, XP!Executive, XP!InvCDR, XP!Live, XP!TypeOK
<1> QED
  BY <1>1, <1>2, <1>3, StepX

LEMMA X_PardonScope ==
  ASSUME Mut # "M_SEPARATE_TRIALS",
         XMut # "M_DANBY",
         XMut # "M_STATECRIME",
         CP!TypeOK,
         XP!PardonScope,
         [Next]_vars
  PROVE  XP!PardonScope'
<1>1. ASSUME [XP!Next]_XP!vars PROVE XP!PardonScope'
  BY <1>1, XP!NextPardonScope, XAssumptions
<1>2. ASSUME ConfirmVP PROVE XP!PardonScope'
  <2>1. PICK h \in C!VotesIn("House"), s \in C!VotesIn("Senate") : C!ConfirmVP(h, s)
    BY <1>2 DEF ConfirmVP
  <2>2. /\ vpNominee # NoOne
        /\ CMut = "M_VP_RECHECK" \/ vpNominee \notin disqualified
    BY <2>1 DEF C!ConfirmVP
  <2>3. /\ vicePresident' = vpNominee /\ vpNominee \in Persons
        /\ UNCHANGED <<president, impeached, disqualified, inSession, xOwn>>
    BY <1>2, <2>2 DEF ConfirmVP, CP!TypeOK, CP!Seat
  <2> QED
    BY <2>2, <2>3 DEF xOwn, XP!Seat,
        XP!PardonScope
<1>3. ASSUME NEW p \in Persons, ImpeachC(p) \/ ImpeachJ(p) PROVE XP!PardonScope'
  <2>1. /\ impeached' = impeached \cup {p}
        /\ UNCHANGED <<president, vicePresident, disqualified, inSession, xOwn>>
    BY <1>3 DEF ImpeachC, ImpeachJ, Impeaches, xOwn
  <2> QED
    BY <2>1 DEF xOwn,
        XP!PardonScope
<1> QED
  BY <1>1, <1>2, <1>3, StepX

LEMMA X_WarIsCongressional ==
  ASSUME Mut # "M_SEPARATE_TRIALS",
         XMut # "M_PREROGATIVE",
         CP!TypeOK,
         XP!WarIsCongressional,
         [Next]_vars
  PROVE  XP!WarIsCongressional'
<1>1. ASSUME [XP!Next]_XP!vars PROVE XP!WarIsCongressional'
  BY <1>1, XP!NextWar, XAssumptions
<1>2. ASSUME ConfirmVP PROVE XP!WarIsCongressional'
  <2>1. PICK h \in C!VotesIn("House"), s \in C!VotesIn("Senate") : C!ConfirmVP(h, s)
    BY <1>2 DEF ConfirmVP
  <2>2. /\ vpNominee # NoOne
        /\ CMut = "M_VP_RECHECK" \/ vpNominee \notin disqualified
    BY <2>1 DEF C!ConfirmVP
  <2>3. /\ vicePresident' = vpNominee /\ vpNominee \in Persons
        /\ UNCHANGED <<president, impeached, disqualified, inSession, xOwn>>
    BY <1>2, <2>2 DEF ConfirmVP, CP!TypeOK, CP!Seat
  <2> QED
    BY <2>2, <2>3 DEF xOwn, XP!Seat,
        XP!WarIsCongressional
<1>3. ASSUME NEW p \in Persons, ImpeachC(p) \/ ImpeachJ(p) PROVE XP!WarIsCongressional'
  <2>1. /\ impeached' = impeached \cup {p}
        /\ UNCHANGED <<president, vicePresident, disqualified, inSession, xOwn>>
    BY <1>3 DEF ImpeachC, ImpeachJ, Impeaches, xOwn
  <2> QED
    BY <2>1 DEF xOwn,
        XP!WarIsCongressional
<1> QED
  BY <1>1, <1>2, <1>3, StepX

LEMMA X_TreatiesByTwoThirds ==
  ASSUME Mut # "M_SEPARATE_TRIALS",
         XMut # "M_AUG6",
         CP!TypeOK,
         XP!TreatiesByTwoThirds,
         [Next]_vars
  PROVE  XP!TreatiesByTwoThirds'
<1>1. ASSUME [XP!Next]_XP!vars PROVE XP!TreatiesByTwoThirds'
  BY <1>1, XP!NextTreaty, XAssumptions
<1>2. ASSUME ConfirmVP PROVE XP!TreatiesByTwoThirds'
  <2>1. PICK h \in C!VotesIn("House"), s \in C!VotesIn("Senate") : C!ConfirmVP(h, s)
    BY <1>2 DEF ConfirmVP
  <2>2. /\ vpNominee # NoOne
        /\ CMut = "M_VP_RECHECK" \/ vpNominee \notin disqualified
    BY <2>1 DEF C!ConfirmVP
  <2>3. /\ vicePresident' = vpNominee /\ vpNominee \in Persons
        /\ UNCHANGED <<president, impeached, disqualified, inSession, xOwn>>
    BY <1>2, <2>2 DEF ConfirmVP, CP!TypeOK, CP!Seat
  <2> QED
    BY <2>2, <2>3 DEF xOwn, XP!Seat,
        XP!TreatiesByTwoThirds
<1>3. ASSUME NEW p \in Persons, ImpeachC(p) \/ ImpeachJ(p) PROVE XP!TreatiesByTwoThirds'
  <2>1. /\ impeached' = impeached \cup {p}
        /\ UNCHANGED <<president, vicePresident, disqualified, inSession, xOwn>>
    BY <1>3 DEF ImpeachC, ImpeachJ, Impeaches, xOwn
  <2> QED
    BY <2>1 DEF xOwn,
        XP!TreatiesByTwoThirds
<1> QED
  BY <1>1, <1>2, <1>3, StepX

-----------------------------------------------------------------------------
(* The one property of Constitution.tla that another module's step could   *)
(* break: no member of Congress is impeached. Whoever Executive_A1.tla     *)
(* impeaches holds one of its offices, and whoever Judiciary.tla impeaches *)
(* sits on a bench; neither is a member, by those modules' own invariants. *)

LEMMA C_CongressNotImpeachable ==
  ASSUME Mut # "M_SEPARATE_TRIALS",
         CMut # "M_INCOMPAT",
         CMut # "M_BLOUNT",
         CP!TypeOK,
         CP!IncompatPW,
         XP!InvInc,
         JP!InvCongress,
         CP!CongressNotImpeachable,
         [Next]_vars
  PROVE  CP!CongressNotImpeachable'
<1>1. ASSUME [CP!Next]_CP!vars PROVE CP!CongressNotImpeachable'
  BY <1>1, CP!NextCongressNotImpeachable, CAssumptions
<1>2. ASSUME NEW p \in Persons, ImpeachX(p) PROVE CP!CongressNotImpeachable'
  <2>1. p \notin House \cup Senate
    BY <1>2 DEF ImpeachX, X!Impeach, X!Officers, X!InOffice, X!Live, XP!InvInc, XP!NotIn,
                XP!InOffice, XP!Live, XP!Congress
  <2> QED
    BY <1>2, <2>1 DEF ImpeachX, Impeaches, CP!CongressNotImpeachable, CP!Congress
<1>3. ASSUME NEW p \in Persons, ImpeachJ(p) PROVE CP!CongressNotImpeachable'
  <2>1. p \notin House \cup Senate
    BY <1>3 DEF ImpeachJ, J!Impeach, J!IsJudge, JP!InvCongress, JP!JudgesAreNotInCongress,
                JP!Congress
  <2> QED
    BY <1>3, <2>1 DEF ImpeachJ, Impeaches, CP!CongressNotImpeachable, CP!Congress
<1> QED
  BY <1>1, <1>2, <1>3, StepC

-----------------------------------------------------------------------------
(* The theorems: each property of each module, of this module's Spec.      *)
(* Hypotheses are the module's own (on CMut, XMut or JMut), those of the   *)
(* other modules' invariants the property leans on here, and               *)
(* M_SEPARATE_TRIALS, under which a conviction is no step of the others.   *)

THEOREM CBicameralismAlways ==
  ASSUME Mut # "M_SEPARATE_TRIALS",
         CMut # "M_UNICAMERAL"
  PROVE  Spec => []C!Bicameralism
<1>1. CP!TypeOK /\ CP!Bicameralism /\ [Next]_vars
        => (CP!TypeOK /\ CP!Bicameralism)'
  BY C_TypeOK, C_Bicameralism
<1>2. Init => CP!TypeOK /\ CP!Bicameralism
  BY InitAll, CP!InitTypeOK, CP!InitBicameralism, CAssumptions
<1>3. CP!TypeOK /\ CP!Bicameralism => C!Bicameralism
  BY DEF
        CP!Bicameralism, CP!Chambers, C!Bicameralism, C!Chambers
<1> QED
  BY <1>1, <1>2, <1>3, PTL DEF Spec

THEOREM COriginationAlways ==
  ASSUME Mut # "M_SEPARATE_TRIALS",
         CMut # "M_ORIGIN"
  PROVE  Spec => []C!Origination
<1>1. CP!TypeOK /\ CP!Origination /\ [Next]_vars
        => (CP!TypeOK /\ CP!Origination)'
  BY C_TypeOK, C_Origination
<1>2. Init => CP!TypeOK /\ CP!Origination
  BY InitAll, CP!InitTypeOK, CP!InitOrigination, CAssumptions
<1>3. CP!TypeOK /\ CP!Origination => C!Origination
  BY DEF
        CP!Origination, C!Origination
<1> QED
  BY <1>1, <1>2, <1>3, PTL DEF Spec

THEOREM CPresentmentAlways ==
  ASSUME Mut # "M_SEPARATE_TRIALS",
         CMut # "M_OVR_ONE_HOUSE",
         CMut # "M_OVR_VOTE"
  PROVE  Spec => []C!Presentment
<1>1. CP!TypeOK /\ CP!Presentment /\ [Next]_vars
        => (CP!TypeOK /\ CP!Presentment)'
  BY C_TypeOK, C_Presentment
<1>2. Init => CP!TypeOK /\ CP!Presentment
  BY InitAll, CP!InitTypeOK, CP!InitPresentment, CAssumptions
<1>3. CP!TypeOK /\ CP!Presentment => C!Presentment
  BY DEF
        CP!Chambers, CP!Members, CP!Override, CP!OverrideCarries, CP!OverrideComplete,
        CP!Presentment, CP!TwoThirds, CP!apptVars, CP!execVars, CP!impVars, C!Chambers,
        C!Members, C!Override, C!OverrideCarries, C!OverrideComplete, C!Presentment,
        C!TwoThirds, C!apptVars, C!execVars, C!impVars, C!Cardinality, C!IsFiniteSet,
        CP!Cardinality, CP!IsFiniteSet
<1> QED
  BY <1>1, <1>2, <1>3, PTL DEF Spec

THEOREM CTenDayRuleAlways ==
  ASSUME Mut # "M_SEPARATE_TRIALS",
         CMut # "M_NO_POCKET",
         CMut # "M_POCKET_SITTING"
  PROVE  Spec => []C!TenDayRule
<1>1. CP!TypeOK /\ CP!TenDayRule /\ [Next]_vars
        => (CP!TypeOK /\ CP!TenDayRule)'
  BY C_TypeOK, C_TenDayRule
<1>2. Init => CP!TypeOK /\ CP!TenDayRule
  BY InitAll, CP!InitTypeOK, CP!InitTenDayRule, CAssumptions
<1>3. CP!TypeOK /\ CP!TenDayRule => C!TenDayRule
  BY DEF
        CP!TenDayRule, C!TenDayRule
<1> QED
  BY <1>1, <1>2, <1>3, PTL DEF Spec

THEOREM CConvictionTwoThirdsAlways ==
  ASSUME Mut # "M_SEPARATE_TRIALS",
         CMut # "M_CONVICT_VOTE"
  PROVE  Spec => []C!ConvictionTwoThirds
<1>1. CP!TypeOK /\ CP!ConvictionTwoThirds /\ [Next]_vars
        => (CP!TypeOK /\ CP!ConvictionTwoThirds)'
  BY C_TypeOK, C_ConvictionTwoThirds
<1>2. Init => CP!TypeOK /\ CP!ConvictionTwoThirds
  BY InitAll, CP!InitTypeOK, CP!InitConvictionTwoThirds, CAssumptions
<1>3. CP!TypeOK /\ CP!ConvictionTwoThirds => C!ConvictionTwoThirds
  BY DEF
        CP!ConvictionTwoThirds, C!ConvictionTwoThirds
<1> QED
  BY <1>1, <1>2, <1>3, PTL DEF Spec

THEOREM CTwoTermLimitAlways ==
  ASSUME Mut # "M_SEPARATE_TRIALS",
         CMut # "M_XXII"
  PROVE  Spec => []C!TwoTermLimit
<1>1. CP!TypeOK /\ CP!TwoTermLimit /\ [Next]_vars
        => (CP!TypeOK /\ CP!TwoTermLimit)'
  BY C_TypeOK, C_TwoTermLimit
<1>2. Init => CP!TypeOK /\ CP!TwoTermLimit
  BY InitAll, CP!InitTypeOK, CP!InitTwoTermLimit, CAssumptions
<1>3. CP!TypeOK /\ CP!TwoTermLimit => C!TwoTermLimit
  BY DEF
        CP!TwoTermLimit, C!TwoTermLimit
<1> QED
  BY <1>1, <1>2, <1>3, PTL DEF Spec

THEOREM CXXVBothHousesAlways ==
  ASSUME Mut # "M_SEPARATE_TRIALS",
         CMut # "M_XXV_SENATE"
  PROVE  Spec => []C!XXVBothHouses
<1>1. CP!TypeOK /\ CP!XXVBothHouses /\ [Next]_vars
        => (CP!TypeOK /\ CP!XXVBothHouses)'
  BY C_TypeOK, C_XXVBothHouses
<1>2. Init => CP!TypeOK /\ CP!XXVBothHouses
  BY InitAll, CP!InitTypeOK, CP!InitXXVBothHouses, CAssumptions
<1>3. CP!TypeOK /\ CP!XXVBothHouses => C!XXVBothHouses
  BY DEF
        CP!XXVBothHouses, C!XXVBothHouses
<1> QED
  BY <1>1, <1>2, <1>3, PTL DEF Spec

THEOREM CRecessAppointmentsInRecessAlways ==
  ASSUME Mut # "M_SEPARATE_TRIALS",
         CMut # "M_PRO_FORMA"
  PROVE  Spec => []C!RecessAppointmentsInRecess
<1>1. CP!TypeOK /\ CP!RecessAppointmentsInRecess /\ [Next]_vars
        => (CP!TypeOK /\ CP!RecessAppointmentsInRecess)'
  BY C_TypeOK, C_RecessAppointmentsInRecess
<1>2. Init => CP!TypeOK /\ CP!RecessAppointmentsInRecess
  BY InitAll, CP!InitTypeOK, CP!InitRecessAppointmentsInRecess, CAssumptions
<1>3. CP!TypeOK /\ CP!RecessAppointmentsInRecess => C!RecessAppointmentsInRecess
  BY DEF
        CP!RecessAppointmentsInRecess, C!RecessAppointmentsInRecess
<1> QED
  BY <1>1, <1>2, <1>3, PTL DEF Spec

THEOREM CArticleVAlways ==
  ASSUME Mut # "M_SEPARATE_TRIALS",
         CMut # "M_RATIFY_VOTE",
         CMut # "M_SUFFRAGE"
  PROVE  Spec => []C!ArticleV
<1>1. CP!TypeOK /\ CP!ArticleV /\ [Next]_vars
        => (CP!TypeOK /\ CP!ArticleV)'
  BY C_TypeOK, C_ArticleV
<1>2. Init => CP!TypeOK /\ CP!ArticleV
  BY InitAll, CP!InitTypeOK, CP!InitArticleV, CAssumptions
<1>3. CP!TypeOK /\ CP!ArticleV => C!ArticleV
  BY DEF
        CP!ArticleV, CP!ThreeQuarters, C!ArticleV, C!ThreeQuarters, C!Cardinality,
        C!IsFiniteSet, CP!Cardinality, CP!IsFiniteSet
<1> QED
  BY <1>1, <1>2, <1>3, PTL DEF Spec

THEOREM CIncompatibilityAlways ==
  ASSUME Mut # "M_SEPARATE_TRIALS",
         CMut # "M_INCOMPAT"
  PROVE  Spec => []C!Incompatibility
<1>1. CP!TypeOK /\ CP!IncompatPW /\ [Next]_vars
        => (CP!TypeOK /\ CP!IncompatPW)'
  BY C_TypeOK, C_IncompatPW
<1>2. Init => CP!TypeOK /\ CP!IncompatPW
  BY InitAll, CP!InitTypeOK, CP!InitIncompatPW, CAssumptions
<1>3. CP!TypeOK /\ CP!IncompatPW => C!Incompatibility
  BY CP!IncompatPWImplies, CAssumptions DEF
        CP!Congress, CP!Incompatibility, CP!Officeholders, C!Congress, C!Incompatibility,
        C!Officeholders
<1> QED
  BY <1>1, <1>2, <1>3, PTL DEF Spec

THEOREM CDisqualificationAlways ==
  ASSUME Mut # "M_SEPARATE_TRIALS",
         CMut # "M_DQ",
         CMut # "M_VP_RECHECK",
         CMut # "M_CONSENT_RECHECK",
         CMut # "M_NO_REMOVAL"
  PROVE  Spec => []C!Disqualification
<1>1. CP!TypeOK /\ CP!DisqPW /\ [Next]_vars
        => (CP!TypeOK /\ CP!DisqPW)'
  BY C_TypeOK, C_DisqPW
<1>2. Init => CP!TypeOK /\ CP!DisqPW
  BY InitAll, CP!InitTypeOK, CP!InitDisqPW, CAssumptions
<1>3. CP!TypeOK /\ CP!DisqPW => C!Disqualification
  BY CP!DisqPWImplies, CAssumptions DEF
        CP!Disqualification, CP!Officeholders, C!Disqualification, C!Officeholders
<1> QED
  BY <1>1, <1>2, <1>3, PTL DEF Spec

THEOREM CPresidentNotVPAlways ==
  ASSUME Mut # "M_SEPARATE_TRIALS",
         CMut # "M_ONE_PERSON"
  PROVE  Spec => []C!PresidentNotVP
<1>1. CP!TypeOK /\ CP!PresidentNotVPInv /\ [Next]_vars
        => (CP!TypeOK /\ CP!PresidentNotVPInv)'
  BY C_TypeOK, C_PresidentNotVPInv
<1>2. Init => CP!TypeOK /\ CP!PresidentNotVPInv
  BY InitAll, CP!InitTypeOK, CP!InitPresidentNotVPInv, CAssumptions
<1>3. CP!TypeOK /\ CP!PresidentNotVPInv => C!PresidentNotVP
  BY DEF CP!PresidentNotVPInv,
        CP!PresidentNotVP, C!PresidentNotVP
<1> QED
  BY <1>1, <1>2, <1>3, PTL DEF Spec

THEOREM CCongressNotImpeachableAlways ==
  ASSUME Mut # "M_SEPARATE_TRIALS",
         CMut # "M_INCOMPAT",
         XMut # "M_PLACEMEN",
         JMut # "M_INCOMPAT",
         CMut # "M_BLOUNT"
  PROVE  Spec => []C!CongressNotImpeachable
<1>1. CP!TypeOK /\ CP!IncompatPW /\ XP!InvInc /\ JP!InvCongress /\ CP!CongressNotImpeachable /\ [Next]_vars
        => (CP!TypeOK /\ CP!IncompatPW /\ XP!InvInc /\ JP!InvCongress /\ CP!CongressNotImpeachable)'
  BY C_TypeOK, C_IncompatPW, X_InvInc, J_InvCongress, C_CongressNotImpeachable
<1>2. Init => CP!TypeOK /\ CP!IncompatPW /\ XP!InvInc /\ JP!InvCongress /\ CP!CongressNotImpeachable
  BY InitAll, CP!InitTypeOK, CP!InitIncompatPW, XP!InitInvInc, JP!InitInvCongress, CP!InitCongressNotImpeachable, CAssumptions, XAssumptions, JAssumptions
<1>3. CP!TypeOK /\ CP!IncompatPW /\ XP!InvInc /\ JP!InvCongress /\ CP!CongressNotImpeachable => C!CongressNotImpeachable
  BY DEF
        CP!Congress, CP!CongressNotImpeachable, C!Congress, C!CongressNotImpeachable
<1> QED
  BY <1>1, <1>2, <1>3, PTL DEF Spec

THEOREM XOneExecutiveAlways ==
  ASSUME Mut # "M_SEPARATE_TRIALS",
         CMut # "M_ONE_PERSON",
         XMut # "M_SAMEPERSON",
         XMut # "M_NOVP"
  PROVE  Spec => []X!OneExecutive
<1>1. CP!TypeOK /\ CP!PresidentNotVPInv /\ XP!InvOE /\ [Next]_vars
        => (CP!TypeOK /\ CP!PresidentNotVPInv /\ XP!InvOE)'
  BY C_TypeOK, C_PresidentNotVPInv, X_InvOE
<1>2. Init => CP!TypeOK /\ CP!PresidentNotVPInv /\ XP!InvOE
  BY InitAll, CP!InitTypeOK, CP!InitPresidentNotVPInv, XP!InitInvOE, CAssumptions, XAssumptions
<1>3. CP!TypeOK /\ CP!PresidentNotVPInv /\ XP!InvOE => X!OneExecutive
  BY CongressWF DEF
        XP!Acting, XP!ActingSeated, XP!AgencyRecord, XP!Branches, XP!Congress,
        XP!DistinctOffices, XP!Executive, XP!Inability, XP!InvOE, XP!Offences, XP!OneExecutive,
        XP!Removal, XP!Seat, XP!TreatyStates, XP!TypeOK, XP!Vestings, X!Acting, X!AgencyRecord,
        X!Branches, X!Congress, X!Executive, X!Inability, X!Offences, X!OneExecutive, X!Removal,
        X!Seat, X!TreatyStates, X!TypeOK, X!Vestings
<1> QED
  BY <1>1, <1>2, <1>3, PTL DEF Spec

THEOREM XIncompatibilityAlways ==
  ASSUME Mut # "M_SEPARATE_TRIALS",
         CMut # "M_INCOMPAT",
         XMut # "M_PLACEMEN"
  PROVE  Spec => []X!Incompatibility
<1>1. CP!TypeOK /\ CP!IncompatPW /\ XP!InvInc /\ [Next]_vars
        => (CP!TypeOK /\ CP!IncompatPW /\ XP!InvInc)'
  BY C_TypeOK, C_IncompatPW, X_InvInc
<1>2. Init => CP!TypeOK /\ CP!IncompatPW /\ XP!InvInc
  BY InitAll, CP!InitTypeOK, CP!InitIncompatPW, XP!InitInvInc, CAssumptions, XAssumptions
<1>3. CP!TypeOK /\ CP!IncompatPW /\ XP!InvInc => X!Incompatibility
  BY CongressWF DEF
        XP!Acting, XP!AgencyRecord, XP!Branches, XP!Congress, XP!Executive, XP!InOffice,
        XP!Inability, XP!Incompatibility, XP!InvInc, XP!Live, XP!NotIn, XP!Offences,
        XP!Officers, XP!Removal, XP!Seat, XP!TreatyStates, XP!TypeOK, XP!Vestings, X!Acting,
        X!AgencyRecord, X!Branches, X!Congress, X!Executive, X!InOffice, X!Inability,
        X!Incompatibility, X!Live, X!Offences, X!Officers, X!Removal, X!Seat, X!TreatyStates,
        X!TypeOK, X!Vestings
<1> QED
  BY <1>1, <1>2, <1>3, PTL DEF Spec

THEOREM XDisqualificationAlways ==
  ASSUME Mut # "M_SEPARATE_TRIALS",
         CMut # "M_ONE_PERSON",
         XMut # "M_DISQUAL",
         XMut # "M_SAMEPERSON",
         CMut # "M_VP_RECHECK"
  PROVE  Spec => []X!Disqualification
<1>1. CP!TypeOK /\ CP!PresidentNotVPInv /\ XP!InvDis /\ [Next]_vars
        => (CP!TypeOK /\ CP!PresidentNotVPInv /\ XP!InvDis)'
  BY C_TypeOK, C_PresidentNotVPInv, X_InvDis
<1>2. Init => CP!TypeOK /\ CP!PresidentNotVPInv /\ XP!InvDis
  BY InitAll, CP!InitTypeOK, CP!InitPresidentNotVPInv, XP!InitInvDis, CAssumptions, XAssumptions
<1>3. CP!TypeOK /\ CP!PresidentNotVPInv /\ XP!InvDis => X!Disqualification
  BY CongressWF DEF
        XP!Acting, XP!AgencyRecord, XP!Branches, XP!Congress, XP!Disqualification,
        XP!DistinctOffices, XP!Executive, XP!InOffice, XP!Inability, XP!InvDis, XP!Live,
        XP!NotIn, XP!Offences, XP!Officers, XP!Removal, XP!Seat, XP!TreatyStates, XP!TypeOK,
        XP!Vestings, X!Acting, X!AgencyRecord, X!Branches, X!Congress, X!Disqualification,
        X!Executive, X!InOffice, X!Inability, X!Live, X!Offences, X!Officers, X!Removal, X!Seat,
        X!TreatyStates, X!TypeOK, X!Vestings
<1> QED
  BY <1>1, <1>2, <1>3, PTL DEF Spec

THEOREM XActingIsNotHeadAlways ==
  ASSUME Mut # "M_SEPARATE_TRIALS",
         XMut # "M_ACTWHILEFILLED"
  PROVE  Spec => []X!ActingIsNotHead
<1>1. CP!TypeOK /\ XP!InvANH /\ [Next]_vars
        => (CP!TypeOK /\ XP!InvANH)'
  BY C_TypeOK, X_InvANH
<1>2. Init => CP!TypeOK /\ XP!InvANH
  BY InitAll, CP!InitTypeOK, XP!InitInvANH, CAssumptions, XAssumptions
<1>3. CP!TypeOK /\ XP!InvANH => X!ActingIsNotHead
  BY CongressWF DEF
        XP!Acting, XP!ActingIsNotHead, XP!AgencyRecord, XP!Branches, XP!Congress, XP!Executive,
        XP!Inability, XP!InvANH, XP!Live, XP!Offences, XP!Removal, XP!Seat, XP!TreatyStates,
        XP!TypeOK, XP!Vestings, X!Acting, X!ActingIsNotHead, X!AgencyRecord, X!Branches,
        X!Congress, X!Executive, X!Inability, X!Live, X!Offences, X!Removal, X!Seat,
        X!TreatyStates, X!TypeOK, X!Vestings
<1> QED
  BY <1>1, <1>2, <1>3, PTL DEF Spec

THEOREM XActingIsTemporaryAlways ==
  ASSUME Mut # "M_SEPARATE_TRIALS",
         XMut # "M_PREFVRA"
  PROVE  Spec => []X!ActingIsTemporary
<1>1. CP!TypeOK /\ XP!InvAT /\ [Next]_vars
        => (CP!TypeOK /\ XP!InvAT)'
  BY C_TypeOK, X_InvAT
<1>2. Init => CP!TypeOK /\ XP!InvAT
  BY InitAll, CP!InitTypeOK, XP!InitInvAT, CAssumptions, XAssumptions
<1>3. CP!TypeOK /\ XP!InvAT => X!ActingIsTemporary
  BY CongressWF DEF
        XP!Acting, XP!ActingIsTemporary, XP!AgencyRecord, XP!Branches, XP!Congress,
        XP!Executive, XP!Inability, XP!InvAT, XP!Offences, XP!Removal, XP!Seat, XP!TreatyStates,
        XP!TypeOK, XP!Vestings, X!Acting, X!ActingIsTemporary, X!AgencyRecord, X!Branches,
        X!Congress, X!Executive, X!Inability, X!Offences, X!Removal, X!Seat, X!TreatyStates,
        X!TypeOK, X!Vestings
<1> QED
  BY <1>1, <1>2, <1>3, PTL DEF Spec

THEOREM XExecutionIsExecutiveAlways ==
  ASSUME Mut # "M_SEPARATE_TRIALS",
         XMut # "M_GRH"
  PROVE  Spec => []X!ExecutionIsExecutive
<1>1. CP!TypeOK /\ XP!InvEE /\ [Next]_vars
        => (CP!TypeOK /\ XP!InvEE)'
  BY C_TypeOK, X_InvEE
<1>2. Init => CP!TypeOK /\ XP!InvEE
  BY InitAll, CP!InitTypeOK, XP!InitInvEE, CAssumptions, XAssumptions
<1>3. CP!TypeOK /\ XP!InvEE => X!ExecutionIsExecutive
  BY CongressWF DEF
        XP!Acting, XP!AgencyRecord, XP!Branches, XP!Congress, XP!ExecutionIsExecutive,
        XP!Executive, XP!Inability, XP!InvEE, XP!Live, XP!Offences, XP!Removal, XP!Seat,
        XP!TreatyStates, XP!TypeOK, XP!Vestings, X!Acting, X!AgencyRecord, X!Branches,
        X!Congress, X!ExecutionIsExecutive, X!Executive, X!Inability, X!Live, X!Offences,
        X!Removal, X!Seat, X!TreatyStates, X!TypeOK, X!Vestings
<1> QED
  BY <1>1, <1>2, <1>3, PTL DEF Spec

THEOREM XUnitaryExecutiveAlways ==
  ASSUME Mut # "M_SEPARATE_TRIALS",
         XMut # "M_HUMPHREY"
  PROVE  Spec => []X!UnitaryExecutive
<1>1. CP!TypeOK /\ XP!InvUE /\ [Next]_vars
        => (CP!TypeOK /\ XP!InvUE)'
  BY C_TypeOK, X_InvUE
<1>2. Init => CP!TypeOK /\ XP!InvUE
  BY InitAll, CP!InitTypeOK, XP!InitInvUE, CAssumptions, XAssumptions
<1>3. CP!TypeOK /\ XP!InvUE => X!UnitaryExecutive
  BY CongressWF DEF
        XP!Acting, XP!AgencyRecord, XP!Branches, XP!Congress, XP!Executive, XP!Inability,
        XP!InvUE, XP!Live, XP!Offences, XP!Removal, XP!Seat, XP!TreatyStates, XP!TypeOK,
        XP!UnitaryExecutive, XP!Vestings, X!Acting, X!AgencyRecord, X!Branches, X!Congress,
        X!Executive, X!Inability, X!Live, X!Offences, X!Removal, X!Seat, X!TreatyStates,
        X!TypeOK, X!UnitaryExecutive, X!Vestings
<1> QED
  BY <1>1, <1>2, <1>3, PTL DEF Spec

THEOREM XNoCongressionalAppointmentAlways ==
  ASSUME Mut # "M_SEPARATE_TRIALS",
         XMut # "M_FECA"
  PROVE  Spec => []X!NoCongressionalAppointment
<1>1. CP!TypeOK /\ XP!InvNCA /\ [Next]_vars
        => (CP!TypeOK /\ XP!InvNCA)'
  BY C_TypeOK, X_InvNCA
<1>2. Init => CP!TypeOK /\ XP!InvNCA
  BY InitAll, CP!InitTypeOK, XP!InitInvNCA, CAssumptions, XAssumptions
<1>3. CP!TypeOK /\ XP!InvNCA => X!NoCongressionalAppointment
  BY CongressWF DEF
        XP!Acting, XP!AgencyRecord, XP!Branches, XP!Congress, XP!CongressVestingOK,
        XP!Executive, XP!Inability, XP!InvNCA, XP!NoCongressionalAppointment, XP!Offences,
        XP!Removal, XP!Seat, XP!TreatyStates, XP!TypeOK, XP!VestOK, XP!Vestings, X!Acting,
        X!AgencyRecord, X!Branches, X!Congress, X!Executive, X!Inability,
        X!NoCongressionalAppointment, X!Offences, X!Removal, X!Seat, X!TreatyStates, X!TypeOK,
        X!Vestings
<1> QED
  BY <1>1, <1>2, <1>3, PTL DEF Spec

THEOREM XCongressDoesNotRemoveExecutorsAlways ==
  ASSUME Mut # "M_SEPARATE_TRIALS",
         XMut # "M_JOINTRES",
         XMut # "M_GRH"
  PROVE  Spec => []X!CongressDoesNotRemoveExecutors
<1>1. CP!TypeOK /\ XP!InvCDR /\ [Next]_vars
        => (CP!TypeOK /\ XP!InvCDR)'
  BY C_TypeOK, X_InvCDR
<1>2. Init => CP!TypeOK /\ XP!InvCDR
  BY InitAll, CP!InitTypeOK, XP!InitInvCDR, CAssumptions, XAssumptions
<1>3. CP!TypeOK /\ XP!InvCDR => X!CongressDoesNotRemoveExecutors
  BY CongressWF DEF
        XP!Acting, XP!AgencyRecord, XP!Branches, XP!Congress, XP!CongressDoesNotRemoveExecutors,
        XP!ExecutionIsExecutive, XP!Executive, XP!Inability, XP!InvCDR, XP!Live, XP!Offences,
        XP!Removal, XP!Seat, XP!TreatyStates, XP!TypeOK, XP!Vestings, X!Acting, X!AgencyRecord,
        X!Branches, X!Congress, X!CongressDoesNotRemoveExecutors, X!ExecutionIsExecutive,
        X!Executive, X!Inability, X!Live, X!Offences, X!Removal, X!Seat, X!TreatyStates,
        X!TypeOK, X!Vestings
<1> QED
  BY <1>1, <1>2, <1>3, PTL DEF Spec

THEOREM XPardonScopeAlways ==
  ASSUME Mut # "M_SEPARATE_TRIALS",
         XMut # "M_DANBY",
         XMut # "M_STATECRIME"
  PROVE  Spec => []X!PardonScope
<1>1. CP!TypeOK /\ XP!TypeOK /\ XP!PardonScope /\ [Next]_vars
        => (CP!TypeOK /\ XP!TypeOK /\ XP!PardonScope)'
  BY C_TypeOK, X_TypeOK, X_PardonScope
<1>2. Init => CP!TypeOK /\ XP!TypeOK /\ XP!PardonScope
  BY InitAll, CP!InitTypeOK, XP!InitTypeOK, CAssumptions, XAssumptions DEF XP!Init, XP!PardonScope
<1>3. CP!TypeOK /\ XP!TypeOK /\ XP!PardonScope => X!PardonScope
  BY DEF
        XP!PardonScope, X!PardonScope
<1> QED
  BY <1>1, <1>2, <1>3, PTL DEF Spec

THEOREM XWarIsCongressionalAlways ==
  ASSUME Mut # "M_SEPARATE_TRIALS",
         XMut # "M_PREROGATIVE"
  PROVE  Spec => []X!WarIsCongressional
<1>1. CP!TypeOK /\ XP!TypeOK /\ XP!WarIsCongressional /\ [Next]_vars
        => (CP!TypeOK /\ XP!TypeOK /\ XP!WarIsCongressional)'
  BY C_TypeOK, X_TypeOK, X_WarIsCongressional
<1>2. Init => CP!TypeOK /\ XP!TypeOK /\ XP!WarIsCongressional
  BY InitAll, CP!InitTypeOK, XP!InitTypeOK, CAssumptions, XAssumptions DEF XP!Init, XP!WarIsCongressional
<1>3. CP!TypeOK /\ XP!TypeOK /\ XP!WarIsCongressional => X!WarIsCongressional
  BY DEF
        XP!WarIsCongressional, X!WarIsCongressional
<1> QED
  BY <1>1, <1>2, <1>3, PTL DEF Spec

THEOREM XTreatiesByTwoThirdsAlways ==
  ASSUME Mut # "M_SEPARATE_TRIALS",
         XMut # "M_AUG6"
  PROVE  Spec => []X!TreatiesByTwoThirds
<1>1. CP!TypeOK /\ XP!TypeOK /\ XP!TreatiesByTwoThirds /\ [Next]_vars
        => (CP!TypeOK /\ XP!TypeOK /\ XP!TreatiesByTwoThirds)'
  BY C_TypeOK, X_TypeOK, X_TreatiesByTwoThirds
<1>2. Init => CP!TypeOK /\ XP!TypeOK /\ XP!TreatiesByTwoThirds
  BY InitAll, CP!InitTypeOK, XP!InitTypeOK, CAssumptions, XAssumptions DEF XP!Init, XP!TreatiesByTwoThirds
<1>3. CP!TypeOK /\ XP!TypeOK /\ XP!TreatiesByTwoThirds => X!TreatiesByTwoThirds
  BY DEF
        XP!TreatiesByTwoThirds, X!TreatiesByTwoThirds
<1> QED
  BY <1>1, <1>2, <1>3, PTL DEF Spec

THEOREM JOneSupremeCourtAlways ==
  ASSUME Mut # "M_SEPARATE_TRIALS",
         JMut # "M_ABOLISH_SC",
         JMut # "M_COURT_OF_UNION",
         JMut # "M_REESTABLISH"
  PROVE  Spec => []J!OneSupremeCourt
<1>1. JP!InvOne /\ [Next]_vars
        => (JP!InvOne)'
  BY J_InvOne
<1>2. Init => JP!InvOne
  BY InitAll, JP!InitInvOne, JAssumptions
<1>3. JP!InvOne => J!OneSupremeCourt
  BY DEF
        JP!CaseRecord, JP!CaseTypes, JP!FiledInCourt, JP!InvOne, JP!JudgeTypes,
        JP!OneSupremeCourt, JP!Seat, JP!Shape, JP!Status, JP!Tiers, JP!Verdicts, J!CaseRecord,
        J!OneSupremeCourt, J!Seat, J!Status, J!Tiers, J!Verdicts
<1> QED
  BY <1>1, <1>2, <1>3, PTL DEF Spec

THEOREM JCourtsAreEstablishedAlways ==
  ASSUME Mut # "M_SEPARATE_TRIALS"
  PROVE  Spec => []J!CourtsAreEstablished
<1>1. JP!InvEstab /\ [Next]_vars
        => (JP!InvEstab)'
  BY J_InvEstab
<1>2. Init => JP!InvEstab
  BY InitAll, JP!InitInvEstab, JAssumptions
<1>3. JP!InvEstab => J!CourtsAreEstablished
  BY DEF
        JP!CaseRecord, JP!CaseTypes, JP!CourtsAreEstablished, JP!FiledInCourt, JP!InvEstab,
        JP!JudgeTypes, JP!Seat, JP!Shape, JP!Status, JP!Tiers, JP!Verdicts, J!CaseRecord,
        J!CourtsAreEstablished, J!Seat, J!Status, J!Tiers, J!Verdicts
<1> QED
  BY <1>1, <1>2, <1>3, PTL DEF Spec

THEOREM JBenchFitsSeatsAlways ==
  ASSUME Mut # "M_SEPARATE_TRIALS",
         JMut # "M_REESTABLISH",
         JMut # "M_SHRINK",
         JMut # "M_VACANCY_RECHECK",
         JMut # "M_CHIEF_RECHECK"
  PROVE  Spec => []J!BenchFitsSeats
<1>1. JP!InvSeats /\ [Next]_vars
        => (JP!InvSeats)'
  BY J_InvSeats
<1>2. Init => JP!InvSeats
  BY InitAll, JP!InitInvSeats, JAssumptions
<1>3. JP!InvSeats => J!BenchFitsSeats
  BY DEF
        JP!BenchFitsSeats, JP!CaseRecord, JP!CaseTypes, JP!EmptyWhenAbsent, JP!FiledInCourt,
        JP!InvSeats, JP!JudgeTypes, JP!Seat, JP!Shape, JP!Status, JP!Tiers, JP!Verdicts,
        J!BenchFitsSeats, J!CaseRecord, J!Seat, J!Status, J!Tiers, J!Verdicts, J!Cardinality,
        J!IsFiniteSet, JP!Cardinality, JP!IsFiniteSet
<1> QED
  BY <1>1, <1>2, <1>3, PTL DEF Spec

THEOREM JNoJudgeOnTwoCourtsAlways ==
  ASSUME Mut # "M_SEPARATE_TRIALS",
         JMut # "M_CONFIRM_RECHECK",
         JMut # "M_CHIEF_RECHECK"
  PROVE  Spec => []J!NoJudgeOnTwoCourts
<1>1. JP!InvTwo /\ [Next]_vars
        => (JP!InvTwo)'
  BY J_InvTwo
<1>2. Init => JP!InvTwo
  BY InitAll, JP!InitInvTwo, JAssumptions
<1>3. JP!InvTwo => J!NoJudgeOnTwoCourts
  BY DEF
        JP!CaseRecord, JP!CaseTypes, JP!FiledInCourt, JP!InvTwo, JP!JudgeTypes,
        JP!NoJudgeOnTwoCourts, JP!Seat, JP!Shape, JP!Status, JP!Tiers, JP!Verdicts,
        J!CaseRecord, J!NoJudgeOnTwoCourts, J!Seat, J!Status, J!Tiers, J!Verdicts
<1> QED
  BY <1>1, <1>2, <1>3, PTL DEF Spec

THEOREM JJudgesAreNotInCongressAlways ==
  ASSUME Mut # "M_SEPARATE_TRIALS",
         JMut # "M_INCOMPAT"
  PROVE  Spec => []J!JudgesAreNotInCongress
<1>1. JP!InvCongress /\ [Next]_vars
        => (JP!InvCongress)'
  BY J_InvCongress
<1>2. Init => JP!InvCongress
  BY InitAll, JP!InitInvCongress, JAssumptions
<1>3. JP!InvCongress => J!JudgesAreNotInCongress
  BY DEF
        JP!CaseRecord, JP!CaseTypes, JP!Congress, JP!FiledInCourt, JP!InvCongress,
        JP!JudgeTypes, JP!JudgesAreNotInCongress, JP!NomineesNotInCongress, JP!Seat, JP!Shape,
        JP!Status, JP!Tiers, JP!Verdicts, J!CaseRecord, J!Congress, J!JudgesAreNotInCongress,
        J!Seat, J!Status, J!Tiers, J!Verdicts
<1> QED
  BY <1>1, <1>2, <1>3, PTL DEF Spec

THEOREM JDisqualifiedDoNotSitAlways ==
  ASSUME Mut # "M_SEPARATE_TRIALS",
         JMut # "M_DISQUAL"
  PROVE  Spec => []J!DisqualifiedDoNotSit
<1>1. JP!InvDisq /\ [Next]_vars
        => (JP!InvDisq)'
  BY J_InvDisq
<1>2. Init => JP!InvDisq
  BY InitAll, JP!InitInvDisq, JAssumptions
<1>3. JP!InvDisq => J!DisqualifiedDoNotSit
  BY DEF
        JP!CaseRecord, JP!CaseTypes, JP!DisqualifiedDoNotSit, JP!FiledInCourt, JP!InvDisq,
        JP!JudgeTypes, JP!NomineesNotDisqualified, JP!Seat, JP!Shape, JP!Status, JP!Tiers,
        JP!Verdicts, J!CaseRecord, J!DisqualifiedDoNotSit, J!Seat, J!Status, J!Tiers, J!Verdicts
<1> QED
  BY <1>1, <1>2, <1>3, PTL DEF Spec

THEOREM JChiefJusticeSitsAlways ==
  ASSUME Mut # "M_SEPARATE_TRIALS",
         JMut # "M_ABOLISH_SC",
         JMut # "M_REESTABLISH",
         JMut # "M_TENURE"
  PROVE  Spec => []J!ChiefJusticeSits
<1>1. JP!InvChief /\ [Next]_vars
        => (JP!InvChief)'
  BY J_InvChief
<1>2. Init => JP!InvChief
  BY InitAll, JP!InitInvChief, JAssumptions
<1>3. JP!InvChief => J!ChiefJusticeSits
  BY DEF
        JP!CaseRecord, JP!CaseTypes, JP!ChiefJusticeSits, JP!FiledInCourt, JP!InvChief,
        JP!JudgeTypes, JP!Seat, JP!Shape, JP!Status, JP!Tiers, JP!Verdicts, J!CaseRecord,
        J!ChiefJusticeSits, J!Seat, J!Status, J!Tiers, J!Verdicts
<1> QED
  BY <1>1, <1>2, <1>3, PTL DEF Spec

THEOREM JCompensationClauseAlways ==
  ASSUME Mut # "M_SEPARATE_TRIALS",
         JMut # "M_PAYCUT"
  PROVE  Spec => []J!CompensationClause
<1>1. JP!InvPay /\ [Next]_vars
        => (JP!InvPay)'
  BY J_InvPay
<1>2. Init => JP!InvPay
  BY InitAll, JP!InitInvPay, JAssumptions
<1>3. JP!InvPay => J!CompensationClause
  BY DEF
        JP!CaseRecord, JP!CaseTypes, JP!CompensationClause, JP!FiledInCourt, JP!InvPay,
        JP!JudgeTypes, JP!Seat, JP!Shape, JP!Status, JP!Tiers, JP!Verdicts, J!CaseRecord,
        J!CompensationClause, J!Seat, J!Status, J!Tiers, J!Verdicts
<1> QED
  BY <1>1, <1>2, <1>3, PTL DEF Spec

THEOREM JGoodBehaviourAlways ==
  ASSUME Mut # "M_SEPARATE_TRIALS",
         JMut # "M_TENURE",
         JMut # "M_NOIMPEACH",
         JMut # "M_CHASE"
  PROVE  Spec => []J!GoodBehaviour
<1>1. JP!InvTenure /\ [Next]_vars
        => (JP!InvTenure)'
  BY J_InvTenure
<1>2. Init => JP!InvTenure
  BY InitAll, JP!InitInvTenure, JAssumptions
<1>3. JP!InvTenure => J!GoodBehaviour
  BY DEF
        JP!CaseRecord, JP!CaseTypes, JP!FiledInCourt, JP!GoodBehaviour, JP!InvTenure,
        JP!JudgeTypes, JP!Seat, JP!Shape, JP!Status, JP!Tiers, JP!Verdicts, J!CaseRecord,
        J!GoodBehaviour, J!Seat, J!Status, J!Tiers, J!Verdicts
<1> QED
  BY <1>1, <1>2, <1>3, PTL DEF Spec

THEOREM JOriginalJurisdictionAlways ==
  ASSUME Mut # "M_SEPARATE_TRIALS",
         JMut # "M_MARBURY"
  PROVE  Spec => []J!OriginalJurisdiction
<1>1. JP!InvOrig /\ [Next]_vars
        => (JP!InvOrig)'
  BY J_InvOrig
<1>2. Init => JP!InvOrig
  BY InitAll, JP!InitInvOrig, JAssumptions
<1>3. JP!InvOrig => J!OriginalJurisdiction
  BY DEF
        JP!CaseRecord, JP!CaseTypes, JP!FiledInCourt, JP!InvOrig, JP!JudgeTypes,
        JP!OriginalJurisdiction, JP!OriginalKinds, JP!Seat, JP!Shape, JP!Status, JP!Tiers,
        JP!Verdicts, J!CaseRecord, J!OriginalJurisdiction, J!OriginalKinds, J!Seat, J!Status,
        J!Tiers, J!Verdicts
<1> QED
  BY <1>1, <1>2, <1>3, PTL DEF Spec

THEOREM JEleventhAmendmentAlways ==
  ASSUME Mut # "M_SEPARATE_TRIALS",
         JMut # "M_CHISHOLM"
  PROVE  Spec => []J!EleventhAmendment
<1>1. JP!InvXI /\ [Next]_vars
        => (JP!InvXI)'
  BY J_InvXI
<1>2. Init => JP!InvXI
  BY InitAll, JP!InitInvXI, JAssumptions
<1>3. JP!InvXI => J!EleventhAmendment
  BY DEF
        JP!CaseRecord, JP!CaseTypes, JP!EleventhAmendment, JP!FiledInCourt, JP!InvXI,
        JP!JudgeTypes, JP!Seat, JP!Shape, JP!Status, JP!Tiers, JP!Verdicts, J!CaseRecord,
        J!EleventhAmendment, J!Seat, J!Status, J!Tiers, J!Verdicts
<1> QED
  BY <1>1, <1>2, <1>3, PTL DEF Spec

THEOREM JAppealsCourtsAreAppellateAlways ==
  ASSUME Mut # "M_SEPARATE_TRIALS",
         JMut # "M_CIRCUIT"
  PROVE  Spec => []J!AppealsCourtsAreAppellate
<1>1. JP!InvAppell /\ [Next]_vars
        => (JP!InvAppell)'
  BY J_InvAppell
<1>2. Init => JP!InvAppell
  BY InitAll, JP!InitInvAppell, JAssumptions
<1>3. JP!InvAppell => J!AppealsCourtsAreAppellate
  BY DEF
        JP!AppealsCourtsAreAppellate, JP!CaseRecord, JP!CaseTypes, JP!FiledInCourt,
        JP!InvAppell, JP!JudgeTypes, JP!Seat, JP!Shape, JP!Status, JP!Tiers, JP!Verdicts,
        J!AppealsCourtsAreAppellate, J!CaseRecord, J!Seat, J!Status, J!Tiers, J!Verdicts
<1> QED
  BY <1>1, <1>2, <1>3, PTL DEF Spec

THEOREM JPublicRightsOnlyAlways ==
  ASSUME Mut # "M_SEPARATE_TRIALS",
         JMut # "M_NORTHERN_PIPELINE"
  PROVE  Spec => []J!PublicRightsOnly
<1>1. JP!InvPublic /\ [Next]_vars
        => (JP!InvPublic)'
  BY J_InvPublic
<1>2. Init => JP!InvPublic
  BY InitAll, JP!InitInvPublic, JAssumptions
<1>3. JP!InvPublic => J!PublicRightsOnly
  BY DEF
        JP!CaseRecord, JP!CaseTypes, JP!FiledInCourt, JP!InvPublic, JP!JudgeTypes,
        JP!PublicRightsOnly, JP!Seat, JP!Shape, JP!Status, JP!Tiers, JP!Verdicts, J!CaseRecord,
        J!PublicRightsOnly, J!Seat, J!Status, J!Tiers, J!Verdicts
<1> QED
  BY <1>1, <1>2, <1>3, PTL DEF Spec

THEOREM JJuryAndVenueAlways ==
  ASSUME Mut # "M_SEPARATE_TRIALS",
         JMut # "M_NOJURY",
         JMut # "M_VENUE"
  PROVE  Spec => []J!JuryAndVenue
<1>1. JP!InvJury /\ [Next]_vars
        => (JP!InvJury)'
  BY J_InvJury
<1>2. Init => JP!InvJury
  BY InitAll, JP!InitInvJury, JAssumptions
<1>3. JP!InvJury => J!JuryAndVenue
  BY DEF
        JP!CaseRecord, JP!CaseTypes, JP!Criminal, JP!FiledInCourt, JP!InvJury, JP!JudgeTypes,
        JP!JuryAndVenue, JP!Seat, JP!Shape, JP!Status, JP!Tiers, JP!Verdicts, J!CaseRecord,
        J!Criminal, J!JuryAndVenue, J!Seat, J!Status, J!Tiers, J!Verdicts
<1> QED
  BY <1>1, <1>2, <1>3, PTL DEF Spec

THEOREM JTreasonProofAlways ==
  ASSUME Mut # "M_SEPARATE_TRIALS",
         JMut # "M_TREASON"
  PROVE  Spec => []J!TreasonProof
<1>1. JP!InvTreason /\ [Next]_vars
        => (JP!InvTreason)'
  BY J_InvTreason
<1>2. Init => JP!InvTreason
  BY InitAll, JP!InitInvTreason, JAssumptions
<1>3. JP!InvTreason => J!TreasonProof
  BY DEF
        JP!CaseRecord, JP!CaseTypes, JP!FiledInCourt, JP!InvTreason, JP!JudgeTypes, JP!Seat,
        JP!Shape, JP!Status, JP!Tiers, JP!TreasonProof, JP!Verdicts, J!CaseRecord, J!Seat,
        J!Status, J!Tiers, J!TreasonProof, J!Verdicts
<1> QED
  BY <1>1, <1>2, <1>3, PTL DEF Spec

THEOREM JNoDoubleJeopardyAlways ==
  ASSUME Mut # "M_SEPARATE_TRIALS",
         JMut # "M_KEPNER"
  PROVE  Spec => []J!NoDoubleJeopardy
<1>1. JP!InvJeopardy /\ [Next]_vars
        => (JP!InvJeopardy)'
  BY J_InvJeopardy
<1>2. Init => JP!InvJeopardy
  BY InitAll, JP!InitInvJeopardy, JAssumptions
<1>3. JP!InvJeopardy => J!NoDoubleJeopardy
  BY DEF
        JP!CaseRecord, JP!CaseTypes, JP!FiledInCourt, JP!InvJeopardy, JP!JudgeTypes,
        JP!NoDoubleJeopardy, JP!Seat, JP!Shape, JP!Status, JP!Tiers, JP!Verdicts, J!CaseRecord,
        J!NoDoubleJeopardy, J!Seat, J!Status, J!Tiers, J!Verdicts
<1> QED
  BY <1>1, <1>2, <1>3, PTL DEF Spec

THEOREM JExceptionsHonouredAlways ==
  ASSUME Mut # "M_SEPARATE_TRIALS",
         JMut # "M_EXCEPTIONS"
  PROVE  Spec => []J!ExceptionsHonoured
<1>1. JP!InvExcept /\ [Next]_vars
        => (JP!InvExcept)'
  BY J_InvExcept
<1>2. Init => JP!InvExcept
  BY InitAll, JP!InitInvExcept, JAssumptions
<1>3. JP!InvExcept => J!ExceptionsHonoured
  BY DEF
        JP!CaseRecord, JP!CaseTypes, JP!ExceptionsHonoured, JP!FiledInCourt, JP!InvExcept,
        JP!JudgeTypes, JP!Seat, JP!Shape, JP!Status, JP!Tiers, JP!Verdicts, J!CaseRecord,
        J!ExceptionsHonoured, J!Seat, J!Status, J!Tiers, J!Verdicts
<1> QED
  BY <1>1, <1>2, <1>3, PTL DEF Spec

THEOREM JExceptionsBindPendingAlways ==
  ASSUME Mut # "M_SEPARATE_TRIALS",
         JMut # "M_MCCARDLE"
  PROVE  Spec => []J!ExceptionsBindPending
<1>1. JP!InvPending /\ [Next]_vars
        => (JP!InvPending)'
  BY J_InvPending
<1>2. Init => JP!InvPending
  BY InitAll, JP!InitInvPending, JAssumptions
<1>3. JP!InvPending => J!ExceptionsBindPending
  BY DEF
        JP!CaseRecord, JP!CaseTypes, JP!ExceptionsBindPending, JP!FiledInCourt, JP!InvPending,
        JP!JudgeTypes, JP!Seat, JP!Shape, JP!Status, JP!Tiers, JP!Verdicts, J!CaseRecord,
        J!ExceptionsBindPending, J!Seat, J!Status, J!Tiers, J!Verdicts
<1> QED
  BY <1>1, <1>2, <1>3, PTL DEF Spec

-----------------------------------------------------------------------------
(* The three modules as written, together: every property at once.         *)

LEMMA MutNone ==
  ASSUME Mut = "none"
  PROVE  /\ CMut = "none" /\ XMut = "none" /\ JMut = "none"
         /\ Mut # "M_SEPARATE_TRIALS"
BY DEF CMut, XMut, JMut, COnly, XOnly, JOnly

THEOREM CSafeAlways ==
  ASSUME Mut = "none"
  PROVE  Spec => []C!Safety
<1>1. Spec => []C!Bicameralism
  BY MutNone, CBicameralismAlways
<1>2. Spec => []C!Origination
  BY MutNone, COriginationAlways
<1>3. Spec => []C!Presentment
  BY MutNone, CPresentmentAlways
<1>4. Spec => []C!TenDayRule
  BY MutNone, CTenDayRuleAlways
<1>5. Spec => []C!Incompatibility
  BY MutNone, CIncompatibilityAlways
<1>6. Spec => []C!CongressNotImpeachable
  BY MutNone, CCongressNotImpeachableAlways
<1>7. Spec => []C!ConvictionTwoThirds
  BY MutNone, CConvictionTwoThirdsAlways
<1>8. Spec => []C!TwoTermLimit
  BY MutNone, CTwoTermLimitAlways
<1>9. Spec => []C!Disqualification
  BY MutNone, CDisqualificationAlways
<1>10. Spec => []C!PresidentNotVP
  BY MutNone, CPresidentNotVPAlways
<1>11. Spec => []C!ArticleV
  BY MutNone, CArticleVAlways
<1>12. Spec => []C!XXVBothHouses
  BY MutNone, CXXVBothHousesAlways
<1>13. Spec => []C!RecessAppointmentsInRecess
  BY MutNone, CRecessAppointmentsInRecessAlways
<1> QED
  BY <1>1, <1>2, <1>3, <1>4, <1>5, <1>6, <1>7, <1>8, <1>9, <1>10, <1>11, <1>12, <1>13, PTL DEF C!Safety

THEOREM XSafeAlways ==
  ASSUME Mut = "none"
  PROVE  Spec => []X!Safety
<1>1. Spec => []X!OneExecutive
  BY MutNone, XOneExecutiveAlways
<1>2. Spec => []X!Incompatibility
  BY MutNone, XIncompatibilityAlways
<1>3. Spec => []X!Disqualification
  BY MutNone, XDisqualificationAlways
<1>4. Spec => []X!ActingIsNotHead
  BY MutNone, XActingIsNotHeadAlways
<1>5. Spec => []X!ActingIsTemporary
  BY MutNone, XActingIsTemporaryAlways
<1>6. Spec => []X!NoCongressionalAppointment
  BY MutNone, XNoCongressionalAppointmentAlways
<1>7. Spec => []X!ExecutionIsExecutive
  BY MutNone, XExecutionIsExecutiveAlways
<1>8. Spec => []X!UnitaryExecutive
  BY MutNone, XUnitaryExecutiveAlways
<1>9. Spec => []X!PardonScope
  BY MutNone, XPardonScopeAlways
<1>10. Spec => []X!WarIsCongressional
  BY MutNone, XWarIsCongressionalAlways
<1>11. Spec => []X!CongressDoesNotRemoveExecutors
  BY MutNone, XCongressDoesNotRemoveExecutorsAlways
<1>12. Spec => []X!TreatiesByTwoThirds
  BY MutNone, XTreatiesByTwoThirdsAlways
<1> QED
  BY <1>1, <1>2, <1>3, <1>4, <1>5, <1>6, <1>7, <1>8, <1>9, <1>10, <1>11, <1>12, PTL DEF X!Safety

THEOREM JSafeAlways ==
  ASSUME Mut = "none"
  PROVE  Spec => []J!Safety
<1>1. Spec => []J!OneSupremeCourt
  BY MutNone, JOneSupremeCourtAlways
<1>2. Spec => []J!CourtsAreEstablished
  BY MutNone, JCourtsAreEstablishedAlways
<1>3. Spec => []J!BenchFitsSeats
  BY MutNone, JBenchFitsSeatsAlways
<1>4. Spec => []J!NoJudgeOnTwoCourts
  BY MutNone, JNoJudgeOnTwoCourtsAlways
<1>5. Spec => []J!JudgesAreNotInCongress
  BY MutNone, JJudgesAreNotInCongressAlways
<1>6. Spec => []J!DisqualifiedDoNotSit
  BY MutNone, JDisqualifiedDoNotSitAlways
<1>7. Spec => []J!ChiefJusticeSits
  BY MutNone, JChiefJusticeSitsAlways
<1>8. Spec => []J!OriginalJurisdiction
  BY MutNone, JOriginalJurisdictionAlways
<1>9. Spec => []J!EleventhAmendment
  BY MutNone, JEleventhAmendmentAlways
<1>10. Spec => []J!AppealsCourtsAreAppellate
  BY MutNone, JAppealsCourtsAreAppellateAlways
<1>11. Spec => []J!PublicRightsOnly
  BY MutNone, JPublicRightsOnlyAlways
<1>12. Spec => []J!JuryAndVenue
  BY MutNone, JJuryAndVenueAlways
<1>13. Spec => []J!TreasonProof
  BY MutNone, JTreasonProofAlways
<1>14. Spec => []J!NoDoubleJeopardy
  BY MutNone, JNoDoubleJeopardyAlways
<1>15. Spec => []J!ExceptionsHonoured
  BY MutNone, JExceptionsHonouredAlways
<1>16. Spec => []J!ExceptionsBindPending
  BY MutNone, JExceptionsBindPendingAlways
<1>17. Spec => []J!CompensationClause
  BY MutNone, JCompensationClauseAlways
<1>18. Spec => []J!GoodBehaviour
  BY MutNone, JGoodBehaviourAlways
<1> QED
  BY <1>1, <1>2, <1>3, <1>4, <1>5, <1>6, <1>7, <1>8, <1>9, <1>10, <1>11, <1>12, <1>13, <1>14, <1>15, <1>16, <1>17, <1>18, PTL DEF J!Safety
-----------------------------------------------------------------------------
(* OfficeRules.tla over every office of the three modules at once. This is *)
(* the cross-branch statement: no member of either House holds any office, *)
(* no one disqualified holds any office, in whichever module the office    *)
(* is. It follows from the three modules' own properties, proved above of  *)
(* this Spec; it is not proved through K!Spec (KRefines is checked only).  *)

THEOREM CTypeOKAlways ==
  ASSUME Mut # "M_SEPARATE_TRIALS"
  PROVE  Spec => []CP!TypeOK
<1>1. CP!TypeOK /\ [Next]_vars => CP!TypeOK'
  BY C_TypeOK
<1>2. Init => CP!TypeOK
  BY InitAll, CP!InitTypeOK, CAssumptions
<1> QED
  BY <1>1, <1>2, PTL DEF Spec

LEMMA KSafetyFromModules ==
  ASSUME CP!TypeOK,
         C!Incompatibility, C!Disqualification, C!CongressNotImpeachable,
         X!Incompatibility, X!Disqualification,
         J!JudgesAreNotInCongress, J!DisqualifiedDoNotSit, J!ChiefJusticeSits
  PROVE  K!Safety
<1>1. disqualified \subseteq Persons /\ Legislators \subseteq Persons
  BY CongressWF DEF CP!TypeOK, Legislators
<1>2. ASSUME NEW p \in K!Holders
      PROVE  \/ p \in C!Officeholders
             \/ \E a \in Agencies : X!Live(a) /\ p # NoOne
                   /\ p \in {agency[a].head, agency[a].inferior, agency[a].acting}
             \/ \E c \in CourtIds : p \in bench[c]
  <2>1. PICK x \in holdsBar : p = x[1]
    BY DEF K!Holders
  <2>2. CASE x \in UNION {{<<q, Judgeship(c)>> : q \in bench[c]} : c \in CourtIds}
    BY <2>1, <2>2
  <2>3. CASE x \in Present({<<president, Presidency>>, <<vicePresident, VicePresidency>>,
                            <<chiefJustice, ChiefOffice>>}
                \cup {<<officer[o], Office(o)>> : o \in Offices}
                \cup {<<agency[a].head, Head(a)>> : a \in LiveAgencies}
                \cup {<<agency[a].inferior, Inferior(a)>> : a \in LiveAgencies}
                \cup {<<agency[a].acting, ActingHead(a)>> : a \in LiveAgencies})
    <3>1. p # NoOne
      BY <2>1, <2>3 DEF Present
    <3>2. \/ p \in {president, vicePresident, chiefJustice}
          \/ \E o \in Offices : p = officer[o]
          \/ \E a \in LiveAgencies : p \in {agency[a].head, agency[a].inferior, agency[a].acting}
      BY <2>1, <2>3 DEF Present
    <3>3. CASE p = chiefJustice
      BY <3>1, <3>3, SupremeCourtWF DEF J!ChiefJusticeSits
    <3>4. CASE p \in {president, vicePresident} \/ \E o \in Offices : p = officer[o]
      BY <3>1, <3>4 DEF C!Officeholders
    <3>5. CASE \E a \in LiveAgencies : p \in {agency[a].head, agency[a].inferior, agency[a].acting}
      BY <3>1, <3>5 DEF LiveAgencies
    <3> QED
      BY <3>2, <3>3, <3>4, <3>5
  <2> QED
    BY <2>1, <2>2, <2>3 DEF holdsBar
<1>3. ASSUME NEW p \in K!Holders, p \in Persons
      PROVE  p \notin Legislators /\ p \notin disqualified
  <2>1. CASE p \in C!Officeholders
    BY <2>1 DEF C!Incompatibility, C!Disqualification, C!Congress, Legislators
  <2>2. CASE \E a \in Agencies : X!Live(a) /\ p # NoOne
                 /\ p \in {agency[a].head, agency[a].inferior, agency[a].acting}
    <3>1. p \in X!Officers
      BY <1>3, <2>2 DEF X!Officers, X!InOffice
    <3> QED
      BY <3>1 DEF X!Incompatibility, X!Disqualification, X!Congress, Legislators
  <2>3. CASE \E c \in CourtIds : p \in bench[c]
    BY <2>3 DEF J!JudgesAreNotInCongress, J!DisqualifiedDoNotSit, J!Congress, Legislators
  <2> QED
    BY <1>2, <2>1, <2>2, <2>3
<1>4. K!Incompatibility /\ K!Disqualification
  BY <1>1, <1>3 DEF K!Incompatibility, K!Disqualification
<1>5. K!OnlyOfficersTried
  BY DEF K!OnlyOfficersTried, C!CongressNotImpeachable, C!Congress, Legislators
<1> QED
  BY <1>4, <1>5 DEF K!Safety, K!ConvictionRemoves

THEOREM KSafeAlways ==
  ASSUME Mut = "none"
  PROVE  Spec => []K!Safety
<1>1. Spec => []CP!TypeOK
  BY MutNone, CTypeOKAlways
<1>2. Spec => []C!Safety
  BY CSafeAlways
<1>3. Spec => []X!Safety
  BY XSafeAlways
<1>4. Spec => []J!Safety
  BY JSafeAlways
<1>5. CP!TypeOK /\ C!Safety /\ X!Safety /\ J!Safety => K!Safety
  BY KSafetyFromModules DEF C!Safety, X!Safety, J!Safety
<1> QED
  BY <1>1, <1>2, <1>3, <1>4, <1>5, PTL
=============================================================================
