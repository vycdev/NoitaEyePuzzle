"""Follow-up B. Witness lower bounds for resets, sign flips and glyph edits."""

import hashlib
import itertools
import json
import random
import time
from collections import Counter, defaultdict
from typing import NamedTuple

from parity_replay import directed_jump, from_physical_rows
from run import relabel
from wheel import LENGTHS, NAMES, RESULTS, charts, read_csv, unpack_ranks, write_json


CAP = 250_000
TIE_BREAKS = 15
MASKS = ("resets", "sign_flips", "glyph_edits")


class Relation(NamedTuple):
    body: int
    jump: int
    previous: int
    current: int
    rhs: int


def relations(traces):
    return [
        Relation(b, j, d0, d1, s0 ^ s1)
        for b, trace in enumerate(traces)
        for j, ((d0, s0), (d1, s1)) in enumerate(zip(trace, trace[1:]))
    ]


def group_by_pair(rows):
    groups = {}
    for idx, (_, _, d0, d1, rhs) in enumerate(rows):
        groups.setdefault((d0, d1), ([], []))[rhs].append(idx)
    return dict(sorted(groups.items()))


def disagreement(traces):
    zero, one = Counter(), Counter()
    for trace in traces:
        for i in range(len(trace) - 1):
            d0, s0 = trace[i]
            d1, s1 = trace[i + 1]
            (one if s0 != s1 else zero)[d0, d1] += 1
    return sum(min(count, one[pair]) for pair, count in zero.items())


def recipes(groups):
    for zero, one in groups.values():
        yield from itertools.product(zero, one)
    neighbors = defaultdict(set)
    for left, right in groups:
        neighbors[left].add(right)
    odd_patterns = [bits for bits in itertools.product((0, 1), repeat=4) if sum(bits) % 2]
    for a0, a1 in itertools.combinations(sorted(neighbors), 2):
        for b0, b1 in itertools.combinations(sorted(neighbors[a0] & neighbors[a1]), 2):
            pairs = (
                groups[a0, b0], groups[a0, b1], groups[a1, b0], groups[a1, b1],
            )
            for pattern in odd_patterns:
                yield from itertools.product(*(choices[bit] for choices, bit in zip(pairs, pattern)))


def candidate_bounds(rows, seed, tie_breaks=TIE_BREAKS):
    groups = group_by_pair(rows)
    candidates = list(itertools.islice(recipes(groups), CAP + 1))
    capped = len(candidates) > CAP
    candidates = candidates[:CAP]
    stride = 3 + max((row.jump for row in rows), default=0)
    supports = [[], [], []]
    for cycle in candidates:
        edge_mask = sign_mask = glyph_mask = 0
        for idx in cycle:
            body, jump, _, _, _ = rows[idx]
            edge_mask |= 1 << idx
            start = body * stride + jump
            sign_mask ^= 0b11 << start
            glyph_mask |= 0b111 << start
        assert sign_mask
        for column, mask in enumerate((edge_mask, sign_mask, glyph_mask)):
            supports[column].append(mask)
    rng = random.Random(seed)
    solutions = {}
    for mode, masks in zip(MASKS, supports):
        buckets = defaultdict(list)
        for idx, mask in enumerate(masks):
            buckets[bin(mask).count("1")].append(idx)
        best = []
        order = sorted(buckets)
        for attempt in range(tie_breaks + 1):
            occupied = 0
            pack = []
            for count in order:
                if attempt:
                    rng.shuffle(buckets[count])
                for i in buckets[count]:
                    mask = masks[i]
                    if not (mask & occupied):
                        pack.append(candidates[i])
                        occupied |= mask
            if len(pack) > len(best):
                best = pack
        solutions[mode] = best
    return len(candidates), capped, solutions


