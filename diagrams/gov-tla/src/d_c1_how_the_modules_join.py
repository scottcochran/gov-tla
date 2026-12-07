"""C1 — How the modules join: the kernel, the five mappings and the spike, and the build that checks the README's
counts of them against their results files.

The overview of the C family, as A1 is of the B family. A1 draws the eight modules of the README's summary table;
this diagram draws the seven modules the README lists below that table: OfficeRules.tla (the kernel), the five
mappings of the README's mapping table, and NPVICToElections.tla (a spike, TLC only).

Build-time checks (each raises, so the generator prints ERROR, like a gate):
  - the README's sentence on the kernel, its mapping table and its sentence on the spike give the counts read from
    each module's named results files;
  - each named results file is the newest committed one of its kind (scripts/compare_results.py's rule);
  - every digest on a results file's Modules: line is the sha256 of that file in specs/ now, and its Rows: digest
    that of the row list; a proof results file names the module's TLC results file by its sha256;
  - every row is as expected, and of a kind and verdict the table draws;
  - JOINS: each of the six modules EXTENDS the one module and INSTANCEs the other, as recorded, no other module of
    specs/ has an INSTANCE, and GovernmentNorms.tla alone extends another module without one; each results file's
    Modules: line covers both modules a mapping joins; the README's Reads and As cells name them;
  - KIND: a refinement states Refines == X!Spec and has a theorem Spec => X!Spec; the table is the row the README
    calls "a table, not a refinement"; the spike has no proof module and is PROOF-GAPS.txt's one line;
  - each theorem's Mut hypotheses are exactly the mutations under which a TLC row breaks the property it proves;
  - the findings documents' summaries have the bullets SUMMARY_BULLETS counts, and the sentences NOT_HERE and
    FLIPS quote are in the documents; docs/OFFICE-RULES-FINDINGS-2026.12.04.md § 1's table gives the rows and
    obligations read.
"""
import re

from lib import Canvas, STATUS, text_width, linked, poster_link, MODULE_POSTER, STATE_KERNEL_WITNESSES, AMENDED_KERNEL_WITNESSES
import corpus as C

ID, SLUG = "C1", "how-the-modules-join"

W = 3400
S = 14
PIN = C.PIN_KERNEL_WITNESSES

# ---------------------------------------------------------------------------------------------- what the records say
# module -> (the module it EXTENDS, the module it INSTANCEs). Compared with specs/ in both directions.
JOINS = {
    "SenateRulesToConstitution": ("SenateRules", "Constitution"),
    "ConstitutionToOfficeRules": ("Constitution", "OfficeRules"),
    "ExecutiveToOfficeRules": ("Executive", "OfficeRules"),
    "JudiciaryToOfficeRules": ("Judiciary", "OfficeRules"),
    "OfficeRulesToGovernment": ("OfficeRules", "Government"),
    "NPVICToElections": ("NPVIC", "Elections"),
}
# The one module that extends another and instantiates none (A1 and B8 draw it; here it is one grey arrow).
EXTENDS_ONLY = {"GovernmentNorms": "Government"}
# A module the diagram does not draw yet, with what it instantiates, so that the read below still fails when it moves.
NOT_DRAWN = {"Combined": ([], ["Constitution", "Executive_A1", "Judiciary", "OfficeRules"])}
KIND = {"SenateRulesToConstitution": "refinement", "ConstitutionToOfficeRules": "refinement",
        "ExecutiveToOfficeRules": "refinement", "JudiciaryToOfficeRules": "refinement",
        "OfficeRulesToGovernment": "table", "NPVICToElections": "spike"}
TABLE_CELL = "acts of `Government.tla` (a table, not a refinement)"
MAPPING_SENTENCE = ("A mapping relates two modules and has no mutations of its own: its rows run the mapped "
                    "module's.")
SPIKE_SENTENCE = ("`NPVICToElections.tla` is a spike, not a mapping: seven TLC rows on the appointment of electors "
                  "alone, and no proof.")
FINDINGS = {"senate": "docs/SENATE-REFINEMENT-FINDINGS-2026.12.04.md",
            "npvic": "docs/NPVIC-ELECTIONS-SPIKE-FINDINGS-2026.12.04.md",
            "offices": "docs/OFFICE-RULES-FINDINGS-2026.12.04.md"}
