"""Exhaust all later literal starts with support in at least eight Eye bodies."""

import json
import random
from collections import Counter, defaultdict
from itertools import chain, combinations
from time import perf_counter

from scripts.corpus import NAMES, load, triangles
from scripts.work.W069.screen import (
    NULL_DRAWS,
    contract_digest,
    corpus,
    has_double,
    opening_depths,
    replace,
    write_receipt,
)


FIRST = 5
MIN_BODIES = 8
NULL_SEED = 20261203269
ROW_CAP = 256


def refine(bodies):
    """Keep every occurrence group whose literal prefix still spans eight bodies."""
    level = {b"": [(i, s) for i, body in enumerate(bodies) for s in range(FIRST, len(body))]}
    result = {}
    width = 0
    while level:
        next_level = {}
        for prefix, sites in level.items():
            extensions = defaultdict(list)
            for i, s in sites:
                if s + width < len(bodies[i]):
                    extensions[bodies[i][s + width]].append((i, s))
            for glyph, extended in extensions.items():
                if len({i for i, _ in extended}) < MIN_BODIES:
                    continue
                word = prefix + bytes((glyph,))
                next_level[word] = extended
                if len(word) >= 2:
                    result[word] = tuple(extended)
        level = next_level
        width += 1
    return result


def search_pivots(bodies):
    """Use native substring lookup, with a pivot set any eight bodies must meet."""
    result = {}
    absent = set()
    for pivot in bodies[:2]:
        for start in range(FIRST, len(pivot) - 1):
            for stop in range(start + 2, len(pivot) + 1):
                word = pivot[start:stop]
                if word in absent:
                    break
                if word in result:
                    continue
                sites = []
                support = 0
                for i, body in enumerate(bodies):
                    index = body.find(word, FIRST)
                    if index < 0:
                        continue
                    support += 1
                    while index >= 0:
                        sites.append((i, index))
                        index = body.find(word, index + 1)
                if support < MIN_BODIES:
                    absent.add(word)
                    break
                result[word] = tuple(sites)
    return result


def analyze(bodies, rebuilt=None):
    assert len({body[0] for body in bodies}) == 1
    raw = refine(bodies)
    other_bodies = bodies if rebuilt is None else rebuilt
    replayed = search_pivots(other_bodies)
    assert raw == replayed
    early = {body[start:start + width] for width in {len(word) for word in raw}
             for body in bodies for start in range(FIRST)}
    eligible = {word: sites for word, sites in raw.items()
                if word not in early and len({start for _, start in sites}) > 1}
    independent_eligible = {
        word for word, sites in replayed.items()
        if any(start != sites[0][1] for _, start in sites[1:])
        and all(body.find(word, 0, FIRST + len(word) - 1) < 0 for body in other_bodies)
    }
    assert set(eligible) == independent_eligible
    return raw, eligible


def maxima(words):
    pairs = [(len(word), len({i for i, _ in sites})) for word, sites in words.items()]
    return {"width_nine": max((width for width, n in pairs if n == 9), default=0),
            "width_at_least_eight": max((width for width, _ in pairs), default=0),
            "rank": max(pairs, default=(0, 0)), "words": len(pairs)}


def witness(word, sites):
    return {"glyphs": list(word), "sites": [[NAMES[i], start] for i, start in sites]}


def describe(raw, eligible):
    summary = {"unfiltered": maxima(raw), "eligible": maxima(eligible)}
    best_width = summary["eligible"]["width_at_least_eight"]
    summary["longest_witnesses"] = [witness(word, eligible[word]) for word in sorted(eligible)
                                    if len(word) == best_width]
    return summary


def controls():
    starts = (16, 18, 20, 22, 24, 26, 28, 30, 32)
    clause = bytes((70, 65, 57, 65, 61, 73, 62, 81, 75))
    base = tuple(bytes([66] + [1 + 6 * i + t % 6 for t in range(1, 59)]) for i in range(len(starts)))
    plant = tuple(replace(body, start, clause) for body, start in zip(base, starts))
    packets = {
        "plant": plant,
        "omit_one": plant[:-1] + (base[-1],),
        "aligned_only": tuple(replace(body, 32, clause) for body in base),
        "early_full": plant[:-1] + (replace(plant[-1], 1, clause),),
        "early_prefix_only": plant[:-1] + (replace(plant[-1], 1, clause[:-1]),),
    }
    assert all(not has_double(body) for packet in packets.values() for body in packet)
    seen = {name: analyze(packet) for name, packet in packets.items()}
    assert seen["plant"][1][clause] == tuple(enumerate(starts))
    assert seen["omit_one"][1][clause] == tuple(enumerate(starts[:-1]))
    assert maxima(seen["omit_one"][0])["width_nine"] == 0
    assert all(clause in seen[name][0] and clause not in seen[name][1]
               for name in ("aligned_only", "early_full"))
    assert clause in seen["early_prefix_only"][1] and clause[:-1] not in seen["early_prefix_only"][1]
    return {name: describe(*results) for name, results in seen.items()}


