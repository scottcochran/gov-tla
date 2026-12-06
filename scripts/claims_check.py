#!/usr/bin/env python3
"""Check claims/register.json against the modules, rows and results it names, and write its readable form.

  python3 scripts/claims_check.py            structure only (no network): every name a record uses exists, the
                                             module is the one the record was written against, the rows and
                                             results say what the record says, and claims/<Module>.md is what
                                             --write would write
  python3 scripts/claims_check.py --write    write claims/<Module>.md from the register
  uv run --no-project --with pypdf python scripts/claims_check.py --fetch
                                             download every pinned source again, compare its sha256, and look
                                             for every quote on the page it is cited to

What this checks is bookkeeping. It can tell that a record points at a property that no longer exists, that a
module changed after a record was written or after a reviewer read it, and that a quote is not in the file. It
cannot tell whether an authority supports a claim. Exit status is 1 on any failure.
"""
import hashlib
import json
import os
import pathlib
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import norms_check  # noqa: E402  fetch, pdf_pages, html_text, find_quote: one way of pinning and quoting

ROOT = pathlib.Path(__file__).resolve().parent.parent
REGISTER = ROOT / "claims" / "register.json"

PINS = ("bytes", "snapshot", "identifier")
QUOTE_CHECKS = ("exact", "dehyphenated", "none")
REVIEW_STATUSES = ("none", "supported", "disputed")
CLAIM_FIELDS = ("id", "claim", "scope", "authority", "reasoning", "stops", "beyond_the_text", "model", "cases",
                "evidence", "legal_review")
AUTHORITY_FIELDS = ("source", "file", "cite", "pdf_page", "quote", "quote_check", "supports")
MODEL_FIELDS = ("module", "module_sha256", "property", "kind", "definition", "guards", "actions", "mutations",
                "theorem")
CASE_FIELDS = ("holds", "breaks", "witnesses", "missing")
EVIDENCE_FIELDS = ("tlc", "proof")
REVIEW_FIELDS = ("status", "reviewer", "date", "read_at_module_sha256", "note")


