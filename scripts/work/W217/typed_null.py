"""Replay serial lag equivalence and use a null preserving typed directed edges."""

import json
import random
from collections import Counter, defaultdict
from pathlib import Path
from time import perf_counter

import replay
from trial import (
    ALPHABET, BULK, MENU, NULL_COUNT, PREFIX, RESULTS, SEED, describe, dump, identity,
    load_inputs, longest_run, plans_for, protocol_hash, run_menu,
)


def alternating_segments(vertices):
    starts = [0]
    starts.extend(i for i in range(1, len(vertices)) if vertices[i][0] == vertices[i - 1][0])
    return tuple(vertices[a:b] for a, b in zip(starts, (*starts[1:], len(vertices))))


def shuffled_trail(vertices, rng):
    arcs = defaultdict(list)
    for left, right in zip(vertices, vertices[1:]):
        arcs[left].append(right)
    for neighbors in arcs.values():
        rng.shuffle(neighbors)
    stack, backwards = [vertices[0]], []
    while stack:
        if arcs[stack[-1]]:
            stack.append(arcs[stack[-1]].pop())
        else:
            backwards.append(stack.pop())
    return tuple(reversed(backwards))


def shuffled_suffix(vertices, rng):
    result = []
    for source in alternating_segments(vertices):
        target = shuffled_trail(source, rng)
        assert len(source) == len(target) and source[0] == target[0] and source[-1] == target[-1]
        result.extend(target)
    return tuple(result)


def audit(original, candidate, lanes, keep):
    assert len(lanes) == len(original) == len(candidate)
    assert candidate[:keep] == original[:keep] and candidate[-1] == original[-1]
    assert all(a != b for a, b in zip(candidate, candidate[1:]))
    original_by_lane = Counter((lane, glyph) for lane, glyph in zip(lanes, original))
    candidate_by_lane = Counter((lane, glyph) for lane, glyph in zip(lanes, candidate))
    assert original_by_lane == candidate_by_lane
    expected_edges, observed_edges = Counter(), Counter()
    for i in range(1, len(lanes)):
        lane_pair = (lanes[i - 1], lanes[i])
        expected_edges[(*lane_pair, original[i - 1], original[i])] += 1
        observed_edges[(*lane_pair, candidate[i - 1], candidate[i])] += 1
    assert expected_edges == observed_edges


def oracle(vertices):
    edges = Counter(zip(vertices, vertices[1:]))
    final = set()

    def visit(path):
        if len(path) == len(vertices):
            final.add(tuple(path))
            return
        source = path[-1]
        for edge in edges:
            if edge[0] == source and edges[edge] > 0:
                edges[edge] -= 1
                visit([*path, edge[1]])
                edges[edge] += 1

    visit([vertices[0]])
    return {path for path in final
            if path[-1] == vertices[-1] and tuple(v[0] for v in path) == tuple(v[0] for v in vertices)}


def verify_shuffle():
    a, b, c, d, e, f, g = (0, 0), (1, 1), (1, 2), (1, 3), (1, 4), (0, 5), (1, 6)
    forced = (a, b, f, d)
    branched = (a, b, a, c, a, d)
    odd_seam = (*branched, e, f, g)
    cases = {}
    for path, number in ((forced, 1), (branched, 2), (odd_seam, 2)):
        legal = oracle(path)
        draws = {shuffled_suffix(path, random.Random(seed)) for seed in range(64)}
        assert draws == legal and len(legal) == number
        for draw in draws:
            audit(tuple(glyph for _, glyph in path), tuple(glyph for _, glyph in draw),
                  tuple(lane for lane, _ in path), 1)
        cases[str(len(path))] = len(legal)
    return cases


