"""B9 — OfficeRules.tla: the office rules three modules each state for themselves, stated once.

The state (two relations of person-office pairs, two sets of persons, one flag) and the six actions as a picture
with numbered arrows; every action as the module writes it beside the findings' table of what it requires and
leaves open, with the guards it names and the mutation that removes each; the README's property table whole beside
the module header, the definitions and the theorems; the five mutations beside the guard each removes and its
lemma; the mutation x property matrix and every TLC row with verdicts and distinct states read from the named
results file; the nine witnesses; the six theorems with their hypotheses, the mutation lemmas and the two points
of the proof; the README's mapping table and findings, what is abstracted, and where the mappings are drawn.

Build-time reads and checks (each raises corpus.CorpusError, so the generator prints ERROR):
  - corpus.RESULTS["OfficeRules"]: both files parse; every row is as expected; no row is sampled, and every row is
    a row of Spec with no override, an INVARIANT row but for the witnesses ACTION_WITNESSES records, which are
    action properties and so PROPERTY rows with no state count;
  - the README's sentence on the kernel gives the four counts read from the results files;
  - every digest on the results files' Modules: and Rows: lines equals the file in the tree now, and the proof
    results file names the TLC results file by its current sha256;
  - README § OfficeRules.tla has the blocks README_SHAPE records, in order, and its two tables parse; the module
    header and the proof module header have the paragraphs HEADER_SHAPE and PROOF_HEADER_SHAPE record; findings
    §§ 1, 2 and 7 have the blocks FINDINGS_1, FINDINGS_2 and FINDINGS_7 record;
  - the actions Next names are ACTIONS, and the findings' table lists the same six by their signatures, with the
    requirement of Impeach IMPEACH_REQUIRES records, which the module's Impeach bears out (IMPEACH_GUARDS); the
    README's paragraph on the way out ends with WAY_OUT_ENDS, and findings §7's bullet on posters is POSTERS; each
    names the guards ACTION_GUARDS records; each mutation is the first disjunct of the one guard GUARD_OF records,
    and MaySit is Qualified and Compatible;
  - the mutations of Muts, the module header, the README's table, the row list's sections and the results file
    are the same five, and the header, Muts and the results file give them in one order;
  - the properties of the header, the README's table and Safety's conjuncts are PROPS; the witnesses of the
    header, the module and the results file are the same nine, each violated;
  - the row list's sections are ROW_SECTIONS and its rows are the results file's, in order, with the verdict each
    expects; under each value of Mut every HOLDS row records one count;
  - every theorem is Spec => []P (safety), the proof header lists the theorems of the results file with their
    hypotheses, and the module has no fairness; one Mut...Admits lemma per mutation, on the guard GUARD_OF names;
  - MutOK and LegislatorsWF are named in the proof module only in its header;
  - the findings' table row for OfficeRules.tla gives the rows and obligations of the results files.
Where the header, the README's table, a row-list section, the results file and a theorem's hypotheses disagree on
what a mutation breaks, the row is drawn red, not failed: it is a disagreement between records.
"""
import re

from lib import Canvas, STATUS, text_width, STATE_KERNEL_WITNESSES, AMENDED_KERNEL_WITNESSES, linked, poster_link
import corpus as C

ID, SLUG = "B9", "office-rules"

W = 3400
S = 14
MOD = "OfficeRules"
SPEC = "specs/OfficeRules.tla"
PROOF = "specs/OfficeRules_proof.tla"
ROWS = "rows/OfficeRules-rows.txt"
FIND = "docs/OFFICE-RULES-FINDINGS-2026.12.04.md"
NBSP = " "

# What the records are expected to say. Each is compared with them at build time.
README_HEAD = "### `OfficeRules.tla` — the office rules the modules share"
README_SHAPE = [  # (kind, text the block starts with): the section's blocks in order
    ("p", "`Constitution.tla`, `Executive.tla` and `Judiciary.tla` each say"),
    ("p", "Every action is the weakest step"),
    ("table", "| Property | Text | Broken by |"),
    ("table", "| Mapping | Theorem `Spec => K!Spec` assumes `Mut` is none of |"),
    ("p", "What it shows:"), ("ul", "**These refinements notice"),
    ("p", "`OfficeRulesToGovernment.tla` is the way out"), ("p", "Abstracted in the kernel:"),
]
HEADER_SHAPE = [  # the module header's paragraphs, in order: the text each starts with
    "The rules about who may hold an office", "EVERY ACTION IS THE WEAKEST STEP", "PROPERTIES",
    "MUTATIONS (Mut; each removes one guard)", "WITNESSES, each to be VIOLATED", "ABSTRACTED.",
]
PROOF_HEADER_SHAPE = [
    "TLAPS proofs of the safety properties of OfficeRules.tla.", "THEOREMS, each Spec => []P",
    "ASSUMPTIONS: none.", "INDUCTIVE STRENGTHENING, in prose:", "NOT PROVED:", "CHECK:",
]
FINDINGS_1 = [("ul", "**Three modules now agree"), ("table", "| Module | TLC rows | Obligations | Flip tests |")]
FINDINGS_2 = [("p", "State:"), ("p", "`holds` is a relation"), ("p", "Every action is the weakest step"),
              ("table", "| Action | Requires | Leaves open |"), ("p", "Two points of its proof"),
              ("ul", "`Incompatibility` is not inductive as stated.")]
FINDINGS_7 = ["**`Elections.tla`.**", "**Interleaving.**", "**Offices created by statute, in the table.**",
              "**Sessions and recess appointments**", "**Liveness.**", "**Posters.**"]
ACTIONS = ["Move", "Nominate", "Consent", "Impeach", "Acquit", "Convict"]          # in the order Next names them
ACTION_GUARDS = {"Move": ["MaySit"], "Nominate": ["MaySit"], "Consent": ["StillQualified"],
                 "Impeach": ["Impeachable"], "Acquit": [], "Convict": ["MaySit", "Removed"]}
GUARD_OF = {"M_INCOMPAT": "Compatible", "M_DQ": "Qualified", "M_RECHECK": "StillQualified",
            "M_NO_REMOVAL": "Removed", "M_BLOUNT": "Impeachable"}
PROPS = ["Incompatibility", "Disqualification", "ConvictionRemoves", "OnlyOfficersTried"]
VARS = ["holds", "pending", "impeached", "disqualified", "keptOffice"]
ROW_SECTIONS = [
    "none", "M_INCOMPAT: breaks Incompatibility and OnlyOfficersTried", "M_DQ: breaks Disqualification",
    "M_RECHECK: breaks Disqualification", "M_NO_REMOVAL: breaks ConvictionRemoves and Disqualification",
    "M_BLOUNT: breaks OnlyOfficersTried", "witnesses: each must be violated",
]
KEPT = "keptOffice' = (keptOffice \\/ p \\in Holders')"
ONLY_GROWS = "disqualified' = IF dq THEN disqualified \\cup {p} ELSE disqualified"
FLIP_SENTENCE = ("Every flip test fails as required: with one mutation hypothesis flipped to `Mut = \"M_X\"`, each "
                 "proof breaks in the lemma of the property that mutation must break.")
EXISTENTIAL = "**Witnesses and counterexamples** are existential, and stay with TLC."
WAY_OUT = ("`OfficeRulesToGovernment.tla` is the way out to the authority graph, for the Presidency and Vice "
           "Presidency. It is a table, not a refinement: `Government.tla` has no persons, seats one office a step, "
           "tries one office at a time, creates every other office by a bill, and records the edge an act fired.")
WAY_OUT_ENDS = "Ten witnesses show each named act is some step of the kernel's."   # the paragraph's last sentence
ACTION_WITNESSES = ["NeverConvictedOfTwo"]   # the witnesses that are action properties: PROPERTY rows, no count
IMPEACH_REQUIRES = "`p` holds an office and is not already impeached"              # findings §2's table
IMPEACH_GUARDS = ["  /\\ Impeachable(p)", "  /\\ p \\notin impeached"]              # the module's two, as written
POSTERS = ("**Posters.** None drew these modules when this was written; B9 and C1 to C5 do since "
           "(`diagrams/README.md`). The README still lists them outside the summary table that A1 reads.")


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
    s = re.sub(r"\[(`[^`]+`)\]\([^)]+\)", r"\1", s)      # a link is set as its text; the library links it
    return re.sub(r"(?<!\*)\*([^*`]+)\*(?!\*)", r"\1", s)


def join(parts):
    return re.sub(r"\s+", " ", " ".join(p.strip() for p in parts)).strip()


def q(s):
    return "\"" + s + "\""


