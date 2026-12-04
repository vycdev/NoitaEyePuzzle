"""Check shared per-block masks through exact panel-subset intersections."""

import json
import random
import time
from itertools import permutations, product
from pathlib import Path

import coverage
import post_route
import screen

BANK = coverage.ALPHABETS["extended66"]
ALL = (1 << len(screen.NAMES)) - 1
SCOPES = tuple(product((False, True), repeat=2))


def overlap(subset, supports):
    return all(any(subset & mask == subset for mask in choices) for choices in supports)


def maximal_replay(supports, full):
    """Keep maximal survivor masks after intersecting each round of supports."""
    frontier = {full}
    for choices in supports:
        next_states = {retained & mask for retained in frontier for mask in choices}
        frontier = {state for state in next_states
                    if not any(other != state and state & other == state for other in next_states)}
    return frontier


def summarize(deficits, count):
    supports = [[sum(1 << panel for panel, deficit in enumerate(choice) if deficit == 0)
                 for choice in clock] for clock in deficits]
    full = (1 << count) - 1
    valid = [subset for subset in range(1, full + 1) if overlap(subset, supports)]
    frontier = maximal_replay(supports, full)
    assert valid == [subset for subset in range(1, full + 1)
                     if any(subset & state == subset for state in frontier)]
    counts = [0] * count
    for subset in valid:
        counts[bin(subset).count("1") - 1] += 1
    return {
        "compatible_by_size": counts,
        "max_compatible": max((bin(subset).count("1") for subset in valid), default=0),
        "all_panel_deficit": sum(min(map(sum, clock)) for clock in deficits),
        "first_blocking_clock": next((index for index, choices in enumerate(supports)
                                      if full not in choices), None),
        "maximal_subsets": sorted(frontier),
    }


def block_domains(raw, chart, indicator):
    rank = {label: i for i, label in enumerate(chart)}
    arms = []
    for name in screen.NAMES:
        payload = tuple(rank[value] for value in raw[name][1 + indicator:])
        blocks = []
        for start in range(0, len(payload), 5):
            block = payload[start:start + 5]
            blocks.append(tuple(coverage.hall_deficit(block, mask[:len(block)], BANK)[0]
                                for mask in coverage.LOCAL_MASKS))
        arms.append(blocks)
    return arms


def evaluate(raw, chart, include_obstruction=False):
    result = {}
    for indicator in (False, True):
        domains = block_domains(raw, chart, indicator)
        clocks = max(map(len, domains))
        empty = (0, 0, 0, 0)
        for opposed in (False, True):
            deficits = []
            for block in range(clocks):
                by_panel = [rows[block] if block < len(rows) else empty for rows in domains]
                deficits.append([[row[mask ^ (2 if opposed and i % 2 else 0)]
                                  for i, row in enumerate(by_panel)] for mask in range(4)])
            scope = ("opposed" if opposed else "common", "indicator" if indicator else "cell0")
            row = summarize(deficits, len(screen.NAMES))
            blocked = row["first_blocking_clock"]
            if include_obstruction and blocked is not None:
                row["first_obstruction_mask_by_panel_deficits"] = deficits[blocked]
            result["/".join(scope)] = row
    return result


