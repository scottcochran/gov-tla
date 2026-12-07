"""C4 — the three refinements into the kernel: Constitution.tla, Executive.tla and Judiciary.tla, each read as
OfficeRules.tla by a mapping module, side by side.

One diagram of three modules (lib.POSTER_MODULES["C4"]): ConstitutionToOfficeRules.tla, ExecutiveToOfficeRules.tla
and JudiciaryToOfficeRules.tla. The README's and the findings' counts beside those read from the six results
files; the three substitutions as a picture and as a table (each WITH clause line for line, and the definitions it
names, as written); every TLC row of the three results files, grouped as findings § 3 groups the mutations; the
findings' § 3 table whole beside the README's and the theorems' hypotheses; the witnesses; the three theorems with
their hypotheses, the proof headers and the HoldsIs and PendingIs lemmas; findings § 4 whole; the fault the prover
caught (§ 6); what is not here (§ 7).

Build-time reads and checks (each raises corpus.CorpusError, so the generator prints ERROR):
  - the three modules are lib.POSTER_MODULES["C4"], in the order of the README's mapping table;
  - for each: both results files parse; every row is as expected and none is sampled; every digest on the Modules:
    and Rows: lines is that of the file in the tree now; the proof results file names the TLC results file by its
    current sha256; the rows are the row list's, in order, and the row list's '# expected:' and '# const:' lines
    are the results file's;
  - the README mapping table's Reads, As and counts, and findings § 1's rows, obligations and flip tests, equal
    what the results files give (a flip test for each hypothesis);
  - each proof results file has one theorem, THEOREMS[module], proving 'Spec => K!Spec' under hypotheses that are
    all 'Mut # "M_X"'; those mutations are exactly the mutations whose Refines row is a COUNTEREXAMPLE, exactly
    the README's table's and exactly findings § 3's first column; § 3's second column is exactly the mutations
    with a HOLDS row on Refines; every mutated row is a PROPERTY row on Refines, and every mutation run is one the
    detailed module's own results file runs;
  - each WITH clause is WITH, line for line, and its left sides are the kernel's constants and variables
    (KERNEL_CONSTANTS, KERNEL_VARIABLES) in the order OfficeRules.tla declares them; Refines, KSafety, NeverMoves
    and Present are defined as TAIL records, in all three;
  - each module header has the paragraphs HEADER_SHAPE records and the steps ACTION_MAP records; each proof module
    header has the paragraphs PROOF_HEADER_SHAPE records;
  - README § OfficeRules.tla has the blocks README_SHAPE records, and findings §§ 1, 3, 4, 6 and 7 the blocks
    FINDINGS_SHAPE records; § 3's three unexpected entries are UNEXPECTED and the rows bear them out; the README's
    first "What it shows" entry ends with RECHECK_README and findings § 1's second entry with RECHECK_F1 (that
    Judiciary's two re-check mutations leave the refinement standing); § 6's definition as first written is
    FIRST_DRAFT, and the module's definition now is that with one pair of parentheses; § 7's bullets start as
    NOT_HERE and its entry on posters is POSTERS_ENTRY, whole. The findings' closing "Corrected 2026.12.05" note
    is in its appendix, which this diagram does not read.
"""
import re

import lib
from lib import Canvas, STATUS, text_width, STATE_KERNEL_WITNESSES, AMENDED_KERNEL_WITNESSES, linked, poster_link
import corpus as C

ID, SLUG = "C4", "office-rules-refinements"

W = 3400
S = 14
NBSP = "\u00a0"
KERNEL = "OfficeRules"
KSPEC = "specs/OfficeRules.tla"
FINDINGS = "docs/OFFICE-RULES-FINDINGS-2026.12.04.md"

# What the records are expected to say. Each is compared with them at build time.
MAPPINGS = ["ConstitutionToOfficeRules", "ExecutiveToOfficeRules", "JudiciaryToOfficeRules"]
DETAILED = {"ConstitutionToOfficeRules": "Constitution", "ExecutiveToOfficeRules": "Executive",
            "JudiciaryToOfficeRules": "Judiciary"}
THEOREMS = {"ConstitutionToOfficeRules": "ConstitutionRefinesOfficeRules",
            "ExecutiveToOfficeRules": "ExecutiveRefinesOfficeRules",
            "JudiciaryToOfficeRules": "JudiciaryRefinesOfficeRules"}
KERNEL_CONSTANTS = ["Mut", "Persons", "Legislators", "Offices"]
KERNEL_VARIABLES = ["holds", "pending", "impeached", "disqualified", "keptOffice"]
# every module's WITH clause: kernel name <- expression, in order (the three are the same but for spacing)
WITH = [("Mut", '"none"'), ("Persons", "Persons"), ("Legislators", "Congress"), ("Offices", "KOffices"),
        ("holds", "holdsBar"), ("pending", "pendingBar"), ("impeached", "impeached"),
        ("disqualified", "disqualified"), ("keptOffice", "FALSE")]
TAIL = {"Refines": "Refines    == K!Spec", "KSafety": "KSafety    == K!Safety",
        "NeverMoves": "NeverMoves == [][UNCHANGED K!vars]_vars", "Present": "Present(S) == {x \\in S : x[1] # NoOne}"}
CONGRESS = "Congress == House \\cup Senate"     # in each detailed module, but for spacing
WITNESS = "NeverMoves"
HEADER_SHAPE = {    # each mapping module's header: the text each paragraph starts with
    "ConstitutionToOfficeRules": ["Constitution.tla read as OfficeRules.tla: a refinement mapping.", "THE MAPPING.",
                                  "Elect, PresidentVacates", "PROPERTIES"],
    "ExecutiveToOfficeRules": ["Executive.tla read as OfficeRules.tla: a refinement mapping.", "THE MAPPING.",
                               "Elect, PresidentVacates", "PROPERTIES"],
    "JudiciaryToOfficeRules": ["Judiciary.tla read as OfficeRules.tla: a refinement mapping.", "THE MAPPING.",
                               "Resign, TermExpires", "PROPERTIES"],
}
ACTION_MAP = {      # each header's third paragraph: (steps of the detailed module, the kernel's step)
    "ConstitutionToOfficeRules": [
        ("Elect, PresidentVacates, VicePresidentVacates, RecessAppoint, OfficerResigns, Adjourn, RejectVP, Reject",
         "Move"),
        ("NominateVP, Nominate", "Nominate"), ("ConfirmVP, Consent", "Consent"),
        ("Impeach, Convict, Acquit", "the same"),
        ("Convene, and every step on a bill or an amendment", "none (a stutter)")],
    "ExecutiveToOfficeRules": [
        ("Elect, PresidentVacates, AbolishAgency, AppointInferior, ActAsHead, ActingExpires, the three removals, "
         "Resign, RejectHead", "Move"),
        ("NominateHead", "Nominate"), ("ConfirmHead", "Consent, and also Move"),
        ("Impeach, Convict, Acquit", "the same"), ("every other step", "none (a stutter)")],
    "JudiciaryToOfficeRules": [
        ("Resign, TermExpires, AbolishCourt, RejectJudge, RejectChief", "Move"),
        ("NominateJudge, NominateChief", "Nominate"), ("ConfirmJudge, ConfirmChief", "Consent"),
        ("Impeach, Convict, Acquit", "the same"), ("every other step", "none (a stutter)")],
}
PROOF_HEADER_SHAPE = {
    "ConstitutionToOfficeRules": ["TLAPS proof that Constitution.tla", "THEOREM ConstitutionRefinesOfficeRules",
                                  "Each hypothesis is a guard the kernel has, and each", "HOW.", "ASSUMPTIONS:",
                                  "NOT PROVED:"],
    "ExecutiveToOfficeRules": ["TLAPS proof that Executive.tla", "THEOREM ExecutiveRefinesOfficeRules",
                               "M_PLACEMEN and M_DISQUAL remove guards the kernel has.", "HOW.", "ASSUMPTIONS:",
                               "NOT PROVED:"],
    "JudiciaryToOfficeRules": ["TLAPS proof that Judiciary.tla", "THEOREM JudiciaryRefinesOfficeRules",
                               "Each hypothesis is a guard the kernel has: who", "HOW.", "ASSUMPTIONS:",
                               "NOT PROVED:"],
}
PROOF_EXTENDS = {m: f"EXTENDS {m}, {d}_proof" for m, d in DETAILED.items()}
README_HEAD = "### `OfficeRules.tla` — the office rules the modules share"
README_SHAPE = [("p", "`Constitution.tla`, `Executive.tla` and `Judiciary.tla` each say"),
                ("p", "Every action is the weakest step"), ("table", "| Property | Text | Broken by |"),
                ("table", "| Mapping | Theorem `Spec => K!Spec` assumes `Mut` is none of |"),
                ("p", "What it shows:"), ("ul", "**These refinements notice their mutations.**"),
                ("p", "`OfficeRulesToGovernment.tla` is the way out"), ("p", "Abstracted in the kernel:")]
README_SHOWS = ["**These refinements notice their mutations.**", "**Where the modules differ.**",
                "**A person in both elected offices survives conviction.**", "**`Elections.tla` is not mapped.**"]
