"""B7 — NPVIC.tla: the National Popular Vote compact, the electors' vote and the count.

The year as a lane of six stages with the step that leaves each, every action of Next with its guard's stage, the
flags it sets and the checks it names, the operators that hold the checks the mutations remove, the nine properties
as the header states them, the README's two tables whole beside the module header, the mutation x property matrix
and the witnesses read from the named TLC results file, the theorems with their hypotheses read from the proof
results file, and the README's findings.

Build-time reads and checks (each raises corpus.CorpusError, so the generator prints ERROR):
  - corpus.RESULTS["NPVIC"]: both files parse; every row is as expected; no row is temporal or sampled;
  - the README summary table's NPVIC counts equal the counts read from the results files;
  - every digest on the results files' Modules: and Rows: lines equals the file in the tree now, and the proof
    results file names the TLC results file by its current sha256;
  - README § NPVIC.tla has the blocks README_SHAPE records, in order, and its two tables parse;
  - the module's Stages are STAGES, the actions of Next are ACTIONS, the steps that move the stage run the lane in
    order and return, and the operators that name a mutation are CHECKS, each with those mutations;
  - the mutations of the results file, the module header and the README table are the same;
  - the unmutated Never... rows split into violated and holding as WITNESS_SPLIT records, as the README says.
"""
import re

from lib import Canvas, STATUS, text_width, STATE_NPVIC
import corpus as C

ID, SLUG = "B7", "npvic"

W = 3400
S = 14
MOD = "NPVIC"
SPEC = "specs/NPVIC.tla"
PROOF = "specs/NPVIC_proof.tla"
ROWS = "rows/NPVIC-rows.txt"
CFG = "specs/NPVIC.cfg"
EARLIER = "results/NPVIC-results-2026.11.29.txt"   # the earlier TLC file of the same date, compared only

# What the records are expected to say. Each is compared with them at build time, in both directions.
README_HEAD = "### `NPVIC.tla` — the National Popular Vote compact"
README_SHAPE = [  # (kind, text the block starts with): the section's blocks in order
    ("p", "Not constitutional text"), ("table", "| Provision | Where |"),
    ("table", "| Mutation | Removes | Earlier law | Breaks |"), ("p", "The rows use three States"),
    ("p", "The summary table's 14 witnesses"), ("p", "What it shows:"), ("ul", "**The compact's purpose"),
    ("p", "The proof ("), ("p", "Abstracted:"),
]
STAGES = ["spring", "summer", "canvass", "determine", "voted", "announced"]
ACTIONS = ["Enact", "Withdraw", "StateCount", "Determine", "Appoint", "Recount", "Reject", "July20", "ElectionDay",
           "TheDay", "Vote", "Announce", "Qualify"]
CHECKS = {  # the operators whose definition names a mutation, and the mutations each names
    "Threshold": ["M_STATES_NOT_VOTES"], "EffectiveNow": ["M_NO_BLACKOUT"],
    "InForce": ["M_NO_JULY20", "M_ALWAYS_ON"], "Reaches": ["M_MEMBERS_ONLY"], "Takes": ["M_LATE_STATEMENT"],
    "MayAppoint": ["M_WINNER_TAKE_ALL", "M_NO_TIE_RULE"], "MayCast": ["M_FAITHLESS"],
}
WITNESS_SPLIT = (13, 1)   # unmutated Never... rows: violated, and holding (README: thirteen and one control)


# ---------------------------------------------------------------------------------------------- layout helpers
def row_cards(c, x, y, w, gap, specs, size=S):
    k_ = len(specs)
    cw = (w - (k_ - 1) * gap) / k_
    h = max(c.card(0, 0, cw, t, b, draw=False, size=size, status=k.get("status")) for t, b, _, k in specs)
    for i, (t, b, acc, k) in enumerate(specs):
        c.card(x + i * (cw + gap), y, cw, t, b, accent=acc, h=h, size=size, **k)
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
    return f"{x:,}"


def need(cond, rel, what):
    if not cond:
        raise C.CorpusError(f"{rel}: {what}")


def md(s):
    """README prose as the library's rich text: *italics* are set plain (the library has no italic run)."""
    return re.sub(r"(?<!\*)\*([^*`]+)\*(?!\*)", r"\1", s)


def join(parts):
    return re.sub(r"\s+", " ", " ".join(p.strip() for p in parts)).strip()


