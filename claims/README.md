# Claim register

One record for each legal proposition a module's property stands for, so that the proposition can be read and
disputed without reading TLA+. This is a pilot: it covers the four properties of
[`OfficeRules.tla`](../specs/OfficeRules.tla) and nothing else.

**No lawyer has read any record.** Each record's legal fields are a modeller's reading, drafted by Claude. The
register exists so that a legal review has something exact to answer; it is not one.

| File | What it holds |
|---|---|
| [register.json](register.json) | The records and the sources they quote. The only file edited by hand. |
| [OfficeRules.md](OfficeRules.md) | The same records, written out for a reader. Generated; never edited. |
| [../scripts/claims_check.py](../scripts/claims_check.py) | Checks the register, writes the readable page, and with `--fetch` downloads each pinned source again. |

## What a record holds

| Field | What it says |
|---|---|
| `claim`, `scope` | One sentence a lawyer can agree or disagree with, and what it covers. |
| `authority` | Each text relied on: its citation, a quote, the page of the pinned file the quote is on, and what the quote is relied on for. A source that is cited but not pinned has no quote and says so. |
| `reasoning` | How the authority is taken to support the claim. |
| `stops` | What the claim does not say. |
| `beyond_the_text` | Where the model says more than the quoted text, or picks one reading where the text allows several. |
| `model` | The property, the guards that enforce it, the steps they sit on, the mutations that remove them, and the theorem. Names only; the module is not restated. |
| `cases` | The rows that show the property holds, the rows that show it fails when its check is removed, the witnesses that show the states are reached, and any case no row checks. |
| `evidence` | The TLC and TLAPS results files. |
| `legal_review` | `none`, `supported` or `disputed`, with the reviewer, the date, the module's sha256 when they read it, and their note. A dispute is kept as a dispute. |

Two reviews are kept apart because they ask different questions. The legal one asks whether the authority
supports the claim, with its scope and its exceptions. The formal one asks whether the check could pass with the
claim false in some reachable case; the rows, mutations and theorems answer that, and `cases.missing` lists what
they do not.

## For a legal reviewer

Read [OfficeRules.md](OfficeRules.md). For each record, the questions are:

1. Does the quoted authority support the claim as scoped?
2. Is anything under "Where the claim stops" wrong, or missing?
3. Is each item under "Where the model says more than the text quoted" a fair statement of a choice, and is the
   choice defensible?

Statements marked "from memory; not looked up" are the ones most in need of a source. An answer is recorded in
`legal_review` by the maintainer, in the reviewer's words. "Disputed, because ..." is a useful answer.

## What the check does

`python3 scripts/claims_check.py` uses no network and fails when:

- a record names a property, guard, step, mutation, row or theorem that does not exist, or says of a row
  something the row list does not;
- a record leaves out a row that breaks its property, or its mutations are not the ones the theorem assumes away;
- the module's sha256 is not the one the record was written against (**STALE**), or not the one a reviewer read
  it at (**STALE REVIEW**);
- the results files are not the latest, were made from another version of the module, or do not show the rows
  as expected;
- [OfficeRules.md](OfficeRules.md) is not what `--write` would write.

With `--fetch` it also downloads each pinned source, compares its sha256, and looks for each quote on the page
recorded, the way [`norms_check.py`](../scripts/norms_check.py) does for the norms inventory.

The check is bookkeeping. It can tell that a link has gone stale. It cannot tell what Article II means.

## When a module changes

A change to `OfficeRules.tla` fails every record of it. Regenerate the results as new dated files, read each
record against the module again, then record the new `module_sha256`, the new `evidence` files and, if the claim
or its scope changed, set `legal_review` back to `none`. A review that is kept must be re-read by its reviewer
before `read_at_module_sha256` moves.

## Adding a module

Write the record from the legal sources first, then map each part of the sentence to the specification. A
record written by paraphrasing the module only says what the code already does.
