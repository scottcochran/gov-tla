"""B8 — GovernmentNorms.tla: norms over the authority graph, and one norm, compliance with the courts.

The mechanism (the graph, the record of what courts strike, the act the norm forbids and its guard), every disjunct
of NormNext as the module writes it, the README's two tables whole beside the module header, every property the
rows run by configuration and by norm setting with the verdicts and counts read from the named TLC results file,
the M_UPHOLD rows, the witnesses, the deadlock and liveness rows, the theorems with their hypotheses read from the
proof results file and grouped as the proof header groups them, and the README's findings.

Build-time reads and checks (each raises corpus.CorpusError, so the generator prints ERROR):
  - corpus.RESULTS["GovernmentNorms"]: both files parse; every row is as expected; no row is sampled;
  - the README summary table's GovernmentNorms counts equal the counts read from the results files;
  - every digest on the results files' Modules: and Rows: lines equals the file in the tree now, and the proof
    results file names the TLC results file by its current sha256;
  - README § GovernmentNorms.tla has the blocks README_SHAPE records, in order, and its two tables parse; the
    module header and the proof module header have the paragraphs HEADER_SHAPE and PROOF_HEADER_SHAPE record;
  - the disjuncts of NormNext are ACTIONS, and Defy alone names Abides, with GUARD;
  - the row list's sections are ROW_SECTIONS; its rows are the results file's, in order; each row's name gives its
    configuration, norm setting and band, and they match its constants; constraint=LawRowsBound is on exactly the
    a rows of NormSpec;
  - the four property sections run the same properties; with the norm every one HOLDS; without it the
    COUNTEREXAMPLEs are exactly FAILS_WITHOUT_NORM, in both configurations, and the README names those three;
  - the witnesses are all violated, the M_UPHOLD rows all hold, no deadlock row fails, and the liveness rows are
    as LIVENESS records;
  - the theorems that assume the norm are THEOREMS_WITH_NORM, the names the proof header lists under WITH THE NORM;
    SafetyWithoutTheNorm is Government_proof's LocalSafety without NOT_WITHOUT_NORM, and every conjunct but TypeOK
    has a theorem of its own;
  - the README's sentence that no claim is made reads as NO_CLAIM.
A theorem whose mutation hypotheses differ from those of Government_proof.tla's theorem on the same formula is
drawn red, not failed: it is a disagreement between two records.
"""
import re

from lib import Canvas, STATUS, text_width, STATE_NORMS, linked, poster_link
import corpus as C

ID, SLUG = "B8", "government-norms"

W = 3400
S = 14
MOD = "GovernmentNorms"
SPEC = "specs/GovernmentNorms.tla"
PROOF = "specs/GovernmentNorms_proof.tla"
ROWS = "rows/GovernmentNorms-rows.txt"
CFG = "specs/GovernmentNorms.cfg"
GOV = "specs/Government.tla"
GOV_PROOF = "specs/Government_proof.tla"
NBSP = " "

# What the records are expected to say. Each is compared with them at build time.
README_HEAD = "### `GovernmentNorms.tla` — norms over the authority graph"
README_SHAPE = [  # (kind, text the block starts with): the section's blocks in order
    ("p", "Not constitutional text either"), ("p", "In `Government.tla` a court"),
    ("table", "| Norm | Forbids | Binds | Property |"), ("table", "| Added | What it is |"),
    ("p", "The rows run every property"), ("p", "What it shows:"), ("ul", "**Three properties notice"),
    ("p", "The proof ("), ("p", "Abstracted:"),
]
HEADER_SHAPE = [  # the module header's paragraphs, in order: the text each starts with
    "Norms over the authority graph", "Government.tla is extended and not edited", "A NORM is a guard",
    "ComplyWithCourts", "STATE added to Government's:", "ACTIONS.", "PROPERTIES, each local",
    "A norm is not a mutation", "WITNESSES.", "LIVENESS.", "ABSTRACTED.",
]
PROOF_HEADER_SHAPE = [
    "Proofs for GovernmentNorms.tla.", "A norm is a hypothesis", "WITH THE NORM", "WITH THE NORM AND WITHOUT IT",
    "The proofs without the norm rest", "NOT PROVED HERE.",
]
ACTIONS = ["\\E e \\in challenged : NormReview(e)", "OtherLawStep", "\\E e \\in struck : Defy(e)"]
NORM = "ComplyWithCourts"
GUARD = 'Abides("ComplyWithCourts", FALSE)'
NORM_HYP = '"ComplyWithCourts" \\in Norms'
ROW_SECTIONS = [
    "ComplyWithCourts in force, every property, one agency under LawRowsBound",
    "ComplyWithCourts in force, every property, one inferior court",
    "Without ComplyWithCourts, every property, one agency under LawRowsBound",
    "Without ComplyWithCourts, every property, one inferior court",
    "M_UPHOLD without the norm: no court strikes anything, so there is nothing to defy",
    "Witnesses: each Never... must be violated",
    "Deadlock: no reachable state is terminal",
    "Liveness: Government's liveness rows, with and without the norm",
]
FAILS_WITHOUT_NORM = ["RulingsBind", "ActsFollowEdges", "EveryActIsAnEdge"]
LIVENESS = {"UnconstitutionalEdgesAreStruck": "HOLDS", "NoBehaviour": "COUNTEREXAMPLE"}   # under NormFairSpec
THEOREMS_WITH_NORM = ["NormRefinesLaw", "NormSafeAlways", "RulingsBindAlways"]
# the three the proof header lists by name under WITH THE NORM AND WITHOUT IT (the others it calls Norm...)
THEOREMS_WITHOUT_NORM_NAMED = ["NormTypeOKAlways", "RulingsAreRecordedHolds", "NormTextChangesOnlyByArticleV",
                               "NormStatutesChangeOnlyByLawOrCourt", "SafeWithoutTheNorm"]
NOT_WITHOUT_NORM = ["ActsFollowEdges"]      # LocalSafety's conjuncts that SafetyWithoutTheNorm leaves out
NO_CLAIM = "Not modelled, and no claim either way: whether any official has defied or would defy a court."
ROWNAME = re.compile(r"(?:([wdl])-)?([ac])-(uphold-)?(on|off)(?:-[a-z0-9-]+)?")
OVERRIDES = {"Agencies={}", "Courts={ct1}", "Norms={}", 'RemoverOptions={"PresidentForCause"}'}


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
    """README prose as the library's rich text: *italics* are set plain (the library has no italic run)."""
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


