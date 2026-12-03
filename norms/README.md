# Norms inventory

A combined inventory of United States governmental norms, drawn from 33 sources and retrieved on 2026-12-03.
There is no official list of norms. This is the closest substitute: what the scholarly catalogs say the norms are,
beside the places where each branch or Congress has written part of one down.

| File | What it holds |
|---|---|
| [sources.json](sources.json) | The 33 sources: citation, the address of each file, its pin, and the schema the source itself uses. |
| [inventory.json](inventory.json) | 330 items, each one norm as one source states it, and the 84 canonical norms they are grouped under. |
| [../scripts/norms_check.py](../scripts/norms_check.py) | Checks both files, and with `--fetch` downloads every pinned file again. |

## Where each item comes from

Every item names its source in `source` and its place in that source in `locator`. An item is never a blend of
two sources. Where two sources state the same norm there are two items, joined only by `canonical`.

Sources fall into four classes.

| Class | Meaning | Sources | Items |
|---|---|---:|---:|
| `catalog` | A secondary work that describes norms | 7 | 147 |
| `self-rule` | A rule, code, manual, opinion, order or decision an institution wrote for itself and can change itself | 16 | 143 |
| `regulation` | A rule with legal force that the executive can rewrite | 1 | 14 |
| `law` | A statute or amendment | 9 | 26 |

Four catalogs were read in full and supply 138 of the items.

| Source | Items | Read |
|---|---:|---|
| `brennan-2018` Brennan Center task force, *Proposals for Reform* | 29 | whole report |
| `brennan-2019` the same, *Volume II* | 33 | body in full, endnotes skimmed |
| `renan-2018` Renan, *Presidential Norms and Article II* | 48 | whole article |
| `chafetz-pozen-2018` Chafetz and Pozen, *How Constitutional Norms Break Down* | 28 | whole article |
| `bauer-goldsmith-2020` Bauer and Goldsmith, *After Trump* | 6 | not read: topics from the authors' own summary |
| `levitsky-ziblatt-2018` Levitsky and Ziblatt, *How Democracies Die* | 2 | not read: written from memory, no quote |
| `tushnet-2004` Tushnet, *Constitutional Hardball* | 1 | abstract only |

The primary texts are inventoried selectively: an item is added only where the text gives the written form of a
norm already in the inventory, or states a major standard of official conduct the inventory lacked. The twelve
below were read by table of contents and search, not end to end, and each had a cap on its item count.

| Source | Items | Cap |
|---|---:|---:|
| `gao-red-book-3e` GAO, *Principles of Federal Appropriations Law*, 3rd ed., chapters 5 to 15, and its annual update | 36 | 36 |
| `gao-red-book-4e` the same work, 4th ed., chapters 1 to 3 | 24 | 24 |
| `oge-advisories` nine Office of Government Ethics advisories, letters and a review | 21 | 21 |
| `cfr-5-2635` Standards of Ethical Conduct, 5 C.F.R. part 2635 | 14 | 14 |
| `house-ethics-manual-2022` House Ethics Manual | 14 | 14 |
| `senate-ethics-manual-2003` Senate Ethics Manual | 14 | 14 |
| `eo-ethics-pledges` Executive Orders 13490, 13770, 13989 and 14148 | 10 | 10 |
| `usc-18-ch11` 18 U.S.C. chapter 11, bribery and conflicts of interest | 8 | 8 |
| `stock-act-2012` STOCK Act | 5 | 5 |
| `usc-2-ch17b` Impoundment Control Act as codified | 5 | 5 |
| `gao-b-331564` GAO decision B-331564 | 4 | 4 |
| `usc-31-1341` Antideficiency Act, 31 U.S.C. 1341 | 2 | 2 |

Every one reached its cap, so what each contributes is a sample chosen by the reader, not its whole content.

The third edition's chapters 1 to 4 are superseded by the fourth edition, as volume I's cover says, and were not
inventoried. The nine OGE documents were chosen because a norm already in the inventory touches them: the 1983
letter on the President and the conflict laws, the 2017 waiver data call and the review that followed, and six
advisories and letters from 2021 to 2026. OGE has issued many hundreds of advisories; the rest were not read.

Thirteen earlier primary texts (codes of conduct, rules, memos, statutes) contribute 26 items, picked by hand.
The House Manual, the Senate rules and Riddick's are pinned whole or by chapter and contribute five of those.
Hinds', Cannon's and Deschler's precedents are named by govinfo package and contribute none.

