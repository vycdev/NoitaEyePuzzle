"""Register literal alias-aligned copies from labels reserved for that purpose."""

import argparse
from collections import Counter, defaultdict
from hashlib import sha256
from itertools import combinations, zip_longest
import json
from pathlib import Path
import random
from time import perf_counter

from primary import BULK, CLOCK_ARM, KEYS, NOTE, OUT, context, digest, rows, utc, write, write_row
from phase import LENGTHS, SPLIT, positions
from expanded import ALIASES, ARMS, forge
from conditional import evaluate_packet, tags
from native_null import replay_native


PREFIX = "W151|sentinels|"
SENTINELS = {2: tuple(range(0, 17, 2)), 3: tuple(t for t in range(17) if t not in (3, 7, 11, 15))}
MODES = tuple((density, locations) for density in SENTINELS for locations in ("geometry", "coarse"))
BUDGET = 1200


def usable(cells, b, t, length, late):
    return all(x in cells[b] for x in range(t, t + length)) and (t >= SPLIT if late else t + length <= SPLIT)


def candidates(cells, metadata):
    cells = tuple(map(set, cells))
    if metadata is None:
        return tuple((b, t, length) for b, row in enumerate(cells) for t in sorted(row)
                     for length in range(4, 17) if usable(cells, b, t, length, t >= SPLIT))
    return tuple(sorted({(b, t, length) for b, late, length, bucket, span in metadata
                         for t in range(bucket, bucket + span) if usable(cells, b, t, length, late)}))


def expand(tracts):
    return {(b, x) for b, t, length in tracts for x in range(max(0, t - 1), min(LENGTHS[b], t + length + 1))}


def register(packet, eligible, candidates, density):
    sentinel = SENTINELS[density]
    groups = defaultdict(list)
    for b, t, length in candidates:
        signature = tuple(packet[b][u] for u in range(t, t + length) if u % 17 in sentinel)
        assert len(signature) >= density
        groups[length, t % 17, signature].append((b, t, length))
    tracts = set()
    for same in groups.values():
        for left, right in combinations(same, 2):
            b, t, length = left
            c, u, _ = right
            if b != c or t + length < u or u + length < t:
                tracts.add(left)
                tracts.add(right)
    protected = expand(tracts)
    reserved = {(b, t) for b, row in enumerate(eligible) for t in row if t % 17 in sentinel}
    return protected, reserved, len(tracts)


def literal_registry(packet, eligible, metadata, full, density):
    sentinel = SENTINELS[density]
    candidate = full if metadata is None else candidates(eligible, metadata)
    scoring = defaultdict(list)
    for interval in candidate:
        scoring[interval[2], interval[1] % 17].append(interval)
    result = set()
    matches = set()
    for group in scoring.values():
        for (i, start, n), (j, other, _) in combinations(group, 2):
            if i == j and not abs(start - other) > n:
                continue
            mismatch = False
            for k in range(n):
                if (start + k) % 17 in sentinel and packet[i][start + k] != packet[j][other + k]:
                    mismatch = True
                    break
            if not mismatch:
                matches.add((i, start, n))
                matches.add((j, other, n))
                for b, a in ((i, start), (j, other)):
                    for t in range(LENGTHS[b]):
                        if a - 1 <= t <= a + n:
                            result.add((b, t))
    return result, len(matches)


def encoded(points):
    value = sum(1 << (sum(LENGTHS[:b]) + t) for b, t in points)
    return hex(value)


def protocol():
    s = NOTE.read_text().split("### Follow-up F", 1)[1].split("### Follow-up F results", 1)[0].split("## Limits", 1)[0]
    return sha256((s + "## Results\n\nPending.\n\n").encode()).hexdigest()


def generate():
    before, clock = utc(), perf_counter()
    _, sources, _, runs, proposals, _ = context()
    for density, reserved in SENTINELS.items():
        assert min(sum((t + k) % 17 in reserved for k in range(4)) for t in range(17)) == density
    done = 0
    with ((BULK / "sentinel_packets.jsonl").open("x") as packets,
          (BULK / "sentinel_metadata.jsonl").open("x") as metadata,
          (BULK / "sentinel_truth.jsonl").open("x") as truth):
        for alias in ALIASES:
            for index in range(KEYS):
                cases, extra = forge(index, alias, runs, proposals, sources, "sentinels", ARMS)
                order = list(ARMS)
                random.Random(f"{PREFIX}{alias}|{index}|order").shuffle(order)
                for arm in order:
                    case = sha256(f"{PREFIX}{alias}|{index}|{arm}".encode()).hexdigest()[:20]
                    write_row(packets, {"case": case, "packet": cases[arm]})
                    write_row(metadata, {"case": case, "coarse": tags(extra[arm], 5), "audit": index < 8})
                    oracle = encoded({point for donor in extra[arm] for point, _ in donor.cells()})
                    write_row(truth, {"case": case, "alias": alias, "index": index, "arm": arm, "donor_cells": oracle})
                    done += 1
    write(OUT / "sentinel_generation.json", {
        "start_utc": before, "end_utc": utc(), "duration": perf_counter() - clock, "expected": done,
        "protocol_sha256": protocol(),
        "sha256": {name: digest(BULK / f"sentinel_{name}.jsonl") for name in ("packets", "metadata", "truth")},
    })
    print(f"Generated {done} sentinel packets", flush=True)