# ---------------------------------------------------------------------------------------------- the README section
def readme_blocks():
    """README § NPVIC.tla as blocks: ("p", text), ("table", header, rows) or ("ul", [items]), checked against
    README_SHAPE."""
    lines = C.read("README.md").splitlines()
    need(README_HEAD in lines, "README.md", f"no heading {README_HEAD!r}")
    i = lines.index(README_HEAD)
    j = next((k for k in range(i + 1, len(lines)) if lines[k].startswith(("## ", "### "))), None)
    need(j, "README.md", "§ NPVIC.tla has no end")
    blocks, cur = [], []
    for ln in lines[i + 1:j] + [""]:
        if ln.strip():
            cur.append(ln)
            continue
        if not cur:
            continue
        if cur[0].startswith("|"):
            need(cur[1].startswith("|---"), "README.md", f"§ NPVIC.tla: table {cur[0]!r} has no rule line")
            ncols = cur[0].count("|") - 1
            rows = [[x.strip() for x in r.strip().strip("|").split("|")] for r in cur[2:]]
            need(rows and all(len(r) == ncols for r in rows), "README.md",
                 f"§ NPVIC.tla: table {cur[0]!r} is empty or a row does not have {ncols} cells")
            blocks.append(("table", cur[0], rows))
        elif cur[0].startswith("- "):
            items = []
            for r in cur:
                if r.startswith("- "):
                    items.append([r[2:]])
                else:
                    need(r.startswith("  "), "README.md", f"§ NPVIC.tla: bullet line not indented: {r!r}")
                    items[-1].append(r)
            blocks.append(("ul", [join(x) for x in items]))
        else:
            blocks.append(("p", join(cur)))
        cur = []
    need(len(blocks) == len(README_SHAPE), "README.md",
         f"§ NPVIC.tla has {len(blocks)} blocks, the diagram draws {len(README_SHAPE)}")
    for b, (kind, start) in zip(blocks, README_SHAPE):
        first = b[1][0] if kind == "ul" else b[1]
        need(b[0] == kind and first.startswith(start), "README.md",
             f"§ NPVIC.tla: expected a {kind} starting {start!r}, found a {b[0]} starting {first[:40]!r}")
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


def header_entries(hl, start):
    """The entries of PROPERTIES or MUTATIONS: [(name, text)]. An entry opens three spaces in; its continuation
    lines are indented further. The section ends at a blank line or at a line one space in."""
    i = next((k for k, ln in enumerate(hl) if ln.startswith(" " + start)), None)
    need(i is not None, SPEC, f"header has no {start} section")
    entries = []
    for ln in hl[i + 1:]:
        m = re.match(r"^   (\w+)\s+(\S.*)$", ln)
        if m and not ln.startswith("    "):
            entries.append([m.group(1), [m.group(2)]])
        elif re.match(r"^\s{6,}\S", ln) and entries:
            entries[-1][1].append(ln)
        elif not entries and ln.strip():
            continue                      # the section heading's own continuation line
        else:
            break
    need(entries, SPEC, f"header {start} section has no entries")
    return [(name, join(body)) for name, body in entries]


def header_para(hl, start, rel=SPEC, stop=None):
    """The paragraph that opens with `start`, to the next blank line, or to a line that opens with `stop`."""
    i = next((k for k, ln in enumerate(hl) if ln.startswith(" " + start)), None)
    need(i is not None, rel, f"header has no {start!r} paragraph")
    body = []
    for ln in hl[i:]:
        if not ln.strip() or (stop and body and ln.startswith(" " + stop)):
            break
        body.append(ln)
    return join(body)


def header_list(hl, start, mark, rel):
    """The items of the list under the line that opens with `start`: each opens with `mark` (a regex)."""
    i = next((k for k, ln in enumerate(hl) if ln.startswith(" " + start)), None)
    need(i is not None, rel, f"header has no {start!r} list")
    items, lead = [], [hl[i]]
    for ln in hl[i + 1:]:
        if not ln.strip():
            break
        if re.match(mark, ln):
            items.append([re.sub(mark, "", ln)])
        elif items:
            items[-1].append(ln)
        else:
            lead.append(ln)
    need(items, rel, f"the list under {start!r} has no items")
    return join(lead), [join(x) for x in items]


def definitions():
    """Every top-level definition of the module's body: name -> (its text, to the next definition or blank line, and the comment
    that opens its block)."""
    lines = C.read(SPEC).splitlines()
    out = {}
    for i, ln in enumerate(lines):
        m = re.match(r"^([A-Za-z]\w*)(?:\([^)]*\))?\s*==", ln)
        if not m:
            continue
        j = i + 1
        while j < len(lines) and lines[j].strip() and not re.match(r"^[A-Za-z]\w*(?:\([^)]*\))?\s*==", lines[j]):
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
        need(m.group(1) not in out, SPEC, f"{m.group(1)} is defined twice")
        out[m.group(1)] = ("\n".join(lines[i:j]), join(com))
    return out