def verify_pack(rows, pack, mode, bodies=None, chart=None):
    """Check original endpoint equations and the claimed disjoint supports."""
    all_support = set()
    for cycle in pack:
        variables = set()
        relation_ids = set()
        sign_indices = set()
        glyph_indices = set()
        parity = 0
        for item in cycle:
            b, j, d0, d1, rhs = rows[item]
            if bodies is not None:
                x, y, z = bodies[b][j:j + 3]
                p, s = directed_jump(chart, x, y)
                q, t = directed_jump(chart, y, z)
                assert (p, q, s ^ t) == (d0, d1, rhs)
            variables.symmetric_difference_update({("A", d0), ("B", d1)})
            parity ^= rhs
            relation_ids.add((b, j))
            sign_indices.symmetric_difference_update({(b, j), (b, j + 1)})
            glyph_indices.update({(b, j), (b, j + 1), (b, j + 2)})
        assert not variables and parity == 1 and len(relation_ids) == len(cycle)
        support = {"resets": relation_ids, "sign_flips": sign_indices, "glyph_edits": glyph_indices}[mode]
        assert support and all_support.isdisjoint(support)
        all_support.update(support)


def describe_pack(rows, traces, seed, bodies=None, chart=None, tie_breaks=TIE_BREAKS):
    count, capped, packs = candidate_bounds(rows, seed, tie_breaks=tie_breaks)
    result = {"recipes": count, "recipe_cap": capped, "relations": len(rows),
              "parallel_reset_bound": disagreement(traces)}
    for mode, pack in packs.items():
        verify_pack(rows, pack, mode, bodies, chart)
        result[mode] = {
            "bound": len(pack),
            "cycles": [
                [[rows[i].body, rows[i].jump] for i in indices]
                for indices in pack
            ],
        }
    if not capped:
        assert result["resets"]["bound"] >= result["parallel_reset_bound"]
    return result


def four_jump_body(size):
    for shifts in itertools.product(range(1, size), repeat=4):
        cells = [0]
        for shift in shifts:
            cells.append((cells[-1] + shift) % size)
        yield tuple(cells)


def literal_minima(traces, size):
    """Full emission and full reset mask enumeration, without relation graphs."""
    trace = traces[0]
    k = size // 2
    sign_min = len(trace)
    reset_min = len(trace) - 1
    for bits in itertools.product((0, 1), repeat=2 * k + 1):
        for resets in itertools.product((0, 1), repeat=len(trace) - 1):
            actual = bits[0]
            wrong = 0
            for j, (d, expected) in enumerate(trace):
                wrong += (bits[d] ^ actual) != expected
                if j < len(resets):
                    actual ^= bits[k + d] ^ resets[j]
            if not any(resets):
                sign_min = min(sign_min, wrong)
            if wrong == 0:
                reset_min = min(reset_min, sum(resets))
    return reset_min, sign_min


def tiny():
    counts = {}
    for size in (3, 5):
        chart = tuple(range(size))
        samples = []
        for body in four_jump_body(size):
            traces = unpack_ranks([body], chart)
            samples.append((body, traces, literal_minima(traces, size)))
        legal = [body for body, _, (resets, _) in samples if resets == 0]
        tight = Counter()
        for body, traces, (resets, sign_flips) in samples:
            glyph_edits = min(sum(a != b for a, b in zip(body, alternative)) for alternative in legal)
            report = describe_pack(relations(traces), traces, 0, [body], chart, tie_breaks=0)
            for mode, optimum in zip(MASKS, (resets, sign_flips, glyph_edits)):
                assert report[mode]["bound"] <= optimum
                if report[mode]["bound"] == optimum:
                    tight[mode] += 1
        counts[size] = {"paths": len(samples), "legal": len(legal), "tight": dict(tight)}
    return counts


