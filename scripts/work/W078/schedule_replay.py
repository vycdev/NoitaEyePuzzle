"""Replay phase-schedule certificates without using the flow implementation."""

import json
import random
import re
from collections import Counter, defaultdict
from time import perf_counter

from replay import DIRECTORY, PIECES, physical_bodies, replay_window


def degree_replay(quote, window, offset):
    unique = set(zip(quote, window))
    letters, glyphs = zip(*unique)
    peaks = max(Counter(letters).values()), max(Counter(glyphs).values())
    obstructions = []
    for column, side in ((0, "letter"), (1, "glyph")):
        for symbol in set((letters, glyphs)[column]):
            first = {}
            for i, pair in enumerate(zip(quote, window), offset):
                if pair[column] == symbol:
                    first.setdefault(pair[1 - column], i)
            if len(first) >= 3:
                indices = list(first.values())[:3]
                obstructions.append((indices[-1], column, {
                    "side": side, "symbol": symbol, "neighbors": list(first)[:3], "quote_indices": indices,
                }))
    first_obstruction = min(obstructions, key=lambda row: row[:2])[2] if obstructions else None
    return {"letter_degree": peaks[0], "glyph_degree": peaks[1], "first_obstruction": first_obstruction}


def branch_retained(weights):
    """Branch only when letter-wise optimal choices overfill a glyph."""
    groups = defaultdict(list)
    for (letter, glyph), weight in weights.items():
        groups[letter].append((weight, glyph))
    for edges in groups.values():
        edges.sort(key=lambda edge: (-edge[0], edge[1]))
    best = 0
    visited = set()

    def search(excluded):
        nonlocal best
        if excluded in visited:
            return
        visited.add(excluded)
        if len(visited) > 100_000:
            raise RuntimeError("two-chart replay exceeded its branch cap")
        occupants = defaultdict(list)
        upper = 0
        for letter, edges in groups.items():
            choices = [(weight, glyph) for weight, glyph in edges if (letter, glyph) not in excluded][:2]
            for weight, glyph in choices:
                upper += weight
                occupants[glyph].append(letter)
        if upper <= best:
            return
        glyph, letters = max(occupants.items(), key=lambda item: len(item[1]))
        if len(letters) <= 2:
            best = upper
            return
        # Any feasible solution must leave out at least one of these three edges.
        for letter in letters[:3]:
            search(excluded | {(letter, glyph)})

    search(frozenset())
    return best, len(visited)


