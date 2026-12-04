"""Run the W243 controls and endpoint-preserving whole-trigram screen."""

import argparse
import importlib.util
import json
import random
import re
import sys
from itertools import combinations
from pathlib import Path
from time import perf_counter

import qualify
import replay
import screen

ROOT = Path(__file__).resolve().parents[3]
ATLAS = ROOT / "notes/EYE_PASSAGE_CONTEXT_ATLAS_20261029.md"
REPORT = ROOT / "notes/work/WORK_W243.md"
OUTPUT = ROOT / "results/work/W243"
W021_PATH = ROOT / "scripts/work/W021/walk.py"
SOURCE_NAMES = ("screen.py", "replay.py", "qualify.py", "run.py")
SEED = 202612042432
REPLICATES = 399
CAP = 10_000
WIDTH = 12

module_spec = importlib.util.spec_from_file_location("w021", W021_PATH)
w021 = importlib.util.module_from_spec(module_spec)
module_spec.loader.exec_module(w021)

PANELS = w021.PANELS
ARMS = screen.ARMS


def digest(path):
    return w021.sha256(path.read_bytes())


def commitments():
    protocol = REPORT.read_bytes().split(b"## Test as fixed before running\n", 1)[1]
    protocol = protocol.split(b"## What was run\n", 1)[0]
    paths = [Path(__file__).with_name(name) for name in SOURCE_NAMES] + [W021_PATH]
    return {"protocol_sha256": w021.sha256(protocol),
            "source_sha256": {str(path.relative_to(ROOT)): digest(path) for path in paths}}


def save(name, value):
    path = OUTPUT / name
    with path.open("x", encoding="utf-8") as handle:
        json.dump(value, handle, separators=(",", ":"), sort_keys=True)
        handle.write("\n")


def atlas_intervals(text):
    table = text.split("## Passage table\n", 1)[1].split("## Context termination table", 1)[0]
    rows = re.findall(r"^\| P(\d{2}) \| ([EW]\d) \[(\d+),(\d+)\) / ([EW]\d) "
                      r"\[(\d+),(\d+)\) \| (-?\d+) \| (\d+) \|", table, re.MULTILINE)
    assert [int(row[0]) for row in rows] == list(range(1, 19))
    atlas = {panel: [(0, 24)] for panel in PANELS}
    for _, left, ls, le, right, rs, re_, offset, length in rows:
        a, b, c, d = map(int, (ls, le, rs, re_))
        assert b - a == d - c == int(length) and c - a == int(offset)
        atlas[left].append((a, b))
        atlas[right].append((c, d))
    return [atlas[panel] for panel in PANELS]


def runs_of(cells):
    if not cells:
        return ()
    runs = []
    first = previous = cells[0]
    for current in cells[1:]:
        if current != previous + 1:
            runs.append((first, previous + 1))
            first = current
        previous = current
    runs.append((first, previous + 1))
    return tuple(runs)


def starts_of(runs, width):
    return [tuple(i for start, stop in panel for i in range(3 * start, 3 * stop - width + 1))
            for panel in runs]


def load():
    bodies, hashes = w021.load_bodies()
    atlas_bytes = ATLAS.read_bytes()
    source_mask = w021.MASK_NOTE.read_bytes()
    atlas = atlas_intervals(atlas_bytes.decode())
    original = w021.copy_intervals(source_mask)
    free = [w021.unmasked_cells(len(body), bounds) for body, bounds in zip(bodies, atlas)]
    assert free == [w021.unmasked_cells(len(body), bounds) for body, bounds in zip(bodies, original)]
    runs = [runs_of(cells) for cells in free]
    assert starts_of(runs, WIDTH) == [w021.eligible_starts(cells) for cells in free]
    assert all(legal(body) for body in bodies)
    hashes.update({str(path.relative_to(ROOT)): w021.sha256(data)
                   for path, data in ((ATLAS, atlas_bytes), (w021.MASK_NOTE, source_mask))})
    return bodies, atlas, runs, hashes


def legal(trigrams):
    return all(left != right for left, right in zip(trigrams, trigrams[1:]))


class ShuffleCap(RuntimeError):
    pass


def shuffle_runs(bodies, runs, rng):
    packet = []
    diagnostics = []
    for panel, (body, panel_runs) in enumerate(zip(bodies, runs)):
        shuffled = list(body)
        for start, stop in panel_runs:
            observed = body[start:stop]
            if len(observed) <= 3:
                diagnostics.append((0, 0))
                continue
            middle = list(observed[1:-1])
            for proposal in range(1, CAP + 1):
                rng.shuffle(middle)
                trial = [observed[0], *middle, observed[-1]]
                if legal(trial):
                    break
            else:
                raise ShuffleCap(f"{PANELS[panel]} [{start},{stop}) exhausted {CAP} proposals")
            # Shuffling the previous permutation is still uniform at each proposal.
            shuffled[start:stop] = trial
            moved = sum(old != new for old, new in zip(observed, trial))
            assert sorted(trial) == sorted(observed)
            diagnostics.append((proposal, moved))
        assert legal(shuffled)
        packet.append(tuple(shuffled))
    return packet, diagnostics


