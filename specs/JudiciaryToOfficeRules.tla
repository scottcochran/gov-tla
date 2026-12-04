----------------------- MODULE JudiciaryToOfficeRules -----------------------
(***************************************************************************)
(* Judiciary.tla read as OfficeRules.tla: a refinement mapping. Checked by *)
(* TLC here and proved in JudiciaryToOfficeRules_proof.tla. Neither module *)
(* is edited.                                                              *)
(*                                                                         *)
(* THE MAPPING. The kernel's offices are a judgeship on each court (held   *)
(* by everyone on its bench) and the office of Chief Justice. A pending    *)
(* nomination is a court's nominee, or chiefNominee. impeached and         *)
(* disqualified are the same sets.                                         *)
(*                                                                         *)
(*   Resign, TermExpires, AbolishCourt, RejectJudge, RejectChief   Move    *)
(*   NominateJudge, NominateChief                              Nominate    *)
(*   ConfirmJudge, ConfirmChief                                Consent     *)
(*   Impeach, Convict, Acquit                                  the same    *)
(*   every other step                                  none (a stutter)    *)
(*                                                                         *)
(* PROPERTIES                                                              *)
(*   Refines   K!Spec. HOLDS unmutated. M_INCOMPAT and M_DISQUAL, which    *)
(*             remove guards the kernel has, must break it, and so must    *)
(*             M_NOIMPEACH (a conviction with no impeachment). M_CHASE (a  *)
(*             vote) must not, nor M_CONFIRM_RECHECK and M_CHIEF_RECHECK:  *)
(*             a conviction here withdraws the convicted's nominations, so *)
(*             no nominee is disqualified while pending, and those         *)
(*             re-checks guard a nominee seated elsewhere meanwhile, which *)
(*             the kernel allows.                                          *)
(*   KSafety   the kernel's four properties, read here.                    *)
(* WITNESS  NeverMoves. VIOLATED.                                          *)
(***************************************************************************)
EXTENDS Judiciary

Judgeship(c) == <<"judge", c>>
ChiefOffice  == <<"chief", SupremeCourt>>

KOffices == {Judgeship(c) : c \in CourtIds} \cup {ChiefOffice}

Present(S) == {x \in S : x[1] # NoOne}

\* (The parentheses matter: UNION binds more loosely than \cup.)
holdsBar ==
  (UNION {{<<p, Judgeship(c)>> : p \in bench[c]} : c \in CourtIds})
  \cup Present({<<chiefJustice, ChiefOffice>>})

pendingBar ==
  Present({<<nominee[c], Judgeship(c)>> : c \in CourtIds}
          \cup {<<chiefNominee, ChiefOffice>>})

K == INSTANCE OfficeRules WITH
       Mut          <- "none",
       Persons      <- Persons,
       Legislators  <- Congress,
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
