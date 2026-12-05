"""C5 — OfficeRulesToGovernment.tla: the way out from the kernel to the authority graph. A table, not a refinement.

The table as a picture: for each of the eight step properties that hold, the kernel step in its simple case, the
act of Government.tla it is proved to be, and the edge that act fires; for each of the six rows violated on
purpose, the step in general and why there is no act. Then how the two modules are joined (G0 and G(e, x25), every
substitution), every TLC row in three groups, the nine witnesses, the eight theorems with the step lemma each rests
on, and what the findings, the README and the module headers say, whole.

Build-time reads and checks (each raises corpus.CorpusError, so the generator prints ERROR):
  - corpus.RESULTS["OfficeRulesToGovernment"]: both files parse; every row is as expected, unmutated, a PROPERTY
    row of Spec, none sampled; the digests on Modules: and Rows: are those of the files in the tree now, and the
    proof results file names the TLC results file by its current sha256;
  - the README mapping table's row for this module (README_READS, README_AS) gives the counts read from the
    results files; findings § 1's summary row gives the same rows and obligations and FLIP_TESTS;
  - the rows fall into exactly three groups, HOLDING, VIOLATED and WITNESSES, recorded here as literals with each
    row's name; their sizes are those the README paragraph states in words; the row list's rows are the results
    file's in order, its witness section holds exactly the witnesses, and its '# expected:' lines are the
    results file's Expected: line;
  - each holding step property has a theorem (Spec => P under THEOREM_ASSUME alone, so no Mut hypothesis) and no
    violated row or witness has one; each theorem is its step lemma and PTL, and no lemma names Spec;
  - the acts, the edge and the text (x25) each holding step formula names in the module are those HOLDING
    records, each act is defined in Government.tla, and they are the acts and edges of findings § 5's first
    table, which has eight rows, all "holds, proved"; its second table has six, whose first cells VIOLATED
    records;
  - the module header's PROPERTIES entries say HOLDS or VIOLATED as the results do; the header and the proof
    header have the paragraphs HEADER_SHAPE and PROOF_HEADER_SHAPE record; findings § 5 has the blocks F5_SHAPE
    records and the four reasons REASONS; findings § 6 ends with PROVER_NOTE;
  - G0 and G(e, x25) substitute for every constant and variable Government.tla declares, and the constants alike.
The acts the holding rows name that no witness denies are ACTS_WITHOUT_WITNESS: drawn red, not failed, because it
is a disagreement between the module header's sentence and its definitions.
"""
import re

from lib import Canvas, STATUS, text_width, STATE_COMPOSITION
import corpus as C

ID, SLUG = "C5", "office-rules-to-government"

W = 3400
S = 14
MOD = "OfficeRulesToGovernment"
SPEC = "specs/OfficeRulesToGovernment.tla"
PROOF = "specs/OfficeRulesToGovernment_proof.tla"
ROWS = "rows/OfficeRulesToGovernment-rows.txt"
GOV = "specs/Government.tla"
FINDINGS = "docs/OFFICE-RULES-FINDINGS-2026.12.04.md"
NBSP = " "
ARROW = "→"

# What the records are expected to say. Each is compared with them at build time.
# (step property, row, theorem, step lemma, acts of Government.tla, the edge `last` is read as, x25)
HOLDING = [
    ("SeatingIsElection", "g-seating", "SeatingIsElectionHolds", "SeatingStep",
     ["ElectPresident", "ElectVicePresident"], "Electors(o)", False),
    ("LeavingIsLeaving", "g-leaving", "LeavingIsLeavingHolds", "LeavingStep",
     ["PresidentLeaves", "VicePresidentLeaves"], "G0!NoEdge", False),
    ("SuccessionIsSucceed", "g-succession", "SuccessionIsSucceedHolds", "SuccessionStep",
     ["Succeed"], "Succession", False),
    ("VPNominationUnderXXV", "g-vpnom-xxv", "VPNominationUnderXXVHolds", "VPNominationStep",
     ["NominateVP"], "NominateEdge", True),
    ("VPConsentIsConfirm", "g-vpconsent", "VPConsentIsConfirmHolds", "VPConsentStep",
     ["ConfirmVP"], "ConfirmEdge", True),
    ("FirstImpeachment", "g-impeach-first", "FirstImpeachmentHolds", "ImpeachStep",
     ["Impeach"], "G0!ImpeachEdge(o)", False),
    ("SimpleConviction", "g-convict-simple", "SimpleConvictionHolds", "ConvictStep",
     ["Convict"], "G0!ImpeachEdge(o)", False),
    ("SimpleAcquittal", "g-acquit-simple", "SimpleAcquittalHolds", "AcquitStep",
     ["Acquit"], "G0!ImpeachEdge(o)", False),
]
# (step property, row, findings § 5's "Row that is violated" cell, the holding row beside it: the diagram's own)
VIOLATED = [
    ("TwoSeatedAtOnce", "g-twoatonce", "both offices filled in one step", "SeatingIsElection"),
    ("VPNominationIn1789", "g-vpnom-1789", "a Vice Presidential nomination on the text of 1789",
     "VPNominationUnderXXV"),
    ("VPNominationNoPresident", "g-vpnom-nopres", "the same with no President seated", "VPNominationUnderXXV"),
    ("AnyImpeachment", "g-impeach-any", "any impeachment", "FirstImpeachment"),
    ("AnyConviction", "g-convict-any", "any conviction", "SimpleConviction"),
    ("AnyAcquittal", "g-acquit-any", "any acquittal", "SimpleAcquittal"),
]
# (witness, row, the act of Government.tla it denies)
WITNESSES = [
    ("NeverElectPresident", "w-electpresident", "ElectPresident"),
    ("NeverElectVicePresident", "w-electvp", "ElectVicePresident"),
    ("NeverPresidentLeaves", "w-leaves", "PresidentLeaves"),
    ("NeverSucceed", "w-succeed", "Succeed"),
    ("NeverNominateVP", "w-nominatevp", "NominateVP"),
    ("NeverConfirmVP", "w-confirmvp", "ConfirmVP"),
    ("NeverImpeach", "w-impeach", "Impeach"),
    ("NeverConvict", "w-convict", "Convict"),
    ("NeverAcquit", "w-acquit", "Acquit"),
]
ACTS_WITHOUT_WITNESS = ["VicePresidentLeaves"]   # named by a holding row, denied by no Never... witness
THEOREM_ASSUME = ["OfficesAre"]
README_PARA = "`OfficeRulesToGovernment.tla` is the way out to the authority graph"
README_WORDS = [("holding", r"(\w+) rows hold and are proved"), ("violated", r"(\w+) rows are violated, on purpose"),
                ("witnesses", r"(\w+) witnesses show each named act is some step of the kernel's")]
README_READS = "`OfficeRules.tla`"
README_AS = "acts of `Government.tla` (a table, not a refinement)"
WORDS = {"one": 1, "two": 2, "three": 3, "four": 4, "five": 5, "six": 6, "seven": 7, "eight": 8, "nine": 9,
         "ten": 10}
FLIP_TESTS = "none: no theorem has a `Mut` hypothesis"
F1_HEAD = "## 1. Summary"
F1_BULLET = "**The way out to `Government.tla` is a table, not a refinement (§5).**"
F5_HEAD = "## 5. Out to `Government.tla`: a table"
F5_SHAPE = [
    ("p", "For the Presidency and Vice Presidency"),
    ("table", "| Kernel step, in its simple case | Act of `Government.tla` | Edge | Row |"),
    ("table", "| Row that is violated | Why there is no act |"),
    ("p", "What stands between this and a refinement:"),
    ("ol", "**`Government.tla` has no persons.**"),
    ("p", "Each proved row is an implication between two states"),
]
REASONS = ["**`Government.tla` has no persons.**", "**It records the edge fired in `last`.**",
           "**It tries an office; the kernel tries a person.**",
           "**Every other office is created by a bill passed and signed.**"]
F6_HEAD = "## 6. What the prover caught"
PROVER_NOTE = ("**A parameterized instance works in the pinned prover**, with one warning: the instanced module's "
               "assumptions become axioms it hides.")
HEADER_SHAPE = ["Which steps of OfficeRules.tla are acts of Government.tla", "THIS IS NOT A REFINEMENT",
                "THE MAPPING, for the two offices the text itself creates.", "PROPERTIES, each an action property.",
                "WITNESSES, each to be VIOLATED", "NOT ASKED:"]
PROOF_HEADER_SHAPE = ["TLAPS proofs for OfficeRulesToGovernment.tla", "THEOREMS, each Spec => P",
                      "No theorem here uses Spec beyond its form.", "WHAT EACH PROOF RESTS ON.",
                      "The instance is parameterized"]