def code(text):
    """A definition as written, one code run a line; its spaces are kept (no-break), so its indentation is."""
    return [f"`{ln.replace(' ', NBSP)}`" for ln in text.split("\n")]


def times(k):
    return "" if k == 1 else (" twice" if k == 2 else f" {k} times")


def spread(avail, weights, floor):
    """Card widths in proportion to the text each card holds, none narrower than `floor`."""
    ws = [avail * w / sum(weights) for w in weights]
    low = [w < floor for w in ws]
    rest = avail - floor * sum(low)
    tot = sum(w for w, lo in zip(weights, low) if not lo)
    return [floor if lo else rest * w / tot for w, lo in zip(weights, low)]


def codes(names):
    return ", ".join(f"`{x}`" for x in names)


def verdict(r):
    return f"[[{'teal' if r['verdict'] == 'HOLDS' else 'red'}|{r['verdict']}]]"


# ---------------------------------------------------------------------------------------------- markdown records
def md_blocks(lines, rel, what, shape):
    """Markdown lines as blocks: ("p", text), ("table", header, rows) or ("ul", [items]), checked against `shape`."""
    blocks, cur = [], []
    for ln in list(lines) + [""]:
        if ln.strip() and ln.strip() != "---":
            cur.append(ln)
            continue
        if not cur:
            continue
        if cur[0].startswith("|"):
            need(len(cur) > 2 and cur[1].startswith("|---"), rel, f"{what}: table {cur[0]!r} has no rule or no row")
            ncols = cur[0].count("|") - 1
            rows = [[x.strip() for x in r.strip().strip("|").split("|")] for r in cur[2:]]
            need(all(len(r) == ncols for r in rows), rel, f"{what}: a row of {cur[0]!r} does not have {ncols} cells")
            blocks.append(("table", cur[0], rows))
        elif cur[0].startswith("- "):
            items = []
            for r in cur:
                if r.startswith("- "):
                    items.append([r[2:]])
                else:
                    need(r.startswith("  "), rel, f"{what}: bullet line not indented: {r!r}")
                    items[-1].append(r)
            blocks.append(("ul", [join(x) for x in items]))
        else:
            blocks.append(("p", join(cur)))
        cur = []
    need(len(blocks) == len(shape), rel, f"{what} has {len(blocks)} blocks, the diagram draws {len(shape)}")
    for b, (kind, start) in zip(blocks, shape):
        first = b[1][0] if b[0] == "ul" else b[1]
        need(b[0] == kind and first.startswith(start), rel,
             f"{what}: expected a {kind} starting {start!r}, found a {b[0]} starting {first[:40]!r}")
    return blocks


def section(rel, head, levels):
    lines = C.read(rel).splitlines()
    need(head in lines, rel, f"no heading {head!r}")
    i = lines.index(head)
    j = next((k for k in range(i + 1, len(lines)) if lines[k].startswith(levels)), None)
    need(j, rel, f"{head!r} has no end")
    return lines[i + 1:j]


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
    """The header comment's paragraphs, each with its lead text, its entries (a name three spaces in, then its
    text, with continuation lines indented further; or a line of names alone) and the text
    after them. Checked against `shape`. Returns [dict(whole, lead, entries [(name, text)], tail, lines)]."""
    paras, cur = [], []
    for ln in comment_lines(rel) + [""]:
        if ln.strip():
            cur.append(ln)
        elif cur:
            paras.append(cur)
            cur = []
    need(len(paras) == len(shape), rel, f"the header has {len(paras)} paragraphs, the diagram draws {len(shape)}")
    out = []
    for lines, start in zip(paras, shape):
        need(join(lines).startswith(start), rel,
             f"header: expected a paragraph starting {start!r}, found {join(lines)[:40]!r}")
        lead, entries, tail = [], [], []
        for ln in lines:
            if re.match(r"^   \S", ln) and not tail:
                m = re.match(r"^   (\S+)\s+(\S.*)$", ln)
                if m and not m.group(1).endswith(","):
                    entries.append([m.group(1), [m.group(2)]])
                else:
                    entries.extend([x.strip(), []] for x in ln.split(","))
            elif entries and not tail and re.match(r"^\s{6,}\S", ln):
                entries[-1][1].append(ln)
            elif entries:
                tail.append(ln)
            else:
                lead.append(ln)
        out.append(dict(whole=join(lines), lead=join(lead), entries=[(a, join(b)) for a, b in entries],
                        tail=join(tail), lines=lines))
    return out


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


def one_line(defs, name, rel):
    need(name in defs and "\n" not in defs[name][0], rel, f"{name} is not a one-line definition")
    return join([defs[name][0]])


def read_module():
    spec = C.read(SPEC)
    defs = definitions(SPEC)
    need("Next" in defs, SPEC, "no Next")
    named = [x for x in re.findall(r"\b[A-Z]\w*\b", defs["Next"][0].split("==", 1)[1]) if x in defs]
    need(named == ACTIONS, SPEC, f"the actions Next names are {named}, the diagram draws {ACTIONS}")
    decl = {}
    for v in VARS + ["Mut", "Persons", "Legislators", "Offices"]:
        m = re.search(rf"^  {v},?\s+\\\*\s*(.+)$", spec, re.M)
        need(m, SPEC, f"no declaration of {v} with a comment")
        decl[v] = m.group(1).strip()
    need(re.search(r"^vars == <<" + ", ".join(VARS) + r">>$", spec, re.M), SPEC, f"vars is not {VARS}")
    guards = {}
    for mut, g in GUARD_OF.items():
        m = re.fullmatch(r"(\w+)\(p\)\s*== Mut = \"(M_\w+)\" \\/ (.+)", one_line(defs, g, SPEC))
        need(m and m.group(2) == mut, SPEC, f"{g} is not 'Mut = \"{mut}\" \\/ ...'")
        guards[g] = (mut, m.group(3))
    found = {m_: nm for nm, (txt, _) in defs.items() for m_ in re.findall(r'Mut = "(M_\w+)"', txt)}
    need(found == GUARD_OF, SPEC, f"the definitions that name a mutation are {found}, not {GUARD_OF}")
    need(one_line(defs, "MaySit", SPEC) == "MaySit(p) == Qualified(p) /\\ Compatible(p)", SPEC,
         "MaySit is not Qualified and Compatible")
    acts = {}
    for a in ACTIONS:
        txt, com = defs[a]
        gs = [g for g in ("MaySit", "StillQualified", "Impeachable", "Removed") if re.search(rf"\b{g}\(", txt)]
        need(gs == ACTION_GUARDS[a], SPEC, f"{a} names the guards {gs}, the diagram draws {ACTION_GUARDS[a]}")
        need(not re.search(r"\b(Qualified|Compatible)\(", txt), SPEC, f"{a} names Qualified or Compatible itself")
        acts[a] = dict(sig=txt.split("==")[0].strip(), text=txt, com=com, guards=gs,
                       primes=list(dict.fromkeys(re.findall(r"\b(\w+)' (?:=|\\in)", txt))),
                       unchanged=re.findall(r"UNCHANGED\s+(<<[^>]*>>|\w+)", txt))
    need(KEPT in defs["Convict"][0] and ONLY_GROWS in defs["Convict"][0], SPEC, "Convict: a line drawn has moved")
    setters = {v: [a for a in ACTIONS if v in acts[a]["primes"]] for v in ("disqualified", "keptOffice", "impeached")}
    need(setters == {"disqualified": ["Convict"], "keptOffice": ["Convict"],
                     "impeached": ["Impeach", "Acquit", "Convict"]}, SPEC,
         f"the actions that set disqualified, keptOffice and impeached are {setters}, not as drawn")
    need(not re.search(r"\b[WS]F_", spec), SPEC, "the module names fairness: the diagram says it has none")
    muts = re.search(r'^Muts == \{"none", (.+)\}$', spec, re.M)
    need(muts, SPEC, "no Muts of the shape drawn")
    safety = re.findall(r"\b([A-Z]\w+)\b", defs["Safety"][0].split("==", 1)[1])
    need(safety == PROPS, SPEC, f"Safety's conjuncts are {safety}, not {PROPS}")
    return defs, acts, decl, guards, re.findall(r'"(M_\w+)"', muts.group(1))


