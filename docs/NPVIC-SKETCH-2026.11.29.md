# NPVIC.tla: header sketch, 2026-11-29

A sketch for review. Nothing here is checked or proved; no module exists yet.
The block below is the header the module would carry. Section references are
to the compact as Delaware enacted it (15 Del. C. ch. 43A, ss. 4301A-4305A,
82 Del. Laws c. 7), read on 2026-11-29; "III(e)" is Article III, subsection
(e) there.

```
------------------------------- MODULE NPVIC -------------------------------
(****************************************************************************)
(* The Agreement Among the States to Elect the President by National        *)
(* Popular Vote, and the electors' vote and the count that follow it.       *)
(*                                                                          *)
(* This is not constitutional text. Art. II s.1 cl.2 has each State appoint *)
(* its electors "in such Manner as the Legislature thereof may direct";     *)
(* the compact is a manner some legislatures have directed, to apply once   *)
(* the States that have enacted it hold a majority of the electoral votes.  *)
(* It has never governed an election. As of 29 November 2026 it is enacted  *)
(* in eighteen States and the District of Columbia, 222 of 538 electoral    *)
(* votes, 48 short; the last to enact was Virginia (HB 965, 13 April 2026). *)
(* The module stands alone and does not extend Elections.tla, which is      *)
(* cited by digest and frozen; a later refinement would show that every     *)
(* Appoint here is an Appoint there.                                        *)
(*                                                                          *)
(* ONE ELECTION, THEN THE NEXT. States enact and withdraw; on 20 July the   *)
(* year is fixed as governed or not; each State holding a statewide popular *)
(* election counts and states its count; each member's chief election       *)
(* official adds the counts and designates a national winner; every State   *)
(* appoints; the electors vote; Congress counts and announces; a President  *)
(* qualifies, and deferred withdrawals take effect.                         *)
(*                                                                          *)
(* PROPERTIES (safety; each an invariant, local as noted)                   *)
(*   GovernsOnlyAtMajority  III(i), IV(a): Article III governs a year only  *)
(*                       if, on 20 July, the compact is in effect in States *)
(*                       holding a majority of the electoral votes. Flag    *)
(*                       set by July20.                                     *)
(*   WithdrawalDeferred  IV(b): no withdrawal made after 20 July takes      *)
(*                       effect before a President or Vice President has    *)
(*                       qualified for the next term. Flag set by Withdraw. *)
(*   DormantChangesNothing  III(i): in a year the compact does not govern,  *)
(*                       a member appoints the slate its own voters chose.  *)
(*                       Record written once by Appoint.                    *)
(*   TotalIsOfEveryPopularElection  III(a): an official's total adds the    *)
(*                       count of every State "in which votes have been     *)
(*                       cast in a statewide popular election", member or   *)
(*                       not, and of no other. Record written by Determine. *)
(*   ConclusiveStatements  III(e): an official takes as a State's count     *)
(*                       the statement that State made by the federal day,  *)
(*                       where it made one. Flag set by Determine.          *)
(*   MembersAppointNationalWinner  III(c): in a governed year a member      *)
(*                       appoints the slate its official designated the     *)
(*                       national winner. Record written once by Appoint.   *)
(*   TieGoesToStateWinner  III(f): on a tie for the largest national total, *)
(*                       a member appoints the slate its own voters chose.  *)
(*                       Record written once by Appoint.                    *)
(*   OneNationalWinner   every member's official designates the same        *)
(*                       winner. A consequence, not a rule, and no one      *)
(*                       guard decides it: it holds because each official   *)
(*                       adds the same conclusive statements. State         *)
(*                       predicate; holds only where every State holding a  *)
(*                       popular election stated its count by the day.      *)
(*   NationalWinnerElected  the compact's purpose: in a governed year with  *)
(*                       no national tie, in which Congress rejects no      *)
(*                       member's votes, no one but the national winner's   *)
(*                       candidate is announced President. A consequence:   *)
(*                       the members hold a majority of the electoral       *)
(*                       votes the States are entitled to, hence of the     *)
(*                       electors appointed (Amend. XII). Flag set by       *)
(*                       Announce.                                          *)
(*   Safety              the conjunction of the nine.                       *)
(*                                                                          *)
(* MUTATIONS (Mut; one check each; "breaks" is what TLC must show). The     *)
(* compact has never been in force, so none is earlier law but the first.   *)
(*   M_WINNER_TAKE_ALL   a member appoints its own voters' slate in a       *)
(*                       governed year: the law of every member today.      *)
(*                       Breaks MembersAppointNationalWinner and            *)
(*                       NationalWinnerElected.                             *)
(*   M_NO_JULY20         governed or not is decided when the member         *)
(*                       appoints, not on 20 July. Breaks                   *)
(*                       GovernsOnlyAtMajority.                             *)
(*   M_STATES_NOT_VOTES  a majority of the States, not of the electoral     *)
(*                       votes. Breaks GovernsOnlyAtMajority and            *)
(*                       NationalWinnerElected.                             *)
(*   M_NO_BLACKOUT       a withdrawal takes effect when made. Breaks        *)
(*                       WithdrawalDeferred and NationalWinnerElected (a    *)
(*                       member leaves after election day and the members   *)
(*                       left hold no majority).                            *)
(*   M_ALWAYS_ON         a member applies Article III below the majority.   *)
(*                       Breaks DormantChangesNothing.                      *)
(*   M_MEMBERS_ONLY      the total adds the members' counts alone. Breaks   *)
(*                       TotalIsOfEveryPopularElection.                     *)
(*   M_LATE_STATEMENT    an official may take a count stated or revised     *)
(*                       after the day (a recount; a certificate revised    *)
(*                       under 3 U.S.C. 5(c)(1)(B)). Breaks                 *)
(*                       ConclusiveStatements and OneNationalWinner.        *)
(*   M_NO_TIE_RULE       on a national tie a member appoints any tied       *)
(*                       slate. Breaks TieGoesToStateWinner.                *)
(*   M_FAITHLESS         an elector votes against the slate's pledge: Baca  *)
(*                       v. Colorado Department of State (10th Cir. 2019),  *)
(*                       reversed with Chiafalo v. Washington (2020).       *)
(*                       Breaks NationalWinnerElected.                      *)
(* Every other (mutation, property) pair must HOLD.                         *)
(*                                                                          *)
(* REACHABILITY WITNESSES (Never..., each must be VIOLATED under "none"):   *)
(* a governed year; an ungoverned year; a member appointing a slate its own *)
(* voters rejected; the national winner short of a majority of the electors *)
(* in an ungoverned year (2000, 2016); a State that holds no popular        *)
(* election, left out of the total (Colorado, 1876); a State holding one    *)
(* that states no count by the day, and two officials then designating      *)
(* different winners; a count revised after the day and not taken; a        *)
(* withdrawal deferred, then taking effect; a national tie; Congress        *)
(* rejecting a member's votes and the national winner not announced; the    *)
(* next election opening governed after a State enacts.                     *)
(*                                                                          *)
(* ABSTRACTED: the voters (a State's count is any count); a State's         *)
(* electors (they vote as one block of the State's weight; Elections.tla    *)
(* has them one by one); slates of electors short or over (III(g)); the     *)
(* 24-hour notice (III(d)) and the notices between governors (IV(c));       *)
(* release to the public (III(h)); reapportionment (EV is constant);        *)
(* enactment in "substantially the same form" (IV(a)); termination and      *)
(* severability (IV(d)-(e)); everything after the announcement that         *)
(* Elections.tla models (the House and Senate choosing, noon, succession):  *)
(* with no majority the module records only that the choice devolved.       *)
(* Readings fixed, each stated where it is used:                            *)
(*  1. III(e)'s "day established by federal law for making a state's final  *)
(*     determination conclusive" was the safe harbor of 3 U.S.C. 5 as it    *)
(*     stood until 2022. The section no longer has such a day; it is read   *)
(*     as the day of 3 U.S.C. 5(a)(1), six days before the electors meet.   *)
(*  2. Where a State holding a popular election states no count by the day, *)
(*     each official determines that State's count for itself (III(a)), and *)
(*     officials may differ.                                                *)
(*  3. Art. I s.10 cl.3 (consent of Congress to a compact) is not modelled; *)
(*     the module is the compact operating as its text says, and is no      *)
(*     claim that it may. U.S. Steel v. Multistate Tax Commission (1978).   *)
(*  4. Whether a legislature may bind itself not to withdraw (IV(b))        *)
(*     against Art. II s.1 cl.2 is likewise not modelled.                   *)
(*  5. A tie within a State, for its own voters' slate, is broken by State  *)
(*     law: any tied slate.                                                 *)
(****************************************************************************)
```

## Constants and first rows

| Constant | First rows |
|---|---|
| `States`, `EV` | three States weighing 3, 2, 2 (majority 4) |
| `Slates` | two; three for the tie and plurality rows |
| `MaxCount` | each State's count per slate in `0..2` (run-script bound) |
| `Popular` | the States holding a statewide popular election |

Three States at 3, 2, 2 reach every witness but the two-official divergence
with a silent State, which may need a fourth.

## Decided, 2026-11-29

1. Reading 1 stands: III(e)'s day is the day of 3 U.S.C. 5(a)(1), six days
   before the electors meet.
2. A State's electors vote as one block of the State's weight, so
   `M_FAITHLESS` flips a whole State.
3. `NationalWinnerElected` carries its conditions (no national tie, no
   member's votes rejected) inside the property. Rejection by both Houses is
   text in Elections.tla, so it is not a mutation here.
4. Virginia's bill number, HB 965, is confirmed and cited in the header. The
   membership count is from nationalpopularvote.com and Wikipedia as read on
   2026-11-29.
