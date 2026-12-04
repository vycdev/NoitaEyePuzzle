"""Minimum fixed-alignment damage for four shared homophonic predictions."""

import argparse
from collections import Counter, defaultdict
from hashlib import sha256
from itertools import combinations, product
from pathlib import Path
import random
from string import ascii_uppercase
from time import perf_counter

from alias_repair import PAIR_KEYS, SETTINGS, independent_minimum, minimum_erasure, oracle_ok
import replay
from run import file_hash, write_json
from screen import FLOOR, FORM_IDS, FORMS, MARKER, PANELS, ROOT, common_prefix, read_direct


TINY_SEED = 253226651
LETTERS = frozenset(ascii_uppercase)


def optimum(left, a, right, b, cut, begin, reserved):
    baseline = minimum_erasure(left + right, a + b, reserved)
    total = defaultdict(Counter)
    for letter, glyph in zip(left + right, a + b):
        total[glyph][letter] += 1
    overlap = set(zip(a[:cut], left[:cut])) & set(zip(b[begin:], right[begin:]))
    weights = defaultdict(dict)
    for glyph, letter in overlap:
        if letter in LETTERS and glyph != reserved:
            weights[glyph][letter] = max(total[glyph].values()) - total[glyph][letter]
    states = {frozenset(): 0}
    for _, options in sorted(weights.items()):
        updated = states.copy()
        for used, cost in states.items():
            if len(used) == FLOOR:
                continue
            for letter, extra in options.items():
                if letter in used:
                    continue
                new = used | {letter}
                value = cost + extra
                updated[new] = min(updated.get(new, value), value)
        states = updated
    incremental = min((value for used, value in states.items() if len(used) == FLOOR), default=None)
    return baseline, max(map(len, states)), None if incremental is None else baseline + incremental


def verify_cost(left, a, right, b, cut, begin, reserved):
    baseline = independent_minimum(left + right, a + b, reserved)
    graph = defaultdict(set)
    for i, j in product(range(cut), range(begin, len(right))):
        if left[i] in LETTERS and left[i] == right[j] and a[i] == b[j] and a[i] != reserved:
            graph[left[i]].add(a[i])
    source = left + right
    values = a + b
    weights = {}
    for letter, glyphs in graph.items():
        for glyph in glyphs:
            group = tuple(source[i] for i, g in enumerate(values) if g == glyph)
            weights[letter, glyph] = max(map(group.count, set(group))) - group.count(letter)
    for n in range(min(FLOOR, len(graph)), 0, -1):
        extras = (
            sum(weights[c, g] for c, g in zip(letters, chosen))
            for letters in combinations(sorted(graph), n)
            for chosen in product(*(sorted(graph[c]) for c in letters))
            if len(set(chosen)) == n
        )
        best = min(extras, default=None)
        if best is not None:
            return baseline, n, baseline + best if n == FLOOR else None
    return baseline, 0, None


def exhaustive(left, a, right, b, cut, begin, reserved):
    observed = a + b
    source = left + right
    peak = 0
    best = None
    for drops in range(len(source) + 1):
        for removed in combinations(range(len(source)), drops):
            word = tuple(c for i, c in enumerate(source) if i not in removed)
            glyphs = tuple(g for i, g in enumerate(observed) if i not in removed)
            if oracle_ok(word, glyphs, reserved):
                training = {(a[i], left[i]) for i in range(cut) if i not in removed}
                late = {(b[i], right[i]) for i in range(begin, len(right)) if len(a) + i not in removed}
                score = len({c for _, c in training & late if c in LETTERS})
                peak = max(peak, score)
                if score >= FLOOR:
                    return FLOOR, drops
    return peak, best


