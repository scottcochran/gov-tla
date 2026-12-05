"""C2 — SenateRulesToConstitution.tla: SenateRules.tla read as Constitution.tla, a refinement mapping.

The mapping as a picture (SenateRules.tla's constants and variables on the left, Constitution.tla's on the right,
one arrow for each line of the WITH clause), the README's step table and property table whole beside the module
header, the findings doc's tables whole, every case of the proof's StepRefines, every TLC row with its verdict and
count read from the named results file, the witnesses, the theorems with their hypotheses read from the proof
results file, the finding (a refinement into a module that does not record a vote says nothing about the vote),
what the proof needed, and what is not shown.

Build-time reads and checks (each raises corpus.CorpusError, so the generator prints ERROR):
  - corpus.RESULTS["SenateRulesToConstitution"]: both files parse; every row is as expected; none is sampled;
  - the README mapping table's row for this module (reads, as, rows, witnesses, obligations) equals what is read
    from the results files, and the findings doc's opening counts and digest prefixes are the files';
  - every digest on the results files' Modules: and Rows: lines equals the file in the tree now, and the proof
    results file names the TLC results file by its current sha256;
  - the WITH clause of `C == INSTANCE Constitution WITH` is WITH, line for line; its targets are every constant and
    every variable Constitution.tla declares, in declared order; every variable but those in MOVES is given the
    value Constitution.tla's Init gives it, under the substitution of the constants; the names of this module and
    of SenateRules.tla that the right-hand sides read are READS, and those no line reads are UNREAD;
  - README § SenateRulesToConstitution.tla has the blocks README_SHAPE records; the module header and the proof
    header have the paragraphs HEADER_SHAPE and PROOF_HEADER_SHAPE record; the findings doc has the sections
    FINDINGS_SECTIONS and, in those drawn, the blocks FINDINGS_SHAPE records, and it ends with the one paragraph
    CORRECTED opens;
  - the README's step table is the module header's in its first row; in its row for Pass the README's cell is
    README_PASS and the header's is HEADER_PASS, both opening with STEP_PASS, and the findings doc's is
    STEP_PASS_PROOF, the step lemma PassRefines proves; the cases of StepRefines are STEP_CASES and its actions
    are the actions of SenateRules.tla's Next;
  - the row list's sections are ROW_SECTIONS, its rows are the results file's in order, the mutations are MUTS
    (SenateRules.tla's Muts) and the properties PROPS; the COUNTEREXAMPLEs among the property rows are exactly
    FAILS; the README property table's third column is README_UNDER and equals the rows' verdicts under
    M_NO_MAJORITY; the witnesses are all violated;
  - the theorems' hypotheses are THEOREM_HYPS, in the proof results file, in the proof module and in the proof
    header's list; the lemmas and theorems that assume the guard are NEEDS_GUARD;
  - Constitution.tla's named ASSUMEs are ASSUMPTIONS, each proved here as the lemma C<name>, and the README, the
    proof header and the findings doc count them alike; PassChamber names its count in its guard alone.
A record that differs from another is drawn red, not failed; at e94281c none drawn here does.
"""
import re

from lib import Canvas, STATUS, text_width, STATE_COMPOSITION, linked, poster_link, wrap
import corpus as C

ID, SLUG = "C2", "senate-to-constitution"

W = 3200
S = 14
MOD = "SenateRulesToConstitution"
SPEC = "specs/SenateRulesToConstitution.tla"
PROOF = "specs/SenateRulesToConstitution_proof.tla"
ROWS = "rows/SenateRulesToConstitution-rows.txt"
SEN = "specs/SenateRules.tla"
CON = "specs/Constitution.tla"
FIND = "docs/SENATE-REFINEMENT-FINDINGS-2026.12.04.md"
NBSP = " "

# What the records are expected to say. Each is compared with them at build time.
WITH = [  # the WITH clause, line for line: (Constitution.tla's name, what it is given as)
    ("Mut", '"none"'), ("Persons", "Senators"), ("House", "{}"), ("Senate", "Senators"), ("Eligible", "{}"),
    ("States", "{}"), ("Bills", "SenateBills"), ("RevenueBills", "{}"), ("Offices", "{}"), ("Amendments", "{}"),
    ("SuffrageAmendments", "{}"), ("NoOne", "NoOne"),
    ("bill", "billBar"), ("inSession", "TRUE"), ("president", "NoOne"), ("vicePresident", "NoOne"),
    ("terms", "[p \\in Senators |-> 0]"), ("vpNominee", "NoOne"), ("officer", "[o \\in {} |-> NoOne]"),
    ("nominee", "[o \\in {} |-> NoOne]"), ("recess", "[o \\in {} |-> FALSE]"), ("impeached", "{}"),
    ("disqualified", "{}"),
    ("amend", '[a \\in {} |-> [status |-> "None", route |-> "None", ratifications |-> 0]]'),
    ("shortOverride", "FALSE"), ("tenDayBreach", "FALSE"), ("shortConviction", "FALSE"),
    ("vpWithoutHouse", "FALSE"), ("recessWhileSitting", "FALSE"),
]
MOVES = ["bill"]                    # the variables not given the value Constitution.tla's Init gives them
READS = ["Senators", "NoOne", "billBar", "SenateBills"]     # names the right-hand sides read; the picture's lanes
READ_STATE = ["Senators", "Legislation", "Reconciliations", "stage"]    # SenateRules.tla's names they reach
UNREAD = ["Mut", "Nominations", "support", "cloture", "changedBy", "shortCloture", "debateCut", "minorityPassage",
          "shortRulesChange"]       # SenateRules.tla's constants and variables no line of the substitution reads
README_HEAD = "### `SenateRulesToConstitution.tla` — the Senate's rules read as Article I §7"
README_SHAPE = [
    ("p", "A refinement mapping, and the first"), ("p", "Constitution's Senate is the Senators"),
    ("table", "| Step in `SenateRules.tla` | Step in `Constitution.tla` |"),
    ("table", "| Property | Says | Under `M_NO_MAJORITY` |"), ("p", "What it shows:"),
    ("ul", "**The refinement does not notice"), ("p", "The proof ("), ("p", "Not shown:"),
]
HEADER_SHAPE = ["SenateRules.tla read as Constitution.tla", "THE MAPPING.", "Proceed(m, n), m a bill",
                "PROPERTIES", "WITNESSES, each to be VIOLATED", "NOT SHOWN.", "CONSTANT added:"]
NOT_SHOWN = ["Nominations.", "The House.", "Constitution's mutations.", "Liveness."]
PROOF_HEADER_SHAPE = ["TLAPS proofs for SenateRulesToConstitution.tla.", "THEOREMS", "The first holds with",
                      "THE INSTANCE'S ASSUMPTIONS.", "THE INSTANCE'S FINITESETS.", "ASSUMPTIONS used:",
                      "NOT PROVED:", "CHECK:"]
FINDINGS_SECTIONS = ["1. Summary", "2. The mapping", "3. A refinement that survives its mutation",
                     "4. The majority at passage is a second check", "5. What is not mapped",
                     "6. What the proof needed", "7. What was not checked", "Appendix. Reproducing"]
FINDINGS_SHAPE = {
    "2. The mapping": [("table", "| `Constitution.tla` | Given as |"),
                       ("table", "| Step here | Step there | Lemma |"), ("p", "A bill never leaves")],
    "3. A refinement that survives its mutation": [
        ("p", "`Constitution.tla`'s `Next` has"), ("code", "\\E c \\in Chambers"),
        ("p", "and `PassChamber` writes nothing"), ("table", "| Row | Mutation | Property | Verdict |"),
        ("p", "The theorem `SenateRefinesConstitution`"), ("p", "**For the later steps.**")],
    "4. The majority at passage is a second check": [
        ("p", "The row `n-nomaj`"), ("p", "A nomination reaches"), ("ul", "`ConfirmIsConsentVoteHolds` is proved"),
        ("p", "This is a fact about")],
    "5. What is not mapped": [("ul", "**Nominations.**")],
    "6. What the proof needed": [("ol", "**The instance has its own"), ("p", "The prover gate")],
    "7. What was not checked": [("ul", "Constants other than")],
}
# The row for Pass(m), m a bill, in three records: the README's cell and the module header's entry, whole, which
# both open with STEP_PASS; and the findings doc's cell, which is the step lemma PassRefines proves.
STEP_PASS = 'PassChamber(m, "Senate", n)'
STEP_PASS_PROOF = 'PassChamber(m, "Senate", N)'
README_PASS = ('`PassChamber(m, "Senate", n)` for some count `n`: the refinement fixes none. That `n` is '
               '`support[m]` is `PassIsPassChamber`, below')
HEADER_PASS = ('PassChamber(m, "Senate", n) for some n: the refinement fixes no count. That n is support[m] is '
               'PassIsPassChamber, below, and needs the majority guard')
CORRECTED = "**Corrected 2026.12.05**: §7's entry on posters."     # how the findings doc's closing note opens
POSTERS = "No poster drew it when this was written; C2 does since."    # findings doc § 7, in its third point
STEP_CASES = [  # the cases of StepRefines: (the step of SenateRules.tla's Next, the lemma its proof cites)
    ("UNCHANGED vars", "SameBillsStutter"), ("Proceed", "ProceedRefines"), ("InvokeCloture", "SameBillsStutter"),
    ("DebateExpires", "SameBillsStutter"), ("Pass", "PassRefines"), ("Reject", "SameBillsStutter"),
    ("Nuclear", "SameBillsStutter"), ("AmendRule", "SameBillsStutter"),
]
ROW_SECTIONS = [
    "the refinement: holds under every mutation",
    "the step with its witness: M_NO_MAJORITY breaks it",
    "with no reconciliation bill, M_NO_MAJORITY removes nothing: every other debate ends by cloture",
    "a confirmation has the vote Consent requires, under every mutation: cloture already took a majority",
    "witnesses: each must be violated",
]
MUTS = ["none", "M_PREVIOUS_QUESTION", "M_TIME_LIMIT", "M_NO_MAJORITY", "M_CONSTITUTIONAL_OPTION"]
PROPS = ["Refines", "PassIsPassChamber", "ConfirmIsConsentVote"]
GUARD_MUT = "M_NO_MAJORITY"
GUARD_HYP = 'Mut # "M_NO_MAJORITY"'
FAILS = [("PassIsPassChamber", "M_NO_MAJORITY", [])]     # (property, mutation, constants on the row)
NOREC = "p-nomaj-norec"             # the one row with constants of its own
README_UNDER = {"Refines": "holds", "PassIsPassChamber": "fails", "ConfirmIsConsentVote": "holds"}
VERDICT_WORD = {"holds": "HOLDS", "fails": "COUNTEREXAMPLE"}
WITNESSES = ["NeverIntroduced", "NeverSenatePassed", "NeverMoves"]
THEOREM_HYPS = {"SenateRefinesConstitution": [], "PassIsPassChamberHolds": [GUARD_HYP],
                "ConfirmIsConsentVoteHolds": []}