## Pins

Each file of a source carries one of three pins.

| Pin | Meaning | Files |
|---|---|---:|
| `bytes` | A fixed document. Its sha256 is recorded and must match on every download. | 46 |
| `snapshot` | A page its publisher regenerates. The sha256 records what was fetched on the day and may differ later. | 4 |
| `identifier` | Not downloaded. Named by ISBN, citation, govinfo package or landing address. | 8 |

On 2026-12-03 a second download reproduced all 46 `bytes` files and two of the four `snapshot` files. The two
that differed are the Lawfare article and the Georgetown repository record; their quotes were still found.

Nine files are fetched from an Internet Archive capture, not from their publisher. For each, `url` is the capture's
raw bytes (the `id_` form of the address) and `publisher_url` keeps the original.

- **Renan's article.** harvardlawreview.org answers 403 to a GitHub runner. The capture is byte for byte the file
  downloaded from the publisher on 2026-12-03: same sha256.
- **The eight GAO files** (the fourth-edition chapters, the third-edition volumes and update, and decision
  B-331564). gao.gov answers 403 to every scripted
  request, so no publisher copy was obtained. These pins rest on the Archive alone.

The three third-edition volumes are PDFs encrypted with an empty user password. Any reader opens them, and the
encryption only restricts editing; reading them with pypdf needs pycryptodome, which CI installs at a pinned hash.

`wayback` holds the nearest existing capture of an address for 13 other files. It was looked up, not created, and
its content was not compared with the pinned bytes.

Things that could not be pinned by content:

- **The two books.** Named by ISBN, confirmed against Open Library.
- **Tushnet's article.** Both repositories refused a scripted download.
- **CRS reports** on blue slips and similar Senate practices. congress.gov refused a scripted download.

## Quotes

328 of the 330 items carry a verbatim quote, and each was found by string match in the text of the file it is
cited to. `quote_check` records how: `exact` after collapsing whitespace (324 items), or `dehyphenated` after also
rejoining a word split across a line (4 items). The two items with `none` are the Levitsky and Ziblatt entries.

A quote may end in a footnote number fused to its last word, or keep a line-break hyphen inside a word, because
that is how the PDF text reads. The manuals print some rules more than once, so the checker looks on the page an
item records before any other.

The match proves the words are in the source. It does not prove that `statement`, `status` or `origin` paraphrase
the source correctly. Those were written by a reader, and three items of the first 173 were spot-checked by hand.

## The merged schema

Every item has the same 21 fields in the same order. A field the source does not give is `null`, or `[]` for a list.

| Field | Meaning | Whose field |
|---|---|---|
| `id`, `source`, `locator` | Identity and place: file, PDF page, printed page, section | this inventory |
| `label`, `statement` | A short name and a one-sentence paraphrase | this inventory |
| `quote`, `quote_check` | Verbatim words and how they were matched | the source |
| `branch` | executive, legislative, judicial, cross-branch or elections | this inventory |
| `actors` | Who the norm binds, as the source says | all sources |
| `native_category` | The source's own heading, type or canon for the item | all sources |
| `function` | The structural purpose the norm serves | Renan |
| `enforcement` | How the norm is sustained, or the penalty and enforcing body | Renan, primary texts |
| `mode_of_change` | Destruction, decomposition or displacement by law | Chafetz and Pozen |
| `origin` | When and how it arose | catalogs, primary texts |
| `breaches` | Named violations: actor, year, what | catalogs, GAO, OGE, the ethics manuals |
| `status` | Its present state, in the source's words | catalogs, some primary texts |
| `written_basis` | Statutes, rules or memos that already express part of it | all but the minor catalogs |
| `proposal_id`, `proposal` | The reform proposed | Brennan |
| `editor_note` | Anything not from the source, always labelled as such | this inventory |
| `canonical` | The shared norm this item is grouped under | this inventory |

Each source's own schema, as the source uses it, is in `native_schema` in sources.json.

## Field overlap

Items with the field filled, by source.