def read_rows(T, tf):
    """The row list: its sections with their rows, checked against the results file; its header lines."""
    text = C.read(ROWS).splitlines()
    sections = []
    for ln in text:
        if ln.startswith("# --- "):
            sections.append((ln[6:].strip(), []))
            continue
        if not ln.strip() or ln.startswith("#"):
            continue
        f = ln.split()
        need(len(f) == 6 and sections, ROWS, f"row does not parse, has an override or is in no section: {ln[:60]!r}")
        sections[-1][1].append(f)
    need([s for s, _ in sections] == ROW_SECTIONS, ROWS,
         f"the sections are {[s for s, _ in sections]}, the diagram draws {ROW_SECTIONS}")
    flat = [f for _, fs_ in sections for f in fs_]
    need(len(flat) == len(T["rows"]), tf, "its rows are not the row list's")
    for f, r in zip(flat, T["rows"]):
        need(f == [r["name"], r["mut"], r["spec"], r["kind"], r["prop"], r["verdict"]], tf,
             f"{r['name']}: not the row list's row {f}")
        kind = "PROPERTY" if r["prop"] in ACTION_WITNESSES else "INVARIANT"
        need(r["spec"] == "Spec" and r["kind"] == kind and not r["overrides"], tf,
             f"{r['name']}: not {kind} row of Spec at the default constants")
    for (title, fs_), mut in zip(sections, ["none"] + list(GUARD_OF) + ["none"]):
        need(all(f[1] == mut for f in fs_), ROWS, f"section {title!r} has a row whose Mut is not {mut}")
    head = {k: [ln[len(k) + 4:] for ln in text if ln.startswith(f"# {k}: ")] for k in ("expected", "const", "cfg")}
    need(" ".join(head["expected"]) == T["expected"], ROWS, "the '# expected:' lines are not the results file's")
    need("; ".join(head["const"]) == T["constants"].split(" (")[0], ROWS, "the '# const:' lines are not the "
         "results file's Constants: line")
    need(head["cfg"] == T["config"] == ["CONSTRAINT OnePending"], ROWS, "the cfg line is not CONSTRAINT OnePending")
    i = next((k for k, ln in enumerate(text) if ln.startswith("# Constants: ")), None)
    need(i is not None and text[i + 1].startswith("# pending"), ROWS, "no two-line '# Constants:' comment")
    head["note"] = join([text[i][2:], text[i + 1][2:]])
    return sections, head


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
    need(set(t["modules"]) == {f"{MOD}.tla"}, tf, "its Modules: line names other modules")
    need(set(p["modules"]) == {f"{MOD}.tla", f"{MOD}_proof.tla"}, pf, "its Modules: line names other modules")
    need(C.sha256(t["rows_file"]) == t["rows_sha"] and t["rows_file"] == ROWS, tf, "the row list has moved")
    need(p["tlc_file"] == tf and C.sha256(tf) == p["tlc_sha"], pf, f"does not name {tf} at its current digest")
    need(p["module"] == MOD, pf, "is not OfficeRules_proof's")
    kmod, kern = C.readme_kernel()
    read = dict(rows=t["total"], mutations=len(C.mutations(t)), witnesses=len(C.witnesses(t)),
                obligations=p["obligations"])
    for k, v in read.items():
        need(kmod == MOD and kern[k] == v, "README.md",
             f"the sentence on the kernel: {k} is {kern[k]}, the results files give {v}")
    flat = " ".join(C.read("README.md").split())
    m = re.search(r"`OfficeRules\.tla` is a ninth module of a different kind: .*? all as expected and all proved\.",
                  flat)
    need(m, "README.md", "the sentence on the kernel not found")
    need(FLIP_SENTENCE in flat and EXISTENTIAL in flat, "README.md", "a sentence quoted has moved")
    return tf, pf, t, p, m.group(0)


