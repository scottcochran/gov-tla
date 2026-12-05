"""C3 — NPVICToElections.tla: a spike. Is NPVIC.tla's appointment of electors a step of Elections.tla's?

The instance and its substitution as a picture, one arrow per line (what is read from NPVIC.tla and the spike, what
a reading sets, what is held empty or at Elections' Init value); the sentence of NPVIC.tla's header the spike tests;
where the appointment is not a step (one step there is several here, and the calendar under the three readings),
with the findings document's tables whole beside the verdicts read from the named TLC results file; the properties
as the module writes them; every TLC row; the witness; the PROOF-GAPS.txt line and the README's sentence; the
findings document's summary, options and what it leaves unchecked.

Everything here is checked (TLC, at the row list's constants). Nothing is proved: there is no proof module, and the
module is not a refinement.

Build-time reads and checks (each raises corpus.CorpusError, so the generator prints ERROR):
  - corpus.RESULTS["NPVICToElections"]: the TLC file parses, every row is as expected, none is sampled, and there
    is no proof results file; PROOF-GAPS.txt names this module alone and specs/NPVICToElections_proof.tla is absent;
  - the README's sentence on the spike is README_SPIKE and its count of rows equals the results file's;
  - the results file's Modules: digests are those of NPVIC.tla, Elections.tla and NPVICToElections.tla in the tree
    now, its Rows: digest that of the row list, and its Expected: line the row list's;
  - the row list's sections are ROW_SECTIONS and its rows are the results file's, in order, each with the verdict
    it expects; the rows that hold are HOLD, the counterexamples COUNTER and the witnesses WITNESS;
  - the substitution is SUBSTITUTION, line for line; its left sides are Elections.tla's constants and variables, in
    the order declared, each once; the lines a reading sets are READING, the lines read from NPVIC.tla and the
    spike MAPPED, the constants held empty EMPTY, and every other variable has Elections' Init value under the
    substitution (computed from Elections.tla's Init);
  - the instance's parameters are PARAMS and each property instantiates it as READINGS records for its letter;
    StageA and Calendar send the stages STAGE_A and CALENDAR to "Appointing"; NPVIC.tla's Appoint is guarded by
    APPOINT_STAGE; Elections.tla's AppointmentOpen is APPOINTMENT_OPEN and its Appoint has LATE_LINE; the
    diagram's evaluation of AppointmentOpen under each reading agrees with the Block row's verdict;
  - the module header has the paragraphs HEADER_SHAPE (its PROPERTIES heading whole) and the PROPERTIES entries
    HEADER_PROPS; its mapping paragraph ends with HEADER_DIFFER; the spike's own definitions before the instance
    are SPIKE_DEFS;
  - the findings document has the blocks FINDINGS_SHAPE, in order; its three tables parse; the sentence it quotes
    is in NPVIC.tla's header, word for word; its closing "Corrected 2026.12.05" note is FINDINGS_SHAPE's, whole,
    and the line under its title names one results file of this module (drawn beside the one read).
Drawn red, not failed, because they are disagreements between two records: a row of the findings' tables whose
verdict or count is not the results file's; the lines the findings cite for the header sentence, where the tree
has it elsewhere; a number in the findings' options table that is not the tree's.
"""
import re

from lib import Canvas, STATUS, text_width, STATE_COMPOSITION, linked
import corpus as C

ID, SLUG = "C3", "npvic-to-elections"

W = 3000
S = 14
MOD = "NPVICToElections"
SPEC = "specs/NPVICToElections.tla"
PROOF = "specs/NPVICToElections_proof.tla"
ROWS = "rows/NPVICToElections-rows.txt"
NPVIC = "specs/NPVIC.tla"
ELECTIONS = "specs/Elections.tla"
ELECTIONS_PROOF = "specs/Elections_proof.tla"
DOC = "docs/NPVIC-ELECTIONS-SPIKE-FINDINGS-2026.12.04.md"
NBSP = " "

# What the records are expected to say. Each is compared with them at build time, in both directions.
README_SPIKE = ("`NPVICToElections.tla` is a spike, not a mapping: seven TLC rows on the appointment of electors "
                "alone, and no proof. It shows where `NPVIC.tla`'s `Appoint` is not a step of `Elections.tla`'s "
                "([findings](docs/NPVIC-ELECTIONS-SPIKE-FINDINGS-2026.12.04.md)).")
HOLD = ["s-onestep", "a-block-a", "a-block-f"]
COUNTER = ["a-onestep", "a-block-b", "a-late-f"]       # counterexamples on purpose: where it is not a step
WITNESS = ["a-pledged"]                                # the witness: violated, as required
ROW_SECTIONS = ["one step for one step: only where every State has one seat",
                "a block of appointments, under each reading of the calendar", "witness"]
SUBSTITUTION = [  # the instance's WITH, line for line: (Elections' name, what it is read as)
    ("Mut", "mut"), ("Persons", "People \\cup Slates \\cup {Speaker}"), ("Electors", "Seats"),
    ("Candidates", "Slates"), ("Eligible", "Slates \\cup {Speaker}"), ("Disabled", "{}"), ("Officers", "{}"),
    ("Mortal", "{}"), ("Inhabitants", "States"), ("Binding", "Seats"), ("Contestable", "Seats"),
    ("States", "States"), ("Senators", "{}"), ("Successor", "Speaker"), ("NoOne", "NoSlate"), ("stage", "stg"),
    ("clock", '"Founding"'), ("pledge", "pledgeBar"),
    ("ballot", "[e \\in Seats |-> [p |-> NoSlate, v |-> NoSlate]]"), ("objection", '[e \\in Seats |-> "None"]'),
    ("pElect", "NoSlate"), ("vElect", "NoSlate"), ("pList", "{}"), ("vList", "{}"), ("president", "NoSlate"),
    ("vicePresident", "NoSlate"), ("acting", "NoSlate"), ("dead", "{}"), ("relieved", "{}"),
    ("elected", "[p \\in People \\cup Slates \\cup {Speaker} |-> 0]"), ("servedLong", "{}"),
    ("lateAppointment", "late"), ("lateVote", "FALSE"), ("lameDuck", "FALSE"), ("rejectedAlone", "FALSE"),
    ("minorityElect", "FALSE"), ("wronglyDevolved", "FALSE"), ("offList", "FALSE"), ("houseShort", "FALSE"),
    ("senateShort", "FALSE"), ("thirdTerm", "FALSE"), ("becameWithoutDeath", "FALSE"),
]
PARAMS = ["mut", "stg", "late"]
READING = ["Mut", "stage", "lateAppointment"]          # the lines a reading sets
MAPPED = ["Persons", "Electors", "Candidates", "Eligible", "Inhabitants", "Binding", "Contestable", "States",
          "Successor", "NoOne", "pledge"]              # the lines read from NPVIC.tla's names and the spike's
EMPTY = ["Disabled", "Officers", "Mortal", "Senators"]  # the constants held empty
READINGS = {"A": ('"none"', "StageA", "FALSE"), "B": ('"none"', "Calendar", "FALSE"),
            "F": ('"M_FAILED_CHOICE"', "Calendar", "SomeAppointed")}
PROPS = {"OneStepA": "A", "BlockA": "A", "BlockB": "B", "BlockF": "F", "OnElectionDayF": "F"}
STAGE_A = ["spring", "summer", "canvass", "determine"]
CALENDAR = ["spring", "summer"]
APPOINT_STAGE = "determine"
APPOINTMENT_OPEN = ('AppointmentOpen == IF Mut = "M_FAILED_CHOICE" THEN stage \\in {"Appointing", "Voting"} '
                    'ELSE stage = "Appointing"')
LATE_LINE = "lateAppointment' = (lateAppointment \\/ stage # \"Appointing\")"
HEADER_SHAPE = ["A SPIKE, checked by TLC only", "THE MAPPING, of the appointment only.", "A the stage at which NPVIC appoints",
                "PROPERTIES, action properties over Appoint(s) and one state predicate", "CONSTANT added:"]