def main():
    started = perf_counter()
    primary = json.loads((DIRECTORY / "screen.json").read_text(encoding="utf-8"))
    receipt = json.loads((DIRECTORY / "schedule.json").read_text(encoding="utf-8"))
    prefix, suffix = (re.sub("[^A-Z]", "", piece.upper()) for piece in PIECES)
    quote, split = prefix + suffix, len(prefix)
    eyes = physical_bodies()
    menu = [(name, start) for name, body in eyes.items() for start in (0, 9, 24)
            if start + len(quote) <= len(body)]
    assert [list(pair) for pair in menu] == primary["menu"]
    most_nodes = 0

    def scored(letters, glyphs):
        nonlocal most_nodes
        retained, nodes = branch_retained(Counter(zip(letters, glyphs)))
        most_nodes = max(most_nodes, nodes)
        return retained

    def verify(rows, bodies):
        assert [(row["body"], row["start"]) for row in rows] == menu
        for row in rows:
            window = bodies[row["body"]][row["start"]:row["start"] + len(quote)]
            for label, lo, hi in (("full", 0, len(quote)), ("prefix", 0, split), ("suffix", split, len(quote))):
                letters, glyphs = quote[lo:hi], window[lo:hi]
                actual = degree_replay(letters, glyphs, lo)
                retained = scored(letters, glyphs)
                assert {**actual, "retained": retained, "omitted": hi - lo - retained} == row[label]

    verify(receipt["eye"], eyes)
    original = primary["plant_bodies"]
    patch = primary["patch"]
    name, start = "E3", 9
    assert patch["body"] == name
    fault_body = original[name].copy()
    fault_body[patch["body_index"]] = patch["new_glyph"]
    fault = {**original, name: fault_body}

    slipped_body = receipt["slip_plant_target_body"]
    slip = {**original, name: slipped_body}
    encoded = slipped_body[start:start + len(quote)]
    charts = receipt["slip_charts"]
    assert all(len(chart) == len(set(chart.values())) == 26 for chart in charts)
    assert set(charts[0].values()).isdisjoint(charts[1].values())
    expected_glyphs = random.Random(78003).sample(range(83), 52)
    assert [g for chart in charts for _, g in sorted(chart.items())] == expected_glyphs
    forward = [charts[(start + i + int(i >= split)) & 1][letter] for i, letter in enumerate(quote)]
    assert forward == encoded
    assert sum(a != b for a, b in zip(slipped_body, slipped_body[1:])) == len(slipped_body) - 1
    assert replay_window(quote, encoded, start, split) == receipt["slip_alternating_check"]

    slip_patch = receipt["slip_patch"]
    index = slip_patch["quote_index"]
    cell = slip_patch["body_index"]
    assert cell == start + index
    original_letter = quote[index]
    same = [g for letter, g in zip(quote, encoded) if letter == original_letter]
    assert len(set(same)) == 2 and same.count(encoded[index]) >= 2
    altered = slipped_body[:cell] + [slip_patch["new_glyph"]] + slipped_body[cell + 1:]
    assert altered[cell] == min(set(range(83)) - set(encoded) - {slipped_body[cell - 1], slipped_body[cell + 1]})
    for label, packet in (("alternating", original), ("alternating_fault", fault),
                          ("slip", slip), ("slip_fault", {**slip, name: altered})):
        verify(receipt["controls"][label], packet)

    assert degree_replay("AXBXC", [7, 8, 7, 9, 7], 0) == receipt["reverse_control"]
    assert receipt["tiny_seed"] == 78005 and len(receipt["tiny_maxima"]) == 515
    rng = random.Random(78005)
    cases = [
        ("AAAAAAAAA", [0] * 4 + [1] * 3 + [2] * 2),
        ("AXBXC", [7, 8, 7, 9, 7]),
        ("AAAAAABBBBBCCCCC", [0, 0, 0, 1, 1, 2, 0, 0, 1, 1, 3, 0, 0, 1, 1, 3]),
    ]
    for _ in range(512):
        pairs = [divmod(rng.randrange(16), 4) for _ in range(rng.randint(1, 12))]
        tiny_letters, tiny_glyphs = zip(*pairs)
        cases.append((tiny_letters, tiny_glyphs))
    assert [scored(letters, glyphs) for letters, glyphs in cases] == receipt["tiny_maxima"]

    rng = random.Random(78004)
    assert receipt["null_seed"] == 78004 and len(receipt["null_maxima"]) == 399
    most_attempts = 0
    at_least = 0
    observed = max(row["full"]["retained"] for row in receipt["eye"])
    assert observed == receipt["observed_max_retained"]
    for expected in receipt["null_maxima"]:
        shuffled = {}
        for name, body in eyes.items():
            starts = [start for candidate, start in menu if candidate == name]
            if not starts:
                continue
            cutoff = max(starts) + len(quote)
            for attempts in range(1, 10001):
                candidate = body[:cutoff]
                rng.shuffle(candidate)
                if all(candidate[i] != candidate[i - 1] for i in range(1, cutoff)):
                    break
            else:
                raise RuntimeError("independent shuffle exhausted its cap")
            assert Counter(candidate) == Counter(body[:cutoff])
            most_attempts = max(most_attempts, attempts)
            shuffled[name] = candidate
        maximum = max(scored(quote, shuffled[name][start:start + len(quote)]) for name, start in menu)
        assert maximum == expected
        at_least += maximum >= observed
    assert most_attempts == receipt["null_max_shuffle_attempts"]
    assert at_least == receipt["null_at_least_observed"] and (1 + at_least) / 400 == receipt["inclusive_tail"]

    result = {
        "window_segments": len(menu) * (1 + len(receipt["controls"])) * 3,
        "tiny_cases": len(cases), "null_windows": len(menu) * len(receipt["null_maxima"]),
        "largest_branch_search": most_nodes, "inclusive_tail": receipt["inclusive_tail"],
        "runtime_seconds": perf_counter() - started,
    }
    (DIRECTORY / "schedule_replay.json").write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