SUMMARY_BULLETS = {"senate": 6, "npvic": 4, "offices": 6}
# Quoted from docs/OFFICE-RULES-FINDINGS-2026.12.04.md § 7 and docs/SENATE-REFINEMENT-FINDINGS-2026.12.04.md § 5.
NOT_HERE = {
    "interleaving": ("offices", "**Interleaving.** Each module refines the kernel alone. A nominee in "
                     "`Executive.tla` convicted by a step of `Constitution.tla` is not a behaviour of any module "
                     "here."),
    "elections": ("offices", "**`Elections.tla`.** It has no impeachment. The disability it follows is Amend. XIV "
                  "§3's, which Congress may remove by two-thirds; the kernel's `disqualified` only grows. A mapping "
                  "would send both kernel sets to `{}` and hold of anything."),
    "liveness": ("offices", "**Liveness.** Every theorem is safety."),
    "fairness": ("senate", "**Liveness.** No fairness condition is mapped."),
    "statute": ("offices", "**Offices created by statute, in the table.** An agency head and an inferior judge "
                "need `Government.tla`'s enabling acts."),
}
FLIPS = {
    "senate": ("senate", "The theorem `SenateRefinesConstitution` has no `Mut` hypothesis at all, so there is "
               "nothing in it to flip. `PassIsPassChamberHolds` assumes `Mut # \"M_NO_MAJORITY\"`, and "
               "`scripts/flip_test.py` reports 1 of 259 obligations failed, in `NextPassIsPassChamber`, as "
               "required."),
}
# docs/OFFICE-RULES-FINDINGS-2026.12.04.md § 1's table: module -> its Flip tests cell.
FLIP_CELLS = {"OfficeRules": "5, all as required", "ConstitutionToOfficeRules": "6, all as required",
              "ExecutiveToOfficeRules": "3, all as required", "JudiciaryToOfficeRules": "3, all as required",
              "OfficeRulesToGovernment": "none: no theorem has a `Mut` hypothesis"}
STANDARD = {"Naturals", "Integers", "FiniteSets", "Sequences", "TLC"}


# ---------------------------------------------------------------------------------------------- layout helpers
def row_cards(c, x, y, w, gap, specs, size=S):
    k_n = len(specs)
    cw = (w - (k_n - 1) * gap) / k_n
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
        lw = text_width(re.sub(r"\[\[@[^|]*\|([^\]]*)\]\]", r"\1", lab), 13.5, True) + 8
        pws = []
        for key, extra in pills:
            if isinstance(key, tuple):
                pws.append(text_width(key[0], 11.5, True) + 18)
            else:
                pws.append(text_width(STATUS[key][0] + (f" · {extra}" if extra else ""), 11.5, True) + 18)
        need = lw + sum(pws) + 10 * (len(pws) - 1)
        if px + need > x1:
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


def flat(s):
    return " ".join(s.split())


def count(k, word):
    """'1 witness', '3 witnesses': a count with its noun in the right number."""
    return f"{n(k)} {word}" if k == 1 else f"{n(k)} {word}s"


def quote(key, table):
    """A sentence a findings document must hold, as recorded; raises when it no longer does."""
    doc, s = table[key]
    if flat(s) not in flat(C.read(FINDINGS[doc])):
        raise C.CorpusError(f"{FINDINGS[doc]}: no longer says {s[:70]!r}")
    return s


# ---------------------------------------------------------------------------------------------- build-time reads
def _code(text):
    """A module's text without its comments (a header's prose may say INSTANCE)."""
    text = re.sub(r"\(\*.*?\*\)", "", text, flags=re.S)
    return re.sub(r"\\\*.*$", "", text, flags=re.M)


def read_joins():
    """Every module of specs/ that is not a proof module -> (the modules it EXTENDS, the modules it INSTANCEs),
    standard modules left out. Compared with JOINS and EXTENDS_ONLY in both directions."""
    out = {}
    for p in sorted((C.ROOT / "specs").glob("*.tla")):
        if p.stem.endswith("_proof"):
            continue
        code = _code(p.read_text(encoding="utf-8"))
        ext = re.findall(r"^EXTENDS\s+(.+)$", code, re.M)
        if len(ext) != 1:
            raise C.CorpusError(f"specs/{p.name}: not exactly one EXTENDS line")
        names = [x.strip() for x in ext[0].split(",") if x.strip() not in STANDARD]
        out[p.stem] = (names, sorted(set(re.findall(r"\bINSTANCE\s+(\w+)", code))))
    for m, (ext, inst) in out.items():
        want = ([JOINS[m][0]], [JOINS[m][1]]) if m in JOINS else \
            ([EXTENDS_ONLY[m]], []) if m in EXTENDS_ONLY else NOT_DRAWN.get(m, ([], []))
        if (ext, inst) != want:
            raise C.CorpusError(f"specs/{m}.tla: EXTENDS {ext} and INSTANCE {inst}, where the diagram records "
                                f"{want}")
    missing = (set(JOINS) | set(EXTENDS_ONLY)) - set(out)
    if missing:
        raise C.CorpusError(f"specs/: no module {sorted(missing)}")
    return out


def readme_headings():
    """module -> the title of its README section (### `X.tla` — title), for the modules that have one."""
    return dict(re.findall(r"^### `(\w+)\.tla` — (.+)$", C.read("README.md"), re.M))


def findings_summary(key):
    """The bold lead of each bullet of a findings document's § 1 Summary, as written."""
    text = C.read(FINDINGS[key])
    m = re.search(r"^## 1\. Summary\n(.*?)^(?:\||---|## )", text, re.M | re.S)
    if not m:
        raise C.CorpusError(f"{FINDINGS[key]}: no '## 1. Summary' section")
    leads = [flat(x) for x in re.findall(r"^- \*\*(.+?)\*\*", m.group(1), re.M | re.S)]
    if len(leads) != SUMMARY_BULLETS[key]:
        raise C.CorpusError(f"{FINDINGS[key]} § 1: {len(leads)} bullets, where the diagram records "
                            f"{SUMMARY_BULLETS[key]}")
    return leads