def verify_serial_identity(panels, chart, original):
    chart_ranks = {glyph: rank for rank, glyph in enumerate(chart)}
    by_body = {}
    for index, panel in enumerate(panels):
        lanes = tuple(lane for _, lane in panel.sites)
        rebuilt = tuple(tri.lane for tri in panel.physical[1:])
        assert lanes == rebuilt == tuple(1 - t % 2 for t in range(len(lanes)))
        ranks = [chart_ranks[glyph] for glyph in panel.raw[1:]]
        for clock in ("row", "body"):
            for feed, lag in (("cross", 1), ("same", 2), ("zero", None)):
                geometric = replay.build_plan(tuple(tri.site for tri in panel.physical[1:]), clock, feed)
                expected = tuple(t - lag if lag is not None and t >= lag else None
                                 for t in range(len(lanes)))
                assert tuple(step[3] for step in geometric) == expected

        per_setting = {}
        for setting in MENU:
            lag = {"cross": 1, "same": 2, "zero": None}[setting.feed]
            plaintext = []
            changed_phase = 0
            for t, rank in enumerate(ranks):
                stripe, offset = divmod(t + 1, 26)
                lane = 1 - t % 2
                assert panel.sites[t] == (stripe, lane)
                word = setting.rings[lane]
                carried = t // 2
                local = offset // 2 - int(stripe == 0 and lane == 0)
                changed_phase += carried % len(word) != local % len(word)
                tick = carried if setting.clock == "body" else local
                base = ALPHABET.index(word[tick % len(word)])
                shift = 0
                if lag is not None:
                    prior = ranks[t - lag] if t >= lag else 0
                    drive_word = setting.rings[lane if lag == 2 else 1 - lane]
                    shift = ALPHABET.index(drive_word[prior % len(drive_word)])
                plaintext.append(ALPHABET[(rank - base - shift) % 83])
            assert "".join(plaintext) == original[setting.label][index]
            per_setting[setting.label] = changed_phase
        by_body[panel.name] = per_setting
    return by_body


def main():
    start = perf_counter()
    cases = verify_shuffle()
    panels, chart = load_inputs()
    plans = plans_for(panels, MENU)
    packet = tuple(panel.raw for panel in panels)
    eyes = run_menu(panels, packet, chart, MENU, plans)
    phase_changes = verify_serial_identity(panels, chart, eyes)
    rng = random.Random(SEED)
    for _ in range(NULL_COUNT):
        rng.getrandbits(64)
    seeds = [rng.getrandbits(64) for _ in range(NULL_COUNT)]
    best, distinct, draws = {}, set(), []
    path = BULK / "typed_nulls.jsonl"
    with path.open("w", encoding="utf-8") as file:
        for i, seed in enumerate(seeds, 1):
            draw_rng = random.Random(seed)
            shuffled = []
            for panel in panels:
                lanes = tuple(lane for _, lane in panel.sites)
                original = panel.raw[1:]
                decorated = tuple(zip(lanes[PREFIX - 1:], original[PREFIX - 1:]))
                trail = shuffled_suffix(decorated, draw_rng)
                assert tuple(lane for lane, _ in trail) == lanes[PREFIX - 1:]
                candidate = (*original[:PREFIX - 1], *(glyph for _, glyph in trail))
                audit(original, candidate, lanes, PREFIX)
                shuffled.append((panel.raw[0], *candidate))
            shuffled = tuple(shuffled)
            distinct.add(shuffled)
            displacement = [sum(a != b for a, b in zip(original, draw))
                            for original, draw in zip(packet, shuffled)]
            outputs = run_menu(panels, shuffled, chart, MENU, plans)
            draws.append({"seed": seed, "changed_cells_per_body": displacement,
                          "metrics": {name: describe(rows, PREFIX) for name, rows in outputs.items()}})
            file.write(json.dumps({"replicate": i, "raw": shuffled, "outputs": outputs},
                                  ensure_ascii=False) + "\n")
            for setting, rows in outputs.items():
                for panel, text in zip(panels, rows):
                    run = longest_run(text[PREFIX:])
                    if setting not in best or run > best[setting]["suffix_run"]:
                        best[setting] = {"replicate": i, "panel": panel.name, "suffix_run": run,
                                         "text": text}
    out = BULK / "typed_null_readout.txt"
    out.write_text("\n".join(f"{key} null{row['replicate']} {row['panel']} |{row['text']}|"
                             for key, row in best.items()) + "\n", encoding="utf-8")
    receipt = {"protocol_sha256": protocol_hash(
                   "### Follow-up 1 — Preserve the physical transition types in the null"),
               "files": [identity(p) for p in (Path(__file__), path, out)],
               "distinct": len(distinct), "draws": draws, "unchanged_packets": sum(
                   not any(row["changed_cells_per_body"]) for row in draws),
               "oracle": cases, "phase_changes": phase_changes, "strong_null_sample": best,
               "replayed_null_bodies": len(MENU) * len(panels) * len(draws)}
    dump(RESULTS / "typed_null.json", receipt)
    sizes = [sum(row["changed_cells_per_body"]) for row in draws]
    print(json.dumps({"wall_seconds": perf_counter() - start, "distinct": len(distinct),
                      "displacement_range": [min(sizes), max(sizes)], "oracle": cases,
                      "replay": receipt["replayed_null_bodies"]}))


if __name__ == "__main__":
    main()