# ---------------------------------------------------------------------------------------------- the README section
def readme_blocks():
    """README § GovernmentNorms.tla as blocks: ("p", text), ("table", header, rows) or ("ul", [items]), checked
    against README_SHAPE."""
    lines = C.read("README.md").splitlines()
    need(README_HEAD in lines, "README.md", f"no heading {README_HEAD!r}")
    i = lines.index(README_HEAD)
    j = next((k for k in range(i + 1, len(lines)) if lines[k].startswith(("## ", "### "))), None)
    need(j, "README.md", "§ GovernmentNorms.tla has no end")
    blocks, cur = [], []
    for ln in lines[i + 1:j] + [""]:
        if ln.strip():
            cur.append(ln)
            continue
        if not cur:
            continue
        if cur[0].startswith("|"):
            need(len(cur) > 2 and cur[1].startswith("|---"), "README.md",
                 f"§ GovernmentNorms.tla: table {cur[0]!r} has no rule line or no row")
            ncols = cur[0].count("|") - 1
            rows = [[x.strip() for x in r.strip().strip("|").split("|")] for r in cur[2:]]
            need(all(len(r) == ncols for r in rows), "README.md",
                 f"§ GovernmentNorms.tla: a row of table {cur[0]!r} does not have {ncols} cells")
            blocks.append(("table", cur[0], rows))
        elif cur[0].startswith("- "):
            items = []
            for r in cur:
                if r.startswith("- "):
                    items.append([r[2:]])
                else:
                    need(r.startswith("  "), "README.md", f"§ GovernmentNorms.tla: bullet line not indented: {r!r}")
                    items[-1].append(r)
            blocks.append(("ul", [join(x) for x in items]))
        else:
            blocks.append(("p", join(cur)))
        cur = []
    need(len(blocks) == len(README_SHAPE), "README.md",
         f"§ GovernmentNorms.tla has {len(blocks)} blocks, the diagram draws {len(README_SHAPE)}")
    for b, (kind, start) in zip(blocks, README_SHAPE):
        first = b[1][0] if kind == "ul" else b[1]
        need(b[0] == kind and first.startswith(start), "README.md",
             f"§ GovernmentNorms.tla: expected a {kind} starting {start!r}, found a {b[0]} starting {first[:40]!r}")
    return blocks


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
    """The header comment's paragraphs (blank-line separated), each split into its lead text, its entries (a name
    three spaces in, its text, and continuation lines indented further) and the text after them. Checked against
    `shape`. Returns [(whole, lead, [(name, text)], tail)]."""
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
        need(join(lines).startswith(start), rel, f"header: expected a paragraph starting {start!r}, found "
             f"{join(lines)[:40]!r}")
        lead, entries, tail = [], [], []
        for ln in lines:
            m = re.match(r"^   (\S+)\s+(\S.*)$", ln)
            if m and not ln.startswith("    ") and not tail:
                entries.append([m.group(1), [m.group(2)]])
            elif entries and not tail and re.match(r"^\s{6,}\S", ln):
                entries[-1][1].append(ln)
            elif entries:
                tail.append(ln)
            else:
                lead.append(ln)
        out.append((join(lines), join(lead), [(a, join(b)) for a, b in entries], join(tail)))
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


def conjuncts(defs, name, rel):
    need(name in defs, rel, f"no definition of {name}")
    return re.findall(r"\b([A-Z]\w+)\b", defs[name][0].split("==", 1)[1])


def read_module():
    spec = C.read(SPEC)
    defs = definitions(SPEC)
    need("NormNext" in defs, SPEC, "no NormNext")
    nx = defs["NormNext"][0].split("\n")
    need(nx[0].strip() == "NormNext ==" and all(re.match(r"^\s+\\/ \S", x) for x in nx[1:]), SPEC,
         "NormNext is not a list of disjuncts, one a line")
    disj = [re.sub(r"^\s+\\/ ", "", x) for x in nx[1:]]
    need(disj == ACTIONS, SPEC, f"the disjuncts of NormNext are {disj}, the diagram draws {ACTIONS}")
    acts = []
    for d in disj:
        name = re.search(r"(\w+)(?:\(e\))?$", d).group(1)
        need(name in defs, SPEC, f"NormNext names {name}, which the module does not define")
        txt = defs[name][0]
        acts.append(dict(name=name, disj=d, text=txt, com=defs[name][1],
                         sets=re.findall(r"\b(\w+)' =", txt),
                         unchanged=re.findall(r"UNCHANGED\s+(<<[^>]*>>|\w+)", txt),
                         guard=re.findall(r"Abides\([^)]*\)", txt)))
    guarded = {a["name"]: a["guard"] for a in acts if a["guard"]}
    need(guarded == {"Defy": [GUARD]}, SPEC, f"the actions that name a norm's guard are {guarded}, not Defy with "
         f"{GUARD}")
    need(re.search(r'^AllNorms == \{"' + NORM + r'"\}$', spec, re.M), SPEC, f"AllNorms is not {{\"{NORM}\"}}")
    decl = {}
    for v in ("struck", "defied"):
        m = re.search(rf"^\s+{v},?\s+\\\*\s*(.+)$", spec, re.M)
        need(m, SPEC, f"no declaration of {v} with a comment")
        decl[v] = m.group(1).strip()
    need(re.search(r"^EXTENDS Government$", spec, re.M), SPEC, "does not read 'EXTENDS Government'")
    return defs, acts, decl


def read_rows(T, tf):
    """The row list's sections and what it alone records (constraint=); every results row is given its
    configuration (conf), its norm setting (norm), its band and its constraint."""
    sections, opts = [], {}
    for ln in C.read(ROWS).splitlines():
        if ln.startswith("# --- "):
            sections.append((ln[6:].strip(), []))
            continue
        if not ln.strip() or ln.startswith("#"):
            continue
        f = ln.split()
        need(len(f) >= 6 and sections, ROWS, f"row does not parse, or is in no section: {ln[:60]!r}")
        sections[-1][1].append(f[0])
        opts[f[0]] = f[6:]
    need([s for s, _ in sections] == ROW_SECTIONS, ROWS,
         f"the sections are {[s for s, _ in sections]}, the diagram draws {ROW_SECTIONS}")
    need([x for _, names in sections for x in names] == [r["name"] for r in T["rows"]], tf,
         "its rows are not the row list's, in order")
    band_of = {x: i for i, (_, names) in enumerate(sections) for x in names}
    for r in T["rows"]:
        m = ROWNAME.fullmatch(r["name"])
        need(m, tf, f"row name {r['name']!r} is not of the shape drawn")
        ov, ro = r["overrides"], opts[r["name"]]
        r["conf"], r["norm"], r["band"] = m.group(2), m.group(4), band_of[r["name"]]
        r["constraint"] = [o for o in ro if o.startswith("constraint=")]
        need([o for o in ro if not o.startswith("constraint=")] == ov and set(ov) <= OVERRIDES, tf,
             f"{r['name']}: its constants are not the row list's, or one is not among {sorted(OVERRIDES)}")
        need(("Agencies={}" in ov) == ("Courts={ct1}" in ov) == (r["conf"] == "c"), tf,
             f"{r['name']}: the configuration its name gives is not its constants'")
        need(("Norms={}" in ov) == (r["norm"] == "off"), tf, f"{r['name']}: its name and its Norms differ")
        need((r["mut"] == "M_UPHOLD") == bool(m.group(3)) and r["mut"] in ("none", "M_UPHOLD"), tf,
             f"{r['name']}: its name and its Mut differ")
        live = r["spec"] == "NormFairSpec"
        need(r["spec"] in ("NormSpec", "NormFairSpec") and live == (m.group(1) == "l") == (r["band"] == 7), tf,
             f"{r['name']}: the spec is not the one its band runs")
        need(r["constraint"] == (["constraint=LawRowsBound"] if r["conf"] == "a" and not live else []), ROWS,
             f"{r['name']}: constraint=LawRowsBound is not on exactly the a rows of NormSpec")
        need(('RemoverOptions={"PresidentForCause"}' in ov) == (live and r["conf"] == "a"), tf,
             f"{r['name']}: RemoverOptions is overridden on a row other than the agency's liveness rows")
        want = [("a", "on"), ("c", "on"), ("a", "off"), ("c", "off")]
        if r["band"] < 4:
            need((r["conf"], r["norm"]) == want[r["band"]] and not m.group(1) and r["mut"] == "none", tf,
                 f"{r['name']} is not of the section it is in")
        need((m.group(1) or "") == {5: "w", 6: "d", 7: "l"}.get(r["band"], ""), tf,
             f"{r['name']}: its prefix is not its section's")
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
    need(set(t["modules"]) == {"Government.tla", f"{MOD}.tla"}, tf, "its Modules: line names other modules")
    need(set(p["modules"]) == {"Government.tla", f"{MOD}.tla", "Government_proof.tla", f"{MOD}_proof.tla"}, pf,
         "its Modules: line names other modules")
    need(C.sha256(t["rows_file"]) == t["rows_sha"] and t["rows_file"] == ROWS, tf, "the row list has moved")
    need(p["tlc_file"] == tf and C.sha256(tf) == p["tlc_sha"], pf, f"does not name {tf} at its current digest")
    need(p["module"] == MOD, pf, "is not GovernmentNorms_proof's")
    summ = C.readme_summary()[MOD]
    read = dict(rows=t["total"], mutations=len(C.mutations(t)), witnesses=len(C.witnesses(t)),
                obligations=p["obligations"])
    for k, v in read.items():
        need(summ[k] == v, "README.md", f"summary table: GovernmentNorms {k} is {summ[k]}, the results files give {v}")
    return tf, pf, t, p, summ


