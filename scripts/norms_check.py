#!/usr/bin/env python3
"""Check norms/sources.json and norms/inventory.json.

  python3 scripts/norms_check.py                 structure only: ids, fields, counts (no network)
  uv run --no-project --with pypdf --with pycryptodome python scripts/norms_check.py --fetch
                                                 download every pinned file again, compare its sha256, and look
                                                 for every quote in the text of the file it is cited to

A file whose pin is "bytes" must hash to the recorded sha256. A file whose pin is "snapshot" is a page its
publisher regenerates; a different hash is reported and is not a failure, and its quotes are still looked for.
A file its publisher refuses to serve is reported as SKIP and is not a failure either: nothing was learned about it.
Exit status is 1 on any failure.
"""
import hashlib
import html
import io
import json
import os
import pathlib
import re
import sys
import time
import urllib.error
import urllib.request

ROOT = pathlib.Path(__file__).resolve().parent.parent / "norms"
UA = "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.0 Safari/605.1.15"

SOURCE_CLASSES = ("catalog", "self-rule", "regulation", "law")
PINS = ("bytes", "snapshot", "identifier")
BRANCHES = ("executive", "legislative", "judicial", "cross-branch", "elections")
QUOTE_CHECKS = ("exact", "dehyphenated", "none")
# The merged schema: every item carries every field. A field a source does not give is null (or [] for a list).
ITEM_FIELDS = ("id", "source", "locator", "label", "statement", "quote", "quote_check", "branch", "actors",
               "native_category", "function", "enforcement", "mode_of_change", "origin", "breaches", "status",
               "written_basis", "proposal_id", "proposal", "editor_note", "canonical")
LIST_FIELDS = ("actors", "breaches", "written_basis")


def sha256(data):
    return hashlib.sha256(data).hexdigest()


ARCHIVE = "web.archive.org"
ARCHIVE_PAUSE = 10  # seconds between two downloads from the Internet Archive


def fetch(url, waits=(30, 60, 120)):
    """The bytes at url. The Internet Archive turns away several requests in a row: it answers 429 or 503, or, to a
    GitHub runner, refuses or drops the connection. Each of these is waited out and tried again, for the server's
    Retry-After if it names one under two minutes, else for each of waits. Any other HTTP error is raised at once."""
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    for wait in tuple(waits) + (None,):
        after = ""
        try:
            with urllib.request.urlopen(req, timeout=180) as r:
                return r.read()
        except urllib.error.HTTPError as e:
            if wait is None or e.code not in (429, 503):
                raise
            after = e.headers.get("Retry-After", "")
        except (urllib.error.URLError, ConnectionError, TimeoutError):  # refused, reset, or timed out
            if wait is None:
                raise
        time.sleep(int(after) if after.isdigit() and int(after) <= 120 else wait)


def pdf_pages(data):
    """The text of each page of a PDF, in order."""
    from pypdf import PdfReader
    return [(p.extract_text() or "") for p in PdfReader(io.BytesIO(data)).pages]


def html_text(data):
    t = data.decode("utf8", "replace")
    t = re.sub(r"<script.*?</script>|<style.*?</style>", "", t, flags=re.S)
    return html.unescape(re.sub(r"<[^>]+>", " ", t))


def squash(s):
    """Whitespace runs to one space, typographic quotes to plain ones."""
    s = s.replace("‘", "'").replace("’", "'").replace("“", '"').replace("”", '"')
    return re.sub(r"\s+", " ", s).strip()


def dehyphenate(s):
    """squash, then rejoin a word a line break split: a hyphen or soft hyphen followed by a space, between letters."""
    return re.sub(r"(?<=[A-Za-z])[-­] (?=[a-z])", "", squash(s)).replace("­", "")


def find_quote(quote, pages, page=None):
    """(check, page): how the quote was found in the pages, and the 1-based page it starts on; ("none", None) if
    it was not. A quote on no single page is looked for across each page break. The words of a rule may be printed
    more than once in a document, so the page an item records is tried first; without one, the first page wins."""
    order = list(range(len(pages)))
    if page is not None and 1 <= page <= len(pages):
        order.remove(page - 1)
        order.insert(0, page - 1)
    for check, f in (("exact", squash), ("dehyphenated", dehyphenate)):
        q = f(quote)
        for i in order:
            if q in f(pages[i]):
                return check, i + 1
        for i in order:
            if i + 1 < len(pages) and q in f(pages[i] + " " + pages[i + 1]):
                return check, i + 1
    return "none", None


def load():
    return (json.loads((ROOT / "sources.json").read_text(encoding="utf8")),
            json.loads((ROOT / "inventory.json").read_text(encoding="utf8")))


