"""Screen literal swapped cores and replicated insertions at the Eye forks."""

import csv
import hashlib
import json
import sys
from collections import Counter, defaultdict
from itertools import combinations, product
from pathlib import Path
from random import Random
from time import perf_counter
from typing import NamedTuple, Optional

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "scripts"))
from corpus import NAMES, load as load_corpus

WIDTH = 36
FLANK = 4
LENGTHS = range(3, 7)
GAPS = range(1, 4)
SEED = 20261203006
NULLS = 399
ATTEMPT_CAP = 50_000
ARMS = ("exact", "edge_change", "replicated_gap")
FORK_NODES = (
    (2, ((0, 1, 2), (3, 4, 5, 6, 7, 8))),
    (5, ((3,), (5,), (4, 6, 7, 8))),
    (9, ((4,), (6, 7, 8))),
    (20, ((6,), (7,), (8,))),
    (24, ((0,), (1,), (2,))),
)
PAIRS = sorted(
    (min(a, b), max(a, b), depth)
    for depth, children in FORK_NODES
    for left, right in combinations(children, 2)
    for a, b in product(left, right)
)
CSV_PATH = ROOT / "data/derived/trigrams.csv"
REPORT = ROOT / "notes/work/WORK_W006.md"
OUT = ROOT / "results/work/W006/screen.json"


class Layout(NamedTuple):
    a: int
    b: int
    end: int
    mark: Optional[int]


def layout(lengths, order, edge=None):
    starts = [0, 0]
    cursor = 0
    mark = None
    for core in order:
        if edge == (core, "before"):
            mark = cursor
            cursor += 1
        starts[core] = cursor
        cursor += lengths[core]
        if edge == (core, "after"):
            mark = cursor
            cursor += 1
    return Layout(*starts, cursor, mark)


def reversal_templates():
    for lengths in product(LENGTHS, repeat=2):
        order_ab = (0, 1)
        order_ba = (1, 0)
        left, right = layout(lengths, order_ab), layout(lengths, order_ba)
        yield "exact", lengths, left, right
        edges = tuple(product(range(2), ("before", "after")))
        for edited in dict.fromkeys(layout(lengths, order_ab, edge) for edge in edges):
            yield "extra", lengths, edited, right
        for edited in dict.fromkeys(layout(lengths, order_ba, edge) for edge in edges):
            yield "extra", lengths, left, edited
        for edge in edges:
            yield "substitution", lengths, layout(lengths, order_ab, edge), layout(
                lengths, order_ba, edge
            )


def gap_lengths(depth):
    return [k for k in GAPS if FLANK <= depth and depth + k + FLANK <= WIDTH]


TEMPLATES = {
    d: [t for t in reversal_templates() if d + max(t[2].end, t[3].end) <= WIDTH]
    for d, _ in FORK_NODES
}


def screen(rows, pairs):
    reversals = defaultdict(list)
    gap_groups = defaultdict(list)
    for i, j, d in pairs:
        left, right = rows[i][d:], rows[j][d:]
        for kind, (a, b), ab, ba in TEMPLATES[d]:
            core_a = left[ab.a:ab.a + a]
            if core_a != right[ba.a:ba.a + a]:
                continue
            core_b = left[ab.b:ab.b + b]
            if core_a == core_b or core_b != right[ba.b:ba.b + b]:
                continue
            if kind == "substitution" and left[ab.mark] == right[ba.mark]:
                continue
            reversals[kind].append({
                "pair": (i, j), "fork": d, "lengths": (a, b),
                "cores": (core_a, core_b),
                "left_layout": ab._asdict(), "right_layout": ba._asdict(),
                "mark_values": (None if ab.mark is None else left[ab.mark],
                                None if ba.mark is None else right[ba.mark]),
            })

        for k in gap_lengths(d):
            for short_id, long_id in ((i, j), (j, i)):
                short, long = rows[short_id], rows[long_id]
                before, after = short[d - FLANK:d], short[d:d + FLANK]
                if before == long[d - FLANK:d] and after == long[d + k:d + k + FLANK]:
                    gap_groups[d, before, long[d:d + k], after].append((short_id, long_id))

    gaps = []
    for (d, before, gap, after), directions in gap_groups.items():
        distinct_pairs = {tuple(sorted(pair)) for pair in directions}
        gaps.append({
            "fork": d, "before": before, "gap": gap, "after": after,
            "short_long_pairs": directions, "replicated": len(distinct_pairs) >= 2,
        })
    return {**{kind: reversals[kind] for kind in ("exact", "extra", "substitution")},
            "gaps": gaps}


def score(detail):
    return {
        "exact": len(detail["exact"]),
        "extra": len(detail["extra"]),
        "substitution": len(detail["substitution"]),
        "edge_change": len(detail["extra"]) + len(detail["substitution"]),
        "raw_gap": sum(len(g["short_long_pairs"]) for g in detail["gaps"]),
        "replicated_gap": sum(len(g["short_long_pairs"]) for g in detail["gaps"]
                              if g["replicated"]),
    }


