-------------------------- MODULE NPVICToElections --------------------------
(****************************************************************************)
(* A SPIKE, checked by TLC only: is NPVIC.tla's appointment of electors     *)
(* Elections.tla's? NPVIC's header says "a later refinement would show that *)
(* every Appoint here is an Appoint there". This module does not show a     *)
(* refinement. It maps only what Appoint reads and writes, asks whether     *)
(* one step is one step, and records where it is not. Neither module is     *)
(* edited. docs/NPVIC-ELECTIONS-SPIKE-FINDINGS-2026.12.04.md has the        *)
(* reading.                                                                 *)
(*                                                                          *)
(* THE MAPPING, of the appointment only. Elections' electors are the Seats; *)
(* its candidates are the Slates (a slate is read as the person at its      *)
(* head); an elector's pledge is the slate the elector's State appointed,   *)
(* or none. Every other variable of Elections keeps its Init value: the     *)
(* electors' vote, the count and the term are not mapped, though NPVIC has  *)
(* its own. Reading A differs from B and F in the stage Elections is read   *)
(* to be in; F differs from B in Elections' mutation and its late flag:     *)
(*                                                                          *)
(*   A   the stage at which NPVIC appoints ("determine") is Elections'      *)
(*       "Appointing". The appointment is on election day, in Elections'    *)
(*       sense, by fiat.                                                    *)
(*   B   the calendar: Elections' election day ends when NPVIC's does, so   *)
(*       NPVIC appoints in Elections' "Voting" stage.                       *)
(*   F   the calendar, with Elections under its mutation M_FAILED_CHOICE    *)
(*       (3 U.S.C. 2 before 2022: a State that failed to choose on election *)
(*       day appoints later), and Elections' lateAppointment flag set once  *)
(*       any State has appointed.                                           *)
(*                                                                          *)
(* PROPERTIES, action properties over Appoint(s) and one state predicate    *)
(*   OneStepA      under A, Appoint(s) is E!Appoint(e, c) for one elector.  *)
(*                 HOLDS only where every State has one seat.               *)
(*   BlockA, BlockB, BlockF   Appoint(s) does what one E!Appoint for each   *)
(*                 of the State's seats would do, taken together: the       *)
(*                 appointment is open, each seat is unfilled and may be    *)
(*                 filled, and each is pledged to the one slate. Not a step *)
(*                 of Elections' unless the State has one seat. BlockA      *)
(*                 HOLDS; BlockB must be VIOLATED (by the calendar the      *)
(*                 appointment is closed); BlockF HOLDS.                    *)
(*   OnElectionDayF  Elections' AppointedOnElectionDay under F: VIOLATED.   *)
(*                 By the calendar a compact appointment is what Elections  *)
(*                 calls a late one.                                        *)
(* WITNESS  NeverPledged: some elector is pledged. VIOLATED.                *)
(*                                                                          *)
(* CONSTANT added: Speaker, Elections' statutory successor, who must be     *)
(* eligible and no candidate. No property here reads it.                    *)
(****************************************************************************)
EXTENDS NPVIC

CONSTANT Speaker

ASSUME SpeakerWF == Speaker \notin People \cup Slates \cup {NoSlate}

StateOf(e) == CHOOSE s \in States : e \in s

\* An elector's pledge: the slate the elector's State appointed.
pledgeBar == [e \in Seats |-> appt[StateOf(e)].slate]

\* Reading A, and the calendar.
StageA   == IF stage \in {"spring", "summer", "canvass", "determine"}
            THEN "Appointing" ELSE "Voting"
Calendar == IF stage \in {"spring", "summer"} THEN "Appointing" ELSE "Voting"

SomeAppointed == \E s \in States : appt[s] # NoAppt

E(mut, stg, late) ==
  INSTANCE Elections WITH
    Mut         <- mut,
    Persons     <- People \cup Slates \cup {Speaker},
    Electors    <- Seats,
    Candidates  <- Slates,
    Eligible    <- Slates \cup {Speaker},
    Disabled    <- {},
    Officers    <- {},
    Mortal      <- {},
    Inhabitants <- States,
    Binding     <- Seats,
    Contestable <- Seats,
    States      <- States,
    Senators    <- {},
    Successor   <- Speaker,
    NoOne       <- NoSlate,
    stage       <- stg,
    clock       <- "Founding",
    pledge      <- pledgeBar,
    ballot      <- [e \in Seats |-> [p |-> NoSlate, v |-> NoSlate]],
    objection   <- [e \in Seats |-> "None"],
    pElect      <- NoSlate,
    vElect      <- NoSlate,
    pList       <- {},
    vList       <- {},
    president   <- NoSlate,
    vicePresident <- NoSlate,
    acting      <- NoSlate,
    dead        <- {},
    relieved    <- {},
    elected     <- [p \in People \cup Slates \cup {Speaker} |-> 0],
    servedLong  <- {},
    lateAppointment <- late,
    lateVote    <- FALSE,
    lameDuck    <- FALSE,
    rejectedAlone <- FALSE,
    minorityElect <- FALSE,
    wronglyDevolved <- FALSE,
    offList     <- FALSE,
    houseShort  <- FALSE,
    senateShort <- FALSE,
    thirdTerm   <- FALSE,
    becameWithoutDeath <- FALSE

-----------------------------------------------------------------------------
\* One step for one step.
OneStepA ==
  [][\A s \in States : Appoint(s) =>
       \E e \in Seats, c \in Slates : E("none", StageA, FALSE)!Appoint(e, c)]_vars

\* What one E!Appoint for each seat of s would do, taken together.
Block(s, open, mayBe(_)) ==
  \E c \in Slates :
    /\ open
    /\ \A e \in s \cap Seats : pledgeBar[e] = NoSlate /\ mayBe(e)
    /\ pledgeBar' = [e \in Seats |-> IF e \in s THEN c ELSE pledgeBar[e]]

BlockA ==
  [][\A s \in States : Appoint(s) =>
       Block(s, E("none", StageA, FALSE)!AppointmentOpen,
             LAMBDA e : E("none", StageA, FALSE)!MayBeElector(e))]_vars

BlockB ==
  [][\A s \in States : Appoint(s) =>
       Block(s, E("none", Calendar, FALSE)!AppointmentOpen,
             LAMBDA e : E("none", Calendar, FALSE)!MayBeElector(e))]_vars

BlockF ==
  [][\A s \in States : Appoint(s) =>
       Block(s, E("M_FAILED_CHOICE", Calendar, SomeAppointed)!AppointmentOpen,
             LAMBDA e : E("M_FAILED_CHOICE", Calendar, SomeAppointed)!MayBeElector(e))]_vars

OnElectionDayF == E("M_FAILED_CHOICE", Calendar, SomeAppointed)!AppointedOnElectionDay

NeverPledged == \A e \in Seats : pledgeBar[e] = NoSlate

=============================================================================