HEADER_DIFFER = ("Reading A differs from B and F in the stage Elections is read to be in; F differs from B in "
                 "Elections' mutation and its late flag:")       # the mapping paragraph's last sentence, as reworded 2026.12.05
HEADER_PROPS = ["OneStepA", "BlockA, BlockB, BlockF", "OnElectionDayF"]
SPIKE_DEFS = ["StateOf", "pledgeBar", "StageA", "Calendar", "SomeAppointed"]
FINDINGS_SHAPE = [  # (kind, text the block starts with): the document's blocks in order
    ("h1", "Is `NPVIC.tla`'s `Appoint` the `Appoint` of `Elections.tla`?"), ("quote", "The module stands alone"),
    ("p", "(`specs/NPVIC.tla`, header, lines"), ("p", "**2026.12.04** · findings"), ("hr", ""),
    ("h2", "1. Summary"), ("ul", "**As written, the sentence is false"), ("p", "Only the appointment is mapped."),
    ("hr", ""), ("h2", "2. One step there is several here"), ("code", "\\* NPVIC.tla"),
    ("p", "With electors as the seats"), ("table", "| Row | Constants | Property | Verdict |"),
    ("p", "`BlockA` says:"), ("p", "To make it a refinement"), ("ol", "`Elections.tla` gets an action"),
    ("hr", ""), ("h2", "3. Is a compact appointment made on election day?"),
    ("p", "`Elections.tla`'s `Appoint` requires"), ("p", "`NPVIC.tla` appoints at stage"),
    ("table", "| Reading | `NPVIC`'s `\"determine\"` is `Elections`' | Row | Verdict |"),
    ("p", "Reading A makes"), ("p", "TLC cannot choose"), ("p", "Neither module is wrong"), ("hr", ""),
    ("h2", "4. Options"), ("table", "| Option | Costs | Gets |"), ("p", "Option 3 proves the least"), ("hr", ""),
    ("h2", "5. What was not checked"), ("ul", "Anything after the appointment"), ("hr", ""),
    ("h2", "Appendix. Reproducing"), ("code", "uv run python"), ("p", "The module uses a parameterized instance"),
    ("hr", ""), ("p", "**Corrected 2026.12.05**: the line numbers of the opening quotation. The same day two sentences of the "
           "spike's header were reworded, and its rows run again with the same verdicts and counts; the newest "
           "file in `results/` is the one to read."),
]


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
    return f"{x:,}"


def need(cond, rel, what):
    if not cond:
        raise C.CorpusError(f"{rel}: {what}")


def md(s):
    """A record's prose as the library's rich text: *italics* are set plain (the library has no italic run)."""
    return re.sub(r"(?<!\*)\*([^*`]+)\*(?!\*)", r"\1", s)


def join(parts):
    return re.sub(r"\s+", " ", " ".join(p.strip() for p in parts)).strip()


def code_lines(text):
    """A definition as the module writes it: one code run a line, its spaces kept (no-break), so its indentation is."""
    return ["`" + ln.replace(" ", NBSP) + "`" for ln in text.split("\n")]


def verdict(v):
    return f"[[{'teal' if v == 'HOLDS' else 'red'}|{v}]]"


# ---------------------------------------------------------------------------------------------- the modules
_DEF = re.compile(r"^([A-Za-z]\w*)(\(.*?\))?\s*==")


def definitions(rel):
    """Every top-level definition of a module: name -> (its text, to the next definition or blank line; the
    comment lines directly above it)."""
    lines = C.read(rel).splitlines()
    out = {}
    for i, ln in enumerate(lines):
        m = _DEF.match(ln)
        if not m:
            continue
        j = i + 1
        while j < len(lines) and lines[j].strip() and not _DEF.match(lines[j]) and not lines[j].startswith("----"):
            j += 1
        k = i
        while k > 0 and lines[k - 1].startswith("\\*"):
            k -= 1
        out.setdefault(m.group(1), ("\n".join(lines[i:j]), join(x[2:] for x in lines[k:i])))
    return out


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


def read_header():
    """The spike's header: its paragraphs (checked against HEADER_SHAPE), the three readings, the PROPERTIES
    entries and the WITNESS line."""
    paras, cur = [], []
    for ln in comment_lines(SPEC) + [""]:
        if ln.strip():
            cur.append(ln)
        elif cur:
            paras.append(cur)
            cur = []
    need(len(paras) == len(HEADER_SHAPE) and all(join(p).startswith(s) for p, s in zip(paras, HEADER_SHAPE)), SPEC,
         f"the header's paragraphs do not start as HEADER_SHAPE records: {[join(p)[:30] for p in paras]}")
    need(join(paras[1]).endswith(" " + HEADER_DIFFER), SPEC,
         "the mapping paragraph does not end with HEADER_DIFFER, the sentence on how the readings differ")
    need(join(paras[3][:1]) == HEADER_SHAPE[3], SPEC, "the PROPERTIES heading is not HEADER_SHAPE's, whole")
    readings = []
    for ln in paras[2]:
        m = re.match(r"^   ([A-Z])   (\S.*)$", ln)
        if m:
            readings.append([m.group(1), [m.group(2)]])
        else:
            need(readings and re.match(r"^\s{7}\S", ln), SPEC, f"header readings: unexpected line {ln!r}")
            readings[-1][1].append(ln)
    readings = {k: join(v) for k, v in readings}
    need(list(readings) == list(READINGS), SPEC, f"the header's readings are {list(readings)}")
    props, wit = [], []
    need(paras[3][0].startswith(" PROPERTIES"), SPEC, "no PROPERTIES paragraph")
    for ln in paras[3][1:]:
        m = re.match(r"^   ((?:\w+, )*\w+)\s{2,}(\S.*)$", ln)
        if wit or ln.startswith(" WITNESS"):
            wit.append(ln)
        elif m and not ln.startswith("    "):
            props.append([m.group(1), [m.group(2)]])
        else:
            need(props and re.match(r"^\s{6,}\S", ln), SPEC, f"header PROPERTIES: unexpected line {ln!r}")
            props[-1][1].append(ln)
    props = [(k, join(v)) for k, v in props]
    need([k for k, _ in props] == HEADER_PROPS, SPEC, f"the header's PROPERTIES are {[k for k, _ in props]}")
    need(wit, SPEC, "the header has no WITNESS line")
    return [join(p) for p in paras], readings, props, join(wit)