| Field | Brennan 2018 | Brennan 2019 | Renan | Chafetz-Pozen | Other catalogs | Self-rule | Regulation | Law |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| items | 29 | 33 | 48 | 28 | 9 | 143 | 14 | 26 |
| `quote` | 29 | 33 | 48 | 28 | 7 | 143 | 14 | 26 |
| `actors` | 29 | 33 | 48 | 25 | 9 | 143 | 14 | 26 |
| `native_category` | 29 | 33 | 48 | 28 | 9 | 141 | 14 | 26 |
| `function` | 0 | 0 | 43 | 0 | 0 | 0 | 0 | 0 |
| `enforcement` | 0 | 0 | 31 | 0 | 0 | 61 | 12 | 8 |
| `mode_of_change` | 0 | 0 | 0 | 20 | 0 | 0 | 0 | 0 |
| `origin` | 20 | 16 | 30 | 4 | 0 | 105 | 7 | 25 |
| `breaches` | 19 | 27 | 25 | 18 | 0 | 23 | 0 | 0 |
| `status` | 24 | 29 | 31 | 24 | 0 | 41 | 0 | 8 |
| `written_basis` | 22 | 19 | 15 | 2 | 0 | 120 | 14 | 13 |
| `proposal_id` | 19 | 26 | 0 | 0 | 0 | 0 | 0 | 0 |
| `proposal` | 22 | 26 | 12 | 4 | 0 | 0 | 0 | 0 |
| `editor_note` | 0 | 0 | 0 | 0 | 9 | 1 | 0 | 4 |

Only `quote`, `actors` and `native_category` are shared by every class of source. Two OGE items have no heading
to record as a category.

## Field mismatch

Fields that share a name across sources but do not mean the same thing.

- **The unit of an item differs.** Brennan's unit is a norm attached to a numbered proposal. Renan's is a norm
  placed in one of five types. Chafetz and Pozen's is an example chosen to illustrate a mode of change. A code's is
  a canon, a law's or manual's is a section, and Bauer and Goldsmith's six are topics. Counts across sources are
  not comparable, and the capped sources' counts are the caps.
- **`native_category` has four vocabularies.** Report headings, Renan's types (insulation, self-dealing,
  discretion-structuring, authority-allocating, partisanship), canon numbers and section headings. Renan leaves 17
  of her 48 untyped.
- **`status` is free text with four meanings.** Brennan gives a narrative of erosion. Renan says whether a norm
  is robust, contested, superseded or merely asserted by a litigant. Chafetz and Pozen say in their note 32 that
  they posit their norms as illustrations and do not show each one existed or broke down. A primary text says
  whether a provision was amended or revoked.
- **`enforcement` means two things.** For Renan it is how an unwritten norm is sustained. For a primary text it
  is the penalty or the enforcing body the text names.
- **`origin` means two things.** In a catalog it is where the practice came from. In a primary text it is the
  enacting law or date of the written form, which is later than the norm.
- **`proposal` means two things.** Brennan proposes legislation or executive action. Renan's 12 entries are about
  how courts should treat the norm.
- **`breaches` comes from two kinds of source.** A catalog reports breaches as its own narrative. Twenty-three primary-text
  items carry them because the text is itself a finding: the GAO decision, the Red Book's cited decisions, OGE's
  2017 waiver review and its survey of prosecutions, and the disciplinary cases the ethics manuals recount. The
  survey reports civil settlements as resolving allegations, not as findings of a violation. A rule or statute never records its own violations.
- **`mode_of_change` and `status` overlap.** Chafetz and Pozen's mode is a typed version of what the other
  catalogs put in `status` as prose. The two were not merged, because only one source uses the typed terms.
- **Printed pages are offset differently.** PDF page minus 4 for Brennan 2018, minus 2 for Brennan 2019, plus
  2186 for Renan, plus 1429 for Chafetz and Pozen, minus 14 for the House manual, minus 12 for the Senate manual.
  `locator.pdf_page` is the one the checker verifies.
- **A manual is commentary on a rule.** Several ethics-manual items quote the committee's statement of a rule,
  not the rule's text, because the manual does not reproduce it there.
- **`branch` and `canonical` belong to no source.** Both are this inventory's reading.

## Canonical norms

The 84 canonical norms are an interpretation, not a finding of any source. 40 are stated by two or more sources
and 21 by three or more. 34 appear in a single catalog only.

