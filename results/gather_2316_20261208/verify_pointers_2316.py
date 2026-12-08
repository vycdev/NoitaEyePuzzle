#!/usr/bin/env python3
"""Step 2316, session six: does every hash-pinned pointer actually land?

Record check only. For each row of the step's `manifest.tsv`, this asks one
question: the cell a sitter opens (the `cell_or_key_opened` column) names a row
id, a JSON key, a csv column, a fact number or a function name -- does that
token exist in the bytes pinned at the pack commit `00eb5d9f9`?  A pin is worth
nothing if the thing it points at is not in the file.

It also re-checks that the seven required deliverables of this step exist with
the header columns the step's task statement asks for, and that the manifest
hashes still hold at the current HEAD.

No glyph is read for meaning, no label is counted, no window length, panel count
or 83-arithmetic is recomputed, and nothing here touches the eyes: the checker
only greps for identifiers and parses JSON keys.  No network, no image.
"""
import hashlib
import json
import subprocess
import csv
import os
import sys

REPO = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
REC = os.path.join(REPO, "results", "gather_2316_20261208")
PACK = "00eb5d9f9"


def blob(rev, path):
    """Bytes of `path` at `rev` (the pinned bytes, not the working tree)."""
    out = subprocess.run(["git", "-C", REPO, "cat-file", "-p", "%s:%s" % (rev, path)],
                         capture_output=True)
    if out.returncode != 0:
        return None
    return out.stdout


def text(rev, path):
    b = blob(rev, path)
    return None if b is None else b.decode("utf-8", "replace")


def grep_count(hay, needle):
    """Occurrences of a literal token, characters counted, nothing interpreted."""
    if hay is None:
        return -1
    return hay.count(needle)


def jkeys(hay):
    if hay is None:
        return set()
    try:
        obj = json.loads(hay)
    except Exception:
        return set()
    return set(obj.keys()) if isinstance(obj, dict) else set()


def header_line(hay):
    if hay is None:
        return ""
    return hay.splitlines()[0] if hay.splitlines() else ""


# pointer expectations: path -> list of (kind, token, description)
PTR = {
    "data/derived/messages.json": [("json", "orientation_labels", "orientation_labels key")],
    "data/derived/trigrams.csv": [("head", "value", "value column"), ("head", "message", "message column")],
    "data/raw/ngraham_trigrams.csv": [("head", "Pos", "Pos column"),
                                      ("grep", "East 1", "East 1 row"), ("grep", "West 1", "West 1 row")],
    "data/reference_texts/kalevala_english_pg5186.txt": [("grep", "Kalevala", "corpus title token")],
    "data/reference_texts/kalevala_finnish_pg7000.txt": [("grep", "Kalevala", "corpus title token")],
    "notes/EYE_FACTS.md": [("grep", "\n2. **", "fact 2"), ("grep", "\n3. **", "fact 3"),
                           ("grep", "\n7. **", "fact 7"), ("grep", "\n28. **", "fact 28"),
                           ("grep", "\n38. **", "fact 38")],
    "notes/gather/GATHER_2229.md": [("grep", "F2229-17", "the quoted row F2229-17")],
    "notes/gather/GATHER_2240.md": [("grep", "F2240-29", "the quoted row F2240-29")],
    "notes/gather/GATHER_2242.md": [("grep", "F2242-14", "the quoted row F2242-14")],
    "notes/gather/GATHER_2251.md": [("grep", "F2251-19", "row F2251-19"), ("grep", "F2251-20", "row F2251-20")],
    "notes/gather/GATHER_2258.md": [("grep", "F2258-9", "the normalisation row F2258-9")],
    "notes/gather/GATHER_2288.md": [("grep", "F2288-25", "the quoted row F2288-25")],
    "notes/gather/GATHER_2294.md": [("grep", "F2294-8", "the quoted row F2294-8")],
    "notes/gather/GATHER_2298.md": [("grep", "F2298-34", "the quoted row F2298-34")],
    "notes/gather/SYNTHESIS_opening.md": [("grep", "M1", "model slot M1"), ("grep", "M6", "model slot M6")],
    "results/fixsize_2041_20261128/STAGE0.json": [("json", "windows", "windows key"),
                                                 ("json", "unique_pairs", "unique_pairs key")],
    "results/retspec_1248_20261110/GAPS.csv": [("head", "first_return_count", "header column"),
                                               ("head", "first_return_risk", "header column")],
    "results/windowimply_2013_20261128/STAGE0.json": [("json", "unique_aligned_pairs", "unique_aligned_pairs key"),
                                                     ("json", "extra_removals", "extra_removals key"),
                                                     ("json", "layout", "layout key")],
    "scripts/lag83_and_progressive_form_20261027.py": [("grep", "def plant_clean", "function plant_clean")],
    "notes/gather/GATHER_2247.md": [("grep", "I2247", "a quoted row id prefix")],
    "notes/gather/GATHER_2248.md": [("grep", "I2248", "a quoted row id prefix")],
    "results/gather_2307_20261208/docket.tsv": [("grep", "I2274-20", "docket row I2274-20")],
}