# ---------------------------------------------------------------------------------------------- the diagram
def build():
    tf, pf, T, P, summ = read_all()
    sections = read_rows(T, tf)
    defs, acts, decl = read_module()
    blocks = readme_blocks()
    opening, mech_para, norm_tab, added_tab = blocks[0][1], blocks[1][1], blocks[2][2], blocks[3][2]
    rows_para, bullets, proof_para, abs_para = blocks[4][1], blocks[6][1], blocks[7][1], blocks[8][1]
    need(len(norm_tab) == 1 and norm_tab[0][0] == f"`{NORM}`", "README.md",
         f"§ GovernmentNorms.tla: the norm table is not one row, for {NORM}")
    need(NO_CLAIM in abs_para, "README.md", f"§ GovernmentNorms.tla, Abstracted: no sentence {NO_CLAIM!r}")
    H = header_paras(SPEC, HEADER_SHAPE)
    PH = header_paras(PROOF, PROOF_HEADER_SHAPE)
    h_intro, h_law, h_norm, h_state, h_actions, h_props = H[0][0], H[1][0], H[2][0], H[4], H[5], H[6]
    h_notmut, h_wit, h_live, h_abs = H[7][0], H[8][0], H[9][0], H[10][0]
    need(H[3][2] and H[3][2][0][0] == NORM and len(H[3][2]) == 1, SPEC, f"header: no entry for {NORM} alone")
    h_norm_entry = H[3][2][0][1]
    cut = h_law.find("Nothing in the Constitution")
    need(cut > 0, SPEC, "header: no sentence 'Nothing in the Constitution ...'")
    h_law_a, h_law_b = h_law[:cut].strip(), h_law[cut:].strip()
    hentry = {}
    for sec, (_, _, entries, _) in (("STATE", h_state), ("ACTIONS", h_actions), ("PROPERTIES", h_props)):
        for name, txt in entries:
            hentry[re.sub(r"\(.*\)$", "", name)] = (sec, txt)
    need(list(hentry) == ["struck", "defied", "Defy", "NormTypeOK", "RulingsBind", "RulingsAreRecorded"], SPEC,
         f"header: the entries of STATE, ACTIONS and PROPERTIES are {list(hentry)}")

    # the property rows: (property, configuration, norm setting) -> row
    cells, props = {}, [r["prop"] for r in T["rows"] if r["band"] == 0]
    kind = {r["prop"]: r["kind"] for r in T["rows"] if r["band"] == 0}
    for b in range(4):
        rs = [r for r in T["rows"] if r["band"] == b]
        need([r["prop"] for r in rs] == props and all(kind[r["prop"]] == r["kind"] for r in rs), tf,
             f"section {ROW_SECTIONS[b]!r} does not run the properties of the first section, in order")
        for r in rs:
            cells[(r["prop"], r["conf"], r["norm"])] = r
    need(len(set(props)) == len(props), tf, "a property twice in one section")
    for cf in "ac":
        need(all(cells[(p_, cf, "on")]["verdict"] == "HOLDS" for p_ in props), tf,
             f"configuration {cf}: a property does not hold with the norm")
        ce = [p_ for p_ in props if cells[(p_, cf, "off")]["verdict"] == "COUNTEREXAMPLE"]
        need(set(ce) == set(FAILS_WITHOUT_NORM)
             and all(cells[(p_, cf, "off")]["verdict"] == "HOLDS" for p_ in props if p_ not in ce), tf,
             f"configuration {cf}: without the norm the COUNTEREXAMPLEs are {ce}, not {FAILS_WITHOUT_NORM}")
    m = re.match(r"\*\*(.+?)\*\* (.+?) Every other property", bullets[0])
    need(m and re.findall(r"`(\w+)`", m.group(2)) == FAILS_WITHOUT_NORM, "README.md",
         f"§ GovernmentNorms.tla, What it shows: the first finding does not name {FAILS_WITHOUT_NORM} as failing")
    uphold = [r for r in T["rows"] if r["band"] == 4]
    wit_rows = C.witnesses(T)
    dead = [r for r in T["rows"] if r["band"] == 6]
    live = [r for r in T["rows"] if r["band"] == 7]
    need(uphold and all(r["verdict"] == "HOLDS" and r["norm"] == "off" and r["kind"] == "INVARIANT"
                        for r in uphold) and C.mutations(T) == ["M_UPHOLD"], tf,
         "the M_UPHOLD rows are not all holding, without the norm, or another mutation is run")
    need(wit_rows == [r for r in T["rows"] if r["band"] == 5] and all(
        r["verdict"] == "COUNTEREXAMPLE" and r["kind"] == "INVARIANT" for r in wit_rows), tf,
        "the witnesses are not the rows of the witness section, or one is not violated")
    need("all violated" in rows_para and f"{len(wit_rows)} witnesses" in md(rows_para).replace("\n", " "),
         "README.md", "§ GovernmentNorms.tla: the sentence on the witnesses does not read as drawn")
    need(all(r["kind"] == "DEADLOCK" and r["verdict"] == "HOLDS" for r in dead) and
         not any(r["kind"] == "DEADLOCK" for r in T["rows"] if r["band"] != 6), tf,
         "the deadlock rows are not as drawn")
    need(all(r["kind"] == "PROPERTY" and LIVENESS.get(r["prop"]) == r["verdict"] for r in live)
         and {(r["prop"], r["conf"], r["norm"]) for r in live} ==
         {(p_, cf, nm) for p_ in LIVENESS for cf in "ac" for nm in ("on", "off")}, tf,
         f"the liveness rows are not {LIVENESS}, each in both configurations and under both settings")
    gov_spec = C.read(GOV)
    for p_ in props + list(LIVENESS):
        need((p_ in defs) != bool(re.search(rf"^{p_}\s*==", gov_spec, re.M)), SPEC,
             f"{p_} is not defined in exactly one of GovernmentNorms.tla and Government.tla")
    gl = gov_spec.splitlines()
    nb = next((i for i, ln in enumerate(gl) if ln.startswith("NoBehaviour ==")), None)
    need(nb and gl[nb - 1].startswith("\\*") and gl[nb].strip() == "NoBehaviour == <>FALSE", GOV,
         "NoBehaviour is not '<>FALSE' under a one-line comment")
    nobehaviour_com = gl[nb - 1][2:].strip()

    # the theorems
    thms = P["theorems"]
    with_norm = [t_ for t_ in thms if NORM_HYP in t_["assume"]]
    without = [t_ for t_ in thms if NORM_HYP not in t_["assume"]]
    need([t_["name"] for t_ in with_norm] == THEOREMS_WITH_NORM == [a for a, _ in PH[2][2]], pf,
         f"the theorems that assume the norm are {[t_['name'] for t_ in with_norm]}; the proof header lists "
         f"{[a for a, _ in PH[2][2]]} under WITH THE NORM, and the diagram draws {THEOREMS_WITH_NORM}")
    need(not PH[2][3] and not PH[3][3] and [a for a, _ in PH[3][2]] == THEOREMS_WITHOUT_NORM_NAMED, PROOF,
         f"header: the entries under WITH THE NORM AND WITHOUT IT are not {THEOREMS_WITHOUT_NORM_NAMED}, or text "
         "follows a list")
    need(all(a in [t_["name"] for t_ in without] for a, _ in PH[3][2]) and PH[3][2], PROOF,
         "header: a theorem listed under WITH THE NORM AND WITHOUT IT assumes the norm, or is not in the results")
    need(all(re.fullmatch(r'Mut (?:#|=) "\w+"', a) for t_ in thms for a in t_["assume"] if a != NORM_HYP), pf,
         "a hypothesis that is neither the norm nor one on Mut")
    pdefs = definitions(PROOF)
    gdefs_local = re.search(r"^LocalSafety ==\n((?:  /\\.*\n)+)", C.read(GOV_PROOF), re.M)
    need(gdefs_local, GOV_PROOF, "no LocalSafety of the shape drawn")
    local = re.findall(r"\b([A-Z]\w+)\b", gdefs_local.group(1))
    swn = conjuncts(pdefs, "SafetyWithoutTheNorm", PROOF)
    need(swn == [x for x in local if x not in NOT_WITHOUT_NORM] and set(NOT_WITHOUT_NORM) <= set(local), PROOF,
         f"SafetyWithoutTheNorm is not Government_proof's LocalSafety without {NOT_WITHOUT_NORM}")
    own = {}
    for t_ in thms:
        m = re.fullmatch(r"NormSpec => (?:\[\])?(\w+)", t_["prove"])
        need(m and m.group(1) not in own, pf, f"{t_['name']}: PROVE is not 'NormSpec => F' for a formula of its own")
        own[m.group(1)] = t_
    need(all(x in own or x == "TypeOK" for x in swn), pf, "a conjunct of SafetyWithoutTheNorm has no theorem")
    GP = C.proof_results(C.RESULTS["Government"][1])
    gov_thm = {t_["prove"]: t_ for t_ in GP["theorems"]}
    need(P["modules"]["Government_proof.tla"] == GP["modules"].get("Government_proof.tla"), pf,
         "Government_proof.tla's digest is not the one Government's proof results file records")
    disagreements = []

    c = Canvas(ID, "`GovernmentNorms.tla`: norms over the authority graph — one norm, compliance with the courts, "
               "in force or switched off",
               "Not constitutional text: \"what the law of `Government.tla` leaves to convention. A norm here is a "
               "guard the law does not impose\" (README § `GovernmentNorms.tla`). The module extends "
               "`Government.tla`, edits nothing in it, and adds the one act the law does not allow: `Defy`. "
               f"**TLC checks {T['total']} rows, every one as expected, and TLAPS proves {len(thms)} theorems in "
               f"{n(P['obligations'])} obligations**: {len(with_norm)} assume the norm, and {len(without)} hold "
               f"whatever `Norms` is. Without the norm {len(FAILS_WITHOUT_NORM)} properties fail and every other "
               "holds. This is an exercise, not law (README, opening): \"" + NO_CLAIM + "\" (README § "
               "`GovernmentNorms.tla`, Abstracted).",
               W, "README.md (opening; § How the specs are written and checked: the words, the summary table, What "
               "is not proved; § GovernmentNorms.tla: every block, both tables); specs/GovernmentNorms.tla (header, "
               "every paragraph; the declarations of struck and defied; every definition drawn, and the comment "
               "above it); specs/GovernmentNorms.cfg; specs/GovernmentNorms_proof.tla (header, every paragraph; "
               f"SafetyWithoutTheNorm); {ROWS} (header, sections, constraint=); {tf}; {pf}; "
               "specs/Government.tla (NoBehaviour and its comment; which properties it defines); "
               f"specs/Government_proof.tla (LocalSafety); {C.RESULTS['Government'][1]} (the theorems of "
               "Government_proof.tla and their hypotheses, compared); specs/ and rows/ digests compared at build "
               "time", state=STATE_NORMS, pin=C.PIN_NORMS)
    X0, X1 = c.x0, c.x1
    WW = X1 - X0
    y = c.y

    def b4(anchor, text):
        return linked(poster_link("B4", anchor), text)

    # ---- status strip
    items = [(f"{MOD}.tla", [("checked", f"{T['total']} rows, all as expected"),
                             ("proved", f"{n(P['obligations'])} obligations, {len(thms)} theorems")]),
             ("The norm", [((f"{NORM}: in force, or not, on every row", "blue", None), "")]),
             ("Without the norm", [((f"{len(FAILS_WITHOUT_NORM)} properties COUNTEREXAMPLE, as expected", "red",
                                     None), "")]),
             ("Mutations", [((f"{len(C.mutations(T))}: Government.tla's M_UPHOLD; this module adds none", "violet",
                              None), "")]),
             ("Witnesses", [("checked", f"{len(wit_rows)} violated, as required")]),
             ("Liveness", [("notproved", "UnconstitutionalEdgesAreStruck, under both settings")]),
             ("Government.tla's two action properties", [("proved", "whatever Norms is")]),
             ("Sampled rows", [(("none", "grey", "4 3"), "")]),
             ("Abstracted (README § Abstracted)", [("abstracted", "every means of enforcing a ruling; the effect "
                                                    "of a defiant act …")])]
    y = status_strip(c, X0, X1, y, items)
    y += c.para(X0, y, WW, "**Checked** means TLC explored every reachable state at the constants in the row list. "
                "**Proved** means TLAPS discharged every obligation for every value of the constants the module's "
                "named assumptions admit. **Sampled** means random simulation found no error, and is never cited "
                "as a check; this module has no sampled row. \"None of these is a claim about law or practice\" "
                "(README § How the specs are written and checked). In particular, that `Defy` is an action of this "
                "model says nothing of what any official has done or would do: \"" + NO_CLAIM + "\" (README § "
                "`GovernmentNorms.tla`).", 14.5, "muted") + 34

    # ---- band 1: the mechanism
    y = band(c, X0, y, "The mechanism: the graph is the law as the courts have declared it; `struck` records what "
             "rulings removed; `Defy` is the act the norm forbids")
    setters = {v: [a["name"] for a in acts if v in a["sets"]] for v in ("struck", "defied", "last", "stray")}
    need(setters == {"struck": ["NormReview"], "defied": ["Defy"], "last": ["Defy"], "stray": ["Defy"]}, SPEC,
         f"the disjuncts that set struck, defied, last and stray are {setters}, not as drawn")
    pic = [
        ("The graph: `edges`, a variable of `Government.tla`", [
            q(h_law_a) + " (module header)",
            "\"The graph is still the law as the courts have declared it.\" (module header)",
            f"README: {q(md(mech_para.split(' This module keeps')[0]))}"], "teal"),
        ("`struck`", [
            q(hentry["struck"][1]) + " (module header, STATE)",
            f"Its declaration's comment: {q(decl['struck'])}.",
            "Set by `NormReview` alone, among the disjuncts of `NormNext` (read): "
            "`struck' = struck \\cup RemovedBy(e)`.",
            f"`RemovedBy`: {q(defs['RemovedBy'][1])} (the comment above it)"], "teal"),
        ("`defied`", [
            q(hentry["defied"][1]) + " (module header, STATE)",
            f"Its declaration's comment: {q(decl['defied'])}.",
            "Set by `Defy` alone (read): `defied' = defied \\cup {e}`. `Defy` also sets `last' = e` and "
            "`stray' = stray \\cup {\"OffGraph\"}`, and leaves the graph, the offices and `struck` unchanged.",
            "`RulingsBind == defied = {}` is the norm's own property."], "red"),
    ]
    need("The graph is still the law as the courts have declared it." in h_law, SPEC, "header: a sentence moved")
    need(" This module keeps" in mech_para, "README.md", "§ GovernmentNorms.tla: the second paragraph moved")
    g_ab, g_bc = 440, 700
    cw = (WW - 80 - g_ab - g_bc) / 3
    hs = max(280, max(c.card(0, 0, cw, t, b, draw=False, size=S) for t, b, _ in pic))
    ftop = y + 24
    ys = ftop + 46
    f_bottom = ys + hs + 40
    c.region(X0, ftop, WW, f_bottom - ftop, "A ruling, and then an act on what it struck (`NormNext`)", "teal")
    xa = X0 + 40
    xb = xa + cw + g_ab
    xc = xb + cw + g_bc
    for x, (t, b, acc) in zip((xa, xb, xc), pic):
        c.card(x, ys, cw, t, b, accent=acc, h=hs, size=S)
    c.arrow([(xa + cw + 6, ys + hs / 2), (xb - 6, ys + hs / 2)], "teal", dash="7 5",
            label="`NormReview(e)`: the ruling takes `RemovedBy(e)` out of the graph, and `struck` records it",
            lw=g_ab - 110, lsize=13.5)
    c.arrow([(xb + cw + 6, ys + hs * 0.26), (xc - 6, ys + hs * 0.26)], "blue", dash="7 5",
            label=f"With `{NORM}` in `Norms`: the guard `{GUARD}` is FALSE, so `Defy(e)` is never enabled "
            "(lemma `NormForbidsDefy`, proved)", lw=g_bc - 150, lsize=13.5)
    c.arrow([(xb + cw + 6, ys + hs * 0.74), (xc - 6, ys + hs * 0.74)], "red",
            label=f"Without it the guard requires nothing: `Defy(e)` records the act and no effect of it "
            "(TLC: `RulingsBind` is COUNTEREXAMPLE)", lw=g_bc - 150, lsize=13.5)
    y = f_bottom + 14
    y += c.legend(X0, y, [("arrow", "teal", "dashed: removal (a court striking a statutory edge)", "7 5"),
                          ("arrow", "blue", "dashed: denial (the norm's guard, in force)", "7 5"),
                          ("arrow", "red", "solid: the act taken, off the graph (without the norm)"),
                          ("box", "teal", "the mechanism: state of the model"),
                          ("box", "red", "the record of defiance: empty while `RulingsBind` holds")]) + 26

    c.text(X0, y + 16, "Every disjunct of `NormNext`, as the module writes it, and what each changes (read from "
           "`GovernmentNorms.tla` at build time)", 16, "ink", bold=True)
    y += 30
    arows = []
    for a in acts:
        said = [q(a["com"]) + " (the comment above it)"] if a["com"] else ["No comment of its own."]
        if a["name"] in hentry:
            said.append(q(hentry[a["name"]][1]) + " (module header, ACTIONS)")
        elif a["name"] == "NormReview":
            said.append(q(h_actions[1]) + " (module header)")
        if a["guard"]:
            gtxt = (f"[[red|guarded]] by `{a['guard'][0]}`: with the norm in `Norms` it is never enabled; without "
                    "it this conjunct requires nothing.")
        else:
            gtxt = "Names no norm's guard: a step with the norm and without it."
        cl = [a["name"], f"`{a['disj']}`", "\n".join(code(a["text"])), " ".join(said),
              ", ".join(f"`{v}'`" for v in a["sets"]) or "none of its own",
              ", ".join(f"`{u}`" for u in a["unchanged"]) or "none named", gtxt]
        arows.append({"cells": cl, "accent": "red"} if a["guard"] else cl)
    acols = [("Action", 200, {"mono": True, "bold": True}), ("Disjunct of `NormNext`, as written", 360),
             ("Its definition, as written", 740), ("What the module says of it", 800),
             ("Primed in its own definition", 230), ("UNCHANGED, as written", 440)]
    acols.append(("The norm", WW - sum(x[1] for x in acols)))
    y += c.table(X0, y, acols, arows, size=13) + 26
    specs = [
        ("`NormNext`", code(defs["NormNext"][0]) + code(defs["NormSpec"][0]) + code(defs["NormInit"][0]), "teal",
         {"bullets": False}),
        ("`Abides`", [q(defs["Abides"][1]) + " (the comment above it)"] + code(defs["Abides"][0]) +
         [f"`AllNorms == {{\"{NORM}\"}}`; `Norms` is a constant, a subset of it (`NormsAreKnown`)."], "blue",
         {"bullets": False}),
        ("`RemovedBy`", [q(defs["RemovedBy"][1]) + " (the comment above it)"] + code(defs["RemovedBy"][0]), "teal",
         {"bullets": False}),
        ("A norm is not a mutation (module header)", [q(h_norm), q(h_notmut)], "blue", {}),
        ("Not a claim about law or practice", [
            "`Defy` is an action of a model. That it is enabled without the norm, and that TLC reaches it, says "
            "what this transition system admits and nothing of what officials do.",
            f"README § `GovernmentNorms.tla`: {q(NO_CLAIM)}",
            "\"None of these is a claim about law or practice.\" (README § How the specs are written and checked)"],
         "grey", {}),
    ]
    need(re.search(r"^ASSUME NormsAreKnown == Norms \\subseteq AllNorms$", C.read(SPEC), re.M), SPEC,
         "no ASSUME NormsAreKnown of the shape drawn")
    y += row_cards(c, X0, y, WW, 24, specs, size=13.5, widths=[560, 620, 620, 800, WW - 2600 - 96]) + 50

    # ---- band 2: the README's two tables, whole, beside the module header
    y = band(c, X0, y, "The README's two tables, every row and column, beside the module header (README § "
             "`GovernmentNorms.tla`)")
    ncols = [("Norm", 250, {"bold": True}), ("Forbids", 520), ("Binds", 820), ("Property", 200)]
    ncols.append((f"Module header: the entry for {NORM}, whole", 1000))
    nrows = [[md(x) for x in norm_tab[0]] + [q(h_norm_entry)]]
    tw = sum(x[1] for x in ncols)
    th = c.table(X0, y, ncols, nrows, size=14, accent="blue")
    cx = X0 + tw + 30
    c.card(cx, y, X1 - cx, "The module header, opening", [q(h_intro)], "blue", h=th, size=14)
    y += th + 26
    arows2 = []
    for r in added_tab:
        name = r[0].strip("`")
        need(name in hentry and name in defs or name in decl, SPEC,
             f"the README's Added table names {name}, which the header or the module does not")
        sec, txt = hentry[name]
        if name in decl:
            dfn = f"`VARIABLES {name}`: {q(decl[name])} (its comment). `NormInit`: `{name} = {{}}`."
            need(f"{name} = {{}}" in defs["NormInit"][0], SPEC, f"NormInit does not set {name} = {{}}")
        elif name in [a["name"] for a in acts]:
            dfn = f"A disjunct of `NormNext`: its definition is drawn whole in the table above (`{name}`)."
        else:
            dfn = "\n".join(code(defs[name][0]))
        arows2.append([md(r[0]), md(r[1]), f"{q(txt)} ({sec})", dfn])
    need([r[0].strip("`") for r in added_tab] == ["struck", "defied", "Defy", "RulingsBind", "RulingsAreRecorded"],
         "README.md", "§ GovernmentNorms.tla: the Added table's rows are not the five drawn")
    adcols = [("Added", 250, {"bold": True}), ("What it is", 760), ("Module header: its entry, whole", 1180)]
    adcols.append(("In the module, as written", WW - sum(x[1] for x in adcols)))
    y += c.table(X0, y, adcols, arows2, size=13.5, accent="teal") + 26
    y += row_cards(c, X0, y, WW, 24, [
        ("README § `GovernmentNorms.tla`, opening", [q(md(opening)), q(md(mech_para))], "blue", {}),
        ("The module header: what `Government.tla` does, and what nothing in the Constitution makes so",
         [q(h_law_a), q(h_law_b)], "blue", {}),
        ("The module header, ACTIONS and PROPERTIES: what the README's table does not list",
         [q(h_actions[1]), f"`NormTypeOK`: {q(hentry['NormTypeOK'][1])}", q(h_props[3])], "teal", {}),
    ], size=13.5) + 50

    # ---- band 3: the matrix
    y = band(c, X0, y, f"Every property the rows run, by configuration and by norm setting, read from `{tf[8:]}` "
             "at build time")
    confs = [("a", "on"), ("a", "off"), ("c", "on"), ("c", "off")]

    def proved(p_):
        if p_ in own:
            t_ = own[p_]
            hyp = [a for a in t_["assume"] if a != NORM_HYP]
            nt = "[[blue|assumes the norm]]" if NORM_HYP in t_["assume"] else "[[blue|with the norm and without it]]"
            return f"`{t_['name']}`: {nt}" + (", under " + ", ".join(f"`{a}`" for a in hyp) if hyp else "")
        if p_ in NOT_WITHOUT_NORM:
            return ("[[blue|with the norm only]]: a conjunct of `LocalSafety` (`NormSafeAlways`), and not of "
                    "`SafetyWithoutTheNorm`")
        return "[[amber|no theorem here]]: checked, not proved"

    def mrow(p_):
        fails = p_ in FAILS_WITHOUT_NORM
        home = f"`{MOD}.tla`" if p_ in defs else "`Government.tla` · " + b4(p_, "on B4")
        cl = [p_, home, "state (INVARIANT)" if kind[p_] == "INVARIANT" else "action (PROPERTY)"]
        for cf, nm in confs:
            r = cells[(p_, cf, nm)]
            cl.append(f"{verdict(r)} · {n(r['states'])}")
        cl.append("[[red|fails without the norm]]" if fails else "holds under both settings")
        cl.append(proved(p_))
        return {"cells": cl, "accent": "red"} if fails else cl

    mine = [p_ for p_ in props if p_ in defs]
    gov_inv = [p_ for p_ in props if p_ not in defs and kind[p_] == "INVARIANT"]
    gov_act = [p_ for p_ in props if p_ not in defs and kind[p_] == "PROPERTY"]
    need(len(gov_act) == 2, tf, f"the rows run {len(gov_act)} action properties of Government.tla, not two")
    mrows = ([{"group": f"This module's own properties ({len(mine)})", "accent": "teal"}] + [mrow(p_) for p_ in mine] +
             [{"group": f"State properties of `Government.tla`, checked again here ({len(gov_inv)})",
               "accent": "teal"}] + [mrow(p_) for p_ in gov_inv] +
             [{"group": f"Action properties of `Government.tla` ({len(gov_act)}): checked under both settings, and "
               "proved here whatever `Norms` is", "accent": "teal"}] + [mrow(p_) for p_ in gov_act])
    need(all(p_ in own and NORM_HYP not in own[p_]["assume"] for p_ in gov_act), pf,
         "an action property of Government.tla has no theorem here that holds whatever Norms is")
    lab = {"a": "a: one agency, LawRowsBound", "c": "c: one inferior court"}
    nlab = {"on": "the norm in force", "off": "without the norm"}
    mcols = [("Property", 410, {"mono": True, "bold": True}), ("Defined in", 270), ("Kind", 190)]
    mcols += [(f"{lab[cf]} · {nlab[nm]}", 300) for cf, nm in confs]
    mcols += [("Across the four (read)", 280)]
    mcols.append(("Proved in `GovernmentNorms_proof.tla` (read from the proof results; the diagram's own "
                  "cross-reference)", WW - sum(x[1] for x in mcols)))
    y += c.table(X0, y, mcols, mrows, size=13, hsize=12.5, anchor="matrix") + 22
    y += c.para(X0, y, WW, f"Each cell: the verdict and the distinct states the results file records, under "
                f"`NormSpec` and `Mut = \"none\"`. {len(props)} properties by four settings are "
                f"{4 * len(props)} of the {T['total']} rows. A counterexample stops the search, so its count is of "
                "the states found by then. With the norm every cell holds; without it exactly "
                f"{len(FAILS_WITHOUT_NORM)} properties are COUNTEREXAMPLE, in both configurations, and every "
                "other cell holds (checked at build time against the README's first finding).", 13.5, "muted") + 26

    def names_in(text):
        return [p_ for p_ in FAILS_WITHOUT_NORM if re.search(rf"\b{p_}\b", text)]

    def record_line(label, text):
        got = names_in(text)
        miss = [p_ for p_ in FAILS_WITHOUT_NORM if p_ not in got]
        return (f"{label} names " + (", ".join(f"`{p_}`" for p_ in got) or "none of them") +
                ("." if not miss else "; [[red|it does not name]] " + ", ".join(f"`{p_}`" for p_ in miss) + "."))

    h_all = " ".join(x[0] for x in H)
    exp_lines = [ln[len("# expected: "):] for ln in C.read(ROWS).splitlines() if ln.startswith("# expected: ")]
    need(len(exp_lines) == 4 and " ".join(exp_lines) == T["expected"], ROWS,
         "the '# expected:' lines are not the four the results file's Expected: line joins")
    y += row_cards(c, X0, y, WW, 24, [
        ("The two configurations and the two settings (row list header, quoted)", [q(exp_lines[0])], "teal",
         {"status": "checked"}),
        ("What must hold and what must fail (row list header, quoted)", [q(exp_lines[1])], "teal",
         {"status": "checked"}),
        ("The module header, PROPERTIES: which of Government's properties notice", [q(h_props[3])], "blue", {}),
        (f"Which records name the {len(FAILS_WITHOUT_NORM)} properties that fail without the norm (the diagram's "
         "own comparison, computed)", [
             f"The results file: COUNTEREXAMPLE on {', '.join(f'`{p_}`' for p_ in FAILS_WITHOUT_NORM)}, in both "
             "configurations (read).",
             record_line("The row list's header", " ".join(exp_lines)),
             record_line("README § `GovernmentNorms.tla`", " ".join([bullets[0], proof_para])),
             record_line("The module header", h_all),
             record_line("The proof module header, NOT PROVED HERE,", PH[5][0]),
             ("Every record names all of them." if all(
                 names_in(t_) == FAILS_WITHOUT_NORM for t_ in (" ".join(exp_lines), " ".join([bullets[0], proof_para]),
                                                               h_all, PH[5][0]))
              else "A record that names fewer is drawn as it stands, and not reconciled.")],
         "pink", {}),
    ], size=13.5) + 50

    # ---- band 4: M_UPHOLD, deadlock, liveness
    y = band(c, X0, y, "The other rows: `M_UPHOLD` (nothing to defy), deadlock, and liveness")

    def consts(r):
        own_ = ", ".join(f"`{o}`" for o in r["overrides"]) or "the rows' default"
        return own_ + ("; " + ", ".join(f"`{o}`" for o in r["constraint"]) + " (row list)" if r["constraint"] else "")

    def setting(r):
        return "in force" if r["norm"] == "on" else "[[red|without it]]"

    def rows_table(x, y_, w, rs, accent, anchor=None, spec=False):
        cols = [("Row", 330, {"mono": True, "bold": True}), ("Property", 290), ("The norm", 120),
                ("Constants on the row (results file); `constraint=` (row list)", 420), ("Verdict", 170)]
        cols.append(("Distinct states", w - sum(x_[1] for x_ in cols)))
        body = [[r["name"], f"`{r['prop']}`", setting(r), consts(r), verdict(r), n(r["states"])] for r in rs]
        return c.table(x, y_, cols, body, size=13, accent=accent, anchor=anchor)

    half = (WW - 40) / 2
    xr = X0 + half + 40
    yl = y
    c.text(X0, yl + 16, f"`M_UPHOLD`, the one mutation the rows run: {q(ROW_SECTIONS[4])} (row list)", 16, "violet",
           bold=True)
    yl += 30
    yl += rows_table(X0, yl, half, uphold, "violet", anchor="mutations") + 14
    yl += c.para(X0, yl, half, f"`M_UPHOLD` is `Government.tla`'s mutation ({b4('M_UPHOLD', 'drawn on B4')}). "
                 f"Module header: {q(h_notmut)} README: {q(md(bullets[2]))} `NeverStruck` holds on these rows: they "
                 "are mutated, so they are not among the witnesses.", 13.5, "muted") + 26
    c.text(X0, yl + 16, f"Deadlock: {q(ROW_SECTIONS[6][len('Deadlock: '):])} (row list)", 16, "teal", bold=True)
    c.status(X0 + half, yl, "checked", anchor="end")
    yl += 30
    yl += rows_table(X0, yl, half, dead, "teal") + 14
    yl += c.para(X0, yl, half, "Each row runs TLC with the deadlock check on, with `NormTypeOK` as its invariant. "
                 f"Results file, Flags: {q(T['flags'])}.", 13.5, "muted")
    yr = y
    c.text(xr, yr + 16, f"Liveness, under `NormFairSpec`: {q(ROW_SECTIONS[7][len('Liveness: '):])} (row list)", 16,
           "amber", bold=True)
    c.status(xr + half, yr, "notproved", anchor="end")
    yr += 30
    yr += rows_table(xr, yr, half, live, "amber") + 14
    yr += c.para(xr, yr, half, f"Module header: {q(h_live)} Row list header: {q(exp_lines[3])} "
                 f"`NoBehaviour == <>FALSE` is `Government.tla`'s: {q(nobehaviour_com)} (the comment above it); "
                 "its rows record no state count. Liveness is [[amber|checked, not proved]]: \"Liveness is checked "
                 "by TLC under both settings and not proved here.\" (proof module header)", 13.5, "muted")
    need("Liveness is checked by TLC under both settings and not proved here." in PH[5][0], PROOF,
         "header, NOT PROVED HERE: the sentence on liveness moved")
    y = max(yl, yr) + 50

    # ---- band 5: witnesses
    y = band(c, X0, y, "Witnesses: each `Never…` property must be violated unmutated, so what it forbids is "
             "reachable in the model", status="checked", extra="existential, never proved")
    wrows, wcases = [], []
    for r in wit_rows:
        need(r["prop"] in defs and "\n" not in defs[r["prop"]][0], SPEC, f"{r['prop']} is not a one-line definition")
        dfn, _, com = defs[r["prop"]][0].partition("\\*")
        if com.strip():
            need(com.strip() in h_norm_entry, SPEC, f"header: the entry for {NORM} does not name {com.strip()}")
            wcases.append(com.strip())
        wrows.append([r["name"], f"`{r['prop']}`", f"`{join([dfn])}`", com.strip() or "—", setting(r), consts(r),
                      verdict(r), n(r["states"]), "checked: violated, as required"])
    wcols = [("Row", 400, {"mono": True, "bold": True}), ("Witness", 320), ("Its definition, as written", 620),
             ("The comment on its line", 220), ("The norm", 130),
             ("Constants on the row (results file); `constraint=` (row list)", 620), ("Verdict", 190),
             ("Distinct states", 150)]
    wcols.append(("Status", WW - sum(x[1] for x in wcols)))
    y += c.table(X0, y, wcols, wrows, size=13, anchor="witnesses", accent="green") + 24
    y += row_cards(c, X0, y, WW, 24, [
        ("The module header, WITNESSES", [q(h_wit)], "green", {}),
        (f"The count (README summary table: {summ['witnesses']})", [
            f"The results file has {len(wit_rows)} unmutated rows on a `Never…` property, each "
            "[[red|COUNTEREXAMPLE]], as a witness must be (read).",
            f"README: {q(md(rows_para))}",
            "\"Witnesses and counterexamples are existential, and stay with TLC\" (README § What is not proved)."],
         "green", {"status": "checked"}),
        ("What a witness here is, and is not", [
            "A violated `NeverDefied…` row shows that the model, with the norm switched off, reaches a state where "
            "that kind of struck provision has been acted on. It is a fact about the model's reachable states.",
            f"It is no claim that any official has done so or would: {q(NO_CLAIM)} (README § "
            "`GovernmentNorms.tla`, Abstracted)",
            "The comment on each `NeverDefied…` line is a case the module header's entry for "
            f"`{NORM}` names: " + ", ".join(dict.fromkeys(wcases)) + "."], "grey", {}),
    ], size=13.5) + 50

    # ---- band 6: the proofs
    y = band(c, X0, y, f"The proofs: every theorem in `{pf[8:]}`, with its hypotheses, grouped as the proof header "
             "groups them", status="proved", extra=f"{n(P['obligations'])} obligations")

    def trow(t_):
        m_ = re.fullmatch(r"NormSpec => (.+)", t_["prove"])
        g = gov_thm.get("Spec => " + m_.group(1))
        hyp = [a for a in t_["assume"] if a != NORM_HYP]
        if g:
            same = hyp == g["assume"]
            gtxt = (b4(g["name"], f"`{g['name']}`") + ": " +
                    (", ".join(f"`{a}`" for a in g["assume"]) or "no hypothesis"))
            chk = "[[blue|yes]]" if same else "[[red|no]]"
            if not same:
                disagreements.append(t_["name"])
        else:
            same, gtxt, chk = True, "none proves `Spec => …` for this formula", "not compared"
        cl = [t_["name"], ", ".join(t_["assume"]) or "none: every mutation, whatever Norms is", t_["prove"],
              "assumed" if NORM_HYP in t_["assume"] else "not assumed", gtxt, chk]
        return cl if same else {"cells": cl, "accent": "red"}

    trows = ([{"group": f"Assume `{NORM_HYP}` ({len(with_norm)}) — proof header: WITH THE NORM", "accent": "blue"}] +
             [trow(t_) for t_ in with_norm] +
             [{"group": f"Hold whatever `Norms` is ({len(without)}) — proof header: WITH THE NORM AND WITHOUT IT; "
               "each under the mutation hypotheses shown, if any", "accent": "blue"}] + [trow(t_) for t_ in without])
    tcols = [("Theorem", 480, {"mono": True, "bold": True}), ("ASSUME (read)", 700, {"mono": True}),
             ("PROVE (read)", 640, {"mono": True}), ("The norm", 150),
             ("`Government_proof.tla`'s theorem on the same formula over `Spec`, and its hypotheses (read from "
              f"`{C.RESULTS['Government'][1][8:]}`)", 860)]
    tcols.append(("Mutation hypotheses the same (the proof header's claim, checked here)",
                  WW - sum(x[1] for x in tcols)))
    y += c.table(X0, y, tcols, trows, size=13, anchor="theorems", accent="blue") + 24

    def entries(i):
        return [f"`{a}`: {q(b)}" for a, b in PH[i][2]]

    y += row_cards(c, X0, y, WW, 24, [
        ("Extended and cited, not proved again (proof module header)", [
            q(PH[0][0]), q(PH[1][0]),
            "`EXTENDS GovernmentNorms, Government_proof` (read). This module's proof results file and "
            f"`{C.RESULTS['Government'][1][8:]}` record the same sha256 of `Government_proof.tla` (checked at "
            f"build time); the theorems of `Government_proof.tla` are drawn on " + b4("theorems", "B4") + "."],
         "blue", {}),
        ("WITH THE NORM (proof module header, each entry whole)", entries(2), "blue", {}),
        ("WITH THE NORM AND WITHOUT IT (proof module header, each entry whole)", entries(3) + [q(PH[4][0])],
         "blue", {}),
        ("Not proved here, and what was proved (read)", [
            q(PH[5][0]), f"README: {q(md(proof_para))}",
            f"**{n(P['obligations'])} obligations, all proved**, {P['date']}. Prover: "
            f"{P['prover'].split(' sha256')[0]}; backends: {P['backends']}.",
            "Modules by sha256: " + ", ".join(f"`{k}`" for k in P["modules"]) + ", each equal to the tree now "
            f"(checked at build time). Names `{P['tlc_file'][8:]}` by its sha256, also equal now.",
            f"Lemmas ({len(P['lemmas'])}, read): " + ", ".join(f"`{x}`" for x in P["lemmas"])],
         "blue", {"status": "proved"}),
    ], size=13) + 50
    need(re.search(r"^EXTENDS GovernmentNorms, Government_proof$", C.read(PROOF), re.M), PROOF,
         "does not read 'EXTENDS GovernmentNorms, Government_proof'")

    # ---- band 7: what it shows; abstracted; constants
    y = band(c, X0, y, "What it shows (README § `GovernmentNorms.tla`), what is abstracted, and the constants")
    y += row_cards(c, X0, y, WW, 24, [(f"README § `GovernmentNorms.tla`, What it shows, {i + 1} of {len(bullets)}",
                                       [q(md(b))], "pink", {}) for i, b in enumerate(bullets)], size=14) + 26
    const_lines = [ln[len("# const: "):] for ln in C.read(ROWS).splitlines() if ln.startswith("# const: ")]
    need("; ".join(const_lines) == T["constants"].split(" (")[0], ROWS,
         "the '# const:' lines are not the results file's Constants: line")
    cfg = C.read(CFG)
    need(re.search(r"^SPECIFICATION NormFairSpec$", cfg, re.M) and "Norms          <- AllNorms" in cfg, CFG,
         "does not run NormFairSpec with Norms <- AllNorms")
    y += row_cards(c, X0, y, WW, 24, [
        ("README § `GovernmentNorms.tla`, Abstracted", [q(md(abs_para[len("Abstracted: "):]))], "grey",
         {"status": "abstracted"}),
        ("The module header, ABSTRACTED", [q(h_abs[len("ABSTRACTED. "):])], "grey", {"status": "abstracted"}),
        (f"The constants (`{ROWS}`, header; results file, Constants)",
         [f"`{x}`" for x in const_lines] +
         [f"Config: `{T['config'][0]}`. `NormUnrecorded`: {q(defs['NormUnrecorded'][1])} (the comment above it)",
          "A row's own `KEY=value` overrides these; `Norms={}` is the setting without the norm."], "teal",
         {"status": "checked"}),
        (f"`{CFG[6:]}`, for ad hoc runs",
         [q(join(x[2:] for x in cfg.splitlines() if x.startswith("\\*"))),
          "It runs `NormFairSpec` with `Norms <- AllNorms`: the norm in force (read)."], "grey", {}),
    ], size=13.5) + 10
    need(len(T["config"]) == 1 and "NormUnrecorded" in defs, tf, "Config: is not the one VIEW drawn")

    if disagreements:
        print(f"  NOTE B8 disagreements drawn red: {disagreements}")
    return c