def score():
    start, clock = utc(), perf_counter()
    _, _, _, runs, _, _ = context()
    eligible = positions(runs)
    full = candidates(eligible, None)
    reference = json.loads((OUT / "sentinel_generation.json").read_text())
    assert reference["protocol_sha256"] == protocol()
    assert all(digest(BULK / f"sentinel_{name}.jsonl") == reference["sha256"][name] for name in ("packets", "metadata"))
    source = rows(BULK / "sentinel_packets.jsonl")
    hints = rows(BULK / "sentinel_metadata.jsonl")
    completed = 0
    small_native = replay_native()
    checks = Counter()
    with (BULK / "sentinel_predictions.jsonl").open("x") as output:
        for record, meta in zip_longest(source, hints):
            if completed % len(ARMS) == 0 and perf_counter() - clock + reference["duration"] + 90 >= BUDGET:
                break
            key, packet = record["case"], record["packet"]
            assert key == meta["case"]
            shortlist = candidates(eligible, meta["coarse"])
            result = {}
            for density, provenance in MODES:
                label = f"{density}|{provenance}"
                universe = full if provenance == "geometry" else shortlist
                protected, fixed, registered = register(packet, eligible, universe, density)
                if meta["audit"]:
                    comparison = meta["coarse"] if provenance == "coarse" else None
                    assert (protected, registered) == literal_registry(packet, eligible, comparison, full, density)
                    hidden = [[glyph if t % 17 in SENTINELS[density] else 0 for t, glyph in enumerate(body)]
                              for body in packet]
                    assert (protected, fixed, registered) == register(hidden, eligible, universe, density)
                    checks[label] += 1
                score_cells = tuple(tuple(t for t in row if (b, t) not in protected and (b, t) not in fixed)
                                    for b, row in enumerate(eligible))
                try:
                    qualities = evaluate_packet(packet, score_cells, (), f"{PREFIX}{key}|{label}")
                except TimeoutError as error:
                    qualities = {"call": None, "unknown": str(error)}
                result[label] = dict(qualities, protected=encoded(protected), fixed=encoded(protected | fixed),
                                     registered_tracts=registered, legal_tracts=len(universe))
            write_row(output, {"case": key, "tests": result})
            completed += 1
            if completed % 40 == 0:
                print(f"Sentinel scoring and replay {completed}/{reference['expected']}", flush=True)
    write(OUT / "sentinel_seal.json", {
        "start_utc": start, "end_utc": utc(), "duration": perf_counter() - clock, "scored": completed,
        "script_sha256": digest(Path(__file__)), "predictions_sha256": digest(BULK / "sentinel_predictions.jsonl"),
        "literal_checks": dict(checks), "geometry_candidate_count": len(full),
        "interrupted_budget_seconds": 90, "native_replay": small_native,
    })


def evaluate():
    g = json.loads((OUT / "sentinel_generation.json").read_text())
    s = json.loads((OUT / "sentinel_seal.json").read_text())
    assert digest(BULK / "sentinel_predictions.jsonl") == s["predictions_sha256"]
    assert digest(BULK / "sentinel_truth.jsonl") == g["sha256"]["truth"]
    truth = {row["case"]: row for row in rows(BULK / "sentinel_truth.jsonl")}
    joined = []
    for row in rows(BULK / "sentinel_predictions.jsonl"):
        actual = truth[row["case"]]
        interesting = tuple(k for k in actual if k != "donor_cells")
        bits = int(actual["donor_cells"], 16)
        test = {}
        for label, outcome in row["tests"].items():
            protected = int(outcome["protected"], 16)
            fixed = int(outcome["fixed"], 16)
            if actual["arm"] not in ("neither", "relabelled"):
                assert bits & ~protected == 0
            test[label] = {"call": outcome["call"], "unknown": "unknown" in outcome,
                           "degenerate": outcome.get("degenerate", False),
                           "donor_cells": bin(bits).count("1"), "covered": bin(bits & fixed).count("1"),
                           "tracts": outcome["registered_tracts"], "total": outcome.get("total_eligible"),
                           "tails": [r["tail"] for r in outcome.get("references", {}).values()]}
        joined.append(dict({k: actual[k] for k in interesting}, tests=test))
    assert len(joined) == s["scored"]
    outputs = {}
    for alias in ALIASES:
        outputs[alias] = {}
        for density, provenance in MODES:
            label = f"{density}|{provenance}"
            summary = {}
            qualifies = True
            for arm in ARMS:
                group = [r["tests"][label] for r in joined if r["alias"] == alias and r["arm"] == arm]
                n = Counter(r["call"] for r in group)
                unknown = sum(r["unknown"] for r in group)
                qualifies &= len(group) == KEYS and not unknown and (
                    n[CLOCK_ARM[arm]] >= 30 if arm in CLOCK_ARM else n[None] >= 37)
                summary[arm] = {"calls": [n[17], n[34], n[None]], "unknown": unknown,
                                "fully_covered": sum(r["donor_cells"] == r["covered"] for r in group),
                                "no_pairs": sum(r["degenerate"] for r in group)}
            outputs[alias][label] = {"qualification": qualifies, "summary": summary}
            print(alias, label, outputs[alias][label], flush=True)
    write(OUT / "sentinel.json", {"summary": outputs, "rows": joined})


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("generate", "score", "evaluate"))
    {"generate": generate, "score": score, "evaluate": evaluate}[parser.parse_args().stage]()


if __name__ == "__main__":
    main()
