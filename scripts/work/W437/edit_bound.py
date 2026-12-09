"""Bound local source edits by chronological relaxed-chart alignment."""

from __future__ import annotations

import random
from collections import Counter
from itertools import product
from time import perf_counter

from scripts.work.W399.screen import ALPHABET, write_json
from scripts.work.W437.screen import MODES, RANKS, ROOT, canonical_digest, read_carrier, read_source, tokenize


OUT = ROOT / "results/work/W437/EDIT_BOUND.json"
CONTROL_SEED = 43720261211
LIMIT = 3
UNRESOLVED = "?"


def alignment(text, tape, cap, tagged, *, fixed_end=False):
    """Return a relaxed witness with at most cap edits, or None after exhaustive search."""
    forward, inverse = {}, {}
    n, m = len(text), len(tape)

    def visit(i, j, edits_left, prior):
        if m - j + edits_left < n - i or (fixed_end and n - i + edits_left < m - j):
            return None
        if i == n:
            return (("insert", None),) * (m - j) if fixed_end else ()
        char = text[i]
        if j < m:
            rank = tape[j]
            possible = (0, 1) if tagged and prior == UNRESOLVED else (int(tagged and prior == char),)
            for bit in possible:
                token = char, bit
                if token in forward:
                    if forward[token] != rank:
                        continue
                    tail = visit(i + 1, j + 1, edits_left, char)
                elif rank in inverse:
                    continue
                else:
                    forward[token], inverse[rank] = rank, token
                    tail = visit(i + 1, j + 1, edits_left, char)
                    del forward[token], inverse[rank]
                if tail is not None:
                    return (("keep", bit), *tail)
        if edits_left:
            tail = visit(i + 1, j, edits_left - 1, prior)
            if tail is not None:
                return (("delete", None), *tail)
            if j < m:
                tail = visit(i + 1, j + 1, edits_left - 1, UNRESOLVED)
                if tail is not None:
                    return (("substitute", None), *tail)
                tail = visit(i, j + 1, edits_left - 1, UNRESOLVED)
                if tail is not None:
                    return (("insert", None), *tail)
        return None

    return visit(0, 0, cap, None)


def verify_witness(text, tape, witness, tagged, *, fixed_end=False):
    i = j = changes = 0
    previous = None
    bound = []
    for action, bit in witness:
        if action == "keep":
            char = text[i]
            assert bit in ((0, 1) if tagged and previous == UNRESOLVED else (int(tagged and char == previous),))
            bound.append(((char, bit), tape[j]))
            previous = char
        else:
            changes += 1
            if action != "delete":
                previous = UNRESOLVED
        i += action != "insert"
        j += action != "delete"
    assert i == len(text) and j <= len(tape) and (not fixed_end or j == len(tape))
    assert len(set(bound)) == len({token for token, _ in bound}) == len({rank for _, rank in bound})
    return changes, j


def possible_at_any_budget(text, tape, maximum, tagged, *, fixed_end=False):
    for limit in range(maximum + 1):
        found = alignment(text, tape, limit, tagged, fixed_end=fixed_end)
        if found is not None:
            edits, width = verify_witness(text, tape, found, tagged, fixed_end=fixed_end)
            assert edits == limit
            return edits, width, found
    return maximum + 1, None, None


def edited_controls(lines):
    rng = random.Random(CONTROL_SEED)
    for mode, line_id, action, edits in product(MODES, range(3), ("substitute", "delete", "insert"), (1, 3)):
        original = lines[line_id]
        positions = sorted(rng.sample(range(1, len(original) - 1), edits))
        changed_letters = [rng.choice([char for char in ALPHABET if char != original[i]]) for i in positions]
        changes = dict(zip(positions, changed_letters))
        letters = []
        for i, char in enumerate(original):
            if i not in changes:
                letters.append(char)
            elif action == "substitute":
                letters.append(changes[i])
            elif action == "insert":
                letters.extend((changes[i], char))
        realized = "".join(letters)
        tokens, = tokenize((realized,), mode)
        names = sorted(set(tokens))
        chart = dict(zip(names, rng.sample(RANKS, len(names))))
        wire = tuple(chart[token] for token in tokens)
        minimum, _, witness = possible_at_any_budget(original, wire, edits, mode == "repeat", fixed_end=True)
        if minimum > edits:
            raise ValueError(f"Control exceeds planted budget: {mode} {line_id} {action} {edits}")
        yield {"mode": mode, "line_id": line_id, "action": action, "edits": edits, "positions": positions,
               "changed_letters": changed_letters, "realized": realized, "wire": wire, "chart": sorted(chart.items()),
               "minimum": minimum, "witness": witness}


def tiny_cases():
    sources = ["".join(s) for i in range(5) for s in product("AB", repeat=i)]
    ranks = [r for i in range(5) for r in product(range(3), repeat=i)]
    return sources, ranks


def main():
    began = perf_counter()
    _, lines = read_source()
    bodies, _ = read_carrier()
    tiny_sources, tiny_ranks = tiny_cases()
    tiny = []
    for mode, text, tape in product(MODES, tiny_sources, tiny_ranks):
        minimum, _, _ = possible_at_any_budget(text, tape, 2, mode == "repeat", fixed_end=True)
        tiny.append(minimum)
    controls = list(edited_controls(lines))
    all_results = {}
    for mode, line_id in product(MODES, range(3)):
        text = lines[line_id]
        table, witnesses = [], []
        for panel, body in bodies.items():
            for start in range(len(body) - len(text) + LIMIT + 1):
                tape = body[start:start + len(text) + LIMIT]
                minimum, width, witness = possible_at_any_budget(text, tape, LIMIT, mode == "repeat")
                table.append((panel, start, minimum))
                if witness is not None:
                    witnesses.append((panel, start, minimum, width, witness))
        all_results[f"{mode}:{line_id}"] = {"starts": len(table), "buckets": Counter(row[2] for row in table),
                                             "trace_sha256": canonical_digest(table), "first_five_relaxed_paths": witnesses[:5]}
    result = {"cap": LIMIT, "control_seed": CONTROL_SEED, "controls": controls, "tiny_cases": len(tiny),
              "tiny_sha256": canonical_digest(tiny), "eye": all_results, "wall_seconds": perf_counter() - began}
    write_json(OUT, result)
    print({"tiny": len(tiny), "controls": len(controls), "buckets": {k: v["buckets"] for k, v in all_results.items()},
           "wall_seconds": result["wall_seconds"]})


if __name__ == "__main__":
    main()
