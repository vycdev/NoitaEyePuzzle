"""Score the fixed nine-body messenger resumption test and its clock null."""

import hashlib
import json
import random
from collections import Counter, defaultdict
from itertools import chain, combinations
from pathlib import Path
from time import perf_counter

from scripts.work.W036.screen import corpus, has_double, opening_depths


ROOT = Path(__file__).resolve().parents[3]
NOTE = ROOT / "notes/work/WORK_W069.md"
RESULTS = ROOT / "results/work/W069"
STARTS = range(5, 16)
EARLY = range(5)
WIDTH = 6
SHUFFLED = range(1, 21)
NULL_DRAWS = 399
NULL_SEED = 20261203169
PROPOSAL_CAP = 20_000


def index_windows(body, starts, width):
    windows = defaultdict(list)
    for start in starts:
        windows[body[start:start + width]].append(start)
    return windows


def scan(bodies):
    windows = [index_windows(body, STARTS, WIDTH) for body in bodies]
    common = set.intersection(*(set(index) for index in windows))
    early = {body[start:start + WIDTH] for body in bodies for start in EARLY}
    witnesses = {}
    if len({body[0] for body in bodies}) == 1:
        for clause in common - early:
            placements = tuple(tuple(index[clause]) for index in windows)
            if len(set(chain.from_iterable(placements))) >= 2:
                witnesses[clause] = placements
    return common, witnesses


def replay(bodies):
    """Use explicit coordinate comparisons from each anchor-body candidate."""
    common = set()
    witnesses = {}
    anchor_body = bodies[0]
    anchor_shared = all(body[0] == anchor_body[0] for body in bodies)
    for origin in STARTS:
        def matches(body, start):
            return all(anchor_body[origin + offset] == body[start + offset]
                       for offset in range(WIDTH))

        placements = tuple(tuple(start for start in STARTS if matches(body, start))
                           for body in bodies)
        if not all(placements):
            continue
        clause = tuple(anchor_body[origin + offset] for offset in range(WIDTH))
        common.add(clause)
        if not anchor_shared or any(matches(body, start) for body in bodies for start in EARLY):
            continue
        if any(start != placements[0][0] for other in placements[1:] for start in other):
            witnesses[clause] = placements
        elif len(placements[0]) > 1:
            witnesses[clause] = placements
    return common, witnesses


def checked_scan(bodies, independent_bodies=None):
    common, witnesses = scan(bodies)
    assert (common, witnesses) == replay(bodies if independent_bodies is None else independent_bodies)
    return {
        "common_before_filters": sorted(common),
        "qualifying_count": len(witnesses),
        "witnesses": [{"clause": clause, "starts": witnesses[clause]} for clause in sorted(witnesses)],
    }


def replace(body, start, clause):
    return body[:start] + clause + body[start + len(clause):]


def controls():
    clause = (70, 21, 50, 21, 61, 73)
    starts = (5, 6, 7, 8, 9, 10, 12, 14, 15)
    base = tuple((66,) + tuple(1 + (3 * i + 2 * t) % 17 for t in range(1, 25))
                 for i in range(len(starts)))
    plant = tuple(replace(body, start, clause) for body, start in zip(base, starts))
    aligned = tuple(replace(body, 12, clause) for body in base)
    packets = {
        "plant": plant,
        "single_corruption": plant[:-1] + (replace(plant[-1], starts[-1] + 2, (82,)),),
        "aligned_only": aligned,
        "early_in_one_body": plant[:-1] + (replace(plant[-1], 1, clause),),
        "different_anchor": plant[:-1] + (replace(plant[-1], 0, (67,)),),
        "aligned_and_shifted": (replace(aligned[0], 5, clause),) + aligned[1:],
    }
    for packet in packets.values():
        assert all(not has_double((100 + i,) + body) for i, body in enumerate(packet))
    results = {name: checked_scan(packet) for name, packet in packets.items()}
    assert results["plant"]["witnesses"] == [{"clause": clause, "starts": tuple((s,) for s in starts)}]
    assert results["aligned_and_shifted"]["witnesses"] == [
        {"clause": clause, "starts": ((5, 12),) + ((12,),) * 8}
    ]
    assert all(results[name]["qualifying_count"] == 0 for name in (
        "single_corruption", "aligned_only", "early_in_one_body", "different_anchor"))
    return results