THEOREM_OF = {"Refines": "SenateRefinesConstitution", "PassIsPassChamber": "PassIsPassChamberHolds",
              "ConfirmIsConsentVote": "ConfirmIsConsentVoteHolds"}
NEEDS_GUARD = ["NextPassIsPassChamber", "PassIsPassChamberHolds"]   # those that assume Mut # "M_NO_MAJORITY"
ASSUMPTIONS = ["MutKnown", "CongressPersons", "OneChamberEach", "EligiblePersons", "RevenueAreBills",
               "SuffrageAreAmendments", "NoOneIsNoPerson", "FiniteBodies"]      # Constitution.tla's named ASSUMEs
BRIDGE = ["CCardinality", "CIsFiniteSet"]
NEXT_LINE = "\\E c \\in Chambers : \\E n \\in VotesIn(c) : PassChamber(b, c, n)"
PROMISE = "every Pass here is a PassChamber for the Senate there"
_WORDS = {"three": 3, "eight": 8, "sixteen": 16}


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
    """A record's prose as the library's rich text: *italics* are set plain, and a link is its text."""
    s = re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", s)
    return re.sub(r"(?<!\*)\*([^*`]+)\*(?!\*)", r"\1", s)


def join(parts):
    return re.sub(r"\s+", " ", " ".join(p.strip() for p in parts)).strip()


def q(s):
    return "\"" + s + "\""


def code(text):
    """A definition as written, one code run a line; its spaces are kept (no-break), so its indentation is."""
    return [f"`{ln.replace(' ', NBSP)}`" for ln in text.split("\n")]


def codes(s):
    return re.findall(r"`([^`]+)`", s)


def verdict(r):
    return f"[[{'teal' if r['verdict'] == 'HOLDS' else 'red'}|{r['verdict']}]]"


def b6(anchor, text):
    return linked(poster_link("B6", anchor), text)


# ---------------------------------------------------------------------------------------------- markdown records
def md_blocks(lines, rel, where):
    """Markdown lines as blocks: ("p", text), ("table", header, rows), ("ul", [items]), ("ol", [items]) or
    ("code", text). Rules ('---') are skipped."""
    blocks, cur, fence = [], [], None
    for ln in list(lines) + [""]:
        if fence is not None:
            if ln.startswith("```"):
                blocks.append(("code", "\n".join(fence)))
                fence = None
            else:
                fence.append(ln)
            continue
        if ln.startswith("```"):
            need(not cur, rel, f"{where}: a code fence inside a block")
            fence = []
            continue
        if ln.strip() and ln.strip() != "---":
            cur.append(ln)
            continue
        if not cur:
            continue
        if cur[0].startswith("|"):
            need(len(cur) > 2 and cur[1].startswith("|---"), rel, f"{where}: table {cur[0]!r} has no rule or no row")
            ncols = cur[0].count("|") - 1
            rows = [[x.strip() for x in r.strip().strip("|").split("|")] for r in cur[2:]]
            need(all(len(r) == ncols for r in rows), rel, f"{where}: a row of {cur[0]!r} has not {ncols} cells")
            blocks.append(("table", cur[0], rows))
        elif re.match(r"(- |\d+\. )", cur[0]):
            kind = "ul" if cur[0].startswith("- ") else "ol"
            items = []
            for r in cur:
                m = re.match(r"(- |\d+\. )(.*)", r)
                if m and (kind == "ol") == m.group(1)[0].isdigit():
                    items.append([m.group(2)])
                else:
                    need(r.startswith("  "), rel, f"{where}: list line not indented: {r!r}")
                    items[-1].append(r)
            blocks.append((kind, [join(x) for x in items]))
        else:
            blocks.append(("p", join(cur)))
        cur = []
    need(fence is None, rel, f"{where}: a code fence is not closed")
    return blocks


def shaped(blocks, shape, rel, where):
    need(len(blocks) == len(shape), rel, f"{where} has {len(blocks)} blocks, the diagram expects {len(shape)}")
    for b, (kind, start) in zip(blocks, shape):
        first = b[1][0] if kind in ("ul", "ol") else b[1]
        need(b[0] == kind and first.startswith(start), rel,
             f"{where}: expected a {kind} starting {start!r}, found a {b[0]} starting {first[:40]!r}")
    return blocks


def readme_blocks():
    lines = C.read("README.md").splitlines()
    need(README_HEAD in lines, "README.md", f"no heading {README_HEAD!r}")
    i = lines.index(README_HEAD)
    j = next((k for k in range(i + 1, len(lines)) if lines[k].startswith(("## ", "### "))), None)
    need(j, "README.md", f"§ {MOD}.tla has no end")
    return shaped(md_blocks(lines[i + 1:j], "README.md", f"§ {MOD}.tla"), README_SHAPE, "README.md", f"§ {MOD}.tla")


def findings():
    """The findings doc: its opening (the text above § 1) and, for each section drawn, its blocks."""
    lines = C.read(FIND).splitlines()
    secs, head = [], []
    for ln in lines:
        if ln.startswith("## "):
            secs.append((ln[3:].strip(), []))
        elif secs:
            secs[-1][1].append(ln)
        else:
            head.append(ln)
    need([s for s, _ in secs] == FINDINGS_SECTIONS, FIND, f"its sections are {[s for s, _ in secs]}")
    out = {}
    for name, body in secs:
        if name in FINDINGS_SHAPE:
            out[name[0]] = shaped(md_blocks(body, FIND, f"§ {name}"), FINDINGS_SHAPE[name], FIND, f"§ {name}")
    last = md_blocks(secs[-1][1], FIND, f"§ {secs[-1][0]}")
    notes = [b for b in last if b[0] == "p" and "Corrected" in b[1]]
    need(len(notes) == 1 and last[-1] is notes[0] and notes[0][1].startswith(CORRECTED)
         and sum(ln.startswith("**Corrected") for ln in lines) == 1, FIND,
         f"it does not end with one closing note, the paragraph that opens {CORRECTED!r}")
    out["corrected"] = notes[0][1]
    return join(head), out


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
             f"header: expected a paragraph starting {start!r}, found {join(lines)[:40]!r}")
    return paras


def entries(lines, rel, pat=r"^   (\w+)\s{2,}(\S.*)$"):
    """A header paragraph's lead lines and its entries: a name three spaces in, two or more spaces, its text, and
    continuation lines indented further. Returns (lead, [(name, text)])."""
    lead, out = [], []
    for ln in lines:
        m = re.match(pat, ln)
        if m:
            out.append([m.group(1), [m.group(2)]])
        elif out:
            need(re.match(r"^\s{6,}\S", ln), rel, f"header: a line is neither an entry nor its continuation: {ln!r}")
            out[-1][1].append(ln)
        else:
            lead.append(ln)
    return join(lead), [(a, join(b)) for a, b in out]


_DEFLINE = re.compile(r"^([A-Za-z]\w*)(?:\([^)]*\))?\s*==")


def definitions(rel):
    """Every top-level definition of a module's body: name -> (its text as written, to the next definition or
    blank line, and the '\\*' comment that opens its block)."""
    lines = C.read(rel).splitlines()
    out = {}
    for i, ln in enumerate(lines):
        m = _DEFLINE.match(ln)
        if not m:
            continue
        j = i + 1
        while j < len(lines) and lines[j].strip() and not _DEFLINE.match(lines[j]) \
                and not lines[j].startswith(("THEOREM", "LEMMA", "ASSUME", "----", "====")):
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


def declared(rel, kw):
    """The names a CONSTANT(S) or VARIABLES block declares, in order, each with its '\\*' comment (continued on
    the lines below it). '(* ... *)' lines inside the block are group labels and are left out."""
    lines = C.read(rel).splitlines()
    starts = [i for i, ln in enumerate(lines) if re.match(rf"^{kw}S?\b", ln)]
    need(len(starts) == 1, rel, f"not exactly one {kw} block")
    i = starts[0]
    body = [lines[i][len(lines[i].split()[0]):]]
    i += 1
    while i < len(lines) and lines[i].startswith(" ") and lines[i].strip():
        body.append(lines[i])
        i += 1
    out = []
    for ln in body:
        s = ln.strip()
        if not s or re.fullmatch(r"\(\*.*\*\)", s):
            continue
        m = re.fullmatch(r"(\w+),?\s*(?:\\\*\s*(.*))?", s)
        if m:
            out.append([m.group(1), [m.group(2) or ""]])
        else:
            need(s.startswith("\\*") and out, rel, f"{kw} block: line does not parse: {ln!r}")
            out[-1][1].append(s[2:])
    need(out, rel, f"the {kw} block declares nothing")
    return [(a, join(b)) for a, b in out]


def with_clause():
    """The WITH clause of `C == INSTANCE Constitution WITH`, line for line: [(name, right-hand side)]. A
    right-hand side that runs over two lines is joined."""
    lines = C.read(SPEC).splitlines()
    need("C == INSTANCE Constitution WITH" in lines, SPEC, "no line 'C == INSTANCE Constitution WITH'")
    i = lines.index("C == INSTANCE Constitution WITH") + 1
    out = []
    while i < len(lines) and lines[i].strip():
        m = re.match(r"^\s+(\w+)\s+<-\s+(\S.*)$", lines[i])
        if m:
            out.append([m.group(1), [m.group(2)]])
        else:
            need(out and lines[i].startswith(" "), SPEC, f"WITH clause: line does not parse: {lines[i]!r}")
            out[-1][1].append(lines[i])
        i += 1
    need(out and all(join(b).endswith(",") for _, b in out[:-1]) and not join(out[-1][1]).endswith(","), SPEC,
         "WITH clause: an entry does not end with a comma, or the last one does")
    return [(a, join(b).rstrip(",")) for a, b in out]


def substitute(text, given):
    """`text` with each name in `given` replaced by what it is given as, outside string literals, in one pass."""
    parts = re.split(r'("[^"]*")', text)
    pat = re.compile(r"\b(" + "|".join(sorted(map(re.escape, given), key=len, reverse=True)) + r")\b")
    return "".join(p if p.startswith('"') else pat.sub(lambda m: given[m.group(1)], p) for p in parts)


def idents(text):
    return set(re.findall(r"[A-Za-z_]\w*", re.sub(r'"[^"]*"', "", text)))


