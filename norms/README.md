# Norms inventory

A combined inventory of United States governmental norms, drawn from 21 sources and retrieved on 2026-12-03.
There is no official list of norms. This is the closest substitute: what the scholarly catalogs say the norms are,
beside the places where each branch or Congress has written part of one down.

| File | What it holds |
|---|---|
| [sources.json](sources.json) | The 21 sources: citation, the address of each file, its pin, and the schema the source itself uses. |
| [inventory.json](inventory.json) | 173 items, each one norm as one source states it, and the 67 canonical norms they are grouped under. |
| [../scripts/norms_check.py](../scripts/norms_check.py) | Checks both files, and with `--fetch` downloads every pinned file again. |

## Where each item comes from

Every item names its source in `source` and its place in that source in `locator`. An item is never a blend of
two sources. Where two sources state the same norm there are two items, joined only by `canonical`.

Sources fall into three classes.

| Class | Meaning | Sources | Items |
|---|---|---:|---:|
| `catalog` | A secondary work that describes norms | 7 | 147 |
| `self-rule` | A rule, code, opinion or memo a branch wrote for itself and can change itself | 9 | 20 |
| `law` | A statute or amendment that turned a norm into law | 5 | 6 |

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

The primary texts are inventoried only where a norm named elsewhere touches them. The House Manual, the Senate
rules and Riddick's are pinned whole or by chapter, and contribute five items between them. Hinds', Cannon's and
Deschler's precedents are named by govinfo package and contribute none.

## Pins

Each file of a source carries one of three pins.

| Pin | Meaning | Files |
|---|---|---:|
| `bytes` | A fixed document. Its sha256 is recorded and must match on every download. | 18 |
| `snapshot` | A page its publisher regenerates. The sha256 records what was fetched on the day and may differ later. | 4 |
| `identifier` | Not downloaded. Named by ISBN, citation, govinfo package or landing address. | 8 |

On 2026-12-03 a second download reproduced all 18 `bytes` files and two of the four `snapshot` files. The two
that differed are the Lawfare article and the Georgetown repository record; their quotes were still found.

`wayback` holds the nearest existing Internet Archive capture of an address, for 13 files. It was looked up, not
created, and its content was not compared with the pinned bytes.

One file is fetched from its capture, not its publisher: Renan's article. harvardlawreview.org answers 403 to a
GitHub runner, so `url` is the capture's raw bytes (the `id_` form of the address) and `publisher_url` keeps the
original. The capture is byte for byte the file downloaded from the publisher on 2026-12-03: same sha256.

Three things could not be pinned by content:

- **The two books.** Named by ISBN, confirmed against Open Library.
- **Tushnet's article.** Both repositories refused a scripted download.
- **CRS reports** on blue slips and similar Senate practices. congress.gov refused a scripted download, so no CRS
  report is a source here.

## Quotes

171 of the 173 items carry a verbatim quote, and each was found by string match in the text of the file it is
cited to. `quote_check` records how: `exact` after collapsing whitespace (167 items), or `dehyphenated` after also
rejoining a word split across a line (4 items). The two items with `none` are the Levitsky and Ziblatt entries.

A quote may end in a footnote number fused to its last word, because that is how the PDF text reads.

The match proves the words are in the source. It does not prove that `statement`, `status` or `origin` paraphrase
the source correctly. Those were written by a reader and three items were spot-checked by hand.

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
| `enforcement` | How the norm is sustained | Renan |
| `mode_of_change` | Destruction, decomposition or displacement by law | Chafetz and Pozen |
| `origin` | When and how it arose | catalogs, laws |
| `breaches` | Named violations: actor, year, what | catalogs |
| `status` | Its present state, in the source's words | catalogs |
| `written_basis` | Statutes, rules or memos that already express part of it | catalogs |
| `proposal_id`, `proposal` | The reform proposed | Brennan |
| `editor_note` | Anything not from the source, always labelled as such | this inventory |
| `canonical` | The shared norm this item is grouped under | this inventory |

Each source's own schema, as the source uses it, is in `native_schema` in sources.json.

## Field overlap

Items with the field filled, by source.