def read_spec():
    """The instance: its parameters, its substitution line for line, each line's kind, and the reading each
    property instantiates."""
    text = C.read(SPEC)
    defs = definitions(SPEC)
    m = re.search(r"^E\(([^)]*)\) ==\n\s+INSTANCE Elections WITH\n(.*?)\n\n", text, re.M | re.S)
    need(m, SPEC, "no 'E(...) == INSTANCE Elections WITH ...'")
    params = [x.strip() for x in m.group(1).split(",")]
    need(params == PARAMS, SPEC, f"the instance's parameters are {params}, not {PARAMS}")
    subst = []
    for ln in m.group(2).split("\n"):
        s = re.fullmatch(r"\s+(\w+)\s*<-\s*(.+?),?", ln)
        need(s, SPEC, f"substitution line does not parse: {ln!r}")
        subst.append((s.group(1), s.group(2)))
    need(subst == SUBSTITUTION, SPEC, "the substitution is not SUBSTITUTION, line for line: " +
         str([a for a, b in zip(subst, SUBSTITUTION) if a != b][:3] or f"{len(subst)} lines"))
    etext = C.read(ELECTIONS)
    decl = C._declared(etext)
    em = re.search(r"^CONSTANTS\b(.*?)(?=^\S)", etext, re.M | re.S)
    need(em, ELECTIONS, "no CONSTANTS block")
    consts = [k for k in decl if re.search(rf"^\s+{k}\b", em.group(1), re.M)]
    variables = [k for k in decl if k not in consts]
    need([a for a, _ in subst] == consts + variables, SPEC,
         "the substitution's left sides are not Elections.tla's constants and variables, in the order declared")
    edefs = definitions(ELECTIONS)
    fv = re.search(r"^flagVars\s*==\s*<<(.*?)>>", etext, re.M | re.S)
    need(fv, ELECTIONS, "no flagVars")
    flags = [x.strip() for x in fv.group(1).split(",")]
    need(variables[-len(flags):] == flags, ELECTIONS, "flagVars are not the last variables declared")
    # Elections' Init value of each variable, under the substitution of the constants.
    need("NoBallot" in edefs and "Blank" in edefs and "Init" in edefs, ELECTIONS, "no NoBallot, Blank or Init")
    need(join([edefs["Blank"][0]]) == "Blank(S, x) == [e \\in S |-> x]", ELECTIONS, "Blank is not as drawn")
    noballot = edefs["NoBallot"][0].split("==", 1)[1].strip()
    sub = dict(subst)

    def norm(s):
        return re.sub(r"\[\w+ \\in", "[_ \\\\in", join([s]))

    init = {}
    for part in re.split(r"/\\", edefs["Init"][0].split("==", 1)[1]):
        if not part.strip():
            continue
        im = re.fullmatch(r"\s*(\w+) = (.+?)\s*", part, re.S)
        need(im and im.group(1) in variables and im.group(1) not in init, ELECTIONS,
             f"Init conjunct does not parse: {part!r}")
        v = re.sub(r"Blank\((\w+), ([^)]+)\)", lambda b: f"[e \\in {b.group(1)} |-> {b.group(2)}]", im.group(2))
        v = v.replace("NoBallot", noballot)
        init[im.group(1)] = norm(re.sub(r"\b[A-Za-z]\w*\b", lambda w: sub[w.group(0)] if w.group(0) in consts
                                        else w.group(0), v))
    need(set(init) == set(variables), ELECTIONS, "Init does not give every variable a value")
    kinds = {}
    for k, v in subst:
        if v in params:
            kinds[k] = "reading"
        elif k in variables:
            kinds[k] = "init" if norm(v) == init[k] else "mapped"
        else:
            kinds[k] = "empty" if v == "{}" else "mapped"
    for name, want in (("reading", READING), ("mapped", MAPPED), ("empty", EMPTY)):
        got = [k for k, _ in subst if kinds[k] == name]
        need(got == want, SPEC, f"the substitution's {name} lines are {got}, the diagram draws {want}")
    # the spike's own definitions, and the reading each property instantiates
    before = text[:m.start()]
    own = [d.group(1) for d in re.finditer(_DEF.pattern, before, re.M)
           if d.group(1) != "SpeakerWF" and before.count("\n", 0, d.start()) > before.count("\n", 0, before.index("EXTENDS"))]
    need(own == SPIKE_DEFS, SPEC, f"the definitions before the instance are {own}, not {SPIKE_DEFS}")
    for p, letter in PROPS.items():
        need(p in defs, SPEC, f"no definition of {p}")
        got = set(re.findall(r'E\(("\w+"), (\w+), (\w+)\)', defs[p][0]))
        need(got == {READINGS[letter]}, SPEC, f"{p} instantiates {sorted(got)}, not {READINGS[letter]}")
    found = [d for d in defs if re.search(r"\bE\(", defs[d][0]) and d != "E"]
    need(found == list(PROPS), SPEC, f"the definitions that instantiate E are {found}, not {list(PROPS)}")
    for name, want in (("StageA", STAGE_A), ("Calendar", CALENDAR)):
        sm = re.fullmatch(rf'{name} == IF stage \\in \{{([^}}]*)\}} THEN "Appointing" ELSE "Voting"',
                          join([defs[name][0]]))
        need(sm and re.findall(r'"(\w+)"', sm.group(1)) == want, SPEC, f"{name} is not as drawn")
    need(join([edefs["AppointmentOpen"][0]]) == APPOINTMENT_OPEN, ELECTIONS, "AppointmentOpen is not as drawn")
    need(LATE_LINE in edefs["Appoint"][0], ELECTIONS, "Appoint does not set lateAppointment as drawn")
    return dict(defs=defs, edefs=edefs, subst=subst, kinds=kinds, consts=consts, variables=variables, flags=flags)


def read_npvic():
    """NPVIC.tla: its stages, the step that leaves each, the stage Appoint is guarded by."""
    text = C.read(NPVIC)
    defs = definitions(NPVIC)
    m = re.search(r"^Stages\s*==\s*\{([^}]*)\}", text, re.M)
    need(m, NPVIC, "no Stages")
    stages = re.findall(r'"(\w+)"', m.group(1))
    leave = {}
    for k, (t, _) in defs.items():
        to, at = re.search(r"stage' = \"(\w+)\"", t), re.search(r'stage = "(\w+)"', t)
        if to and at:
            need(at.group(1) not in leave, NPVIC, f"two steps leave {at.group(1)}")
            leave[at.group(1)] = (k, to.group(1))
    need(all(s in leave and leave[s][1] == stages[(i + 1) % len(stages)] for i, s in enumerate(stages)), NPVIC,
         "the steps that move the stage are not one per stage, in order")
    need(re.search(rf'stage = "{APPOINT_STAGE}"', defs["Appoint"][0]) and "stage'" not in defs["Appoint"][0], NPVIC,
         f"Appoint is not guarded by stage = \"{APPOINT_STAGE}\"")
    need(set(STAGE_A) <= set(stages) and set(CALENDAR) <= set(stages), NPVIC, "StageA or Calendar names no stage")
    return stages, leave, defs


# ---------------------------------------------------------------------------------------------- the row list
def row_list():
    out = dict(expected=[], consts={}, sections=[], rows=[], note=[])
    sec = None
    for ln in C.read(ROWS).splitlines():
        if ln.startswith("# expected: "):
            out["expected"].append(ln[len("# expected: "):])
        elif ln.startswith("# const: "):
            k, _, v = ln[len("# const: "):].partition(" = ")
            out["consts"][k] = v
        elif ln.startswith("# Constants:"):
            out["note"].append(ln[2:])
        elif ln.startswith("# --- "):
            sec = ln[len("# --- "):]
            out["sections"].append(sec)
        elif ln.strip() and not ln.startswith("#"):
            t = ln.split()
            need(len(t) >= 6 and sec, ROWS, f"row does not parse: {ln!r}")
            out["rows"].append(dict(name=t[0], mut=t[1], spec=t[2], kind=t[3], prop=t[4], expected=t[5],
                                    overrides=t[6:], section=sec))
    need(out["sections"] == ROW_SECTIONS, ROWS, f"the sections are {out['sections']}")
    need(out["note"], ROWS, "no '# Constants:' comment")
    return out


