"""Build-time reads of the gov-tla corpus: results files, row lists, proof results, the README's summary table.

Every reader parses strictly and raises on anything it does not expect, so a diagram that draws from a file fails
to build (the generator prints ERROR) when the file changes shape, the way a gate fails.

The results file each module's diagrams draw is NAMED here, never chosen as "the newest matching a pattern": a new
results file changes no diagram until this table is moved on purpose. A1 compares each named file with the newest
committed one (scripts/compare_results.py's rule) and with the current specs' sha256, and fails if either moved.
"""
import hashlib
import pathlib
import re
import subprocess

ROOT = pathlib.Path(__file__).resolve().parents[3]

# Module order is the README's (## Modules, and its summary table).
MODULES = ["Constitution", "Judiciary", "Executive", "Government", "Elections", "SenateRules", "NPVIC",
           "GovernmentNorms"]

# The modules the README lists below its summary table, which A1 does not draw and C1 gates: the kernel, the
# mappings in the order of the README's mapping table, and the spike, which PROOF-GAPS.txt names.
KERNEL = "OfficeRules"
MAPPINGS = ["SenateRulesToConstitution", "ConstitutionToOfficeRules", "ExecutiveToOfficeRules",
            "JudiciaryToOfficeRules", "OfficeRulesToGovernment"]
SPIKES = ["NPVICToElections"]
COMPOSITION = [KERNEL] + MAPPINGS + SPIKES

# The results drawn, per module: (TLC results, TLAPS proof results). Move one only together with an amendment.
RESULTS = {
    "Constitution": ("results/Constitution-results-2026.11.18.txt", "results/Constitution-proof-results-2026.11.18.txt"),
    "Judiciary":    ("results/Judiciary-results-2026.11.09.txt", "results/Judiciary-proof-results-2026.11.17.txt"),
    "Executive":    ("results/Executive-results-2026.11.29.txt", "results/Executive-proof-results-2026.11.29.txt"),
    "Government":   ("results/Government-results-2026.11.29.txt", "results/Government-proof-results-2026.11.29.txt"),
    "Elections":    ("results/Elections-results-2026.11.16.txt", "results/Elections-proof-results-2026.11.26.txt"),
    "SenateRules":  ("results/SenateRules-results-2026.11.29.txt", "results/SenateRules-proof-results-2026.11.29.txt"),
    "NPVIC":        ("results/NPVIC-results-2026.11.29b.txt", "results/NPVIC-proof-results-2026.11.29.txt"),
    "GovernmentNorms": ("results/GovernmentNorms-results-2026.12.04b.txt",
                        "results/GovernmentNorms-proof-results-2026.12.04c.txt"),
    # The kernel, the mappings and the spike (README, below its summary table). A spike has no proof results file.
    "OfficeRules": ("results/OfficeRules-results-2026.12.06.txt", "results/OfficeRules-proof-results-2026.12.06.txt"),
    "SenateRulesToConstitution": ("results/SenateRulesToConstitution-results-2026.12.05.txt",
                                  "results/SenateRulesToConstitution-proof-results-2026.12.05.txt"),
    "ConstitutionToOfficeRules": ("results/ConstitutionToOfficeRules-results-2026.12.06.txt",
                                  "results/ConstitutionToOfficeRules-proof-results-2026.12.06.txt"),
    "ExecutiveToOfficeRules": ("results/ExecutiveToOfficeRules-results-2026.12.06.txt",
                               "results/ExecutiveToOfficeRules-proof-results-2026.12.06.txt"),
    "JudiciaryToOfficeRules": ("results/JudiciaryToOfficeRules-results-2026.12.06.txt",
                               "results/JudiciaryToOfficeRules-proof-results-2026.12.06.txt"),
    "OfficeRulesToGovernment": ("results/OfficeRulesToGovernment-results-2026.12.06.txt",
                                "results/OfficeRulesToGovernment-proof-results-2026.12.06.txt"),
    "NPVICToElections": ("results/NPVICToElections-results-2026.12.05b.txt", None),
}