Fifteen are stated by a catalog and also have a written form in a pinned rule, regulation or law:
`two-term-presidency`, `no-nepotism`, `financial-disclosure`, `public-ethics-conflicts`, `emoluments`,
`oge-authority`, `law-enforcement-independence`, `congressional-ethics`, `congressional-oversight`,
`nondiscrimination-in-employment`, `checks-and-balances`, `filibuster-restraint`,
`appointments-advice-and-consent`, `judicial-independence` and `judicial-propriety`.

Twenty-five have a written form and no catalog entry. Sixteen of those were added with the ethics and
appropriations texts, because no catalog here states them: `gift-restrictions`, `revolving-door-limits`,
`no-misuse-of-office`, `official-impartiality`, `no-bribery`, `outside-income-limits`,
`no-official-resources-for-campaigns`, `no-official-action-for-political-support`,
`no-spending-without-appropriation`, `appropriations-purpose-time-amount`, `gao-authority`,
`no-publicity-propaganda-lobbying`, `no-advance-payments`, `no-public-property-or-entities-without-law`,
`accountable-officer-liability` and `grant-conditions-enforced`. Another new norm, `nondiscrimination-in-employment`, took one Renan item
that had sat under `congressional-ethics`.

Some fits are loose. `public-ethics-conflicts` holds the general public-trust and appearance standards and three
criminal statutes that are narrower than a conflict of interest. The Comptroller General's reports and suits under
the Impoundment Control Act sit under `no-impoundment`, not `gao-authority`. The order revoking the 2021 ethics
pledge sits under `revolving-door-limits`, though the pledge also carried a gift ban. The third-edition Red Book items fall mostly under two norms,
`no-spending-without-appropriation` (14) and `appropriations-purpose-time-amount` (13), which are broad.

By branch, the items are 183 executive, 74 cross-branch, 50 legislative, 15 judicial and 8 elections.

## What the primary texts say about themselves

Four statements bear on how far a written form reaches, each quoted in an item:

- **The President and Vice President are mostly outside the executive ethics rules.** 5 C.F.R. 2635.102(h) covers
  them only for the gift subparts, and 18 U.S.C. 202(c) excludes them, Members of Congress and federal judges from
  the conflict statutes except where a section says otherwise. OGE's 1983 letter says that as a matter of policy
  they should conduct themselves as if they were so bound.
- **GAO cannot enforce its decisions.** The Red Book says a decision on an account binds the executive branch,
  and that the Comptroller General has no power to enforce one.
- **OGE places the President's ethics with Congress and the public.** Its February 2025 letter says "the primary
  authority to oversee the President's ethics rests with Congress and ultimately, with the American people".
- **The Senate's improper-conduct standard is unwritten.** Its ethics manual describes "a body of unwritten but
  well-established norms of Senate behavior".

The 2021 ethics pledge is revoked: Executive Order 14148 lists Order 13989 among those it rescinds.

## Gaps

- Several familiar norms have no pinned source here and so no item: blue slips, the Hastert rule, the practice on
  election-year confirmations, the rule of four, and nominees declining to pre-commit on cases.
- Bauer and Goldsmith's more than 50 proposals and Levitsky and Ziblatt's text were not retrieved.
- GAO's 2025 impoundment decisions were not searched, and only nine OGE documents were read.
- The third-edition Red Book dates from 2004 to 2008, with an update to the end of 2014. Later law is not in it.
- The House Ethics Manual says its gifts and travel sections are kept current online; the print's other chapters
  cite the rules of the 110th Congress. The Senate manual is the 2003 edition.
- The Senate rules are the 2013 print and do not show later changes made by precedent.
- The Justice Manual page is pinned as it read on 2026-12-03, when it reproduced the July 21, 2021 memorandum.
- The three United States Code files added with the ethics and appropriations texts print no edition year;
  "2023 edition" is from the govinfo address.
- Five source notes in sources.json and four `editor_note` entries rest on memory, not on a retrieved text. Each
  says so.

## Checking

```sh
python3 scripts/norms_check.py
uv run --no-project --with pypdf --with pycryptodome python scripts/norms_check.py --fetch
```

The first checks structure offline and runs on every pull request. The second downloads about 81 MB, compares
every sha256, and looks for every quote on the page it is cited to; it runs weekly and on a manual run
(`.github/workflows/norms.yml`). A 429 or 503, which the Internet Archive gives to requests in a row, is waited
out and tried again. A file a publisher still refuses to serve is reported as SKIP and is not a failure.