# ---------------------------------------------------------------------------------------------- the findings
def doc_blocks():
    """The findings document as blocks, checked against FINDINGS_SHAPE: (kind, payload), where the payload is the
    text (h1, h2, quote, p), the lines (code), the items (ul, ol) or (header, rows) (table)."""
    blocks, cur, fence = [], [], False
    for ln in C.read(DOC).splitlines() + [""]:
        if ln.startswith("```"):
            if fence:
                blocks.append(("code", cur))
                cur = []
            else:
                need(not cur, DOC, "a code fence opens inside a paragraph")
            fence = not fence
            continue
        if fence or ln.strip():
            cur.append(ln)
            continue
        if not cur:
            continue
        f = cur[0]
        if f.startswith("# "):
            blocks.append(("h1", join(cur)[2:]))
        elif f.startswith("## "):
            blocks.append(("h2", join(cur)[3:]))
        elif f.startswith(">"):
            need(all(x.startswith(">") for x in cur), DOC, "a quotation is not '>' throughout")
            blocks.append(("quote", join(x[1:] for x in cur)))
        elif cur == ["---"]:
            blocks.append(("hr", ""))
        elif f.startswith("|"):
            need(cur[1].startswith("|---"), DOC, f"table {f!r} has no rule line")
            ncols = f.count("|") - 1
            rows = [[x.strip() for x in r.strip()[1:-1].split("|")] for r in cur[2:]]
            need(rows and all(len(r) == ncols for r in rows), DOC, f"table {f!r}: a row does not have {ncols} cells")
            blocks.append(("table", (f, rows)))
        elif f.startswith("- ") or re.match(r"\d+\. ", f):
            mark = r"- " if f.startswith("- ") else r"\d+\. "
            items = []
            for r in cur:
                if re.match(mark, r):
                    items.append([re.sub("^" + mark, "", r)])
                else:
                    need(r.startswith("  "), DOC, f"list line not indented: {r!r}")
                    items[-1].append(r)
            blocks.append(("ul" if f.startswith("- ") else "ol", [join(x) for x in items]))
        else:
            blocks.append(("p", join(cur)))
        cur = []
    need(not fence, DOC, "a code fence is left open")
    need(len(blocks) == len(FINDINGS_SHAPE), DOC, f"{len(blocks)} blocks, the diagram expects {len(FINDINGS_SHAPE)}")
    for b, (kind, start) in zip(blocks, FINDINGS_SHAPE):
        first = b[1][0] if kind in ("ul", "ol", "code") else (b[1][0] if kind == "table" else b[1])
        need(b[0] == kind and first.startswith(start), DOC,
             f"expected a {kind} starting {start!r}, found a {b[0]} starting {first[:40]!r}")
    return [b[1] for b in blocks]


def read_all():
    tf, pf = C.RESULTS[MOD]
    need(pf is None, "corpus.RESULTS", f"{MOD} has a proof results file: this diagram draws none")
    need(not (C.ROOT / PROOF).exists(), PROOF, "there is a proof module: this diagram draws a module without one")
    gaps = C.proof_gaps()
    need(list(gaps) == [MOD], "PROOF-GAPS.txt", f"names {list(gaps)}, not {MOD} alone")
    t = C.tlc_results(tf)
    need(t["as_expected"] == t["total"] and not t["not"] and not t["error"], tf, "not every row is as expected")
    need(all(r["kind"] in ("INVARIANT", "PROPERTY") and not r["sampled"] and r["spec"] == "Spec"
             and r["mut"] == "none" for r in t["rows"]), tf, "a sampled or mutated row, or a spec other than Spec")
    need(set(t["modules"]) == {"NPVIC.tla", "Elections.tla", f"{MOD}.tla"}, tf, "the Modules: line is not the three")
    for f, digest in t["modules"].items():
        need(C.sha256(f"specs/{f}") == digest, tf, f"{f} has moved since it was checked")
    need(t["rows_file"] == ROWS and C.sha256(ROWS) == t["rows_sha"], tf, "the row list has moved")
    mod, count = C.readme_spike()
    need(mod == MOD and count == t["total"], "README.md",
         f"the spike has {count} TLC rows, the results file {t['total']}")
    readme = next((join(p.split("\n")) for p in C.read("README.md").split("\n\n")
                   if p.startswith(f"`{MOD}.tla` is a spike")), None)
    need(readme == README_SPIKE, "README.md", "the sentence on the spike is not README_SPIKE")
    rl = row_list()
    need(join(rl["expected"]) == t["expected"], tf, "the Expected: line is not the row list's")
    need([(r["name"], r["mut"], r["spec"], r["kind"], r["prop"], r["expected"], r["overrides"]) for r in rl["rows"]]
         == [(r["name"], r["mut"], r["spec"], r["kind"], r["prop"], r["verdict"], r["overrides"]) for r in t["rows"]],
         tf, "the rows are not the row list's, in order, each with the verdict it expects")
    wit = [r["name"] for r in C.witnesses(t)]
    need(wit == WITNESS and all(r["verdict"] == "COUNTEREXAMPLE" for r in C.witnesses(t)), tf,
         f"the witness rows are {wit}, not {WITNESS}, or one is not violated")
    hold = [r["name"] for r in t["rows"] if r["verdict"] == "HOLDS"]
    ce = [r["name"] for r in t["rows"] if r["verdict"] == "COUNTEREXAMPLE" and r["name"] not in wit]
    need(hold == HOLD and ce == COUNTER and len(hold) + len(ce) + len(wit) == t["total"], tf,
         f"the rows that hold are {hold} and the counterexamples {ce}, not {HOLD} and {COUNTER}")
    return tf, t, gaps[MOD], readme, rl


