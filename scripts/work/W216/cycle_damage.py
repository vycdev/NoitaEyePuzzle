"""W216 follow-up H: bounded common-coordinate damage under arbitrary cycles."""

from collections import Counter
from itertools import combinations, product
from random import Random
from time import perf_counter

from advances import rotating_null
from cycle_filter import build_geometry, check, replay_equations
from replay import HOLDOUT, LENGTHS, NAMES, RANKS, core_positions
from screen import OUT, PAIRS, fill_body, has_no_double, read_csv, shuffle_bodies, without_frame, write_json


WIDTH = 20
PAIRED_POSITIONS = tuple(combinations(range(WIDTH), 2))
INCIDENT = tuple(sum(1 << bit for bit, pair in enumerate(PAIRED_POSITIONS) if pos in pair)
                 for pos in range(WIDTH))


def partition_mask(tape):
    positions = {}
    for i, glyph in enumerate(tape):
        positions.setdefault(glyph, []).append(i)
    return sum(PAIR_BITS[i, j] for group in positions.values() for i, j in combinations(group, 2))


PAIR_BITS = {pair: 1 << bit for bit, pair in enumerate(PAIRED_POSITIONS)}


def covers(conflicts, width=WIDTH):
    available = tuple(range(width))
    output = set()

    def visit(remaining, removed, budget):
        if not remaining:
            for size in range(budget + 1):
                for further in combinations((i for i in available if i not in removed), size):
                    output.add(tuple(sorted((*removed, *further))))
            return
        if not budget:
            return
        edge_id = (remaining & -remaining).bit_length() - 1
        for position in PAIRED_POSITIONS[edge_id]:
            visit(remaining & ~INCIDENT[position], (*removed, position), budget - 1)

    visit(conflicts, (), 2)
    return output


def direct_conflicts(rows):
    return {edge for edge in combinations(range(len(rows[0])), 2)
            if len({row[edge[0]] == row[edge[1]] for row in rows}) > 1}


def brute_covers(edges, width=WIDTH):
    return {candidate for size in range(3) for candidate in combinations(range(width), size)
            if all(a in candidate or b in candidate for a, b in edges)}


def test_toys(rng):
    for _ in range(256):
        length = rng.randrange(3, 10)
        rows = [rng.choices(range(6), k=length) for _ in range(4)]
        edges = direct_conflicts(rows)
        mask = sum(PAIR_BITS[edge] for edge in edges)
        assert covers(mask, width=length) == brute_covers(edges, width=length)
        tapes = [partition_mask(row) for row in rows]
        assert mask == (tapes[0] ^ tapes[1]) | (tapes[0] ^ tapes[2]) | (tapes[0] ^ tapes[3])


def retained_check(rows, points, removed, audit):
    retained = tuple(i for i in range(len(points)) if i not in removed)
    chosen = tuple(points[i] for i in retained)
    words = tuple(tuple(row[i] for i in retained) for row in rows)
    status = check(words, chosen)
    if audit:
        assert status == replay_equations(words, chosen)
    return status


def exterior(cores, points):
    return {name: {i for i, (t, _) in enumerate(points)
                   if LENGTHS[NAMES.index(name)] - 40 + t not in cores[name]}
            for name in HOLDOUT}


def census(bodies, geometry, cores, audit=False):
    tails = {name: body[-40:] for name, body in bodies.items()}
    packet = {}
    for order, layouts in geometry.items():
        stats = Counter()
        surviving = []
        for gaps, points, holds in layouts:
            words = {name: tuple(tail[t] for t, _ in points) for name, tail in tails.items()}
            masks = {name: partition_mask(word) for name, word in words.items()}
            outside = exterior(cores, points)
            for ha, hb in holds:
                if tails[ha][points[0][0]:] == tails[hb][points[0][0]:]:
                    stats["identical holdout tail"] += len(PAIRS)
                    continue
                for ta, tb in PAIRS:
                    membership = (ta, tb, ha, hb)
                    base = masks[ta]
                    conflicts = (base ^ masks[tb]) | (base ^ masks[ha]) | (base ^ masks[hb])
                    possible = covers(conflicts)
                    if audit:
                        current = tuple(words[name] for name in membership)
                        exact_conflicts = direct_conflicts(current)
                        assert conflicts == sum(PAIR_BITS[edge] for edge in exact_conflicts)
                        assert possible == brute_covers(exact_conflicts)
                    if not possible:
                        stats["no shared cover"] += 1
                        continue
                    legal = [gone for gone in sorted(possible, key=lambda x: (len(x), x))
                             if len(outside[ha].difference(gone)) >= 8 and len(outside[hb].difference(gone)) >= 8]
                    if not legal:
                        stats["insufficient exterior cover"] += 1
                        continue
                    observations = tuple(words[name] for name in membership)
                    winners = []
                    for gone in legal:
                        status = retained_check(observations, points, gone, audit)
                        if status == "unresolved":
                            winners.append(gone)
                    if winners:
                        stats["surviving row"] += 1
                        if audit:
                            surviving.append([gaps, membership, winners])
                    else:
                        stats["cycle contradiction"] += 1
        assert sum(stats.values()) == sum(len(holds) * len(PAIRS) for _, _, holds in layouts)
        packet[order] = {"counts": dict(stats), "witnesses": surviving}
    return packet