FINDINGS_SHAPE = {
    "## 1. Summary": [("ul", "**Three modules now agree on the office rules by proof (§2, §3).**"),
                      ("table", "| Module | TLC rows | Obligations | Flip tests |")],
    "## 3. The refinements, and what breaks them": [
        ("table", "| Mapping | `Spec => K!Spec` assumes `Mut` is none of | Other mutations run, which hold |"),
        ("p", "Every excluded mutation is a `COUNTEREXAMPLE` row"), ("p", "Three entries were not what I expected"),
        ("ul", "**`M_SAMEPERSON` breaks the Executive refinement.**"), ("p", "The Executive proof is the shortest")],
    "## 4. Where the modules differ": [
        ("table", "| | `Constitution` | `Executive` | `Judiciary` | Kernel |"),
        ("p", "Each stricter module refines the kernel"), ("p", "Two further things the kernel had to allow:"),
        ("ul", "**A Chief Justice from outside the Court takes two offices in one `Consent`.**")],
    "## 6. What the prover caught": [
        ("p", "`JudiciaryToOfficeRules.tla` first defined"), ("code", "holdsBar == UNION"),
        ("p", "`UNION` binds more loosely than `\\cup`"), ("p", "The rows could not see it"),
        ("p", "Other things the proofs needed"), ("ul", "**Name clashes.**")],
    "## 7. What is not here": [("ul", "**`Elections.tla`.**")],
}
# findings § 3's three unexpected entries: the text each starts with, and what the rows must show
UNEXPECTED = ["**`M_SAMEPERSON` breaks the Executive refinement.**",
              "**`M_CONFIRM_RECHECK` and `M_CHIEF_RECHECK` do not break the Judiciary refinement.**",
              "**`M_PREFVRA` cannot be run.**"]
BREAKS_UNEXPECTED = ("ExecutiveToOfficeRules", "M_SAMEPERSON")
HOLD_UNEXPECTED = ("JudiciaryToOfficeRules", ["M_CONFIRM_RECHECK", "M_CHIEF_RECHECK"])
# the two records that say, since 2026.12.05, that those two leave the refinement standing: the sentence of each
RECHECK_README = ("So do `Judiciary.tla`'s two re-check mutations, though the kernel has a re-check: a conviction "
                  "in `Judiciary.tla` withdraws the convicted's nominations, and what its re-checks guard is a case the kernel "
                  "allows.")
RECHECK_F1 = ("Here every mutation of a guard the kernel has breaks the refinement, but for two re-checks of "
              "`Judiciary.tla`'s that guard a case the kernel allows (§3), and every flip test fails in the "
              "refinement's lemma.")
NOT_RUN = ("ExecutiveToOfficeRules", "M_PREFVRA")
DIFFER_ROWS = ["One person, two offices", "Persons awaiting trial", "A nominee convicted before consent",
               "A President convicted"]
FURTHER = ["**A Chief Justice from outside the Court takes two offices in one `Consent`.**",
           "**`Executive.tla` counts an agency's offices only while the agency exists.**"]
FIRST_DRAFT = ["holdsBar == UNION {{<<p, Judgeship(c)>> : p \\in bench[c]} : c \\in CourtIds}",
               "            \\cup Present({<<chiefJustice, ChiefOffice>>})"]
PROVER_NEEDED = ["**Name clashes.**", "**Set-valued mappings are argued pair by pair.**",
                 "**A parameterized instance works in the pinned prover**"]
NOT_HERE = ["**`Elections.tla`.**", "**Interleaving.**", "**Offices created by statute, in the table.**",
            "**Sessions and recess appointments**", "**Liveness.**", "**Posters.**"]
# § 7's entry on posters, whole (corrected 2026.12.05; this diagram is one of those it names)
POSTERS_ENTRY = ("**Posters.** None drew these modules when this was written; B9 and C1 to C5 do since "
                 "(`diagrams/README.md`). The README still lists them outside the summary table that A1 reads.")
# the diagram's own cross-reference: the two modules' rule that the President and Vice President are two persons
ONE_PERSON = {"Constitution": ("M_ONE_PERSON", "HOLDS",
                               ["  /\\ LET vp == IF RemovedBy(p, vicePresident) THEN NoOne ELSE vicePresident",
                                "     IN  /\\ president'     = IF RemovedBy(p, president) THEN vp ELSE president"]),
              "Executive": ("M_SAMEPERSON", "COUNTEREXAMPLE",
                            ["  /\\ president' = IF p = president THEN vicePresident ELSE president"])}
_WORDS = {"three": 3, "four": 4, "five": 5, "six": 6, "seven": 7, "eight": 8, "nine": 9, "ten": 10}


# ---------------------------------------------------------------------------------------------- layout helpers
def row_cards(c, x, y, w, gap, specs, size=S, widths=None):
    k_ = len(specs)
    cws = widths or [(w - (k_ - 1) * gap) / k_] * k_
    h = max(c.card(0, 0, cw, t, b, draw=False, size=size, status=k.get("status"), bullets=k.get("bullets", True))
            for cw, (t, b, _, k) in zip(cws, specs))
    cx = x
    for cw, (t, b, acc, k) in zip(cws, specs):
        c.card(cx, y, cw, t, b, accent=acc, h=h, size=size, **k)
        cx += cw + gap
    return h


def band(c, x, y, title, accent="ink", status=None, extra=""):
    c.text(x, y + 22, title, 22, accent, bold=True)
    if status:
        c.status(x + text_width(title, 22, True) + 20, y + 4, status, extra)
    return y + 54


def status_strip(c, x0, x1, y, items):
    c.text(x0, y + 15, "Status", 15, "faint", bold=True)
    px0 = x0 + 80
    px = px0
    for lab, pills in items:
        lw = text_width(lab, 13.5, True) + 8
        pws = []
        for key, extra in pills:
            if isinstance(key, tuple):
                pws.append(text_width(key[0], 11.5, True) + 18)
            else:
                pws.append(text_width(STATUS[key][0] + (f" · {extra}" if extra else ""), 11.5, True) + 18)
        if px + lw + sum(pws) + 10 * (len(pws) - 1) > x1:
            px = px0
            y += 34
        c.text(px, y + 15, lab, 13.5, "ink", bold=True)
        px += lw
        for key, extra in pills:
            if isinstance(key, tuple):
                px += c.pill(px, y, key[0], key[1], 11.5, dash=key[2]) + 10
            else:
                px += c.status(px, y, key, extra) + 10
        px += 26
    return y + 42


def n(x):
    return "count not recorded" if x is None else f"{x:,}"


def need(cond, rel, what):
    if not cond:
        raise C.CorpusError(f"{rel}: {what}")


def md(s):
    """Markdown prose as the library's rich text: *italics* are set plain (the library has no italic run)."""
    return re.sub(r"(?<!\*)\*([^*`]+)\*(?!\*)", r"\1", s)


def join(parts):
    return re.sub(r"\s+", " ", " ".join(p.strip() for p in parts)).strip()


def q(s):
    return "\"" + s + "\""


def code(text):
    """A definition as written, one code run a line; its spaces are kept (no-break), so its indentation is."""
    return [f"`{ln.replace(' ', NBSP)}`" for ln in text.split("\n") if ln.strip()]


def codes(names):
    return ", ".join(f"`{x}`" for x in names) or "none"


def verdict(r):
    return f"[[{'teal' if r['verdict'] == 'HOLDS' else 'red'}|{r['verdict']}]]"


def names_in(cell):
    """The code runs of a markdown cell, in order."""
    return re.findall(r"`([^`]+)`", cell)


# ---------------------------------------------------------------------------------------------- markdown records
def md_section(rel, head, shape):
    """A section of a markdown record as blocks: ("p", text), ("table", header line, rows, header cells),
    ("ul", [items]) or ("code", [lines]), from its heading to the next heading of its level or above (a rule line
    is a blank). Checked against `shape`: [(kind, the text the block starts with)], in order."""
    lines = C.read(rel).splitlines()
    need(head in lines, rel, f"no heading {head!r}")
    i = lines.index(head)
    lvl = len(head) - len(head.lstrip("#"))
    j = next((k for k in range(i + 1, len(lines)) if re.match(r"#{1,%d} " % lvl, lines[k])), len(lines))
    blocks, cur, fence = [], [], None
    for ln in lines[i + 1:j] + [""]:
        if fence is not None:
            if ln.startswith("```"):
                blocks.append(("code", fence))
                fence = None
            else:
                fence.append(ln)
            continue
        if ln.startswith("```"):
            need(not cur, rel, f"{head}: a code block inside a paragraph")
            fence = []
            continue
        if ln.strip() and ln.strip() != "---":
            cur.append(ln)
            continue
        if not cur:
            continue
        if cur[0].startswith("|"):
            need(len(cur) > 2 and cur[1].startswith("|---"), rel, f"{head}: table {cur[0]!r} has no rule or no row")
            cells = [[x.strip() for x in r.strip()[1:-1].split("|")] for r in [cur[0]] + cur[2:]]
            need(all(len(r) == len(cells[0]) for r in cells), rel, f"{head}: a row of table {cur[0]!r} is ragged")
            blocks.append(("table", cur[0], cells[1:], cells[0]))
        elif cur[0].startswith("- ") or re.match(r"\d+\. ", cur[0]):
            items = []
            for r in cur:
                if r.startswith("- ") or re.match(r"\d+\. ", r):
                    items.append([r.split(" ", 1)[1]])
                else:
                    need(r.startswith("  "), rel, f"{head}: list line not indented: {r!r}")
                    items[-1].append(r)
            blocks.append(("ul", [join(x) for x in items]))
        else:
            blocks.append(("p", join(cur)))
        cur = []
    need(fence is None, rel, f"{head}: a code block is not closed")
    need(len(blocks) == len(shape), rel, f"{head} has {len(blocks)} blocks, the diagram expects {len(shape)}")
    for b, (kind, start) in zip(blocks, shape):
        first = b[1][0] if kind in ("ul", "code") else b[1]
        need(b[0] == kind and first.startswith(start), rel,
             f"{head}: expected a {kind} starting {start!r}, found a {b[0]} starting {first[:50]!r}")
    return blocks