# ---------------------------------------------------------------------------------------------- the diagram
def build():
    tf, pf, T, P, kernel_sentence = read_all()
    sections, rhead = read_rows(T, tf)
    defs, acts, decl, guards, muts_def = read_module()
    pdefs = definitions(PROOF)
    proof = C.read(PROOF)
    blocks = md_blocks(section("README.md", README_HEAD, ("## ", "### ")), "README.md", "§ OfficeRules.tla",
                       README_SHAPE)
    r_open, r_weak, r_props, r_maps = blocks[0][1], blocks[1][1], blocks[2][2], blocks[3][2]
    r_bullets, r_out, r_abs = blocks[5][1], blocks[6][1], blocks[7][1]
    need(r_out.startswith(WAY_OUT) and r_out.endswith(WAY_OUT_ENDS), "README.md",
         "§ OfficeRules.tla: the paragraph on the way out has moved")
    H = header_paras(SPEC, HEADER_SHAPE)
    PH = header_paras(PROOF, PROOF_HEADER_SHAPE)
    f1 = md_blocks(section(FIND, "## 1. Summary", ("## ",)), FIND, "§1", FINDINGS_1)
    f2 = md_blocks(section(FIND, "## 2. The kernel", ("## ",)), FIND, "§2", FINDINGS_2)
    f7 = md_blocks(section(FIND, "## 7. What is not here", ("## ",)), FIND, "§7", [("ul", FINDINGS_7[0])])[0][1]
    need(len(f7) == len(FINDINGS_7) and all(b.startswith(s) for b, s in zip(f7, FINDINGS_7)), FIND,
         f"§7's bullets are not the {len(FINDINGS_7)} drawn")
    f_state, f_rel, f_weak, f_acts, f_points = f2[0][1], f2[1][1], f2[2][1], f2[3][2], f2[5][1]
    f_live = f7[4]
    need(f_live == "**Liveness.** Every theorem is safety.", FIND, "§7: the bullet on liveness has moved")
    need(f7[5] == POSTERS, FIND, "§7: the bullet on posters has moved")

    muts = C.mutations(T)
    wit_rows = C.witnesses(T)
    disagreements = []

    # the mutations: Muts, the header, the README's table, the row list and the results file
    h_props = dict(H[2]["entries"])
    h_muts = dict(H[3]["entries"])
    h_wits = dict(H[4]["entries"])
    need(list(h_props) == PROPS == [r[0].strip("`") for r in r_props], "README.md",
         f"the properties of the module header and of the README's table are not {PROPS}")
    readme_breaks = {m_: [r[0].strip("`") for r in r_props if m_ in re.findall(r"`(M_\w+)`", r[2])]
                     for m_ in muts}
    readme_muts = sorted({x for r in r_props for x in re.findall(r"`(M_\w+)`", r[2])})
    need(all(re.fullmatch(r"`M_\w+`(, `M_\w+`)*", r[2]) for r in r_props), "README.md",
         "§ OfficeRules.tla: a Broken by cell is not a list of mutations")
    need(muts == muts_def == list(h_muts) == list(GUARD_OF) and readme_muts == sorted(muts), SPEC,
         f"the mutations differ: results {muts}, Muts {muts_def}, header {list(h_muts)}, README {readme_muts}, "
         f"the diagram {list(GUARD_OF)}")

    def hdr_breaks(mut):
        m = re.search(r"Breaks (.+?)\.$", h_muts[mut])
        need(m, SPEC, f"header MUTATIONS: no 'Breaks ...' for {mut}")
        return m.group(1).split(" and ")

    sec_breaks = {}
    for title, _ in sections[1:-1]:
        m = re.fullmatch(r"(M_\w+): breaks (.+)", title)
        sec_breaks[m.group(1)] = m.group(2).split(" and ")

    # the cells: (mut, property) -> row
    cells = {}
    for r in T["rows"]:
        if r["prop"].startswith("Never"):
            continue
        need((r["mut"], r["prop"]) not in cells, tf, f"{r['mut']} on {r['prop']} is run twice")
        cells[(r["mut"], r["prop"])] = r
    mprops = ["TypeOK"] + PROPS + ["Safety"]
    need({p_ for _, p_ in cells} == set(mprops), tf, f"the properties run are not {mprops}")
    for m_ in ["none"] + muts:
        for p_ in mprops:
            need(((m_, p_) in cells) == (m_ == "none" or p_ != "Safety"), tf,
                 f"{m_} on {p_}: Safety is run unmutated only, and every other property under every mutation")
    need(all(cells[("none", p_)]["verdict"] == "HOLDS" for p_ in mprops), tf, "an unmutated row does not hold")
    full = {}
    for m_ in ["none"] + muts:
        counts = {r["states"] for (mm, _), r in cells.items() if mm == m_ and r["verdict"] == "HOLDS"}
        need(len(counts) == 1, tf, f"the HOLDS rows of {m_} record {sorted(counts)} distinct states, not one count")
        full[m_] = counts.pop()
    res_breaks = {m_: [p_ for p_ in PROPS if cells[(m_, p_)]["verdict"] == "COUNTEREXAMPLE"] for m_ in muts}
    need(all(cells[(m_, "TypeOK")]["verdict"] == "HOLDS" for m_ in muts), tf, "TypeOK fails under a mutation")

    # the theorems
    thms = P["theorems"]
    own = {}
    for t_ in thms:
        m = re.fullmatch(r"Spec => \[\](\w+)", t_["prove"])
        need(m and m.group(1) not in own, pf, f"{t_['name']}: PROVE is not 'Spec => []P' for a P of its own")
        own[m.group(1)] = t_
    need(list(own) == mprops, pf, f"the theorems are on {list(own)}, not on {mprops}")
    need(all(re.fullmatch(r'Mut (#|=) "\w+"', a) for t_ in thms for a in t_["assume"]), pf,
         "a hypothesis that is not one on Mut")
    excluded = {p_: re.findall(r'Mut # "(M_\w+)"', ", ".join(own[p_]["assume"])) for p_ in mprops}
    need(own["Safety"]["assume"] == ['Mut = "none"'] and not own["TypeOK"]["assume"], pf,
         "SafeAlways or TypeOKAlways does not have the hypotheses drawn")
    ph_thms = PH[1]["entries"]
    need([a for a, _ in ph_thms] == [t_["name"] for t_ in thms], PROOF,
         "header THEOREMS: the names listed are not the results file's theorems, in order")
    ph_entry = {}
    for (name, txt), t_ in zip(ph_thms, thms):
        m = re.match(r"^\[(.*?)\](.*)$", txt)
        need(m, PROOF, f"header THEOREMS: {name} has no [hypotheses]")
        hyp = [] if m.group(1).startswith("none") else [x.strip().replace('"', "") for x in m.group(1).split(",")]
        need(hyp == [a.replace('"', "") for a in t_["assume"]], PROOF,
             f"header THEOREMS: {name} lists {hyp}, the results file {t_['assume']}")
        ph_entry[name] = txt
    bullets_p, cur = [], None
    for ln in PH[3]["lines"][1:]:
        if ln.startswith("  - "):
            cur = [ln[4:]]
            bullets_p.append(cur)
        else:
            need(cur is not None and ln.startswith("    "), PROOF, "header INDUCTIVE STRENGTHENING: not a bullet list")
            cur.append(ln)
    bullets_p = [join(b) for b in bullets_p]
    need([b.split()[0] for b in bullets_p] == PROPS, PROOF,
         f"header INDUCTIVE STRENGTHENING: its bullets are not on {PROPS}, in order")
    names_all = [t_["name"] for t_ in thms] + P["lemmas"]
    cites = {}
    for t_ in thms:
        m = re.search(rf"^THEOREM {t_['name']} ==.*?(?=^-----|^=====)", proof, re.M | re.S)
        need(m, PROOF, f"no THEOREM {t_['name']}")
        found = [x for x in re.findall(r"\b\w+\b", m.group(0)) if x in names_all and x != t_["name"]]
        cites[t_["name"]] = list(dict.fromkeys(found))
    lemmas = {}
    for m in re.finditer(r'^\\\* (.+)\nLEMMA (Mut\w+Admits) ==\n  ASSUME Mut = "(M_\w+)" PROVE (.+)\nBY DEF (\w+)$',
                         proof, re.M):
        lemmas[m.group(3)] = dict(com=m.group(1), name=m.group(2), prove=m.group(4), by=m.group(5))
    need(list(lemmas) == muts and all(v["by"] == GUARD_OF[k] and v["prove"] == f"\\A p : {GUARD_OF[k]}(p)"
                                      for k, v in lemmas.items()), PROOF,
         "the Mut...Admits lemmas are not one per mutation, each on the guard that names it")
    need(all(v["name"] in P["lemmas"] for v in lemmas.values()), pf, "a Mut...Admits lemma is not in the results file")
    other_lemmas = [x for x in P["lemmas"] if x not in [v["name"] for v in lemmas.values()]]
    body = proof.split("EXTENDS", 1)[1]
    need(proof.count("EXTENDS") == 1 and not re.search(r"\b(MutOK|LegislatorsWF)\b", body), PROOF,
         "MutOK or LegislatorsWF is named in the body of the proof module")
    need(re.search(r"^EXTENDS OfficeRules, TLAPS$", proof, re.M), PROOF, "does not read 'EXTENDS OfficeRules, TLAPS'")

    # the witnesses
    spec_wits = [k for k in defs if k.startswith("Never")]
    need([r["prop"] for r in wit_rows] == spec_wits == list(h_wits), SPEC,
         f"the witnesses differ: results {[r['prop'] for r in wit_rows]}, module {spec_wits}, header {list(h_wits)}")
    need(all(r["verdict"] == "COUNTEREXAMPLE" for r in wit_rows) and
         [r["name"] for r in wit_rows] == [f[0] for f in sections[-1][1]], tf,
         "a witness is not violated, or the witnesses are not the row list's last section")

    # the findings' tables
    need([re.sub(r"\(.*\)$", "", r[0].strip("`")) for r in f_acts] ==
         ["Move", "Nominate", "Consent", "Impeach", "Convict", "Acquit"] and
         sorted(r[0].strip("`") for r in f_acts) == sorted(a["sig"] for a in acts.values()), FIND,
         "§2: the table's actions are not the module's six, by their signatures")
    order = [re.sub(r"\(.*\)$", "", r[0].strip("`")) for r in f_acts]
    need([r[1] for r in f_acts if r[0] == "`Impeach(p)`"] == [IMPEACH_REQUIRES], FIND,
         "§2: the table's requirement of Impeach has moved")
    need(acts["Impeach"]["text"].split("\n")[1:3] == IMPEACH_GUARDS, SPEC,
         "Impeach does not require Impeachable(p) and then p \\notin impeached")
    num = {a: i + 1 for i, a in enumerate(order)}
    f_tab = f1[1][2]
    krow = [r for r in f_tab if r[0] == f"`{MOD}.tla`"]
    need(len(krow) == 1 and krow[0][1] == str(T["total"]) and krow[0][2] == str(P["obligations"]), FIND,
         "§1: the table's row for OfficeRules.tla does not give the rows and obligations of the results files")
    m = re.fullmatch(r"(\d+), all as required", krow[0][3])
    need(m, FIND, "§1: the flip-test cell for OfficeRules.tla is not '<n>, all as required'")
    flips = int(m.group(1))

    thm_n, obl = len(thms), n(P["obligations"])
    c = Canvas(ID, "`OfficeRules.tla`: who may hold an office — the rules three modules each state for themselves, "
               "stated once",
               f"README: {q(kernel_sentence)} Persons, the offices they hold, pending nominations, impeachment and "
               "disqualification, \"and nothing else\" (README § `OfficeRules.tla`); \"every action is the weakest "
               f"step the text requires\". **TLC checks {T['total']} rows, every one as expected: {len(muts)} "
               f"mutations, each removing one guard, and {len(wit_rows)} witnesses. TLAPS proves {thm_n} theorems "
               f"in {obl} obligations**, each `Spec => []P` with exactly the mutations that break `P` excluded by "
               "hypothesis. Every "
               "theorem is safety. This is an exercise, not law (README, opening).",
               W, "README.md (opening; § How the specs are written and checked: the words, the sentence on the "
               "kernel, the flip-test sentence, What is not proved; § OfficeRules.tla: every block, both tables); "
               "specs/OfficeRules.tla (header, every paragraph; the declarations and their comments; every "
               "definition drawn, and the comment above it); specs/OfficeRules_proof.tla (header, every paragraph; "
               f"the invariants, the Mut...Admits lemmas, what each theorem's proof cites); {ROWS} (header, "
               f"sections, rows); {tf}; {pf}; {FIND} (§1: the table; §2, whole; §7, whole); the results files the "
               "findings' table counts, for its other rows; specs/ and rows/ digests compared at build time",
               state=STATE_KERNEL_WITNESSES, note=AMENDED_KERNEL_WITNESSES, pin=C.PIN_KERNEL_WITNESSES)
    c.group_rules = False   # column rules stop at group rows, whose labels run across
    X0, X1 = c.x0, c.x1
    WW = X1 - X0
    y = c.y

    # ---- status strip
    items = [(f"{MOD}.tla", [("checked", f"{T['total']} rows, all as expected"),
                             ("proved", f"{obl} obligations, {thm_n} theorems")]),
             ("Mutations", [((f"{len(muts)}: each removes one guard, and is COUNTEREXAMPLE where it is listed",
                              "violet", None), "")]),
             ("Witnesses", [("checked", f"{len(wit_rows)} violated, as required")]),
             ("Liveness", [(("none: every theorem is safety (findings §7); the module has no fairness", "grey",
                             "4 3"), "")]),
             ("Sampled rows", [(("none", "grey", "4 3"), "")]),
             ("Flip tests", [((f"{flips}, all as required (findings §1; no results file records a flip)", "pink",
                               None), "")]),
             ("Abstracted (README § `OfficeRules.tla`)", [("abstracted", "how an office is filled and by whom; "
                                                           "votes; sessions; terms …")])]
    y = status_strip(c, X0, X1, y, items)
    y += c.para(X0, y, WW, "**Checked** means TLC explored every reachable state at the constants in the row list. "
                "**Proved** means TLAPS discharged every obligation for every value of the constants the module's "
                "named assumptions admit. **Sampled** means random simulation found no error, and is never cited "
                "as a check; this module has no sampled row. \"None of these is a claim about law or practice\" "
                "(README § How the specs are written and checked).", 14.5, "muted") + 34

    # ---- band 1: the state and the six actions
    y = band(c, X0, y, "The state and the six actions: two relations of person–office pairs, two sets of persons, "
             "one flag")
    need("sets of `<<person, office>>` pairs" in f_state, FIND, "§2: the sentence on the state has moved")
    grows = "the kernel's `disqualified` only grows"
    need(grows in f7[0], FIND, "§7: the sentence that disqualified only grows has moved")
    pic = [
        ("`pending`", [f"Declared: {q(decl['pending'])} (its comment).",
                       "`pending \\subseteq Seats` (`TypeOK`); `pending = {}` at `Init`.",
                       "A relation: a set of `<<person, office>>` pairs (findings §2).",
                       "`Nominate` adds a pair; `Consent` takes the pair it acts on; `Move`, `Consent` and "
                       "`Convict` may each drop others: `pending'" + NBSP + "\\in" + NBSP + "SUBSET" + NBSP +
                       "…`."], "teal"),
        ("`holds`", [f"Declared: {q(decl['holds'])} (its comment).",
                     "`holds \\subseteq Seats` (`TypeOK`), where `" + one_line(defs, "Seats", SPEC).split("\\*")[0]
                     .strip() + "`.",
                     q(md(f_rel)) + " (findings §2)",
                     "`" + one_line(defs, "Holders", SPEC) + "`: the persons who hold any office."], "teal"),
        ("`impeached`", [f"Declared: {q(decl['impeached'])} (its comment).",
                         "`impeached \\subseteq Persons` (`TypeOK`): any number at once (witness "
                         "`NeverTwoTrials`).",
                         "`Impeach` adds a person; `Convict` and `Acquit` each take that person out."], "teal"),
        ("`disqualified`", [f"Declared: {q(decl['disqualified'])} (its comment).",
                            "`disqualified \\subseteq Persons` (`TypeOK`).",
                            "Set by `Convict` alone (read): `" + ONLY_GROWS + "`.",
                            f"Findings §7: \"{grows}\"."], "teal"),
        ("`keptOffice`", [f"Declared: {q(decl['keptOffice'])} (its comment).",
                          "A flag: `keptOffice \\in BOOLEAN`; FALSE at `Init`.",
                          "Set by `Convict` alone (read): `" + KEPT + "`.",
                          "`" + one_line(defs, "ConvictionRemoves", SPEC) + "` is the property that reads it."],
         "amber"),
    ]
    need("pending \\subseteq Seats" in defs["TypeOK"][0] and "keptOffice \\in BOOLEAN" in defs["TypeOK"][0] and
         "keptOffice = FALSE" in defs["Init"][0] and "pending = {}" in defs["Init"][0], SPEC,
         "TypeOK or Init does not read as drawn")
    need(all(f"pending' \\in SUBSET" in acts[a]["text"] for a in ("Move", "Consent", "Convict")), SPEC,
         "Move, Consent and Convict do not each let pending shrink")
    cw = 420
    gap = (WW - 80 - 5 * cw) / 4
    hs = max(250, max(c.card(0, 0, cw, t, b, draw=False, size=S) for t, b, _ in pic))
    ftop = y + 24
    ys = ftop + 46 + 120
    yb = ys + hs + 64
    f_bottom = ys + hs + 180
    c.region(X0, ftop, WW, f_bottom - ftop, "One step of `Next` is one of six actions; the numbers are the "
             "findings' table's order (findings §2)", "teal")
    xs = [X0 + 40 + i * (cw + gap) for i in range(5)]
    for x, (t, b, acc) in zip(xs, pic):
        c.card(x, ys, cw, t, b, accent=acc, h=hs, size=S)
    mid = ys + hs / 2

    def lab(a, text):
        return f"**{num[a]}** `{acts[a]['sig']}`: {text}"

    c.arrow([(xs[0] + cw / 2, ys - 112), (xs[0] + cw / 2, ys - 6)], "teal",
            label=lab("Nominate", "requires `MaySit(p)`; adds `<<p, o>>`"), lw=400, lsize=13.5)
    c.arrow([(xs[1] + cw / 2, ys - 112), (xs[1] + cw / 2, ys - 6)], "teal",
            label=lab("Move", "any persons take or leave any offices; each newcomer satisfies `MaySit`"),
            lw=400, lsize=13.5)
    c.arrow([(xs[0] + cw + 6, mid), (xs[1] - 6, mid)], "teal",
            label=lab("Consent", "the pair is pending and `StillQualified(p)`; `p` takes the office"),
            lw=gap - 80, lsize=13.5)
    c.arrow([(xs[1] + cw + 6, mid), (xs[2] - 6, mid)], "teal",
            label=lab("Impeach", "requires `Impeachable(p)`: `p \\in Holders`; and `p \\notin impeached`"),
            lw=gap - 80, lsize=13.5)
    c.arrow([(xs[2] + cw + 6, mid), (xs[3] - 6, mid)], "teal",
            label=lab("Convict", "if `dq`, `p` joins `disqualified`"), lw=gap - 80, lsize=13.5)
    c.arrow([(xs[2] + cw * 0.25, ys + hs + 6), (xs[2] + cw * 0.25, yb), (xs[1] + cw / 2, yb),
             (xs[1] + cw / 2, ys + hs + 6)], "teal", dash="7 5",
            label=f"**{num['Convict']}** `Convict` requires `Removed(p)`: `p` holds nothing after; others may be "
            "seated in the same step", lw=480, lsize=13.5)
    c.arrow([(xs[2] + cw * 0.75, ys + hs + 6), (xs[2] + cw * 0.75, yb), (xs[4] + cw / 2, yb),
             (xs[4] + cw / 2, ys + hs + 6)], "violet",
            label=f"**{num['Convict']}** `Convict` sets the flag when `p` still holds an office after: only "
            "`M_NO_REMOVAL`, which removes `Removed(p)`, lets it (`nr-removes`: COUNTEREXAMPLE)", lw=640,
            lsize=13.5)
    need(cells[("M_NO_REMOVAL", "ConvictionRemoves")]["name"] == "nr-removes" and
         res_breaks["M_NO_REMOVAL"].count("ConvictionRemoves") == 1 and
         all("ConvictionRemoves" not in res_breaks[m_] for m_ in muts if m_ != "M_NO_REMOVAL"), tf,
         "ConvictionRemoves is not broken by M_NO_REMOVAL alone, on the row nr-removes")
    c.arrow([(xs[2] + cw / 2, ys + hs + 6), (xs[2] + cw / 2, f_bottom - 22)], "teal", dash="7 5",
            label=lab("Acquit", "`p` leaves `impeached`; nothing else changes"), lw=420, lsize=13.5, lpos=0.72)
    y = f_bottom + 14
    y += c.legend(X0, y, [("arrow", "teal", "solid: a step that adds (a nomination, an office, an impeachment, a "
                           "disqualification)"),
                          ("arrow", "teal", "dashed: removal (from office, or from trial)", "7 5"),
                          ("arrow", "violet", "reached only under a mutation"),
                          ("box", "teal", "state of the model"),
                          ("box", "amber", "a flag: set by one action, read by one property")]) + 26

    c.text(X0, y + 16, "Every action, as the module writes it, beside what the findings say it requires and leaves "
           "open (findings §2's table, whole) and the guards it names (read from `OfficeRules.tla` at build time)",
           16, "ink", bold=True)
    y += 30
    arows = []
    for r in f_acts:
        a = acts[re.sub(r"\(.*\)$", "", r[0].strip("`"))]
        gl = []
        for g in a["guards"]:
            for g2 in (("Qualified", "Compatible") if g == "MaySit" else (g,)):
                via = "`MaySit` → " if g == "MaySit" else ""
                gl.append(f"{via}`{g2}`: removed by `{guards[g2][0]}`")
        arows.append([a["sig"], str(num[re.sub(r"\(.*\)$", "", a["sig"])]), md(r[1]), md(r[2]),
                      "\n".join(code(a["text"])), q(a["com"]) if a["com"] else "No comment of its own.",
                      "\n".join(gl) or "Names no guard a mutation removes.",
                      "Primes " + codes(x + "'" for x in a["primes"]) + ". UNCHANGED " +
                      (codes(a["unchanged"]) if a["unchanged"] else "nothing by name") + "."])
    acols = [("Action", 200, {"mono": True, "bold": True}), ("Arrow", 70), ("Requires (findings §2)", 400),
             ("Leaves open (findings §2)", 330), ("Its definition, as written", 640),
             ("The comment above it (module)", 600),
             ("Guards it names, and the mutation that removes each (read)", 480)]
    acols.append(("What it primes and leaves unchanged (read)", WW - sum(x[1] for x in acols)))
    y += c.table(X0, y, acols, arows, size=13, accent="teal") + 26
    gdefs = ["Qualified", "Compatible", "MaySit", "StillQualified", "Impeachable", "Removed"]
    need("The checks each mutation removes" in C.read(SPEC), SPEC, "the guards' section comment has moved")
    y += row_cards(c, X0, y, WW, 24, [
        ("`Next`, `Spec` and `Init`, as written", code(defs["Next"][0]) + code(defs["Spec"][0]) +
         code(defs["Init"][0]), "teal", {"bullets": False}),
        ("\"The checks each mutation removes\" (the module's own heading), as written",
         [f"`{one_line(defs, g, SPEC)}`" for g in gdefs] +
         ["Each mutation is the first disjunct of one guard, so `Mut = \"M_X\"` makes that guard true of everyone "
          "(the `Mut…Admits` lemmas, proved)."], "violet", {"bullets": False}),
        ("Every action is the weakest step the text requires", [
            q(H[1]["whole"]) + " (module header)", f"README: {q(md(r_weak))}"], "blue", {}),
        ("What the module is for", [q(md(r_open)) + " (README § `OfficeRules.tla`)",
                                    f"Findings §2: {q(md(f_state))}"], "blue", {}),
        ("Not a claim about law or practice", [
            "The citations (Art. I §6 cl. 2 and the rest) are the module's reading of the text. That a property "
            "holds here says what this transition system admits.",
            "\"None of these is a claim about law or practice.\" (README § How the specs are written and checked)"],
         "grey", {}),
    ], size=13.5, widths=[640, 640, 800, 660, WW - 2740 - 96]) + 50

    # ---- band 2: the properties
    y = band(c, X0, y, "The four properties: the README's table, every row and column, beside the module header, "
             "the definitions and the proofs (README § `OfficeRules.tla`)")
    prows = []
    for r in r_props:
        p_ = r[0].strip("`")
        rb = re.findall(r"`(M_\w+)`", r[2])
        tb = [m_ for m_ in muts if p_ in res_breaks[m_]]
        agree = set(rb) == set(tb) == set(excluded[p_])
        t_ = own[p_]
        cl = [p_, md(r[1]), r[2], q(h_props[p_]), f"`{one_line(defs, p_, SPEC)}`", codes(tb),
              f"`{t_['name']}`, assuming " + codes(t_["assume"]),
              "[[teal|all three agree]]" if agree else "[[red|disagree]]"]
        if not agree:
            disagreements.append(p_)
        prows.append(cl if agree else {"cells": cl, "accent": "red"})
    pcols = [("Property", 230, {"mono": True, "bold": True}), ("Text (README)", 280), ("Broken by (README)", 330),
             ("Module header, PROPERTIES (the whole entry)", 780), ("Its definition, as written", 440),
             ("COUNTEREXAMPLE under (results file)", 330), ("Proved (proof results file)", 600)]
    pcols.append(("README, results and hypotheses (the diagram's check)", WW - sum(x[1] for x in pcols)))
    y += c.table(X0, y, pcols, prows, size=13.5, accent="blue") + 24
    y += row_cards(c, X0, y, WW, 24, [
        ("`Safety`: the four together", code(defs["Safety"][0]) + [
            "Run unmutated only (`k-safety`), and proved as `SafeAlways` under `Mut = \"none\"`. It is not a row "
            "of the README's table."], "blue", {"bullets": False}),
        ("`TypeOK`: holds under every mutation", code(defs["TypeOK"][0]) + [
            "Checked under `none` and each of the " + str(len(muts)) + " mutations, HOLDS on every row; proved as "
            "`TypeOKAlways` with no hypothesis. It is not a row of the README's table."], "teal",
         {"bullets": False}),
        ("The module header, opening", [q(H[0]["whole"])], "blue", {}),
        ("The constants", [f"`{k}`: {q(decl[k])} (its comment)" for k in ("Mut", "Persons", "Legislators",
                                                                         "Offices")] +
         ["`" + join([defs["Muts"][0]]) + "`",
          "`ASSUME MutOK == Mut \\in Muts`; `ASSUME LegislatorsWF == Legislators \\subseteq Persons`"], "teal", {}),
    ], size=13.5, widths=[620, 620, 1100, WW - 2340 - 72]) + 50
    need(re.search(r"^ASSUME MutOK     == Mut \\in Muts$", C.read(SPEC), re.M) and
         re.search(r"^ASSUME LegislatorsWF == Legislators \\subseteq Persons$", C.read(SPEC), re.M), SPEC,
         "the two assumptions do not read as drawn")

    # ---- band 3: the mutations
    y = band(c, X0, y, f"The {len(muts)} mutations: each removes one guard (module header, MUTATIONS)",
             accent="violet")
    using = {}
    for g in gdefs:
        if g == "MaySit":
            continue
        via = "MaySit" if g in ("Qualified", "Compatible") else g
        using[g] = [a for a in order if via in acts[a]["guards"]]
    murows = []
    for m_ in muts:
        g = GUARD_OF[m_]
        hb, sb, rb, tb = hdr_breaks(m_), sec_breaks[m_], readme_breaks[m_], res_breaks[m_]
        agree = set(hb) == set(sb) == set(rb) == set(tb)
        lm = lemmas[m_]
        cl = [m_, q(h_muts[m_]), f"`{one_line(defs, g, SPEC)}`" + ("\nthrough `MaySit`" if g in
                                                                 ("Qualified", "Compatible") else ""),
              ", ".join(f"**{num[a]}** `{a}`" for a in using[g]), codes(rb),
              ", ".join(f"[[red|{x}]]" for x in tb) or "none",
              f"`{lm['name']}`: {q(lm['com'])} (the comment above it)\n`ASSUME Mut = \"{m_}\"`\n"
              f"`PROVE {lm['prove']}`",
              "[[teal|all four agree]]" if agree else "[[red|disagree]]"]
        if not agree:
            disagreements.append(m_)
        murows.append(cl if agree else {"cells": cl, "accent": "red"})
    mucols = [("Mutation", 210, {"mono": True, "bold": True}), ("Module header, MUTATIONS (the whole entry)", 640),
              ("The guard it removes, as written", 560), ("Actions that name the guard (read)", 330),
              ("Listed against, in the README's Broken by", 340), ("COUNTEREXAMPLE on (results file)", 340),
              ("What it admits: its lemma, proved (proof module)", 540)]
    mucols.append(("Header, row list, README and results (the diagram's check)", WW - sum(x[1] for x in mucols)))
    y += c.table(X0, y, mucols, murows, size=13.5, anchor="mutations", accent="violet") + 22
    y += c.para(X0, y, WW, "The README's section has no column of earlier text, doctrine or practice for these "
                "mutations, and the diagram adds none; the header's entries are drawn whole. A mutation leaves "
                "every other guard in place: under each, the properties it is not listed against still hold "
                "(the matrix below).", 13.5, "muted") + 40

    # ---- band 4: the matrix
    y = band(c, X0, y, f"Every mutation by every property, read from `{tf[8:]}` at build time")
    mrows = []
    for m_, (title, _) in zip(["none"] + muts, sections[:-1]):
        cl = [m_]
        for p_ in mprops:
            r = cells.get((m_, p_))
            cl.append(f"{verdict(r)} · {n(r['states'])} · `{r['name']}`" if r else "not run")
        cl.append(f"# --- {title}")
        mrows.append(cl)
    pw = 410
    mcols = [("Mut", 220, {"mono": True, "bold": True})] + [(p_, pw) for p_ in mprops]
    mcols.append(("The row list's section heading, as written", WW - sum(x[1] for x in mcols)))
    y += c.table(X0, y, mcols, mrows, size=13, anchor="matrix") + 22
    y += c.para(X0, y, WW, "Each cell: the verdict, the distinct states the results file records, and the row. A "
                "counterexample stops the search, so its count is of the states found by then. Under each value of "
                "`Mut` every HOLDS row records one count (checked at build time): " +
                "; ".join(f"`{m_}` {n(full[m_])}" for m_ in ["none"] + muts) +
                ". `Safety` is run unmutated only; its theorem assumes `Mut = \"none\"`.", 13.5, "muted") + 40

    # ---- band 5: every row
    y = band(c, X0, y, f"Every TLC row ({T['total']}), in the row list's order", status="checked",
             extra="all as expected")
    exp = {f[0]: f[5] for _, fs_ in sections for f in fs_}
    by_name = {r["name"]: r for r in T["rows"]}
    LW = (WW - 40) / 2
    rcols = [("Row", 200, {"mono": True, "bold": True}), ("Mut", 200), ("Spec · kind", 190), ("Property", 330),
             ("Row list expects", 220), ("Verdict (results)", 220), ("Distinct states", 140)]
    rcols.append(("As expected", LW - sum(x[1] for x in rcols)))

    def rows_of(secs):
        out = []
        for title, fs_ in secs:
            short = title.split(":")[0] + ": …" if ":" in title else title     # whole, it runs under the rules
            out.append({"group": f"# --- {short}", "accent": "green" if title.startswith("witnesses") else
                        ("teal" if title == "none" else "violet")})
            for f in fs_:
                r = by_name[f[0]]
                out.append([r["name"], f"`{r['mut']}`", f"{r['spec']} · {r['kind']}", f"`{r['prop']}`", exp[f[0]],
                            verdict(r), n(r["states"]), "yes" if r["ok"] else "[[red|NO]]"])
        return out

    mark = c.open_anchor("rows", explicit=True)
    h1 = c.table(X0, y, rcols, rows_of(sections[:4]), size=13, accent="teal")
    h2 = c.table(X0 + LW + 40, y, rcols, rows_of(sections[4:]), size=13, accent="teal")
    c.close_anchor(mark, X0, y, WW, max(h1, h2), "amber")
    y += max(h1, h2) + 22
    y += c.para(X0, y, WW, "The groups are the row list's sections, each named by the start of its heading. The "
                "headings of the first " + str(len(sections) - 1) + " are drawn whole in the last column of the "
                f"matrix above; the last is \"# --- {sections[-1][0]}\".", 13.5, "muted") + 40

    # ---- band 5b: the witnesses
    y = band(c, X0, y, "Witnesses: each `Never…` must be violated unmutated, so what it rules out is reachable in "
             "the model", status="checked", extra="existential, never proved")
    xr, yr, RW = X0, y, WW
    wrows = []
    for r in wit_rows:
        dfn = re.sub(r"\s+", " ", defs[r["prop"]][0])
        wrows.append([r["prop"], f"`{r['name']}`", f"`{dfn}`", q(h_wits[r["prop"]]) if h_wits[r["prop"]] else
                      "Named, with no text of its own.", verdict(r), n(r["states"]),
                      "checked: violated, as required"])
    wcols = [("Witness", 300, {"mono": True, "bold": True}), ("Row", 200), ("Its definition, as written", 760),
             ("Module header, WITNESSES (the whole entry)", 1300), ("Verdict", 200), ("Distinct states", 160)]
    wcols.append(("Status", RW - sum(x[1] for x in wcols)))
    yr += c.table(xr, yr, wcols, wrows, size=13, anchor="witnesses", accent="green") + 24
    op_def, op_com = defs["OnePending"]
    yr += row_cards(c, xr, yr, RW, 24, [
        ("What a witness is", [
            "A violated `Never…` row shows that the model, unmutated, reaches a state where the thing happens: "
            "someone seated, two offices in one person, a nominee disqualified while pending. It is a fact about "
            "the model's reachable states at these constants, [[amber|checked and never proved]].",
            "".join(f"`{w}` is an action property: what its row shows is a step the model takes, and TLC "
                    "records no state count for it." for w in ACTION_WITNESSES),
            q(EXISTENTIAL.replace("**", "")) + " (README § What is not proved)",
            f"Proof module header: {q(PH[4]['whole'])}"], "green", {"status": "checked"}),
        ("What must hold and what must fail (row list header, quoted whole)",
         [q(x) for x in rhead["expected"]], "teal", {"status": "checked"}),
        ("The constants and the constraint (row list header; results file, Constants and Config)",
         [f"`{x}`" for x in rhead["const"]] + [f"`{x}`" for x in rhead["cfg"]] +
         [q(rhead["note"][len("Constants: "):]) + " (row list)",
          f"`{join([op_def])}`: {q(op_com)} (the comment above it)",
          "No row overrides a constant (read). The module has no `.cfg` file: the row list gives the constants."],
         "teal", {"status": "checked"}),
        ("The evidence (read from the results file)", [
            f"`{tf[8:]}`, {T['date']}: {T['total']} rows, {T['as_expected']} as expected, {T['not']} not, "
            f"{T['error']} ERROR.",
            f"Checker: {T['checker'].split(' sha256')[0]}.", f"Flags: {q(T['flags'])}.",
            f"`{MOD}.tla` and `{ROWS}` by sha256, each equal to the file in the tree now (checked at build time).",
            q(T["words"]) + " (Words)"], "teal", {"status": "checked"}),
    ], size=13.5)
    need(not (C.ROOT / "specs" / f"{MOD}.cfg").exists(), SPEC, "there is an OfficeRules.cfg the diagram does not draw")
    y = yr + 50

    # ---- band 6: the proofs
    y = band(c, X0, y, f"The proofs: every theorem in `{pf[8:]}`, with its hypotheses", status="proved",
             extra=f"{obl} obligations")
    bullet_of = dict(zip(PROPS, bullets_p))
    trows = []
    for p_ in mprops:
        t_ = own[p_]
        tb = [m_ for m_ in muts if p_ in res_breaks[m_]] if p_ in PROPS else []
        if p_ == "Safety":
            exact = "its hypothesis is `Mut = \"none\"`: the rows run it unmutated only"
            ok = True
        else:
            ok = set(tb) == set(excluded[p_])
            exact = "[[blue|yes]]" if ok else "[[red|no]]"
        cl = [t_["name"], ", ".join(t_["assume"]) or "none: every mutation", t_["prove"],
              f"`{ph_entry[t_['name']]}`", codes(tb) or ("none" if p_ != "Safety" else "not run mutated"), exact,
              codes(cites[t_["name"]]), q(bullet_of[p_]) if p_ in bullet_of else "—"]
        if not ok and p_ not in disagreements:
            disagreements.append(p_)
        trows.append(cl if ok else {"cells": cl, "accent": "red"})
    tcols = [("Theorem", 290, {"mono": True, "bold": True}), ("ASSUME (read)", 440, {"mono": True}),
             ("PROVE (read)", 320, {"mono": True}), ("Proof header, THEOREMS, as written", 390),
             ("COUNTEREXAMPLE under, in the TLC results (read)", 330),
             ("Excludes exactly those (the proof header's claim, checked here)", 250),
             ("Its proof cites (read from the proof module)", 420)]
    tcols.append(("Proof header, INDUCTIVE STRENGTHENING (the whole bullet)", WW - sum(x[1] for x in tcols)))
    y += c.table(X0, y, tcols, trows, size=13, anchor="theorems", accent="blue") + 26

    lrows = []
    for m_ in muts:
        lm = lemmas[m_]
        lrows.append([lm["name"], q(lm["com"]), f'Mut = "{m_}"', lm["prove"], f"`BY DEF {lm['by']}`",
                      f"`{one_line(defs, lm['by'], SPEC)}`"])
    lcols = [("Mutation lemma", 250, {"mono": True, "bold": True}), ("The comment above it", 290),
             ("ASSUME", 250, {"mono": True}), ("PROVE", 270, {"mono": True}), ("Proof", 200)]
    LT = 1840
    lcols.append(("The guard, as written", LT - sum(x[1] for x in lcols)))
    c.text(X0, y + 16, "What each mutation admits: one lemma a mutation, proved (proof module)", 16, "blue",
           bold=True)
    c.text(X0 + LT + 30, y + 16, "Two points of its proof (findings §2), and the invariants the proof adds", 16,
           "pink", bold=True)
    y += 30
    th = c.table(X0, y, lcols, lrows, size=13, accent="blue", draw=False)
    cwid = (X1 - (X0 + LT + 30) - 24) / 2
    specs = [
        ("Findings §2: \"Two points of its proof are worth keeping\"", [q(md(b)) for b in f_points], "pink", {}),
        ("The invariants the proof module adds, as written",
         [f"`{one_line(pdefs, k, PROOF)}`" for k in ("NomineesCompatible", "InvI", "InvT")] +
         ["`InvI` is what `IncompatibilityAlways` inducts on, and `InvT` what `OnlyOfficersTriedAlways` does "
          "(read from their proofs); `Disqualification` is proved as stated, from `InitDisqualification` and "
          "`NextDisqualification`."], "blue", {"bullets": False}),
    ]
    need("InvI" in "".join(cites["IncompatibilityAlways"]) and "NextInvT" in cites["OnlyOfficersTriedAlways"] and
         cites["DisqualificationAlways"] == ["NextDisqualification", "InitDisqualification"], PROOF,
         "the theorems do not cite the lemmas drawn")
    ch = max(th, max(c.card(0, 0, cwid, t, b, draw=False, size=13.5, bullets=k.get("bullets", True))
                     for t, b, _, k in specs))
    c.table(X0, y, lcols, lrows, size=13, accent="blue")
    cx = X0 + LT + 30
    for t, b, acc, k in specs:
        c.card(cx, y, cwid, t, b, accent=acc, h=ch, size=13.5, **k)
        cx += cwid + 24
    y += ch + 26

    ftab_rows = []
    for r in f_tab:
        name = r[0].strip("`").replace(".tla", "")
        need(name in C.RESULTS and C.RESULTS[name][1], FIND, f"§1: the table names {name}, which has no results")
        tt, pp = C.tlc_results(C.RESULTS[name][0]), C.proof_results(C.RESULTS[name][1])
        same = r[1] == str(tt["total"]) and r[2] == str(pp["obligations"])
        cl = [md(r[0]), r[1], r[2], md(r[3]), f"{tt['total']} rows · {n(pp['obligations'])} obligations" +
              ("" if same else " · [[red|differs]]")]
        if not same:
            disagreements.append(f"findings §1 {name}")
        ftab_rows.append({"cells": cl, "accent": "red"} if not same else
                         ({"cells": cl, "accent": "pink"} if name == MOD else cl))
    fcols = [("Module", 330), ("TLC rows", 100), ("Obligations", 120), ("Flip tests", 330)]
    FT = 1140
    fcols.append(("The results files say (read)", FT - sum(x[1] for x in fcols)))
    c.text(X0, y + 16, "Findings §1: the table, whole (this module's row tinted)", 16, "pink", bold=True)
    y += 30
    fh = c.table(X0, y, fcols, ftab_rows, size=13, accent="pink", draw=False)
    cx = X0 + FT + 24
    cwid = (X1 - cx - 48) / 3
    specs = [
        ("Flip tests: recorded in prose only", [
            f"Findings §1: {flips} flip tests for `{MOD}.tla`, \"all as required\". No results file records a "
            "flip, so this count is the findings' and is not read from evidence.",
            f"README: {q(FLIP_SENTENCE)}",
            f"Proof module header: {q(PH[5]['whole'])}"], "pink", {}),
        ("No assumption is used; nothing is proved of liveness", [
            q(PH[2]["whole"]) + " (proof module header)",
            "Neither name occurs in the proof module below its header (checked at build time).",
            f"Findings §7: {q(md(f_live))} Every PROVE is `Spec => []P` (read), and `{MOD}.tla` names no "
            "fairness (read)."], "blue", {}),
        ("What was proved (read from the proof results file)", [
            f"**{obl} obligations, all proved**, {P['date']}. Prover: {P['prover'].split(' sha256')[0]}; "
            f"backends: {P['backends']}.",
            "Modules by sha256: " + codes(P["modules"]) + ", each equal to the tree now (checked at build time). "
            f"Names `{P['tlc_file'][8:]}` by its sha256, also equal now.",
            f"The other {len(other_lemmas)} lemmas (read): " + codes(other_lemmas) + ".",
            q(PH[0]["whole"]) + " (proof module header)"], "blue", {"status": "proved"}),
    ]
    cws = spread(3 * cwid, [sum(len(x) for x in b) + (120 if k.get("status") else 0) for _, b, _, k in specs], 500)
    ch = max(fh, max(c.card(0, 0, cw_, t, b, draw=False, size=13.5, status=k.get("status"))
                     for cw_, (t, b, _, k) in zip(cws, specs)))
    c.table(X0, y, fcols, ftab_rows, size=13, accent="pink")
    for cw_, (t, b, acc, k) in zip(cws, specs):
        c.card(cx, y, cw_, t, b, accent=acc, h=ch, size=13.5, **k)
        cx += cw_ + 24
    y += ch + 50

    # ---- band 7: the mappings, the findings, what is abstracted
    y = band(c, X0, y, "Into and out of the kernel, what the README's section shows, and what is abstracted")
    kernel_names = set(muts)
    shared = []
    mrows2 = []
    for r in r_maps:
        names = re.findall(r"`(M_\w+)`", r[1])
        need(re.fullmatch(r"`M_\w+`(, `M_\w+`)*", r[1]) and re.fullmatch(r"`\w+ToOfficeRules\.tla`", r[0]),
             "README.md", "§ OfficeRules.tla: a row of the mapping table is not a mapping and a list of mutations")
        shared += [x for x in names if x in kernel_names]
        mrows2.append([r[0], ", ".join(names)])
    need([r[0].strip("`").replace(".tla", "") for r in r_maps] ==
         [m_ for m_ in C.MAPPINGS if m_.endswith("ToOfficeRules")], "README.md",
         "§ OfficeRules.tla: the mapping table's rows are not the three mappings into the kernel")
    MT = 1500
    m2cols = [("Mapping", 340)]
    m2cols.append(("Theorem `Spec => K!Spec` assumes `Mut` is none of", MT - 340))
    c.text(X0, y + 16, "README § `OfficeRules.tla`: the mapping table, whole", 16, "blue", bold=True)
    y += 30
    mh = c.table(X0, y, m2cols, mrows2, size=13.5, accent="blue", draw=False)
    cx = X0 + MT + 24
    cwid = (X1 - cx - 24) / 2
    c4, c5 = linked(poster_link("C4"), "diagram C4"), linked(poster_link("C5"), "diagram C5")
    c5_cap = linked(poster_link("C5"), "Diagram C5")
    specs = [
        ("Where the mappings are drawn", [
            f"Into this module, three refinements: `ConstitutionToOfficeRules.tla`, `ExecutiveToOfficeRules.tla` "
            f"and `JudiciaryToOfficeRules.tla`, drawn on {c4}.",
            f"Out of it, a table: `OfficeRulesToGovernment.tla`, drawn on {c5}.",
            "The mutation names in the table at the left are set plain: they are the mapped modules' mutations, "
            f"not this module's, though {len(shared)} of the entries are names the kernel uses too "
            f"({', '.join(x + times(shared.count(x)) for x in dict.fromkeys(shared))}; computed)."], "grey", {}),
        ("The way out (README § `OfficeRules.tla`, the paragraph's first two sentences)", [
            q(WAY_OUT), "The paragraph goes on to the rows that hold, the rows violated on purpose and the ten "
            f"witnesses, and ends: {q(WAY_OUT_ENDS)} {c5_cap} draws them."], "blue", {}),
    ]
    ch = max(mh, max(c.card(0, 0, cwid, t, b, draw=False, size=13.5) for t, b, _, k in specs))
    c.table(X0, y, m2cols, mrows2, size=13.5, accent="blue")
    for t, b, acc, k in specs:
        c.card(cx, y, cwid, t, b, accent=acc, h=ch, size=13.5, **k)
        cx += cwid + 24
    y += ch + 26
    y += row_cards(c, X0, y, WW, 24, [(f"README § `OfficeRules.tla`, What it shows, {i + 1} of {len(r_bullets)}",
                                       [q(md(b))], "pink", {}) for i, b in enumerate(r_bullets)], size=13.5,
                   widths=spread(WW - 24 * (len(r_bullets) - 1), [len(b) for b in r_bullets], 500)) + 26
    need(r_abs.startswith("Abstracted in the kernel: ") and H[5]["whole"].startswith("ABSTRACTED. "), "README.md",
         "the paragraphs on what is abstracted do not open as drawn")
    y += row_cards(c, X0, y, WW, 24, [
        ("README § `OfficeRules.tla`, Abstracted in the kernel", [q(md(r_abs[len("Abstracted in the kernel: "):]))],
         "grey", {"status": "abstracted"}),
        ("The module header, ABSTRACTED", [q(H[5]["whole"][len("ABSTRACTED. "):])], "grey",
         {"status": "abstracted"}),
        (f"Findings §7, What is not here (all {len(f7)} bullets)", [md(b) for b in f7], "pink", {}),
    ], size=13.5, widths=[760, 1040, WW - 1800 - 48]) + 10

    if disagreements:
        print(f"  NOTE B9 disagreements drawn red: {disagreements}")
    return c