HEADER_SAME = "the same for Acquit."      # the one PROPERTIES entry that says neither HOLDS nor VIOLATED
ROW_SECTION = "witnesses: each act named above is some step here"
OFFICES = 'Offices = {"Executive", "VicePresident"}'
SOME_ACT = "SomeAct(TRUE)"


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
    return [f"`{ln.replace(' ', NBSP)}`" for ln in text.split("\n")]


def verdict(r):
    return f"[[{'teal' if r['verdict'] == 'HOLDS' else 'red'}|{r['verdict']}]]"


def names(xs, sep=", "):
    return sep.join(f"`{x}`" for x in xs)


# ---------------------------------------------------------------------------------------------- markdown records
def md_blocks(rel, head):
    """A '## ' section of a markdown record as blocks: ("p", text), ("table", header, rows), ("ul", items),
    ("ol", items) or ("code", lines)."""
    lines = C.read(rel).splitlines()
    need(head in lines, rel, f"no heading {head!r}")
    i = lines.index(head)
    j = next((k for k in range(i + 1, len(lines)) if lines[k].startswith("## ")), None)
    need(j, rel, f"{head!r} has no end")
    blocks, cur = [], []
    for ln in lines[i + 1:j] + [""]:
        if ln.strip() and ln.strip() != "---":
            cur.append(ln)
            continue
        if not cur:
            continue
        if cur[0].startswith("|"):
            need(len(cur) > 2 and cur[1].startswith("|---"), rel, f"table {cur[0]!r} has no rule line or no row")
            ncols = cur[0].count("|") - 1
            rows = [[x.strip() for x in r.strip().strip("|").split("|")] for r in cur[2:]]
            need(all(len(r) == ncols for r in rows), rel, f"a row of table {cur[0]!r} does not have {ncols} cells")
            blocks.append(("table", cur[0], rows))
        elif cur[0].startswith("- ") or re.match(r"\d+\. ", cur[0]):
            kind = "ul" if cur[0].startswith("- ") else "ol"
            start = re.compile(r"- " if kind == "ul" else r"\d+\. ")
            items = []
            for r in cur:
                m = start.match(r)
                if m:
                    items.append([r[m.end():]])
                else:
                    need(r.startswith("  "), rel, f"list line not indented: {r!r}")
                    items[-1].append(r)
            blocks.append((kind, [join(x) for x in items]))
        elif cur[0].startswith("```"):
            blocks.append(("code", cur))
        else:
            blocks.append(("p", join(cur)))
        cur = []
    return blocks


def shaped(blocks, shape, rel, head):
    need(len(blocks) == len(shape), rel, f"{head}: {len(blocks)} blocks, the diagram draws {len(shape)}")
    for b, (kind, start) in zip(blocks, shape):
        first = b[1][0] if kind in ("ul", "ol") else b[1]
        need(b[0] == kind and first.startswith(start), rel,
             f"{head}: expected a {kind} starting {start!r}, found a {b[0]} starting {first[:40]!r}")
    return blocks


def readme_para():
    lines = C.read("README.md").splitlines()
    i = next((k for k, ln in enumerate(lines) if ln.startswith(README_PARA)), None)
    need(i is not None, "README.md", f"no paragraph beginning {README_PARA!r}")
    j = i
    while j < len(lines) and lines[j].strip():
        j += 1
    return join(lines[i:j])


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
    """The header comment's paragraphs (blank-line separated) as lists of lines, checked against `shape`."""
    paras, cur = [], []
    for ln in comment_lines(rel) + [""]:
        if ln.strip():
            cur.append(ln)
        elif cur:
            paras.append(cur)
            cur = []
    need(len(paras) == len(shape), rel, f"the header has {len(paras)} paragraphs, the diagram draws {len(shape)}")
    for lines, start in zip(paras, shape):
        need(join(lines).startswith(start), rel,
             f"header: expected a paragraph starting {start!r}, found {join(lines)[:40]!r}")
    return paras


def header_entries(lines, rel):
    """A header paragraph's lead and its entries: one or more names three spaces in, their text, and the lines
    indented further that continue it. Returns (lead, [([names], text)])."""
    lead, entries = [], []
    for ln in lines:
        m = re.match(r"^   ((?:\w+, )*\w+)\s+(\S.*)$", ln)
        if m and not ln.startswith("    "):
            entries.append([m.group(1).split(", "), [m.group(2)]])
        elif entries:
            need(re.match(r"^\s{6,}\S", ln), rel, f"header: a line after an entry is not its continuation: {ln!r}")
            entries[-1][1].append(ln)
        else:
            lead.append(ln)
    return join(lead), [(a, join(b)) for a, b in entries]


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


_GACT = re.compile(r"(?<![\w!])G\(((?:[^()]|\([^()]*\))+?), (TRUE|FALSE)\)!(\w+)")
_EDGEDEF = re.compile(r'^(\w+)(?:\(o\))?\s*==\s*G0!Txt\("(\w+)", (o|"\w+"), "(\w+)", "(\w+)"\)$')
_OF = ("ImpeachOf", "ConvictOf", "AcquitOf")


def gacts(defs, name):
    """The acts of Government.tla a definition names: [(edge expression, x25, act)], through ImpeachOf, ConvictOf
    and AcquitOf where it names them."""
    need(name in defs, SPEC, f"no definition of {name}")
    text = defs[name][0].split("==", 1)[1]
    for o in _OF:
        if re.search(rf"\b{o}\(", text):
            need(o in defs, SPEC, f"no definition of {o}")
            text += "\n" + defs[o][0].split("==", 1)[1]
    return [(e, x == "TRUE", a) for e, x, a in _GACT.findall(text)]


def with_list(text, rel, name):
    """The substitutions of an 'INSTANCE Government WITH ...' definition, in order: [(name, expression)]."""
    need("INSTANCE Government WITH" in text, rel, f"{name} is not 'INSTANCE Government WITH ...'")
    body = join([text.split("INSTANCE Government WITH", 1)[1]])
    parts = re.split(r",\s*(?=\w+\s*<-)", body)
    out = []
    for p_ in parts:
        m = re.fullmatch(r"(\w+)\s*<-\s*(.+)", p_.strip())
        need(m, rel, f"{name}: a substitution does not parse: {p_[:40]!r}")
        out.append((m.group(1), m.group(2)))
    return out


def gov_declared():
    """Government.tla's declared constants and variables, in order: [(name, kind, its comment)]."""
    text = C.read(GOV)
    out = []
    for m in re.finditer(r"^(CONSTANTS?|VARIABLES?)\n((?:  .*\n)+)", text, re.M):
        kind = "constant" if m.group(1).startswith("CONSTANT") else "variable"
        for ln in m.group(2).splitlines():
            d = re.match(r"^\s+(\w+),?\s*(?:\\\*\s*(.*))?$", ln)
            need(d, GOV, f"a declaration line does not parse: {ln!r}")
            out.append((d.group(1), kind, (d.group(2) or "").strip()))
    need(out, GOV, "no CONSTANTS or VARIABLES block of the shape read")
    return out


def read_spec():
    spec = C.read(SPEC)
    defs = definitions(SPEC)
    need(re.search(r"^EXTENDS OfficeRules$", spec, re.M), SPEC, "does not read 'EXTENDS OfficeRules'")
    edges = {}
    for name, (text, _) in defs.items():
        m = _EDGEDEF.match(join([text]))
        if m:
            edges[m.group(1)] = (m.group(2), m.group(3).strip('"'), m.group(4), m.group(5))
    need(list(edges) == ["Electors", "Succession", "NominateEdge", "ConfirmEdge"], SPEC,
         f"the edges defined by G0!Txt are {list(edges)}")
    for p_ in [h[0] for h in HOLDING] + [v[0] for v in VIOLATED]:
        need(p_ in defs and join([defs[p_][0]]) == f"{p_} == [][{p_}Step]_vars" and p_ + "Step" in defs, SPEC,
             f"{p_} is not '[][{p_}Step]_vars' with {p_}Step defined")
    return spec, defs, edges


