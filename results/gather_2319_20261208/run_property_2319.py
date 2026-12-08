#!/usr/bin/env python3
"""Randomised differential test for pairreplay.py (all inputs invented).

Each trial builds invented bodies, invented windows and an invented removal
ledger from a seeded RNG, computes the surviving set with an oracle that uses a
different data structure from the program (coordinate -> set of windows that
still carry it, instead of one set of coordinates per window), then runs the
program as a subprocess and compares the TSV it writes, column by column.

Valid trials must agree exactly on the surviving coordinates and on the labels.
Invalid trials must exit 2, name the offending entry, and print no table.

Nothing here reads a puzzle file: every body, window and ledger is generated.
"""
from __future__ import annotations

import json
import os
import random
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
GEN = HERE / "generated" / "property"
PROGRAM = Path(os.environ.get("PAIRREPLAY", HERE / "pairreplay.py"))
ALPHABET = [f"a{i}" for i in range(1, 12)]


# ---------------------------------------------------------------- the oracle
class Oracle:
    """Coordinates are keyed to the windows that still carry them."""

    def __init__(self, windows):
        self.holders: dict[tuple[int, int, int, int], set[int]] = {}
        for wid, (a, sa, b, sb, w) in windows.items():
            for d in range(w):
                self.holders.setdefault((a, sa + d, b, sb + d), set()).add(wid)

    def present(self, wid, pair):
        return pair in self.holders and wid in self.holders[pair]

    def remove(self, wid, pair):
        self.holders[pair].discard(wid)
        if not self.holders[pair]:
            del self.holders[pair]

    def live(self):
        return set(self.holders)

    def coords_of(self, wid, windows):
        a, sa, b, sb, w = windows[wid]
        return [(a, sa + d, b, sb + d) for d in range(w)]


def apply_entry(oracle, windows, groups, declared):
    before = oracle.live()
    for wid, pairs in groups:
        for pair in pairs:
            oracle.remove(wid, pair)
    lost = before - oracle.live()
    return lost == set(declared), lost


# --------------------------------------------------------------- generation
def make_bodies(rng, n):
    bodies = []
    for _ in range(n):
        length = rng.randint(6, 18)
        bodies.append([rng.choice(ALPHABET) for _ in range(length)])
    return bodies


def make_spans(rng, bodies, count):
    spans = []
    order = list(range(len(bodies)))
    for _ in range(count):
        rng.shuffle(order)
        a, b = order[0], order[1]
        width = rng.randint(1, min(len(bodies[a]), len(bodies[b])))
        sa = rng.randint(0, len(bodies[a]) - width)
        sb = rng.randint(0, len(bodies[b]) - width)
        spans.append((a, sa, b, sb, width))
    # deterministic window ids 1..count
    return {i + 1: s for i, s in enumerate(spans)}


