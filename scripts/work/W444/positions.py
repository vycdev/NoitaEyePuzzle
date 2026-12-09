"""W444 follow-up A: exact compatibility margins for the frozen quotation."""

from collections import Counter, defaultdict
from importlib.util import module_from_spec, spec_from_file_location
from itertools import combinations
import random
from time import perf_counter

import replay
import screen


# Reuse W368's independent Hungarian and residual-flow computations without
# invoking its input loaders or experiment entry point.
SPEC = spec_from_file_location("w368_partitions", screen.ROOT / "scripts/work/W368/partitions.py")
assert SPEC is not None and SPEC.loader is not None
PARTITIONS = module_from_spec(SPEC)
SPEC.loader.exec_module(PARTITIONS)


def losses(tokens, cells):
    pairs = PARTITIONS.contingency(tokens, cells)
    forward = len(cells) - sum(map(max, pairs))
    reverse = len(cells) - sum(map(max, zip(*pairs)))
    gain = PARTITIONS.hungarian_gain(pairs)
    assert gain == PARTITIONS.mincost_gain(tokens, cells)
    injective = len(cells) - gain

    from_cell = defaultdict(set)
    from_token = defaultdict(set)
    for token, glyph in zip(tokens, cells):
        from_cell[glyph].add(token)
        from_token[token].add(glyph)
    assert (reverse == 0) == all(len(labels) == 1 for labels in from_cell.values())
    assert (forward == 0) == all(len(labels) == 1 for labels in from_token.values())
    assert (injective == 0) == (replay.conflict_at(tokens, cells) is None)
    return forward, reverse, injective


def tiny_audit():
    checked = 0
    for n in range(1, 6):
        patterns = PARTITIONS.tiny_partitions(n)
        for source in patterns:
            for wire in patterns:
                observed = losses(source, wire)
                expected = (
                    n - PARTITIONS.brute_kept(wire, source, False),
                    n - PARTITIONS.brute_kept(source, wire, False),
                    n - PARTITIONS.brute_kept(source, wire, True),
                )
                assert observed == expected
                checked += 1
    return checked


def audit_plants(arms):
    rng = random.Random(44420)
    tested = []
    for width, (tokens, _, _) in arms.items():
        tally = Counter(tokens)
        singletons = [i for i, token in enumerate(tokens) if tally[token] == 1]
        repeats = [i for i, token in enumerate(tokens) if tally[token] > 1]
        merge_choices = [(i, j) for i, j in combinations(singletons, 2) if j - i >= 2]
        for trial in range(12):
            mode = trial % 4
            chart = dict(zip(sorted(set(tokens)), rng.sample(range(83), len(tally))))
            if chart[tokens[0]] == 66:
                chart[tokens[0]] = next(glyph for glyph in range(83) if glyph not in chart.values())
            wire = [chart[token] for token in tokens]
            if mode in (1, 3):
                i = rng.choice(repeats)
                wire[i] = rng.choice([glyph for glyph in range(83) if glyph not in wire])
            if mode in (2, 3):
                i, j = rng.choice(merge_choices)
                wire[j] = wire[i]
            start = rng.randint(1, 112 - len(wire))
            tape = screen.make_tape(rng, wire, start)
            observed = losses(tokens, tape[start:start + len(wire)])
            assert observed == [(0, 0, 0), (1, 0, 1), (0, 1, 1), (1, 1, 2)][mode]
            tested.append({"arm": width, "mode": mode, "start": start, "losses": observed})
    return tested


def summarize(rows):
    labels = ["forward", "reverse", "injective"]
    return {"windows": len(rows), **{
        law: {"minimum": min(row[2][i] for row in rows), "exact": sum(row[2][i] == 0 for row in rows),
              "distance_counts": sorted(Counter(row[2][i] for row in rows).items())}
        for i, law in enumerate(labels)
    }}


def placement_audit():
    started = perf_counter()
    halves = replay.source_terms()
    arms = {width: replay.source_units(halves, width) for width in (1, 2)}
    tiny = tiny_audit()
    controls = audit_plants(arms)
    tapes, starts, _ = replay.physical()
    collection = {}
    for width, (tokens, cut, _) in arms.items():
        full, training = [], []
        for panel, tape in tapes.items():
            for start in range(len(tape) - len(tokens) + 1):
                wire = tape[start:start + len(tokens)]
                full.append([panel, start, losses(tokens, wire)])
                training.append([panel, start, losses(tokens[:cut], wire[:cut])])
        scopes = {}
        for label, rows in (("full", full), ("training", training)):
            scopes[label] = {"all": summarize(rows),
                             "declared": summarize([row for row in rows if row[1] in starts[row[0]]]),
                             "rows": rows}
        collection[width] = scopes
    result = {"tiny_pairs": tiny, "controls": controls, "arms": collection, "seconds": perf_counter() - started}
    screen.dump(screen.RESULTS / "positions.json", result)
    for width, scopes in collection.items():
        for label, row in scopes.items():
            print(width, label, {scope: {law: (row[scope][law]["minimum"], row[scope][law]["exact"])
                                        for law in ("forward", "reverse", "injective")}
                                 for scope in ("declared", "all")})
    print(f"{tiny} tiny pairs, {len(controls)} controlled windows, {result['seconds']:.3f}s")


if __name__ == "__main__":
    placement_audit()