def read_mapping():
    """The substitution, and what the diagram says of it, each compared with the modules."""
    got = with_clause()
    need([list(x) for x in got] == [list(x) for x in WITH], SPEC,
         "the WITH clause is not the one the diagram draws, line for line: " +
         str([g for g, w_ in zip(got, WITH) if tuple(g) != tuple(w_)][:2]) + f" ({len(got)} lines, {len(WITH)} drawn)")
    cconst, cvar = declared(CON, "CONSTANT"), declared(CON, "VARIABLE")
    sconst, svar = declared(SEN, "CONSTANT"), declared(SEN, "VARIABLE")
    mconst = declared(SPEC, "CONSTANT")
    need([a for a, _ in mconst] == ["NoOne"], SPEC, "the module's own constants are not NoOne alone")
    need([a for a, _ in got] == [a for a, _ in cconst] + [a for a, _ in cvar], SPEC,
         "the WITH clause does not name every constant and then every variable Constitution.tla declares, in order")
    given = dict(got)
    defs, cdefs = definitions(SPEC), definitions(CON)
    # the variables held at the value Constitution.tla's Init gives them, under the substitution of the constants
    init = cdefs["Init"][0].split("\n")
    need(init[0].strip() == "Init ==", CON, "Init is not a list of conjuncts")
    conj = []
    for ln in init[1:]:
        if ln.startswith("  /\\ "):
            conj.append(ln[5:])
        else:
            conj[-1] += " " + ln.strip()
    initv = {}
    for cj in conj:
        name, sep, val = cj.partition(" = ")
        need(sep and name not in initv, CON, f"Init: conjunct does not parse: {cj!r}")
        initv[name] = join([val])
    need(list(initv) == [a for a, _ in cvar], CON, "Init does not give every variable a value, in declared order")
    cgiven = {a: given[a] for a, _ in cconst}
    held = [v for v, _ in cvar if join([substitute(initv[v], cgiven)]) == join([given[v]])]
    moves = [v for v, _ in cvar if v not in held]
    need(moves == MOVES, SPEC, f"the variables not given Init's value under the substitution are {moves}, not {MOVES}")
    # what the right-hand sides read
    own = {"NoOne": None, "SenateBills": defs["SenateBills"][0], "billBar": defs["billBar"][0],
           "BillAs": defs["BillAs"][0]}
    state = [a for a, _ in sconst + svar]
    direct = {a: sorted(idents(e) & (set(own) | set(state))) for a, e in got}
    reads = [x for x in READS if any(x in v for v in direct.values())]
    need(set().union(*direct.values()) == set(READS) and reads == READS, SPEC,
         f"the names the WITH clause's right-hand sides read are {sorted(set().union(*direct.values()))}, not {READS}")

    def reach(name, seen):
        for x in idents(own[name].split("==", 1)[1]) if own.get(name) else ():
            if x in own and x not in seen:
                seen.add(x)
                reach(x, seen)
            elif x in state:
                seen.add(x)
        return seen
    reached = set()
    for x in READS:
        reached |= ({x} if x in state else reach(x, set()))
    reached &= set(state)
    need(sorted(reached) == sorted(READ_STATE) and [x for x in state if x not in reached] == UNREAD, SPEC,
         f"the names of SenateRules.tla the substitution reaches are {sorted(reached)}; those it does not are "
         f"{[x for x in state if x not in reached]}; the diagram draws {READ_STATE} and {UNREAD}")
    need(re.search(r"^EXTENDS SenateRules$", C.read(SPEC), re.M), SPEC, "does not read 'EXTENDS SenateRules'")
    need(re.search(r"^ASSUME NoOneIsNoSenator == NoOne \\notin Senators$", C.read(SPEC), re.M), SPEC,
         "no ASSUME NoOneIsNoSenator of the shape drawn")
    return dict(got=got, cconst=cconst, cvar=cvar, sconst=sconst, svar=svar, mconst=mconst, held=held, direct=direct,
                defs=defs, cdefs=cdefs, given=given, cgiven=cgiven)


def chunks(rel):
    """Every LEMMA and THEOREM of a proof module: name -> (its text, to the next LEMMA, THEOREM or rule, and the
    '\\*' comment directly above it)."""
    lines = C.read(rel).splitlines()
    out = {}
    for i, ln in enumerate(lines):
        m = re.match(r"^(?:LEMMA|THEOREM) (\w+) ==", ln)
        if not m:
            continue
        j = i + 1
        while j < len(lines) and not lines[j].startswith(("LEMMA ", "THEOREM ", "----", "====")):
            j += 1
        k = i
        while k > 0 and lines[k - 1].startswith("\\*"):
            k -= 1
        body = lines[i:j]
        while body and (not body[-1].strip() or body[-1].startswith("\\*")):
            body.pop()
        need(m.group(1) not in out, rel, f"{m.group(1)} is stated twice")
        out[m.group(1)] = ("\n".join(body), join(x[2:] for x in lines[k:i]))
    return out


def read_rows(T, tf):
    """The row list's sections; every results row is given its section (band)."""
    sections = []
    for ln in C.read(ROWS).splitlines():
        if ln.startswith("# --- "):
            sections.append((ln[6:].strip(), []))
            continue
        if not ln.strip() or ln.startswith("#"):
            continue
        f = ln.split()
        need(len(f) >= 6 and sections, ROWS, f"row does not parse, or is in no section: {ln[:60]!r}")
        sections[-1][1].append(f)
    need([s for s, _ in sections] == ROW_SECTIONS, ROWS,
         f"the sections are {[s for s, _ in sections]}, the diagram draws {ROW_SECTIONS}")
    flat = [(b, f) for b, (_, fs) in enumerate(sections) for f in fs]
    need([f[0] for _, f in flat] == [r["name"] for r in T["rows"]], tf, "its rows are not the row list's, in order")
    for (b, f), r in zip(flat, T["rows"]):
        r["band"] = b
        need(f[1] == r["mut"] and f[2] == r["spec"] == "Spec" and f[4] == r["prop"] and f[5] == r["verdict"]
             and f[6:] == r["overrides"] and (f[3] == "INVARIANT") == (r["kind"] == "INVARIANT"), tf,
             f"{r['name']}: the row is not the row list's, or its verdict is not the one expected there")
    return sections


def read_all():
    tf, pf = C.RESULTS[MOD]
    t, p = C.tlc_results(tf), C.proof_results(pf)
    need(t["as_expected"] == t["total"] and not t["not"] and not t["error"] and all(r["ok"] for r in t["rows"]),
         tf, "not every row is as expected")
    need(not any(r["sampled"] or r["kind"] == "SIMULATE" for r in t["rows"]), tf,
         "a sampled row: this diagram draws none")
    for res, rel in ((t, tf), (p, pf)):
        for f, digest in res["modules"].items():
            need(C.sha256(f"specs/{f}") == digest, rel, f"{f} has moved since it was checked")
    need(set(t["modules"]) == {"SenateRules.tla", "Constitution.tla", f"{MOD}.tla"}, tf,
         "its Modules: line names other modules")
    need(set(p["modules"]) == set(t["modules"]) | {"SenateRules_proof.tla", f"{MOD}_proof.tla"}, pf,
         "its Modules: line names other modules")
    need(C.sha256(t["rows_file"]) == t["rows_sha"] and t["rows_file"] == ROWS, tf, "the row list has moved")
    need(p["tlc_file"] == tf and C.sha256(tf) == p["tlc_sha"], pf, f"does not name {tf} at its current digest")
    need(p["module"] == MOD, pf, f"is not {MOD}_proof's")
    mp = C.readme_mappings()[MOD]
    read = dict(rows=t["total"], witnesses=len(C.witnesses(t)), obligations=p["obligations"])
    for k, v in read.items():
        need(mp[k] == v, "README.md", f"mapping table: {MOD} {k} is {mp[k]}, the results files give {v}")
    need(mp["reads"] == "`SenateRules.tla`" and mp["as_"] == "`Constitution.tla`", "README.md",
         f"mapping table: {MOD} reads {mp['reads']} as {mp['as_']}")
    return tf, pf, t, p, mp