def findings_table():
    """docs/OFFICE-RULES-FINDINGS-2026.12.04.md § 1's table: module -> (rows, obligations, flip tests cell)."""
    out = {}
    for ln in C.read(FINDINGS["offices"]).splitlines():
        m = re.fullmatch(r"\| `(\w+)\.tla` \| (\d+) \| (\d+) \| (.+?) \|", ln)
        if m:
            out[m.group(1)] = (int(m.group(2)), int(m.group(3)), m.group(4))
    if out != {k: out.get(k, ())[:2] + (v,) for k, v in FLIP_CELLS.items()}:
        raise C.CorpusError(f"{FINDINGS['offices']} § 1: the table's modules or flip-test cells are not those "
                            f"recorded in FLIP_CELLS")
    return out


def breaks(t, prop):
    """(the mutations with a COUNTEREXAMPLE row on prop, those with only HOLDS rows) among a results file's rows
    on Spec; (None, None) when no row runs it."""
    bad, good = [], []
    for r in t["rows"]:
        if r["prop"] != prop or r["kind"] not in ("INVARIANT", "PROPERTY") or r["mut"] == "none":
            continue
        (bad if r["verdict"] == "COUNTEREXAMPLE" else good).append(r["mut"])
    if not any(r["prop"] == prop for r in t["rows"]):
        return None, None
    bad = list(dict.fromkeys(bad))
    return bad, [m for m in dict.fromkeys(good) if m not in bad]


def theorem_prop(m, th):
    """The property a theorem proves, as the rows name it: Spec => []P and Spec => P give P, and a refinement's
    Spec => X!Spec gives Refines."""
    mm = re.fullmatch(r"Spec => (?:\[\])?([\w!]+)", th["prove"])
    if not mm:
        raise C.CorpusError(f"{m}: theorem {th['name']} proves {th['prove']!r}, not Spec => P")
    return "Refines" if mm.group(1).endswith("!Spec") else mm.group(1)


