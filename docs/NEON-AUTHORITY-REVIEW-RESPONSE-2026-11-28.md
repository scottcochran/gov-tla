# A response to "Where the Graph Takes Contested Positions"

> What is your opinion on the "Contested Positions" section of
> NEON-AUTHORITY-REVIEW.md
>
> Write your position in a derived doc. Make the changes as you describe.

(The maintainer's two requests of 2026.11.28.)

**2026.11.28** · a response to section 2 of
[`NEON-AUTHORITY-REVIEW-2026-11-28.md`](NEON-AUTHORITY-REVIEW-2026-11-28.md),
and a record of the three poster changes that follow from it · prepared by
Claude (Claude Code, model `claude-fable-5-2`) at the maintainer's request ·
read against commit `8affa54` on `neon-authority-review`:
`visuals/authority_poster.py`, `specs/Government.tla` and the two posters in
`visuals/`

- **What was checked.** The claims about the model and the poster were read
  from the spec and the script at that commit; line numbers are the spec's
  at that commit. The poster was regenerated and looked at. No TLC row and
  no proof was re-run, and the spec was not changed.
- **What was not.** The statements about cases and scholarship are from
  memory and were not looked up. The holding of *Trump v. Slaughter* is as
  [`ASSESSMENT.md`](ASSESSMENT.md) records it (limit 4).
- **Whose view.** This is one model's reading of another model's review. It
  is not a human or a legal review.

---

## 1. Position

Section 2 of the review points at the three right places and misdiagnoses
each. It has two general faults.

- **It reviews the rendered poster without the spec.** Most of what it asks
  the poster to concede, `Government.tla` already says: removal doctrine is
  filed as doctrine, review is marked as not text, and the reach of both is
  stated as an assumption.
- **It treats description as endorsement.** "The court strikes it" is true
  for a functionalist too; they think the Court was wrong, not that it did
  something else. A model of what courts do in 2026 takes no side by saying
  what they do.

Each bullet still leaves something worth acting on. Section 4 lists the
three changes made.

## 2. The three bullets

### 2.1 "Strong unitary executive formalism"

What the review says: the statute panel shows that "agencies must answer to
the President at will", which is one school's view.

What does not hold:

- **The rule is narrower than that.** The model strikes for-cause protection
  only for a head that holds executive power (`Government.tla:510`,
  `ExecPower(e.to)`). A body without it keeps its protection.
- **The spec calls it doctrine, not text.** The header reads "Doctrine: a
  court that hears a challenge to a forbidden statutory edge severs it. Each
  is a record of what a court upheld" (`:70-71`), and `M_HUMPHREY` restores
  *Humphrey's Executor* (`:134`). "A contested judicial doctrine rather than
  a textual command" is what the model already encodes.
- **The five cases are not one position.** *Buckley*, *Chadha* and *Bowsher*
  stop Congress from keeping a hand in execution. Only *Seila Law* and
  *Slaughter* decide the removal question the schools divide on. The review
  also leaves out the panel's fifth row, *United States v. Will*, which fits
  neither label.

What holds: one phrase. The panel said Congress "can enact an edge **the
text forbids**". The text says nothing on removal, so that wording asserted
the formalist reading as text, against the poster's own footer. Changed
(section 4).

### 2.2 "Judicial supremacy over departmentalism"

What the review says: the model treats *Marbury*-style review as "the sole
pruning mechanism".

What does not hold:

- **Review is not supremacy.** Departmentalists accept *Marbury*; what they
  reject is *Cooper v. Aaron*, that the Court's reading binds the other
  branches beyond the case. The review's evidence is about the first.
- **It is not the sole mechanism.** Congress repeals and abolishes
  (`StatutesChangeOnlyByLawOrCourt`, `:1149`).
- **Striking is conditional in the model.** `UnconstitutionalEdgesAreStruck`
  holds only under two fairness assumptions, that someone sues and that a
  court decides, and `SpecNoSuit` and `SpecNoRuling` show it fails without
  either (`:97-105`). `M_UPHOLD` removes review altogether.
- **The poster already discloses it.** The footer says review is "Marbury's
  reading of Articles III and VI, not text"; the spec says it is "treated
  here as fixed" (`:281-282`).

What holds, and what the review missed:

- **The Executive cannot act first.** Every act in the model fires an edge
  that is in the graph (`ActsFollowEdges`, `:1120`). A President therefore
  cannot remove a for-cause head until a court has struck the protection.
  That is the reverse of how *Slaughter* arose: the President removed the
  commissioner against the statute, and the commissioner sued. The model's
  order, enact, sue, strike, fits *Seila Law* and not *Slaughter*.
- **A ruling binds everyone.** `Sever` removes the edge from the graph
  (`:530-541`), not from one case. That is the supremacy-flavoured choice
  in the model, and it is the one a departmentalist would contest.

Neither is changed here. Both are properties of the spec, not wording on
the poster.

### 2.3 "Treating only the 17th and 25th Amendments as structural"

The strongest bullet, wrongly filed. It is a question of scope, not of
school: nobody holds that XIV left federal–state relations alone.

- **XII changes no edge at this grain.** The founding graph already has both
  contingent-election edges (`:263`, `:293-295`); in 1789 the Senate chose
  the Vice President when the runners-up tied. XII changed the ballot, not
  who selects whom.
- **XVI adds no edge.** It widens a power Congress holds over persons. No
  edge between two nodes of this graph moves.
- **XIV is real, and outside the graph from 1789 on.** The model has no
  control edge onto the States at all. The only edge into the States is
  Article V's `Propose` (`:252`). The Supremacy Clause and review of State
  courts are missing in 1789 just as section 5 and incorporation are
  missing after 1868. The omission is the vertical layer, not one
  amendment.
- **The citation of Ackerman cuts the other way.** His claim is that the
  structure changed outside Article V. That is a challenge to the panel's
  premise, "text edges change only by Article V", more than to its list.

What holds: the footer's sentence, "The model treats no other amendment as
changing the graph", read as a judgment about the Constitution. Changed to
a statement of scope (section 4).

## 3. What the section did not notice

**Amendments are dated and doctrine is not.** The 1789 poster lists *Seila
Law (2020)* and *Slaughter (2026)* among what a court strikes. The model
has no year at which a doctrine begins; `M_HUMPHREY` is a mutation, not an
era. From 1935 to 2026 the graph of the day had the edge the model strikes.
This is the better form of the review's first bullet, and the poster now
says it (section 4).

## 4. What changed in the poster

Three changes to `visuals/authority_poster.py`, all wording. No edge, count
or figure moved.

| Where | Before | After |
|---|---|---|
| Statute panel, lede | "Congress can enact an edge the text forbids." | "Congress can enact an edge the courts forbid." |
| Footer, amended years | "The model treats no other amendment as changing the graph." | "No other amendment moves an edge in the model." |
| Footer, every year | "Judicial review is Marbury's reading of Articles III and VI, not text. Vote thresholds and persons are abstracted away." | "Judicial review is Marbury's reading of Articles III and VI, not text; its doctrine is that of 2026 in every year's graph. Vote thresholds, persons and federal checks on the States, XIV's among them, are left out." |

"XIV's among them" appears from 1868 on. The 1789 poster says "federal
checks on the States are left out" without it.

Two of the new statements are tied to the build:

- **Federal checks on the States.** The script stops if the model gains a
  control edge onto the States, and names the sentence to re-read.
- **The year of the doctrine.** `DOCTRINE_YEAR` is the latest year cited in
  `FORBIDDEN`, so a later case moves the sentence with it.

"No other amendment" was already guarded: the script stops if the model's
amendments differ from `RATIFIED`.

Regenerated: the `.html`, `.svg`, `.pdf` and `.png` of 1789 and 2026. Before
the change, the script reproduced the committed `.html` and `.svg` byte for
byte. Each page fills the sheet exactly as before (3456 px); a first, longer
wording ran 29 px past it and was cut. The root README's section on the
script names the two new checks.

One difference in how the files were made: the `.pdf` and `.png` were
rendered with the installed Chrome (158) through `playwright-core`, because
Playwright was not installed. The committed ones came from Chromium 153.
Against the old page rendered in the same browser, the new `.png` differs
only in the lede and the footer; against the committed `.png` it differs
slightly everywhere, which is the browser.

## 5. What was left alone

- **The spec.** The two findings of 2.2 would be changes to
  `Government.tla`: an Executive that acts against a statute before a court
  rules, and a ruling that binds only its case. Each is a modelling
  decision with rows and proofs behind it, and neither was asked for.
- **The vertical layer.** Adding federal checks on the States would add
  edges to the founding graph, and then XI and XIV would move them.
- **A year for each doctrine.** The poster discloses that doctrine is
  undated; it does not date it.
- **The review itself.** It stands as written. Its sections 1 and 3 are not
  addressed here.