def read_proof(P, pf):
    text = C.read(PROOF)
    need(re.search(r"^EXTENDS OfficeRulesToGovernment, TLAPS$", text, re.M), PROOF,
         "does not read 'EXTENDS OfficeRulesToGovernment, TLAPS'")
    m = re.search(r"^OfficesAre == (.+)$", text, re.M)
    need(m and m.group(1) == OFFICES, PROOF, f"OfficesAre is not {OFFICES!r}")
    lem = {}
    for m in re.finditer(r"^LEMMA (\w+) ==(.*?)\n(?=\n|-{4,}|={4,})", text, re.M | re.S):
        lines = ("LEMMA " + m.group(1) + " ==" + m.group(2)).split("\n")
        k = next((i for i, ln in enumerate(lines) if ln.startswith(("BY", "<1>"))), None)
        need(k, PROOF, f"lemma {m.group(1)} has no proof")
        lem[m.group(1)] = ("\n".join(lines[:k]), "\n".join(lines[k:]))
    need(list(lem) == P["lemmas"], pf, f"its lemmas are not those of the proof module, in order: {list(lem)}")
    need(not any(re.search(r"\bSpec\b", a + b) for a, b in lem.values()), PROOF, "a lemma names Spec")
    cites = {k: [x for x in P["lemmas"] if x != k and re.search(rf"\b{x}\b", b)] for k, (a, b) in lem.items()}
    thm = {}
    for m in re.finditer(r"^THEOREM (\w+) == ASSUME OfficesAre PROVE Spec => (\w+)\n<1>1\. (\w+)\n  BY (\w+)\n"
                         r"<1> QED\n  BY <1>1, PTL DEF (\w+)$", text, re.M):
        need(m.group(2) == m.group(5) and m.group(3) == m.group(2) + "Step", PROOF,
             f"{m.group(1)} is not its step formula and PTL")
        need(join([lem[m.group(4)][0]]) == f"LEMMA {m.group(4)} == ASSUME OfficesAre PROVE {m.group(3)}", PROOF,
             f"lemma {m.group(4)} is not 'ASSUME OfficesAre PROVE {m.group(3)}'")
        thm[m.group(1)] = dict(prop=m.group(2), lemma=m.group(4), qed=f"BY <1>1, PTL DEF {m.group(5)}")
    need(list(thm) == [t_["name"] for t_ in P["theorems"]] and len(re.findall(r"^THEOREM ", text, re.M)) == len(thm),
         PROOF, "its theorems are not those of the proof results file, each of the shape read")
    m = re.search(r'G0!ImpeachEdge\(o\) = G0!Txt\("(\w+)", o, "(\w+)", "(\w+)"\)', lem["ImpeachEdgeFacts"][0])
    need(m, PROOF, "ImpeachEdgeFacts does not state the impeachment edge as read")
    return lem, cites, thm, (m.group(1), "o", m.group(2), m.group(3))


def read_all():
    tf, pf = C.RESULTS[MOD]
    t, p = C.tlc_results(tf), C.proof_results(pf)
    need(t["as_expected"] == t["total"] and not t["not"] and not t["error"] and all(r["ok"] for r in t["rows"]),
         tf, "not every row is as expected")
    need(all(r["mut"] == "none" and r["spec"] == "Spec" and r["kind"] == "PROPERTY" and not r["sampled"]
             and not r["overrides"] for r in t["rows"]), tf,
         "a row that is mutated, sampled, of another spec, not a PROPERTY row, or with constants of its own")
    for res, rel in ((t, tf), (p, pf)):
        for f, digest in res["modules"].items():
            need(C.sha256(f"specs/{f}") == digest, rel, f"{f} has moved since it was checked")
    need(set(t["modules"]) == {"OfficeRules.tla", "Government.tla", f"{MOD}.tla"}, tf,
         "its Modules: line names other modules")
    need(set(p["modules"]) == set(t["modules"]) | {f"{MOD}_proof.tla"}, pf, "its Modules: line names other modules")
    need(C.sha256(t["rows_file"]) == t["rows_sha"] and t["rows_file"] == ROWS, tf, "the row list has moved")
    need(p["tlc_file"] == tf and C.sha256(tf) == p["tlc_sha"], pf, f"does not name {tf} at its current digest")
    need(p["module"] == MOD, pf, f"is not {MOD}_proof's")
    mp = C.readme_mappings()[MOD]
    read = dict(rows=t["total"], witnesses=len(C.witnesses(t)), obligations=p["obligations"])
    for k, v in read.items():
        need(mp[k] == v, "README.md", f"mapping table: {MOD} {k} is {mp[k]}, the results files give {v}")
    need(mp["reads"] == README_READS and mp["as_"] == README_AS, "README.md",
         f"mapping table: {MOD} reads {mp['reads']!r} as {mp['as_']!r}")
    return tf, pf, t, p, mp


def read_rows(T, tf):
    """The row list: each row's expected verdict, and that its one section holds exactly the witnesses."""
    exp, sect, cur = {}, {}, None
    for ln in C.read(ROWS).splitlines():
        if ln.startswith("# --- "):
            cur = ln[6:].strip()
            continue
        if not ln.strip() or ln.startswith("#"):
            continue
        f = ln.split()
        need(len(f) == 6, ROWS, f"row does not parse: {ln[:60]!r}")
        exp[f[0]], sect[f[0]] = f[5], cur
    need(list(exp) == [r["name"] for r in T["rows"]], tf, "its rows are not the row list's, in order")
    need(all(exp[r["name"]] == r["verdict"] for r in T["rows"]), tf, "a verdict is not the row list's expected one")
    return exp, sect


# ---------------------------------------------------------------------------------------------- the diagram
def edge_text(e):
    if e is None:
        return "none (`NoEdge`)"
    return f"{e[0]} {ARROW} {'office' if e[1] == 'o' else e[1]}, `{e[3]}`"


def edge_box(c, x, y, w, h, e, lines, draw=True):
    """The edge an act fires, as two nodes and an arrow, and what the records say of it. Returns the height it
    needs."""
    inner = w - 32
    nw, nh = 214, 46
    ph = sum(c.para(0, 0, inner, s, 13, draw=False) + 2 for s in lines)
    if not draw:
        return 16 + nh + 18 + ph + 8
    c.rect(x, y, w, h, "teal", tint=False)
    ny = y + 16
    if e is None:
        c.rect(x + 16, ny, nw, nh, "grey", dash="2 3")
        c.text(x + 16 + nw / 2, ny + 28, "no edge", 14, "grey", anchor="middle", bold=True)
        c.text(x + 16 + nw + 22, ny + 28, "the act fires none: it sets `last' = NoEdge`", 13.5, "muted")
    else:
        fa = "brown" if e[0] == "States" else "teal"
        c.rect(x + 16, ny, nw, nh, fa)
        c.text(x + 16 + nw / 2, ny + 28, e[0], 14, fa, anchor="middle", bold=True)
        tx = x + w - 16 - nw
        c.rect(tx, ny, nw, nh, "teal")
        c.text(tx + nw / 2, ny + 28, "the office `o`" if e[1] == "o" else e[1], 14, "teal", anchor="middle", bold=True)
        c.arrow([(x + 16 + nw + 6, ny + nh / 2), (tx - 6, ny + nh / 2)], "teal",
                dash="7 5" if e[2] == "Control" else None, label=f"`{e[3]}` · {e[2]}", lsize=13)
    py = ny + nh + 18
    for s in lines:
        py += c.para(x + 16, py, inner, s, 13) + 2
    return h