def starts(items, expected, rel, what):
    need(len(items) == len(expected) and all(i.startswith(e) for i, e in zip(items, expected)), rel,
         f"{what}: the entries do not start {expected}")


# ---------------------------------------------------------------------------------------------- the modules
def comment_lines(rel):
    """A module's header comment: the content of its '(* ... *)' lines, between the two '(****' lines."""
    lines = C.read(rel).splitlines()
    need(lines[0].startswith("----") and lines[1].startswith("(****"), rel, "header comment not at line 2")
    end = next((i for i in range(2, len(lines)) if lines[i].startswith("(****")), None)
    need(end, rel, "header comment not closed")
    out = []
    for ln in lines[2:end]:
        need(ln.startswith("(*") and ln.rstrip().endswith("*)"), rel, f"header line not '(* ... *)': {ln!r}")
        out.append(ln.rstrip()[2:-2].rstrip())
    return out


def header_paras(rel, shape):
    """The header comment's paragraphs (blank-line separated), as lists of lines, checked against `shape`."""
    paras, cur = [], []
    for ln in comment_lines(rel) + [""]:
        if ln.strip():
            cur.append(ln)
        elif cur:
            paras.append(cur)
            cur = []
    need(len(paras) == len(shape), rel, f"the header has {len(paras)} paragraphs, the diagram expects {len(shape)}")
    for lines, start in zip(paras, shape):
        need(join(lines).startswith(start), rel,
             f"header: expected a paragraph starting {start!r}, found {join(lines)[:50]!r}")
    return paras


def action_map(lines, rel):
    """The header's table of steps: lines of steps, the last of an entry ending in a gap and the kernel's step."""
    out, cur = [], []
    for ln in lines:
        m = re.fullmatch(r"(.*?\S)\s{2,}(\S.*)", ln.strip())
        if m:
            out.append((join(cur + [m.group(1)]), m.group(2).strip()))
            cur = []
        else:
            need(ln.rstrip().endswith(","), rel, f"header: a line of steps neither continues nor ends: {ln!r}")
            cur.append(ln)
    need(not cur, rel, "header: the table of steps ends in the middle of an entry")
    return out


_DEFLINE = re.compile(r"^([A-Za-z]\w*)(?:\([^)]*\))?\s*==")


def definitions(rel):
    """Every top-level definition of a module's body, in order: name -> (its text as written, to the next
    definition or blank line, and the '\\*' comment that opens its block)."""
    lines = C.read(rel).splitlines()
    out = {}
    for i, ln in enumerate(lines):
        m = _DEFLINE.match(ln)
        if not m:
            continue
        j = i + 1
        while j < len(lines) and lines[j].strip() and not _DEFLINE.match(lines[j]) \
                and not lines[j].startswith(("THEOREM", "LEMMA", "----", "====")):
            j += 1
        k = i
        while k > 0 and lines[k - 1].strip() and not lines[k - 1].startswith("----"):
            k -= 1
        com = []
        for c_ in lines[k:i]:
            if c_.startswith("\\*"):
                com.append(c_[2:])
            elif com:
                break
        need(m.group(1) not in out, rel, f"{m.group(1)} is defined twice")
        out[m.group(1)] = ("\n".join(x.rstrip() for x in lines[i:j]), join(com))
    return out


def kernel_decls():
    """The kernel's constants and variables, in the order declared, each with the comment on its line."""
    text = C.read(KSPEC)
    out = []
    for kind, kw in (("constant", "CONSTANTS"), ("variable", "VARIABLES")):
        m = re.search(r"^" + kw + r"\n((?:  \w+,?\s*\\\*.*\n)+)", text, re.M)
        need(m, KSPEC, f"no {kw} block with a comment on every line")
        for ln in m.group(1).splitlines():
            d = re.fullmatch(r"  (\w+),?\s*\\\*\s*(.+)", ln)
            out.append((kind, d.group(1), d.group(2).strip()))
    need([x[1] for x in out if x[0] == "constant"] == KERNEL_CONSTANTS, KSPEC,
         f"the constants are not {KERNEL_CONSTANTS}")
    need([x[1] for x in out if x[0] == "variable"] == KERNEL_VARIABLES, KSPEC,
         f"the variables are not {KERNEL_VARIABLES}")
    need(re.search(r"^vars == <<" + ", ".join(KERNEL_VARIABLES) + r">>$", text, re.M), KSPEC,
         "vars is not the five variables")
    need(re.search(r"^Spec == Init /\\ \[\]\[Next\]_vars$", text, re.M), KSPEC, "Spec is not as drawn")
    return out


def with_clause(rel):
    """The module's 'K == INSTANCE OfficeRules WITH' clause: [(kernel name, expression, the line as written)]."""
    lines = C.read(rel).splitlines()
    head = "K == INSTANCE OfficeRules WITH"
    need(lines.count(head) == 1, rel, f"no single line {head!r}")
    out, j = [], lines.index(head) + 1
    while j < len(lines) and lines[j].strip():
        m = re.fullmatch(r"\s+(\w+)\s*<-\s*(.+?)(,?)", lines[j])
        need(m, rel, f"WITH line does not parse: {lines[j]!r}")
        out.append((m.group(1), m.group(2).strip(), lines[j].strip(), bool(m.group(3))))
        j += 1
    need(out and all(x[3] for x in out[:-1]) and not out[-1][3], rel, "the WITH clause's commas are not as expected")
    need([(a, b) for a, b, _, _ in out] == WITH, rel,
         f"the WITH clause is {[(a, b) for a, b, _, _ in out]}, the diagram draws {WITH}")
    need([a for a, _, _, _ in out] == KERNEL_CONSTANTS + KERNEL_VARIABLES, rel,
         "the WITH clause does not substitute the kernel's constants and variables, in the order declared")
    return out


def decl_comment(rel, name):
    """The comment on a declared name's line in a detailed module, or None when the line has none."""
    text = C.read(rel)
    need(re.search(r"^(?:CONSTANTS?|VARIABLES?)?\s+(?:\w+, )*" + name + r"\b", text, re.M), rel,
         f"no declaration of {name}")
    m = re.search(r"^\s+" + name + r",?\s+\\\*\s*(.+)$", text, re.M)
    return m.group(1).strip() if m else None


def lemma_statement(rel, name):
    """A lemma's statement as written: from its LEMMA line to the line before its proof."""
    lines = C.read(rel).splitlines()
    head = f"LEMMA {name} =="
    need(lines.count(head) == 1, rel, f"no single line {head!r}")
    i = lines.index(head)
    j = i + 1
    while j < len(lines) and not lines[j].startswith(("BY", "<1>", "OBVIOUS")):
        need(lines[j].strip(), rel, f"{name}: a blank line before its proof")
        j += 1
    return "\n".join(lines[i:j])