def structure(sources, inventory):
    errs = []
    by_id = {}
    for s in sources["sources"]:
        if s["id"] in by_id:
            errs.append("source id twice: %s" % s["id"])
        by_id[s["id"]] = s
        if s["class"] not in SOURCE_CLASSES:
            errs.append("%s: class %r" % (s["id"], s["class"]))
        for f in s["files"]:
            if f["pin"] not in PINS:
                errs.append("%s/%s: pin %r" % (s["id"], f["key"], f["pin"]))
            if (f["pin"] == "identifier") != (f.get("sha256") is None):
                errs.append("%s/%s: a file has a sha256 exactly when its pin is not 'identifier'" % (s["id"], f["key"]))
    seen, counts = set(), {}
    for it in inventory["items"]:
        if it["id"] in seen:
            errs.append("item id twice: %s" % it["id"])
        seen.add(it["id"])
        if tuple(it) != ITEM_FIELDS:
            errs.append("%s: fields are not the merged schema, in order" % it["id"])
            continue
        src = by_id.get(it["source"])
        if src is None:
            errs.append("%s: no source %r" % (it["id"], it["source"]))
            continue
        counts[it["source"]] = counts.get(it["source"], 0) + 1
        if it["locator"].get("file") not in [f["key"] for f in src["files"]]:
            errs.append("%s: locator names no file of %s" % (it["id"], it["source"]))
        if it["branch"] not in BRANCHES:
            errs.append("%s: branch %r" % (it["id"], it["branch"]))
        if it["quote_check"] not in QUOTE_CHECKS or (it["quote"] is None) != (it["quote_check"] == "none"):
            errs.append("%s: quote_check %r does not fit its quote" % (it["id"], it["quote_check"]))
        for f in LIST_FIELDS:
            if not isinstance(it[f], list):
                errs.append("%s: %s is not a list" % (it["id"], f))
        if it["canonical"] not in inventory["canonical"]:
            errs.append("%s: canonical %r is not listed" % (it["id"], it["canonical"]))
    for s in sources["sources"]:
        if s["items"] != counts.get(s["id"], 0):
            errs.append("%s: says %d items, inventory has %d" % (s["id"], s["items"], counts.get(s["id"], 0)))
    used = {it["canonical"] for it in inventory["items"]}
    for c in inventory["canonical"]:
        if c not in used:
            errs.append("canonical %r has no item" % c)
    return errs


def refetch(sources, inventory):
    errs = []
    archived = False
    items = {}
    for it in inventory["items"]:
        items.setdefault((it["source"], it["locator"]["file"]), []).append(it)
    for s in sources["sources"]:
        for f in s["files"]:
            if f["pin"] == "identifier":
                continue
            name = "%s/%s" % (s["id"], f["key"])
            if ARCHIVE in f["url"]:
                if archived:
                    time.sleep(ARCHIVE_PAUSE)
                archived = True
            try:
                data = fetch(f["url"])
            except Exception as e:  # a publisher that refuses or has moved the file: not checked, and not a failure
                print("SKIP %s: not fetched: %s" % (name, e))
                if os.environ.get("GITHUB_ACTIONS"):
                    print("::warning::norms: %s was not fetched (%s), so its pin and quotes were not checked" % (name, e))
                continue
            same = sha256(data) == f["sha256"]
            print("%-44s %-8s %s" % (name, f["pin"], "same bytes" if same else "DIFFERENT bytes"))
            if not same and f["pin"] == "bytes":
                errs.append("%s: sha256 is not the pinned one" % name)
            mine = [it for it in items.get((s["id"], f["key"]), []) if it["quote"] is not None]
            if not mine:
                continue
            pages = pdf_pages(data) if data[:5] == b"%PDF-" else [html_text(data)]
            for it in mine:
                check, page = find_quote(it["quote"], pages, it["locator"].get("pdf_page"))
                if check != it["quote_check"]:
                    errs.append("%s: quote found as %r, recorded as %r" % (it["id"], check, it["quote_check"]))
                elif it["locator"].get("pdf_page") not in (None, page):
                    errs.append("%s: quote is on pdf page %s, recorded as %s" % (it["id"], page, it["locator"]["pdf_page"]))
    return errs


def main(argv):
    sources, inventory = load()
    errs = structure(sources, inventory)
    if "--fetch" in argv:
        errs += refetch(sources, inventory)
    for e in errs:
        print("FAIL " + e)
    print("%d sources, %d items, %d canonical norms, %d failures"
          % (len(sources["sources"]), len(inventory["items"]), len(inventory["canonical"]), len(errs)))
    return 1 if errs else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