# The commit every link out opens: the state of record (lib.STATE names it). A source line is linked as it is at this
# commit, read from it with git, so a link lands on the line drawn even after the file moves on in the tree.
REPO = "scottcochran/gov-tla"
PIN_COMMIT = "d3c9aed60d06cdd4ee0ca715c375b5c5e75abb35"
# A diagram amended against a later state of record links at that state's commit (Canvas pin=). A1 and B5 are
# amended for the Elections proof fix (PR #16): its commit holds the corrected proof module and its results file.
PIN_ELECTIONS_FIX = "a6e724e28826ea8fb0237c9809cff69d489c0f25"
# A1, B3, B4 and B6 are amended for the four rows at medium constants: its commit holds the three row lists,
# their TLC results files and the proof results files that cite them, all dated 2026.11.29. It descends from
# PIN_ELECTIONS_FIX, so A1, which is amended for both, links at this one.
PIN_MEDIUM_ROWS = "e2f07a5a6db82f2ace2c210b8828ad38d91fc1a0"
# B7 is drawn, and A1 and B4 are amended, against the merge of main into PR #24: it holds NPVIC.tla, its proof, its
# results files and its README section, the README § Government.tla that names the three branch modules, and,
# from PIN_MEDIUM_ROWS, the results files of 2026.11.29. A1 and B4, amended for both, link at this one.
PIN_NPVIC = "6229dd175b2423d24c34c8f838341144e1574d4d"
# B8 is drawn, and A1 is amended, against the commit of PR #36 that holds GovernmentNorms.tla, its proof, its row
# list, its newest results files of 2026.12.04 and its README section. It descends from PIN_NPVIC.
PIN_NORMS = "c11baa12473b38e404ec8092bc7cc20fc4fb538d"
# B9 and C1 to C5 are drawn against the commit that corrects the records they first found loose or wrong
# (diagrams/FINDINGS-2026.12.04.md): it holds OfficeRules.tla, the five mappings and the spike, with their proofs,
# row lists, newest results files (2026.12.04 and 2026.12.05), README sections and findings. They were first drawn
# against 67e83a1, the merge of PR #40, and no release holds that drawing. It descends from PIN_NORMS.
PIN_COMPOSITION = "3679df4202f07a4b7669bdf1d45691011afe117d"
# B9, C1, C4 and C5 are amended against the commit that adds two witnesses to OfficeRules.tla (NeverImpeachedInOffice
# and NeverConvictedOfTwo): it holds the module, its row list of 40 rows, and the results files of 2026.12.06 for the
# kernel and the four modules that instantiate it, whose digest lines name the module as it now is. It descends from
# PIN_COMPOSITION.
PIN_KERNEL_WITNESSES = "07b7d9ca4178ca19c4b365aa3b55fe353c87d329"


def blob(pin=PIN_COMMIT):
    return f"https://github.com/{REPO}/blob/{pin}/"


BLOB = blob()


class CorpusError(Exception):
    """A file a diagram reads is missing, or not the shape the diagram expects."""


def path(rel):
    p = ROOT / rel
    if not p.is_file():
        raise CorpusError(f"missing {rel}")
    return p


def read(rel):
    return path(rel).read_text(encoding="utf-8")


def sha256(rel):
    return hashlib.sha256(path(rel).read_bytes()).hexdigest()


def newest(kind, module):
    """scripts/compare_results.py's rule: YYYY.MM.DD sorts by date, a letter suffix after the file it follows."""
    pat = f"{module}-results-*.txt" if kind == "tlc" else f"{module}-proof-results-*.txt"
    files = sorted((ROOT / "results").glob(pat))
    if not files:
        raise CorpusError(f"no results/{pat}")
    return f"results/{files[-1].name}"


def _need(cond, rel, what):
    if not cond:
        raise CorpusError(f"{rel}: {what}")


# ---------------------------------------------------------------------------------------------- TLC results
_ROW = re.compile(r"^([a-z0-9][a-z0-9-]*) \| Mut=(\S+) \| (\S+)((?: \S+=\S+)*) \| "
                  r"((?:PROPERTY |DEADLOCK |SIMULATE )?\S+(?: \([^)]*\))?) \| "
                  r"(HOLDS|COUNTEREXAMPLE|DEADLOCK|NO-ERROR-SAMPLED|ERROR) \| "
                  r"(\d+ distinct states|\d+ states checked|count not recorded) \| (as expected|NOT as expected)$")
_SUMMARY = re.compile(r"^(\d+) rows: (\d+) as expected, (\d+) not, (\d+) ERROR$")


