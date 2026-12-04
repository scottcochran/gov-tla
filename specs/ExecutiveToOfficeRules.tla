----------------------- MODULE ExecutiveToOfficeRules -----------------------
(***************************************************************************)
(* Executive.tla read as OfficeRules.tla: a refinement mapping. Checked by *)
(* TLC here and proved in ExecutiveToOfficeRules_proof.tla. Neither module *)
(* is edited.                                                              *)
(*                                                                         *)
(* THE MAPPING. The kernel's offices are the Presidency, the Vice          *)
(* Presidency, and for each agency its head, its inferior officer and the  *)
(* acting headship (held by the first assistant under the FVRA, beside the *)
(* office of first assistant). A pending nomination is an agency's         *)
(* headNominee. impeached and disqualified are the same sets. The Vice     *)
(* President acting as President under Amend. XXV ss.3-4 holds no further  *)
(* office: inability is not mapped.                                        *)
(*                                                                         *)
(*   Elect, PresidentVacates, AbolishAgency, AppointInferior, ActAsHead,   *)
(*   ActingExpires, the three removals, Resign, RejectHead     Move        *)
(*   NominateHead                                              Nominate    *)
(*   ConfirmHead                                    Consent, and also Move *)
(*   Impeach, Convict, Acquit                                  the same    *)
(*   every other step                                  none (a stutter)    *)
(*                                                                         *)
(* PROPERTIES                                                              *)
(*   Refines   K!Spec. HOLDS unmutated. M_PLACEMEN and M_DISQUAL, which    *)
(*             remove guards the kernel has, must break it. So does        *)
(*             M_SAMEPERSON: one person elected to both offices and then   *)
(*             convicted succeeds to the Presidency as Vice President in   *)
(*             the step that removes them, and the kernel's Convict lets   *)
(*             anyone but the convicted take an office. M_NOVP and         *)
(*             M_ACTWHILEFILLED must not break it.                         *)
(*   KSafety   the kernel's four properties, read here.                    *)
(* WITNESS  NeverMoves. VIOLATED.                                          *)
(***************************************************************************)
EXTENDS Executive

Presidency     == <<"elected", "President">>
VicePresidency == <<"elected", "VicePresident">>
Head(a)        == <<"head", a>>
Inferior(a)    == <<"inferior", a>>
ActingHead(a)  == <<"acting", a>>

KOffices == {Presidency, VicePresidency}
            \cup {Head(a) : a \in Agencies} \cup {Inferior(a) : a \in Agencies}
            \cup {ActingHead(a) : a \in Agencies}

Present(S) == {x \in S : x[1] # NoOne}

\* An office of an agency is held only while the agency exists, as
\* Executive.tla's InOffice has it.
LiveAgencies == {a \in Agencies : Live(a)}

holdsBar ==
  Present({<<president, Presidency>>, <<vicePresident, VicePresidency>>}
          \cup {<<agency[a].head, Head(a)>> : a \in LiveAgencies}
          \cup {<<agency[a].inferior, Inferior(a)>> : a \in LiveAgencies}
          \cup {<<agency[a].acting, ActingHead(a)>> : a \in LiveAgencies})

pendingBar == Present({<<agency[a].headNominee, Head(a)>> : a \in Agencies})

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