def fixed_prefix_ends(rows):
    depths = opening_depths(rows)
    frozen = [FIRST] * len(rows)
    for (i, j), depth in zip(combinations(range(len(rows)), 2), depths):
        frozen[i] = max(frozen[i], depth + 1)
        frozen[j] = max(frozen[j], depth + 1)
    return depths, frozen


def suffix_null(rows, rng, draws, cap):
    """Permute each post-divergence suffix uniformly conditional on no doubles."""
    depths, frozen = fixed_prefix_ends(rows)
    counts = tuple(Counter(row) for row in rows)
    for _ in range(draws):
        packet = []
        attempts = 0
        for row, prefix_end in zip(rows, frozen):
            raw_cut = prefix_end + 1
            tail = list(row[raw_cut:])
            for tries in range(1, cap + 1):
                rng.shuffle(tail)
                proposal = row[:raw_cut] + tuple(tail)
                if not has_double(proposal[raw_cut - 1:]):
                    break
            else:
                return
            packet.append(proposal)
            attempts += tries
        assert opening_depths(packet) == depths
        assert tuple(Counter(row) for row in packet) == counts
        assert all(original[:cut + 1] == shuffled[:cut + 1] and not has_double(shuffled)
                   for original, shuffled, cut in zip(rows, packet, frozen))
        yield attempts, tuple(packet)


def main():
    started = perf_counter()
    protocol = contract_digest("Follow-up A fixed before running: any later start, one optional omission")
    control = controls()
    rows, _ = corpus()
    bodies = tuple(bytes(row[1:]) for row in rows)
    geometry = load()
    rebuilt_rows = tuple(tuple(trigram["value"] for trigram in triangles(geometry[name]["rows"]))
                         for name in NAMES)
    assert rebuilt_rows == rows
    eye = describe(*analyze(bodies, tuple(bytes(row[1:]) for row in rebuilt_rows)))
    scores = []
    attempts = 0
    for tries, packet in suffix_null(rows, random.Random(NULL_SEED), NULL_DRAWS, ROW_CAP):
        attempts += tries
        _, eligible = analyze(tuple(bytes(row[1:]) for row in packet))
        scores.append(maxima(eligible)["rank"])
    eye_rank = eye["eligible"]["rank"]
    extreme = sum(rank >= eye_rank for rank in scores)
    histogram = [{"rank": rank, "count": count} for rank, count in sorted(Counter(scores).items())]
    complete = len(scores) == NULL_DRAWS
    null = {"seed": NULL_SEED, "planned_draws": NULL_DRAWS, "row_cap": ROW_CAP,
            "frozen_body_prefix_lengths": fixed_prefix_ends(rows)[1], "accepted": len(scores),
            "row_proposals_for_accepted_packets": attempts, "scores": scores, "histogram": histogram,
            "at_least_eye": extreme,
            "inclusive_tail": (1 + extreme) / (1 + NULL_DRAWS) if complete else None}
    nstarts = [len(body) - FIRST for body in bodies]
    settings = {"first": FIRST, "minimum_width": 2, "minimum_bodies": MIN_BODIES,
                "local_start_sites": sum(nstarts),
                "local_spans_all_widths": sum(n * (n - 1) // 2 for n in nstarts),
                "physically_rebuilt_trigrams_including_frames": sum(map(len, rebuilt_rows)),
                "alphabet_size": len(set(chain.from_iterable(rows)))}
    receipt = {"contract_sha256": protocol, "eye": eye, "controls": control, "null": null,
               "settings": settings, "runtime_seconds": perf_counter() - started}
    write_receipt("literal_extent.json", receipt)
    print(json.dumps({"eye": eye, "settings": settings, "null_histogram": histogram,
                      "null_accepted": len(scores), "tail": null["inclusive_tail"],
                      "seconds": receipt["runtime_seconds"]}))


if __name__ == "__main__":
    main()