def tlc_results(rel):
    """A results file written by scripts/tlc_rows.py. Returns a dict:
    title, date, checker, modules {file: sha256}, rows_file, rows_sha, constants, config (list), expected, flags,
    words, rows [dict(name, mut, spec, overrides, kind, prop, extra, verdict, states, sampled, ok)], total,
    as_expected, not, error.
    kind is "INVARIANT", "PROPERTY", "DEADLOCK" or "SIMULATE" (a sample, never a check: NO-ERROR-SAMPLED).
    extra is a SIMULATE row's parenthesis (depth, traces, seed). sampled is True for "<n> states checked"."""
    lines = read(rel).splitlines()
    _need(lines and lines[0].startswith("gov-tla - "), rel, "line 1 is not 'gov-tla - <Module>.tla - <title>'")
    out = {"title": lines[0][len("gov-tla - "):], "config": [], "rows": []}
    m = re.match(r"^TLC results (\d{4}\.\d{2}\.\d{2}), generated by scripts/tlc_rows.py", lines[1])
    _need(m, rel, "line 2 is not 'TLC results <date>, generated by scripts/tlc_rows.py ...'")
    out["date"] = m.group(1)
    head = {}
    i = 2
    while i < len(lines) and lines[i].strip():
        k, sep, v = lines[i].partition(": ")
        _need(sep, rel, f"header line {i + 1} has no 'Key: value'")
        if k == "Config":
            out["config"].append(v)
        else:
            _need(k not in head, rel, f"header {k} twice")
            head[k] = v
        i += 1
    for k in ("Checker", "Modules", "Rows", "Constants", "Expected", "Flags", "Words"):
        _need(k in head, rel, f"no {k}: line")
    out["checker"], out["constants"], out["expected"] = head["Checker"], head["Constants"], head["Expected"]
    out["flags"], out["words"] = head["Flags"], head["Words"]
    toks = head["Modules"].split()
    _need(len(toks) % 2 == 0 and all(re.fullmatch(r"[0-9a-f]{64}", t) for t in toks[1::2]), rel, "bad Modules: line")
    out["modules"] = dict(zip(toks[::2], toks[1::2]))
    m = re.fullmatch(r"(rows/\S+) sha256 ([0-9a-f]{64})", head["Rows"])
    _need(m, rel, "bad Rows: line")
    out["rows_file"], out["rows_sha"] = m.group(1), m.group(2)
    summary = None
    for ln in lines[i:]:
        if not ln.strip():
            continue
        s = _SUMMARY.match(ln)
        if s:
            _need(summary is None, rel, "two summary lines")
            summary = tuple(int(g) for g in s.groups())
            continue
        r = _ROW.match(ln)
        _need(r, rel, f"row does not parse: {ln[:90]!r}")
        _need(summary is None, rel, "a row after the summary line")
        prop = r.group(5)
        kind, extra = "INVARIANT", None
        for k in ("PROPERTY", "DEADLOCK", "SIMULATE"):
            if prop.startswith(k + " "):
                kind, prop = k, prop[len(k) + 1:]
        if " (" in prop:
            prop, extra = prop.split(" (", 1)
            extra = extra.rstrip(")")
        st = r.group(7)
        out["rows"].append({
            "name": r.group(1), "mut": r.group(2), "spec": r.group(3),
            "overrides": r.group(4).split(), "kind": kind, "prop": prop, "verdict": r.group(6),
            "states": int(st.split()[0]) if st[0].isdigit() else None, "sampled": "checked" in st,
            "extra": extra, "ok": r.group(8) == "as expected"})
    _need(summary is not None, rel, "no '<n> rows: ...' summary line")
    out["total"], out["as_expected"], out["not"], out["error"] = summary
    _need(out["total"] == len(out["rows"]), rel, f"summary says {out['total']} rows, file has {len(out['rows'])}")
    _need(out["as_expected"] == sum(r["ok"] for r in out["rows"]), rel, "summary's as-expected count is wrong")
    names = [r["name"] for r in out["rows"]]
    _need(len(set(names)) == len(names), rel, "a row name twice")
    return out


def mutations(res):
    """The module's mutations in the order the results file first runs them (Mut=none excluded)."""
    seen = []
    for r in res["rows"]:
        if r["mut"] != "none" and r["mut"] not in seen:
            seen.append(r["mut"])
    return seen