# ---------------------------------------------------------------------------------------------- the picture
def draw_mapping(c, X0, y, WW, M):
    """SenateRules.tla's constants and variables on the left, what this module defines over them, and one arrow for
    each line of the WITH clause into Constitution.tla's constants and variables on the right. Returns the height."""
    top = y + 12
    xA, wA = X0 + 30, 560
    xB, wB = xA + wA + 80, 600
    lane = {name: xB + wB + 30 + 30 * i for i, name in enumerate(READS)}
    xC, wC = xB + wB + 154, 630
    xD, wD = xC + wC + 70, 260
    xP = xD + wD + 12
    xK = xP + 86
    wK = X0 + WW - 24 - xK
    mark = c.open_anchor("mapping", explicit=True)
    mark_at = len(c.out)
    yh = top + 46
    c.text(xA, yh, "`SenateRules.tla`: its constants and variables, as declared", 15, "teal", bold=True)
    c.text(xB, yh, "Defined in this module over them", 15, "teal", bold=True)
    c.text(xC, yh, "Given as: the right-hand side, as written", 15, "ink", bold=True)
    c.text(xD, yh, "`Constitution.tla`'s name, and its declaration's comment there", 15, "blue", bold=True)
    src = {}

    def left(name, com, yy, kind):
        acc = {"read": "teal", "unread": "grey", "support": "red"}[kind]
        c.rect(xA, yy, wA, 34, acc, dash="5 4" if kind == "unread" else None)
        c.text(xA + 12, yy + 22, f"`{name}`", 13.5, acc, bold=True)
        if com:
            c.text(xA + 12 + text_width(f"`{name}`", 13.5, True) + 14, yy + 22, com, 12.5, "muted")
        src[name] = (xA + wA, yy + 17)

    def kind_of(name):
        return "support" if name == "support" else ("unread" if name in UNREAD else "read")

    ly = yh + 22
    c.text(xA, ly + 14, f"CONSTANTS ({len(M['sconst'])})", 12.5, "faint", bold=True)
    ly += 24
    ypos = {}
    for name, com in M["sconst"]:
        ypos[name] = ly
        left(name, com, ly, kind_of(name))
        ly += 50
    ly += 4
    c.text(xA, ly + 14, "CONSTANT added by this module (`SenateRulesToConstitution.tla`)", 12.5, "faint", bold=True)
    ly += 24
    for name, com in M["mconst"]:
        ypos[name] = ly
        left(name, com, ly, "read")
        ly += 50
    ly += 4
    c.text(xA, ly + 14, f"VARIABLES ({len(M['svar'])})", 12.5, "faint", bold=True)
    ly += 24
    for name, com in M["svar"]:
        ypos[name] = ly
        left(name, com, ly, kind_of(name))
        ly += 50
    # the two definitions, beside what they read
    defs = M["defs"]
    ysb = ypos["Legislation"] - 4
    hsb = ypos["Reconciliations"] + 38 - ysb
    c.card(xB, ysb, wB, "`SenateBills`", [q(defs["SenateBills"][1].strip()) + " (the comment above it)"] +
           code(defs["SenateBills"][0]), "teal", h=hsb, size=12.5, bullets=False)
    src["SenateBills"] = (xB + wB, ysb + hsb / 2)
    for nm in ("Legislation", "Reconciliations"):
        c.arrow([(xA + wA + 4, ypos[nm] + 17), (xB - 4, ypos[nm] + 17)], "teal")
    ybb = ypos["stage"] - 4
    hbb = c.card(xB, ybb, wB, "`billBar`", [q(defs["BillAs"][1].strip()) + " (the comment above `BillAs`)"] +
                 code(defs["BillAs"][0]) + code(defs["billBar"][0]), "teal", size=12.5, bullets=False)
    src["billBar"] = (xB + wB, ypos["stage"] + 17)
    c.arrow([(xA + wA + 4, ypos["stage"] + 17), (xB - 4, ypos["stage"] + 17)], "teal")
    given = M["given"]
    nlit = sum(1 for a, _ in M["got"] if not M["direct"][a])
    empties = [a for a, _ in M["cconst"] if given[a] == "{}"]
    sens = [a for a, _ in M["cconst"] if given[a] == "Senators"]
    yn = max(ly, ybb + hbb) + 14
    lbottom = yn + c.card(xA, yn, xB + wB - xA, "What the substitution reads, and what it does not (computed from "
                          "the `WITH` clause at build time)", [
            f"{len(M['got'])} lines: {len(M['cconst'])} constants and {len(M['cvar'])} variables, every one "
            "`Constitution.tla` declares, in its declared order (compared).",
            "Constants: " + ", ".join(f"`{a}`" for a in sens) + " become `Senators`; `Bills` becomes `SenateBills`; "
            + ", ".join(f"`{a}`" for a in empties) + f" become `{{}}` ({len(empties)}); `Mut` is `\"none\"`; "
            "`NoOne` is this module's own constant.",
            f"Variables: `bill <- billBar` is the one that moves. The other {len(M['held'])} are each given the value "
            "`Constitution.tla`'s `Init` gives it, with the constants substituted (compared, textually, for each).",
            f"{nlit} of the {len(M['got'])} right-hand sides read no name on the left: each is a literal, or a "
            "function over `{}`. The others read "
            + ", ".join(f"`{x}`" for x in READS) + ", and through them " + ", ".join(f"`{x}`" for x in READ_STATE)
            + " of `SenateRules.tla`.",
            "[[red|No line reads]] " + ", ".join(f"`{x}`" for x in UNREAD) + ". `support` is the count of every "
            "vote there; `PassIsPassChamber` and `ConfirmIsConsentVote` name it, and `Refines`, which is `C!Spec`, "
            "does not."], "pink", size=13.5)

    # the right-hand column: one row for each line of the WITH clause
    ry = yh + 22
    ncon = len(M["cconst"])
    coms = dict(M["cconst"] + M["cvar"])
    for i, (name, expr) in enumerate(M["got"]):
        if i in (0, ncon):
            lab = (f"CONSTANTS ({ncon}): every one `Constitution.tla` declares, in its order" if i == 0 else
                   f"VARIABLES ({len(M['cvar'])}): every one `Constitution.tla` declares, in its order")
            if i:
                ry += 8
            c.text(xC, ry + 14, lab, 12.5, "faint", bold=True)
            ry += 24
        reads = M["direct"][name]
        acc = "teal" if reads else "grey"
        c.rect(xC, ry, wC, 26, acc, rx=6, sw=1.3)
        need(text_width(f"`{expr}`", 13) <= wC - 20, SPEC, f"the right-hand side of {name} no longer fits its box")
        c.text(xC + 10, ry + 18, f"`{expr}`", 13, "ink")
        c.arrow([(xC + wC + 4, ry + 13), (xD - 5, ry + 13)], acc)
        c.rect(xD, ry, wD, 26, "blue", rx=6, sw=1.3)
        c.text(xD + 10, ry + 18, f"`{name}`", 13, "blue", bold=True)
        if i >= ncon:
            if name in M["held"]:
                c.pill(xP, ry + 3, "= Init", "grey", 10.5)
            else:
                c.pill(xP, ry + 3, "moves", "teal", 10.5, solid=True)
        com = coms[name]
        if com:
            nl = len(wrap(com, wK, 12.5))
            c.para(xK, ry + (26 - nl * 15.5) / 2 - 1.5, wK, com, 12.5, "muted", lead=15.5)
        for s in reads:
            sx, sy = src[s]
            c.arrow([(sx + 4, sy), (lane[s], sy), (lane[s], ry + 13), (xC - 5, ry + 13)], "teal", sw=1.6)
        ry += 34
    bottom = max(lbottom, ry) + 22
    c.out.insert(mark_at, "")       # keep the region behind what is drawn on it
    region = len(c.out)
    c.region(X0, top, WW, bottom - top, "THE MAPPING: `C == INSTANCE Constitution WITH` … , one arrow for each "
             f"of its {len(M['got'])} lines (read from `SenateRulesToConstitution.tla` at build time)", "teal")
    drawn = c.out[region:]
    del c.out[region:]
    c.out[mark_at:mark_at + 1] = drawn
    c.close_anchor(mark, X0, top, WW, bottom - top, "teal")
    return bottom - y