def read_module(muts):
    spec = C.read(SPEC)
    defs = definitions()
    m = re.search(r"^Stages\s*==\s*\{([^}]*)\}", spec, re.M)
    need(m and re.findall(r'"(\w+)"', m.group(1)) == STAGES, SPEC, f"Stages are not {STAGES}")
    nx = defs.get("Next", ("", ""))[0]
    named = []
    body = re.sub(r"\\in \w+(?:\([^)]*\))?", "", nx.split("==", 1)[1] if "==" in nx else "")   # not the sets
    for a in re.findall(r"\b([A-Z]\w*)\b(?=\(|\s|$)", body):
        if a in defs and a not in named:
            named.append(a)
    need(named == ACTIONS, SPEC, f"Next names {named}, the diagram draws {ACTIONS}")
    found = {k: re.findall(r'"(M_\w+)"', t) for k, (t, _) in defs.items() if k != "Muts"}
    found = {k: list(dict.fromkeys(v)) for k, v in found.items() if v}
    need(found == CHECKS, SPEC, f"the operators that name a mutation are {found}, the diagram draws {CHECKS}")
    need(sorted(x for v in CHECKS.values() for x in v) == sorted(muts), SPEC,
         "the mutations the operators name are not the mutations the results file runs")
    fv = re.search(r"^flagVars == <<([^>]*)>>", spec, re.M)
    need(fv, SPEC, "no flagVars")
    flags = [x.strip() for x in fv.group(1).split(",")]
    acts = {}
    for a in ACTIONS:
        txt, com = defs[a]
        need(com, SPEC, f"{a} has no comment above it")
        g = re.search(r"stage \\in \{([^}]*)\}", txt)
        g1 = re.search(r'stage = "(\w+)"', txt)
        need(g or g1, SPEC, f"{a} has no stage guard of the shape drawn")
        at = re.findall(r'"(\w+)"', g.group(1)) if g else [g1.group(1)]
        to = re.search(r"stage' = \"(\w+)\"", txt)
        acts[a] = dict(com=com, at=at, to=to.group(1) if to else None,
                       flags=[f for f in flags if re.search(rf"\b{f}' =", txt)],
                       checks=[k for k in CHECKS if re.search(rf"\b{k}\b", txt)])
    moves = [(acts[a]["at"], acts[a]["to"], a) for a in ACTIONS if acts[a]["to"]]
    lane = sorted(moves, key=lambda x: STAGES.index(x[0][0]))
    need([(x[0], x[1]) for x in lane] ==
         [([STAGES[i]], STAGES[(i + 1) % len(STAGES)]) for i in range(len(STAGES))], SPEC,
         f"the steps that move the stage are not one per stage, in order: {lane}")
    return defs, acts, [x[2] for x in lane], flags


def read_all():
    tf, pf = C.RESULTS[MOD]
    t, p = C.tlc_results(tf), C.proof_results(pf)
    need(t["as_expected"] == t["total"] and not t["not"] and not t["error"], tf, "not every row is as expected")
    need(all(r["kind"] in ("INVARIANT", "DEADLOCK") and not r["sampled"] and r["spec"] == "Spec"
             for r in t["rows"]), tf, "a temporal or sampled row, or a spec other than Spec: this diagram draws none")
    for res, rel in ((t, tf), (p, pf)):
        for f, digest in res["modules"].items():
            need(C.sha256(f"specs/{f}") == digest, rel, f"{f} has moved since it was checked")
    need(C.sha256(t["rows_file"]) == t["rows_sha"] and t["rows_file"] == ROWS, tf, "the row list has moved")
    need(p["tlc_file"] == tf and C.sha256(tf) == p["tlc_sha"], pf, f"does not name {tf} at its current digest")
    summ = C.readme_summary()[MOD]
    read = dict(rows=t["total"], mutations=len(C.mutations(t)), witnesses=len(C.witnesses(t)),
                obligations=p["obligations"])
    for k, v in read.items():
        need(summ[k] == v, "README.md", f"summary table: NPVIC {k} is {summ[k]}, the results files give {v}")
    return tf, pf, t, p, summ