def witnesses(res):
    """The Never... witness rows: unmutated rows (INVARIANT or PROPERTY) on a property named Never..."""
    return [r for r in res["rows"] if r["mut"] == "none" and r["prop"].startswith("Never")]


def matrix(res, spec="Spec"):
    """Mutation x property verdicts over INVARIANT rows of `spec`, excluding witnesses.
    Returns (muts, props, cells) with cells[(mut, prop)] = set of verdicts (a property can be run more than once
    under one mutation at different constants). muts starts with "none"."""
    muts = ["none"] + mutations(res)
    props, cells = [], {}
    for r in res["rows"]:
        if r["kind"] != "INVARIANT" or r["spec"] != spec or r["prop"].startswith("Never"):
            continue
        if r["prop"] not in props:
            props.append(r["prop"])
        cells.setdefault((r["mut"], r["prop"]), set()).add(r["verdict"])
    return muts, props, cells


# ---------------------------------------------------------------------------------------------- proof results
_THM = re.compile(r"^THEOREM (\w+) == (?:ASSUME (.+?) PROVE )?(.+)$")


def proof_results(rel):
    """A results file written by scripts/proof_results.py. Returns a dict: title, date, command, modules,
    prover, backends, tlc_file, tlc_sha, words, theorems [dict(name, assume [str], prove)], lemmas [str],
    obligations (int)."""
    text = read(rel)
    lines = text.splitlines()
    m = re.match(r"^gov-tla - (\w+)_proof\.tla, TLAPS proof results (\d{4}\.\d{2}\.\d{2})$", lines[0])
    _need(m, rel, "line 1 is not 'gov-tla - <Module>_proof.tla, TLAPS proof results <date>'")
    out = {"module": m.group(1), "date": m.group(2), "theorems": [], "lemmas": []}
    head = {}
    for ln in lines[1:]:
        if not ln.strip():
            break
        if ln.startswith("Generated by scripts/proof_results.py"):
            out["command"] = ln.split("Command: ", 1)[1] if "Command: " in ln else ""
            continue
        k, sep, v = ln.partition(": ")
        _need(sep, rel, f"header line has no 'Key: value': {ln[:60]!r}")
        head[k] = v
    for k in ("Modules", "Prover", "Backends", "Words"):
        _need(k in head, rel, f"no {k}: line")
    toks = head["Modules"].split()
    out["modules"] = dict(zip(toks[::2], toks[1::2]))
    out["prover"], out["backends"], out["words"] = head["Prover"], head["Backends"], head["Words"]
    tlc = [v for k, v in head.items() if k.startswith("TLC results")]
    out["tlc_file"] = out["tlc_sha"] = None
    if tlc:
        m = re.fullmatch(r"(results/\S+) sha256 ([0-9a-f]{64})", tlc[0])
        _need(m, rel, "bad 'TLC results ...:' line")
        out["tlc_file"], out["tlc_sha"] = m.group(1), m.group(2)
    # The theorem and lemma block is printed twice (after the header and again at the end); read the first.
    for ln in lines:
        t = _THM.match(ln)
        if t:
            if any(x["name"] == t.group(1) for x in out["theorems"]):
                break
            out["theorems"].append({"name": t.group(1),
                                    "assume": [a.strip() for a in t.group(2).split(",")] if t.group(2) else [],
                                    "prove": t.group(3)})
    lem = re.search(r"^LEMMAS \((\d+)\): (.+)$", text, re.M)
    _need(lem, rel, "no 'LEMMAS (n): ...' line")
    out["lemmas"] = [x.strip() for x in lem.group(2).split(",")]
    _need(len(out["lemmas"]) == int(lem.group(1)), rel, "LEMMAS count does not match the list")
    res = re.findall(r"^Result: All (\d+) obligations proved\.$", text, re.M)
    _need(res and len(set(res)) == 1, rel, "no single 'Result: All <n> obligations proved.' line")
    out["obligations"] = int(res[0])
    _need(out["theorems"], rel, "no THEOREM lines")
    return out


# ---------------------------------------------------------------------------------------------- the README
_SUMHEAD = "| Module | TLC rows (all as expected) | Mutations | Witnesses | Proof obligations (all proved) |"