def reference_count(rows, pairs):
    """Recount by deleting marks from slices, then rotating the entire sequence."""
    counts = dict.fromkeys(("exact", "extra", "substitution", "edge_change",
                            "raw_gap", "replicated_gap"), 0)
    gaps = defaultdict(list)
    for i, j, d in pairs:
        x, y = rows[i][d:], rows[j][d:]
        for a, b in product(LENGTHS, repeat=2):
            n = a + b
            plain_x, plain_y = x[:n], y[:n]

            def swapped(left, right):
                return left[:a] != left[a:] and right == left[a:] + left[:a]

            counts["exact"] += swapped(plain_x, plain_y)
            if n + 1 > len(x):
                continue
            marked_x, marked_y = x[:n + 1], y[:n + 1]
            for u in (0, a, n):
                counts["extra"] += swapped(marked_x[:u] + marked_x[u + 1:], plain_y)
            for v in (0, b, n):
                counts["extra"] += swapped(plain_x, marked_y[:v] + marked_y[v + 1:])
            for u, v in ((0, b), (a, n), (a, 0), (n, b)):
                if marked_x[u] != marked_y[v]:
                    counts["substitution"] += swapped(
                        marked_x[:u] + marked_x[u + 1:], marked_y[:v] + marked_y[v + 1:]
                    )

        for k in (1, 2, 3):
            if d < 4 or d + k + 4 > 36:
                continue
            for short, long in ((rows[i], rows[j]), (rows[j], rows[i])):
                if short[d - 4:d + 4] == long[d - 4:d] + long[d + k:d + k + 4]:
                    gaps[d, short[d - 4:d + 4], long[d:d + k]].append((i, j))

    counts["edge_change"] = counts["extra"] + counts["substitution"]
    counts["raw_gap"] = sum(map(len, gaps.values()))
    counts["replicated_gap"] = sum(len(pairs) for pairs in gaps.values() if len(set(pairs)) >= 2)
    return counts


def no_doubles(rows):
    return all(a != b for row in rows for a, b in zip(row, row[1:]))


def check_geometry(rows, pairs):
    assert all(len(row) == WIDTH for row in rows)
    assert no_doubles(rows)
    for i, j, d in pairs:
        assert rows[i][:d] == rows[j][:d] and rows[i][d] != rows[j][d]


def plants():
    prefix = tuple(range(9))
    a, b = (10, 11, 12), (20, 21, 22, 23)

    def body(fragment):
        row = prefix + fragment
        return row + tuple(range(45, 45 + WIDTH - len(row)))

    checks = {}
    for kind, left, right, marks in (
        ("exact", a + b, b + a, (None, None)),
        ("extra", a + b, b + (40,) + a, (None, 40)),
        ("substitution", (40,) + a + b, b + (41,) + a, (40, 41)),
    ):
        rows, pairs = (body(left), body(right)), [(0, 1, 9)]
        check_geometry(rows, pairs)
        detail = screen(rows, pairs)
        found = [w for w in detail[kind]
                 if w["cores"] == (a, b) and w["mark_values"] == marks]
        assert len(found) == 1
        counts = score(detail)
        assert counts == reference_count(rows, pairs)
        checks[kind] = {"rows": rows, "replayed": found[0], "counts": counts}

    for k in GAPS:
        gap = (30, 31, 32)[:k]
        after = a + (13,)
        short = body(after)
        other_short = short[:20] + (80,) + short[21:]
        rows = (short, body(gap + after), other_short)
        pairs = [(0, 1, 9), (0, 2, 20), (1, 2, 9)]
        check_geometry(rows, pairs)
        detail = screen(rows, pairs)
        expected = [g for g in detail["gaps"] if g["gap"] == gap]
        assert len(expected) == 1 and expected[0]["replicated"]
        assert expected[0]["short_long_pairs"] == [(0, 1), (2, 1)]
        counts = score(detail)
        assert counts == reference_count(rows, pairs)
        singleton = score(screen(rows[:2], pairs[:1]))
        assert singleton["raw_gap"] == 1 and singleton["replicated_gap"] == 0
        checks[f"gap_{k}"] = {"rows": rows, "replayed": expected[0], "counts": counts,
                              "singleton": singleton}

    early_a = (0, 1) + a + tuple(range(35, 66))
    early_b = (0, 1, 40) + a + tuple(range(35, 65))
    check_geometry((early_a, early_b), [(0, 1, 2)])
    assert gap_lengths(2) == [] and score(screen((early_a, early_b), [(0, 1, 2)]))["raw_gap"] == 0
    return checks


def read_eyes():
    values = {name: [] for name in NAMES}
    with CSV_PATH.open(newline="", encoding="utf-8") as handle:
        for row in csv.DictReader(handle):
            glyphs = values[row["message"]]
            assert int(row["index"]) == len(glyphs)
            glyphs.append(int(row["value"]))
    crosscheck = load_corpus()
    assert all(values[name] == crosscheck[name]["values"] for name in NAMES)
    bodies = tuple(values[name][1:] for name in NAMES)
    assert sum(map(len, bodies)) == 1027 and all(row[0] == 66 for row in bodies)
    alphabet = sorted({glyph for row in bodies for glyph in row})
    assert len(alphabet) == 83
    return tuple(tuple(row[:WIDTH]) for row in bodies), alphabet