def plant_cases():
    rng = random.Random((screen.SEED << 16) + 3)
    toy = summarize([[(0, 0, 1), (0, 0, 1), (0, 1, 0), (1, 0, 0)]], 3)
    assert toy["compatible_by_size"] == [3, 3, 0] and toy["all_panel_deficit"] == 1
    result = []
    for j in range(8):
        indicator, opposed = SCOPES[j % 4]
        clock = [rng.randrange(4) for _ in range(40)]
        aligned, displaced = {}, {}
        for i, name in enumerate(screen.NAMES):
            length = 100 + 10 * (i % 5) + (3 * i + j) % 10
            language = (i + j // 2) % 2
            source = (screen.EN, screen.FI)[language][j % 6][:length]
            assert len(source) == length
            plain = [screen.ALPHABET.index(char) for char in source]
            prefix = [117, screen.INDICATOR] if indicator else [117]
            aligned[name], displaced[name] = prefix.copy(), prefix.copy()
            for q, start in enumerate(range(0, length, 5)):
                text = plain[start:start + 5]
                route = rng.sample(range(len(text)), len(text))
                for packet, displacement in ((aligned, 0), (displaced, i)):
                    option = clock[q + displacement] ^ (2 if opposed and i % 2 else 0)
                    pitches = coverage.LOCAL_MASKS[option]
                    post = (q + i + j) % 2 == 0
                    shifts = [pitches[k if post else src] for k, src in enumerate(route)]
                    encoded = [(text[src] + shifts[k]) % 83 for k, src in enumerate(route)]
                    decoded = [None] * len(route)
                    for k, src in enumerate(route):
                        decoded[src] = (encoded[k] - shifts[k]) % 83
                    assert decoded == text
                    packet[name].extend(encoded)
        label = f"{'opposed' if opposed else 'common'}/{'indicator' if indicator else 'cell0'}"
        correct = evaluate(aligned, list(range(83)))[label]
        wrong = evaluate(displaced, list(range(83)))[label]
        assert correct["all_panel_deficit"] == 0 and correct["max_compatible"] == 9
        result.append({"scope": label, "aligned": correct, "displaced": wrong})
    return toy, result


def independent_case(packet, chart):
    rank = {label: i for i, label in enumerate(chart)}
    for indicator in (False, True):
        for name in screen.NAMES:
            row = [rank[value] for value in packet[name][1 + indicator:]]
            for start in range(0, len(row), 5):
                block = tuple(row[start:start + 5])
                widths = [mask[:len(block)] for mask in coverage.LOCAL_MASKS]
                results = [coverage.hall_deficit(block, mask, BANK)[0] for mask in widths]
                if min(results) == 0:
                    continue
                assert results == [
                    min(sum((label - pitch) % 83 not in BANK for label, pitch in zip(block, assigned))
                        for assigned in permutations(mask)) for mask in widths
                ]
                return {"indicator": indicator, "panel": name, "canonical_start": start + indicator,
                        "block_ranks": block, "deficit_by_mask": results}
    return None


def main():
    start = time.perf_counter()
    protocol = post_route.protocol_hash("### Follow-up 3 — Share a freely changing clock across panels",
                                        "### Results of the shared clock screen")
    toy, plants = plant_cases()
    eyes, physical, chart = screen.load_eyes()
    prior = json.loads((screen.RESULTS / "literal.json").read_text(encoding="utf-8"))
    result = evaluate(eyes, chart, include_obstruction=True)
    assert result == evaluate(physical, chart, include_obstruction=True)
    witness = None
    controls = {}
    for arm, packets in post_route.cohorts(eyes, prior):
        scope_rows = {label: [] for label in result}
        for i, packet in enumerate(packets, 1):
            if witness is None:
                entry = independent_case(packet, chart)
                if entry is not None:
                    witness = {"arm": arm, "replicate": i, **entry}
            for label, row in evaluate(packet, chart).items():
                scope_rows[label].append(row)
        controls[arm] = {
            label: {
                key: [min(row[key] for row in rows), max(row[key] for row in rows)]
                for key in ("max_compatible", "all_panel_deficit")
            } for label, rows in scope_rows.items()
        }
    receipt = {
        "command": "python3 -B scripts/work/W255/shared_clock.py",
        "protocol_sha256": protocol, "script": screen.digest(Path(__file__).resolve()),
        "possible_nonempty_panel_subsets": ALL,
        "tiny": toy, "plants": plants, "eye": result, "nulls": controls,
        "local_independence_witness": witness, "seconds": time.perf_counter() - start,
    }
    screen.write_json(screen.RESULTS / "shared_clock.json", receipt)
    for label, row in result.items():
        print(label, row["compatible_by_size"], row["all_panel_deficit"], row["first_blocking_clock"])
    print("Shared clock runtime seconds", receipt["seconds"])


if __name__ == "__main__":
    main()
