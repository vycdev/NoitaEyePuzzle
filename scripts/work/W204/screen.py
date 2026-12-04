"""Run the frozen W204 controls or the one registered Eye comparison."""

import argparse
import json
from pathlib import Path
from time import perf_counter

from family import GROUPS, analyze


ROOT = Path(__file__).resolve().parents[3]
DEGREE = 83
PANELS = (("east3", 4, 24), ("west3", 5, 23))
LITERALS = (r'[Ip-\-q6CRHG"[', r'@+23K3qJ$^)NQ@')
WIDTH = 14


def trace_rows(left, right, labels_left, labels_right, names, starts):
    rows = []
    for (ends, labels, name, start) in zip(
        (left, right), (labels_left, labels_right), names, starts
    ):
        for offset, label in enumerate(labels):
            rows.append({
                "letter": label,
                "panel": name,
                "from_index": start + offset - 1,
                "to_index": start + offset,
                "edge": [ends[offset], ends[offset + 1]],
            })
    return rows


def trace_analysis(rows):
    by_letter = {}
    for row in rows:
        by_letter.setdefault(row["letter"], []).append(row)
    return [
        {"letter": label, "transitions": moves, **analyze(DEGREE, [r["edge"] for r in moves])}
        for label, moves in sorted(by_letter.items())
    ]


def kept(result):
    return [group for group, survives in result["groups"].items() if survives]


def named_controls():
    def affine(a, b):
        return [(x, (a * x + b) % DEGREE) for x in range(DEGREE)]

    odd = [(0, 1), (1, 0)] + [(x, x) for x in range(2, DEGREE)]
    overpacked = [(0, 0)]
    for start, stop in ((1, 29), (29, 56), (56, 83)):
        overpacked.extend((x, x + 1) for x in range(start, stop - 1))

    return (
        ("empty", [], GROUPS),
        ("duplicate_edge_is_consistent", [(7, 9), (7, 9)], GROUPS),
        ("shared_input_splits", [(7, 9), (7, 10)], ()),
        ("distinct_inputs_merge", [(7, 9), (8, 9)], ()),
        ("identity", affine(1, 0), GROUPS),
        ("translation", affine(1, 7), GROUPS),
        ("reflection", affine(-1, 7), ("D", "AGL", "S")),
        ("order_41_multiplier", affine(4, 7), ("index_two", "AGL", "A", "S")),
        ("order_82_multiplier", affine(2, 7), ("AGL", "S")),
        ("closed_2_cycle", [(0, 1), (1, 0)], ("D", "AGL", "A", "S")),
        ("closed_3_cycle", [(0, 1), (1, 2), (2, 0)], ("A", "S")),
        ("two_fixed_points_plus_move", [(0, 0), (1, 1), (2, 3)], ("A", "S")),
        ("fixed_point_and_open_path", [(0, 0), (1, 2), (2, 3)],
         ("index_two", "AGL", "A", "S")),
        ("two_41_cycles_cannot_pack_paths", overpacked, ("AGL", "A", "S")),
        ("unique_even_completion", affine(1, 7)[:-1], GROUPS),
        ("unique_odd_completion", odd[:-1], ("S",)),
        ("two_free_images_can_fix_parity", odd[:-2], ("A", "S")),
        ("full_odd_completion", odd, ("S",)),
    )


def planted_traces():
    def affine(a, b):
        return [(a * x + b) % DEGREE for x in range(DEGREE)]

    even = list(range(DEGREE))
    even[:3] = [1, 2, 0]
    odd = list(range(DEGREE))
    odd[:2] = [1, 0]
    second_moves = dict(zip(GROUPS, (
        affine(1, 5), affine(-1, 7), affine(4, 7), affine(2, 7), even, odd
    )))
    word = [0, 1, 0, 2, 0, 1, 2, 0, 1, 1, 2, 0, 2, 2]
    plants = []
    for group, second in second_moves.items():
        bank = [affine(1, 1), second, affine(1, -3)]

        def encode(initial):
            states = [initial]
            for letter in word:
                states.append(bank[letter][states[-1]])
            return states

        rows = trace_rows(encode(0), encode(29), word, word, ("left", "right"), (1, 1))
        letters = trace_analysis(rows)
        assert all(result["groups"][group] for result in letters), group
        plants.append({"group": group, "bank": bank, "letters": letters})
    return plants


def controls():
    maps = []
    for name, edges, expected in named_controls():
        result = analyze(DEGREE, edges)
        assert kept(result) == list(expected), (name, kept(result), expected)
        maps.append({"name": name, "edges": edges, "expected": expected, "result": result})

    # Equal within-message pattern (ABCA), with a literal merge and split at B.
    rows = trace_rows((9, 0, 1, 2, 0), (11, 3, 1, 4, 3), range(4), range(4),
                      ("left", "right"), (1, 1))
    contradiction = trace_analysis(rows)
    assert [r["letter"] for r in contradiction if r["conflicts"]["same_output"]] == [1]
    assert [r["letter"] for r in contradiction if r["conflicts"]["same_input"]] == [2]
    return {"map_controls": maps, "plants": planted_traces(), "paired_control": contradiction}


def eye():
    data = json.loads((ROOT / "data/derived/messages.json").read_text(encoding="utf-8"))["messages"]
    traces = []
    for (name, engine_id, start), expected in zip(PANELS, LITERALS):
        message = data[name]
        states = message["values"][start - 1:start + WIDTH]
        assert message["engine_id"] == engine_id and len(states) == WIDTH + 1, name
        assert "".join(chr(v + 32) for v in states[1:]) == expected, name
        traces.append(states)
    names = tuple(name for name, _, _ in PANELS)
    starts = tuple(start for _, _, start in PANELS)
    rows = trace_rows(*traces, range(WIDTH), range(WIDTH), names, starts)
    letters = trace_analysis(rows)
    return {
        "framing": {"eye_windows_full_half_open": [[name, start, start + WIDTH]
                                                  for name, _, start in PANELS],
                    "source_literals_ascii_plus_32": LITERALS,
                    "shared_event_classes": WIDTH},
        "letters": letters,
        "pair_compatible_by_group": {
            group: all(letter["groups"][group] for letter in letters) for group in GROUPS
        },
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode", choices=("controls", "eye"))
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    start = perf_counter()
    result = controls() if args.mode == "controls" else eye()
    result["seconds"] = perf_counter() - start
    args.output.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
