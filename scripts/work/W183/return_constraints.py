"""Synthetic-only explanation of W183's rejected unknown-rank recombinations."""

import itertools
import json
from collections import Counter, defaultdict

import run as core


SIZE = 83
RANKS = core.ASCII32


def physical_positions():
    maps = {}
    for q in RANKS:
        _, deck = core.physical(tuple(range(SIZE)), q)
        maps[q] = tuple(deck.index(v) for v in range(SIZE))
    return maps


def returns(word, cap):
    positions = {label: [t for t, v in enumerate(word) if v == label] for label in (0, 1, 2)}
    return sorted((start, end, label) for label, places in positions.items()
                  for start, end in zip(places, places[1:]) if cap is None or end - start <= cap)


def anchored(word, cap, next_position):
    starts, finishes = {}, {}
    for first, last, label in returns(word, cap):
        assert first not in starts and last not in finishes
        starts[first] = label
        finishes[last] = label
    active, layer, sizes = [], {()}, []
    for t, _ in enumerate(word):
        ending, starting = finishes.get(t), starts.get(t)
        closing_slot = active.index(ending) if ending is not None else -1
        keep = [i for i in range(len(active)) if i != closing_slot]
        following = set()
        for path in layer:
            if closing_slot != -1:
                fixed = path[closing_slot]
                ranks = (fixed,) if fixed in RANKS else ()
            else:
                ranks = RANKS
            for q in ranks:
                if any(q == path[i] for i in keep):
                    continue
                if starting is None:
                    update = tuple(next_position[q][path[i]] for i in keep)
                else:
                    update = (*[next_position[q][path[i]] for i in keep], 1)
                following.add(update)
        layer = following
        sizes.append(len(layer))
        active = [active[i] for i in keep]
        if starting is not None:
            active.append(starting)
        if not layer:
            break
    return sizes


def rank_suffix_tables():
    tables = {}
    for distance in (2, 3):
        accepted = set()
        for keys in itertools.product(RANKS, repeat=distance):
            deck = tuple(range(SIZE))
            token = deck[1]
            for i, q in enumerate(keys):
                observed, deck = core.physical(deck, q)
                if observed == token:
                    if i + 1 == distance:
                        accepted.add(keys)
                    break
        tables[distance] = accepted
    return tables


def suffix_search(word, gap, tables):
    by_end = defaultdict(list)
    for start, end, _ in returns(word, gap):
        by_end[end].append(end - start)
    suffixes = {()}
    for t, _ in enumerate(word):
        suffixes = {keys[-(gap - 1):] for prev in suffixes for q in RANKS for keys in (prev + (q,),)
                    if all(keys[-d:] in tables[d] for d in by_end[t])}
        if not suffixes:
            return False
    return bool(suffixes)


def main():
    start, begun = core.cpu(), core.utc()
    census = json.loads((core.RESULTS / "recombine.json").read_text())
    controls = [(g["geometry"], word, verdicts) for g in census["geometries"] for word, verdicts, _ in g["cases"]]
    maps = physical_positions()
    tables = rank_suffix_tables()
    summary, cases = [], []
    for gap in (2, 3, 4, 5, None):
        stats = Counter()
        for geometry, word, (moving, fixed) in controls:
            sizes = anchored(word, gap, maps)
            feasible = sizes[-1] > 0
            assert feasible or (moving != "Y" and fixed != "Y")
            if gap in tables:
                assert feasible == suffix_search(word, gap, tables)
            if not feasible:
                cases.append({"gap": gap, "geometry": geometry, "word": word, "first_empty_event": len(sizes) - 1,
                              "layer_sizes": sizes, "negative_in_moving": moving == "N", "negative_in_fixed": fixed == "N"})
            stats[f"moving_{moving}_" + ("nonempty" if feasible else "empty")] += 1
            stats[f"fixed_{fixed}_" + ("nonempty" if feasible else "empty")] += 1
        summary.append({"max_return_gap": gap, "counts": dict(stats)})
    certificate = census["minimum_audited_certificates"][0]
    shortest = {"word": certificate["word"], "selected_returns": returns(certificate["word"], None),
                "layers": anchored(certificate["word"], None, maps)}
    core.save("return_constraints.json", {"started_utc": begun, "finished_utc": core.utc(), "summary": summary,
                                         "rank_suffix_table_sizes": {g: len(v) for g, v in tables.items()},
                                         "shortest_control": shortest, "empty_cases": cases,
                                         "total_cpu_s": round(core.cpu() - start, 6)})
    for row in summary:
        print(row)


if __name__ == "__main__":
    main()