# ---------------------------------------------------------------------------------------------- the diagram
def build():
    tf, pf, T, P, summ = read_all()
    muts = C.mutations(T)
    defs, acts, lane, flags = read_module(muts)
    blocks = readme_blocks()
    opening, prov, mtab = blocks[0][1], blocks[1][2], blocks[2][2]
    rows_para, wit_para, bullets, proof_para, abs_para = (blocks[3][1], blocks[4][1], blocks[6][1], blocks[7][1],
                                                         blocks[8][1])
    hl = comment_lines(SPEC)
    hprops = header_entries(hl, "PROPERTIES")
    hmuts = dict(header_entries(hl, "MUTATIONS"))
    h_dead = header_para(hl, "DEADLOCK:")
    h_wit = header_para(hl, "REACHABILITY WITNESSES")
    h_abs = header_para(hl, "ABSTRACTED:", stop="Readings fixed")
    h_read_lead, h_readings = header_list(hl, "Readings fixed", r"^\s+\d+\.\s", SPEC)
    pl = comment_lines(PROOF)
    p_assume = header_para(pl, "ASSUMPTIONS:", PROOF)
    p_not = header_para(pl, "NOT PROVED:", PROOF)
    p_ind_lead, p_ind = header_list(pl, "INDUCTIVE STRENGTHENING", r"^\s+-\s", PROOF)
    need(set(muts) == set(hmuts) == {r[0].strip("`") for r in mtab}, SPEC,
         f"the mutations of the results {muts}, the header {list(hmuts)} and the README table differ")
    props = [nm for nm, _ in hprops if nm != "Safety"]
    safety = re.findall(r"\b([A-Z]\w+)\b", defs["Safety"][0].split("==", 1)[1])
    need(safety == props, SPEC, f"Safety conjoins {safety}, the header's PROPERTIES are {props}")

    wit_rows = C.witnesses(T)
    viol = [r for r in wit_rows if r["verdict"] == "COUNTEREXAMPLE"]
    held = [r for r in wit_rows if r["verdict"] == "HOLDS"]
    need((len(viol), len(held)) == WITNESS_SPLIT and len(viol) + len(held) == len(wit_rows), tf,
         f"the unmutated Never... rows are {len(viol)} violated and {len(held)} holding, not {WITNESS_SPLIT}")
    need("thirteen are violated" in wit_para and "one is a control" in wit_para
         and all(f"`{r['name']}`" in wit_para and f"`{r['prop']}`" in wit_para for r in held), "README.md",
         "§ NPVIC.tla: the witness paragraph does not read as drawn")

    c = Canvas(ID, "`NPVIC.tla`: the National Popular Vote compact — when it governs, what each member's official "
               "adds up, whom a member appoints — and the electors' vote and the count that follow",
               "Not constitutional text: a manner of appointing electors that some legislatures have directed, to "
               "apply once the States that enacted it hold a majority of the electoral votes; it has never governed "
               "an election (README § `NPVIC.tla`). The module follows one election, then the next, through six "
               f"stages. **TLC checks {T['total']} rows, every one as expected, and TLAPS proves the "
               f"{len(props)} safety properties in {n(P['obligations'])} obligations**, each under only the "
               "mutations that break it. The compact's purpose, `NationalWinnerElected`, is proved with four of the "
               "nine mutations excluded. This models the text's procedure: it is an exercise, not law, and no "
               "claim that the compact may operate (README, opening; header, reading 3).",
               W, "README.md (opening; § How the specs are written and checked: the words, the summary table, What "
               "is not proved; § NPVIC.tla: every block, both tables); specs/NPVIC.tla (header: PROPERTIES, "
               "MUTATIONS, DEADLOCK, REACHABILITY WITNESSES, ABSTRACTED, Readings fixed; Stages, flagVars, every "
               "action of Next and the comment above it, the operators that name a mutation, Safety, the Never… "
               "witnesses); specs/NPVIC_proof.tla (header: ASSUMPTIONS, INDUCTIVE STRENGTHENING, NOT PROVED); "
               f"{ROWS} (header); {tf}; {pf}; {EARLIER} (compared only); specs/ and rows/ digests compared at "
               "build time", state=STATE_NPVIC, pin=C.PIN_NPVIC)
    X0, X1 = c.x0, c.x1
    WW = X1 - X0
    y = c.y

    # ---- status strip
    items = [(f"{MOD}.tla", [("checked", f"{T['total']} rows, all as expected"),
                             ("proved", f"{n(P['obligations'])} obligations, {len(P['theorems'])} theorems")]),
             ("Mutations", [((f"{len(muts)} mutations", "violet", None), "")]),
             ("Witnesses", [("checked", f"{len(viol)} violated as required, {len(held)} control holds")]),
             ("Temporal rows", [(("none", "grey", "4 3"), "")]),
             ("Sampled rows", [(("none", "grey", "4 3"), "")]),
             ("Abstracted (README § Abstracted)", [("abstracted", "the voters, a State's electors as one block, "
                                                    "consent of Congress …")])]
    y = status_strip(c, X0, X1, y, items)
    y += c.para(X0, y, WW, "**Checked** means TLC explored every reachable state at the constants in the row list. "
                "**Proved** means TLAPS discharged every obligation for every value of the constants the module's "
                "named assumptions admit. **Sampled** means random simulation found no error, and is never cited "
                "as a check; this module has no sampled row and no temporal one. \"None of these is a claim about "
                "law or practice\" (README § How the specs are written and checked).", 14.5, "muted") + 34

    # ---- band 1: the year
    y = band(c, X0, y, "The mechanism: one election, then the next — `stage`, the step that leaves each stage, and "
             "the steps taken within it (`NPVIC.tla` `Next`)")
    gap = 170
    cw = (WW - 80 - (len(STAGES) - 1) * gap) / len(STAGES)
    cards = []
    for st in STAGES:
        inside = [a for a in ACTIONS if st in acts[a]["at"] and not acts[a]["to"]]
        body = [f"`{a}`: \"{acts[a]['com']}\"" for a in inside] or ["No step is taken here but the one that leaves."]
        cards.append((f"`\"{st}\"`", body))
    hs = max(c.card(0, 0, cw, t, b, draw=False, size=S) for t, b in cards)
    ftop = y + 24
    ys = ftop + 44
    f_bottom = ys + hs + 96
    c.region(X0, ftop, WW, f_bottom - ftop, "The year: `stage` (`Stages`), left to right, and back at `Qualify`",
             "teal")
    xs = [X0 + 40 + i * (cw + gap) for i in range(len(STAGES))]
    for x, (t, b) in zip(xs, cards):
        c.card(x, ys, cw, t, b, accent="teal", h=hs, size=S)
    for i, a in enumerate(lane[:-1]):
        c.arrow([(xs[i] + cw + 6, ys + hs / 2), (xs[i + 1] - 6, ys + hs / 2)], "teal", label=f"`{a}`", lpos=0.5)
    c.arrow([(xs[-1] + cw / 2, ys + hs + 6), (xs[-1] + cw / 2, ys + hs + 52), (xs[0] + cw / 2, ys + hs + 52),
             (xs[0] + cw / 2, ys + hs + 6)], "teal",
            label=f"`{lane[-1]}`: \"{acts[lane[-1]]['com']}\"", lpos=0.5)
    y = f_bottom + 40

    c.text(X0, y + 16, "Every action of `Next`: the comment above it, the stage its guard names, the flags it sets "
           "and the checks it names (read from `NPVIC.tla` at build time)", 16, "ink", bold=True)
    y += 30
    arows = []
    for a in lane + [a for a in ACTIONS if a not in lane]:
        d = acts[a]
        arows.append([a, f"\"{d['com']}\"", ", ".join(f"`\"{s}\"`" for s in d["at"]),
                      f"`\"{d['to']}\"`" if d["to"] else "stays",
                      ", ".join(f"`{f}`" for f in d["flags"]) or "none",
                      ", ".join(f"`{k}`" for k in d["checks"]) or "none"])
    acols = [("Action", 260, {"mono": True, "bold": True}), ("The comment above it", 1180),
             ("Guard: `stage` is", 420), ("Then `stage` is", 280), ("Flags it sets", 420)]
    acols.append(("Checks it names", WW - sum(x[1] for x in acols)))
    y += c.table(X0, y, acols, arows, size=13.5) + 30

    c.text(X0, y + 16, "The checks the mutations remove: each operator whose definition names a mutation, and "
           "every definition that names it (read from `NPVIC.tla` at build time)", 16, "ink", bold=True)
    y += 30
    crows = []
    for k, ms in CHECKS.items():
        users = [d for d in list(ACTIONS) + list(CHECKS) if d != k and re.search(rf"\b{k}\b", defs[d][0])]
        crows.append([k, f"\"{defs[k][1]}\"" if defs[k][1] else "no comment of its own",
                      ", ".join(f"[[violet|{m_}]]" for m_ in ms), ", ".join(f"`{u}`" for u in users) or "none"])
    ccols = [("Operator", 260, {"mono": True, "bold": True}), ("The comment that opens its block", 1500),
             ("Mutations its definition names", 760)]
    ccols.append(("Named by", WW - sum(x[1] for x in ccols)))
    y += c.table(X0, y, ccols, crows, size=13.5) + 50

    # ---- band 2: the properties
    cells = {}
    for r in T["rows"]:
        if r["kind"] == "INVARIANT" and not r["prop"].startswith("Never") and not r["overrides"]:
            need((r["mut"], r["prop"]) not in cells, tf, f"two rows for {(r['mut'], r['prop'])}")
            cells[(r["mut"], r["prop"])] = r
    ce_by_prop = {}
    for (m_, p_), r in cells.items():
        if r["verdict"] == "COUNTEREXAMPLE":
            ce_by_prop.setdefault(p_, []).append(m_)
    y = band(c, X0, y, f"The {len(props)} safety properties, as the module header states them (`NPVIC.tla` header, "
             "PROPERTIES)")
    variables = [v for v in C._declared(C.read(SPEC)) if v not in ("Mut", "States", "Seats", "Popular", "Slates",
                                                                    "NoSlate")]
    prows = []
    for nm, txt in hprops:
        if nm == "Safety":
            continue
        dtxt = defs[nm][0].split("==", 1)[1]
        fl = re.fullmatch(r"\s*~(\w+)\s*", dtxt)
        if fl:
            setters = [a for a in ACTIONS if fl.group(1) in acts[a]["flags"]]
            kind = f"Flag `{fl.group(1)}`: the property is its negation. Set by " + ", ".join(f"`{a}`" for a in setters)
        else:
            reads = [v for v in variables if re.search(rf"\b{v}\b", dtxt)]
            also = [d for d in ("Appointed",) if re.search(rf"\b{d}\b", dtxt)]
            kind = "State predicate. Its definition reads " + ", ".join(f"`{v}`" for v in also + reads)
        prows.append([nm, "\"" + txt + "\"", kind,
                      ", ".join(f"[[violet|{m_}]]" for m_ in ce_by_prop.get(nm, [])) or "none"])
    pcols = [("Property", 420, {"mono": True, "bold": True}), ("Module header, PROPERTIES (the whole entry)", 1520),
             ("What it is (read from its definition)", 700)]
    pcols.append(("COUNTEREXAMPLE under (results)", WW - sum(x[1] for x in pcols)))
    y += c.table(X0, y, pcols, prows, size=13.5) + 24
    saf = [r for r in T["rows"] if r["mut"] == "none" and r["prop"] in ("Safety", "TypeOK") and not r["overrides"]]
    y += c.para(X0, y, WW, "`Safety` is the conjunction of the nine. Unmutated, at the rows' constants: " +
                "; ".join(f"`{r['name']}` ({'deadlock check on, ' if r['kind'] == 'DEADLOCK' else ''}`{r['prop']}`) "
                          f"[[teal|{r['verdict']}]] over {n(r['states'])} distinct states" for r in saf) +
                ". \"" + h_dead + "\" (header).", 13.5, "muted") + 40

    # ---- band 3: the provisions table, whole; abstracted; the readings
    y = band(c, X0, y, "The README's provisions table, every row and column (README § `NPVIC.tla`)")
    tw = 1900
    th = c.table(X0, y, [("Provision", 1180), ("Where", tw - 1180)], [[md(x) for x in r] for r in prov], size=14)
    cx = X0 + tw + 30
    c.card(cx, y, X1 - cx, "Not constitutional text (README § `NPVIC.tla`, opening)",
           ["\"" + md(opening) + "\""], "blue", h=th, size=14)
    y += th + 30
    y += row_cards(c, X0, y, WW, 30, [
        ("README § `NPVIC.tla`, Abstracted", ["\"" + md(abs_para[len("Abstracted: "):]) + "\""], "grey",
         {"status": "abstracted"}),
        ("The module header, ABSTRACTED", ["\"" + h_abs[len("ABSTRACTED: "):] + "\""], "grey",
         {"status": "abstracted"}),
        ("The module header, quoted: \"" + h_read_lead + "\"", [f"{i + 1}. {x}" for i, x in enumerate(h_readings)],
         "grey", {}),
    ], size=13.5) + 50

    # ---- band 4: mutations, whole
    y = band(c, X0, y, "The README's mutation table, every row and column, beside the module header and the "
             f"verdicts read from `{tf[8:]}`")

    def names(s_):
        return re.findall(r"`(\w+)`", s_)

    def hdr_breaks(mut):
        m = re.search(r"Breaks (\w+(?: and \w+)*)", hmuts[mut])
        need(m, SPEC, f"header MUTATIONS: no 'Breaks ...' for {mut}")
        return m.group(1).split(" and ")

    disagreements = []
    rows = []
    for r in mtab:
        mut = r[0].strip("`")
        rb, hb = names(r[3]), hdr_breaks(mut)
        tb = [p_ for p_ in props if cells[(mut, p_)]["verdict"] == "COUNTEREXAMPLE"]
        agree = set(rb) == set(hb) == set(tb)
        cl = [mut, md(r[1]), md(r[2]), r[3], "\"" + hmuts[mut] + "\"",
              ", ".join(f"[[red|{x}]]" for x in tb) or "none",
              "[[teal|all three agree]]" if agree else "[[red|disagree]]"]
        if not agree:
            disagreements.append(mut)
        rows.append(cl if agree else {"cells": cl, "accent": "red"})
    cols = [("Mutation", 300, {"mono": True, "bold": True}), ("Removes", 430), ("Earlier law", 400),
            ("Breaks", 420), ("Module header, MUTATIONS (the whole entry)", 1000),
            ("COUNTEREXAMPLE on (results)", 420)]
    cols.append(("README, header and results (the diagram's check)", WW - sum(x[1] for x in cols)))
    y += c.table(X0, y, cols, rows, size=13.5, anchor="mutations") + 50

    # ---- band 5: the matrix
    y = band(c, X0, y, f"Every mutation by every property, read from `{tf[8:]}` at build time")
    mprops = ["TypeOK"] + props
    expect_ce = {r[0].strip("`"): set(names(r[3])) for r in mtab}
    mrows = []
    for m_ in ["none"] + muts:
        cl, bad = [m_], False
        for p_ in mprops:
            need((m_, p_) in cells, tf, f"no row for {m_} on {p_}")
            r = cells[(m_, p_)]
            want = "COUNTEREXAMPLE" if p_ in expect_ce.get(m_, set()) else "HOLDS"
            txt = f"[[{'teal' if r['verdict'] == 'HOLDS' else 'red'}|{r['verdict']}]] · {n(r['states'])}"
            if r["verdict"] != want:
                bad = True
                txt += " · [[red|README disagrees]]"
            cl.append(txt)
        if bad:
            disagreements.append(f"matrix {m_}")
        mrows.append({"cells": cl, "accent": "red"} if bad else cl)
    first = 300
    pw = (WW - first) / len(mprops)
    mcols = [("Mut", first, {"mono": True, "bold": True})] + [(p_, pw) for p_ in mprops]
    y += c.table(X0, y, mcols, mrows, size=12.5, hsize=11.5, anchor="matrix") + 24
    y += c.para(X0, y, WW, "Each cell: the verdict and the distinct states the results file records, at the rows' "
                "default constants. A counterexample stops the search, so its count is of the states found by "
                "then. A cell would be marked red where its verdict differs from the README's Breaks cell; " +
                ("none is." if not disagreements else "see the red rows."), 13.5, "muted") + 40

    # ---- band 6: witnesses
    y = band(c, X0, y, "Witnesses: each `Never…` property must be violated unmutated, so what it forbids is "
             "reachable", status="checked", extra="existential, never proved")
    said_in = [md(b) for b in bullets] + [md(wit_para)]
    wrows = []
    for r in wit_rows:
        said = [s for s in said_in if f"`{r['prop']}`" in s]
        ctl = r["verdict"] == "HOLDS"
        cl = [r["prop"] if r is next(x for x in wit_rows if x["prop"] == r["prop"]) else f"{r['prop']} (again)",
              f"`{r['name']}`", ", ".join(f"`{o}`" for o in r["overrides"]) or "the rows' default",
              f"[[{'teal' if ctl else 'red'}|{r['verdict']}]]", n(r["states"]),
              " ".join("\"" + s + "\"" for s in said) if said else "not named in the section",
              "a control: it holds, as expected" if ctl else "checked: violated, as required"]
        wrows.append({"cells": cl, "accent": "grey"} if ctl else cl)
    wcols = [("Witness", 330, {"mono": True, "bold": True}), ("Row", 240), ("Constants on the row", 520),
             ("Verdict", 200), ("Distinct states", 150), ("README § NPVIC.tla, where it names the witness", 1400)]
    wcols.append(("Status", WW - sum(x[1] for x in wcols)))
    y += c.table(X0, y, wcols, wrows, size=13, anchor="witnesses") + 24
    y += row_cards(c, X0, y, WW, 30, [
        ("The module header, REACHABILITY WITNESSES", ["\"" + h_wit + "\""], "green", {}),
        (f"The count (README summary table: {summ['witnesses']})", [
            f"The results file has {len(wit_rows)} unmutated rows on a `Never…` property: {len(viol)} "
            f"[[red|COUNTEREXAMPLE]] and {len(held)} [[teal|HOLDS]] (read).",
            "README: \"" + md(wit_para) + "\"",
            "\"Witnesses and counterexamples are existential, and stay with TLC\" (README § What is not proved)."],
         "green", {"status": "checked"}),
    ], size=13.5) + 50

    # ---- band 7: the proofs
    y = band(c, X0, y, f"The proofs: every theorem in `{pf[8:]}`, with its hypotheses", status="proved",
             extra=f"{n(P['obligations'])} obligations")
    trows = []
    for th_ in P["theorems"]:
        m = re.fullmatch(r"Spec => \[\](\w+)", th_["prove"])
        prop = m.group(1) if m else None
        hyp = set(re.findall(r'Mut # "(\w+)"', ", ".join(th_["assume"])))
        if prop == "Safety":
            ce = {m_ for ms in ce_by_prop.values() for m_ in ms}
            agree = th_["assume"] == ['Mut = "none"'] and ce == set(muts)
            ce_txt, chk = f"each of the {len(ce)} mutations breaks a conjunct", agree
        elif prop in mprops:
            ce = set(ce_by_prop.get(prop, []))
            agree = hyp == ce
            ce_txt, chk = ", ".join(m_ for m_ in muts if m_ in ce) or "none", agree
        else:
            ce_txt, chk = "no row: an invariant of the proof module, not a property of the module", None
        if chk is False:
            disagreements.append(th_["name"])
        cl = [th_["name"], ", ".join(th_["assume"]) or "none: every mutation", th_["prove"], ce_txt,
              "not compared" if chk is None else ("[[blue|yes]]" if chk else "[[red|no]]")]
        trows.append({"cells": cl, "accent": "red"} if chk is False else cl)
    tcols = [("Theorem", 500, {"mono": True, "bold": True}), ("ASSUME (read)", 900, {"mono": True}),
             ("PROVE (read)", 620, {"mono": True}),
             ("Mutations with a COUNTEREXAMPLE on it (read)", 800, {"mono": True})]
    tcols.append(("Hypotheses are exactly those (the proof header's claim, checked here)",
                  WW - sum(x[1] for x in tcols)))
    y += c.table(X0, y, tcols, trows, size=13, anchor="theorems") + 24
    y += row_cards(c, X0, y, WW, 24, [
        ("Inductive strengthening (proof module header): \"" + p_ind_lead + "\"",
         ["\"" + x + "\"" for x in p_ind], "blue", {}),
        ("Assumptions, and what is not proved (proof module header)", [
            "\"" + p_assume + "\"", "\"" + p_not + "\"", "README: \"" + md(proof_para) + "\""], "blue", {}),
        ("The prover and what was proved (read)", [
            f"**{n(P['obligations'])} obligations, all proved**, {P['date']}.",
            f"Prover: {P['prover'].split(' sha256')[0]}; backends: {P['backends']}.",
            "Modules by sha256: " + ", ".join(f"`{k}`" for k in P["modules"]) + ", each equal to the tree now "
            "(checked at build time).", f"Names `{P['tlc_file'][8:]}` by its sha256, also equal now.",
            f"Lemmas ({len(P['lemmas'])}, read): " + ", ".join(f"`{x}`" for x in P["lemmas"])],
         "blue", {"status": "proved"}),
    ], size=13) + 50

    # ---- band 8: what it shows; the constants; the two results files
    y = band(c, X0, y, "What it shows (README § `NPVIC.tla`), the constants, and the two TLC results files dated "
             f"{T['date']}")
    y += row_cards(c, X0, y, WW, 24, [(f"README § `NPVIC.tla`, What it shows, {i + 1} of {len(bullets)}",
                                       ["\"" + md(b) + "\""], "pink", {}) for i, b in enumerate(bullets)],
                   size=13.5) + 30
    rows_txt = C.read(ROWS).splitlines()
    i0 = next((i for i, ln in enumerate(rows_txt) if ln.startswith("# Constants:")), None)
    need(i0 is not None, ROWS, "no '# Constants:' comment")
    note = []
    for ln in rows_txt[i0:]:
        if ln.startswith("# const:") or not ln.startswith("# "):
            break
        note.append(ln[2:])
    const_note = join(note)
    over = [r for r in T["rows"] if r["overrides"]]
    e = C.tlc_results(EARLIER)
    same = [(r["name"], r["verdict"]) for r in e["rows"]] == [(r["name"], r["verdict"]) for r in T["rows"]]
    same_states = [r["states"] for r in e["rows"]] == [r["states"] for r in T["rows"]]
    e_cur = e["modules"].get("NPVIC.tla") == C.sha256(SPEC)
    y += row_cards(c, X0, y, WW, 30, [
        (f"The constants (`{ROWS}`, header)", ["\"" + const_note[len("Constants: "):] + "\"",
         "README: \"" + md(rows_para) + "\"",
         f"Results file Constants: `{T['constants'].split(' (')[0]}`.",
         f"{len(over)} rows override `Popular`, so that one State holds no popular election: " +
         ", ".join(f"`{r['name']}`" for r in over) + "."], "teal", {"status": "checked"}),
        ("The two files compared (read at build time)", [
            f"`{EARLIER[8:]}` and `{tf[8:]}` run the same {len(e['rows'])} rows.",
            ("Every row has the same verdict in both." if same else "[[red|The verdicts differ.]]"),
            ("Every distinct-state count is the same." if same_states else
             "The distinct-state counts are not all the same."),
            ("The earlier file's `NPVIC.tla` digest is not that of the module in the tree now; the named file's "
             "is." if not e_cur else "[[red|The earlier file's digest matches the tree now.]]"),
            f"`corpus.RESULTS` names `{tf[8:]}`, and this diagram draws from it alone."], "grey", {}),
        (f"`{CFG[6:]}`, for ad hoc runs",
         ["\"" + join(x[2:] for x in C.read(CFG).splitlines() if x.startswith("\\*")) + "\""], "grey", {}),
    ], size=13.5) + 10

    if disagreements:
        print(f"  NOTE B7 disagreements drawn red: {disagreements}")
    return c