def plants(rng, cores, geometry):
    records = []
    planted = ("E2", "W3", "E4", "E5")
    for order, index in product(geometry, range(12)):
        wanted = (index + 1, 0, 0)
        points = next(points for gaps, points, _ in geometry[order] if gaps == wanted)
        letter_order = sorted(set(letter for _, letter in points))
        for _ in range(10_000):
            chart = dict(zip(letter_order, rng.sample(RANKS, len(letter_order))))
            clean_ranks = tuple((chart[letter] + t) % 83 for t, letter in points)
            if len(set(clean_ranks)) == WIDTH:
                break
        else:
            raise RuntimeError("no supplied distinct-rank cycle chart")
        cycle = rng.sample(RANKS, len(RANKS))
        phases = dict(zip(planted, rng.sample(RANKS, len(planted))))
        readings = {name: tuple(cycle[(rank + phases[name]) % 83] for rank in clean_ranks)
                    for name in planted}
        damage = index % 3
        altered = list(readings["E4"])
        pairs = ((0, 2), (4, 6))[:damage]
        removed = tuple(i for i, _ in pairs)
        for i, j in pairs:
            altered[i] = altered[j]
        bodies = {}
        for name, n in zip(NAMES, LENGTHS):
            prescribed = {0: 66}
            if name in readings:
                tape = altered if name == "E4" else readings[name]
                prescribed |= {n - 40 + t: glyph for (t, _), glyph in zip(points, tape)}
            bodies[name] = fill_body(rng, n, prescribed)
        assert all(has_no_double(body) for body in bodies.values())
        observed = tuple(tuple(bodies[name][-40 + t] for t, _ in points) for name in planted)
        edges = direct_conflicts(observed)
        options = brute_covers(edges)
        assert min(map(len, options)) == damage
        assert retained_check(observed, points, removed, True) == "unresolved"
        masks = exterior(cores, points)
        assert all(len(masks[n].difference(removed)) >= 8 for n in planted[2:])
        records.append({"order": order, "gaps": wanted, "damage": damage, "removed": removed})
    return records


def null_study(bodies, geometry, cores, seed, rotate):
    rng = Random(seed)
    scores = Counter()
    for _ in range(199):
        packet = rotating_null(bodies, rng) if rotate else shuffle_bodies(bodies, rng, False)[0]
        fit = census(packet, geometry, cores)
        counts = tuple(row["counts"].get("surviving row", 0) for row in fit.values())
        scores[counts] += 1
    return {"combined_counts": [[counts, n] for counts, n in sorted(scores.items())],
            "seed": seed}


def main():
    start = perf_counter()
    rng = Random(2161224)
    cores = core_positions()
    geometry = build_geometry(cores)
    test_toys(rng)
    controls = plants(rng, cores, geometry)
    bodies = without_frame(read_csv(False))
    eye = census(bodies, geometry, cores, audit=True)
    print({order: row["counts"] for order, row in eye.items()}, flush=True)
    histogram = null_study(bodies, geometry, cores, 2161225, False)
    rotation = null_study(bodies, geometry, cores, 2161226, True)
    write_json(OUT / "cycle_damage.json", {
        "eye": eye, "toys": 256, "plants": controls, "histogram": histogram,
        "rotation": rotation, "seconds": perf_counter() - start,
    })


if __name__ == "__main__":
    main()