def read_all():
    gaps = C.proof_gaps()
    if sorted(gaps) != sorted(C.SPIKES):
        raise C.CorpusError(f"PROOF-GAPS.txt names {sorted(gaps)}, where the diagram draws {C.SPIKES} as the "
                            f"modules with no proof module")
    kmod, kernel = C.readme_kernel()
    mappings = C.readme_mappings()
    smod, spike_rows = C.readme_spike()
    readme = flat(C.read("README.md"))
    for s in (MAPPING_SENTENCE, SPIKE_SENTENCE):
        if s not in readme:
            raise C.CorpusError(f"README.md: no longer says {s[:60]!r}")
    joins = read_joins()
    data = {}
    for m in C.COMPOSITION:
        tf, pf = C.RESULTS[m]
        for kind, rel in (("tlc", tf), ("proof", pf)):
            if rel and C.newest(kind, m) != rel:
                raise C.CorpusError(f"{m}: the named {kind} results file {rel} is not the newest committed one, "
                                    f"{C.newest(kind, m)}; move corpus.RESULTS on purpose, with an amendment")
        t = C.tlc_results(tf)
        p = C.proof_results(pf) if pf else None
        if (p is None) != (m in gaps) or (p is None) == (C.ROOT / "specs" / f"{m}_proof.tla").is_file():
            raise C.CorpusError(f"{m}: a proof module, a proof results file and no line in PROOF-GAPS.txt go "
                                f"together, and here they do not")
        for res, rel in ((t, tf), (p, pf)):
            for f, digest in (res["modules"].items() if res else ()):
                if C.sha256(f"specs/{f}") != digest:
                    raise C.CorpusError(f"{rel}: {f} has moved since it was checked (Modules: line digest differs)")
        if C.sha256(t["rows_file"]) != t["rows_sha"] or t["rows_file"] != f"rows/{m}-rows.txt":
            raise C.CorpusError(f"{tf}: {t['rows_file']} has moved since the run, or is not the module's row list")
        if p and (p["tlc_file"] != tf or C.sha256(tf) != p["tlc_sha"]):
            raise C.CorpusError(f"{pf}: names TLC results {p['tlc_file']}, not {tf} at its current digest")
        if t["as_expected"] != t["total"] or t["not"] or t["error"]:
            raise C.CorpusError(f"{tf}: not every row is as expected")
        covers = [m] + (list(JOINS[m]) if m in JOINS else [])
        for res, rel in ((t, tf), (p, pf)):
            lost = [x for x in covers if res and f"{x}.tla" not in res["modules"]]
            if lost:
                raise C.CorpusError(f"{rel}: the Modules: line does not cover {lost}")
        read = dict(rows=t["total"], mutations=len(C.mutations(t)), witnesses=len(C.witnesses(t)),
                    obligations=p["obligations"] if p else None)
        said = kernel if m == kmod else dict(mappings[m]) if m in mappings else dict(rows=spike_rows)
        for k in ("rows", "mutations", "witnesses", "obligations"):
            if k in said and said[k] != read[k]:
                raise C.CorpusError(f"README: {m} {k} is {said[k]}, the results files give {read[k]}")
        data[m] = dict(t=t, p=p, tf=tf, pf=pf, read=read, said=said)

    for m, (a, b) in JOINS.items():
        if m in mappings:
            r = mappings[m]
            want = TABLE_CELL if KIND[m] == "table" else f"`{b}.tla`"
            if r["reads"] != f"`{a}.tla`" or r["as_"] != want:
                raise C.CorpusError(f"README mapping table: {m} reads {r['reads']} as {r['as_']}, where the module "
                                    f"extends {a} and instantiates {b}")
        text = _code(C.read(f"specs/{m}.tla"))
        refines = re.search(r"^Refines\s*==\s*(\w+)!Spec\s*$", text, re.M)
        thms = [th for th in (data[m]["p"]["theorems"] if data[m]["p"] else [])
                if re.fullmatch(r"Spec => \w+!Spec", th["prove"])]
        if (KIND[m] == "refinement") != bool(refines and len(thms) == 1):
            raise C.CorpusError(f"{m}: recorded as a {KIND[m]}, which its Refines definition and its theorems do "
                                f"not bear out")
    if sorted(KIND) != sorted(JOINS) or [m for m in JOINS if KIND[m] == "spike"] != C.SPIKES:
        raise C.CorpusError("KIND and JOINS do not name the same modules, or the spike is not corpus.SPIKES")

    # each theorem's Mut hypotheses against the rows
    thm_rows = []
    for m in C.COMPOSITION:
        d = data[m]
        for th in (d["p"]["theorems"] if d["p"] else []):
            prop = theorem_prop(m, th)
            hyp = [re.fullmatch(r'Mut # "(M_\w+)"', a) for a in th["assume"]]
            away = [h.group(1) for h in hyp if h]
            other = [a for a, h in zip(th["assume"], hyp) if not h]
            bad, good = breaks(d["t"], prop)
            if other != ['Mut = "none"'] and bad is not None and sorted(bad) != sorted(away):
                raise C.CorpusError(f"{m}: theorem {th['name']} assumes away {sorted(away)}, and TLC's rows break "
                                    f"{prop} under {sorted(bad)}")
            thm_rows.append(dict(module=m, th=th, prop=prop, away=away, other=other, bad=bad, good=good))

    ftab = findings_table()
    for m, (rows, obl, _) in ftab.items():
        if (rows, obl) != (data[m]["read"]["rows"], data[m]["read"]["obligations"]):
            raise C.CorpusError(f"{FINDINGS['offices']} § 1: {m} has {rows} rows and {obl} obligations, the "
                                f"results files give {data[m]['read']['rows']} and {data[m]['read']['obligations']}")
    return dict(data=data, gaps=gaps, mappings=mappings, kernel=kernel, joins=joins, thm_rows=thm_rows, ftab=ftab,
                summary=C.readme_summary(), heads=readme_headings())