def read_mapping(mod, readme_map, readme_tab, f1, f3):
    """Everything read for one mapping, checked. Returns a dict."""
    det = DETAILED[mod]
    spec, proof, rows = f"specs/{mod}.tla", f"specs/{mod}_proof.tla", f"rows/{mod}-rows.txt"
    tf, pf = C.RESULTS[mod]
    T, P = C.tlc_results(tf), C.proof_results(pf)
    need(T["as_expected"] == T["total"] and not T["not"] and not T["error"] and all(r["ok"] for r in T["rows"]),
         tf, "not every row is as expected")
    need(not any(r["sampled"] or r["kind"] == "SIMULATE" for r in T["rows"]), tf, "a sampled row: none is drawn")
    for res, rel in ((T, tf), (P, pf)):
        for f, digest in res["modules"].items():
            need(C.sha256(f"specs/{f}") == digest, rel, f"{f} has moved since it was checked")
    need(set(T["modules"]) == {f"{det}.tla", f"{KERNEL}.tla", f"{mod}.tla"}, tf, "its Modules: line names others")
    need(set(P["modules"]) == {f"{det}.tla", f"{KERNEL}.tla", f"{mod}.tla", f"{det}_proof.tla",
                               f"{mod}_proof.tla"}, pf, "its Modules: line names other modules")
    need(T["rows_file"] == rows and C.sha256(rows) == T["rows_sha"], tf, "the row list has moved")
    need(P["tlc_file"] == tf and C.sha256(tf) == P["tlc_sha"], pf, f"does not name {tf} at its current digest")
    need(P["module"] == mod, pf, f"is not {mod}_proof's")

    # the row list
    rl = C.read(rows).splitlines()
    listed = [ln.split()[0] for ln in rl if ln.strip() and not ln.startswith("#")]
    need(listed == [r["name"] for r in T["rows"]], tf, "its rows are not the row list's, in order")
    expected = [ln[len("# expected: "):] for ln in rl if ln.startswith("# expected: ")]
    consts = [ln[len("# const: "):] for ln in rl if ln.startswith("# const: ")]
    need(" ".join(expected) == T["expected"], rows, "the '# expected:' lines are not the results file's Expected:")
    need("; ".join(consts) == T["constants"].split(" (")[0], rows, "the '# const:' lines are not the Constants:")
    const_note = [ln[2:] for ln in rl if ln.startswith("# Constants: ")]
    need(len(const_note) == 1, rows, "no single '# Constants:' line")

    # the rows, grouped
    wit = C.witnesses(T)
    need(len(wit) == 1 and wit[0]["prop"] == WITNESS and wit[0]["verdict"] == "COUNTEREXAMPLE"
         and wit[0]["kind"] == "PROPERTY", tf, f"the witnesses are not the one row on {WITNESS}, violated")
    unmut = [r for r in T["rows"] if r["mut"] == "none" and r not in wit]
    need([(r["prop"], r["kind"], r["verdict"]) for r in unmut] ==
         [("Refines", "PROPERTY", "HOLDS"), ("KSafety", "INVARIANT", "HOLDS")], tf,
         "the unmutated rows are not Refines and KSafety, both holding")
    mutated = [r for r in T["rows"] if r["mut"] != "none"]
    need(all(r["prop"] == "Refines" and r["kind"] == "PROPERTY" and r["spec"] == "Spec" for r in mutated)
         and len({r["mut"] for r in mutated}) == len(mutated), tf,
         "a mutated row is not a PROPERTY row on Refines, or a mutation is run twice")
    need(all(r["spec"] == "Spec" and not r["overrides"] for r in T["rows"]), tf, "a row overrides a constant")
    breaks = [r["mut"] for r in mutated if r["verdict"] == "COUNTEREXAMPLE"]
    holds = [r["mut"] for r in mutated if r["verdict"] == "HOLDS"]
    need(len(breaks) + len(holds) == len(mutated), tf, "a mutated row is neither HOLDS nor COUNTEREXAMPLE")

    # the theorem
    need(len(P["theorems"]) == 1 and P["theorems"][0]["name"] == THEOREMS[mod]
         and P["theorems"][0]["prove"] == "Spec => K!Spec", pf,
         f"its theorems are not the one {THEOREMS[mod]}, proving Spec => K!Spec")
    thm = P["theorems"][0]
    hyp = []
    for a in thm["assume"]:
        m = re.fullmatch(r'Mut # "(M_\w+)"', a)
        need(m, pf, f"a hypothesis that is not 'Mut # \"M_X\"': {a!r}")
        hyp.append(m.group(1))
    need(hyp == breaks, pf, f"the theorem assumes away {hyp}; the rows whose Refines is a COUNTEREXAMPLE are {breaks}")
    need(names_in(readme_tab[1]) == hyp, "README.md",
         f"§ OfficeRules.tla, second table: {mod} excludes {names_in(readme_tab[1])}, the theorem {hyp}")
    need(f3[0] == f"`{det}`" and names_in(f3[1]) == hyp, FINDINGS,
         f"§ 3, table: {det} assumes away {names_in(f3[1])}, the theorem {hyp}")
    need(names_in(f3[2]) == holds, FINDINGS,
         f"§ 3, table: {det}'s mutations which hold are {names_in(f3[2])}, the HOLDS rows on Refines {holds}")
    for nm in ("HoldsIs", "PendingIs"):
        need(nm in P["lemmas"], pf, f"no lemma {nm}")

    # the counts: README mapping table, findings § 1, the results files
    got = dict(rows=T["total"], witnesses=len(wit), obligations=P["obligations"])
    for k, v in got.items():
        need(readme_map[k] == v, "README.md", f"mapping table: {mod} {k} is {readme_map[k]}, the results give {v}")
    need(readme_map["reads"] == f"`{det}.tla`" and readme_map["as_"] == f"`{KERNEL}.tla`", "README.md",
         f"mapping table: {mod} does not read {det}.tla as {KERNEL}.tla")
    need(f1[0] == f"`{mod}.tla`" and int(f1[1]) == T["total"] and int(f1[2].replace(",", "")) == P["obligations"],
         FINDINGS, f"§ 1, table: {mod}'s rows or obligations are not the results files'")
    need(f1[3] == f"{len(hyp)}, all as required", FINDINGS,
         f"§ 1, table: {mod}'s flip tests are {f1[3]!r}, the theorem has {len(hyp)} hypotheses")

    # the detailed module's mutations: every one run here is its own; the others no row here runs
    DT = C.tlc_results(C.RESULTS[det][0])
    det_muts = C.mutations(DT)
    need(all(m_ in det_muts for m_ in breaks + holds), tf,
         f"a mutation run here is not among those {det}'s own results file runs")
    need(T["modules"][f"{det}.tla"] == DT["modules"].get(f"{det}.tla"), tf,
         f"{det}.tla's digest is not the one {det}'s own results file records")

    # the module
    with_ = with_clause(spec)
    defs = definitions(spec)
    text = C.read(spec)
    need(re.search(r"^EXTENDS " + det + r"$", text, re.M), spec, f"does not read 'EXTENDS {det}'")
    for k, v in TAIL.items():
        need(k in defs and defs[k][0] == v, spec, f"{k} is not defined as {v!r}")
    for k in ("KOffices", "holdsBar", "pendingBar"):
        need(k in defs, spec, f"no definition of {k}")
    names = list(defs)
    office_defs = names[:names.index("KOffices")]
    H = header_paras(spec, HEADER_SHAPE[mod])
    acts = action_map(H[2], spec)
    need(acts == ACTION_MAP[mod], spec, f"header: the steps are {acts}, the diagram draws {ACTION_MAP[mod]}")
    pm = re.fullmatch(r"PROPERTIES Refines (.*?) KSafety (.*?) WITNESS (.*)", join(H[3]))
    need(pm, spec, "header: PROPERTIES is not Refines, KSafety and WITNESS, in order")
    dtext = C.read(f"specs/{det}.tla")
    need(re.search(r"^Congress\s+== House \\cup Senate$", dtext, re.M), f"specs/{det}.tla",
         f"Congress is not defined as {CONGRESS!r}")
    PH = header_paras(proof, PROOF_HEADER_SHAPE[mod])
    need(re.search(r"^" + re.escape(PROOF_EXTENDS[mod]) + r"$", C.read(proof), re.M), proof,
         f"does not read {PROOF_EXTENDS[mod]!r}")
    return dict(mod=mod, det=det, short=det.lower(), spec=spec, proof=proof, rows=rows, tf=tf, pf=pf, T=T, P=P,
                expected=expected, consts=consts, const_note=const_note[0], cfg=T["config"], wit=wit[0],
                unmut=unmut, mutated=mutated, breaks=breaks, holds=holds, thm=thm, hyp=hyp,
                not_run=[m_ for m_ in det_muts if m_ not in breaks + holds], det_muts=det_muts,
                with_=with_, defs=defs, office_defs=office_defs,
                h_intro=join(H[0]), h_map=join(H[1]), acts=acts, h_refines=pm.group(1), h_ksafety=pm.group(2),
                h_witness=pm.group(3), ph=[join(x) for x in PH],
                lemmas={nm: lemma_statement(proof, nm) for nm in ("HoldsIs", "PendingIs")},
                readme=readme_map, f1=f1, f3=f3, readme_tab=readme_tab,
                decl={v: decl_comment(f"specs/{det}.tla", v) for v in ("Persons", "impeached", "disqualified")})


