#!/usr/bin/env python3
"""Continuation verification for step 2316 (record only, lane 2).

Second session of the same step: re-checks that the manifest built earlier in this
step still describes real bytes, that every path the step-2314 pack names is
covered, that the 21 protocol ids are unchanged, and that the transcribed stream
has the printed shape. It reads no label value for any statistic: only the
message column, position numbering and row counts are touched.
"""
import csv, hashlib, json, os, re, subprocess, sys

REPO = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
R = os.path.join(REPO, "results", "gather_2316_20261208")
PACK = "00eb5d9f9"
START = "4d8b1e07204a843bd7908603b4a7feda04bf2377"
BODIES = ["east1", "west1", "east2", "west2", "east3", "west3",
          "east4", "west4", "east5"]
EXPECT = [98, 102, 117, 101, 136, 123, 118, 119, 113]

def git(*args):
    return subprocess.run(["git", "-C", REPO, *args], capture_output=True, text=True)

HEX40 = re.compile(r"^[0-9a-f]{40}$")


def blob_hash(rev, path):
    # rev-parse echoes the argument on failure, so require a real 40-hex object id
    r = git("rev-parse", "--verify", "-q", f"{rev}:{path}")
    out = r.stdout.strip()
    return out if r.returncode == 0 and HEX40.match(out) else ""

def worktree_hash(path):
    full = os.path.join(REPO, path)
    if not os.path.exists(full):
        return ""
    r = git("hash-object", path)
    return r.stdout.strip() if r.returncode == 0 else ""

def main():
    rows = list(csv.DictReader(open(os.path.join(R, "manifest.tsv")), delimiter="\t"))
    checks = []
    present = 0
    drift = 0
    for row in rows:
        p = row["path"]
        hp, hs, hw = blob_hash(PACK, p), blob_hash(START, p), worktree_hash(p)
        ok_pack = hp != ""
        if ok_pack:
            present += 1
        if hp and hs and hp != hs:
            drift += 1
        same_now = (hw == hs) if (hs and hw) else None
        checks.append((p, ok_pack, hp == row["sha_pack"], (hs == row["sha_start"]),
                       same_now, row.get("present_pack", "").strip()))
    # a row the manifest itself declares absent (the photograph pseudo-file) has no bytes
    absent_declared = [c for c in checks if not c[1] and c[5] in ("no", "-", "")]
    bad = [c for c in checks
           if c[1] or c[5] not in ("no", "-", "")
           if not (c[1] and c[2] and c[3] and c[4] is not False)]

    # coverage: paths named by the pack
    pack_paths = set()
    with open(os.path.join(REPO, "results/gather_2314_20261208/materials.tsv")) as f:
        for m in csv.DictReader(f, delimiter="\t"):
            if m["kind"] == "file" and m["path"].count("/") >= 1:
                pack_paths.add(m["path"])
    implied = set()
    with open(os.path.join(REPO, "results/gather_2314_20261208/protocols.tsv")) as f:
        for pr in csv.DictReader(f, delimiter="\t"):
            for field in ("held_at_verbatim", "open_this"):
                for tok in re.findall(r"(?:[\w.-]+/)+[\w.-]+\.\w+", pr.get(field, "")):
                    implied.add(tok)
    manifest_paths = {r["path"] for r in rows}
    uncovered = sorted((pack_paths | implied) - manifest_paths)

    # protocols: 21 ids, held_at round trip
    prot = list(csv.DictReader(open(os.path.join(REPO, "results/gather_2314_20261208/protocols.tsv")),
                              delimiter="\t"))
    readi = {r["id"]: r["held_at"] for r in
             csv.DictReader(open(os.path.join(REPO, "results/gather_2311_20261208/readiness.tsv")),
                            delimiter="\t")}
    ids = [p["id"] for p in prot]
    mism = [p["id"] for p in prot if p["held_at_verbatim"] != readi.get(p["id"])]

    # stream shape (row counts only, no label statistics)
    stream = os.path.join(R, "canonical_stream_1027.tsv")
    with open(stream) as f:
        srows = list(csv.DictReader(f, delimiter="\t"))
    per = {b: 0 for b in BODIES}
    seen_order = []
    for s in srows:
        per[s["message"]] = per.get(s["message"], 0) + 1
    lens = [per[b] for b in BODIES]
    total = sum(lens)
    positions_ok = True
    cur, expect_pos = None, 0
    for s in srows:
        if s["message"] != cur:
            if cur is not None and expect_pos != per[cur]:
                positions_ok = False
            cur, expect_pos = s["message"], 0
        expect_pos += 1
        if int(s["position"]) != expect_pos:
            positions_ok = False
    sha = hashlib.sha256(open(stream, "rb").read()).hexdigest()
    sman = json.load(open(os.path.join(R, "stream_manifest.json")))
    sha_ok = sha in json.dumps(sman)

    out = [
        ("manifest_rows", len(rows)),
        ("files_present_at_pack_commit", present),
        ("manifest_rows_mismatched", len(bad)),
        ("rows_declared_absent", len(absent_declared)),
        ("drift_rows", drift),
        ("pack_paths_uncovered", len(uncovered)),
        ("uncovered_list", ",".join(uncovered) or "-"),
        ("protocol_ids", len(ids)),
        ("protocol_ids_unique", len(set(ids))),
        ("held_at_mismatches", len(mism)),
        ("stream_rows", len(srows)),
        ("body_lengths", "/".join(str(x) for x in lens)),
        ("body_lengths_match_printed", int(lens == EXPECT)),
        ("stream_total", total),
        ("positions_sequential_from_1", int(positions_ok)),
        ("stream_sha256_matches_manifest", int(sha_ok)),
    ]
    with open(os.path.join(R, "verify_continuation.tsv"), "w") as f:
        f.write("check\tvalue\n")
        for k, v in out:
            f.write(f"{k}\t{v}\n")
    for k, v in out:
        print(f"{k}\t{v}")
    ok = (len(rows) == 23 and present == 22 and not bad and drift == 0
          and not uncovered and len(ids) == 21 and len(set(ids)) == 21
          and not mism and len(srows) == 1027 and lens == EXPECT
          and total == 1027 and positions_ok and sha_ok)
    print("VERDICT", "PASS" if ok else "FAIL")
    return 0 if ok else 1

if __name__ == "__main__":
    sys.exit(main())
