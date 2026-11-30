"""Verify space placement, the legacy solver, and the physical puzzle replay."""

from collections import Counter
from itertools import product
from time import process_time

from sc2112_model import SharedOpening, new_solver
from sc2112_search import N, READERS, SIZES, WORD_CLASS, replay_pattern
from sc2112_toys import key_rows, make_origins, patterns, relation

from ss2118_model import FixedOpening
from ss2118_spaces import new_walk, placement_count


def space_flags(pattern, space):
    return tuple(a == space for a in pattern)


def audit_toy(bf, toy, check):
    n, readers, fork = (toy[k] for k in ("n", "reader_count", "fork"))
    sizes, word_class = tuple(toy["sizes"]), tuple(toy["word_class"])
    glyphs, planted = toy["glyphs"], toy["seed_prefix"]
    tree = bf.Tree.build(5, 2, lambda a, b, t: t < fork)
    space = readers - 1
    all_patterns = list(patterns(tree, readers, word_class))
    rows = key_rows(n, readers, *sizes)
    counts = {p: sum(relation(make_origins(tree, p, sites, pull, n), glyphs, n)
                     for sites, pull in rows) for p in all_patterns}
    assert sum(counts.values()) == toy["complete_key_and_pattern_witnesses"], toy["toy"]
    assert len(counts) * len(rows) == toy["exhaustive_origins"]
    maximum, minimum = word_class

    def valid_placement(flags):
        if any(flags[i] and flags[j] for i, prior in enumerate(tree.siblings) for j in prior):
            return False
        for path in tree.paths:
            row = [flags[i] for i in path]
            words = "".join(" " if flag else "L" for flag in row).split(" ")
            if (row[0] or row.count(True) < minimum or
                    any(len(w) > maximum or not w and j < len(words) - 1 for j, w in enumerate(words))):
                return False
        return True

    raw = {flags for flags in product((False, True), repeat=len(glyphs)) if valid_placement(flags)}
    assert len(raw) == placement_count(tree, word_class), toy["toy"]
    projection, walk = new_walk(tree, glyphs, word_class, check, Counter())
    with projection:
        offered = list(walk.placements())
    assert len(offered) == len(set(offered)) and set(offered) <= raw
    assert all(space_flags(p, space) in offered for p, count in counts.items() if count)
    verdicts = Counter()
    for placement in offered:
        brute = any(count for p, count in counts.items() if space_flags(p, space) == placement)
        with new_solver() as sat:
            model = FixedOpening(tree, glyphs, n, readers, sizes, word_class, placement, sat, check)
            found, witness = model.solve()
        assert found == brute, (toy["toy"], placement, brute, found)
        if found:
            replay_pattern(tree, glyphs, witness, sizes, word_class)
            assert space_flags(witness["pattern"], space) == placement
    with new_solver() as sat:
        legacy = SharedOpening(tree, glyphs, n, readers, sizes, word_class, sat, check)
        for k in range(len(planted) + 1):
            check()
            prefix = planted[:k]
            canonical = bf.canonical(prefix, space)
            brute = any(count for p, count in counts.items()
                        if bf.canonical(p[:k], space) == canonical)
            old, _ = legacy.solve(legacy.pattern_assumptions(prefix))
            found = False
            for placement in offered:
                if placement[:k] != space_flags(prefix, space):
                    continue
                with new_solver() as inner:
                    model = FixedOpening(tree, glyphs, n, readers, sizes, word_class, placement, inner, check)
                    found, witness = model.solve(model.pattern_assumptions(prefix))
                if found:
                    replay_pattern(tree, glyphs, witness, sizes, word_class)
                    assert bf.canonical(witness["pattern"][:k], space) == canonical
                    assert space_flags(witness["pattern"], space) == placement
                    break
            assert found == old == brute, (toy["toy"], k, found, old, brute)
            verdicts["satisfiable" if found else "unsatisfiable"] += 1
    assert verdicts == toy["verdicts"], toy["toy"]
    return dict(toy=toy["toy"], role=toy["role"], verdicts=verdicts, raw_placements=len(raw),
                outer_survivors=len(offered), outer_contradicted=len(raw) - len(offered),
                exhaustive_bank_move_pattern_combinations=toy["exhaustive_origins"])


def audit_true(tree, fixture, check):
    start = process_time()
    key = fixture["key"]
    assert key["advance"] == 1
    label_space = READERS - 1
    gauge = key["sites"][-1]
    reset = key["physical"][gauge:] + key["physical"][:gauge]
    pull = [(key["row"][(p + gauge) % N] - gauge) % N for p in range(N)]
    sites = [(p - gauge) % N for p in key["sites"]]
    glyphs, path = tree.gather(fixture["glyphs"]), tree.gather(fixture["plain"])
    placement = space_flags(path, label_space)
    projection, walk = new_walk(tree, glyphs, WORD_CLASS, check, Counter())
    with projection:
        assert list(walk.placements(dict(enumerate(placement)))) == [placement]
    with new_solver() as sat:
        model = FixedOpening(tree, glyphs, N, READERS, SIZES, WORD_CLASS, placement, sat, check)
        assumptions = model.key_assumptions(reset, pull, sites)
        assumptions.extend(model.hits[j][sites[a]] for j, a in enumerate(path))
        valid, witness = model.solve(assumptions)
        assert valid and space_flags(witness["pattern"], label_space) == placement
        replay_pattern(tree, glyphs, witness)
        assert all(witness["sites"][a] == sites[b] for a, b in zip(witness["pattern"], path, strict=True))
        assert witness["reset"] == reset and witness["pull"] == pull
    return dict(status="WITNESS", unique_opening_cells=len(glyphs),
                total_opening_cells=sum(map(len, tree.paths)), cpu_s=round(process_time() - start, 6),
                spaces=sum(placement))
