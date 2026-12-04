---------------------- MODULE ConstitutionToOfficeRules ----------------------
(***************************************************************************)
(* DRAFT (composition plan, step 2a): Constitution.tla read as             *)
(* OfficeRules.tla. Checked by TLC; no proof yet. Neither module is        *)
(* edited.                                                                 *)
(*                                                                         *)
(* THE MAPPING. The kernel's offices are the Presidency, the Vice          *)
(* Presidency and each of Constitution's Offices; its members are          *)
(* Constitution's Congress. Who holds what is read from president,         *)
(* vicePresident and officer; a pending nomination from vpNominee and      *)
(* nominee. impeached and disqualified are the same sets. keptOffice is    *)
(* FALSE: a conviction here removes.                                       *)
(*                                                                         *)
(*   Elect, PresidentVacates, VicePresidentVacates, RecessAppoint,         *)
(*   OfficerResigns, Adjourn, RejectVP, Reject         Move                *)
(*   NominateVP, Nominate                              Nominate            *)
(*   ConfirmVP, Consent                                Consent             *)
(*   Impeach, Convict, Acquit                          the same            *)
(*   Convene, and every step on a bill or an amendment  none (a stutter)   *)
(*                                                                         *)
(* PROPERTIES                                                              *)
(*   Refines   K!Spec. HOLDS unmutated. Each mutation of Constitution.tla  *)
(*             that removes one of the kernel's guards must break it:      *)
(*             M_INCOMPAT, M_DQ, M_VP_RECHECK, M_CONSENT_RECHECK,          *)
(*             M_NO_REMOVAL, M_BLOUNT. A mutation of a rule the kernel     *)
(*             does not have must not: M_ONE_PERSON, M_XXII, and the three *)
(*             that remove a vote (M_CONVICT_VOTE, M_XXV_SENATE) or a      *)
(*             session (M_PRO_FORMA).                                      *)
(*   KSafety   the kernel's four properties, read here.                    *)
(* WITNESS  NeverMoves: some step changes the kernel's state. VIOLATED.    *)
(***************************************************************************)
EXTENDS Constitution

Presidency     == <<"elected", "President">>
VicePresidency == <<"elected", "VicePresident">>
Office(o)      == <<"appointed", o>>

KOffices == {Presidency, VicePresidency} \cup {Office(o) : o \in Offices}

Present(S) == {x \in S : x[1] # NoOne}

holdsBar ==
  Present({<<president, Presidency>>, <<vicePresident, VicePresidency>>}
          \cup {<<officer[o], Office(o)>> : o \in Offices})

pendingBar ==
  Present({<<vpNominee, VicePresidency>>}
          \cup {<<nominee[o], Office(o)>> : o \in Offices})

K == INSTANCE OfficeRules WITH
       Mut          <- "none",
       Persons      <- Persons,
       Legislators   <- Congress,
       Offices      <- KOffices,
       holds        <- holdsBar,
       pending      <- pendingBar,
       impeached    <- impeached,
       disqualified <- disqualified,
       keptOffice   <- FALSE

Refines    == K!Spec
KSafety    == K!Safety
NeverMoves == [][UNCHANGED K!vars]_vars

=============================================================================
