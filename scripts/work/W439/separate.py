"""Separate the primitive-count and completeness requirements."""

from collections import Counter
from itertools import combinations, permutations
from math import comb
from random import Random
import time

from common import CAP, GENERATED, OUTPUT, Q, SEED, cheap, complete, native, read, total_cpu, write
from replay import cover, replay_product
from core import native as projective_menu, replay_rank
import core


popcount = getattr(int, "bit_count", lambda value: bin(value).count("1"))


def remaining_allowance():
    charges = sum(read(OUTPUT / file)[field] for file, field in (
        ("qualification.json", "cpu_seconds"), ("atlas.json", "control_budget_cpu"),
        ("controls.json", "cpu_seconds"),
    ))
    return min(480, 800 - charges)


def field_bfs(q):
    """Explicit breadth-first search of finite inversion and outer affines."""
    identity = tuple(range(q))
    inverses = [0] + [pow(x, -1, q) for x in range(1, q)]

    def affine_orbit(perm):
        return {tuple((a * x + b) % q for x in perm) for a in range(1, q) for b in range(q)}

    layer = affine_orbit(identity)
    ranks = dict.fromkeys(layer, 0)
    depth = 1
    while layer:
        frontier = set()
        for perm in layer:
            inverted = tuple(inverses[x] for x in perm)
            if inverted not in ranks:
                # Insert each whole affine orbit only once.
                new = affine_orbit(inverted)
                frontier.update(new)
                ranks.update(dict.fromkeys(new, depth))
        layer = frontier
        depth += 1
    return ranks


def full_projective(q, case, longest):
    """Return one minimum-residual projective witness and its finite factors."""
    raw = case["projective"]["rank"]
    witness = replay_rank(q, longest, raw)
    word = witness["finite_word"]
    factors = []
    centers = word["outer_inversions"][::-1]
    for i in range(0, max(1, len(centers)), 2):
        factors.append({"affine": word["affine"] if i == 0 else [1, 0],
                        "inversion_centers": centers[i:i + 2]})
    return {"minimum_rank": raw["value"], "matching_projectivities_at_minimum": raw["ties"],
            "permutation": witness["completion"],
            "product": {"rank_upper": len(centers), "factors": factors}}


def replay_bijection(q, perm, arrows, word):
    action = list(range(q))
    inverse = {x: next(y for y in range(1, q) if x * y % q == 1) for x in range(1, q)}
    inverse[0] = 0
    count = 0
    for factor in word["factors"]:
        a, b = factor["affine"]
        shifts = factor["inversion_centers"]
        assert 1 <= a < q and len(shifts) <= 2
        action = [(a * v + b) % q for v in action]
        for shift in shifts:
            action = [(inverse[(v - shift) % q] + shift) % q for v in action]
        count += len(shifts)
    assert count == word["rank_upper"]
    assert tuple(action) == tuple(perm) and sorted(action) == list(range(q))
    assert all(action[x] == y for x, y in arrows)
    return len(set((x + y) % q for x, y in enumerate(action))) == q


def triple_matrix(q, edges):
    (u, r), (v, s), (w, t) = edges
    a = (t - s) * (w - u)
    b = (t - r) * (w - v)
    raw = [(a * r - b * s) % q, (b * u * s - a * v * r) % q,
           (a - b) % q, (b * u - a * v) % q]
    normalizer = pow(next(v for v in raw if v), -1, q)
    return tuple(x * normalizer % q for x in raw)


def star_cost(q, mapping, arrows):
    forced = {mapping[x]: y for x, y in arrows}
    forced[mapping[q]] = q
    ends = []
    for start in sorted(forced.keys() - set(forced.values())):
        vertex = start
        while vertex in forced:
            vertex = forced[vertex]
        ends.append((start, vertex))
    for i, (_, tail) in enumerate(ends):
        forced[tail] = ends[(i + 1) % len(ends)][0]
    action = [forced.get(x, x) for x in range(q + 1)]
    assert sorted(action) == list(range(q + 1))
    seen = set()
    cost = 0
    for start in [q, *range(q)]:
        length = 0
        pos = start
        while pos not in seen:
            seen.add(pos)
            length += 1
            pos = action[pos]
        if length > 1:
            cost += length - 1 if start == q else length + 1
    return cost


def triple_replay(q, arrows, cap):
    needed = len(arrows) - cap
    assert needed >= 3
    matrices = Counter(triple_matrix(q, edges) for edges in combinations(arrows, 3))
    qualified = []
    inverses = [0] + [pow(x, -1, q) for x in range(1, q)]
    for matrix, votes in matrices.items():
        if votes < comb(needed, 3):
            continue
        a, b, c, d = matrix
        mapped = []
        for x in range(q + 1):
            n, m = (a, c) if x == q else ((a * x + b) % q, (c * x + d) % q)
            mapped.append(n * inverses[m] % q if m else q)
        agreements = sum(mapped[x] == y for x, y in arrows)
        assert comb(agreements, 3) == votes
        qualified.append({"matrix": matrix, "agreements": agreements,
                          "rank": star_cost(q, mapped, arrows)})
    return {"triple_matrices": len(matrices), "required_agreements": needed,
            "qualifying_projectivities": qualified,
            "compatible": any(row["rank"] <= cap for row in qualified)}