def control_cases():
    rng = random.Random(TINY_SEED)
    for i in range(48):
        words = tuple("".join(rng.choices("ABCD", k=rng.randint(2, 5))) for _ in range(2))
        left, right = words
        a, b = tuple(tuple(rng.choices((0, 1, 2, 3, 66), k=len(word))) for word in words)
        yield left, a, right, b, rng.randrange(len(left) + 1), rng.randrange(len(right) + 1), MARKER if i % 2 else None
    for i in range(48):
        names = rng.sample("ABCDE", 5)
        glyphs = rng.sample(range(8), 4)
        chart = dict(zip(names[:4], glyphs))
        chart[names[4]] = glyphs[3]
        left = "".join(names[:4] + [names[4], names[4]])
        right = "".join(rng.sample(names[:4], 4) + [names[4], names[4]])
        a, b = (tuple(chart[c] for c in word) for word in (left, right))
        yield left, a, right, b, 4, 0, MARKER if i % 2 else None


def check_controls():
    outcomes = Counter()
    for case in control_cases():
        direct = optimum(*case)
        assert direct == verify_cost(*case)
        _, support, cost = direct
        assert (support, cost) == exhaustive(*case)
        if cost is None:
            outcomes["impossible"] += 1
        else:
            outcomes[f"incremental_{cost - direct[0]}"] += 1
    assert sum(outcomes.values()) == 96
    assert sum(v for k, v in outcomes.items() if k.startswith("incremental_") and k != "incremental_0") >= 48
    return dict(outcomes)


def run(bodies, raw, setting):
    words = FORMS if setting.spaces else tuple(word.replace(" ", "") for word in FORMS)
    rows = []
    for first, left, second, right in PAIR_KEYS:
        word_a, word_b = words[left], words[right]
        limit = 2 * len(word_a) // 3
        late = common_prefix(word_a, word_b)
        a = bodies[first][setting.start:setting.start + len(word_a)]
        b = bodies[second][setting.start:setting.start + len(word_b)]
        direct = optimum(word_a, a, word_b, b, limit, late, setting.reserved)
        raw_a = tuple(raw[first][i] for i in range(setting.start + 1, setting.start + 1 + len(word_a)))
        raw_b = tuple(raw[second][i] for i in range(setting.start + 1, setting.start + 1 + len(word_b)))
        assert (a, b) == (raw_a, raw_b)
        other_limit = len(word_a) - (len(word_a) + 2) // 3
        other_late = next((i for i, (x, y) in enumerate(zip(word_a, word_b)) if x != y),
                          min(len(word_a), len(word_b)))
        assert direct == verify_cost(word_a, raw_a, word_b, raw_b, other_limit, other_late, setting.reserved)
        base, support, cost = direct
        rows.append((PANELS[first], FORM_IDS[left], PANELS[second], FORM_IDS[right], base, support, cost))
    return rows


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--started-utc", required=True)
    args = parser.parse_args()
    clock = perf_counter()
    note = (ROOT / "notes/work/WORK_W253.md").read_text()
    protocol = note.split("### Follow-up 4 — Exact damage bound for four predictions\n", 1)[1]
    protocol = protocol.split("\nPending.\n", 1)[0].split("\n#### Outcome\n", 1)[0]
    controls = check_controls()
    raw, bodies = read_direct()
    independent_raw, _ = replay.read_physical()
    assert raw == independent_raw
    eye = {setting.name: run(bodies, independent_raw, setting) for setting in SETTINGS}
    write_json("support_bound.json", {
        "started_utc": args.started_utc, "seconds": perf_counter() - clock,
        "script_sha256": file_hash(Path(__file__)), "protocol_sha256": sha256(protocol.encode()).hexdigest(),
        "control_seed": TINY_SEED, "controls": controls,
        "columns": ("first_panel", "first_form", "second_panel", "second_form",
                    "baseline", "support_ceiling_capped_at_four", "minimum_with_four_support"),
        "eye": eye,
    })
    for name, rows in eye.items():
        costs = [row[-1] for row in rows if row[-1] is not None]
        print(name, "eligible", len(costs), "min", min(costs, default=None),
              "baseline", min(row[4] for row in rows))
    print(f"Controls {controls}. Elapsed {perf_counter() - clock:.3f}s")


if __name__ == "__main__":
    main()