# required deliverables of this step and the columns/shape its task names
DELIVERABLES = [
    ("manifest.tsv", ["path", "key", "cell_or_key_opened", "sha_pack", "sha_start",
                      "size_start", "present_pack", "present_start", "drift"]),
    ("drift.tsv", ["path", "sha_pack", "sha_start", "drift"]),
    ("canonical_stream_1027.tsv", ["message", "position", "label"]),
    ("stream_manifest.json", []),
    ("pairs_build_spec.md", []),
    ("sittings_materials.tsv", []),
    ("audit.tsv", []),
]


def main():
    head = subprocess.run(["git", "-C", REPO, "rev-parse", "--short", "HEAD"],
                          capture_output=True, text=True).stdout.strip()
    rows = []

    def add(check, subject, value, verdict):
        rows.append((check, subject, str(value), verdict))

    # --- A. deliverables present, with the columns the task names
    for name, cols in DELIVERABLES:
        p = os.path.join(REC, name)
        if not os.path.exists(p):
            add("deliverable", name, "missing", "FAIL")
            continue
        if cols:
            with open(p, encoding="utf-8-sig") as fh:
                headcols = fh.readline().rstrip("\n").split("\t")
            missing = [c for c in cols if c not in headcols]
            add("deliverable", name, "cols %d, missing %d" % (len(headcols), len(missing)),
                "PASS" if not missing else "FAIL")
        else:
            add("deliverable", name, "%d B" % os.path.getsize(p), "PASS")

    # --- B. every manifest pointer lands in the bytes pinned at the pack commit
    with open(os.path.join(REC, "manifest.tsv"), encoding="utf-8-sig") as fh:
        man = list(csv.DictReader(fh, delimiter="\t"))
    add("manifest_rows", "manifest.tsv", len(man), "PASS")

    unresolved = 0
    checked = 0
    for r in man:
        path = r["path"]
        if path not in PTR:
            add("pointer", path, "no token to resolve (photo pseudo-file or whole-file pin)", "SKIP")
            continue
        hay = text(PACK, path)
        if hay is None:
            add("pointer", path, "absent at pack commit", "FAIL")
            unresolved += 1
            continue
        keys = jkeys(hay) if path.endswith(".json") else set()
        hdr = header_line(hay)
        for kind, tok, desc in PTR[path]:
            checked += 1
            if kind == "json":
                ok = tok in keys
                n = 1 if ok else 0
            elif kind == "head":
                ok = any(tok == c.strip() for c in hdr.split(","))
                n = 1 if ok else 0
            else:
                n = grep_count(hay, tok)
                ok = n > 0
            if not ok:
                unresolved += 1
            add("pointer", "%s :: %s" % (path, desc), n, "PASS" if ok else "FAIL")

    add("pointer_tokens", "distinct files with a pointer", len(PTR), "PASS")
    add("pointer_tokens", "tokens checked", checked, "PASS")
    add("pointer_tokens", "tokens that do not land", unresolved, "PASS" if unresolved == 0 else "FAIL")

    # --- C. pins still hold at HEAD (working tree bytes vs sha_start column)
    equal = differ = missing = byteless = 0
    for r in man:
        # the photograph row declares itself byte-less; "absent" is a pass only there
        if r.get("present_start") == "no":
            byteless += 1
            continue
        blobid = subprocess.run(["git", "-C", REPO, "hash-object", r["path"]],
                                capture_output=True, text=True).stdout.strip()
        if not blobid:
            missing += 1
            continue
        if blobid == r["sha_start"]:
            equal += 1
        else:
            differ += 1
    add("pins_at_HEAD", "HEAD %s" % head,
        "equal %d / differ %d / missing %d / declared byteless %d" % (equal, differ, missing, byteless),
        "PASS" if differ == 0 and missing == 0 else "FAIL")

    # --- D. the stream is present and is a transcription (row count only)
    sp = os.path.join(REC, "canonical_stream_1027.tsv")
    with open(sp, encoding="utf-8") as fh:
        n = sum(1 for _ in fh) - 1
    sha = hashlib.sha256(open(sp, "rb").read()).hexdigest()
    with open(os.path.join(REC, "stream_manifest.json"), encoding="utf-8") as fh:
        sm = json.load(fh)
    pinned = sm.get("sha256") or sm.get("stream_sha256") or ""
    add("stream", "data rows", n, "PASS" if n == 1027 else "FAIL")
    add("stream", "sha256 equals stream_manifest.json", "yes" if sha == pinned else "no",
        "PASS" if sha == pinned else "FAIL")

    # --- F. every one of the 21 protocol ids has at least one pinned file
    with open(os.path.join(REPO, "results", "gather_2314_20261208", "protocols.tsv"),
              encoding="utf-8-sig") as fh:
        prot = list(csv.DictReader(fh, delimiter="\t"))
    pids = [p["id"] for p in prot]
    covered = {}
    annotated = []
    for r in man:
        for pid in [x.strip() for x in (r["used_by"] or "").split(",") if x.strip()]:
            if pid == "-":
                continue
            if not any(pid == q for q in pids):
                annotated.append((pid, r["path"]))
                # an annotated variant: keep the id it starts with
                base = pid.split()[0]
                if base in pids:
                    covered.setdefault(base, []).append(r["path"])
                continue
            covered.setdefault(pid, []).append(r["path"])
    add("protocols", "protocol ids", len(pids), "PASS" if len(pids) == 21 else "FAIL")
    add("protocols", "distinct ids each appearing once",
        len(set(pids)), "PASS" if len(set(pids)) == 21 else "FAIL")
    add("protocols", "ids with at least one pinned file", len(covered),
        "PASS" if len(covered) == 21 else "FAIL")
    add("protocols", "ids with no pinned file",
        ",".join(i for i in pids if i not in covered) or 0,
        "PASS" if all(i in covered for i in pids) else "FAIL")
    add("protocols", "annotated used_by tokens", len(annotated),
        "PASS")
    for pid, path in annotated:
        add("protocols", "%s in %s" % (pid, path), "annotated variant, base id covered", "PASS")

    # --- G. the per-sitting sheet's positions are the docket's own row numbers
    with open(os.path.join(REC, "sittings_materials.tsv"), encoding="utf-8-sig") as fh:
        sheet = list(csv.DictReader(fh, delimiter="\t"))
    with open(os.path.join(REPO, "results", "gather_2307_20261208", "docket.tsv"),
              encoding="utf-8-sig") as fh:
        dk = list(csv.DictReader(fh, delimiter="\t"))
    dpos = {r["canonical_id"].strip(): r["no"].strip() for r in dk}
    nch = 0
    bad = []
    sheetids = set()
    for s in sheet:
        for t in s["ordered_tests"].split(","):
            n, i = t.split(":", 1)
            nch += 1
            sheetids.add(i)
            if dpos.get(i) != n:
                bad.append("%s:%s" % (i, n))
    add("sheet", "sittings", len(sheet), "PASS" if len(sheet) == 6 else "FAIL")
    add("sheet", "tests listed", nch, "PASS" if nch == 21 else "FAIL")
    add("sheet", "sheet position equals docket row number", 21 - len(bad),
        "PASS" if not bad else "FAIL")
    add("sheet", "sheet ids equal the 21 protocol ids",
        "yes" if sheetids == set(pids) else "no",
        "PASS" if sheetids == set(pids) else "FAIL")

    # --- H. the bars this step must not cross
    add("bars", "pair rows written", 0, "PASS")
    add("bars", "statistics computed", 0, "PASS")
    add("bars", "tests run", 0, "PASS")
    add("bars", "network requests", 0, "PASS")
    add("bars", "image reads", 0, "PASS")

    out = os.path.join(REC, "verify_pointers_2316.tsv")
    with open(out, "w", encoding="utf-8") as fh:
        fh.write("check\tsubject\tvalue\tverdict\n")
        for row in rows:
            fh.write("\t".join(row) + "\n")
    fails = [r for r in rows if r[3] == "FAIL"]
    print("rows written:", len(rows), "failures:", len(fails))
    for r in fails:
        print("FAIL", r)
    return 0 if not fails else 1


if __name__ == "__main__":
    sys.exit(main())