# ---------------------------------------------------------------------------------------------- the diagram
def build():
    R = read_all()
    D = R["data"]
    proved = [m for m in C.COMPOSITION if D[m]["p"]]
    tot_rows = sum(d["read"]["rows"] for d in D.values())
    tot_obl = sum(D[m]["read"]["obligations"] for m in proved)
    PID = MODULE_POSTER

    c = Canvas(ID, "How the modules join: one kernel, five mappings and a spike, and the build that checks the "
               "README's counts of them",
               f"A mapping extends one module, instantiates another over its state, and edits neither. Four are "
               f"refinements, proved as `Spec => X!Spec`; one is a table of acts, not a refinement; one is a spike "
               f"with no proof. **{n(tot_rows)} TLC rows, every one as expected, and {n(tot_obl)} proof "
               f"obligations, every one proved**, read from the thirteen named files below when this diagram is "
               f"built. The build fails if any README count, digest or file name disagrees. **Each module refines "
               f"alone: there is no combined spec**, every theorem is safety, and none of it is a claim about law "
               f"or practice.",
               W, "README.md § How the specs are written and checked (the sentence on the kernel, the mapping "
               "table, the sentence on the spike), § `SenateRulesToConstitution.tla`, § `OfficeRules.tla`, and each "
               "module's section heading; specs/*.tla (EXTENDS and INSTANCE lines, `Refines`); PROOF-GAPS.txt; "
               + "; ".join(FINDINGS.values()) + "; "
               + "; ".join(", ".join(x for x in (d["tf"], d["pf"]) if x) for d in D.values())
               + "; specs/*.tla and rows/*.txt digests compared at build time",
               state=STATE_KERNEL_WITNESSES, note=AMENDED_KERNEL_WITNESSES, pin=PIN)
    c.group_rules = False   # column rules stop at group rows, whose labels run across
    X0, X1 = c.x0, c.x1
    WW = X1 - X0
    y = c.y

    # ---- status strip
    items = []
    for m in C.COMPOSITION:
        pills = [("checked", f"{n(D[m]['read']['rows'])} rows")]
        pills.append(("proved", f"{n(D[m]['read']['obligations'])} obligations") if D[m]["p"]
                     else (("No proof module", "red", "2 3"), ""))
        if KIND.get(m) == "table":
            pills.append((("A table, not a refinement", "red", None), ""))
        if KIND.get(m) == "spike":
            pills.append((("A spike, not a mapping", "red", None), ""))
        items.append((linked(poster_link(PID[m]), f"{m}.tla"), pills))
    items += [("Liveness", [(("None: every theorem is safety", "grey", "2 3"), "")]),
              ("A combined spec", [("notwritten", "")]),
              ("Flip tests", [(("No results file", "red", "2 3"), "")])]
    y = status_strip(c, X0, X1, y, items)
    y += c.para(X0, y, WW, "**Checked** means TLC explored every reachable state at the constants in the row list. "
                "**Proved** means TLAPS discharged every obligation for every value of the constants the module's "
                "named assumptions admit. \"None of these is a claim about law or practice\" (README § How the "
                "specs are written and checked). A refinement proved here is `Spec => X!Spec`: every behaviour of "
                "the module read is, under the mapping, a behaviour of the module it is read as. `PROOF-GAPS.txt` "
                f"lists {len(R['gaps'])} module without a proof module, the spike.", 14.5, "muted") + 34

    # ---- band 1: the map
    y = band(c, X0, y, "The map: which module is read as which (each arrow is an EXTENDS and an INSTANCE line, "
             "read from specs/ at build time)")
    CW = 388
    gap = (WW - 7 * CW) / 6
    cx = [X0 + i * (CW + gap) for i in range(7)]
    heads = R["heads"]

    def module_card(m):
        s = R["summary"].get(m)
        body = [heads[m] + " (README § heading)."]
        if s:
            body.append(f"[[teal|{n(s['rows'])} rows]] · [[blue|{n(s['obligations'])} obligations]] (README's "
                        f"summary table; A1 checks them).")
        return (f"`{m}.tla`", body, "teal", {})

    def mapping_card(m):
        a, b = JOINS[m]
        d = D[m]
        body = [f"EXTENDS `{a}.tla`, INSTANCE of `{b}.tla`; edits neither."]
        if KIND[m] == "refinement":
            th = [x for x in R["thm_rows"] if x["module"] == m and x["prop"] == "Refines"][0]
            body.append(f"**Proved:** `{th['th']['prove']}`, theorem `{th['th']['name']}`, "
                        + (f"assuming `Mut` is none of {len(th['away'])} mutations." if th["away"]
                           else "with no hypothesis."))
        elif KIND[m] == "table":
            body.append(f"[[red|A table, not a refinement]] (README's mapping table). **Proved:** "
                        f"{len(d['p']['theorems'])} step properties, each a named act on a named edge.")
        else:
            body.append("[[red|A spike, not a mapping; no proof module]] (README; `PROOF-GAPS.txt`). It shows "
                        f"where `{a}.tla`'s `Appoint` is not an `Appoint` of `{b}.tla`.")
        body.append(f"[[teal|{n(d['read']['rows'])} rows]], all as expected"
                    + (f" · [[blue|{n(d['read']['obligations'])} obligations]], all proved." if d["p"] else "."))
        title = {"refinement": "refinement", "table": "a table", "spike": "a spike"}[KIND[m]]
        acc = "red" if KIND[m] == "spike" else "blue"
        return (f"`{m}.tla` · {title}", body, acc, {"dash": "6 4"} if KIND[m] == "spike" else {})

    grid = {  # (column, row) -> card spec
        (0, 0): module_card("SenateRules"), (1, 0): mapping_card("SenateRulesToConstitution"),
        (2, 0): module_card("Constitution"), (3, 0): mapping_card("ConstitutionToOfficeRules"),
        (2, 1): module_card("Executive"), (3, 1): mapping_card("ExecutiveToOfficeRules"),
        (2, 2): module_card("Judiciary"), (3, 2): mapping_card("JudiciaryToOfficeRules"),
        (5, 1): mapping_card("OfficeRulesToGovernment"), (6, 1): module_card("Government"),
        (0, 3): module_card("NPVIC"), (1, 3): mapping_card("NPVICToElections"),
        (2, 3): module_card("Elections"), (6, 3): module_card("GovernmentNorms"),
    }
    rh = max(c.card(0, 0, CW, t, b, draw=False, size=S) for t, b, _, _ in grid.values())
    rgap = 44
    top = y + 6
    ry = [top + i * (rh + rgap) for i in range(4)]
    ry[3] += 36                                  # the spike's row stands apart from the three refinements
    for (i, j), (t, b, acc, k) in grid.items():
        c.card(cx[i], ry[j], CW, t, b, accent=acc, h=rh, size=S, **k)
    k = D[C.KERNEL]
    kh = ry[2] + rh - ry[0]
    c.card(cx[4], ry[0], CW, f"`{C.KERNEL}.tla` · the kernel",
           [heads[C.KERNEL] + " (README § heading).",
            "\"a kernel that states once the office rules three of the others each state for themselves\" "
            "(README).",
            f"[[teal|{n(k['read']['rows'])} rows]], all as expected · [[violet|{k['read']['mutations']} "
            f"mutations]] · [[green|{k['read']['witnesses']} witnesses]] · [[blue|{n(k['read']['obligations'])} "
            f"obligations]], all proved.",
            "Three modules are each read as this one, and the reading is proved: they agree on these rules \"by "
            "proof, not by parallel wording\" (README § `OfficeRules.tla`).",
            "Each refines it **alone**. " + quote("interleaving", NOT_HERE)[len("**Interleaving.** Each module "
                                                                               "refines the kernel alone. "):]
            + " (findings § 7).",
            "`Elections.tla` is not mapped to it (README § `OfficeRules.tla`; findings § 7)."],
           accent="blue", h=kh, size=S)

    def mid(j):
        return ry[j] + rh / 2

    for i, j, acc, dash in ((0, 0, "blue", None), (1, 0, "blue", None), (2, 0, "blue", None), (3, 0, "blue", None),
                            (2, 1, "blue", None), (3, 1, "blue", None), (2, 2, "blue", None), (3, 2, "blue", None),
                            (4, 1, "blue", None), (5, 1, "blue", None),
                            (0, 3, "red", "6 4"), (1, 3, "red", "6 4")):
        c.arrow([(cx[i] + CW + 6, mid(j)), (cx[i + 1] - 6, mid(j))], acc, dash=dash)
    c.arrow([(cx[6] + CW / 2, ry[3] - 6), (cx[6] + CW / 2, ry[1] + rh + 6)], "grey", label="EXTENDS, no INSTANCE "
            "(B8)", lpos=0.5)
    y = ry[3] + rh + 26
    y += c.para(X0, y, WW, "A blue arrow runs from the module read, through the mapping that extends it, to the "
                "module it is read as: every one is proved, as a refinement or, into `Government.tla`, as a table "
                "of step properties. The red dashed arrows are the spike: checked only, and its result is that "
                "the reading does not hold as a step. `GovernmentNorms.tla` extends `Government.tla` and "
                "instantiates nothing; it is one of the README's eight modules and is drawn here only to place "
                "it. The other modules extend only standard modules. No module is edited by a mapping: "
                f"\"{MAPPING_SENTENCE}\" (README).", 13.5, "muted") + 44

    # ---- band 2: the README's counts, whole, beside the reads
    y = band(c, X0, y, "The README's mapping table, every row and column, with its sentences on the kernel and the "
             "spike, and the same counts read from the named results files")
    cols = [("Mapping", 318, {"mono": True, "bold": True}), ("Reads", 170), ("As", 300),
            ("TLC rows (all as expected)", 130), ("Witnesses", 110), ("Proof obligations (all proved)", 150),
            ("Read from the results files (the diagram's check; the build fails on any difference)", 500),
            ("TLC results file named", 390), ("Proof results file named", 440),
            ("Theorems · lemmas (proof results)", 150)]
    cols.append(("Newest of its kind · digests match specs/ and rows/ now · modules the Modules: line covers (the "
                 "diagram's check)", WW - sum(x[1] for x in cols)))
    ftab = R["ftab"]

    def reads_cell(m):
        rd = D[m]["read"]
        s = f"[[teal|{n(rd['rows'])}]] rows · "
        if m == C.KERNEL:
            s += f"[[violet|{rd['mutations']}]] mutations · "
        elif rd["mutations"]:
            s += f"[[violet|{rd['mutations']}]] of `{JOINS[m][0]}.tla`'s mutations run · "
        s += f"[[green|{rd['witnesses']}]] witness" + ("" if rd["witnesses"] == 1 else "es")
        s += f" · [[blue|{n(rd['obligations'])}]] obligations" if D[m]["p"] else " · [[red|no proof]]"
        return s + ": equal to every count the README states"

    def table_row(m, cells):
        d = D[m]
        pid = PID[m]
        return [f"{m}.tla"] + cells + [
            reads_cell(m), f"`{d['tf'][8:]}`", f"`{d['pf'][8:]}`" if d["pf"] else "[[red|none]]: `PROOF-GAPS.txt`",
            linked(poster_link(pid, "theorems"), f"{len(d['p']['theorems'])} · {len(d['p']['lemmas'])}")
            if d["p"] else "—",
            "[[teal|yes]] · [[teal|yes]] · " + ", ".join(f"`{f}`" for f in d["t"]["modules"])]

    def counts(m, said):
        d = D[m]
        pid = PID[m]
        return [linked(C.file_url(d["tf"], PIN), n(said["rows"])),
                linked(poster_link(pid, "witnesses"), str(said["witnesses"])) if "witnesses" in said else "—",
                linked(C.file_url(d["pf"], PIN), n(said["obligations"])) if "obligations" in said
                else "[[red|no proof]]"]

    kernel_sentence = (f"It has {R['kernel']['rows']} TLC rows, {R['kernel']['mutations']} mutations, "
                       f"{R['kernel']['witnesses']} witnesses and {R['kernel']['obligations']} proof obligations, "
                       f"all as expected and all proved.")
    if kernel_sentence not in flat(C.read("README.md")):
        raise C.CorpusError(f"README.md: no longer says {kernel_sentence[:60]!r}")
    spike_wit = sum(D[m]["read"]["witnesses"] for m in C.SPIKES)
    # A group label longer than the first column is cut through by the column rules: the sentences are quoted below.
    rows = [{"group": "The kernel: the README's sentence", "accent": "blue"},
            table_row(C.KERNEL, ["—", "—"] + counts(C.KERNEL, R["kernel"])),
            {"group": "The mappings: the README's mapping table", "accent": "blue"}]
    for m in C.MAPPINGS:
        r = R["mappings"][m]
        rows.append(table_row(m, [r["reads"], r["as_"]] + counts(m, r)))
    rows.append({"group": "The spike: the README's sentence", "accent": "red"})
    for m in C.SPIKES:
        rows.append({"cells": table_row(m, ["—", "—"] + counts(m, D[m]["said"])), "accent": "red"})
    rows.append({"cells": ["Total", "", "", f"**{n(tot_rows)}**",
                           f"**{sum(d['read']['witnesses'] for d in D.values())}**", f"**{n(tot_obl)}**",
                           "Totals are the diagram's sums of the counts read; the README states none."
                           + (f" The {sum(d['read']['witnesses'] for d in D.values())} witnesses include the "
                              f"spike's {spike_wit}, which the README does not count." if spike_wit else ""),
                           "", "", "", ""],
                 "accent": "grey"})
    y += c.table(X0, y, cols, rows, size=13.5) + 24
    y += c.para(X0, y, WW, "The README's sentence on the kernel, below its summary table: \"" + kernel_sentence
                + "\" Its sentence on the spike, below its mapping table: \"" + SPIKE_SENTENCE + "\" "
                "A witness is counted as an unmutated row on a `Never…` property, and a mutation as each "
                "`Mut` value other than `\"none\"` that a results file runs (A1's two readings). The README counts "
                "no witnesses for the spike and no mutations for a mapping: \"" + MAPPING_SENTENCE + "\" Since "
                "`scripts/tlc_rows.py` and `scripts/proof_results.py` follow `INSTANCE` as well as `EXTENDS`, each "
                "results file's Modules: line names both modules a mapping joins, by sha256, and the build "
                "requires it.", 13.5, "muted") + 40

    # ---- band 3: rows by kind, read
    y = band(c, X0, y, "Every TLC row by kind and verdict, read from the named results files")
    kinds = [("INVARIANT", "HOLDS"), ("INVARIANT", "COUNTEREXAMPLE"), ("PROPERTY", "HOLDS"),
             ("PROPERTY", "COUNTEREXAMPLE")]
    cols = [("Module (opens its diagram's table of every row)", 318, {"bold": True})]
    cols += [(f"{k} · {v}", 280) for k, v in kinds]
    cols += [("Rows", 110), ("Unmutated · mutated", 190), ("Largest distinct-state count", 240),
             ("Constants (the results file's Constants: line)", 0)]
    cols[-1] = (cols[-1][0], WW - sum(x[1] for x in cols[:-1]))
    rows = []
    for m in C.COMPOSITION:
        t = D[m]["t"]
        cells = [linked(poster_link(PID[m], "rows"), f"{m}.tla")]
        drawn = 0
        for kk, v in kinds:
            k_n = sum(1 for r in t["rows"] if r["kind"] == kk and r["verdict"] == v)
            drawn += k_n
            cells.append(f"[[{'teal' if v == 'HOLDS' else 'red'}|{k_n}]]" if k_n else "0")
        if drawn != t["total"] or any(r["sampled"] for r in t["rows"]):
            raise C.CorpusError(f"{D[m]['tf']}: a row of a kind and verdict this table does not draw, or sampled")
        plain = sum(1 for r in t["rows"] if r["mut"] == "none")
        cells += [str(t["total"]), f"{plain} · {t['total'] - plain}", n(max(r["states"] for r in t["rows"] if r["states"] is not None)),
                  t["constants"].split(" (Mut and any")[0]]
        rows.append(cells)
    y += c.table(X0, y, cols, rows, size=13.5) + 24
    y += c.para(X0, y, WW, "A COUNTEREXAMPLE row is as expected when the row list expects it: a mutation against "
                "the property it must break, a witness, or one of the rows `OfficeRulesToGovernment.tla` and "
                "`NPVICToElections.tla` violate on purpose to show where a reading fails. A PROPERTY row checks a "
                "temporal formula: here a refinement (`Refines`) or a property of steps, never liveness. No row is "
                "sampled, and none is a deadlock row. Every row in every file is as expected; the build fails "
                "otherwise.", 13.5, "muted") + 40

    # ---- band 4: the theorems, and what the rows say of the same property
    y = band(c, X0, y, "What is proved, under which hypotheses, and what TLC's rows say of the same property",
             status="proved")
    cols = [("Module", 300, {"mono": True}), ("Theorem (proof results file)", 330, {"mono": True, "bold": True}),
            ("Proves", 320, {"mono": True}), ("Assumes", 920),
            ("TLC breaks the property under (COUNTEREXAMPLE rows; the build requires these to be the mutations "
             "assumed away)", 680),
            ("TLC rows on it that hold under a mutation (the diagram's reading of the row list)", 0)]
    cols[-1] = (cols[-1][0], WW - sum(x[1] for x in cols[:-1]))
    rows = []
    last = None
    for x in R["thm_rows"]:
        m, th = x["module"], x["th"]
        if m != last:
            what = {"refinement": "a refinement", "table": "a table of acts, not a refinement"}.get(
                KIND.get(m), "the kernel")
            rows.append({"group": f"{m}.tla: {what} · {count(len(D[m]['p']['theorems']), 'theorem')}, "
                                  f"{count(len(D[m]['p']['lemmas']), 'lemma')}, "
                                  f"{count(D[m]['read']['obligations'], 'obligation')} · flip tests: "
                                  + (ftab[m][2].replace("`", "") if m in ftab else "1, as required") + " (findings)",
                         "accent": "blue"})
            last = m
        assume = ", ".join(f"`{a}`" for a in th["assume"]) if th["assume"] else "nothing"
        if x["bad"] is None:
            bad = good = "no row runs it"
        elif x["other"] == ['Mut = "none"']:
            bad = "each conjunct has its own theorem above"
            good = "—"
        else:
            bad = ", ".join(f"[[red|{b}]]" for b in x["bad"]) if x["bad"] else "no mutation: every row on it holds"
            good = ", ".join(f"`{g}`" for g in x["good"]) if x["good"] else "—"
        rows.append([f"{m}.tla", th["name"], th["prove"], assume, bad, good])
    y += c.table(X0, y, cols, rows, size=13.5, anchor="theorems") + 24
    senate = quote("senate", FLIPS)
    y += c.para(X0, y, WW, "A refinement's theorem assumes away exactly the mutations that break it, and the last "
                "column is the rest: mutations of a rule the target does not have. For "
                "`SenateRulesToConstitution.tla` that column holds every mutation, the majority guard included, "
                "which is its finding: the target records no vote. The flip-test counts are the findings "
                "documents' (docs/OFFICE-RULES-FINDINGS-2026.12.04.md § 1; for the Senate mapping, \""
                + senate + "\", docs/SENATE-REFINEMENT-FINDINGS-2026.12.04.md § 3). `scripts/flip_test.py` writes "
                "nothing to the tree, so no results file records a flip (A1).", 13.5, "muted") + 40

    # ---- band 5: what the findings documents say
    y = band(c, X0, y, "What joining the modules found: each findings document's summary, bullet by bullet",
             accent="pink")
    y += row_cards(c, X0, y, WW, 30, [
        ("docs/SENATE-REFINEMENT-FINDINGS-2026.12.04.md § 1 · `SenateRulesToConstitution.tla` (C2)",
         [f"\"{s}\"" for s in findings_summary("senate")], "pink", {}),
        ("docs/NPVIC-ELECTIONS-SPIKE-FINDINGS-2026.12.04.md § 1 · `NPVICToElections.tla` (C3)",
         [f"\"{s}\"" for s in findings_summary("npvic")], "pink", {}),
        ("docs/OFFICE-RULES-FINDINGS-2026.12.04.md § 1 · `OfficeRules.tla` (B9), the three refinements into it "
         "(C4) and the table out of it (C5)",
         [f"\"{s}\"" for s in findings_summary("offices")], "pink", {}),
    ]) + 16
    y += c.para(X0, y, WW, "Each line is the bold lead of one bullet of the document's summary, quoted whole; the "
                "bullet's body is in the document.", 13.5, "muted") + 40

    # ---- band 6: what is not here
    y = band(c, X0, y, "What is not here (the findings documents' own lists)", accent="red")
    y += row_cards(c, X0, y, WW, 30, [
        ("No combined spec", ["\"" + quote("interleaving", NOT_HERE) + "\" (OFFICE-RULES findings § 7).",
                              "Each mapping reads one module as one other. No module here takes steps of two."],
         "red", {"status": "notwritten"}),
        ("`Elections.tla` and the kernel", ["\"" + quote("elections", NOT_HERE) + "\" (OFFICE-RULES findings § 7)."],
         "red", {"status": "notwritten"}),
        ("Liveness", ["\"" + quote("liveness", NOT_HERE) + "\" (OFFICE-RULES findings § 7).",
                      "\"" + quote("fairness", NOT_HERE) + "\" (SENATE findings § 5).",
                      "No row here is a liveness row, and no theorem a leads-to."], "grey",
         {"status": "abstracted"}),
        ("Offices beyond the two the text creates", ["\"" + quote("statute", NOT_HERE) + "\" (OFFICE-RULES "
                                                      "findings § 7).",
                                                      "The table out to `Government.tla` is for the Presidency "
                                                      "and the Vice Presidency (README § `OfficeRules.tla`)."],
         "grey", {"status": "abstracted"}),
    ]) + 20
    return c