# ---------------------------------------------------------------------------------------------- the diagram
def build():
    need(list(lib.POSTER_MODULES[ID]) == MAPPINGS and [m for m in C.MAPPINGS if m in MAPPINGS] == MAPPINGS,
         "diagrams/gov-tla/src/lib.py", f"POSTER_MODULES[{ID!r}] is not {MAPPINGS}, in the README's order")
    kdecl = kernel_decls()
    rmap = C.readme_mappings()
    R = md_section("README.md", README_HEAD, README_SHAPE)
    r_open, r_tab, r_shows = R[0][1], R[3], R[5][1]
    starts(r_shows, README_SHOWS, "README.md", "§ OfficeRules.tla, What it shows")
    need([r[0] for r in r_tab[2]] == [f"`{m}.tla`" for m in MAPPINGS], "README.md",
         "§ OfficeRules.tla, second table: its rows are not the three mappings")
    F = {h: md_section(FINDINGS, h, shape) for h, shape in FINDINGS_SHAPE.items()}
    F1, F3, F4, F6, F7 = (F[h] for h in FINDINGS_SHAPE)
    f1rows = {r[0].strip("`")[:-4]: r for r in F1[1][2]}
    need(all(m in f1rows for m in MAPPINGS), FINDINGS, "§ 1, table: a mapping has no row")
    need([r[0] for r in F3[0][2]] == [f"`{DETAILED[m]}`" for m in MAPPINGS], FINDINGS,
         "§ 3, table: its rows are not Constitution, Executive and Judiciary")
    M = [read_mapping(m, rmap[m], r_tab[2][i], f1rows[m], F3[0][2][i]) for i, m in enumerate(MAPPINGS)]
    by = {d["mod"]: d for d in M}

    # findings § 3's unexpected entries, borne out by the rows
    unexpected = F3[3][1]
    starts(unexpected, UNEXPECTED, FINDINGS, "§ 3, the three entries")
    need(BREAKS_UNEXPECTED[1] in by[BREAKS_UNEXPECTED[0]]["breaks"], by[BREAKS_UNEXPECTED[0]]["tf"],
         f"{BREAKS_UNEXPECTED[1]} does not break Refines")
    need(all(x in by[HOLD_UNEXPECTED[0]]["holds"] for x in HOLD_UNEXPECTED[1]), by[HOLD_UNEXPECTED[0]]["tf"],
         f"{HOLD_UNEXPECTED[1]} do not leave Refines standing")
    need(len(HOLD_UNEXPECTED[1]) == 2 and r_shows[0].endswith(" " + RECHECK_README), "README.md",
         "§ OfficeRules.tla, What it shows, first entry: it does not end with the sentence on Judiciary's two "
         "re-check mutations")
    need(F1[0][1][1].startswith("**These refinements discriminate (§3).**") and F1[0][1][1].endswith(" " + RECHECK_F1),
         FINDINGS, "§ 1, second entry: its sentence on which mutations break a refinement is not RECHECK_F1")
    xd = by[NOT_RUN[0]]
    need(NOT_RUN[1] in xd["not_run"] and f"({NOT_RUN[1]} is not run:" in " ".join(xd["expected"]), xd["rows"],
         f"{NOT_RUN[1]} is run, or is not a mutation of Executive.tla's, or the row list does not say why not")
    need(min(M, key=lambda d: d["P"]["obligations"])["mod"] == "ExecutiveToOfficeRules", xd["pf"],
         "the Executive proof is not the one of fewest obligations (findings § 3: 'the shortest')")
    # findings § 4
    need([r[0] for r in F4[0][2]] == DIFFER_ROWS and F4[0][3] == ["", "`Constitution`", "`Executive`",
                                                                  "`Judiciary`", "Kernel"], FINDINGS,
         f"§ 4, table: its rows are not {DIFFER_ROWS}, or its columns moved")
    starts(F4[3][1], FURTHER, FINDINGS, "§ 4, two further things")
    # findings § 6
    jd = by["JudiciaryToOfficeRules"]
    need(F6[1][1] == FIRST_DRAFT, FINDINGS, "§ 6: the definition as first written is not FIRST_DRAFT")
    now = jd["defs"]["holdsBar"][0]
    need(join(now.split("\n")).replace("(UNION", "UNION", 1).replace("CourtIds})", "CourtIds}", 1)
         == join(FIRST_DRAFT), jd["spec"], "holdsBar is not § 6's first definition with one pair of parentheses")
    need("UNION binds more loosely than \\cup" in jd["defs"]["holdsBar"][1], jd["spec"],
         "the comment above holdsBar does not say that UNION binds more loosely than \\cup")
    nine = re.search(r"All (\w+) TLC rows gave their expected verdicts", F6[2][1])
    need(nine and _WORDS.get(nine.group(1)) == jd["T"]["total"], FINDINGS,
         f"§ 6: 'All <n> TLC rows' is not the results file's {jd['T']['total']}")
    need("`holdsBar = A \\cup B`" in F6[2][1] and re.search(r"^<1>\d\. holdsBar = A \\cup B$", C.read(jd["proof"]),
                                                            re.M), jd["proof"],
         "no step 'holdsBar = A \\cup B' in HoldsIs, or § 6 does not name it")
    starts(F6[5][1], PROVER_NEEDED, FINDINGS, "§ 6, other things the proofs needed")
    starts(F7[0][1], NOT_HERE, FINDINGS, "§ 7")
    need(F7[0][1][-1] == POSTERS_ENTRY and ID in ("B9", "C1", "C2", "C3", "C4", "C5"), FINDINGS,
         "§ 7: the entry on posters is not POSTERS_ENTRY")
    # the diagram's own cross-reference
    for det, (mut, v, lines_) in ONE_PERSON.items():
        d = by[f"{det}ToOfficeRules"]
        row = [r for r in d["mutated"] if r["mut"] == mut]
        need(len(row) == 1 and row[0]["verdict"] == v, d["tf"], f"the row under {mut} is not {v}")
        need("\n".join(lines_) in C.read(f"specs/{det}.tla"), f"specs/{det}.tla",
             f"Convict does not set president' as drawn: {lines_}")

    tot_rows = sum(d["T"]["total"] for d in M)
    tot_obl = sum(d["P"]["obligations"] for d in M)
    tot_breaks = sum(len(d["breaks"]) for d in M)
    tot_holds = sum(len(d["holds"]) for d in M)

    c = Canvas(ID, "The three refinements into the kernel: `Constitution.tla`, `Executive.tla` and `Judiciary.tla`, "
               "each read as `OfficeRules.tla`, side by side",
               "\"Each of the three is then read as this module by a mapping, and the reading is proved. The three "
               "agree on these rules by proof, not by parallel wording.\" (README § `OfficeRules.tla`) Each mapping "
               "module extends one detailed module, instantiates the kernel over its state (`K == INSTANCE "
               "OfficeRules WITH` …) and states `Refines == K!Spec`. "
               f"**TLC checks {tot_rows} rows in the three, every one as expected, and TLAPS proves three theorems, "
               f"`Spec => K!Spec`, in {n(tot_obl)} obligations**, each under the mutations TLC shows break its "
               f"refinement: {tot_breaks} in all, and {tot_holds} more are run and leave it standing. This is an "
               "exercise, not law (README, opening): none of it is a claim about law or practice.",
               W, "README.md (opening; § How the specs are written and checked: the words, the mapping table; "
               "§ OfficeRules.tla: every block read, the second table and What it shows drawn); "
               + "; ".join(f"{d['spec']} (header, every paragraph; every definition), {d['proof']} (header, every "
                           f"paragraph; HoldsIs, PendingIs; EXTENDS), {d['rows']}, {d['tf']}, {d['pf']}" for d in M)
               + f"; {KSPEC} (CONSTANTS, VARIABLES and their comments; vars; Spec); specs/Constitution.tla, "
               "specs/Executive.tla, specs/Judiciary.tla (Congress; the declarations of Persons, impeached and "
               "disqualified; two lines of Convict); "
               + ", ".join(C.RESULTS[d["det"]][0] for d in M) + " (each detailed module's mutations, compared); "
               + FINDINGS + " (§§ 1, 3, 4, 6, 7); specs/ and rows/ digests compared at build time",
               state=STATE_KERNEL_WITNESSES, note=AMENDED_KERNEL_WITNESSES, pin=C.PIN_KERNEL_WITNESSES)
    c.group_rules = False   # column rules stop at group rows, whose labels run across
    X0, X1 = c.x0, c.x1
    WW = X1 - X0
    y = c.y
    GAP3 = 36
    CW3 = (WW - 2 * GAP3) / 3
    XS = [X0 + i * (CW3 + GAP3) for i in range(3)]

    def on(pid, text, frag=lib.TOP):
        return linked(poster_link(pid, frag), text)

    # ---- status strip
    items = [(f"{d['mod']}.tla", [("checked", f"{d['T']['total']} rows, all as expected"),
                                  ("proved", f"{n(d['P']['obligations'])} obligations, 1 theorem")]) for d in M]
    items += [
        ("Refines under a mutation", [((f"{tot_breaks} COUNTEREXAMPLE: exactly the theorems' {tot_breaks} "
                                        "hypotheses", "red", None), ""),
                                      ((f"{tot_holds} HOLDS: none is a hypothesis", "teal", None), "")]),
        ("Mutations", [(("none of their own: the rows run the mapped module's", "violet", None), "")]),
        ("Witnesses", [("checked", f"{len(M)} violated, as required: NeverMoves in each")]),
        ("KSafety", [("notproved", "on each mapping; no theorem here states it")]),
        ("Sampled rows", [(("none", "grey", "4 3"), "")]),
        ("Not mapped (findings § 7)", [(("Elections.tla", "red", "2 3"), ""),
                                       (("no interleaving: each module refines the kernel alone", "red", "2 3"),
                                        "")]),
    ]
    y = status_strip(c, X0, X1, y, items)
    y += c.para(X0, y, WW, "**Checked** means TLC explored every reachable state at the constants in the row list. "
                "**Proved** means TLAPS discharged every obligation for every value of the constants the module's "
                "named assumptions admit, under the theorem's hypotheses. \"None of these is a claim about law or "
                "practice\" (README § How the specs are written and checked). \"A mapping relates two modules and "
                "has no mutations of its own: its rows run the mapped module's.\" (README, above its mapping "
                "table). That a mutation breaks a refinement is TLC's counterexample, never a theorem; that the "
                "refinement holds without it is the theorem. The kernel itself is drawn on "
                + on("B9", "B9") + "; the three detailed modules on " + on("B1", "B1") + ", " + on("B3", "B3")
                + " and " + on("B2", "B2") + ".", 14.5, "muted") + 30
    need("A mapping relates two modules and has no mutations of its own: its rows run the mapped module's."
         in join(C.read("README.md").splitlines()), "README.md", "the sentence on a mapping's mutations moved")

    # ---- band 0: the counts, three records
    y = band(c, X0, y, "The counts, in three records: the README's mapping table, findings § 1, and the six results "
             "files (read at build time; all equal, or the build fails)")
    ccols = [("Mapping (README, mapping table)", 340, {"mono": True, "bold": True}), ("Reads (README)", 190),
             ("As (README)", 190), ("TLC rows, all as expected (README)", 150), ("Witnesses (README)", 120),
             ("Proof obligations, all proved (README)", 160), ("TLC rows (findings § 1)", 120),
             ("Obligations (findings § 1)", 130), ("Flip tests (findings § 1)", 190),
             ("The TLC results file (read): rows · as expected · witnesses", 620),
             ("The proof results file (read): obligations · theorems · hypotheses · lemmas", 640)]
    ccols.append(("Compared at build time", WW - sum(x[1] for x in ccols)))
    crows = []
    for d in M:
        rm, T, P = d["readme"], d["T"], d["P"]
        crows.append([f"{d['mod']}.tla", md(rm["reads"]), md(rm["as_"]), n(rm["rows"]), n(rm["witnesses"]),
                      n(rm["obligations"]), d["f1"][1], d["f1"][2], d["f1"][3],
                      f"`{d['tf'][8:]}`: {T['total']} rows · {T['as_expected']} as expected · 1 witness",
                      f"`{d['pf'][8:]}`: {n(P['obligations'])} obligations · {len(P['theorems'])} theorem · "
                      f"{len(d['hyp'])} hypotheses · {len(P['lemmas'])} lemmas",
                      "[[blue|equal]]; a flip test for each hypothesis"])
    y += c.table(X0, y, ccols, crows, size=13.5, hsize=13) + 16
    y += c.para(X0, y, WW, "The README's mapping table has five rows and findings § 1's table five; the three drawn "
                "are the three mappings into the kernel (the others are " + on("C2", "C2") + "'s, " + on("B9", "B9")
                + "'s and " + on("C5", "C5") + "'s). Each results file's `Modules:` and `Rows:` digests equal the "
                "files in the tree now, and each proof results file names its TLC results file by its sha256 "
                "(checked at build time). A flip test changes one hypothesis to `Mut = \"M_X\"` and requires the "
                "proof to break (README § How the specs are written and checked); the findings record them, and "
                "no results file does.", 13.5, "muted") + 40

    # ---- band 1: the three mappings
    y = band(c, X0, y, "The three mappings: one kernel, one `WITH` clause written three times, and three "
             "definitions of what `holds`, `pending` and `Offices` are")
    map_mark = c.open_anchor("mapping", explicit=True)
    map_top = y
    # the kernel, along the top
    kgap = 12
    kw = (WW - 60 - 8 * kgap) / 9
    kspecs = [(f"`{name}` · {kind}", [f"\"{com}\" (the comment on its line)"]) for kind, name, com in kdecl]
    kh = max(c.card(0, 0, kw, t, b, draw=False, size=13.5, bullets=False) for t, b in kspecs)
    ktop = y + 12
    kbot = ktop + 40 + kh + 26
    c.region(X0, ktop, WW, kbot - ktop, f"`{KERNEL}.tla`, the kernel: {len(KERNEL_CONSTANTS)} constants, "
             f"{len(KERNEL_VARIABLES)} variables, `Spec == Init /\\ [][Next]_vars` (read)", "teal")
    kx = X0 + 30
    for (kind, name, com), (t, b) in zip(kdecl, kspecs):
        c.card(kx, ktop + 40, kw, t, b, "teal" if kind == "variable" else "grey", h=kh, size=13.5, bullets=False)
        kx += kw + kgap
    # the mapping modules, and the detailed modules under them
    mspecs, dspecs = [], []
    for d in M:
        body = [q(d["h_intro"]) + " (module header)", f"`EXTENDS {d['det']}`",
                "`K == INSTANCE OfficeRules WITH` … (the nine substitutions, in the table below)"]
        body += code(d["defs"]["Refines"][0]) + code(d["defs"]["KSafety"][0]) + code(d["defs"]["NeverMoves"][0])
        mspecs.append((f"`{d['mod']}.tla`", body))
        dspecs.append((f"`{d['det']}.tla`: the detailed module, read and not edited", [
            q(d["h_map"]) + f" (`{d['mod']}.tla`, header)"]))
    mh = max(c.card(0, 0, CW3, t, b, draw=False, size=13.5, bullets=False) for t, b in mspecs)
    dh = max(c.card(0, 0, CW3, t, b, draw=False, size=13.5, bullets=False) for t, b in dspecs)
    ym = kbot + 96
    yd = ym + mh + 84
    for x, d, (t, b), (t2, b2) in zip(XS, M, mspecs, dspecs):
        c.card(x, ym, CW3, t, b, "blue", h=mh, size=13.5, bullets=False, anchor=f"{d['short']}-mapping")
        c.card(x, yd, CW3, t2, b2, "teal", h=dh, size=13.5, bullets=False)
        cx = x + CW3 / 2
        c.arrow([(cx, ym - 6), (cx, kbot + 8)], "blue",
                label=f"`{d['thm']['name']}`: `Spec => K!Spec`, **proved** in {n(d['P']['obligations'])} obligations "
                f"under {len(d['hyp'])} hypotheses; **checked**: `Refines` HOLDS unmutated", lsize=13.5,
                lw=CW3 - 60)
        c.arrow([(cx, yd - 6), (cx, ym + mh + 8)], "teal",
                label=f"`EXTENDS {d['det']}`: its variables and constants, read by `holdsBar`, `pendingBar` and "
                "`KOffices`", lsize=13.5, lw=CW3 - 60)
    y = yd + dh + 18
    y += c.legend(X0, y, [("arrow", "blue", "is read as, by proof (`Spec => K!Spec`, under the theorem's hypotheses)"),
                          ("arrow", "teal", "is extended by (state read, nothing edited)"),
                          ("box", "teal", "the kernel's variables; the detailed modules"),
                          ("box", "grey", "the kernel's constants"),
                          ("box", "blue", "the mapping modules: checked and proved")]) + 22

    # the substitutions, line for line
    c.text(X0, y + 16, "Each `WITH` clause, line for line, and under each line the definitions it names, as each "
           "module writes them (read at build time)", 16, "ink", bold=True)
    y += 30
    kcom = {name: (kind, com) for kind, name, com in kdecl}

    def sub_cell(d, i):
        name, rhs, raw, _ = d["with_"][i]
        det = f"`{d['det']}.tla`"
        out = code(raw)
        if name == "Mut":
            out.append("The kernel's own mutations are off. The module's own `Mut` is not substituted: it is what "
                       "the rows vary, and what the theorem's hypotheses name.")
        elif name == "Persons":
            com = d["decl"]["Persons"]
            out.append(f"{det}'s constant" + (f": {q(com)} (the comment on its line)." if com
                                              else " (no comment on its line)."))
        elif name == "Legislators":
            out += code(CONGRESS) + [f"as {det} defines it (read; spacing apart)."]
        elif name == "Offices":
            out += code(d["defs"]["KOffices"][0])
            for k in d["office_defs"]:
                out += code(d["defs"][k][0])
        elif name == "holds":
            out += code(d["defs"]["holdsBar"][0])
            if d["defs"]["holdsBar"][1]:
                out.append(f"The comment above it: {q(d['defs']['holdsBar'][1])}")
            for k in d["defs"]:
                if k not in d["office_defs"] + ["KOffices", "holdsBar", "pendingBar", "K"] + list(TAIL):
                    out += code(d["defs"][k][0]) + [f"The comment above `{k}`: {q(d['defs'][k][1])}"]
            out += code(d["defs"]["Present"][0])
        elif name == "pending":
            out += code(d["defs"]["pendingBar"][0])
        elif name in ("impeached", "disqualified"):
            com = d["decl"][name]
            out.append(f"The same set: {det}'s variable" + (f", {q(com)} (the comment on its line)." if com else "."))
        elif name == "keptOffice":
            s_ = "keptOffice is FALSE: a conviction here removes."
            out.append(f"The kernel's flag, read as the constant `FALSE`." +
                       (f" Module header: {q(s_)}" if s_ in d["h_map"] else " The module header does not speak of it."))
        return "\n".join(out)

    def across(i):
        name, rhs = WITH[i]
        if name in ("Offices", "holds", "pending"):
            same = len({d["defs"][rhs][0] for d in M}) == 1
            return (f"The same line in all three. `{rhs}` is " +
                    ("the same definition in all three." if same else "[[blue|three definitions]], one in each module."))
        if name == "Legislators":
            return "The same line, and the same definition of `Congress` in the three detailed modules (read)."
        if name == "Mut":
            return "The same line in all three: the kernel is read unmutated."
        if name == "keptOffice":
            return "The same line in all three: the kernel's flag is read as never set."
        return "The same line in all three; the name on the right is each detailed module's own."

    known = set(TAIL) | {"KOffices", "holdsBar", "pendingBar", "K"}
    for d in M:
        extra = [k for k in d["defs"] if k not in known and k not in d["office_defs"]]
        need(extra == (["LiveAgencies"] if d["det"] == "Executive" else []), d["spec"],
             f"definitions the diagram does not place: {extra}")
    scols = [("The kernel's name (`OfficeRules.tla`)", 330)]
    scols += [(f"`{d['mod']}.tla`", 880) for d in M]
    scols.append(("Across the three (computed)", WW - sum(x[1] for x in scols)))
    srows = []
    for i, (name, rhs) in enumerate(WITH):
        kind, com = kcom[name]
        srows.append([f"`{name}` · {kind}\n{q(com)}"] + [sub_cell(d, i) for d in M] + [across(i)])
    y += c.table(X0, y, scols, srows, size=13, accent="blue") + 14
    c.close_anchor(map_mark, X0, map_top, WW, y - 14 - map_top, "blue")
    y += c.para(X0, y, WW, "Each first line of a cell is the module's own line, as written, spacing and comma "
                f"included; the {len(WITH)} lines are the whole of each `WITH` clause, in order, and their left "
                "sides are the kernel's constants and variables in the order it declares them (checked at build "
                "time). `Refines`, `KSafety`, `NeverMoves` and `Present` are written the same in all three "
                "(checked).", 13.5, "muted") + 26

    # the header's table of steps
    c.text(X0, y + 16, "Which step of the detailed module is which step of the kernel, as each module header "
           "tabulates it (quoted whole; the proofs argue it)", 16, "ink", bold=True)
    y += 30
    hts = []
    for x, d in zip(XS, M):
        cols = [(f"Steps of `{d['det']}.tla` (header of `{d['mod']}.tla`)", CW3 - 300), ("The kernel's step", 300)]
        hts.append(c.table(x, y, cols, [[a, b] for a, b in d["acts"]], size=13.5, accent="teal"))
    y += max(hts) + 16
    xp = by["ExecutiveToOfficeRules"]
    need("ConfirmHead among them" in xp["ph"][3], xp["proof"], "header, HOW: the sentence on ConfirmHead moved")
    y += c.para(X0, y, WW, "The entries are the header's words, not operator names throughout (\"the three "
                "removals\", \"every other step\"). `ExecutiveToOfficeRules.tla`'s header gives `ConfirmHead` as "
                "\"Consent, and also Move\"; its proof module's header argues it as a `Move`: " +
                q(xp["ph"][3][len("HOW. "):]), 13.5, "muted") + 44

    # ---- band 2: every row
    y = band(c, X0, y, "Every TLC row of the three results files, grouped as findings § 3 groups the mutations: "
             "those that break `Refines`, and those that leave it standing", status="checked",
             extra=f"{tot_rows} rows, all as expected")
    rows_mark = c.open_anchor("rows", explicit=True)
    rows_top = y

    def rows_table(x, y_, d, draw=True):
        def cells(r, hyp):
            return [r["name"], "none" if r["mut"] == "none" else f"`{r['mut']}`", f"`{r['prop']}` · {r['kind']}",
                    verdict(r), n(r["states"]), hyp]
        body = [{"group": "Unmutated: both must hold", "accent": "teal"}]
        body += [cells(r, "—") for r in d["unmut"]]
        body.append({"group": f"Mutations that break `Refines` ({len(d['breaks'])}): each a COUNTEREXAMPLE, and "
                     "each a hypothesis of the theorem", "accent": "red"})
        body += [{"cells": cells(r, "[[blue|assumed away]]"), "accent": "red"}
                 for r in d["mutated"] if r["mut"] in d["breaks"]]
        body.append({"group": f"Mutations that leave `Refines` standing ({len(d['holds'])}): each HOLDS, and none "
                     "is a hypothesis", "accent": "violet"})
        body += [cells(r, "not a hypothesis") for r in d["mutated"] if r["mut"] in d["holds"]]
        body.append({"group": "Witness: must be violated", "accent": "green"})
        body.append({"cells": cells(d["wit"], "—"), "accent": "green"})
        cols = [("Row", 180, {"mono": True, "bold": True}), ("`Mut`", 200), ("Property · kind", 200),
                ("Verdict", 160), ("Distinct states", 150)]
        cols.append(("Theorem (read)", CW3 - sum(x_[1] for x_ in cols)))
        return c.table(x, y_, cols, body, size=13, anchor=f"{d['short']}-rows" if draw else None, draw=draw)

    def under(d):
        return [
            (f"Expected (`{d['rows']}`, header, quoted whole)", [q(" ".join(d["expected"]))], "teal",
             {"status": "checked"}),
            ("The constants every row runs at (row list header; results file, `Constants:`)",
             [q(d["const_note"])] + [codes(d["consts"])] +
             ([f"Config: {codes(d['cfg'])}."] if d["cfg"] else ["No `Config:` line."]) +
             [f"Results file, `Flags:` {q(d['T']['flags'])}."], "teal", {}),
            (f"Mutations of `{d['det']}.tla` no row here runs ({len(d['not_run'])} of the {len(d['det_muts'])} its "
             "own results file runs; computed)",
             [codes(d["not_run"]) + ".", "None is a hypothesis of the theorem, so `Spec => K!Spec` is proved "
              "under each; TLC has not run `Refines` under any of them."], "grey", {}),
        ]

    c.text(X0, y + 0, "", 1)
    tops = []
    for x, d in zip(XS, M):
        c.text(x, y + 16, f"`{d['mod']}.tla` · `{d['tf'][8:]}`", 15, "ink", bold=True)
    y += 30
    ths = [rows_table(x, y, d) for x, d in zip(XS, M)]
    c.close_anchor(rows_mark, X0, rows_top, WW, y + max(ths) - rows_top, "amber")
    col_h = []
    for d, th in zip(M, ths):
        hs_ = [c.card(0, 0, CW3, t, b, draw=False, size=13.5, status=k.get("status")) for t, b, _, k in under(d)]
        col_h.append((th, hs_))
    bottom = max(th + sum(hs_) + 16 * len(hs_) for th, hs_ in col_h)
    for x, d, (th, hs_) in zip(XS, M, col_h):
        yy = y + th + 16
        specs = under(d)
        for (t, b, acc, k), h_ in zip(specs, hs_):      # each card its own height: the columns end ragged
            c.card(x, yy, CW3, t, b, acc, h=h_, size=13.5, **k)
            yy += h_ + 16
    y += bottom + 14
    y += c.para(X0, y, WW, "A counterexample stops the search, so its row records no count of states. Every mutated "
                "row is a `PROPERTY` row on `Refines` under `Spec`, at the constants above; the last column is read "
                "from the proof results file's THEOREM line, and the build fails unless the COUNTEREXAMPLE rows on "
                "`Refines` are exactly the theorem's hypotheses. A COUNTEREXAMPLE is **checked**, at these "
                "constants: \"NOT PROVED: that each excluded mutation breaks the refinement, and the witness; "
                "those are TLC's\" (each proof module header).", 13.5, "muted") + 30
    for d in M:
        need(d["ph"][5].startswith("NOT PROVED: that each excluded mutation breaks the refinement, and the "
                                   "witness; those are TLC's"), d["proof"], "header: NOT PROVED does not read as drawn")

    # findings § 3's table, whole, beside the README's and the theorems
    c.text(X0, y + 16, "Findings § 3's table, whole, beside the README's (§ `OfficeRules.tla`, second table), the "
           "theorems' hypotheses and the rows", 16, "pink", bold=True)
    y += 30
    f3h, rth = F3[0][3], r_tab[3]
    tcols = [(md(rth[0]) + " (README)", 340, {"bold": True}), (md(rth[1]) + " (README)", 600),
             (md(f3h[0]) + " (findings § 3)", 150), (md(f3h[1]) + " (findings § 3)", 600),
             (md(f3h[2]) + " (findings § 3)", 540),
             ("The theorem's ASSUME (proof results file, read)", 560)]
    tcols.append(("Rows on `Refines` (TLC results file, read), and the comparison", WW - sum(x[1] for x in tcols)))
    trows = []
    for d in M:
        trows.append([md(d["readme_tab"][0]) + " ", md(d["readme_tab"][1]), md(d["f3"][0]) + " ", md(d["f3"][1]),
                      md(d["f3"][2]), ", ".join(f"`{a}`" for a in d["thm"]["assume"]),
                      f"{len(d['breaks'])} COUNTEREXAMPLE, {len(d['holds'])} HOLDS. [[blue|The four lists of "
                      "excluded mutations are the same, in order]], and § 3's last column is the HOLDS rows."])
    y += c.table(X0, y, tcols, trows, size=13.5, hsize=13, accent="pink") + 24
    row1 = [(f"Findings § 3, not as expected, {i + 1} of {len(unexpected)}", [md(u)], "pink", {"bullets": False})
            for i, u in enumerate(unexpected)]
    row1[0][1].append(f"Read: `x-sameperson` is {verdict([r for r in xd['mutated'] if r['mut'] == 'M_SAMEPERSON'][0])}"
                      f", and `Mut # \"M_SAMEPERSON\"` is a hypothesis of `{xd['thm']['name']}`. Module header: " +
                      q(xd["h_refines"]))
    row1[1][1].append("Read: `j-confirmrecheck` and `j-chiefrecheck` are [[teal|HOLDS]], and neither mutation is a "
                      f"hypothesis of `{jd['thm']['name']}`. Proof module header: " + q(jd["ph"][2]))
    row1[1][1].append("README § `OfficeRules.tla` (What it shows, first entry, drawn below) and findings § 1 "
                      "(second entry) say the same of these two: " + q(md(RECHECK_F1)) + " (findings § 1; checked "
                      "at build time).")
    row1[2][1].append(f"Read: no row of `{xd['tf'][8:]}` runs `M_PREFVRA`, which `Executive.tla`'s own results file "
                      "does run. Row list header: \"(M_PREFVRA is not run: without the acting limit the day count "
                      "is unbounded.)\" It is not a hypothesis either, so the theorem is proved under it.")
    y += row_cards(c, X0, y, WW, 24, row1, size=13.5, widths=[1010, 1560, WW - 2570 - 48]) + 24
    cd, ed = by["ConstitutionToOfficeRules"], by["ExecutiveToOfficeRules"]
    y += row_cards(c, X0, y, WW, 24, [
        ("Findings § 3, below its table", [md(F3[1][1]), md(F3[4][1]),
                                          "Read: " + ", ".join(f"{d['det']} {n(d['P']['obligations'])}" for d in M)
                                          + " obligations."], "pink", {}),
        ("What each module header says must break `Refines`, and must not (quoted)",
         [f"`{d['mod']}.tla`: {q(d['h_refines'])}" for d in (cd, jd)], "blue", {}),
        ("The diagram's own cross-reference: the rule that the President and Vice President are two persons",
         ["`Constitution.tla` and `Executive.tla` each have a mutation that lets one person be elected to both "
          "offices: `M_ONE_PERSON` and `M_SAMEPERSON`. The kernel has no such rule. `c-oneperson` is "
          "[[teal|HOLDS]] and `x-sameperson` is [[red|COUNTEREXAMPLE]] (read).",
          "`Constitution.tla`, `Convict`, as written:"] + code("\n".join(ONE_PERSON["Constitution"][2])) +
         ["`Executive.tla`, `Convict`, as written:"] + code("\n".join(ONE_PERSON["Executive"][2])) +
         ["In the first the Vice President who is the convicted is removed before succeeding; in the second "
          "`vicePresident` succeeds as it stands. No record sets the two side by side."], "grey",
         {"bullets": False}),
    ], size=13.5, widths=[700, 1100, WW - 1800 - 48]) + 50

    # ---- band 3: witnesses, and KSafety
    y = band(c, X0, y, "The witness in each mapping, and `KSafety`: checked, and not theorems of these modules",
             status="checked", extra="existential, never proved")
    wcols = [("Row", 150, {"mono": True, "bold": True}), ("Mapping", 330), ("Witness", 150),
             ("Its definition, as written", 400), ("The module header, WITNESS", 560), ("Verdict", 170),
             ("Distinct states", 160)]
    wcols.append(("Status", 2130 - sum(x[1] for x in wcols)))
    wrows = [[d["wit"]["name"], f"`{d['mod']}.tla`", f"`{d['wit']['prop']}`", "\n".join(code(d["defs"][WITNESS][0])),
              q(d["h_witness"]), verdict(d["wit"]), n(d["wit"]["states"]), "checked: violated, as required"]
             for d in M]
    wh = c.table(X0, y, wcols, wrows, size=13, anchor="witnesses", accent="green")
    wx = X0 + 2130 + 24
    wspecs = [
        ("What the witness shows", [
            "`NeverMoves` says every step leaves the kernel's five variables, as mapped, unchanged. Its violation "
            "shows that some step of the detailed module changes the kernel's state, so `Refines` does not hold "
            "merely because every step is a stutter of the kernel's.",
            "\"**Witnesses and counterexamples** are existential, and stay with TLC.\" (README § What is not proved)"],
         "green", {"status": "checked"}),
        ("`KSafety == K!Safety`", [
            "Module headers: " + q(cd["h_ksafety"]) + " Each `…-ksafety` row is an INVARIANT row and "
            "[[teal|HOLDS]], at " + ", ".join(n(d["unmut"][1]["states"]) for d in M) + " distinct states.",
            "[[amber|Checked, not proved here]]: each proof results file has one theorem, `Spec => K!Spec`, and "
            "none that states `KSafety`. The kernel's own safety theorems are " + on("B9", "B9", "theorems")
            + "'s."], "amber", {"status": "notproved"}),
    ]
    need(all(d["h_ksafety"] == cd["h_ksafety"] for d in M), cd["spec"], "the three headers' KSafety entries differ")
    need("**Witnesses and counterexamples** are existential, and stay with TLC." in join(C.read("README.md").splitlines()),
         "README.md", "§ What is not proved: the sentence on witnesses moved")
    cwid = (X1 - wx - 24) / 2
    wch = max(wh, max(c.card(0, 0, cwid, t, b, draw=False, size=13.5, status=k.get("status"))
                      for t, b, _, k in wspecs))
    for i, (t, b, acc, k) in enumerate(wspecs):
        c.card(wx + i * (cwid + 24), y, cwid, t, b, acc, h=wch, size=13.5, **k)
    y += wch + 50

    # ---- band 4: the theorems
    y = band(c, X0, y, "The three theorems, side by side: `Spec => K!Spec`, each under the mutations TLC shows "
             "break it", status="proved", extra=f"{n(tot_obl)} obligations")
    pcols = [("Theorem", 380, {"mono": True, "bold": True}), ("Proof module", 380),
             ("ASSUME (read)", 660, {"mono": True}), ("PROVE (read)", 180, {"mono": True}),
             ("Obligations, all proved", 130), ("Lemmas (read)", 640), ("Extends and cites (read)", 400),
             ("Flip tests (findings § 1)", 180)]
    pcols.append(("Prover and date (read)", WW - sum(x[1] for x in pcols)))
    prows = []
    for d in M:
        P = d["P"]
        prows.append([d["thm"]["name"], f"`{d['mod']}_proof.tla`", ", ".join(d["thm"]["assume"]), d["thm"]["prove"],
                      n(P["obligations"]), f"{len(P['lemmas'])}: " + codes(P["lemmas"]),
                      f"`{PROOF_EXTENDS[d['mod']]}`", d["f1"][3],
                      f"{P['date']} · {P['prover'].split(' sha256')[0]}"])
    y += c.table(X0, y, pcols, prows, size=13, anchor="theorems", accent="blue") + 24
    y += row_cards(c, X0, y, WW, GAP3, [
        (f"`{d['mod']}_proof.tla`, header (quoted, every paragraph)", [q(p_) for p_ in d["ph"]], "blue",
         {"status": "proved", "anchor": f"{d['short']}-proof"}) for d in M], size=13.5) + 24
    c.text(X0, y + 16, "`HoldsIs` and `PendingIs`: what the members of the mapped sets are, pair by pair; each "
           "statement as its proof module writes it (proved; every step cites these and never expands the sets)",
           16, "blue", bold=True)
    y += 30
    lcols = [("Lemma", 150, {"bold": True})] + [(f"`{d['mod']}_proof.tla`", (WW - 150) / 3) for d in M]
    lrows = [[f"`{nm}` "] + ["\n".join(code(d["lemmas"][nm])) for d in M] for nm in ("HoldsIs", "PendingIs")]
    y += c.table(X0, y, lcols, lrows, size=13, accent="blue") + 16
    y += c.para(X0, y, WW, "Findings § 6: " + q(md(F6[5][1][1])) + " Each module also proves `HoldsIsNext` and "
                "`PendingIsNext`, the same statements of the primed sets (in each LEMMAS line, read).", 13.5,
                "muted") + 50
    for d in M:
        need("HoldsIsNext" in d["P"]["lemmas"] and "PendingIsNext" in d["P"]["lemmas"], d["pf"],
             "no HoldsIsNext or PendingIsNext")

    # ---- band 5: where the modules differ
    y = band(c, X0, y, "Where the modules differ (findings § 4, its table whole), and what the README says the "
             "refinements show", accent="pink")
    dcols = [(md(F4[0][3][0]) or "(findings § 4)", 300, {"bold": True}), (md(F4[0][3][1]), 470),
             (md(F4[0][3][2]), 560), (md(F4[0][3][3]), 620), (md(F4[0][3][4]), 470)]
    dw = sum(x[1] for x in dcols)
    dh_ = c.table(X0, y, dcols, [[md(x) + (" " if i in (1, 2, 3) else "") for i, x in enumerate(r)]
                                 for r in F4[0][2]], size=13.5, accent="pink")
    dx = X0 + dw + 24
    dspec = ("Findings § 4, below its table (quoted)", [md(F4[1][1]), md(F4[2][1])] + [md(x) for x in F4[3][1]],
             "pink", {})
    dch = max(dh_, c.card(0, 0, X1 - dx, dspec[0], dspec[1], draw=False, size=13.5))
    c.card(dx, y, X1 - dx, dspec[0], dspec[1], "pink", h=dch, size=13.5)
    y += dch + 24
    y += row_cards(c, X0, y, WW, 24, [
        (f"README § `OfficeRules.tla`, What it shows, {i + 1} of {len(r_shows)}", [md(b)], "pink",
         {"bullets": False}) for i, b in enumerate(r_shows)], size=13.5,
        widths=[1000, 900, 820, WW - 2720 - 72]) + 16
    y += c.para(X0, y, WW, "README § `OfficeRules.tla` opens: " + q(md(r_open)) + " The four cells of § 4's table "
                "on the kernel are the kernel's own (" + on("B9", "B9") + "); `NeverTwoOffices` is its witness, "
                "not these modules'.", 13.5, "muted") + 50

    # ---- band 6: what the prover caught
    y = band(c, X0, y, "What the prover caught (findings § 6): a fault in a mapping that all "
             f"{jd['T']['total']} of its TLC rows passed", accent="pink")
    y += row_cards(c, X0, y, WW, 24, [
        ("As first written (findings § 6, quoted)", [md(F6[0][1])] + code("\n".join(F6[1][1])) + [md(F6[2][1])],
         "red", {"bullets": False}),
        ("As `JudiciaryToOfficeRules.tla` writes it now (read)",
         [f"The comment above it: {q(jd['defs']['holdsBar'][1])}"] + code(now) +
         ["It is the first definition with one pair of parentheses added, and nothing else (checked at build "
          "time).",
          f"The results file has {jd['T']['total']} rows, all as expected; `HoldsIs` in the proof module states "
          "`holdsBar = A \\cup B` as a step of its own (read).",
          "The rows are **checked**; that the definition means what the header says is what the proof "
          "**proved**."], "teal", {"bullets": False}),
        ("Why the rows could not see it (findings § 6, quoted)", [md(F6[3][1])], "pink", {"bullets": False}),
        ("Other things the proofs needed (findings § 6, quoted)", [md(F6[4][1])] + [md(x) for x in F6[5][1]],
         "pink", {}),
    ], size=13.5, widths=[820, 820, 440, WW - 2080 - 72]) + 50

    # ---- band 7: what is not here
    y = band(c, X0, y, "What is not here (findings § 7, every entry)", accent="red")
    nh = F7[0][1]
    y += row_cards(c, X0, y, WW, 20, [
        (f"Findings § 7, {i + 1} of {len(nh)}", [md(b)],
         "red" if i < 2 else "grey", {"bullets": False, "status": "notwritten" if i < 2 else None})
        for i, b in enumerate(nh)], size=13.5, widths=[760, 680, 500, 460, 270, WW - 2670 - 100]) + 10
    return c