def build():
    tf, pf, T, P, mp = read_all()
    exp, sect = read_rows(T, tf)
    spec, defs, edges = read_spec()
    lem, cites, thm, imp_edge = read_proof(P, pf)
    by_name = {r["name"]: r for r in T["rows"]}
    by_prop = {r["prop"]: r for r in T["rows"]}
    need(len(by_prop) == len(T["rows"]), tf, "a property is run twice")

    # ---- the three groups
    hold_rows = [r for r in T["rows"] if r["verdict"] == "HOLDS"]
    wit_rows = C.witnesses(T)
    viol_rows = [r for r in T["rows"] if r["verdict"] == "COUNTEREXAMPLE" and r not in wit_rows]
    need(len(hold_rows) + len(viol_rows) + len(wit_rows) == T["total"], tf, "a row is in none of the three groups")
    need([(r["prop"], r["name"]) for r in hold_rows] == [(h[0], h[1]) for h in HOLDING], tf,
         f"the rows that hold are {[r['prop'] for r in hold_rows]}, not HOLDING")
    need([(r["prop"], r["name"]) for r in viol_rows] == [(v[0], v[1]) for v in VIOLATED], tf,
         f"the violated rows that are not witnesses are {[r['prop'] for r in viol_rows]}, not VIOLATED")
    need([(r["prop"], r["name"]) for r in wit_rows] == [(w_[0], w_[1]) for w_ in WITNESSES]
         and all(r["verdict"] == "COUNTEREXAMPLE" for r in wit_rows), tf,
         f"the witnesses are {[r['prop'] for r in wit_rows]}, not WITNESSES, or one is not violated")
    need(all((sect[r["name"]] == ROW_SECTION) == (r in wit_rows) for r in T["rows"])
         and all(r["name"].startswith("w-") == (r in wit_rows) and r["name"][:2] in ("g-", "w-")
                 for r in T["rows"]), ROWS, f"the section {ROW_SECTION!r} does not hold exactly the witnesses")
    sizes = dict(holding=len(hold_rows), violated=len(viol_rows), witnesses=len(wit_rows))
    rpara = readme_para()
    for k, pat in README_WORDS:
        m = re.search(pat, rpara, re.I)
        need(m and WORDS.get(m.group(1).lower()) == sizes[k], "README.md",
             f"the paragraph on {MOD}.tla does not state {sizes[k]} {k} rows in words ({pat!r})")
    need("It is a table, not a refinement:" in rpara, "README.md", "the paragraph does not say 'a table, not a "
         "refinement'")

    # ---- theorems: one for each holding step property, none for any other row
    thms = P["theorems"]
    need(all(t_["assume"] == THEOREM_ASSUME and not any("Mut" in a for a in t_["assume"]) for t_ in thms), pf,
         f"a theorem's hypotheses are not {THEOREM_ASSUME}")
    proved = {}
    for t_ in thms:
        m = re.fullmatch(r"Spec => (\w+)", t_["prove"])
        need(m and m.group(1) not in proved and thm[t_["name"]]["prop"] == m.group(1), pf,
             f"{t_['name']}: PROVE is not 'Spec => P' for a property of its own")
        proved[m.group(1)] = t_["name"]
    need(proved == {h[0]: h[2] for h in HOLDING} and all(thm[h[2]]["lemma"] == h[3] for h in HOLDING), pf,
         "the theorems are not one for each holding step property, each by the step lemma HOLDING records")
    need(not any(r["prop"] in proved for r in viol_rows + wit_rows), pf, "a violated row or a witness has a theorem")

    # ---- the acts and edges, from the module, against the literals
    def edge_of(expr):
        if expr == "G0!NoEdge":
            return None
        if expr == "G0!ImpeachEdge(o)":
            return imp_edge
        m_ = re.fullmatch(r'(\w+)(?:\((o|"\w+")\))?', expr)
        need(m_ and m_.group(1) in edges, SPEC, f"an edge the diagram does not know: {expr}")
        e = edges[m_.group(1)]
        return (e[0], m_.group(2).strip('"') if m_.group(2) and m_.group(2) != "o" else e[1], e[2], e[3])

    gov = C.read(GOV)
    for p_, _, _, _, acts, expr, x25 in HOLDING:
        got = gacts(defs, p_ + "Step")
        need([a for _, _, a in got] == acts and {(e, x) for e, x, _ in got} == {(expr, x25)}, SPEC,
             f"{p_}Step names {got}, not {acts} on {expr} with x25 = {x25}")
        for a in acts:
            need(re.search(rf"^{a}(?:\(n\))? ==$", gov, re.M), GOV, f"no action {a}")
    for a in ("PresidentLeaves", "VicePresidentLeaves"):
        need(re.search(rf"^{a} ==\n(?:  .*\n)*?  /\\ last' = NoEdge\n", gov, re.M), GOV,
             f"{a} does not set last' = NoEdge")
    need(re.search(r'^ImpeachEdge\(n\) ==\n  IF n \\in \{"Executive", "VicePresident", "Judiciary"\}\n'
                   r'    THEN Txt\("Congress", n, "Control", "Impeach"\)$', gov, re.M), GOV,
         "ImpeachEdge is not as the proof's ImpeachEdgeFacts reads it")
    acts_named = [a for h in HOLDING for a in h[4]]
    wit_act = {}
    for w_, _, act in WITNESSES:
        got = gacts(defs, w_)
        need([a for _, _, a in got] == [act] and join([defs[w_][0]]).startswith(f"{w_} == [][~"), SPEC,
             f"{w_} does not deny {act} alone")
        wit_act[act] = (w_, got[0][0], got[0][1])
    need(set(wit_act) <= set(acts_named), SPEC, "a witness denies an act no holding row names")
    unwitnessed = [a for a in acts_named if a not in wit_act]
    need(unwitnessed == ACTS_WITHOUT_WITNESS, SPEC,
         f"the acts the holding rows name that no witness denies are {unwitnessed}, not {ACTS_WITHOUT_WITNESS}")

    # ---- the findings
    f5 = shaped(md_blocks(FINDINGS, F5_HEAD), F5_SHAPE, FINDINGS, "§ 5")
    f5_intro, tab1, tab2, f5_between, reasons, f5_close = (f5[0][1], f5[1][2], f5[2][2], f5[3][1], f5[4][1],
                                                           f5[5][1])
    need(len(tab1) == len(HOLDING) and len(tab2) == len(VIOLATED), FINDINGS,
         f"§ 5: the tables have {len(tab1)} and {len(tab2)} rows, the groups {len(HOLDING)} and {len(VIOLATED)}")
    prev = None
    for row, h in zip(tab1, HOLDING):
        need(re.findall(r"`(\w+)`", row[1]) == h[4], FINDINGS, f"§ 5: the acts of row {row[0]!r} are not {h[4]}")
        want = edge_text(edge_of(h[5]))
        need(row[2] == want or (row[2] == "the same" and prev == want), FINDINGS,
             f"§ 5: the edge of row {row[0]!r} is {row[2]!r}, the module gives {want!r}")
        prev = want
        need(row[3] == "holds, proved", FINDINGS, f"§ 5: row {row[0]!r} is not 'holds, proved'")
    need([r[0] for r in tab2] == [v[2] for v in VIOLATED], FINDINGS,
         "§ 5: the second table's rows are not those VIOLATED records, in order")
    need(len(reasons) == len(REASONS) and all(r.startswith(s) for r, s in zip(reasons, REASONS)), FINDINGS,
         "§ 5: the numbered reasons are not the four REASONS records")
    f1 = md_blocks(FINDINGS, F1_HEAD)
    need([b[0] for b in f1] == ["ul", "table"], FINDINGS, "§ 1 is not a list and a table")
    f1_bullet = [b for b in f1[0][1] if b.startswith(F1_BULLET)]
    need(len(f1_bullet) == 1, FINDINGS, f"§ 1: no bullet starting {F1_BULLET!r}")
    f1_row = [r for r in f1[1][2] if r[0] == f"`{MOD}.tla`"]
    need(len(f1_row) == 1 and f1_row[0][1:] == [str(T["total"]), str(P["obligations"]), FLIP_TESTS], FINDINGS,
         f"§ 1: the summary row for {MOD}.tla is not the results' counts and {FLIP_TESTS!r}")
    f6 = md_blocks(FINDINGS, F6_HEAD)
    need(f6[-1][0] == "ul" and f6[-1][1][-1] == PROVER_NOTE, FINDINGS, "§ 6 does not end with PROVER_NOTE")

    # ---- the headers
    H = header_paras(SPEC, HEADER_SHAPE)
    PH = header_paras(PROOF, PROOF_HEADER_SHAPE)
    h_open, h_not, h_map, h_wit, h_notasked = join(H[0]), join(H[1]), join(H[2]), join(H[4]), join(H[5])
    h_lead, h_entries = header_entries(H[3], SPEC)
    hentry = {}
    for ns, txt in h_entries:
        for x in ns:
            need(x not in hentry, SPEC, f"header: two entries for {x}")
            hentry[x] = (txt, ns)
    need(sorted(hentry) == sorted(r["prop"] for r in hold_rows + viol_rows), SPEC,
         "header, PROPERTIES: the entries are not the fourteen step properties")
    for r in hold_rows + viol_rows:
        txt = hentry[r["prop"]][0]
        says = [w_ for w_, mark in (("HOLDS", "HOLDS."), ("COUNTEREXAMPLE", "VIOLATED:")) if mark in txt]
        need(says == [r["verdict"]] or txt == HEADER_SAME, SPEC,
             f"header, PROPERTIES: the entry for {r['prop']} does not say what its row gives ({r['verdict']})")
    ph_thms = re.findall(r"\b\w+Holds\b", join(PH[1]))
    need(ph_thms == [t_["name"] for t_ in thms], PROOF, "header, THEOREMS: the names are not the theorems proved")
    exp_lines = [ln[len("# expected: "):] for ln in C.read(ROWS).splitlines() if ln.startswith("# expected: ")]
    need(" ".join(exp_lines) == T["expected"], ROWS, "the '# expected:' lines are not the results file's Expected:")
    const_lines = [ln[len("# const: "):] for ln in C.read(ROWS).splitlines() if ln.startswith("# const: ")]
    need("; ".join(const_lines) == T["constants"].split(" (")[0] and OFFICES in const_lines, ROWS,
         "the '# const:' lines are not the results file's Constants: line, or Offices is not the two offices")

    # ---- the instances
    g0, g1 = with_list(defs["G0"][0], SPEC, "G0"), with_list(defs["G"][0], SPEC, "G(e, x25)")
    need(defs["G"][0].startswith("G(e, x25) =="), SPEC, "G is not G(e, x25)")
    decl = gov_declared()
    need([k for k, _ in g0] == [k for k, _ in g1] == [d[0] for d in decl], SPEC,
         "G0 and G(e, x25) do not substitute for every constant and variable Government.tla declares, in its order")
    need(all(dict(g0)[d[0]] == dict(g1)[d[0]] for d in decl if d[1] == "constant"), SPEC,
         "G0 and G(e, x25) give Government.tla's constants different values")
    need(dict(g1)["last"] == "e" and dict(g1)["amendment"] == "Am(x25)", SPEC, "G(e, x25) does not read last as e")

    nh_, nv, nw_ = len(hold_rows), len(viol_rows), len(wit_rows)
    c = Canvas(ID, "`OfficeRulesToGovernment.tla`: the way out from the kernel to the authority graph, for the "
               "Presidency and the Vice Presidency — a table, not a refinement",
               "\"THIS IS NOT A REFINEMENT, and the rows show why it cannot be one as the two modules stand. It is "
               "a table: for each kind of step here, the act there, where there is one, and a counterexample where "
               f"there is not.\" (module header). **TLC checks {T['total']} rows, every one as expected: "
               f"{nh_} step properties hold, {nv} are violated on purpose, and {nw_} `Never…` witnesses are "
               f"violated as a witness must be. TLAPS proves the {len(thms)} that hold, in "
               f"{n(P['obligations'])} obligations**, each under `OfficesAre` and no hypothesis on `Mut`. No "
               "`Spec => G!Spec` is stated, checked or proved. This is an exercise, not law (README, opening).",
               W, "README.md (opening; § How the specs are written and checked: the words, the mapping table; § "
               f"OfficeRules.tla: the paragraph on {MOD}.tla); {SPEC} (header, every paragraph; G0 and G(e, x25); "
               f"every definition drawn, and the comment above it); {PROOF} (header, every paragraph; OfficesAre; "
               f"every theorem and lemma); {ROWS} (header, rows, section); {tf}; {pf}; {FINDINGS} (§ 1: the "
               "bullet and the summary table's row; § 5, whole; § 6: the last bullet); specs/Government.tla (its "
               "declarations, the acts named, ImpeachEdge, NoEdge); specs/ and rows/ digests compared at build "
               "time", state=STATE_COMPOSITION, pin=C.PIN_COMPOSITION)
    X0, X1 = c.x0, c.x1
    WW = X1 - X0
    y = c.y

    # ---- status strip
    items = [(f"{MOD}.tla", [("checked", f"{T['total']} rows, all as expected"),
                             ("proved", f"{n(P['obligations'])} obligations, {len(thms)} theorems")]),
             ("What it is", [(("a table, not a refinement: no Spec => G!Spec", "red", "6 4"), "")]),
             ("Rows that hold", [("checked", f"{nh_} step properties"), ("proved", f"each of the {nh_}")]),
             ("Rows violated on purpose", [((f"{nv} COUNTEREXAMPLE, as expected: checked, no theorem", "red",
                                             None), "")]),
             ("Witnesses", [("checked", f"{nw_} violated, as required; never proved")]),
             ("Mutations", [(("none: every row is Mut=none", "violet", None), "")]),
             ("Flip tests", [(("none: no theorem has a Mut hypothesis", "grey", None), "")]),
             ("Sampled rows", [(("none", "grey", "4 3"), "")]),
             ("Not asked (module header)", [("abstracted", "any office created by statute …")])]
    y = status_strip(c, X0, X1, y, items)
    y += c.para(X0, y, WW, "**Checked** means TLC explored every reachable state at the constants in the row list. "
                "**Proved** means TLAPS discharged every obligation for every value of the constants the module's "
                "named assumptions admit. \"None of these is a claim about law or practice\" (README § How the "
                "specs are written and checked). A proved row here is an implication: **if** a step of the kernel "
                "is of the kind named, **then** it is the act named. It does not say the step occurs; that is the "
                "witnesses', and TLC's. Flip tests: findings § 1's summary table says "
                f"{q(md(FLIP_TESTS))} of this module (checked against the proof results file at build time).",
                14.5, "muted") + 34

    # ---- band 1: the table, as a picture
    y = band(c, X0, y, f"The table: {nh_} kinds of kernel step, each in its simple case, proved to be a named act "
             "of `Government.tla` on a named edge")
    LW, GAP, PADR = 1010, 640, 24
    xl = X0 + PADR
    xa0, xa1 = X0 + LW + 2 * PADR, X0 + LW + 2 * PADR + GAP
    xr = xa1 + PADR
    AW = 760
    xe = xr + AW + 24
    EW = X1 - PADR - xe

    def witness_line(a):
        if a in wit_act:
            return f"`{a}` occurs: witness `{wit_act[a][0]}` is violated (checked, not proved)."
        return f"`{a}`: [[red|no witness denies it]], so no row shows it is some step of the kernel's."

    prow = []
    for (p_, rn, th, lm, acts, expr, x25), frow in zip(HOLDING, tab1):
        e = edge_of(expr)
        left = (f"`{p_}`", code(defs[p_ + "Step"][0]) +
                [f"Module header: {q(hentry[p_][0])}" +
                 (f" (the entry for {', '.join(hentry[p_][1])})" if len(hentry[p_][1]) > 1 else "")],
                md(frow[0]))
        text = "the text with Amend. XXV ratified" if x25 else "the text of 1789"
        act = (" or ".join(f"`{a}`" for a in acts),
               [f"Read through `G({expr}, {'TRUE' if x25 else 'FALSE'})`: the graph is {text} (`Am`), and `last` is "
                f"read as `{expr}`.",
                f"The step formula is lemma `{lm}`, of any two states (proved); it cites "
                + (names(cites[lm]) if cites[lm] else "no other lemma") + "."] + [witness_line(a) for a in acts])
        if e is None:
            elines = ["`G0!NoEdge`: `Government.tla`'s `NoEdge`, which is no edge of the graph. Leaving office "
                      "is \"Not an exercise of anyone's authority\" (`Government.tla`, the comment above "
                      "`PresidentLeaves`).", f"Findings § 5, Edge: {q(md(frow[2]))}"]
        elif expr == "G0!ImpeachEdge(o)":
            elines = [f"`{expr} = G0!Txt(\"{e[0]}\", o, \"{e[2]}\", \"{e[3]}\")` (lemma `ImpeachEdgeFacts`, "
                      "proved, with its membership in the text of 1789).",
                      f"Findings § 5, Edge: {q(md(frow[2]))}"]
        else:
            elines = code(join([defs[expr.split("(")[0]][0]])) + [
                f"In {text}: lemma `{'TextXXV' if x25 else 'Text1789'}` (proved). Findings § 5, Edge: "
                f"{q(md(frow[2]))}"]
        prow.append((p_, rn, th, lm, left, act, e, elines))
    need("Not an exercise of anyone's authority." in gov, GOV, "the comment above PresidentLeaves moved")
    for (_, _, _, lm, _, _, _, _), h in zip(prow, HOLDING):
        need(("TextXXV" in cites[lm] or "Text1789" in cites[lm] or "ImpeachEdgeFacts" in cites[lm])
             == (h[5] != "G0!NoEdge"), PROOF, f"{lm}: what it cites for the edge is not as drawn")
        if h[5] in ("Electors(o)", "Succession", "NominateEdge", "ConfirmEdge"):
            need(("TextXXV" if h[6] else "Text1789") in cites[lm], PROOF, f"{lm} does not cite the text lemma drawn")
    heights = []
    for p_, rn, th, lm, left, act, e, elines in prow:
        heights.append(max(c.card(0, 0, LW, left[0], left[1], sub=left[2], draw=False, size=13.5, bullets=False),
                           c.card(0, 0, AW, act[0], act[1], draw=False, size=13.5),
                           edge_box(c, 0, 0, EW, 0, e, elines, draw=False)))
    top = y + 14
    total = sum(heights) + 22 * (len(heights) - 1) + 40 + 26
    mark = c.open_anchor("mapping", explicit=True)
    c.region(X0, top, LW + 2 * PADR, total, "`OfficeRules.tla`, the kernel: a step, in its simple case (the step "
             "formula as the mapping writes it)", "teal")
    c.region(xa1, top, X1 - xa1, total, "`Government.tla`, the authority graph: the act the step is, and the edge "
             "that act fires (`last`)", "teal")
    cy = top + 40
    for (p_, rn, th, lm, left, act, e, elines), h in zip(prow, heights):
        r = by_name[rn]
        c.card(xl, cy, LW, left[0], left[1], "teal", sub=left[2], h=h, size=13.5, bullets=False)
        c.card(xr, cy, AW, act[0], act[1], "teal", h=h, size=13.5)
        edge_box(c, xe, cy, EW, h, e, elines)
        c.arrow([(xa0 - PADR + 6, cy + h / 2), (xa1 + PADR - 6, cy + h / 2)], "blue", sw=2.6,
                label=f"row `{rn}`: {r['verdict']} · {n(r['states'])} distinct states — checked\n"
                f"theorem `{th}` — proved, under `OfficesAre`", lsize=13.5)
        cy += h + 22
    c.close_anchor(mark, X0, top, WW, total, "blue")
    y = top + total + 16
    y += c.legend(X0, y, [("arrow", "blue", "is proved to be (a step property that holds: checked by TLC and "
                           "proved by TLAPS)"),
                          ("arrow", "teal", "an edge of the text the act fires (a `Select` edge)"),
                          ("arrow", "teal", "a `Control` edge (impeachment: removal)", "7 5"),
                          ("box", "teal", "the mechanism: a step of the kernel, an act of the graph"),
                          ("box", "brown", "the States: an actor outside the three branches")]) + 20
    y += c.para(X0, y, WW, "Left: the property's name, findings § 5's \"Kernel step, in its simple case\" cell, the "
                "step formula as the module writes it, and the module header's entry. Right: the act or acts the "
                "formula's consequent names, and the edge its `G(e, x25)` reads `last` as, both read from the "
                "module at build time and compared with findings § 5's first table. Each arrow is one row of the "
                "TLC results and one theorem of the proof results.", 13.5, "muted") + 40

    # ---- band 2: the six violated rows
    y = band(c, X0, y, f"The {nv} rows violated on purpose: the step in general, and why there is no act. They are "
             "\"the reasons no refinement exists as the modules stand\" (findings § 1)", "red")
    need("they are the reasons no refinement exists as the modules stand" in f1_bullet[0], FINDINGS,
         "§ 1: the bullet's sentence on the six rows moved")
    RW = X1 - PADR - xr
    vrow = []
    for (p_, rn, cell, pair), frow in zip(VIOLATED, tab2):
        got = gacts(defs, p_ + "Step")
        if got:
            asks = "The row asks that the step be " + " or ".join(
                f"`{a}` read through `G({e_}, {'TRUE' if x else 'FALSE'})`" for e_, x, a in got) + (
                    " for some office `o`." if any("(o)" in e_ for e_, _, _ in got) else ".")
        else:
            need(SOME_ACT in defs[p_ + "Step"][0] and join([defs["SomeAct"][0]]) ==
                 "SomeAct(x25) == \\E e \\in Text(x25) : G(e, x25)!Next", SPEC, f"{p_}Step names no act and not "
                 f"{SOME_ACT}")
            asks = (f"The row asks only that the step be some step of `Government.tla`'s `Next`, on any edge of "
                    f"the text with Amend. XXV ratified or on `NoEdge`: `{SOME_ACT}`.")
        txt = hentry[p_][0]
        why = txt.split("VIOLATED: ", 1)[1] if "VIOLATED: " in txt else None
        body = [f"Findings § 5, Why there is no act: {q(md(frow[1]))}",
                ("Module header: " + q("VIOLATED: " + why)) if why else
                f"Module header: {q(txt)} (the entry for {', '.join(hentry[p_][1])}; `AnyConviction`'s reads "
                + q("VIOLATED: " + hentry['AnyConviction'][0].split('VIOLATED: ', 1)[1]) + ")",
                asks,
                f"The case beside it that holds (the diagram's own pairing): `{pair}`."]
        left = (f"`{p_}`", code(defs[p_ + "Step"][0]) + [f"Module header: {q(txt)}"], md(frow[0]))
        vrow.append((p_, rn, left, body))
    need(all(v[3] in [h[0] for h in HOLDING] for v in VIOLATED), SPEC, "a pairing names no holding row")
    heights = [max(c.card(0, 0, LW, l_[0], l_[1], sub=l_[2], draw=False, size=13.5, bullets=False),
                   c.card(0, 0, RW, "No act of `Government.tla`", b_, draw=False, size=13.5))
               for _, _, l_, b_ in vrow]
    top = y + 14
    total = sum(heights) + 22 * (len(heights) - 1) + 40 + 26
    c.region(X0, top, LW + 2 * PADR, total, "`OfficeRules.tla`, the kernel: the step in general, or on another "
             "text", "red")
    c.region(xa1, top, X1 - xa1, total, "`Government.tla`: no act, and why (TLC finds a step of the kernel that is "
             "none)", "red")
    cy = top + 40
    for (p_, rn, left, body), h in zip(vrow, heights):
        r = by_name[rn]
        c.card(xl, cy, LW, left[0], left[1], "red", sub=left[2], h=h, size=13.5, bullets=False, dash="6 4")
        c.card(xr, cy, RW, "No act of `Government.tla`", body, "red", h=h, size=13.5, dash="6 4")
        c.arrow([(xa0 - PADR + 6, cy + h / 2), (xa1 + PADR - 6, cy + h / 2)], "red", dash="7 5", sw=2.6,
                label=f"row `{rn}`: {r['verdict']} · {n(r['states'])} — checked, as expected\n"
                "no theorem: violated on purpose", lsize=13.5)
        cy += h + 22
    y = top + total + 16
    y += c.legend(X0, y, [("arrow", "red", "dashed: is not an act (a counterexample TLC found, as the row list "
                           "expects)", "7 5"),
                          ("box", "red", "a row violated on purpose: checked, never proved", "6 4")]) + 20
    y += row_cards(c, X0, y, WW, 24, [
        (f"What stands between this and a refinement, {i + 1} of {len(reasons)} (findings § 5)", [q(md(r))], "pink",
         {}) for i, r in enumerate(reasons)], size=14) + 50

    # ---- band 3: how the two modules are joined
    y = band(c, X0, y, "How the two modules are joined: `Government.tla` instantiated twice, with the kernel's "
             "state read as its offices and `last` read as the edge each row names")
    defname = {"seatedBar": "seatedBar", "nominatedBar": "nominatedBar", "trialBar": "trialBar",
               "Am(x25)": "Am", "G0!TextFor(Am(x25))": "Text"}
    irows = [{"group": "Constants of `Government.tla`: the same in both instances", "accent": "teal"}]
    seen_var = False
    for name, kind, com in decl:
        if kind == "variable" and not seen_var:
            seen_var = True
            irows.append({"group": "Variables of `Government.tla`: never used in `G0`; in `G(e, x25)`, the kernel's "
                          "state read as the graph's", "accent": "teal"})
        v0, v1 = dict(g0)[name], dict(g1)[name]
        note = ""
        if v1 in defname and defname[v1] in defs and v1 != "G0!TextFor(Am(x25))":
            note = "\n".join(code(defs[defname[v1]][0]))
        elif name == "last":
            note = "the parameter `e`: the edge the row names"
        elif name == "edges":
            note = "the text as amended or not: " + "\n".join(code(defs["Am"][0]))
        cl = [name, kind, q(com) if com else "—", f"`{v0}`", f"`{v1}`", note or "—"]
        irows.append({"cells": cl, "accent": "blue"} if name == "last" else cl)
    icols = [("In `Government.tla`", 210, {"mono": True, "bold": True}), ("Declared a", 110),
             ("Its comment there", 520), ("`G0`", 110), ("`G(e, x25)`", 260)]
    icols.append(("What it is read as: the definition, as written", 2060 - sum(x[1] for x in icols)))
    th_ = c.table(X0, y, icols, irows, size=13, accent="teal")
    cx = X0 + 2060 + 30
    cw = X1 - cx
    hh = c.card(cx, y, cw, "The mapping (module header, whole)", [q(h_map)], "teal", size=14)
    hh += 20
    hh += c.card(cx, y + hh, cw, "`G0`", [q(defs["G0"][1]) + " (the comment above it)",
                                          "Every variable is given `{}`: none is read."], "teal", size=13.5) + 20
    hh += c.card(cx, y + hh, cw, "`G(e, x25)`", [
        q(defs["G"][1]) + " (the comment above it)",
        "Proof module header: " + q(join(PH[3]).split("active: ")[1].split(". ", 1)[1]),
        f"Findings § 5, reason 2: {q(md(reasons[1]))}"], "blue", size=13.5)
    need("`last` is read as the edge named" in join(PH[3]), PROOF, "header: the sentence on `last` moved")
    y += max(th_, hh) + 26
    helper = [
        ("Which office is tried: a person there, an office here", code(defs["HeldBy"][0]) + code(defs["Tried"][0])
         + code(defs["trialBar"][0]) + ["Module header: \"Government tries an office and the kernel a person: "
                                        "trial is read as an office the person impeached holds, which is one of "
                                        "the things the rows test.\""], "teal", {"bullets": False}),
        ("The text, and any act on it", code(defs["Text"][0]) + code(defs["SomeAct"][0]) +
         ["`SomeAct` is named by `TwoSeatedAtOnce` alone (read)."], "teal", {"bullets": False}),
        ("The edges the rows name", code(defs["Electors"][0]) + code(defs["Succession"][0])
         + code(defs["NominateEdge"][0]) + code(defs["ConfirmEdge"][0]) + code(defs["ImpeachOf"][0])
         + code(defs["ConvictOf"][0]) + code(defs["AcquitOf"][0]), "teal", {"bullets": False}),
        ("`Only`", [q(defs["Only"][1]) + " (the comment above it)"] + code(defs["Only"][0]), "teal",
         {"bullets": False}),
        ("`OfficesAre`, the one hypothesis", [f"`OfficesAre == {OFFICES}` (`{MOD}_proof.tla`)",
                                             "Proof module header: \"the kernel's offices are Government's "
                                             "\"Executive\" and \"VicePresident\"\".",
                                             f"The rows set the same constant: `{OFFICES}` (`{ROWS}`, `# const:`)."],
         "blue", {"bullets": False}),
    ]
    need("trial is read as an office the person impeached holds, which is one of the things the rows test." in h_map,
         SPEC, "header, THE MAPPING: the sentence on trial moved")
    need('the kernel\'s offices are Government\'s "Executive" and "VicePresident"' in join(PH[1]), PROOF,
         "header, THEOREMS: the gloss of OfficesAre moved")
    need(len(re.findall(r"\bSomeAct\(", spec)) == 2, SPEC, "SomeAct is named by more than one property")
    y += row_cards(c, X0, y, WW, 24, helper, size=13, widths=[700, 560, 700, 520, WW - 2480 - 96]) + 50

    # ---- band 4: every TLC row
    y = band(c, X0, y, f"Every TLC row, in three groups, read from `{tf[8:]}` at build time", status="checked",
             extra=f"{T['total']} rows, all as expected")

    def trow(r, status):
        return [r["name"], f"`{r['prop']}`", f"`{r['spec']}`", r["kind"], f"`Mut={r['mut']}`", exp[r["name"]],
                verdict(r), n(r["states"]), "as expected" if r["ok"] else "[[red|NOT as expected]]", status]

    rrows = ([{"group": f"Step properties that hold ({nh_}): each kind of step, in its simple case, is the act "
               "named", "accent": "blue"}] +
             [trow(r, f"checked, and proved: `{proved[r['prop']]}`") for r in hold_rows] +
             [{"group": f"Rows violated on purpose ({nv}): there is no act", "accent": "red"}] +
             [{"cells": trow(r, "checked; no theorem"), "accent": "red"} for r in viol_rows] +
             [{"group": f"Witnesses ({nw_}): {ROW_SECTION} (row list)", "accent": "green"}] +
             [trow(r, "checked; a witness is never proved") for r in wit_rows])
    rcols = [("Row", 200, {"mono": True, "bold": True}), ("Property", 290), ("Spec", 80), ("Kind", 110),
             ("Mut", 120), ("Expected (row list)", 180), ("Verdict (results)", 180), ("Distinct states", 170),
             ("As expected", 120), ("Status", 470)]
    tw = sum(x[1] for x in rcols)
    th_ = c.table(X0, y, rcols, rrows, size=13, anchor="rows")
    cx = X0 + tw + 30
    cw = (X1 - cx - 24) / 2
    h1 = c.card(cx, y, cw, "What the rows expect (row list header; the results file's Expected: line)",
                [q(e_) for e_ in [" ".join(exp_lines[:2]), " ".join(exp_lines[2:6]), exp_lines[6]]], "teal",
                status="checked", size=13.5)
    need(len(exp_lines) == 7 and exp_lines[0].startswith("HOLDS:") and exp_lines[2].startswith("COUNTEREXAMPLE:")
         and exp_lines[6].startswith("Each Never... witness"), ROWS, "the '# expected:' lines are not the seven drawn")
    h1 += 20
    h1 += c.card(cx, y + h1, cw, "Counts, and the three groups (computed)", [
        f"{nh_} + {nv} + {nw_} = {T['total']} rows. README mapping table: {mp['rows']} rows, {mp['witnesses']} "
        f"witnesses, {mp['obligations']} obligations (equal to the results files, checked at build time).",
        "A row that holds explored every reachable state: each records the same count. A counterexample stops the "
        "search, and these rows record no count.",
        "The README's paragraph states the three sizes in words; the build compares them."], "teal", size=13.5)
    need(len({r["states"] for r in hold_rows}) == 1 and all(r["states"] is None for r in viol_rows + wit_rows), tf,
         "the holding rows do not record one count, or a violated row records one")
    h2 = c.card(cx + cw + 24, y, cw, f"The constants (`{ROWS}`, header; results file)",
                [f"`{x}`" for x in const_lines] +
                [f"Config: `{T['config'][0]}`. `OnePending` is the kernel's (`OfficeRules.tla`).",
                 "Row list: \"the two offices the text creates, under Government's names for them; two persons and "
                 "a member.\"",
                 f"Flags: {q(T['flags'])}", f"Checker: {T['checker'].split(' sha256')[0]}"], "teal", status="checked",
                size=13.5)
    need(len(T["config"]) == 1 and "# Constants: the two offices the text creates, under Government's names for "
         "them; two persons and a member." in C.read(ROWS), ROWS, "the header's sentence on the constants moved")
    h2 += 20
    h2 += c.card(cx + cw + 24, y + h2, cw, "The digests (checked at build time)", [
        "Modules by sha256: " + names(T["modules"]) + ", each equal to the tree now.",
        f"`{ROWS}` by sha256, equal now.",
        f"`{pf[8:]}` names `{tf[8:]}` by its sha256, also equal now."], "teal", size=13.5)
    y += max(th_, h1, h2) + 50

    # ---- band 5: witnesses
    y = band(c, X0, y, f"The {nw_} witnesses: each `Never…` says no step of the kernel is that act, and must be "
             "violated", status="checked", extra="existential, never proved")
    named_by = {a: [h[0] for h in HOLDING if a in h[4]] for a in acts_named}
    wrows = []
    for w_, rn, act in WITNESSES:
        r = by_name[rn]
        _, e_, x = wit_act[act]
        wrows.append([f"`{w_}`", f"`{rn}`", "\n".join(code(join([defs[w_][0]]))), f"`{act}`",
                      f"`G({e_}, {'TRUE' if x else 'FALSE'})`" + (", some office `o`" if "(o)" in e_ else ""),
                      names(named_by[act]), verdict(r), n(r["states"]), "checked: violated, as required"])
    for a in unwitnessed:
        wrows.append({"cells": ["[[red|no witness]]", "—", "—", f"`{a}`", "—", names(named_by[a]), "—", "—",
                                "[[red|not shown to occur]]: no row denies it"], "accent": "red"})
    wcols = [("Witness", 270, {"bold": True}), ("Row", 190), ("Its definition, as written", 800),
             ("The act of `Government.tla` it denies", 250), ("Read through", 380),
             ("The holding row that names the act (the diagram's own cross-reference)", 300), ("Verdict", 170),
             ("Distinct states", 170)]
    wcols.append(("Status", 2900 - sum(x[1] for x in wcols)))
    th_ = c.table(X0, y, wcols, wrows, size=13, anchor="witnesses", accent="green")
    cx = X0 + 2900 + 30
    cw = X1 - cx
    th_ += 20
    th_ += c.card(X0, y + th_, 2900, "The module on its witnesses", [
        q(h_wit) + " (module header)",
        q(join([ln.strip()[2:-2] for ln in spec.splitlines() if ln.startswith("(* Witnesses:") or
                ln.startswith("(* implications;")])) + " (the comment above them)",
        "\"Witnesses and counterexamples are existential, and stay with TLC\" (README § What is not proved)."],
        "green", size=13.5)
    hh = 0
    need("- **Witnesses and counterexamples** are existential, and stay with TLC." in C.read("README.md"),
         "README.md", "§ What is not proved: the sentence on witnesses moved")
    need("(* Witnesses: each must be violated." in spec and "(* implications; these show" in spec, SPEC,
         "the comment above the witnesses moved")
    if unwitnessed:
        hh += c.card(cx, y + hh, cw, f"{len(acts_named)} acts are named, {nw_} are witnessed (computed; the records disagree)", [
            f"The {nh_} holding step formulas name {len(acts_named)} acts of `Government.tla` (read): "
            + names(acts_named) + ".",
            "[[red|No witness denies]] " + names(unwitnessed) + f": the module defines {nw_} `Never…` properties "
            "and the row list runs those.",
            "The module header says \"one for each act the rows that hold name\"; the README, \"Nine witnesses "
            "show each named act is some step of the kernel's\"; findings § 5, \"each named act\". Drawn as the "
            "records stand, and not reconciled."], "red", size=13.5, dash="6 4")
        need(len(acts_named) == 10 and "one for each act the rows that hold name" in h_wit
             and "each named act is in fact some step of the kernel's" in f5_close, SPEC,
             "the sentences on the witnesses are not as drawn")
    y += max(th_, hh) + 50

    # ---- band 6: the theorems
    y = band(c, X0, y, f"The {len(thms)} theorems, read from `{pf[8:]}`: each is its step lemma, of any two "
             "states, and one step of temporal logic", status="proved",
             extra=f"{n(P['obligations'])} obligations")
    trows = []
    for t_ in thms:
        d = thm[t_["name"]]
        r = by_prop[d["prop"]]
        trows.append([t_["name"], ", ".join(t_["assume"]), t_["prove"],
                      f"`{r['name']}`: {verdict(r)} · {n(r['states'])}",
                      f"`{d['lemma']}`: `ASSUME OfficesAre PROVE {d['prop']}Step`",
                      names(cites[d["lemma"]]) or "no other lemma", f"`{d['qed']}`"])
    tcols = [("Theorem", 300, {"mono": True, "bold": True}), ("ASSUME (read)", 140, {"mono": True}),
             ("PROVE (read)", 330, {"mono": True}), ("Its TLC row (checked)", 310),
             ("The step lemma it is proved by (proof module): no `Spec`, no `Mut`", 600),
             ("Lemmas the step lemma's proof cites (computed)", 360)]
    tcols.append(("The theorem's last step (proof module)", 2360 - sum(x[1] for x in tcols)))
    th_ = c.table(X0, y, tcols, trows, size=13, anchor="theorems", accent="blue")
    yy = y + th_ + 24
    step_lemmas = [h[3] for h in HOLDING]
    others = [x for x in P["lemmas"] if x not in step_lemmas]
    lrows = [[x, "\n".join(code(lem[x][0].split("==", 1)[1].strip("\n").lstrip(" ") if "\n" not in lem[x][0]
                                else lem[x][0].split("\n", 1)[1])),
              names([k for k in P["lemmas"] if x in cites[k]]) or "—"] for x in others]
    lcols = [("Lemma (the others)", 220, {"mono": True, "bold": True}), ("Its statement, as written", 1500)]
    lcols.append(("Cited by (computed)", 2360 - sum(x[1] for x in lcols)))
    yy += c.table(X0, yy, lcols, lrows, size=13, accent="blue")
    cx = X0 + 2360 + 30
    cw = X1 - cx
    hh = c.card(cx, y, cw, "No theorem uses `Spec` beyond its form (proof module header, whole)", [
        q(join(PH[2])),
        "Checked at build time: every theorem is `Spec => P` under `OfficesAre` alone; its proof is its step "
        "lemma and `PTL`; and no lemma names `Spec`.",
        f"Findings § 5 puts it more shortly: {q(md(f5_close.split(' The nine')[0]))} [[red|As stated, each theorem "
        "is]] `Spec => P`; it is the step lemma that has no `Spec`."], "blue", status="proved",
        size=13.5) + 20
    need(" The nine" in f5_close, FINDINGS, "§ 5: the closing paragraph moved")
    hh += c.card(cx, y + hh, cw, "What each proof rests on (proof module header, whole)", [
        q(join(PH[0])), q(join(PH[1])), q(join(PH[3]))], "blue", size=13.5) + 20
    hh += c.card(cx, y + hh, cw, "The prover, and the parameterized instance", [
        "Proof module header: " + q(join(PH[4])),
        "Findings § 6, last bullet: " + q(md(PROVER_NOTE)),
        f"**{n(P['obligations'])} obligations, all proved**, {P['date']}. Prover: "
        f"{P['prover'].split(' sha256')[0]}; backends: {P['backends']}.",
        "Modules by sha256: " + names(P["modules"]) + ", each equal to the tree now (checked at build time).",
        f"Lemmas ({len(P['lemmas'])}, read): {len(step_lemmas)} step lemmas and {len(others)} others."], "blue",
        size=13.5)
    y = max(yy, y + hh) + 50

    # ---- band 7: the records, whole
    y = band(c, X0, y, "What the records say, whole: findings § 5's two tables, the README, and what is not asked")
    f1cols = [("Kernel step, in its simple case", 560), ("Act of `Government.tla`", 330), ("Edge", 380),
              ("Row", 150)]
    f1cols.append(("Step property (the diagram's own pairing, by order; its acts and edge checked against the "
                   "module)", 1700 - sum(x[1] for x in f1cols)))
    half = 1700
    c.text(X0, y + 16, f"Findings § 5, first table: {q(md(f5_intro))}", 15, "pink", bold=True)
    c.text(X0 + half + 40, y + 16, "Findings § 5, second table", 15, "pink", bold=True)
    y += 30
    ha = c.table(X0, y, f1cols, [[md(x) for x in r] + [f"`{h[0]}`"] for r, h in zip(tab1, HOLDING)], size=13.5,
                 accent="pink")
    f2cols = [("Row that is violated", 400), ("Why there is no act", 800)]
    f2cols.append(("Step property (the diagram's own pairing, by order)", WW - half - 40 - 1200))
    hb = c.table(X0 + half + 40, y, f2cols, [{"cells": [md(x) for x in r] + [f"`{v[0]}`"], "accent": "red"}
                                             for r, v in zip(tab2, VIOLATED)], size=13.5, accent="pink")
    y += max(ha, hb) + 26
    mcols = [("Mapping", 330), ("Reads", 200), ("As", 420), ("TLC rows (all as expected)", 150),
             ("Witnesses", 110), ("Proof obligations (all proved)", 170)]
    mrow = [f"`{MOD}.tla`", mp["reads"], mp["as_"], str(mp["rows"]), str(mp["witnesses"]), str(mp["obligations"])]
    scols = [("Module", 330), ("TLC rows", 110), ("Obligations", 130), ("Flip tests", 380)]
    c.text(X0, y + 16, "README, the mapping table: this module's row", 15, "ink", bold=True)
    c.text(X0 + 1420, y + 16, "Findings § 1, the summary table: this module's row", 15, "pink", bold=True)
    y += 30
    ha = c.table(X0, y, mcols, [mrow], size=13.5)
    hb = c.table(X0 + 1420, y, scols, [[md(x) for x in f1_row[0]]], size=13.5, accent="pink")
    cx = X0 + 1420 + 950 + 30
    hc = c.card(cx, y, X1 - cx, "Findings § 5, closing; and what stands between (the four reasons are drawn above)",
                [q(md(f5_close)), q(md(f5_between)) + " — reasons 1 to 4, each whole, under the violated rows."],
                "pink", size=13.5)
    y += max(ha, hb, hc) + 26
    y += row_cards(c, X0, y, WW, 24, [
        (f"README § `OfficeRules.tla`: the paragraph on `{MOD}.tla`, whole", [q(md(rpara))], "blue", {}),
        ("Findings § 1, the summary's bullet", [q(md(f1_bullet[0]))], "pink", {}),
        ("The module header: what it is, and is not", [q(h_open), q(h_not), q(h_lead)], "teal", {}),
        ("Not asked (module header)", [q(h_notasked),
                                       "Findings § 5, reason 4: " + q(md(reasons[3])),
                                       "None of it is a claim about law or practice: the table says which steps "
                                       "of one model are acts of another."], "grey", {"status": "abstracted"}),
    ], size=13.5) + 10
    return c