def complete_extension(q, arrows, node_limit=1_000_000, cpu_limit=35):
    """Exact cover of unused input, image and shifted-sum columns."""
    start = time.process_time()
    xs = {x for x, _ in arrows}
    ys = {y for _, y in arrows}
    sums = {(x + y) % q for x, y in arrows}
    assert len(xs) == len(ys) == len(arrows)
    if len(sums) != len(arrows):
        return {"status": "UNSAT", "nodes": 0}
    field = set(range(q))
    free_x, free_y, free_s = (sorted(field - occupied) for occupied in (xs, ys, sums))
    todo = sum(1 << c for c in free_x + [q + y for y in free_y] + [2 * q + s for s in free_s])
    triples, masks = [], []
    columns = [0] * (3 * q)
    for x in free_x:
        for y in free_y:
            s = (x + y) % q
            if s in sums:
                continue
            bit = 1 << len(triples)
            ids = (x, y + q, s + 2 * q)
            triples.append((x, y, ids))
            masks.append(sum(1 << c for c in ids))
            for c in ids:
                columns[c] |= bit
    conflicts = [columns[ids[0]] | columns[ids[1]] | columns[ids[2]] for _, _, ids in triples]
    nodes = 0
    answer = []

    class CapReached(Exception):
        pass

    def visit(available, required):
        nonlocal nodes
        if nodes == node_limit or (nodes % 128 == 0 and time.process_time() - start >= cpu_limit):
            raise CapReached
        nodes += 1
        if not required:
            return True
        choices = 0
        best = q + 1
        pool = required
        while pool:
            low = pool & -pool
            pool ^= low
            candidates = available & columns[low.bit_length() - 1]
            count = popcount(candidates)
            if count == 0:
                return False
            if count < best:
                choices = candidates
                best = count
        while choices:
            bit = choices & -choices
            choices ^= bit
            i = bit.bit_length() - 1
            answer.append(i)
            if visit(available & ~conflicts[i], required ^ masks[i]):
                return True
            answer.pop()
        return False

    try:
        sat = visit((1 << len(triples)) - 1, todo)
    except CapReached:
        return {"status": "UNKNOWN", "nodes": nodes, "cpu_seconds": time.process_time() - start}
    receipt = {"status": "SAT" if sat else "UNSAT", "nodes": nodes,
               "cpu_seconds": time.process_time() - start}
    if sat:
        union = dict(arrows)
        union.update((triples[i][0], triples[i][1]) for i in answer)
        perm = [union[x] for x in range(q)]
        verify_complete(q, perm, arrows)
        receipt["permutation"] = perm
    return receipt


def verify_complete(q, perm, pairs):
    images = [0] * q
    shift = [0] * q
    for x, y in enumerate(perm):
        images[y] += 1
        shift[(x + y) % q] += 1
    assert images == shift == [1] * q
    assert all(perm[x] == y for x, y in pairs)


def qualify_projective_and_complete():
    results = []
    for q in (5, 7):
        shortest = field_bfs(q)
        full = [tuple(enumerate(p)) for p in shortest]
        result = projective_menu(q, full, rank_only=True)
        assert all(shortest[p] == row["projective"]["rank"]["value"]
                   for p, row in zip(shortest, result))
        complete_restrictions = set()
        for p in shortest:
            if complete(q, p):
                for d in range(q + 1):
                    for xs in combinations(range(q), d):
                        complete_restrictions.add(tuple((x, p[x]) for x in xs))
        if q == 5:
            test = {tuple((x, p[x]) for x in xs) for p in shortest for d in range(q + 1)
                    for xs in combinations(range(q), d)}
        else:
            rng = Random(SEED + 3)
            population = tuple(permutations(range(q)))
            test = set()
            for d in range(q + 1):
                for _ in range(24):
                    p = rng.choice(population)
                    xs = sorted(rng.sample(range(q), d))
                    test.add(tuple((x, p[x]) for x in xs))
        for arrows in sorted(test):
            result = complete_extension(q, arrows)
            assert result["status"] == ("SAT" if arrows in complete_restrictions else "UNSAT")
        results.append({"field": q, "full_rank_checks": len(shortest), "complete_checks": len(test),
                        "max_rank": max(shortest.values())})
    return results


def noncomplete_words(rows):
    rng = Random(SEED + 4)
    domains = [[x for x, _ in row["arrows"]] for row in rows if len(row["arrows"]) == 20]
    plants = []
    assert domains
    for rank in [r for r in range(14, 18) for _ in range(4)]:
        for _ in range(1000):
            a, b = rng.randrange(1, Q), rng.randrange(Q)
            shifts = [rng.randrange(Q) for _ in range(rank)]
            value = [(a * x + b) % Q for x in range(Q)]
            for c in shifts:
                value = [(pow((y - c) % Q, Q - 2, Q) + c) % Q for y in value]
            if not complete(Q, value):
                break
        else:
            raise RuntimeError("No noncomplete control at the specified rank upper bound")
        exposed = domains[len(plants) % len(domains)]
        pairs = [(x, value[x]) for x in exposed]
        factors = [{"affine": [a, b] if i == 0 else [1, 0], "inversion_centers": shifts[i:i + 2]}
                   for i in range(0, rank, 2)]
        word = {"rank_upper": rank, "factors": factors}
        assert not replay_bijection(Q, value, pairs, word)
        plants.append({"arrows": pairs, "supplied_product": word, "full": value, "name": "noncomplete"})
    return plants