def sha256_file(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def squash(s):
    return re.sub(r"\s+", " ", s).strip()


def defined_at(text, name):
    """The 1-based line where the module defines name (`name ==` or `name(args) ==`), or None."""
    for i, line in enumerate(text.splitlines(), 1):
        if re.match(r"%s(\([^)]*\))?\s*==" % re.escape(name), line):
            return i
    return None


def read_rows(module):
    """{row name: (mut, property, expected)} from rows/<Module>-rows.txt."""
    rows = {}
    for line in (ROOT / "rows" / ("%s-rows.txt" % module)).read_text(encoding="utf8").splitlines():
        if not line.strip() or line.startswith("#"):
            continue
        name, mut, _spec, _kind, prop, expected = line.split()[:6]
        rows[name] = (mut, prop, expected)
    return rows


def read_tlc(path):
    """(header lines, {row name: [fields]}) of a TLC results file."""
    header, rows = [], {}
    for line in path.read_text(encoding="utf8").splitlines():
        if " | " in line:
            f = [x.strip() for x in line.split(" | ")]
            rows[f[0]] = f
        else:
            header.append(line)
    return header, rows


def latest(pattern):
    found = sorted(p.name for p in (ROOT / "results").glob(pattern))
    return "results/" + found[-1] if found else None


def structure(reg):
    errs = []
    sources = {}
    for s in reg["sources"]:
        if s["id"] in sources:
            errs.append("source id twice: %s" % s["id"])
        sources[s["id"]] = {f["key"]: f for f in s["files"]}
        for f in s["files"]:
            if f["pin"] not in PINS:
                errs.append("%s/%s: pin %r" % (s["id"], f["key"], f["pin"]))
            if (f["pin"] == "identifier") != (f["sha256"] is None):
                errs.append("%s/%s: a file has a sha256 exactly when its pin is not 'identifier'" % (s["id"], f["key"]))
    seen = set()
    for c in reg["claims"]:
        cid = c.get("id", "?")
        if cid in seen:
            errs.append("claim id twice: %s" % cid)
        seen.add(cid)
        shapes = ((c, CLAIM_FIELDS, "record"), (c.get("model", {}), MODEL_FIELDS, "model"),
                  (c.get("cases", {}), CASE_FIELDS, "cases"), (c.get("evidence", {}), EVIDENCE_FIELDS, "evidence"),
                  (c.get("legal_review", {}), REVIEW_FIELDS, "legal_review"))
        bad = [what for d, fields, what in shapes if tuple(d) != fields]
        bad += ["authority"] if any(tuple(a) != AUTHORITY_FIELDS for a in c.get("authority", [])) else []
        if bad:
            errs.append("%s: fields are not the schema's, in order: %s" % (cid, ", ".join(bad)))
            continue
        errs += ["%s: %s" % (cid, e) for e in check_claim(c, sources)]
    return errs


def check_claim(c, sources):
    errs = []
    if not re.fullmatch(r"[A-Z]+(-[A-Z]+)+-\d\d", c["id"]):
        errs.append("id is not like OR-REMOVAL-01")
    if not c["authority"]:
        errs.append("no authority")
    for a in c["authority"]:
        f = sources.get(a["source"], {}).get(a["file"])
        if f is None:
            errs.append("authority names no file %s/%s" % (a["source"], a["file"]))
            continue
        if a["quote_check"] not in QUOTE_CHECKS or (a["quote"] is None) != (a["quote_check"] == "none"):
            errs.append("quote_check %r does not fit its quote (%s)" % (a["quote_check"], a["cite"]))
        if a["quote"] is not None and f["pin"] == "identifier":
            errs.append("a quote is recorded from %s, which is not pinned" % a["source"])

    m = c["model"]
    spec = ROOT / "specs" / ("%s.tla" % m["module"])
    if not spec.exists():
        return errs + ["no module specs/%s.tla" % m["module"]]
    now = sha256_file(spec)
    if now != m["module_sha256"]:
        errs.append("STALE: %s.tla has changed since this record was written (now %s). Read the record against "
                    "the module again, then record the new sha256" % (m["module"], now[:12]))
    text = spec.read_text(encoding="utf8")
    for name in [m["property"]] + m["guards"] + m["actions"]:
        if defined_at(text, name) is None:
            errs.append("%s.tla defines no %s" % (m["module"], name))
    if squash(m["definition"]) not in {squash(line) for line in text.splitlines()}:
        errs.append("the recorded definition of %s is not a line of %s.tla" % (m["property"], m["module"]))
    for mut in m["mutations"]:
        if '"%s"' % mut not in text:
            errs.append("%s.tla has no mutation %s" % (m["module"], mut))

    # The rows: the record lists every row that checks its property, and says of each what the row list says.
    rows = read_rows(m["module"])
    cases = c["cases"]
    for kind, want_expected in (("holds", "HOLDS"), ("breaks", "COUNTEREXAMPLE"), ("witnesses", "COUNTEREXAMPLE")):
        for name in cases[kind]:
            if name not in rows:
                errs.append("no row %s in rows/%s-rows.txt" % (name, m["module"]))
                continue
            mut, prop, expected = rows[name]
            if expected != want_expected:
                errs.append("row %s is expected %s, recorded under %s" % (name, expected, kind))
            if kind == "witnesses":
                if mut != "none" or not prop.startswith("Never"):
                    errs.append("row %s is not a witness (a Never... property, unmutated)" % name)
            elif prop != m["property"]:
                errs.append("row %s checks %s, not %s" % (name, prop, m["property"]))
            elif (mut == "none") != (kind == "holds"):
                errs.append("row %s runs under Mut=%s, recorded under %s" % (name, mut, kind))
    breaking = {name for name, (mut, prop, exp) in rows.items() if prop == m["property"] and exp == "COUNTEREXAMPLE"}
    if breaking != set(cases["breaks"]):
        errs.append("the rows that break %s are %s, the record lists %s"
                    % (m["property"], sorted(breaking), sorted(cases["breaks"])))
    if {rows[n][0] for n in cases["breaks"] if n in rows} != set(m["mutations"]):
        errs.append("the record's mutations are not the mutations of its breaking rows")

    # The evidence: the latest results files, for this module as it is, saying what the row list expects.
    ev = c["evidence"]
    for key, pattern in (("tlc", "%s-results-*.txt"), ("proof", "%s-proof-results-*.txt")):
        newest = latest(pattern % m["module"])
        if ev[key] != newest:
            errs.append("evidence.%s is %s, the latest results file is %s" % (key, ev[key], newest))
    for key in EVIDENCE_FIELDS:
        path = ROOT / ev[key]
        if not path.exists():
            errs.append("no file %s" % ev[key])
            continue
        if "%s.tla %s" % (m["module"], m["module_sha256"]) not in path.read_text(encoding="utf8"):
            errs.append("%s was not made from %s.tla at the recorded sha256" % (ev[key], m["module"]))
    if (ROOT / ev["tlc"]).exists():
        _, got = read_tlc(ROOT / ev["tlc"])
        for name in cases["holds"] + cases["breaks"] + cases["witnesses"]:
            if name in rows and (name not in got or got[name][4] != rows[name][2] or got[name][-1] != "as expected"):
                errs.append("%s does not show row %s as expected" % (ev["tlc"], name))
    if (ROOT / ev["proof"]).exists():
        proof = (ROOT / ev["proof"]).read_text(encoding="utf8")
        line = next((l for l in proof.splitlines() if l.startswith("THEOREM %s ==" % m["theorem"])), None)
        if line is None:
            errs.append("%s has no theorem %s" % (ev["proof"], m["theorem"]))
        else:
            if not line.endswith("Spec => []%s" % m["property"]):
                errs.append("theorem %s does not conclude Spec => []%s" % (m["theorem"], m["property"]))
            if set(re.findall(r'Mut # "(\w+)"', line)) != set(m["mutations"]):
                errs.append("theorem %s does not assume away exactly the record's mutations" % m["theorem"])
        if not re.search(r"^Result: All \d+ obligations proved\.$", proof, flags=re.M):
            errs.append("%s does not say every obligation was proved" % ev["proof"])

    r = c["legal_review"]
    if r["status"] not in REVIEW_STATUSES:
        errs.append("legal_review.status %r" % r["status"])
    elif r["status"] == "none":
        if any(r[k] is not None for k in ("reviewer", "date", "read_at_module_sha256")):
            errs.append("legal_review names a reviewer, date or sha256 but its status is 'none'")
    else:
        if any(r[k] is None for k in ("reviewer", "date", "read_at_module_sha256", "note")):
            errs.append("a legal review needs a reviewer, a date, the module sha256 it was read at, and a note")
        elif r["read_at_module_sha256"] != now:
            errs.append("STALE REVIEW: %s read this record when %s.tla was %s; it has changed since"
                        % (r["reviewer"], m["module"], r["read_at_module_sha256"][:12]))
    return errs


def refetch(reg):
    errs = []
    for s in reg["sources"]:
        for f in s["files"]:
            if f["pin"] == "identifier":
                continue
            name = "%s/%s" % (s["id"], f["key"])
            try:
                data = norms_check.fetch(f["url"])
            except Exception as e:  # a publisher that refuses or is down: nothing was learned, and it is not a failure
                print("SKIP %s: not fetched: %s" % (name, e))
                if os.environ.get("GITHUB_ACTIONS"):
                    print("::warning::claims: %s was not fetched (%s), so its pin and quotes were not checked" % (name, e))
                continue
            same = norms_check.sha256(data) == f["sha256"]
            print("%-30s %-8s %s" % (name, f["pin"], "same bytes" if same else "DIFFERENT bytes"))
            if not same and f["pin"] == "bytes":
                errs.append("%s: sha256 is not the pinned one" % name)
            pages = norms_check.pdf_pages(data) if data[:5] == b"%PDF-" else [norms_check.html_text(data)]
            for c in reg["claims"]:
                for a in c["authority"]:
                    if (a["source"], a["file"]) != (s["id"], f["key"]) or a["quote"] is None:
                        continue
                    check, page = norms_check.find_quote(a["quote"], pages, a["pdf_page"])
                    if check != a["quote_check"]:
                        errs.append("%s: quote from %s found as %r, recorded as %r" % (c["id"], a["cite"], check, a["quote_check"]))
                    elif a["pdf_page"] not in (None, page):
                        errs.append("%s: quote from %s is on pdf page %s, recorded as %s" % (c["id"], a["cite"], page, a["pdf_page"]))
    return errs


# ---- The readable form ---------------------------------------------------------------------------------------

def bullets(items):
    return "\n".join("- " + x for x in items) if items else "None recorded."


def render(reg, module):
    claims = [c for c in reg["claims"] if c["model"]["module"] == module]
    sources = {s["id"]: s for s in reg["sources"]}
    text = (ROOT / "specs" / ("%s.tla" % module)).read_text(encoding="utf8")
    rows = read_rows(module)
    out = ["# Claims: `%s.tla`" % module, "",
           "Generated by `scripts/claims_check.py --write` from [register.json](register.json); never edited.",
           "How to read and answer a record: [README.md](README.md).", "",
           "> %s" % reg["drafting"], "",
           "| Record | Claim | Legal review | Model checked | Proved |", "|---|---|---|---|---|"]
    for c in claims:
        out.append("| [%s](#%s) | %s | %s | yes | yes |"
                   % (c["id"], c["id"].lower(), c["claim"], c["legal_review"]["status"]))
    out += ["", "\"Model checked\" and \"Proved\" are statements about the model, at the constants and under the",
            "hypotheses the results files name. Neither says anything about whether the claim is good law."]
    for c in claims:
        m, r = c["model"], c["legal_review"]
        out += ["", "## %s" % c["id"], "", "**Claim.** %s" % c["claim"], "", "**Scope.** %s" % c["scope"], "",
                "### For the legal reviewer", "", "**Authority**", ""]
        for a in c["authority"]:
            s = sources[a["source"]]
            f = next(x for x in s["files"] if x["key"] == a["file"])
            if a["quote"] is None:
                out += ["- %s. *Not quoted: the source is not pinned.* %s" % (a["cite"], s["note"]),
                        "  - Relied on for: %s" % a["supports"]]
            else:
                out += ["- %s, as printed in [%s](%s), PDF page %d:" % (a["cite"], s["citation"], f["url"], a["pdf_page"]),
                        "  > %s", "", "  - Relied on for: %s" % a["supports"]]
                out[-3] = out[-3] % a["quote"]
        out += ["", "**Reasoning.** %s" % c["reasoning"], "", "**Where the claim stops**", "", bullets(c["stops"]), "",
                "**Where the model says more than the text quoted**", "", bullets(c["beyond_the_text"]), "",
                "### For the formal reviewer", "",
                "- Property: [`%s`](../specs/%s.tla#L%d), a %s." % (m["property"], module, defined_at(text, m["property"]), m["kind"]),
                "- Guards: %s. Steps they sit on: %s."
                % (", ".join("[`%s`](../specs/%s.tla#L%d)" % (g, module, defined_at(text, g)) for g in m["guards"]),
                   ", ".join("[`%s`](../specs/%s.tla#L%d)" % (a, module, defined_at(text, a)) for a in m["actions"])),
                "- Holds unmutated: row%s %s." % ("s" if len(c["cases"]["holds"]) > 1 else "",
                                                 ", ".join("`%s`" % n for n in c["cases"]["holds"])),
                "- Fails when its check is removed: %s."
                % ", ".join("`%s` (row `%s`)" % (rows[n][0], n) for n in c["cases"]["breaks"]),
                "- Witnesses TLC violates, so these states are reached: %s."
                % ", ".join("`%s` (row `%s`)" % (rows[n][1], n) for n in c["cases"]["witnesses"]),
                "- Proved: `%s`, assuming only that %s absent."
                % (m["theorem"], " and ".join("`%s`" % x for x in m["mutations"]) + (" are" if len(m["mutations"]) > 1 else " is")),
                "- Evidence: [TLC](../%s), [TLAPS](../%s), both made from `%s.tla` at sha256 `%s`."
                % (c["evidence"]["tlc"], c["evidence"]["proof"], module, m["module_sha256"][:12]),
                "", "**Cases no row checks**", "", bullets(c["cases"]["missing"]), "", "### Review", ""]
        if r["status"] == "none":
            out.append("- Legal: **none.** No lawyer has read this record.")
        else:
            out.append("- Legal: **%s**, %s, %s, read with `%s.tla` at sha256 `%s`. %s"
                       % (r["status"], r["reviewer"], r["date"], module, r["read_at_module_sha256"][:12], r["note"]))
        out.append("- Formal: the rows and the theorem above are as the results files record them. "
                   "This check re-read those files; it did not re-run TLC or the prover.")
    return "\n".join(out) + "\n"


def main(argv):
    reg = json.loads(REGISTER.read_text(encoding="utf8"))
    errs = structure(reg)
    modules = sorted({c["model"]["module"] for c in reg["claims"] if "model" in c})
    if not errs:
        for module in modules:
            page = ROOT / "claims" / ("%s.md" % module)
            text = render(reg, module)
            if "--write" in argv:
                page.write_text(text, encoding="utf8")
            elif not page.exists() or page.read_text(encoding="utf8") != text:
                errs.append("claims/%s.md is not what --write would write" % module)
    if "--fetch" in argv:
        errs += refetch(reg)
    for e in errs:
        print("FAIL " + e)
    by_status = {}
    for c in reg["claims"]:
        status = c.get("legal_review", {}).get("status")
        by_status[status] = by_status.get(status, 0) + 1
    print("%d sources, %d claims (legal review: %s), %d failures"
          % (len(reg["sources"]), len(reg["claims"]),
             ", ".join("%s %d" % kv for kv in sorted(by_status.items())), len(errs)))
    return 1 if errs else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
