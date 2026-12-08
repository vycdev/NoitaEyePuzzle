#!/usr/bin/env python3
"""Freeze pins and the stop rule for the authorised replay command.

Two checks that need no body file:

1. Pin check: the two receipt files the authorised command reads are compared,
   by Git blob hash, with the rows of the step-2316 materials manifest.  If a
   receipt drifted after the freeze, the authorised run would replay a different
   geometry, so the pin is checked before anything else.  The body file's manifest
   row is reported by name only and is never opened or hashed.

2. Stop rule: the replay is driven with invented labels in the real file's shape,
   the checker is run on the resulting full-size table and again on a copy with
   one row dropped.  The full table must be accepted, the short table must stop
   the run, and both receipt files must be byte-identical afterwards.

Nothing here reads a body file, a derived stream or a trigram table.
"""
from __future__ import annotations

import hashlib

import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
MANIFEST = REPO / "results" / "gather_2316_20261208" / "manifest.tsv"
GEN = HERE / "generated"
GEN.mkdir(exist_ok=True)

PROGRAM = HERE / "pairreplay.py"
CHECKER = HERE / "check_targets_2319.py"

# The only two real files this step may read for content: the frozen receipts.
RECEIPTS = [
    REPO / "results" / "fixsize_2041_20261128" / "STAGE0.json",
    REPO / "results" / "windowimply_2013_20261128" / "STAGE0.json",
]
# Named in the manifest, never opened: only its manifest row is compared.
BODY_NAME_ONLY = "data/raw/ngraham_trigrams.csv"

def git_hash_object(path: Path) -> str:
    out = subprocess.run(["git", "hash-object", str(path)], cwd=REPO,
                         capture_output=True, text=True, check=True)
    return out.stdout.strip()

def file_sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with open(path, "rb") as handle:
        for chunk in iter(lambda: handle.read(1 << 16), b""):
            digest.update(chunk)
    return digest.hexdigest()

def read_manifest() -> dict[str, dict[str, str]]:
    rows: dict[str, dict[str, str]] = {}
    with open(MANIFEST, "r", encoding="utf-8") as handle:
        header = handle.readline().rstrip("\n").split("\t")
        for line in handle:
            parts = line.rstrip("\n").split("\t")
            if len(parts) != len(header):
                continue
            row = dict(zip(header, parts))
            rows[row["path"]] = row
    return rows

def run(cmd: list[str]) -> subprocess.CompletedProcess:
    return subprocess.run(cmd, cwd=REPO, capture_output=True, text=True)

def main() -> int:
    rows: list[tuple[str, str, str, str]] = []

    # ---- 1. pin check ------------------------------------------------------
    manifest = read_manifest()
    for path in RECEIPTS:
        rel = path.relative_to(REPO).as_posix()
        row = manifest.get(rel)
        if row is None:
            rows.append(("pin_" + path.parent.name, "absent", "absent from manifest", "FAIL"))
            continue
        observed = git_hash_object(path)
        verdict = "PASS" if observed == row["sha_pack"] else "FAIL"
        rows.append((f"pin_{path.parent.name}", row["sha_pack"][:12],
                     observed[:12], verdict))
    body_row = manifest.get(BODY_NAME_ONLY)
    rows.append(("manifest_row_body_file",
                 "present" if body_row else "absent",
                 "not opened, not hashed" if body_row else "absent from manifest",
                 "PASS" if body_row else "FAIL"))

    before = {p.name: file_sha256(p) for p in RECEIPTS}

    # ---- 2. stop rule ------------------------------------------------------
    table = GEN / "stop_full.tsv"
    replay = run([sys.executable, str(PROGRAM),
                  "--bodies", str(HERE / "planted" / "bodies_wide.csv"),
                  "--bodies-format", "csv",
                  "--csv-id-col", "0", "--csv-name-col", "1",
                  "--csv-value-cols", "2:", "--csv-skip-rows", "1",
                  "--windows", str(RECEIPTS[0]), "--windows-key", "windows",
                  "--removals", str(RECEIPTS[1]), "--removals-key", "extra_removals",
                  "--base-mode", "extend", "--out", str(table)])
    count = ""
    for line in replay.stdout.splitlines():
        if line.startswith("surviving_pairs\t"):
            count = line.split("\t")[1]
    rows.append(("stop_replay_exit", "0", str(replay.returncode),
                 "PASS" if replay.returncode == 0 else "FAIL"))

    checker_cmd = [sys.executable, str(CHECKER),
                   "--pairs", str(table),
                   "--target-a", str(RECEIPTS[0]), "--target-a-key", "unique_pairs",
                   "--target-b", str(RECEIPTS[1]), "--target-b-key", "unique_aligned_pairs"]
    full = run(checker_cmd)
    rows.append(("stop_full_table", "accepted", f"exit={full.returncode}",
                 "PASS" if full.returncode == 0 else "FAIL"))

    short = GEN / "stop_short.tsv"
    lines = table.read_text(encoding="utf-8").splitlines(keepends=True)
    short.write_text("".join(lines[:-1]), encoding="utf-8", newline="\n")
    rows.append(("stop_short_rows", str(max(0, len(lines) - 2)), str(len(lines) - 2),
                 "INFO"))
    partial = run([
        sys.executable, str(CHECKER),
        "--pairs", str(short),
        "--target-a", str(RECEIPTS[0]), "--target-a-key", "unique_pairs",
        "--target-b", str(RECEIPTS[1]), "--target-b-key", "unique_aligned_pairs"])
    message = (partial.stdout + partial.stderr).strip().splitlines()
    named = any("TARGET ERROR" in line for line in message)
    rows.append(("stop_short_table", "exit 2, error names target",
                 f"exit={partial.returncode} named_error={named}",
                 "PASS" if partial.returncode == 2 and named else "FAIL"))

    after = {p.name: file_sha256(p) for p in RECEIPTS}
    rows.append(("stop_receipts_unchanged", "unchanged",
                 "unchanged" if before == after else "CHANGED",
                 "PASS" if before == after else "FAIL"))

    # Keep the exact stop message with the table for the record.
    (GEN / "stop_short_message.txt").write_text(
        "\n".join(message) + "\n", encoding="utf-8")

    out = HERE / "pins_2319.tsv"
    with open(out, "w", encoding="utf-8", newline="\n") as handle:
        handle.write("check\texpected\tobserved\tverdict\n")
        for row in rows:
            handle.write("\t".join(row) + "\n")
    for row in rows:
        print("\t".join(row))
    failed = [r for r in rows if r[3] == "FAIL"]
    print(f"checks\t{len(rows)}\tfailed\t{len(failed)}")
    return 1 if failed else 0

if __name__ == "__main__":
    sys.exit(main())
