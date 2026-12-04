----------------------- MODULE JudiciaryToOfficeRules -----------------------
(***************************************************************************)
(* DRAFT (composition plan, step 2a): Judiciary.tla read as                *)
(* OfficeRules.tla. Checked by TLC; no proof yet. Neither module is        *)
(* edited.                                                                 *)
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
(*   Refines   K!Spec. HOLDS unmutated; see the rows for each mutation.    *)
(*   KSafety   the kernel's four properties, read here.                    *)
(* WITNESS  NeverMoves. VIOLATED.                                          *)
(***************************************************************************)
EXTENDS Judiciary

Judgeship(c) == <<"judge", c>>
ChiefOffice  == <<"chief", SupremeCourt>>

KOffices == {Judgeship(c) : c \in CourtIds} \cup {ChiefOffice}

Present(S) == {x \in S : x[1] # NoOne}

holdsBar ==
  UNION {{<<p, Judgeship(c)>> : p \in bench[c]} : c \in CourtIds}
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