| Field | Brennan 2018 | Brennan 2019 | Renan | Chafetz-Pozen | Other catalogs | Self-rule | Law |
|---|---:|---:|---:|---:|---:|---:|---:|
| items | 29 | 33 | 48 | 28 | 9 | 20 | 6 |
| `quote` | 29 | 33 | 48 | 28 | 7 | 20 | 6 |
| `actors` | 29 | 33 | 48 | 25 | 9 | 20 | 6 |
| `native_category` | 29 | 33 | 48 | 28 | 9 | 20 | 6 |
| `function` | 0 | 0 | 43 | 0 | 0 | 0 | 0 |
| `enforcement` | 0 | 0 | 31 | 0 | 0 | 0 | 0 |
| `mode_of_change` | 0 | 0 | 0 | 20 | 0 | 0 | 0 |
| `origin` | 20 | 16 | 30 | 4 | 0 | 3 | 5 |
| `breaches` | 19 | 27 | 25 | 18 | 0 | 0 | 0 |
| `status` | 24 | 29 | 31 | 24 | 0 | 1 | 0 |
| `written_basis` | 22 | 19 | 15 | 2 | 0 | 2 | 1 |
| `proposal_id` | 19 | 26 | 0 | 0 | 0 | 0 | 0 |
| `proposal` | 22 | 26 | 12 | 4 | 0 | 0 | 0 |
| `editor_note` | 0 | 0 | 0 | 0 | 9 | 1 | 4 |

Only `quote`, `actors` and `native_category` are shared by every class of source.

## Field mismatch

Fields that share a name across sources but do not mean the same thing.

- **The unit of an item differs.** Brennan's unit is a norm attached to a numbered proposal. Renan's is a norm
  placed in one of five types. Chafetz and Pozen's is an example chosen to illustrate a mode of change. A code's is
  a canon, a law's is a section, and Bauer and Goldsmith's six are topics. Counts across sources are not comparable.
- **`native_category` has four vocabularies.** Report headings, Renan's types (insulation, self-dealing,
  discretion-structuring, authority-allocating, partisanship), canon numbers and section numbers. Renan leaves 17
  of her 48 untyped.
- **`status` is free text with three meanings.** Brennan gives a narrative of erosion. Renan says whether a norm
  is robust, contested, superseded or merely asserted by a litigant. Chafetz and Pozen say in their note 32 that
  they posit their norms as illustrations and do not show each one existed or broke down.
- **`origin` means two things.** In a catalog it is where the practice came from. In a law it is the enactment
  date of the written form, which is later than the norm.
- **`proposal` means two things.** Brennan proposes legislation or executive action. Renan's 12 entries are about
  how courts should treat the norm.
- **`breaches` is empty for every primary text.** A rule does not record its own violations. Breach years are
  often missing in the catalogs too, where a source dates a breach only by administration.
- **`mode_of_change` and `status` overlap.** Chafetz and Pozen's mode is a typed version of what the other
  catalogs put in `status` as prose. The two were not merged, because only one source uses the typed terms.
- **Printed pages are offset differently.** PDF page minus 4 for Brennan 2018, minus 2 for Brennan 2019, plus
  2186 for Renan, plus 1429 for Chafetz and Pozen. `locator.pdf_page` is the one the checker verifies.
- **`branch` and `canonical` belong to no source.** Both are this inventory's reading.

## Canonical norms

The 67 canonical norms are an interpretation, not a finding of any source. 23 are stated by two or more sources
and 12 by three or more. 38 appear in a single catalog only.

Eight are stated by a catalog and also have a written form in a pinned rule or law: `two-term-presidency`,
`no-nepotism`, `financial-disclosure`, `law-enforcement-independence`, `filibuster-restraint`,
`appointments-advice-and-consent`, `judicial-independence` and `judicial-propriety`.

By branch, the items are 88 executive, 40 cross-branch, 22 legislative, 15 judicial and 8 elections. The weight
on the executive reflects the sources chosen, three of which are about the presidency.

## Gaps

- Several familiar norms have no pinned source here and so no item: blue slips, the Hastert rule, the practice on
  election-year confirmations, the rule of four, and nominees declining to pre-commit on cases.
- Bauer and Goldsmith's more than 50 proposals and Levitsky and Ziblatt's text were not retrieved.
- The Senate rules are the 2013 print and do not show later changes made by precedent.
- The Justice Manual page is pinned as it read on 2026-12-03, when it reproduced the July 21, 2021 memorandum.
- Five source notes in sources.json and four `editor_note` entries rest on memory, not on a retrieved text. Each
  says so.

## Checking

```sh
python3 scripts/norms_check.py
uv run --no-project --with pypdf python scripts/norms_check.py --fetch
```

The first checks structure offline and runs on every pull request. The second downloads about 45 MB, compares
every sha256, and looks for every quote on the page it is cited to; it runs weekly and on a manual run
(`.github/workflows/norms.yml`). A file a publisher refuses to serve is reported as SKIP and is not a failure.