# ---------------------------------------------------------------------------------------------- the diagram
def build():
    tf, T, gap_reason, readme, RL = read_all()
    M = read_spec()
    defs, edefs, subst, kinds = M["defs"], M["edefs"], M["subst"], M["kinds"]
    stages, leave, ndefs = read_npvic()
    hparas, hread, hprops, hwit = read_header()
    D = doc_blocks()
    byrow = {r["name"]: r for r in T["rows"]}
    section = {r["name"]: r["section"] for r in RL["rows"]}
    wit_rows = C.witnesses(T)
    reds = []          # disagreements between two records, drawn red and not failed

    def states(r):
        return n(r["states"]) if r["states"] is not None else "count not recorded"

    # the sentence the spike tests: the findings' quotation, and where NPVIC.tla's header has it
    nlines = C.read(NPVIC).splitlines()
    q0 = next((i for i, ln in enumerate(nlines) if "The module stands alone" in ln), None)
    q1 = next((i for i, ln in enumerate(nlines) if "Appoint here is an Appoint there." in ln), None)
    need(q0 is not None and q1 is not None and q0 <= q1, NPVIC, "the header sentence the findings quote is not found")
    sentence = join(ln.strip()[2:-2] for ln in nlines[q0:q1 + 1])
    need(D[1] == sentence, DOC, "the quotation is not NPVIC.tla's header, word for word")
    cite = re.fullmatch(r"\(`specs/NPVIC\.tla`, header, lines (\d+)–(\d+)\.\)", D[2])
    need(cite, DOC, f"the citation under the quotation does not parse: {D[2]!r}")
    cited, actual = (int(cite.group(1)), int(cite.group(2))), (q0 + 1, q1 + 1)
    if cited != actual:
        reds.append("citation lines")

    c = Canvas(ID, "`NPVICToElections.tla`: a spike — is `NPVIC.tla`'s appointment of electors a step of "
               "`Elections.tla`'s? Checked by TLC, not proved, and not a refinement",
               "`NPVIC.tla`'s header says \"a later refinement would show that every Appoint here is an Appoint "
               "there\". This module maps the appointment alone, \"asks whether one step is one step, and records "
               "where it is not\" (header). "
               f"**TLC checks {T['total']} rows, every one as expected: {len(HOLD)} hold, {len(COUNTER)} are "
               f"counterexamples on purpose and {len(WITNESS)} is a witness. Nothing is proved**: there is no "
               "proof module, and `PROOF-GAPS.txt` says why. `NPVIC.tla` appoints a State's electors in one step "
               "where `Elections.tla` appoints one elector per step, and whether the appointment is made on "
               "election day depends on a reading the mapping has to choose (findings §§2–3). Neither module is "
               "edited. An exercise, not law: none of it is a claim about law or practice.",
               W, f"{SPEC} (header; the definitions before the instance; the instance and its substitution; the "
               f"properties and the witness); {ROWS}; {tf}; PROOF-GAPS.txt; README.md (the sentence on the spike "
               f"below the mapping table; § How the specs are written and checked: the words); {DOC} (every block; "
               f"its three tables whole); {NPVIC} (header sentence; Stages; the steps that move the stage; "
               f"Appoint); {ELECTIONS} (CONSTANTS, VARIABLES, flagVars, Init, AppointmentOpen, MayBeElector, "
               f"Appoint; its line count); {ELECTIONS_PROOF} (line count only); "
               f"{C.RESULTS['Elections'][0]} (row count only); specs/ and rows/ digests compared at build time",
               state=STATE_COMPOSITION, pin=C.PIN_COMPOSITION)
    c.group_rules = False   # column rules stop at group rows, whose labels run across
    X0, X1 = c.x0, c.x1
    WW = X1 - X0
    y = c.y

    # ---- status strip
    items = [(f"{MOD}.tla", [("checked", f"{T['total']} rows, all as expected"),
                             (("No proof module · PROOF-GAPS.txt", "red", "2 3"), ""),
                             (("A spike · not a refinement", "grey", "4 3"), "")]),
             ("Hold", [("checked", f"{len(HOLD)} rows")]),
             ("Counterexamples on purpose", [((f"Checked · TLC · {len(COUNTER)} rows", "red", None), "")]),
             ("Witness", [("checked", f"{len(WITNESS)} violated, as required")]),
             ("Proved", [(("nothing", "red", "2 3"), "")]),
             ("Not mapped", [("abstracted", "the electors' vote, the count, the term")])]
    y = status_strip(c, X0, X1, y, items)
    y += c.para(X0, y, WW, "**Checked** means TLC explored every reachable state at the constants in the row list. "
                "**Proved** would mean TLAPS discharged every obligation, and nothing on this diagram is: the "
                "results file's own words are \"" + T["words"] + "\". A row that is a counterexample on purpose is "
                "a checked result too: the row list expects it, and it shows where the appointment is not a step or, "
                "on `a-late-f`, is a late one. "
                "\"None of these is a claim about law or practice\" (README § How the specs are written and "
                "checked).", 14.5, "muted") + 34

    # ---- band 1: the mapping
    y = band(c, X0, y, "The mapping, of the appointment only: `E(mut, stg, late) == INSTANCE Elections WITH …`, one "
             f"arrow per line of the substitution ({len(subst)} lines, read from `{MOD}.tla`)")
    groups = [("`Elections.tla`'s constants", [s for s in subst if s[0] in M["consts"]]),
              ("Its variables: time, the college, the elect, the offices, the persons",
               [s for s in subst if s[0] in M["variables"] and s[0] not in M["flags"]]),
              ("Its flags (`flagVars`)", [s for s in subst if s[0] in M["flags"]])]
    style = {"mapped": ("teal", None, "from `NPVIC.tla`'s names and the spike's"),
             "reading": ("violet", None, "set by the reading: A, B or F"),
             "empty": ("grey", "7 5", "held empty"), "init": ("grey", "7 5", "held at its `Init` value")}
    pgap = 30
    rw, nw = 186, 262
    lws = [max(len(v) for _, v in g) * 0.602 * 13 * 0.92 + 22 for _, g in groups]
    alen = (WW - 2 * pgap - sum(18 + lw_ + rw + 14 + nw for lw_ in lws)) / 3     # every arrow's length
    pws = [18 + lw_ + alen + rw + 14 + nw for lw_ in lws]
    step, bh, top = 34, 27, 62
    ph = top + max(len(g) for _, g in groups) * step + 14
    y += 14
    mark = c.open_anchor("mapping", explicit=True)
    for gi, (label, lines) in enumerate(groups):
        px = X0 + sum(pws[:gi]) + gi * pgap
        pw, lw_ = pws[gi], lws[gi]
        c.region(px, y, pw, ph, label, "teal")
        lx, rx = px + 18, px + 18 + lw_ + alen
        c.text(lx, y + 40, "read as (the spike's side)", 12.5, "faint", bold=True)
        c.text(rx, y + 40, "`Elections.tla`'s name", 12.5, "faint", bold=True)
        c.text(rx + rw + 14, y + 40, "the diagram's sorting", 12.5, "faint", bold=True)
        for i, (name, val) in enumerate(lines):
            acc, dash, note = style[kinds[name]]
            ry = y + top + i * step
            c.rect(lx, ry, lw_, bh, acc, dash=dash, rx=5, sw=1.3)
            c.text(lx + 9, ry + 18.5, f"`{val}`", 13)
            c.arrow([(lx + lw_ + 5, ry + bh / 2), (rx - 5, ry + bh / 2)], acc, dash=dash)
            c.rect(rx, ry, rw, bh, acc, dash=dash, rx=5, sw=1.3)
            c.text(rx + 9, ry + 18.5, f"`{name}`", 13, bold=True)
            c.text(rx + rw + 14, ry + 18.5, note, 12.5, "muted")
    c.close_anchor(mark, X0, y, WW, ph, "teal")
    y += ph + 18
    cnt = {k: sum(1 for v in kinds.values() if v == k) for k in style}
    y += c.legend(X0, y, [
        ("arrow", "teal", f"read from `NPVIC.tla`'s constants and state, and the spike's `Speaker` and `pledgeBar` "
         f"({cnt['mapped']} lines)"),
        ("arrow", "violet", f"a parameter of the instance, set by the reading ({cnt['reading']} lines)"),
        ("arrow", "grey", f"not mapped: a constant held empty ({cnt['empty']} lines), or a variable held at the value "
         f"`Elections.tla`'s `Init` gives it, computed under the substitution at build time ({cnt['init']} lines)",
         "7 5")], title="Arrows") + 24

    drows = [[k, f"\"{defs[k][1]}\"" if defs[k][1] else "no comment of its own", join([defs[k][0].split("==", 1)[1]])]
             for k in SPIKE_DEFS]
    w1, w2 = 480, 1100
    dcols = [("The spike's definition", 180, {"mono": True, "bold": True}), ("The comment above it", 300)]
    dcols.append(("As the module writes it", WW - w1 - w2 - 60 - 480, {"mono": True}))
    dh = c.table(0, 0, dcols, drows, size=13.5, draw=False)
    qbody = ["\"" + D[1] + "\"",
             f"`{NPVIC}` has it at lines {actual[0]}–{actual[1]} of the file in the tree (read at build time)."]
    if cited != actual:
        qbody.append(f"[[red|The findings cite lines {cited[0]}–{cited[1]}]]: \"{D[2]}\" Two records disagree; "
                     "both are drawn.")
    else:
        qbody.append("The findings cite the same lines: \"" + D[2] + "\"")
    specs = [("The sentence the spike tests (`NPVIC.tla`, header, as the findings quote it)", qbody, "brown", {}),
             (f"The module header, quoted (`{MOD}.tla`)", ["\"" + hparas[0] + "\"", "\"" + hparas[1] + "\"",
                                                             "\"" + hparas[4] + "\""], "teal", {})]
    hh = max(dh, max(c.card(0, 0, w_, t, b, draw=False, size=S) for w_, (t, b, _, _) in zip((w1, w2), specs)))
    cx = X0
    for w_, (t, b, acc, k) in zip((w1, w2), specs):
        c.card(cx, y, w_, t, b, accent=acc, h=hh, size=S)
        cx += w_ + 30
    c.table(cx, y, dcols, drows, size=13.5, accent="teal")
    y += hh + 50

    # ---- band 2: where it is not a step
    y = band(c, X0, y, "Where it is not a step: one step there is several here, and the calendar (findings §§2–3)",
             "red")
    LW = 1180
    RX = X0 + LW + 40
    RW = X1 - RX
    y += 14

    # the constants of the a- rows, for the left picture
    sts = [[x.strip() for x in g.split(",")] for g in re.findall(r"\{([^{}]*)\}", RL["consts"].get("States", ""))]
    seats = [x.strip() for x in RL["consts"].get("Seats", "").strip("{}").split(",")]
    big = [s for s in sts if len([e for e in s if e in seats]) > 1]
    need(len(big) == 1 and len([e for e in big[0] if e in seats]) == 2, ROWS,
         "the default constants do not have one State of two seats: the picture draws that")
    e1, e2 = [e for e in big[0] if e in seats]
    others = [e for e in seats if e not in (e1, e2)]

    def pledges(v1, v2):
        return ([f"`{e1}`: `{v1}`", f"`{e2}`: `{v2}`"] + [f"`{e}`: `NoSlate`" for e in others])

    # right: the calendar under the three readings (measured first, so the two regions are one height)
    opens, lates = {}, {}
    for k, (mut, stg, late) in READINGS.items():
        at = "Appointing" if APPOINT_STAGE in (STAGE_A if stg == "StageA" else CALENDAR) else "Voting"
        opens[k] = (at, at == "Appointing" or mut == '"M_FAILED_CHOICE"')
        lates[k] = ("no step is taken" if not opens[k][1] else
                    ("stays `FALSE`" if late == "FALSE" and at == "Appointing" else
                     f"`TRUE` once a State has appointed: it is read as `{late}`"))
        blk = next(r for r in T["rows"] if r["prop"] == f"Block{k}")
        need(opens[k][1] == (blk["verdict"] == "HOLDS"), tf,
             f"reading {k}: AppointmentOpen evaluates to {opens[k][1]}, but {blk['name']} is {blk['verdict']}")
    need(lates["F"].startswith("`TRUE`") and byrow["a-late-f"]["verdict"] == "COUNTEREXAMPLE", tf,
         "reading F: the late flag and a-late-f do not agree")
    rrows = []
    for k, (mut, stg, late) in READINGS.items():
        mine = [r for r in T["rows"] if PROPS.get(r["prop"]) == k]
        cl = [f"**{k}**", "\"" + hread[k] + "\"", f"E({mut}, {stg}, {late})", f"`\"{opens[k][0]}\"`",
              "[[teal|open]]" if opens[k][1] else "[[red|closed]]", lates[k],
              "\n".join(f"`{r['name']}` {verdict(r['verdict'])}" for r in mine)]
        rrows.append({"cells": cl, "accent": "red"} if not opens[k][1] else cl)
    rcols = [("Reading", 76), ("Module header (the whole entry)", 440),
             ("The instance its properties use", 300, {"mono": True}),
             (f"`Elections`' stage at `\"{APPOINT_STAGE}\"`", 130), ("`AppointmentOpen`", 130),
             ("`lateAppointment`, after an `Appoint(s)`", 250)]
    rcols.append(("Its rows (results)", RW - 40 - sum(x[1] for x in rcols)))
    rth = c.table(0, 0, rcols, rrows, size=13, draw=False)
    lane_h = 50 + 44 + 34 + 38 + 18 + 38 + 30
    note_r = ("The table's fourth, fifth and sixth columns are the diagram's evaluation of `StageA`, `Calendar`, "
              "`Elections.tla`'s `AppointmentOpen` and the line `" + LATE_LINE + "` of its `Appoint`, each compared "
              "with the module at build time, and with the verdict of the reading's `Block` row. The last column is "
              "read from the results file.")
    rh_note = c.para(0, 0, RW - 40, note_r, 13, draw=False)
    r_need = lane_h + 30 + rth + 14 + rh_note + 14

    # left: one step and two
    cw_, lg = 280, (LW - 60 - 3 * 280) / 2
    xs = [X0 + 30 + i * (cw_ + lg) for i in range(3)]
    top_cards = [("`NPVIC.tla`, before", [f"`appt[s] = NoAppt`", "`s` is the State `{" + ", ".join(big[0]) + "}`, "
                                         f"of seats `{e1}` and `{e2}`"]),
                 ("`NPVIC.tla`, after", ["`appt[s].slate = c`", "`c` is the slate `MayAppoint(s)` allows"])]
    bot_cards = [("`pledge`, as mapped", pledges("NoSlate", "NoSlate"), "brown", None),
                 ("`pledge`, between", pledges("c", "NoSlate") + [
                     "No state of `NPVIC.tla` is read as this one: `pledgeBar` gives both seats of a State one "
                     "value (the diagram's reading of the definition)."], "red", "6 4"),
                 ("`pledge`, as mapped", pledges("c", "c"), "brown", None)]
    th_ = max(c.card(0, 0, cw_, t, b, draw=False, size=13.5) for t, b in top_cards)
    bh_ = max(c.card(0, 0, cw_, t, b, draw=False, size=13.5) for t, b, _, _ in bot_cards)
    note_l = (f"At the default constants of the row list (`{ROWS}`: \"" + join(RL["note"])[len("Constants: "):] +
              "\"). Top: one step of `NPVIC.tla`. Bottom: the same change as `Elections.tla` makes it, one "
              "`Appoint(e, c)` for each seat. `Elections`' `NoOne` is read as `NoSlate`. "
              f"`a-onestep` is {verdict(byrow['a-onestep']['verdict'])} and `a-block-a` "
              f"{verdict(byrow['a-block-a']['verdict'])}; where every State has one seat, `s-onestep` "
              f"{verdict(byrow['s-onestep']['verdict'])}. \"A refinement mapping allows one step or none\" "
              "(findings §1). The picture is the diagram's own; the verdicts are read.")
    lh_note = c.para(0, 0, LW - 60, note_l, 13, draw=False)
    l_need = 50 + th_ + 84 + bh_ + 22 + lh_note + 14
    RH = max(l_need, r_need)

    c.region(X0, y, LW, RH, "One step of `NPVIC.tla`, two of `Elections.tla` (findings §2)", "red")
    ty = y + 50
    for x, (t, b) in zip((xs[0], xs[2]), top_cards):
        c.card(x, ty, cw_, t, b, accent="teal", h=th_, size=13.5, bullets=False)
    c.arrow([(xs[0] + cw_ + 6, ty + th_ / 2), (xs[2] - 6, ty + th_ / 2)], "teal",
            label="`Appoint(s)`: one step", lpos=0.5)
    by = ty + th_ + 84 + (RH - l_need)
    for x, (t, b, acc, dash) in zip(xs, bot_cards):
        c.card(x, by, cw_, t, b, accent=acc, h=bh_, size=13.5, bullets=False, dash=dash)
    for x in (xs[0], xs[2]):
        c.arrow([(x + cw_ / 2, ty + th_ + 6), (x + cw_ / 2, by - 6)], "grey", dash="7 5", label="`pledgeBar`",
                lpos=0.5)
    c.arrow([(xs[0] + cw_ + 6, by + bh_ / 2), (xs[1] - 6, by + bh_ / 2)], "brown", label=f"`Appoint({e1}, c)`")
    c.arrow([(xs[1] + cw_ + 6, by + bh_ / 2), (xs[2] - 6, by + bh_ / 2)], "brown", label=f"`Appoint({e2}, c)`")
    c.para(X0 + 30, by + bh_ + 22, LW - 60, note_l, 13, "muted")

    c.region(RX, y, RW, RH, "The calendar: where `NPVIC.tla` appoints, and what `Elections.tla` calls that stage "
             "under each reading (findings §3)", "red")
    lab_w, g_ = 200, 118
    bx0 = RX + 20 + lab_w
    bw = (RX + RW - 30 - bx0 - (len(stages) - 1) * g_) / len(stages)
    bxs = [bx0 + i * (bw + g_) for i in range(len(stages))]
    y0 = y + 50
    y1 = y0 + 44 + 34
    y2 = y1 + 38 + 18
    ai = stages.index(APPOINT_STAGE)
    c.para(RX + 20, y0 + 6, lab_w - 16, "`NPVIC.tla`'s `stage`, and the step that leaves each", 13, bold=True)
    for i, st in enumerate(stages):
        c.rect(bxs[i], y0, bw, 44, "teal", rx=6)
        c.text(bxs[i] + bw / 2, y0 + 27, f"`\"{st}\"`", 14, anchor="middle", bold=True)
        if i + 1 < len(stages):
            c.arrow([(bxs[i] + bw + 5, y0 + 22), (bxs[i + 1] - 5, y0 + 22)], "teal", label=f"`{leave[st][0]}`")
    for yy, name, want in ((y1, "StageA", STAGE_A), (y2, "Calendar", CALENDAR)):
        users = [k for k, v in READINGS.items() if v[1] == name]
        c.para(RX + 20, yy + 3, lab_w - 16, f"`{name}` (reading{'s' if len(users) > 1 else ''} "
               f"{', '.join(users)})", 13, bold=True)
        vals = ["Appointing" if st in want else "Voting" for st in stages]
        i = 0
        while i < len(stages):
            j = i
            while j + 1 < len(stages) and vals[j + 1] == vals[i]:
                j += 1
            acc = "green" if vals[i] == "Appointing" else "grey"
            c.rect(bxs[i], yy, bxs[j] + bw - bxs[i], 38, acc, rx=6)
            for k in sorted({i, ai} if i <= ai <= j else {i}):      # the word, and again under Appoint
                c.text(bxs[k] + bw / 2, yy + 24, f"`\"{vals[i]}\"`", 13.5, acc, anchor="middle", bold=True)
            i = j + 1
    c.region(bxs[ai] - 12, y0 - 16, bw + 24, y2 + 38 + 10 - (y0 - 16), "`Appoint(s)`", "brown", dash="5 4", sw=1.8)
    ty2 = y + lane_h + 30
    c.table(RX + 20, ty2, rcols, rrows, size=13, accent="red")
    c.para(RX + 20, ty2 + rth + 14, RW - 40, note_r, 13, "muted")
    y += RH + 30

    # the two actions as the modules write them, and the findings' two tables whole
    def check_cell(name, vword, count):
        r = byrow.get(name)
        if not r:
            reds.append(f"findings row {name}")
            return "[[red|no such row in the results file]]", False
        ok = vword == r["verdict"] and (count is None or count == r["states"])
        if not ok:
            reds.append(f"findings row {name}")
        return (f"{verdict(r['verdict'])} · {states(r)} · " +
                ("[[teal|agrees]]" if ok else "[[red|the findings disagree]]")), ok

    t2rows = []
    for r in D[12][1]:
        nm = re.fullmatch(r"`([\w-]+)`", r[0])
        vm = re.fullmatch(r"(HOLDS|COUNTEREXAMPLE)(?:, ([\d,]+) states)?", r[3])
        need(nm and vm, DOC, f"§2 table row does not parse: {r}")
        cell, ok = check_cell(nm.group(1), vm.group(1), int(vm.group(2).replace(",", "")) if vm.group(2) else None)
        cl = [md(x) for x in r] + [cell]
        t2rows.append(cl if ok else {"cells": cl, "accent": "red"})
    t3rows = []
    for r in D[20][1]:
        nm = re.match(r"`([\w-]+)`: ", r[2])
        vm = re.match(r"(HOLDS|COUNTEREXAMPLE)\b", r[3])
        need(nm and vm, DOC, f"§3 table row does not parse: {r}")
        cell, ok = check_cell(nm.group(1), vm.group(1), None)
        cl = [md(x) for x in r] + [cell]
        t3rows.append(cl if ok else {"cells": cl, "accent": "red"})
    need({re.sub(r"\W", "", r[0]) for r in D[12][1]} | {re.match(r"`([\w-]+)`", r[2]).group(1).replace("-", "")
                                                        for r in D[20][1]}
         == {x.replace("-", "") for x in HOLD + COUNTER}, DOC,
         "the findings' two tables do not name every row but the witness, or name another")

    ya = yb = y
    acts = [(f"`NPVIC.tla` `Appoint(s)`: \"{ndefs['Appoint'][1]}\"", code_lines(ndefs["Appoint"][0]), "teal",
             {"bullets": False}),
            ("`Elections.tla` `Appoint(e, c)`: \"" + edefs["Appoint"][1] + "\"", code_lines(edefs["Appoint"][0]),
             "brown", {"bullets": False})]
    ya += row_cards(c, X0, ya, LW, 24, acts, size=12.5, widths=[530, LW - 24 - 530]) + 24
    c.text(X0, ya + 15, "Findings §2, its table whole, beside the results file", 16, "pink", bold=True)
    ya += 28
    held = [k for k in (r[0].strip("`") for r in D[12][1]) if k not in c.anchors]
    c.anchors.extend(held)             # the table of every row, below, is where a row's name opens
    t2cols = [("Row", 130), ("Constants", 250), ("Property", 360), ("Verdict", 180)]
    t2cols.append(("Results file (read)", LW - sum(x[1] for x in t2cols)))
    ya += c.table(X0, ya, t2cols, t2rows, size=13.5, accent="pink")
    for k in held:
        c.anchors.remove(k)
    ya += 20
    ya += c.card(X0, ya, LW, "Findings §2, around its table: what would have to give",
                 ["\"" + md(D[11]) + "\" (above the table)", "\"" + md(D[13]) + "\"", "\"" + md(D[14]) + "\""] +
                 [f"{i + 1}. \"{md(x)}\"" for i, x in enumerate(D[15])], "pink", size=S, bullets=False)

    yb += c.card(RX, yb, RW, "`Elections.tla`: the two guards of its `Appoint` that the properties read, and the "
                 "property reading F runs", ["\"" + edefs["MayBeElector"][1] + "\"" if edefs["MayBeElector"][1] else
                                             "As the module writes them:"] +
                 code_lines(edefs["MayBeElector"][0]) + code_lines(edefs["AppointmentOpen"][0]) +
                 code_lines(edefs["AppointedOnElectionDay"][0]), "brown", size=13, bullets=False) + 24
    yb += c.card(RX, yb, RW, "Findings §3, before its table", ["\"" + md(D[18]) + "\"", "\"" + md(D[19]) + "\""],
                 "pink", size=S) + 24
    c.text(RX, yb + 15, "Findings §3, its table whole, beside the results file", 16, "pink", bold=True)
    yb += 28
    t3cols = [("Reading", 330), (md(FINDINGS_SHAPE[20][1].split("|")[2].strip()), 330), ("Row", 340),
              ("Verdict", 330)]
    t3cols.append(("Results file (read)", RW - sum(x[1] for x in t3cols)))
    yb += c.table(RX, yb, t3cols, t3rows, size=13.5, accent="pink")
    yb += 20
    yb += c.card(RX, yb, RW, "Findings §3, after its table",
                 ["\"" + md(D[21]) + "\"", "\"" + md(D[22]) + "\"", "\"" + md(D[23]) + "\""], "pink", size=S)
    y = max(ya, yb) + 50

    # ---- band 3: the properties, and every row
    y = band(c, X0, y, f"The properties as the module writes them, and every TLC row of `{tf[8:]}`",
             status="checked", extra=f"{T['total']} rows, all as expected; none proved")
    pc = [("`OneStepA`", (["\"" + defs["OneStepA"][1] + "\""] if defs["OneStepA"][1] else []) +
           code_lines(defs["OneStepA"][0]), "teal", {"bullets": False}),
          ("`Block(s, open, mayBe(_))`", (["\"" + defs["Block"][1] + "\""] if defs["Block"][1] else []) +
           code_lines(defs["Block"][0]), "teal", {"bullets": False}),
          ("`BlockA` and `BlockB`", code_lines(defs["BlockA"][0]) + code_lines(defs["BlockB"][0]), "teal",
           {"bullets": False}),
          ("`BlockF` and `OnElectionDayF`", code_lines(defs["BlockF"][0]) + code_lines(defs["OnElectionDayF"][0]),
           "teal", {"bullets": False})]
    y += row_cards(c, X0, y, WW, 20, pc, size=13, widths=[690, 640, 650, WW - 690 - 640 - 650 - 60]) + 26

    def header_of(prop):
        for k, txt in hprops:
            if prop in k.split(", "):
                return f"**{k}**: \"{txt}\""
        need(prop == "NeverPledged", SPEC, f"the header has no entry for {prop}")
        return "\"" + hwit + "\""

    rows = []
    for r in T["rows"]:
        if r["name"] in WITNESS:
            how, acc = "[[green|the witness: violated, as required]]", "green"
        elif r["verdict"] == "HOLDS":
            how, acc = "[[teal|checked: it holds at these constants]]", None
        elif r["prop"] == "OnElectionDayF":
            how, acc = "[[red|a counterexample on purpose: by the calendar the appointment is a late one]]", "red"
        else:
            how, acc = "[[red|a counterexample on purpose: where the appointment is not a step]]", "red"
        cl = [r["name"], section[r["name"]], ", ".join(f"`{o}`" for o in r["overrides"]) or "the row list's default",
              r["kind"], f"`{r['prop']}`", header_of(r["prop"]), verdict(r["verdict"]), states(r),
              "as expected" if r["ok"] else "[[red|NOT as expected]]", how]
        rows.append({"cells": cl, "accent": acc} if acc else cl)
    cols = [("Row", 130, {"mono": True, "bold": True}), ("Row list's comment above it", 300),
            ("Constants on the row", 330), ("Kind", 110), ("Property", 160),
            ("Module header (the whole entry)", 900), ("Verdict", 160), ("Distinct states", 160), ("Row list", 110)]
    cols.append(("Drawn as", WW - sum(x[1] for x in cols)))
    y += c.table(X0, y, cols, rows, size=13.5, anchor="rows") + 20
    y += c.para(X0, y, WW, f"Default constants (results file, Constants:): `{T['constants'].split(' (')[0]}`. A "
                "counterexample stops the search, so a count on a COUNTEREXAMPLE row is of the states found by "
                "then; on two rows the results file records none. The row list expects, in its own words: \"" +
                T["expected"] + "\"", 13.5, "muted") + 44

    # ---- band 4: the witness; no proof
    y = band(c, X0, y, "The witness, and why nothing is proved", status="checked",
             extra="existential, never proved")
    wrows = []
    for r in wit_rows:
        wrows.append([r["prop"], join([defs[r["prop"]][0].split("==", 1)[1]]), f"`{r['name']}`",
                      verdict(r["verdict"]), states(r), "\"" + hwit + "\"",
                      "\"" + next(x for x in re.split(r"(?<=\.) ", T["expected"]) if r["prop"] in x) + "\"",
                      "[[green|checked: violated, as required]], so the mapped pledges do move. Not proved."])
    wcols = [("Witness", 150, {"mono": True, "bold": True}), ("As the module writes it", 420, {"mono": True}),
             ("Row", 120), ("Verdict", 170), ("Distinct states", 130), ("Module header", 560),
             ("Row list, expected", 640)]
    wcols.append(("Status", WW - sum(x[1] for x in wcols)))
    y += c.table(X0, y, wcols, wrows, size=13.5, anchor="witnesses", accent="green") + 26
    rd = linked(C.file_url(DOC, C.PIN_COMPOSITION), "findings")
    readme_rich = README_SPIKE.replace(f"[findings]({DOC})", rd)
    need(readme_rich != README_SPIKE, "README.md", "the sentence's link to the findings is not as drawn")
    y += row_cards(c, X0, y, WW, 24, [
        ("`PROOF-GAPS.txt`, its one line, whole", [f"\"{MOD}: {gap_reason}\"",
         f"There is no `{PROOF}` in the tree, and `corpus.RESULTS` names no proof results file (both checked at "
         "build time)."], "red", {"status": "notwritten"}),
        ("README, below its mapping table, whole", ["\"" + readme_rich + "\"",
         f"The README's count of rows, {C.readme_spike()[1]}, equals the results file's, {T['total']} (checked at "
         "build time)."], "grey", {}),
        (f"The results file (`{tf[8:]}`)", [
            f"TLC results {T['date']}: {T['total']} rows, {T['as_expected']} as expected, {T['not']} not, "
            f"{T['error']} ERROR.",
            "Modules by sha256: " + ", ".join(f"`{k}`" for k in T["modules"]) + ", each equal to the file in the "
            f"tree now; and `{ROWS}`, also equal (checked at build time).",
            f"Checker: {T['checker'].split(' sha256')[0]}. Flags: {T['flags']}.",
            "\"" + T["words"] + "\""], "teal", {"status": "checked"}),
    ], size=S, widths=[900, 600, WW - 900 - 600 - 48]) + 50

    # ---- band 5: the findings
    y = band(c, X0, y, "The findings document: what it concludes, and what it leaves open "
             "(`" + DOC + "`)", "pink")
    need(D[36] == FINDINGS_SHAPE[36][1], DOC, "the closing note is not FINDINGS_SHAPE's, whole")
    named = re.findall(r"`(results/" + MOD + r"-results-[\d.]+\.txt)`", D[3])
    need(len(named) == 1, DOC, f"the line under the title names {named}, not one results file of {MOD}")
    under = "\"" + md(D[3]) + "\" (the document, under its title). "
    under += ("That is the results file this diagram reads. " if named[0] == tf else
              f"This diagram reads `{tf}`, the file `corpus.RESULTS` names; the document names the earlier one. ")
    y += c.para(X0, y, WW, under + "\"" + md(D[36]) + "\" (its last line; the citation it corrects is drawn "
                "beside the quotation, above).", 13.5, "muted") + 14
    y += row_cards(c, X0, y, WW, 24, [
        ("§1. Summary", ["\"" + md(x) + "\"" for x in D[6]] + ["\"" + md(D[7]) + "\""], "pink", {}),
        ("§5. What was not checked", ["\"" + md(x) + "\"" for x in D[30]], "red", {"status": "open"}),
        ("Appendix. Reproducing", ["`" + x.replace(" ", NBSP) + "`" for x in D[33]] + ["\"" + md(D[34]) + "\""],
         "grey", {"bullets": False}),
    ], size=S, widths=[1300, 760, WW - 1300 - 760 - 48]) + 26

    c.text(X0, y + 15, "Findings §4. Options, its table whole", 16, "pink", bold=True)
    y += 28
    ow = 1660
    oh = c.table(X0, y, [("Option", 520), ("Costs", 620), ("Gets", ow - 1140)], [[md(x) for x in r] for r in D[26][1]],
                 size=S, accent="pink")
    costs = " ".join(r[1] for r in D[26][1])
    m1 = re.search(r"\(([\d,]+) lines, ([\d,]+) of proof, ([\d,]+) rows\)", costs)
    m2 = re.search(r"all (\d+) of `Elections\.tla`'s variables", costs)
    need(m1 and m2, DOC, "§4 table: the numbers of Elections.tla are not where the diagram reads them")
    et = C.tlc_results(C.RESULTS["Elections"][0])
    nums = [(f"lines of `{ELECTIONS}`", m1.group(1), len(C.read(ELECTIONS).splitlines())),
            (f"lines of `{ELECTIONS_PROOF}`", m1.group(2), len(C.read(ELECTIONS_PROOF).splitlines())),
            (f"rows of `{C.RESULTS['Elections'][0][8:]}`", m1.group(3), et["total"]),
            ("variables `Elections.tla` declares", m2.group(1), len(M["variables"]))]
    nbody = ["\"" + md(D[27]) + "\""]
    for what, said, got in nums:
        ok = int(said.replace(",", "")) == got
        if not ok:
            reds.append(f"findings number: {what}")
        nbody.append(f"The table says {said}; the {what} in the tree now: {n(got)} " +
                     ("([[teal|equal]])." if ok else "([[red|not equal]])."))
    c.card(X0 + ow + 24, y, WW - ow - 24, "Findings §4, under its table; and its numbers beside the tree (the "
           "diagram's check)", nbody, "pink", h=oh, size=S)
    y += max(oh, c.card(0, 0, WW - ow - 24, "Findings §4, under its table; and its numbers beside the tree (the "
                        "diagram's check)", nbody, draw=False, size=S)) + 10

    c.reds = reds
    return c