def column_pairs(rows, clocks):
    return tuple(tuple(left[t + 1] == right[t + 1] for left, right in combinations(rows, 2))
                 for t in clocks)


def clock_null(rows, labels, clocks, rng, draws, cap):
    depths = opening_depths(rows)
    equality = column_pairs(rows, clocks)
    left = clocks.start + 1
    right = clocks.stop + 1
    accepted = 0
    for proposal in range(1, cap + 1):
        mappings = [dict(zip(labels, rng.sample(labels, len(labels)))) for _ in clocks]
        shuffled = tuple(row[:left] + tuple(mapping[symbol] for mapping, symbol in
                                           zip(mappings, row[left:right])) + row[right:]
                         for row in rows)
        if any(has_double(row[left - 1:right + 1]) for row in shuffled):
            continue
        assert opening_depths(shuffled) == depths
        assert column_pairs(shuffled, clocks) == equality
        assert all(row[:left] == null[:left] and row[right:] == null[right:]
                   for row, null in zip(rows, shuffled))
        yield proposal, shuffled
        accepted += 1
        if accepted == draws:
            return


def contract_digest(heading):
    protocol = NOTE.read_text(encoding="utf-8").split(f"## {heading}\n", 1)[1]
    protocol = protocol.split("\n## ", 1)[0].strip()
    return hashlib.sha256(protocol.encode()).hexdigest()


def write_receipt(filename, receipt):
    RESULTS.mkdir(parents=True, exist_ok=True)
    (RESULTS / filename).write_text(json.dumps(receipt, indent=2) + "\n", encoding="utf-8")


def main():
    started = perf_counter()
    protocol = contract_digest("Test as fixed before running")
    control_results = controls()
    rows, json_rows = corpus()
    labels = sorted(set(chain.from_iterable(rows)))
    assert len(labels) == 83 and all(not has_double(row) for row in rows)
    bodies = tuple(row[1:] for row in rows)
    eye = checked_scan(bodies, tuple(row[1:] for row in json_rows))
    eye["anchor"] = [body[0] for body in bodies]
    eye["body_lengths"] = list(map(len, bodies))
    eye["opening_depth_histogram"] = dict(sorted(Counter(opening_depths(rows)).items()))

    scores = []
    proposal = 0
    for proposal, packet in clock_null(rows, labels, SHUFFLED, random.Random(NULL_SEED),
                                       NULL_DRAWS, PROPOSAL_CAP):
        scores.append(checked_scan(tuple(row[1:] for row in packet))["qualifying_count"])
    complete = len(scores) == NULL_DRAWS
    extreme = sum(count >= eye["qualifying_count"] for count in scores)
    null = {"seed": NULL_SEED, "planned_draws": NULL_DRAWS, "proposal_cap": PROPOSAL_CAP,
            "accepted": len(scores), "proposals": proposal if complete else PROPOSAL_CAP,
            "histogram": dict(Counter(scores)), "scores": scores, "at_least_eye": extreme,
            "inclusive_tail": (1 + extreme) / (1 + NULL_DRAWS) if complete else None}
    receipt = {"contract_sha256": protocol, "eye": eye, "controls": control_results, "null": null,
               "settings": {"starts_inclusive": [STARTS.start, STARTS.stop - 1], "width": WIDTH,
                            "early_half_open": [EARLY.start, EARLY.stop], "bodies": len(bodies),
                            "shuffled_half_open": [SHUFFLED.start, SHUFFLED.stop],
                            "windows": len(bodies) * len(STARTS),
                            "mixed_start_vectors": len(STARTS) ** len(bodies) - len(STARTS)},
               "runtime_seconds": perf_counter() - started}
    write_receipt("screen.json", receipt)
    print(json.dumps({"eye": eye, "null_accepted": len(scores), "proposals": null["proposals"],
                      "tail": null["inclusive_tail"], "seconds": receipt["runtime_seconds"]}))


if __name__ == "__main__":
    main()