def damaged_plants():
    controls = []
    for case in range(12):
        label, chart = list(charts().items())[case % len(charts())]
        seed = int.from_bytes(hashlib.sha256(f"W165/repair/{case}".encode()).digest(), "big")
        rng = random.Random(seed)
        half = len(chart) // 2
        orientations = [rng.randrange(2) for _ in range(half + 1)]
        toggles = [rng.randrange(2) for _ in range(half + 1)]
        starts = [rng.randrange(2) for _ in NAMES]
        words = [tuple(rng.randint(1, half) for _ in range(length - 1)) for length in LENGTHS]

        def play(reset_locations):
            packets = []
            for b, word in enumerate(words):
                direction = starts[b]
                current = chart.index(66)
                body = [66]
                for j, d in enumerate(word):
                    sign = orientations[d] ^ direction
                    current = (current + (-d if sign else d)) % len(chart)
                    body.append(chart[current])
                    direction ^= toggles[d] ^ ((b, j) in reset_locations)
                packets.append(tuple(body))
            return tuple(packets)

        events = rng.sample(range(len(NAMES)), 4)
        opportunities = [(b, rng.randrange(len(words[b]) - 1)) for b in events]
        clean = play(set())
        resets = play(set(opportunities))
        reset_traces = unpack_ranks(resets, chart)
        reset_report = describe_pack(relations(reset_traces), reset_traces, seed, resets, chart, 1)
        assert reset_report["resets"]["bound"] <= 4

        clean_traces = unpack_ranks(clean, chart)
        dirty_signs = [list(trace) for trace in clean_traces]
        dirty_glyphs = [list(body) for body in clean]
        sign_locations, glyph_locations = [], []
        for b in events:
            j = rng.randrange(1, len(words[b]) - 1)
            d, sign = dirty_signs[b][j]
            dirty_signs[b][j] = d, sign ^ 1
            sign_locations.append((b, j))
            k = rng.randrange(1, len(clean[b]) - 1)
            denied = {clean[b][k - 1], clean[b][k], clean[b][k + 1]}
            dirty_glyphs[b][k] = rng.choice([glyph for glyph in chart if glyph not in denied])
            glyph_locations.append((b, k))
        sign_report = describe_pack(relations(dirty_signs), dirty_signs, seed, tie_breaks=1)
        assert sign_report["sign_flips"]["bound"] <= 4
        glyph_traces = unpack_ranks(dirty_glyphs, chart)
        glyph_report = describe_pack(relations(glyph_traces), glyph_traces, seed, dirty_glyphs, chart, 1)
        assert glyph_report["glyph_edits"]["bound"] <= 4
        controls.append({
            "case": case, "seed": seed, "chart": label, "reset_sites": opportunities,
            "sign_sites": sign_locations, "glyph_sites": glyph_locations,
            "reset_bound": reset_report["resets"]["bound"], "sign_bound": sign_report["sign_flips"]["bound"],
            "glyph_bound": glyph_report["glyph_edits"]["bound"],
        })
    return controls


def relabel_controls():
    from run import plant
    calibration = json.loads((RESULTS / "calibration.json").read_text(encoding="utf-8"))
    alt = []
    for item in calibration["controls"]:
        original = charts()[item["true_chart"]]
        bodies, _ = plant(original, item["seeds"][0], item["common_start_plant"])
        alternative, _ = relabel(original, bodies, item["seeds"][1])
        alt.append({
            "case": item["case"],
            "parallel_bounds": {
                name: disagreement(unpack_ranks(alternative, chart)) for name, chart in charts().items()
            },
        })
    return alt


def main():
    start = time.perf_counter()
    tiny_summary = tiny()
    controls = damaged_plants()
    alt = relabel_controls()
    bodies = from_physical_rows()
    assert bodies == read_csv()
    output = {}
    for index, (label, chart) in enumerate(charts().items()):
        traces = unpack_ranks(bodies, chart)
        rows = relations(traces)
        full = describe_pack(rows, traces, 20261203165 + index, bodies, chart)
        per_body = {}
        for b, name in enumerate(NAMES):
            subset = [row for row in rows if row.body == b]
            per_body[name] = describe_pack(subset, [traces[b]], 20261203165 + b + 10 * index, bodies, chart)
        output[label] = {"full": full, "per_body": per_body}
        # Compact row coordinates for the independently replayable packs.
        path = RESULTS / f"repair_{label}.json"
        path.write_text(json.dumps(output[label], separators=(",", ":")) + "\n", encoding="utf-8")
    receipt = {"tiny": tiny_summary, "damaged": controls, "alternative_wheels": alt,
               "seconds": round(time.perf_counter() - start, 6)}
    write_json(RESULTS / "repair_controls.json", receipt)
    print(f"Repair bounds replayed on {len(output)} charts in {receipt['seconds']} s")


if __name__ == "__main__":
    main()