def valid_trial(rng, mode):
    bodies = make_bodies(rng, rng.randint(2, 4))
    base = make_spans(rng, bodies, rng.randint(1, 4))

    if mode == "given":
        stored = dict(base)
        prelisted = {}
    else:
        stored, prelisted = {}, {}
        for wid, (a, sa, b, sb, w) in base.items():
            k = rng.randint(0, max(0, (w - 1) // 2))
            stored[wid] = (a, sa + k, b, sb + k, w - 2 * k)
            drop = [(a, sa + d, b, sb + d) for d in range(k)]
            drop += [(a, sa + w - 1 - d, b, sb + w - 1 - d) for d in range(k)]
            prelisted[wid] = drop

    oracle = Oracle(base)
    entries = []

    def record(kind, wid, pairs):
        before = oracle.live()
        for pair in pairs:
            oracle.remove(wid, pair)
        lost = before - oracle.live()
        entries.append({
            "kind": kind,
            "removed_occurrences": [{"window": wid, "pairs": [list(p) for p in pairs]}] if pairs else [],
            "lost_unique_pairs": [list(p) for p in sorted(lost)],
        })

    # extend mode: every window first drops its equal-margin pairs, in order
    if mode == "extend":
        for wid in sorted(base):
            record("margin trim", wid, prelisted[wid])

    for _ in range(rng.randint(0, 3)):
        wid = rng.choice(sorted(base))
        live_here = [p for p in oracle.coords_of(wid, base) if oracle.present(wid, p)]
        if not live_here:
            continue
        take = rng.sample(live_here, rng.randint(1, len(live_here)))
        record("generated removal", wid, take)

    return bodies, stored, entries, oracle.live()


def invalid_trial(rng, kind):
    bodies = make_bodies(rng, rng.randint(2, 3))
    base = make_spans(rng, bodies, rng.randint(1, 3))
    oracle = Oracle(base)
    wid = sorted(base)[0]
    here = oracle.coords_of(wid, base)

    if kind == "declared-loss-wrong":
        # remove a coordinate that only this window carries, then declare nothing
        unique = [p for p in here if len(oracle.holders[p]) == 1]
        pair = unique[0]
        entry = {"kind": kind, "removed_occurrences": [{"window": wid, "pairs": [list(pair)]}],
                 "lost_unique_pairs": []}
    elif kind == "absent-pair":
        a, sa, b, sb, w = base[wid]
        cand = (a, sa + w, b, sb + w)
        if cand[1] >= len(bodies[a]):
            cand = (a, sa - 1, b, sb - 1)
        entry = {"kind": kind, "removed_occurrences": [{"window": wid, "pairs": [list(cand)]}],
                 "lost_unique_pairs": []}
    elif kind == "undeclared-extra-loss":
        pair = here[0]
        second = here[1] if len(here) > 1 else here[0]
        entry = {"kind": kind,
                 "removed_occurrences": [{"window": wid, "pairs": [list(pair), list(second)]}],
                 "lost_unique_pairs": [list(pair)]}
    elif kind == "mis-grouped":
        # list the pair under a window id that does not exist, order shuffled
        pair = here[0]
        entry = {"kind": kind, "removed_occurrences": [{"window": wid + 99, "pairs": [list(pair)]}],
                 "lost_unique_pairs": []}
    else:
        raise ValueError(kind)
    return bodies, base, [entry]


# -------------------------------------------------------------------- wiring
def write_case(tag, bodies, spans, entries):
    case = GEN / tag
    case.mkdir(parents=True, exist_ok=True)
    body_path = case / "bodies.tsv"
    body_path.write_text(
        "".join(f"body{i}\t{' '.join(labels)}\n" for i, labels in enumerate(bodies)),
        encoding="utf-8",
    )
    win_path = case / "windows.json"
    win_path.write_text(json.dumps([
        {"window": wid, "bodies": [s[0], s[2]], "starts": [s[1], s[3]], "width": s[4],
         "name": f"window {wid}"}
        for wid, s in sorted(spans.items())
    ], indent=1), encoding="utf-8")
    rem_path = case / "removals.json"
    clean = [{k: v for k, v in e.items() if not k.startswith("_")} for e in entries]
    rem_path.write_text(json.dumps(clean, indent=1), encoding="utf-8")
    return body_path, win_path, rem_path


def run_case(tag, bodies, spans, entries, mode):
    body_path, win_path, rem_path = write_case(tag, bodies, spans, entries)
    out = GEN / tag / "out.tsv"
    if out.exists():
        out.unlink()
    proc = subprocess.run(
        [sys.executable, str(PROGRAM),
         "--bodies", str(body_path), "--bodies-format", "tsv",
         "--windows", str(win_path), "--removals", str(rem_path),
         "--base-mode", mode, "--out", str(out)],
        capture_output=True, text=True,
    )
    return proc, out


def parse_out(path):
    rows = path.read_text(encoding="utf-8").splitlines()
    header = rows[0].split("\t")
    if header != ["body_a", "name_a", "pos_a", "body_b", "name_b", "pos_b", "label_a", "label_b"]:
        raise AssertionError(f"unexpected header {header}")
    seen, labels_ok = set(), True
    for line in rows[1:]:
        f = line.split("\t")
        coord = (int(f[0]), int(f[2]), int(f[3]), int(f[5]))
        seen.add(coord)
        yield coord, f


def main() -> int:
    GEN.mkdir(parents=True, exist_ok=True)
    rows = [("case", "mode", "windows", "entries", "expected", "observed", "verdict", "detail")]
    passed = failed = 0
    rng = random.Random(2319)

    trials = [("given", i) for i in range(60)] + [("extend", i) for i in range(60)]
    for mode, i in trials:
        tag = f"valid_{mode}_{i:03d}"
        bodies, spans, entries, expected = valid_trial(rng, mode)
        proc, out = run_case(tag, bodies, spans, entries, mode)
        detail = ""
        ok = proc.returncode == 0
        if ok:
            rows_out = list(parse_out(out))
            got = {c for c, _ in rows_out}
            ok = got == expected
            labels_bad = 0
            for (a, pa, b, pb), f in rows_out:
                if f[6] != bodies[a][pa] or f[7] != bodies[b][pb]:
                    labels_bad += 1
            ok = ok and labels_bad == 0
            detail = f"labels_bad={labels_bad} symdiff={len(got ^ expected)}"
        else:
            detail = proc.stderr.strip().splitlines()[-1][:120]
        rows.append((tag, mode, len(spans), len(entries), len(expected),
                     len(expected) if proc.returncode == 0 and out.exists() else "exit2",
                     "PASS" if ok else "FAIL", detail))
        passed += ok
        failed += not ok

    kinds = ["declared-loss-wrong", "absent-pair", "undeclared-extra-loss", "mis-grouped"]
    for kind in kinds:
        for i in range(10):
            tag = f"invalid_{kind}_{i:02d}"
            bodies, spans, entries = invalid_trial(rng, kind)
            proc, out = run_case(tag, bodies, spans, entries, "given")
            refused = (proc.returncode == 2 and "REPLAY ERROR" in proc.stderr
                       and "entry 1" in proc.stderr and not out.exists())
            ok = refused
            rows.append((tag, "given", len(spans), 1, "exit 2",
                         f"exit {proc.returncode}", "PASS" if ok else "FAIL",
                         proc.stderr.strip().splitlines()[-1][:110] if proc.stderr else "no stderr"))
            passed += ok
            failed += not ok

    table = HERE / "controls_property_2319.tsv"
    table.write_text("\n".join("\t".join(str(c) for c in r) for r in rows) + "\n", encoding="utf-8")
    print(f"cases\t{len(rows) - 1}")
    print(f"pass\t{passed}")
    print(f"fail\t{failed}")
    print("verdict\t" + ("PASS" if failed == 0 else "FAIL"))
    return 0 if failed == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