def readme_summary():
    """The README's summary table (## How the specs are written and checked). Returns
    {module: dict(rows, mutations, witnesses, obligations)}, in table order."""
    lines = read("README.md").splitlines()
    _need(_SUMHEAD in lines, "README.md", "summary table header not found")
    i = lines.index(_SUMHEAD) + 2
    out = {}
    while i < len(lines) and lines[i].startswith("| `"):
        cells = [c.strip() for c in lines[i].strip("|").split("|")]
        m = re.fullmatch(r"`(\w+)\.tla`", cells[0])
        _need(m and len(cells) == 5, "README.md", f"summary row does not parse: {lines[i]!r}")
        n = [int(c.replace(",", "")) for c in cells[1:]]
        out[m.group(1)] = dict(rows=n[0], mutations=n[1], witnesses=n[2], obligations=n[3])
        i += 1
    _need(list(out) == MODULES, "README.md", f"summary table modules {list(out)} are not {MODULES}")
    return out


_KERNEL = re.compile(r"`(\w+)\.tla` is a ninth module of a different kind: .*? It has (\d+) TLC rows, (\d+) mutations, "
                     r"(\d+) witnesses and ([\d,]+) proof obligations, all as expected and all proved\.", re.S)
_MAPHEAD = "| Mapping | Reads | As | TLC rows (all as expected) | Witnesses | Proof obligations (all proved) |"
_SPIKE = re.compile(r"`(\w+)\.tla` is a spike, not a mapping: (\w+) TLC rows on the")


def readme_kernel():
    """The README's sentence on the kernel, below its summary table. Returns
    (module, dict(rows, mutations, witnesses, obligations))."""
    m = _KERNEL.search(" ".join(read("README.md").split()))
    _need(m, "README.md", "the sentence counting the kernel's rows, mutations, witnesses and obligations not found")
    n = [int(g.replace(",", "")) for g in m.groups()[1:]]
    _need(m.group(1) == KERNEL, "README.md", f"the kernel is {m.group(1)}, not {KERNEL}")
    return m.group(1), dict(rows=n[0], mutations=n[1], witnesses=n[2], obligations=n[3])


def readme_mappings():
    """The README's mapping table. Returns {mapping: dict(reads, as_, rows, witnesses, obligations)}, in table
    order; reads and as_ are the cells as written."""
    lines = read("README.md").splitlines()
    _need(_MAPHEAD in lines, "README.md", "mapping table header not found")
    i = lines.index(_MAPHEAD) + 2
    out = {}
    while i < len(lines) and lines[i].startswith("| `"):
        cells = [c.strip() for c in lines[i].strip("|").split("|")]
        m = re.fullmatch(r"`(\w+)\.tla`", cells[0])
        _need(m and len(cells) == 6, "README.md", f"mapping row does not parse: {lines[i]!r}")
        n = [int(c.replace(",", "")) for c in cells[3:]]
        out[m.group(1)] = dict(reads=cells[1], as_=cells[2], rows=n[0], witnesses=n[1], obligations=n[2])
        i += 1
    _need(list(out) == MAPPINGS, "README.md", f"mapping table modules {list(out)} are not {MAPPINGS}")
    return out


_WORDS = {"one": 1, "two": 2, "three": 3, "four": 4, "five": 5, "six": 6, "seven": 7, "eight": 8, "nine": 9,
          "ten": 10}


def readme_spike():
    """The README's sentence on the spike. Returns (module, rows)."""
    m = _SPIKE.search(" ".join(read("README.md").split()))
    _need(m and m.group(2) in _WORDS, "README.md", "the sentence on the spike not found")
    _need([m.group(1)] == SPIKES, "README.md", f"the spike is {m.group(1)}, not {SPIKES}")
    return m.group(1), _WORDS[m.group(2)]


def proof_gaps():
    """PROOF-GAPS.txt: modules with no proof module. Returns {module: reason}."""
    out = {}
    for ln in read("PROOF-GAPS.txt").splitlines():
        if not ln.strip() or ln.startswith("#"):
            continue
        k, sep, v = ln.partition(": ")
        _need(sep, "PROOF-GAPS.txt", f"line is not '<Module>: <reason>': {ln!r}")
        out[k] = v
    return out


# ---------------------------------------------------------------------------------------------- the sources at the pin
_GIT = {}