def same_clock_signature(columns):
    return tuple(tuple(a == b for a, b in combinations(column, 2)) for column in columns)


def relabel(columns, occupied, alphabet, rng):
    output = []
    for column, labels in zip(columns, occupied):
        images = dict(zip(labels, rng.sample(alphabet, len(labels))))
        new = tuple(images[glyph] for glyph in column)
        if output and any(a == b for a, b in zip(output[-1], new)):
            return None
        output.append(new)
    return output


def matched_nulls(rows, alphabet):
    rng = Random(SEED)
    columns = tuple(zip(*rows))
    occupied = [sorted(set(column)) for column in columns]
    signature = same_clock_signature(columns)
    nulls = []
    for attempt in range(1, ATTEMPT_CAP + 1):
        new = relabel(columns, occupied, alphabet, rng)
        if new is None:
            continue
        assert same_clock_signature(new) == signature
        renamed = tuple(zip(*new))
        check_geometry(renamed, PAIRS)
        counts = score(screen(renamed, PAIRS))
        assert counts == reference_count(renamed, PAIRS)
        nulls.append(counts)
        if len(nulls) == NULLS:
            return nulls, attempt
    return nulls, ATTEMPT_CAP


def upper_tails(observed, nulls):
    exceed = {arm: sum(n[arm] >= observed[arm] for n in nulls) for arm in ARMS}
    raw = {arm: (exceed[arm] + 1) / (NULLS + 1) for arm in ARMS}
    adjusted = {}
    step = 0
    for rank, arm in enumerate(sorted(ARMS, key=raw.get)):
        step = min(1.0, max(step, (len(ARMS) - rank) * raw[arm]))
        adjusted[arm] = step
    return {arm: {"null_ge_eye": exceed[arm], "p": raw[arm], "holm": adjusted[arm],
                  "lead": observed[arm] > 0 and adjusted[arm] <= .05} for arm in ARMS}


def menu():
    assert [(i, j) for i, j, _ in PAIRS] == list(combinations(range(9), 2))
    counts = {}
    for depth, pairs in sorted(Counter(d for _, _, d in PAIRS).items()):
        by_kind = Counter(t[0] for t in TEMPLATES[depth])
        counts[depth] = {"pairs": pairs, **{k: by_kind[k] * pairs for k in by_kind},
                         "directional_gaps": 2 * len(gap_lengths(depth)) * pairs}
    fields = ("exact", "extra", "substitution", "directional_gaps")
    assert tuple(sum(d[k] for d in counts.values()) for k in fields) == (576, 3438, 2292, 108)
    return counts


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    start = perf_counter()
    menu_counts = menu()
    fixtures = plants()
    if sys.argv[1:] == ["--plants-only"]:
        print(json.dumps({key: value["counts"] for key, value in fixtures.items()}, indent=2))
        return
    assert not sys.argv[1:], "usage: opening_forks.py [--plants-only]"
    protocol = REPORT.read_bytes().split(b"## Test as fixed before running\n", 1)[1]
    protocol = protocol.split(b"## What was run\n", 1)[0]
    rows, alphabet = read_eyes()
    check_geometry(rows, PAIRS)
    detail = screen(rows, PAIRS)
    observed = score(detail)
    assert observed == reference_count(rows, PAIRS)
    nulls, attempts = matched_nulls(rows, alphabet)
    tails = upper_tails(observed, nulls) if len(nulls) == NULLS else {}
    if any(v["lead"] for v in tails.values()):
        verdict = "SIGNAL"
    elif not tails or any(observed.values()):
        verdict = "UNCLEAR"
    else:
        verdict = "NOTHING"
    result = {
        "verdict": verdict, "message_order": NAMES, "body_window": [0, WIDTH],
        "pair_forks": PAIRS, "menu_by_fork": menu_counts, "plants": fixtures,
        "eye": {"counts": observed, "witnesses": detail}, "tails": tails,
        "null": {"seed": SEED, "alphabet": alphabet, "attempt_cap": ATTEMPT_CAP,
                 "accepted": len(nulls), "rejected_adjacent_double": attempts - len(nulls),
                 "draws": nulls},
        "reference_sheets": 1 + len(nulls) + len(fixtures),
        "python_version": sys.version.split()[0],
        "sha256": {"protocol_section": hashlib.sha256(protocol).hexdigest(),
                   "script": digest(Path(__file__)), "trigrams_csv": digest(CSV_PATH),
                   "messages_json": digest(ROOT / "data/derived/messages.json")},
        "runtime_seconds": perf_counter() - start,
    }
    OUT.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"verdict": verdict, "eye": observed, "tails": tails,
                      "accepted_nulls": len(nulls), "attempts": attempts,
                      "runtime_seconds": result["runtime_seconds"]}, indent=2))


if __name__ == "__main__":
    main()