def check_shuffle(bodies, permuted, runs):
    """Check that the null preserves boundaries, multisets and no doubles."""
    for before, after, panel_runs in zip(bodies, permuted, runs):
        assert len(before) == len(after)
        covered = set()
        for start, end in panel_runs:
            assert before[start] == after[start] and before[end - 1] == after[end - 1]
            assert sorted(before[start:end]) == sorted(after[start:end])
            covered.update(range(start, end))
        assert all(before[i] == after[i] for i in range(len(before)) if i not in covered)
        assert not any(left == right for left, right in zip(after, after[1:]))


def score(bodies, starts, width, independent=True):
    tapes = ["".join(body) for body in bodies]
    scored = {}
    for arm in ARMS:
        scored[arm] = screen.scan(tapes, starts, width, arm)
        if independent:
            assert scored[arm] == replay.scan(tapes, starts, width, arm)
    return scored


def named_pairs(pairs):
    return [[PANELS[left], PANELS[right]] for left, right in sorted(pairs)]


def serialize(scored):
    pairs = {arm: screen.panel_pairs(row[0]) for arm, row in scored.items()}
    return {arm: {
                "panel_pairs": named_pairs(pairs[arm]),
                "repair_count": len(scored[arm][0]),
                "start_pair_count": len({tuple(sorted(((hit.edited_panel, hit.edited_start),
                                                       (hit.target_panel, hit.target_start))))
                                         for hit in scored[arm][0]}),
                "exact_start_pair_count": len(scored[arm][1]),
                "delta": len(pairs[arm]) - len(pairs["fixed"]),
                "specific_disjoint_pairs": named_pairs(screen.disjoint_pairs(pairs[arm] - pairs["fixed"])),
            } for arm in ARMS}


def max_delta(serialized):
    return max(serialized[arm]["delta"] for arm in ARMS[1:])


def literal_receipt(bodies, scored, starts, width):
    tapes = ["".join(body) for body in bodies]
    records = {}
    for arm, (repairs, exact, traces) in scored.items():
        assert traces == [replay.literal_rewrite(tape, arm) for tape in tapes]
        if width == WIDTH:
            assert traces == [w021.walk(tape, arm) for tape in tapes]
            w021_exact = w021.matches(traces, starts)
            assert exact == [(lp, ls, rp, rs, steps) for (lp, ls), (rp, rs), steps in w021_exact]
        records[arm] = [
            {"edited_panel": PANELS[hit.edited_panel], "edited_start": hit.edited_start,
             "target_panel": PANELS[hit.target_panel], "target_start": hit.target_start,
             "relative_edit": hit.position, "replacement": hit.replacement,
             **replay.verify_repair(tapes, width, arm, hit)}
            for hit in repairs]
    return records


def qualification():
    start = perf_counter()
    report = {**commitments(), **qualify.run()}
    report["elapsed_seconds"] = perf_counter() - start
    save("qualification.json", report)
    print(json.dumps({key: report[key] for key in
                      ("positive_detected", "negative_detected", "passed", "elapsed_seconds")}))


def primary():
    start = perf_counter()
    committed = commitments()
    qualification_receipt = json.loads((OUTPUT / "qualification.json").read_text())
    assert qualification_receipt["passed"]
    assert all(qualification_receipt[key] == value for key, value in committed.items())
    bodies, mask, runs, hashes = load()
    starts = starts_of(runs, WIDTH)
    eye = score(bodies, starts, WIDTH)
    eye_scores = serialize(eye)
    eye_replay = literal_receipt(bodies, eye, starts, WIDTH)
    rng = random.Random(SEED)

    nulls = []
    cap = None
    for _ in range(REPLICATES):
        try:
            shuffled, diagnostics = shuffle_runs(bodies, runs, rng)
        except ShuffleCap as error:
            cap = str(error)
            break
        check_shuffle(bodies, shuffled, runs)
        null_score = serialize(score(shuffled, starts, WIDTH))
        nulls.append({"scores": null_score, "shuffle": diagnostics})

    maxima = [max_delta(row["scores"]) for row in nulls]
    tails = {}
    leads = []
    if not cap:
        for arm in ARMS[1:]:
            delta = eye_scores[arm]["delta"]
            at_least = sum(null >= delta for null in maxima)
            tail = (1 + at_least) / (1 + REPLICATES)
            tails[arm] = {"exceedances": at_least, "inclusive_tail": tail}
            if delta > 0 and tail <= .05 and len(eye_scores[arm]["specific_disjoint_pairs"]) >= 2:
                leads.append(arm)
    verdict = "UNCLEAR" if cap else ("SIGNAL" if leads else "NOTHING")
    packet = {
        **committed, "verdict": verdict, "leads": leads, "null_cap": cap,
        "input_sha256": hashes, "python": sys.version.split()[0], "width": WIDTH,
        "seed": SEED, "runs": runs, "mask": mask, "panels": PANELS,
        "lengths": list(map(len, bodies)), "starts": list(map(len, starts)),
        "nonempty_panel_pairs": sum(bool(a) and bool(b) for a, b in combinations(starts, 2)),
        "cross_panel_start_pairs": sum(len(a) * len(b) for a, b in combinations(starts, 2)),
        "eye_scores": eye_scores, "eye_replay": eye_replay, "tails": tails, "nulls": nulls,
        "elapsed_seconds": perf_counter() - start,
    }
    save("primary.json", packet)
    print(json.dumps({key: packet[key] for key in
                      ("verdict", "eye_scores", "tails", "elapsed_seconds")}), flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("qualify", "primary"))
    args = parser.parse_args()
    {"qualify": qualification, "primary": primary}[args.stage]()