def record_collision(row):
    aligned = row["aligned"]
    for i, (x, y) in enumerate(aligned):
        for j in range(i + 1, len(aligned)):
            u, v = aligned[j]
            if x != u and (x + y - u - v) % Q == 0:
                sites = [[row["coordinates"][s][0] + k for s in range(2)] for k in (i, j)]
                return {"positions": sites, "arrows": [[x, y], [u, v]],
                        "integer_sums": [x + y, u + v], "residue": (x + y) % Q}
    return None


def p05_frontier(arrows, deadline):
    grid = []
    for cap in range(18, 41, 2):
        scores = cheap(Q, arrows, cap)
        grid.append({"cap": cap, "bounds": scores})
    for row in grid:
        if row["bounds"]["first_fail"] is not None:
            continue
        remaining = int(deadline - total_cpu())
        if remaining < 1:
            break
        [answer] = native(Q, [(row["cap"], arrows)], min(60, remaining))
        row["native"] = answer
        if answer["status"] == "SAT":
            replay_product(Q, answer["permutation"], arrows, answer["product"], row["cap"])
            break
    for row in reversed(grid):
        if row.get("native", {}).get("status") != "UNSAT":
            continue
        row["replay"] = cover(Q, arrows, row["cap"], deadline)
        assert row["replay"]["status"] != "SAT"
        if row["replay"]["status"] == "UNSAT":
            break
    last_cheap = [row for row in grid if row["bounds"]["first_fail"] is not None][-1]
    last_cheap["replay"] = cover(Q, arrows, last_cheap["cap"], deadline)
    assert last_cheap["replay"]["status"] != "SAT"
    return grid


def main():
    clock = time.monotonic()
    cpu_begin = total_cpu()
    deadline = cpu_begin + remaining_allowance()
    core.WORK = GENERATED
    rows = read(OUTPUT / "atlas.json")["rows"]
    tiny = qualify_projective_and_complete()
    controls = read(OUTPUT / "controls.json")["cohorts"]
    cards = []
    for tag in ("short", "long"):
        for row in controls[tag]:
            pairs = row["arrows"]
            supplied = row["supplied_product"]
            perm = tuple(range(Q))
            for factor in supplied["factors"]:
                a, b = factor["affine"]
                perm = tuple((a * x + b) % Q for x in perm)
                for c in factor["inversion_centers"]:
                    perm = tuple((c + pow((x - c) % Q, Q - 2, Q)) % Q for x in perm)
            assert replay_bijection(Q, perm, pairs, supplied)
            remaining = max(0, deadline - total_cpu())
            completion = complete_extension(Q, pairs, cpu_limit=min(5, remaining))
            assert completion["status"] != "UNSAT"
            cards.append({"arrows": pairs, "name": tag, "complete": completion})
    cards.extend(noncomplete_words(rows))
    eye = [{"arrows": row["arrows"], "name": row["id"]} for row in rows]
    batch = eye + cards
    scored = projective_menu(Q, [row["arrows"] for row in batch], rank_only=True)
    for card, value in zip(batch, scored):
        pairs = card["arrows"]
        witness = full_projective(Q, value, pairs)
        witness["is_complete"] = replay_bijection(Q, witness["permutation"], pairs, witness["product"])
        independent = triple_replay(Q, pairs, CAP)
        assert independent["compatible"] == (witness["minimum_rank"] <= CAP)
        if independent["compatible"]:
            assert min(r["rank"] for r in independent["qualifying_projectivities"]) == witness["minimum_rank"]
        card.update(projective=witness, triple_replay=independent)
    assert all(card["triple_replay"]["compatible"] for card in cards if card["name"] == "short")
    assert all(card["triple_replay"]["compatible"] for card in cards if card.get("supplied_product", {}).get(
        "rank_upper", CAP + 1) <= CAP)
    for spec, card in zip(rows, eye):
        collision = record_collision(spec)
        if collision:
            card["complete"] = {"status": "UNSAT", "collision": collision}
        else:
            assert spec["id"] == "P05"
            completion = complete_extension(Q, spec["arrows"],
                                            cpu_limit=min(35, max(0, deadline - total_cpu())))
            card["complete"] = completion
            card["complete_frontier"] = p05_frontier(spec["arrows"], deadline)
    write("separation.json", {"tiny": tiny, "eye": eye, "controls": cards,
                              "cpu_seconds": total_cpu() - cpu_begin,
                              "seconds": time.monotonic() - clock})


if __name__ == "__main__":
    main()