def _git(*args):
    if args not in _GIT:
        r = subprocess.run(["git", "-C", str(ROOT), *args], capture_output=True, text=True)
        if r.returncode != 0:
            raise CorpusError(f"git {' '.join(args)}: {r.stderr.strip()[:200]}")
        _GIT[args] = r.stdout
    return _GIT[args]


def pinned_files(pin=PIN_COMMIT):
    """Every file tracked at the pin."""
    return frozenset(_git("ls-tree", "-r", "--name-only", pin).splitlines())


def at_pin(rel, pin=PIN_COMMIT):
    """A file's text as it is at the pin."""
    return _git("show", f"{pin}:{rel}")


def file_url(rel, pin=PIN_COMMIT):
    """The file at the pin, or None when the pin has no such file."""
    return blob(pin) + rel if rel in pinned_files(pin) else None


# A definition at the start of a line: an operator (with or without parameters), a function, or a named ASSUME,
# THEOREM, LEMMA, COROLLARY or PROPOSITION. A LET's local definitions are indented and so not matched.
_DEF = re.compile(r"^(?:(?:THEOREM|LEMMA|COROLLARY|PROPOSITION|ASSUME)\s+)?([A-Za-z_]\w*)\s*"
                  r"(?:\([^)]*\)|\[[^\]]*\])?\s*==", re.M)
_ROWNAME = re.compile(r"^([a-z][a-z0-9-]*)\s+(?:none|M_\w+)\s", re.M)


def _lines(text, pat):
    out = {}
    for m in pat.finditer(text):
        out.setdefault(m.group(1), text.count("\n", 0, m.start()) + 1)
    return out


_DECL = re.compile(r"^(?:CONSTANTS?|VARIABLES?)\b(.*?)(?=^\S|\Z)", re.M | re.S)


def _declared(text):
    """Name -> line of every constant and variable a CONSTANT(S) or VARIABLE(S) block declares."""
    out = {}
    for m in _DECL.finditer(text):
        base = text.count("\n", 0, m.start(1)) + 1
        body = re.sub(r"\(\*.*?\*\)", lambda c: re.sub(r"[^\n]", " ", c.group(0)), m.group(1), flags=re.S)
        for i, ln in enumerate(body.split("\n")):
            ln = re.sub(r"\\\*.*$", "", ln)
            for name in re.findall(r"(?:^|,)\s*([A-Za-z_]\w*)", ln):
                out.setdefault(name, base + i)
    return out


def module_links(module, pin=PIN_COMMIT):
    """Name -> its line at the pin, for one module: the row names of its row list, then the declarations and
    definitions of its proof module and of the module itself, later ones taking precedence (the module's own
    definition wins)."""
    links = {}
    for rel, pat in ((f"rows/{module}-rows.txt", _ROWNAME), (f"specs/{module}_proof.tla", _DEF),
                     (f"specs/{module}.tla", _DEF)):
        if rel in pinned_files(pin):
            text = at_pin(rel, pin)
            found = _lines(text, pat)
            if rel.endswith(".tla"):
                found = {**_declared(text), **found}
            links.update({k: f"{blob(pin)}{rel}#L{v}" for k, v in found.items()})
    return links


def source_links(module=None, pin=PIN_COMMIT, own=None, reads=None):
    """The links out a poster's code runs may take: its module's names (module_links), or, for a poster of no one
    module, every name that only one module defines or runs.
    own: the modules of a poster of several (C4), whose names are theirs where only one of them has the name.
    reads: the other modules such a poster, or a mapping's, may link a name into, where only one of them has it
    and the poster's own modules do not. For a poster of no module (C1), reads replaces MODULES."""
    def unique(mods):
        seen = {}
        for m in mods:
            for k, v in module_links(m, pin).items():
                seen.setdefault(k, set()).add(v)
        return {k: next(iter(v)) for k, v in sorted(seen.items()) if len(v) == 1}

    if own is None and reads is None:
        return module_links(module, pin) if module else unique(MODULES)
    own = tuple(own or ((module,) if module else ()))
    mine = module_links(own[0], pin) if len(own) == 1 else unique(own)
    taken = set()
    for m in own:
        taken |= set(module_links(m, pin))
    return {**{k: v for k, v in unique(reads or ()).items() if k not in taken}, **mine}