# ---------------------------------------------------------------------------------------------- the diagram
def build():
    tf, pf, T, P, mp = read_all()
    sections = read_rows(T, tf)
    M = read_mapping()
    defs, cdefs, sdefs = M["defs"], M["cdefs"], definitions(SEN)
    blocks = readme_blocks()
    opening, map_para, step_tab, prop_tab = blocks[0][1], blocks[1][1], blocks[2][2], blocks[3][2]
    bullets, proof_para, notshown = blocks[5][1], blocks[6][1], blocks[7][1]
    fhead, F = findings()
    H = header_paras(SPEC, HEADER_SHAPE)
    PH = header_paras(PROOF, PROOF_HEADER_SHAPE)
    L = chunks(PROOF)
    thms = P["theorems"]
    rows = T["rows"]
    wit_rows = C.witnesses(T)
    prop_rows = [r for r in rows if r not in wit_rows]

    # ---- the header
    h_intro, h_map = join(H[0]), join(H[1])
    need(PROMISE in h_intro and PROMISE in join(comment_lines(SEN)) and PROMISE in opening.replace("\n", " "),
         SPEC, f"the sentence {PROMISE!r} is not in this header, SenateRules.tla's header and the README alike")
    h_steps = []
    for ln in H[2]:
        cells = re.split(r"\s{2,}", ln.strip())
        if len(cells) == 2 and not ln.startswith("      "):
            h_steps.append([cells[0], [cells[1]]])
        else:
            need(h_steps and ln.startswith("      "), SPEC, f"header: the step table's line does not parse: {ln!r}")
            h_steps[-1][1].append(ln)
    h_steps = [(a, join(b)) for a, b in h_steps]
    _, h_props = entries(H[3][1:], SPEC)
    need(H[3][0].strip() == "PROPERTIES" and [a for a, _ in h_props] == PROPS, SPEC,
         f"header: the entries of PROPERTIES are {[a for a, _ in h_props]}, not {PROPS}")
    h_props = dict(h_props)
    h_wit_lead, h_wit = entries(H[4], SPEC)
    need([a for a, _ in h_wit] == WITNESSES, SPEC, f"header: the witnesses are {[a for a, _ in h_wit]}")
    h_wit = dict(h_wit)
    h_not = []
    need(H[5][0].strip() == "NOT SHOWN.", SPEC, "header: NOT SHOWN. is not a line of its own")
    for ln in H[5][1:]:
        if any(ln.startswith("   " + x) for x in NOT_SHOWN):
            h_not.append([ln])
        else:
            need(h_not, SPEC, f"header, NOT SHOWN: a line before the first entry: {ln!r}")
            h_not[-1].append(ln)
    h_not = [join(x) for x in h_not]
    need([x for x in NOT_SHOWN if any(e.startswith(x) for e in h_not)] == NOT_SHOWN and len(h_not) == len(NOT_SHOWN),
         SPEC, f"header: the entries of NOT SHOWN are not {NOT_SHOWN}")
    h_const = join(H[6])

    # ---- the rows
    need([r["prop"] for r in wit_rows] == WITNESSES and wit_rows == [r for r in rows if r["band"] == 4]
         and all(r["verdict"] == "COUNTEREXAMPLE" for r in wit_rows), tf,
         f"the witnesses are not {WITNESSES}, each violated, in the row list's last section")
    smuts = re.findall(r'"(\w+)"', sdefs["Muts"][0])
    need(smuts == MUTS and ["none"] + C.mutations(T) == MUTS, tf,
         f"SenateRules.tla's Muts are {smuts} and the rows run {['none'] + C.mutations(T)}; the diagram draws {MUTS}")
    cell = {}
    for r in prop_rows:
        need(r["prop"] in PROPS and r["kind"] == "PROPERTY" and (bool(r["overrides"]) == (r["name"] == NOREC)), tf,
             f"{r['name']}: not a temporal row on one of {PROPS}, or constants on a row other than {NOREC}")
        if not r["overrides"]:
            need((r["prop"], r["mut"]) not in cell, tf, f"{r['prop']} under {r['mut']} is run twice")
            cell[(r["prop"], r["mut"])] = r
    need(set(cell) == {(p_, m_) for p_ in PROPS for m_ in MUTS}, tf,
         "the rows do not run each property under each mutation once")
    norec = next(r for r in rows if r["name"] == NOREC)
    need(norec["overrides"] == ["Reconciliations={}"] and norec["mut"] == GUARD_MUT and norec["verdict"] == "HOLDS"
         and norec["prop"] == "PassIsPassChamber", tf, f"{NOREC} is not as drawn")
    fails = [(r["prop"], r["mut"], r["overrides"]) for r in prop_rows if r["verdict"] != "HOLDS"]
    need(fails == FAILS, tf, f"the property rows that do not hold are {fails}, not {FAILS}")
    need([[x.strip("`") for x in r[:1]] for r in prop_tab] == [[p_] for p_ in PROPS], "README.md",
         f"§ {MOD}.tla: the property table's rows are not {PROPS}")
    for r in prop_tab:
        p_ = r[0].strip("`")
        need(r[2] == README_UNDER[p_] and VERDICT_WORD[r[2]] == cell[(p_, GUARD_MUT)]["verdict"], "README.md",
             f"§ {MOD}.tla: the property table gives {p_} as {r[2]!r} under {GUARD_MUT}; the row "
             f"{cell[(p_, GUARD_MUT)]['name']} is {cell[(p_, GUARD_MUT)]['verdict']}")
    exp_lines = [ln[len("# expected: "):] for ln in C.read(ROWS).splitlines() if ln.startswith("# expected: ")]
    need(" ".join(exp_lines) == T["expected"], ROWS, "the '# expected:' lines are not the results file's Expected:")
    exp = re.split(r"(?<=\.) (?=Refines |PassIsPassChamber |ConfirmIsConsentVote |Each Never)", T["expected"])
    need(len(exp) == 4, ROWS, "the '# expected:' lines are not the four sentences-groups drawn")
    const_lines = [ln[len("# const: "):] for ln in C.read(ROWS).splitlines() if ln.startswith("# const: ")]
    need("; ".join(const_lines) == T["constants"].split(" (")[0], ROWS,
         "the '# const:' lines are not the results file's Constants: line")

    # ---- the theorems
    need({t_["name"]: t_["assume"] for t_ in thms} == THEOREM_HYPS
         and [t_["name"] for t_ in thms] == list(THEOREM_HYPS),
         pf, f"the theorems and their hypotheses are {[(t_['name'], t_['assume']) for t_ in thms]}")
    _, ph_thms = entries(PH[1][1:], PROOF, r"^   (\w+)\s+(\[[^\]]*\]\s+\S.*)$")
    need(PH[1][0].strip() == "THEOREMS" and [a for a, _ in ph_thms] == list(THEOREM_HYPS), PROOF,
         "header: the list under THEOREMS is not the three theorems")
    bracket = {}
    for (name, txt), t_ in zip(ph_thms, thms):
        m = re.fullmatch(r"\[([^\]]*)\]\s+(.+)", txt)
        want = "none: every mutation" if not t_["assume"] else ", ".join(t_["assume"]).replace('"', "")
        need(m and m.group(1) == want and m.group(2) == t_["prove"], PROOF,
             f"header: {name} is listed as [{m.group(1) if m else txt}] {m.group(2) if m else ''}; the results file "
             f"gives [{want}] {t_['prove']}")
        bracket[name] = m.group(1)
        stated = re.search(rf"^THEOREM {name} ==\s*(?:ASSUME (.+?) PROVE )?\s*(\S.*)$",
                           join([L[name][0].split("\n<1>")[0]]))
        need(stated and (stated.group(1) or "") == ", ".join(t_["assume"]) and stated.group(2) == t_["prove"], PROOF,
             f"{name} is not stated in the proof module as the results file gives it")
    guarded = [k for k, (txt, _) in L.items() if GUARD_HYP in txt.split("PROVE")[0]]
    need(guarded == NEEDS_GUARD, PROOF, f"the lemmas and theorems that assume {GUARD_HYP} are {guarded}")
    need(not re.search(r"\bMut\b", L["PassRefines"][0]) and 'C!PassChamber(m, "Senate", N)' in L["PassRefines"][0]
         and not re.search(r"\bMut\b", L["PassChamberOn"][0]), PROOF,
         "PassRefines does not name N as the ayes, or it or PassChamberOn names Mut")
    why = join(PH[2])
    w2, w3 = why.find(" The second "), why.find(" The third ")
    need(0 < w2 < w3, PROOF, "header: the paragraph on why each theorem holds does not read first, second, third")
    whys = dict(zip(THEOREM_HYPS, (why[:w2].strip(), why[w2:w3].strip(), why[w3:].strip())))
    need(re.search(r"^EXTENDS SenateRulesToConstitution, SenateRules_proof$", C.read(PROOF), re.M), PROOF,
         "does not read 'EXTENDS SenateRulesToConstitution, SenateRules_proof'")
    need(sorted(L) == sorted(P["lemmas"] + [t_["name"] for t_ in thms]), pf,
         "its lemmas and theorems are not the proof module's")

    # ---- the steps
    sr = L["StepRefines"][0]
    cases = re.findall(r"^<1>(\d+)\. (CASE UNCHANGED vars|ASSUME .*?PROVE\s+\[C!Next\]_C!vars)\n(.*?)(?=^<1>)", sr,
                       re.M | re.S)
    step_cases = []
    for num, stmt, proof in cases:
        act = "UNCHANGED vars" if stmt.startswith("CASE") else re.findall(r"\b([A-Z]\w+)\([^)]*\)", stmt)[-1]
        cited = [x for x in ("ProceedRefines", "PassRefines", "SameBillsStutter") if re.search(rf"\b{x}\b", proof)]
        need(len(cited) == 1, PROOF, f"StepRefines <1>{num}: cites {cited}")
        sig = "UNCHANGED vars" if stmt.startswith("CASE") else re.findall(r"\b[A-Z]\w+\([^)]*\)", stmt)[-1]
        step_cases.append((num, act, sig, cited[0]))
    need([(a, l_) for _, a, _, l_ in step_cases] == STEP_CASES, PROOF,
         f"the cases of StepRefines are {[(a, l_) for _, a, _, l_ in step_cases]}")
    nxt = re.findall(r"\b([A-Z]\w+)\(", sdefs["Next"][0].split("==", 1)[1])
    need(nxt == [a for a, _ in STEP_CASES[1:]], SEN, f"the actions of Next are {nxt}, not StepRefines' cases")
    for nm, tgt in (("ProceedRefines", 'C!Introduce(m, "Senate")'), ("PassRefines", 'C!PassChamber(m, "Senate", N)')):
        need(all(x in L[nm][0] for x in (tgt, "CASE m \\in SenateBills", "CASE m \\notin SenateBills",
                                         "SameBillsStutter")), PROOF, f"{nm} is not the two cases drawn")
    need(len(step_tab) == 3 and len(h_steps) == 3, "README.md", "the step table, or the header's, is not three rows")
    for (ha, hb), r in zip(h_steps[:2], step_tab[:2]):
        need(r[0].replace("`", "") == ha, "README.md",
             f"§ {MOD}.tla: the step table's row {r} is not the module header's ({ha} / {hb})")
    need(step_tab[0][1].replace("`", "") == h_steps[0][1], "README.md",
         f"§ {MOD}.tla: the step table's first row {step_tab[0]} is not the module header's ({h_steps[0]})")
    need(step_tab[1][1] == README_PASS and README_PASS.startswith(f"`{STEP_PASS}` for some "), "README.md",
         f"§ {MOD}.tla: the step table gives Pass(m) as {step_tab[1][1]!r}, the diagram records {README_PASS!r}")
    need(h_steps[1][1] == HEADER_PASS and HEADER_PASS.startswith(f"{STEP_PASS} for some "), SPEC,
         f"header: the step table gives Pass(m) as {h_steps[1][1]!r}, the diagram records {HEADER_PASS!r}")
    need(step_tab[2][0] in h_steps[2][1] and "stutter" in step_tab[2][1] and "stutter" in h_steps[2][1], "README.md",
         f"§ {MOD}.tla: the step table's last row is not the module header's")
    f_given, f_steps, f_never = F["2"][0][2], F["2"][1][2], F["2"][2][1]
    need(len(f_steps) == 3, FIND, "§ 2: the step table is not three rows")
    need(f_steps[1][1] == f"`{STEP_PASS_PROOF}`" and f_steps[1][2] == "`PassRefines`"
         and f_steps[0][1] == step_tab[0][1] and [r[0] for r in f_steps[:2]] == [r[0] for r in step_tab[:2]], FIND,
         f"§ 2: the step table's rows for a bill are {f_steps[:2]}: not the README's first row, and "
         f"{STEP_PASS_PROOF} by PassRefines for Pass(m)")
    need(f"`{STEP_PASS}` for some `n`" in F["corrected"], FIND,
         f"its closing note does not give a Pass on a bill as {STEP_PASS} for some n")

    # ---- the findings doc against the files
    given = M["given"]
    seen = []
    for r in f_given[:4]:
        need(len(codes(r[1])) == 1 and codes(r[1])[0] == r[1].strip("`"), FIND,
             f"§ 2: 'Given as' is not one name: {r}")
        for nm in codes(r[0]):
            g = given.get(nm)
            need(g == codes(r[1])[0] or (g in defs and defs[g][0].split("== ", 1)[1] == codes(r[1])[0]), FIND,
                 f"§ 2: {nm} is given as {g}, not {r[1]}")
            seen.append(nm)
    need(codes(f_given[4][0]) == ["NoOne"] and given["NoOne"] == "NoOne" and codes(f_given[5][0]) == ["bill"]
         and codes(f_given[5][1])[0] == given["bill"], FIND,
         "§ 2: the rows for NoOne and bill are not the WITH clause's")
    need(sorted(seen + ["NoOne"]) == sorted(a for a, _ in M["cconst"]), FIND,
         "§ 2: the mapping table does not name every constant of Constitution.tla once")
    m = re.match(r"the other (\w+) variables", f_given[6][0])
    need(m and _WORDS.get(m.group(1)) == len(M["held"]) == len(M["cvar"]) - 1, FIND,
         f"§ 2: 'the other {m.group(1) if m else '?'} variables' is not the {len(M['held'])} held at Init's value")
    f3 = F["3"]
    need(f3[1][1].strip() == NEXT_LINE and ("\\/ " + NEXT_LINE) in cdefs["Next"][0], FIND,
         "§ 3: the line quoted from Constitution.tla's Next is not in it")
    pc = cdefs["PassChamber"][0]
    need(pc.count("ayes") == 2 and "/\\ Majority(ayes, Members(c))" in pc, CON,
         "PassChamber does not name its count in its guard alone")
    for r in f3[3][2]:
        row = next((x for x in rows if x["name"] == r[0].strip("`")), None)
        m = re.fullmatch(r"(\w+)(?:, ([\d,]+) states)?", r[3])
        need(row and m and r[1].strip("`") == row["mut"] and r[2].strip("`") == row["prop"]
             and m.group(1) == row["verdict"]
             and (m.group(2) is None or int(m.group(2).replace(",", "")) == row["states"]),
             FIND, f"§ 3: the row {r} is not the results file's")
    need(f"{P['obligations']} obligations failed, in `{NEEDS_GUARD[0]}`" in f3[4][1].replace("1 of ", ""), FIND,
         "§ 3: the flip test's sentence does not read as drawn")
    f4 = F["4"]
    need(f"({norec['states']:,} states)" in f4[2][1][1] and NOREC in f4[2][1][1], FIND,
         f"§ 4: the count of {NOREC} is not the results file's")
    need(f"{T['total']} TLC rows" in fhead and f"({P['obligations']} obligations)" in fhead, FIND,
         "its opening does not count the rows and obligations as the results files do")
    for f_, pre in re.findall(r"`specs/(\w+\.tla)` \(sha256 `([0-9a-f]+)…`\)", fhead):
        need(T["modules"].get(f_, "").startswith(pre), FIND, f"its opening's digest of {f_} is not the results file's")
    need(len(re.findall(r"sha256 `", fhead)) == 2, FIND, "its opening does not give two digests")

    # ---- the instance's assumptions
    cass = re.findall(r"^ASSUME (\w+)\s*==\s*(.+)$", C.read(CON), re.M)
    need([a for a, _ in cass] == ASSUMPTIONS and len(re.findall(r"^ASSUME\b", C.read(CON), re.M)) == len(ASSUMPTIONS),
         CON, f"its named ASSUMEs are {[a for a, _ in cass]}")
    for rel, txt in (("README.md", proof_para), (PROOF, join(PH[3])), (FIND, F["6"][0][1][1])):
        m = re.search(r"(\w+) named(?: `)?[ `]*ASSUME", txt.replace("assumptions", "ASSUME"))
        need(m and _WORDS.get(m.group(1)) == len(ASSUMPTIONS), rel,
             f"does not count Constitution.tla's named ASSUMEs as {len(ASSUMPTIONS)}")
    lem_order = P["lemmas"]
    need([x for x in lem_order if x in ["C" + a for a in ASSUMPTIONS]] == ["C" + a for a in ASSUMPTIONS]
         and all(L["C" + a][0].split("\n")[0] == f"LEMMA C{a} == C!{a}" for a in ASSUMPTIONS), PROOF,
         "the lemmas for Constitution.tla's assumptions are not C<name> == C!<name>, in its order")
    need(all(b in lem_order for b in BRIDGE), pf, f"no lemmas {BRIDGE}")
    cites = {b: [k for k in lem_order + [t_["name"] for t_ in thms]
                 if k != b and re.search(rf"\b{b}\b", L[k][0].split("\n", 1)[1] if "\n" in L[k][0] else "")]
             for b in BRIDGE}

    # ============================================================================================== draw
    c = Canvas(ID, "`SenateRulesToConstitution.tla`: the Senate's rules read as Article I §7 — a refinement "
               "mapping, and what it does not notice",
               "A mapping, not a model of its own: it extends `SenateRules.tla`, instantiates `Constitution.tla` "
               "over that module's state, and edits neither (README § `SenateRulesToConstitution.tla`). "
               f"**TLC checks {T['total']} rows, every one as expected, and TLAPS proves {len(thms)} theorems in "
               f"{n(P['obligations'])} obligations.** The refinement `Spec => C!Spec` is proved with no hypothesis "
               f"on `Mut`, so it holds with the majority guard removed: \"A refinement into a module that does not "
               "record a vote says nothing about the vote\" (README). The claim that names the count, "
               f"`PassIsPassChamber`, is proved under `{GUARD_HYP}` and is a COUNTEREXAMPLE under `{GUARD_MUT}`. "
               "This is an exercise, not law (README, opening).",
               W, f"README.md (opening; § How the specs are written and checked: the words, the mapping table; § "
               f"{MOD}.tla: every block, both tables); {SPEC} (header, every paragraph; the WITH clause; every "
               f"definition); {PROOF} (header, every paragraph; every lemma and theorem named); {ROWS} (header, "
               f"sections, rows); {tf}; {pf}; {FIND} (opening; §§ 2 to 7, every block; its closing note of 2026.12.05; § 1 and the "
               f"appendix not drawn); {SEN} (header: the promise; CONSTANTS, VARIABLES, Muts, PassCarries, Pass, Next); {CON} "
               "(CONSTANTS, VARIABLES, the named ASSUMEs, Init, Next, PassChamber); specs/ and rows/ digests "
               "compared at build time", state=STATE_COMPOSITION, pin=C.PIN_COMPOSITION)
    c.group_rules = False   # column rules stop at group rows, whose labels run across
    X0, X1 = c.x0, c.x1
    WW = X1 - X0
    y = c.y
    nomaj = b6(GUARD_MUT, f"`{GUARD_MUT}`")

    # ---- status strip
    items = [(f"{MOD}.tla", [("checked", f"{T['total']} rows, all as expected"),
                             ("proved", f"{n(P['obligations'])} obligations, {len(thms)} theorems")]),
             ("Refines (Spec => C!Spec)", [("proved", "no hypothesis on Mut: every mutation")]),
             ("PassIsPassChamber", [("proved", "under " + GUARD_HYP),
                                    ((f"COUNTEREXAMPLE under {GUARD_MUT}, as expected", "red", None), "")]),
             ("ConfirmIsConsentVote", [("proved", "no hypothesis on Mut")]),
             ("With no reconciliation bill", [("notproved", NOREC)]),
             ("Witnesses", [("checked", f"{len(wit_rows)} violated, as required")]),
             ("Mutations", [((f"{len(MUTS) - 1}: SenateRules.tla's; a mapping has none of its own", "violet", None),
                             "")]),
             ("Sampled rows", [(("none", "grey", "4 3"), "")]),
             ("Not shown (README)", [(("nominations as Consent; the House; Constitution.tla's mutations; liveness",
                                       "grey", "2 3"), "")])]
    y = status_strip(c, X0, X1, y, items)
    need("A mapping relates two modules and has no mutations of its own: its rows run the mapped module's." in
         join(C.read("README.md").splitlines()), "README.md", "the sentence on a mapping's mutations moved")
    y += c.para(X0, y, WW, "**Checked** means TLC explored every reachable state at the constants in the row list. "
                "**Proved** means TLAPS discharged every obligation for every value of the constants the module's "
                "named assumptions admit. \"None of these is a claim about law or practice\" (README § How the specs "
                "are written and checked). \"A mapping relates two modules and has no mutations of its own: its rows "
                "run the mapped module's\" (README, above its mapping table, whose row for this module reads "
                f"{mp['reads']} as {mp['as_']}: {mp['rows']} rows, {mp['witnesses']} witnesses, "
                f"{n(mp['obligations'])} obligations, each equal to the results files' at build time).", 14.5,
                "muted") + 30

    # ---- band 1: the mapping
    y = band(c, X0, y, "The mapping: `Constitution.tla`'s constants and variables, each given as an expression over "
             "`SenateRules.tla`'s")
    y += draw_mapping(c, X0, y, WW, M) + 14
    y += c.legend(X0, y, [
        ("box", "teal", "read by the substitution: a name of `SenateRules.tla`, this module's `NoOne`, or a "
         "definition over them"),
        ("box", "grey", "dashed: a name of `SenateRules.tla` that no line of the substitution reads", "5 4"),
        ("box", "red", "`support`: the count of the vote; no line reads it"),
        ("arrow", "teal", "a line whose right-hand side reads one of them"),
        ("arrow", "grey", "a line whose right-hand side reads none: a literal, or a function over `{}`"),
        ("box", "blue", "`Constitution.tla`'s name, instantiated as specified (`Mut <- \"none\"`)")]) + 22
    y += row_cards(c, X0, y, WW, 24, [
        ("The module header, opening and THE MAPPING", [q(h_intro), q(h_map)], "teal", {}),
        (f"README § `{MOD}.tla`, its first two paragraphs", [q(md(opening)), q(md(map_para))], "teal", {}),
        ("The constant added, and its assumption", [
            q(h_const) + " (module header)",
            "`CONSTANT NoOne`: " + q(M["mconst"][0][1]) + " (its comment)",
            "`ASSUME NoOneIsNoSenator == NoOne \\notin Senators` (as written)",
            f"Findings doc § 2: {q(md(f_never))}"], "teal", {}),
    ], size=13.5) + 26
    need("support[m]" in defs["PassIsPassChamber"][0] and "support[m]" in defs["ConfirmIsConsentVote"][0]
         and "support" not in defs["Refines"][0], SPEC, "the properties that name support are not the two drawn")
    c.text(X0, y + 16, f"`{FIND}` § 2, its mapping table whole, beside the lines of the `WITH` clause each row "
           "covers (the third column is read from the module, and compared)", 16, "pink", bold=True)
    y += 30
    grows = []
    for i, r in enumerate(f_given):
        if i < 6:
            names = codes(r[0])
        else:
            names = M["held"]
        grows.append([md(r[0]), md(r[1]), ", ".join(f"`{a} <- {given[a]}`" for a in names)])
    gcols = [("`Constitution.tla`", 560), ("Given as", 760)]
    gcols.append(("The `WITH` clause, as written: the lines this row covers (read)", WW - sum(x[1] for x in gcols)))
    y += c.table(X0, y, gcols, grows, size=13, accent="pink") + 50

    # ---- band 2: the steps
    y = band(c, X0, y, "The steps: which step of `SenateRules.tla` is which step of `Constitution.tla`, and which "
             "are stutters")
    c.text(X0, y + 16, f"README § `{MOD}.tla`, its step table whole, beside the module header's and the findings "
           "doc's (§ 2), row for row", 16, "ink", bold=True)
    y += 30
    srows = [[md(r[0]), md(r[1]), q(ha), q(hb), md(fr[0]), md(fr[1]), md(fr[2])]
             for r, (ha, hb), fr in zip(step_tab, h_steps, f_steps)]
    scols = [("Step in `SenateRules.tla` (README)", 420), ("Step in `Constitution.tla` (README)", 440),
             ("Module header: the step", 300), ("Module header: what it is there", 840),
             ("Findings doc § 2: Step here", 330), ("Findings doc § 2: Step there", 400)]
    scols.append(("Findings doc § 2: Lemma", WW - sum(x[1] for x in scols)))
    y += c.table(X0, y, scols, srows, size=13.5, accent="teal") + 14
    y += c.para(X0, y, WW, f"**One step, some count.** The README and the module header give the step for `Pass(m)` "
                f"as `{STEP_PASS}` for some `n`, and both say the refinement fixes none. The findings doc gives "
                f"`{STEP_PASS_PROOF}`: `N`, the whole Senate, is the count with which the lemma it names, "
                "`PassRefines`, proves the step. That lemma names no `Mut`, so it holds under every mutation (read "
                "at build time). "
                "That the count is the bill's own `support[m]` is the property `PassIsPassChamber`, proved under "
                f"`{GUARD_HYP}` and a COUNTEREXAMPLE under {nomaj} (row `p-nomaj`); the header alone adds that it "
                f"needs the majority guard. The findings doc ends: {q(md(F['corrected']))}", 13.5, "muted") + 22
    c.text(X0, y + 16, "Every case of `StepRefines` (`TypeOK /\\ [Next]_vars => [C!Next]_C!vars`), read from "
           f"`{MOD}_proof.tla`: its actions are the actions of `SenateRules.tla`'s `Next`, in order (compared)", 16,
           "blue", bold=True)
    c.status(X1, y, "proved", anchor="end")
    y += 30
    readme_row = {"ProceedRefines": "row 1 for a bill; row 3 for a nomination",
                  "PassRefines": "row 2 for a bill; row 3 for a nomination", "SameBillsStutter": "row 3"}
    there = {"ProceedRefines": "`m \\in SenateBills`: `C!Introduce(m, \"Senate\")`. `m \\notin SenateBills` (a "
             "nomination): a stutter, by `SameBillsStutter`.",
             "PassRefines": "`m \\in SenateBills`: `C!PassChamber(m, \"Senate\", N)`, with `N \\in "
             "C!VotesIn(\"Senate\")`. `m \\notin SenateBills`: a stutter, by `SameBillsStutter`.",
             "SameBillsStutter": "a stutter: `UNCHANGED C!vars`"}
    crow = []
    for num, act, sig, lem in step_cases:
        com = sdefs[act][1] if act in sdefs else ""
        cl = [f"<1>{num}", f"`{sig}`", q(com) if com else "—", f"`{lem}`", there[lem], readme_row[lem]]
        crow.append({"cells": cl, "accent": "teal"} if lem != "SameBillsStutter" else cl)
    ccols = [("Case", 90, {"mono": True}), ("Step of `SenateRules.tla` (as the case assumes it)", 400),
             ("The comment above the action in `SenateRules.tla`", 900), ("Its proof cites", 240),
             ("So the step, read as `Constitution.tla`'s, is", 900)]
    ccols.append(("README's step table (the diagram's own cross-reference)", WW - sum(x[1] for x in ccols)))
    y += c.table(X0, y, ccols, crow, size=13, accent="blue") + 22
    ssb = L["SameBillsStutter"]
    y += row_cards(c, X0, y, WW, 24, [
        ("`SameBillsStutter`", [q(ssb[1]) + " (the comment above it)"] + code(ssb[0].split("\nBY")[0]), "blue",
         {"bullets": False, "status": "proved"}),
        ("`ProceedRefines`", [q(L["ProceedRefines"][1]) + " (the comment above it)"] +
         code(L["ProceedRefines"][0].split("\n<1>")[0]), "blue", {"bullets": False, "status": "proved"}),
        ("`PassRefines`", [q(L["PassRefines"][1]) + " (the comment above it)"] +
         code(L["PassRefines"][0].split("\n<1>")[0]), "blue", {"bullets": False, "status": "proved"}),
        ("`PassChamberOn`", [q(L["PassChamberOn"][1]) + " (the comment above it)"] +
         code(L["PassChamberOn"][0].split("\n<1>")[0]), "blue", {"bullets": False, "status": "proved"}),
    ], size=13) + 50

    # ---- band 3: the properties
    y = band(c, X0, y, "The properties: the README's table whole, with the verdicts read from the rows beside it")
    prow = []
    for r in prop_tab:
        p_ = r[0].strip("`")
        row = cell[(p_, GUARD_MUT)]
        t_ = next(x for x in thms if x["name"] == THEOREM_OF[p_])
        cl = [r[0], md(r[1]), "[[red|fails]]" if r[2] == "fails" else r[2],
              f"`{row['name']}`: {verdict(row)} · {n(row['states'])}", "[[teal|the same]]",
              "\n".join(code(defs[p_][0])),
              f"`{t_['name']}`: " + ("under " + ", ".join(f"`{a}`" for a in t_["assume"]) if t_["assume"] else
                                     "no hypothesis: every mutation")]
        prow.append({"cells": cl, "accent": "red"} if r[2] == "fails" else cl)
    pcols = [("Property (README)", 250), ("Says (README)", 520), (f"Under {GUARD_MUT} (README)", 260),
             (f"The row under {GUARD_MUT} (read from the results file)", 450), ("README and row", 160),
             ("Its definition, as written", 780)]
    pcols.append(("Proved as (read from the proof results file)", WW - sum(x[1] for x in pcols)))
    y += c.table(X0, y, pcols, prow, size=13.5, accent="teal") + 26
    c.text(X0, y + 16, f"Each property under each mutation of `SenateRules.tla`: verdict and distinct states, read "
           f"from `{tf[8:]}`", 16, "ink", bold=True)
    c.status(X1, y, "checked", anchor="end")
    y += 30
    mrows = []
    for p_ in PROPS:
        cl = [p_]
        for m_ in MUTS:
            r = cell[(p_, m_)]
            cl.append(f"{verdict(r)} · {n(r['states'])}")
        cl.append(f"{verdict(norec)} · {n(norec['states'])} (`{NOREC}`)" if p_ == norec["prop"] else "not run")
        cl.append(q(h_props[p_]))
        mrows.append({"cells": cl, "accent": "red"} if any(f_[0] == p_ for f_ in FAILS) else cl)
    mcols = [("Property", 250, {"mono": True, "bold": True})]
    mcols += [(m_ if m_ == "none" else m_, 215) for m_ in MUTS]
    mcols += [(f"{GUARD_MUT}, with Reconciliations={{}}", 250)]
    mcols.append(("Module header, PROPERTIES: its entry, whole", WW - sum(x[1] for x in mcols)))
    y += c.table(X0, y, mcols, mrows, size=13, hsize=12.5, anchor="matrix") + 14
    need(all(r["kind"] == "PROPERTY" and r["verdict"] == "COUNTEREXAMPLE" for r in rows if r["states"] is None), tf,
         "a row without a state count is not a refuted temporal property")
    y += c.para(X0, y, WW, f"{len(PROPS)} properties under {len(MUTS)} settings of `Mut` are {len(PROPS) * len(MUTS)} "
                f"of the {T['total']} rows; `{NOREC}` and the {len(wit_rows)} witnesses are the rest. Every row runs "
                "`Spec`. The results file records no state count for the temporal properties TLC refutes ("
                + ", ".join(f"`{r['name']}`" for r in rows if r["states"] is None) + "). "
                f"The mutations are `SenateRules.tla`'s, drawn on {b6('mutations', 'B6')}; the property "
                f"rows that do not hold are exactly `PassIsPassChamber` under {nomaj} (compared at build time).",
                13.5, "muted") + 46

    # ---- band 4: the rows and the witnesses
    y = band(c, X0, y, f"Every TLC row ({T['total']}), by the row list's sections, and the witnesses",
             status="checked", extra=f"{T['as_expected']} of {T['total']} as expected")
    rcols = [("Row", 200, {"mono": True, "bold": True}), ("Mutation", 270, {"mono": True}), ("Kind", 130),
             ("Property", 250), ("Constants on the row", 230), ("Verdict", 190), ("Distinct states", 180)]
    rcols.append(("Expected", 150))
    rw = sum(x[1] for x in rcols)
    rrows = []
    for b, (title, _) in enumerate(sections):
        rrows.append({"group": title + " (row list)", "accent": "green" if b == 4 else "teal"})
        for r in [x for x in rows if x["band"] == b]:
            cl = [r["name"], r["mut"], "invariant" if r["kind"] == "INVARIANT" else "temporal property",
                  f"`{r['prop']}`", ", ".join(f"`{o}`" for o in r["overrides"]) or "the rows' default",
                  verdict(r), n(r["states"]), "as expected" if r["ok"] else "[[red|NOT as expected]]"]
            rrows.append({"cells": cl, "accent": "red"} if r["verdict"] != "HOLDS" and b != 4 else cl)
    yl = y
    yl += c.table(X0, yl, rcols, rrows, size=13, anchor="rows") + 14
    yl += c.para(X0, yl, rw, f"Read from `{tf[8:]}` at build time, and compared with `{ROWS}` row for row. Every row "
                 f"runs `Spec`. Flags: {q(T['flags'])}. Checker: {T['checker'].split(' sha256')[0]}.", 13, "muted")
    xr = X0 + rw + 40
    wr = X1 - xr
    yr = y
    c.text(xr, yr + 16, "Witnesses: each `Never…` must be violated, so that the mapped state moves", 16, "green",
           bold=True)
    yr += 30
    wrows = []
    for r in wit_rows:
        need(r["prop"] in defs and "\n" not in defs[r["prop"]][0], SPEC, f"{r['prop']} is not a one-line definition")
        wrows.append([f"`{r['prop']}`", f"`{join([defs[r['prop']][0]])}`", q(h_wit[r["prop"]]),
                      f"`{r['name']}`: {verdict(r)} · {n(r['states'])}"])
    wcols = [("Witness", 180), ("Its definition, as written", 630), ("Module header: what is reached", 300)]
    wcols.append(("Row, verdict, distinct states (read)", wr - sum(x[1] for x in wcols)))
    yr += c.table(xr, yr, wcols, wrows, size=13, anchor="witnesses", accent="green") + 16
    yr += c.card(xr, yr, wr, "What a witness is here", [
        q(h_wit_lead) + " (module header)",
        f"{len(wit_rows)} unmutated rows on a `Never…` property, each [[red|COUNTEREXAMPLE]], as a witness must be "
        f"(read); the README's mapping table counts {mp['witnesses']}.",
        "A witness is checked by TLC and is not proved: \"NOT PROVED: the witnesses and M_NO_MAJORITY's "
        "counterexample to PassIsPassChamber, which are TLC's\" (proof module header)."], "green", status="checked",
        size=13.5) + 16
    need("NOT PROVED: the witnesses and M_NO_MAJORITY's counterexample to PassIsPassChamber, which are TLC's" in
         join(PH[6]), PROOF, "header, NOT PROVED: the sentence moved")
    yr += c.card(xr, yr, wr, "What the rows are expected to show (row list header, whole; the results file's "
                 "Expected: line)", [q(x) for x in exp], "teal", size=13.5) + 16
    yr += c.card(xr, yr, wr, f"The constants (`{ROWS}`, header; results file, Constants)",
                 [", ".join(f"`{x}`" for x in const_lines) + ".",
                  q(next(ln[2:] for ln in C.read(ROWS).splitlines() if ln.startswith("# Constants:"))),
                  f"`{NOREC}` alone has a constant of its own: `Reconciliations={{}}`."], "teal", size=13.5)
    y = max(yl, yr) + 50

    # ---- band 5: the theorems
    y = band(c, X0, y, f"The theorems: every one in `{pf[8:]}`, with its hypotheses", status="proved",
             extra=f"{n(P['obligations'])} obligations")
    trows = []
    for t_ in thms:
        p_ = next(k for k, v in THEOREM_OF.items() if v == t_["name"])
        rs = [cell[(p_, m_)] for m_ in MUTS]
        tlc = ", ".join(f"`{r['name']}` {verdict(r)}" for r in rs)
        cl = [t_["name"], ", ".join(t_["assume"]) or "none", t_["prove"], f"[{bracket[t_['name']]}]",
              "[[red|needs the guard]]: proved for every value of `Mut` but `\"M_NO_MAJORITY\"`" if t_["assume"] else
              "[[blue|needs none]]: it holds under every mutation", q(whys[t_["name"]]), tlc]
        trows.append({"cells": cl, "accent": "red"} if t_["assume"] else cl)
    tcols = [("Theorem", 300, {"mono": True, "bold": True}), ("ASSUME (read)", 250, {"mono": True}),
             ("PROVE (read)", 300, {"mono": True}), ("Proof header's list", 220), ("Hypothesis on `Mut`", 300),
             ("Proof module header: why (quoted)", 960)]
    tcols.append(("The same property under TLC (the diagram's own cross-reference; checked, not proved)",
                  WW - sum(x[1] for x in tcols)))
    y += c.table(X0, y, tcols, trows, size=13, anchor="theorems", accent="blue") + 24
    npc = L[NEEDS_GUARD[0]]
    cnm = definitions(PROOF)
    need("ClosedNominationHasMajority" in cnm and "InvN" in cnm, PROOF, "no ClosedNominationHasMajority or InvN")
    y += row_cards(c, X0, y, WW, 24, [
        (f"Where the guard is used: `{NEEDS_GUARD[0]}`", code(npc[0].split("\n<1>")[0]) + [
            f"Of the {len(P['lemmas'])} lemmas and {len(thms)} theorems, the ones that assume `{GUARD_HYP}` are "
            + " and ".join(f"`{x}`" for x in NEEDS_GUARD) + " (read from the proof module).",
            f"README: {q(md(bullets[1]))}"], "red", {"bullets": False, "status": "proved"}),
        ("Why a confirmation needs no hypothesis: `ClosedNominationHasMajority`",
         [q(cnm["ClosedNominationHasMajority"][1]) + " (the comment above it)"] +
         code(cnm["ClosedNominationHasMajority"][0]) + code(cnm["InvN"][0]) +
         [q(L["NextConfirmIsConsentVote"][1]) + " (the comment above `NextConfirmIsConsentVote`)",
          q(L["ThresholdIsMajority"][1]) + " (the comment above `ThresholdIsMajority`)"], "blue",
         {"bullets": False, "status": "proved"}),
        ("Extended and used (proof module header)", [
            q(join(PH[0])), q(join(PH[5])), q(join(PH[6])), q(join(PH[7])),
            "`EXTENDS SenateRulesToConstitution, SenateRules_proof` (read)."], "blue", {}),
        ("What was proved, and by what (read)", [
            f"**{n(P['obligations'])} obligations, all proved**, {P['date']}. Prover: "
            f"{P['prover'].split(' sha256')[0]}; backends: {P['backends']}.",
            "Modules by sha256: " + ", ".join(f"`{k}`" for k in P["modules"]) + ", each equal to the tree now "
            f"(checked at build time). The proof results file names `{P['tlc_file'][8:]}` by its sha256, also equal "
            "now.",
            f"Lemmas ({len(P['lemmas'])}, read): " + ", ".join(f"`{x}`" for x in P["lemmas"]),
            q(P["words"]) + " (results file, Words)"], "blue", {"status": "proved"}),
    ], size=13) + 50

    # ---- band 6: the finding
    y = band(c, X0, y, "The finding: the refinement does not notice a bill passed on a minority", accent="pink")
    need("PassCarries" in sdefs and sdefs["PassCarries"][0].endswith('Mut = "M_NO_MAJORITY" \\/ Majority(support[m])'),
         SEN, "PassCarries is not the guard drawn")
    left_body = code(sdefs["Pass"][0]) + code(re.sub(r"\s{2,}==", " ==", sdefs["PassCarries"][0])) + [
        f"Under {nomaj} the guard `PassCarries(m)` requires nothing: `Pass(m)` is enabled whatever `support[m]` is "
        "(read)."]
    right_body = code(pc) + [
        "`ayes` is named in one conjunct, the guard `Majority(ayes, Members(c))`, and in nothing the step writes "
        "(counted at build time).", f"`Next`: `\\/ {NEXT_LINE}` (as written)"]
    cwl, cwr, gap = 760, 900, WW - 80 - 760 - 900
    hs = max(c.card(0, 0, cwl, "t", left_body, draw=False, size=13, bullets=False),
             c.card(0, 0, cwr, "t", right_body, draw=False, size=13, bullets=False), 300)
    ftop = y + 12
    ys = ftop + 44
    fbot = ys + hs + 36
    c.region(X0, ftop, WW, fbot - ftop, "One step, read two ways", "pink")
    xa = X0 + 40
    xb = xa + cwl + gap
    c.card(xa, ys, cwl, "`Pass(m)`, `m` a bill, in `SenateRules.tla`", left_body, "teal", h=hs, size=13,
           bullets=False)
    c.card(xb, ys, cwr, "`PassChamber(b, c, ayes)` in `Constitution.tla`, instantiated as `C`", right_body, "blue",
           h=hs, size=13, bullets=False)
    r_ref, r_pass = cell[("Refines", GUARD_MUT)], cell[("PassIsPassChamber", GUARD_MUT)]
    c.arrow([(xa + cwl + 6, ys + hs * 0.27), (xb - 6, ys + hs * 0.27)], "blue",
            label="`Refines`: some count carries. `PassRefines` names `N`, the whole Senate, as the ayes: "
            "`C!PassChamber(m, \"Senate\", N)`.\n[[blue|Proved]] with no hypothesis on `Mut`; TLC: "
            f"`{r_ref['name']}` {r_ref['verdict']}, {n(r_ref['states'])} states", lw=gap - 200, lsize=13.5)
    c.arrow([(xa + cwl + 6, ys + hs * 0.73), (xb - 6, ys + hs * 0.73)], "red", dash="7 5",
            label="`PassIsPassChamber`: the count is the bill's own, `C!PassChamber(m, \"Senate\", support[m])`.\n"
            f"Under `{GUARD_MUT}`, TLC: `{r_pass['name']}` [[red|{r_pass['verdict']}]]. Proved only under "
            f"`{GUARD_HYP}`", lw=gap - 200, lsize=13.5)
    y = fbot + 14
    y += c.legend(X0, y, [("arrow", "blue", "solid: the step is a step there, for some count (proved for every "
                           "mutation)"),
                          ("arrow", "red", f"dashed: denied under {GUARD_MUT}: the step with the bill's own count "
                           "is not a step there", "7 5"),
                          ("box", "teal", "the Senate's step"), ("box", "blue", "Constitution.tla's step")]) + 24
    y += row_cards(c, X0, y, WW, 24, [(f"README § `{MOD}.tla`, What it shows, {i + 1} of {len(bullets)}",
                                       [q(md(b))], "pink", {}) for i, b in enumerate(bullets)], size=14) + 24
    need(len(bullets) == 3 and all(x in bullets[1] for x in (GUARD_HYP, "PassIsPassChamber")) and
         "names the whole Senate" in bullets[0], "README.md", f"§ {MOD}.tla: the findings do not read as drawn")
    # the findings doc, §§ 3 and 4
    f3rows = []
    for r in f3[3][2]:
        row = next(x for x in rows if x["name"] == r[0].strip("`"))
        f3rows.append([r[0], r[1], r[2], r[3], f"{row['verdict']} · {n(row['states'])}"])
    f3cols = [("Row", 130), ("Mutation", 200), ("Property", 210), ("Verdict", 200)]
    f3cols.append(("Results file (read)", 300))
    tw3 = sum(x[1] for x in f3cols)
    c.text(X0, y + 16, f"`{FIND}` § 3, {q(FINDINGS_SECTIONS[2][3:])}, and § 4, {q(FINDINGS_SECTIONS[3][3:])}: every "
           "block", 16, "pink", bold=True)
    y += 30
    cw3 = (WW - tw3 - 3 * 24) / 3
    c3 = [
        ("§ 3: the count is a guard's witness, not a record", [
            md(f3[0][1]) + f" `{f3[1][1].strip()}` " + md(f3[2][1]), md(f3[5][1])], "pink", {}),
        ("§ 4: the row that was expected to fail", [md(f4[0][1]), md(f4[1][1]), md(f4[3][1])], "pink", {}),
        ("§ 4: what holds, proved and checked", [md(x) for x in f4[2][1]], "pink", {}),
    ]
    th3 = c.table(X0, y, f3cols, f3rows, size=13, accent="pink")
    h3 = max(max(c.card(0, 0, cw3, t, b, draw=False, size=13.5) for t, b, _, _ in c3), th3)
    cx = X0 + tw3 + 24
    for t, b, acc, k in c3:
        c.card(cx, y, cw3, t, b, accent=acc, h=h3, size=13.5, **k)
        cx += cw3 + 24
    c.para(X0, y + th3 + 12, tw3, "§ 3's table, whole; its verdicts and counts equal the results file's (compared). "
           f"{md(f3[4][1])}", 13, "muted")
    y += h3 + 50

    # ---- band 7: what the proof needed
    y = band(c, X0, y, "What the proof needed: the instance's assumptions, proved, and the instance's own "
             "`Cardinality`", status="proved")
    arows = []
    for (a, body), nm in zip(cass, ASSUMPTIONS):
        lem = L["C" + nm][0].split("\n")
        arows.append([f"`{a}`", f"`{join([body])}`", f"`{substitute(join([body]), M['cgiven'])}`", f"`C{nm}`",
                      "\n".join(code("\n".join(lem[1:])))])
    acols = [("`Constitution.tla`'s ASSUME", 260), ("As written there", 560),
             ("With the constants replaced by what they are given as (computed here, textually)", 600),
             ("Lemma here, `C<name> == C!<name>`", 290)]
    acols.append(("Its proof, as written", 520))
    ta = sum(x[1] for x in acols)
    th = c.table(X0, y, acols, arows, size=13, accent="blue")
    xr = X0 + ta + 24
    wr = X1 - xr
    bridge_body = [q(L[BRIDGE[0]][1]) + f" (the comment above `{BRIDGE[0]}`)"]
    for b in BRIDGE:
        bridge_body += code(L[b][0])
    bridge_body += [f"`{b}` is cited by " + ", ".join(f"`{k}`" for k in cites[b]) + " (read)." for b in BRIDGE]
    hb = c.card(xr, y, wr, "The bridge: `C!Cardinality` and `C!IsFiniteSet` are this module's", bridge_body, "blue",
                status="proved", size=13, bullets=False, h=th)
    y += max(th, hb) + 24
    need(all(cites[b] for b in BRIDGE), PROOF, "a bridge lemma is cited by nothing")
    f6 = F["6"]
    y += row_cards(c, X0, y, WW, 24, [
        ("Proof module header: THE INSTANCE'S ASSUMPTIONS and THE INSTANCE'S FINITESETS",
         [q(join(PH[3])), q(join(PH[4]))], "blue", {}),
        (f"README § `{MOD}.tla`, the proof", [q(md(proof_para))], "blue", {}),
        ("Findings doc § 6, What the proof needed: points 1 and 2", [md(x) for x in f6[0][1][:2]], "pink", {}),
        ("Findings doc § 6: points 3 and 4, and the prover gate", [md(x) for x in f6[0][1][2:]] + [md(f6[1][1])],
         "pink", {}),
    ], size=13.5) + 50
    need(len(f6[0][1]) == 4, FIND, "§ 6 is not four points")

    # ---- band 8: not shown
    y = band(c, X0, y, "What is not shown", accent="grey")
    ns = md(notshown)
    need(ns.startswith("Not shown: ") and " See " in ns, "README.md", f"§ {MOD}.tla: 'Not shown:' does not end "
         "with its pointer to the findings doc")
    ns_items = [x.strip() for x in ns[len("Not shown: "):].rsplit(" See ", 1)[0].rstrip(".").split("; ")]
    f5, f7 = F["5"][0][1], F["7"][0][1]
    y += row_cards(c, X0, y, WW, 24, [
        (f"README § `{MOD}.tla`, Not shown (whole, by its semicolons)",
         [q(x) for x in ns_items] + [f"It ends: \"See `{FIND}`.\""], "grey", {"status": "abstracted"}),
        ("The module header, NOT SHOWN (each entry whole)", [q(x) for x in h_not], "grey",
         {"status": "abstracted"}),
        ("Findings doc § 5, What is not mapped (every point)", [md(x) for x in f5], "grey",
         {"status": "abstracted"}),
        ("Findings doc § 7, What was not checked (every point)", [md(x) for x in f7], "grey", {}),
    ], size=13.5) + 10
    need(len(f7) == 3 and POSTERS in f7[2], FIND, "§ 7: its third point is not the one on posters")
    return c
