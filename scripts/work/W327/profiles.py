"""Exact shared-cycle count and score optimization by visible-component profiles."""

from argparse import ArgumentParser
from dataclasses import dataclass
from fractions import Fraction
from functools import cache
from itertools import combinations
from math import factorial
from time import process_time

from audit import group_edges, literal_partitions, training_weights
from bench import BULK, OBJECTIVES, RESULTS, load, probabilities, save, score_matrices, sha, utc
from constrained import MODES, check_full_key, column_model, compare_guards, compatible, decision
from constrained import holdout, literal_graph, paths, vertices
from flat_audit import replay_metrics


@dataclass(frozen=True)
class Profile:
    weight: int | Fraction
    scores: tuple
    paths: tuple
    forced: int


UNIT = Profile(1, (0, 0), ((), ()), 0)


def merge(store, key, candidate):
    old = store.get(key)
    if old is None:
        store[key] = candidate
        return
    selected = []
    for value, path, upper, alternative in zip(candidate.scores, candidate.paths, old.scores, old.paths):
        selected.append((value, path) if value > upper or (value == upper and path < alternative)
                        else (upper, alternative))
    store[key] = Profile(
        old.weight + candidate.weight, tuple(s for s, _ in selected), tuple(p for _, p in selected),
        old.forced & candidate.forced,
    )


def multiply(x, y):
    return Profile(
        x.weight * y.weight, tuple(a + b for a, b in zip(x.scores, y.scores)),
        tuple(tuple(sorted((*a, *b))) for a, b in zip(x.paths, y.paths)), x.forced | y.forced,
    )


def reachable_components(mask, graph):
    while mask:
        seed = mask & -mask
        mask ^= seed
        pending = seed
        scope = 0
        while pending:
            bit = pending & -pending
            pending ^= bit
            scope |= bit
            label = bit.bit_length() - 1
            added = mask & graph[label]
            pending |= added
            mask ^= added
        yield scope


def solve(bodies, weights, sizes, budget, audit=False):
    started = process_time()
    limit = started + budget
    n = sum(w * count for w, count in sizes.items())
    capacity = (sizes.get(3, 0), sizes.get(4, 0))
    graph, visible = literal_graph(bodies, n) if audit else compatible(bodies, n)
    columns, ghosts, hidden_score = column_model(graph, visible, weights, sizes, audit, bodies)
    ghost_count = len(ghosts)
    adjacency = [0] * n
    by_label = [[] for _ in range(n)]
    for j, column in enumerate(columns):
        for label in column.labels:
            adjacency[label] |= column.members ^ (1 << label)
            by_label[label].append(j)
    factors = [Fraction(1, factorial(c.missing)) if audit else 6 // factorial(c.missing)
               for c in columns]
    visits = 0
    splits = 0

    def valid(t, q, observed):
        return t <= capacity[0] and q <= capacity[1] and 0 <= t * 3 + q * 4 - observed <= ghost_count

    def convolution(left, right, observed):
        combined = {}
        for (t1, q1), a in left.items():
            for (t2, q2), b in right.items():
                key = (t1 + t2, q1 + q2)
                if valid(*key, observed):
                    merge(combined, key, multiply(a, b))
        return combined

    @cache
    def profile(mask):
        nonlocal visits, splits
        visits += 1
        if process_time() > limit:
            raise TimeoutError("profile CPU cap")
        if not mask:
            return {(0, 0): UNIT}
        subgraphs = list(reachable_components(mask, adjacency))
        if len(subgraphs) > 1:
            splits += 1
            combined = {(0, 0): UNIT}
            observed = 0
            for subgraph in subgraphs:
                observed += subgraph.bit_count()
                options = profile(subgraph)
                combined = convolution(combined, options, observed)
                if not combined:
                    break
            return combined
        current = None
        vertices_here = list(vertices(mask))
        if audit:
            vertices_here.reverse()
        for label in vertices_here:
            choices = [j for j in by_label[label] if not (columns[j].members & ~mask)]
            if not choices:
                return {}
            if current is None or len(choices) < len(current):
                current = choices
        result = {}
        for j in current:
            group = columns[j]
            add_three = int(group.width == 3)
            add_four = int(group.width == 4)
            single = Profile(factors[j], group.scores, ((j,), (j,)), group.pairs)
            for (t, q), other in profile(mask ^ group.members).items():
                key = (t + add_three, q + add_four)
                if valid(*key, mask.bit_count()):
                    merge(result, key, multiply(single, other))
        return result

    try:
        frontier = profile(visible)
    except TimeoutError:
        profile.cache_clear()
        return {"status": "capped", "states": visits, "splits": splits,
                "columns": len(columns), "cpu_seconds": process_time() - started}
    common = {}
    unmapped = factorial(ghost_count)
    key_count = 0
    for (t, q), option in frontier.items():
        leftover = {3: capacity[0] - t, 4: capacity[1] - q}
        denominator = 1 if audit else 6**(t + q)
        for width, k in leftover.items():
            denominator *= factorial(width)**k * factorial(k)
        scaled = Fraction(option.weight * unmapped, denominator)
        assert scaled.denominator == 1
        key_count += scaled.numerator
        change = tuple(sum(hidden_score[w][obj] * k for w, k in leftover.items() if k)
                       for obj in range(len(OBJECTIVES)))
        add_ghosts = Profile(scaled.numerator, tuple(s + extra for s, extra in zip(option.scores, change)),
                            option.paths, option.forced)
        merge(common, 0, add_ghosts)
    result = {"status": "complete", "count": key_count, "states": visits, "splits": splits,
              "columns": len(columns), "edges_allowed": sum(g.bit_count() for g in graph) // 2,
              "visible": list(vertices(visible))}
    if key_count:
        fastest = common[0]
        assert fastest.weight == key_count
        selected = {}
        pairs = list(combinations(range(n), 2))
        for obj_index, obj in enumerate(OBJECTIVES):
            ghosts_left = iter(ghosts)
            partition = []
            remaining = dict(sizes)
            for j in fastest.paths[obj_index]:
                choice = columns[j]
                missing = [next(ghosts_left) for _ in range(choice.missing)]
                partition.append(sorted((*choice.labels, *missing)))
                remaining[choice.width] -= 1
            for width, k in remaining.items():
                for _ in range(k):
                    partition.append([next(ghosts_left) for _ in range(width)])
            assert next(ghosts_left, None) is None
            assert check_full_key(bodies, partition, n)
            selected[obj] = {"score": fastest.scores[obj_index], "groups": sorted(partition)}
        result["selected"] = selected
        result["entailed_observed_pairs"] = [pairs[j] for j in vertices(fastest.forced)]
    result["cpu_seconds"] = process_time() - started
    profile.cache_clear()
    return result


def tiny_control():
    from random import Random

    tested = complete = 0
    for i in range(72):
        widths = (3, 3) if i % 2 == 0 else (3, 4)
        n = sum(widths)
        rng = Random(32787000 + i)
        permutation = rng.sample(range(n), n)
        pools = (permutation[:3], permutation[3:])
        bodies = []
        for j in range(3):
            cursors = [0, 0]
            painted = []
            for _ in range(i % 7 + j):
                u = rng.randrange(2)
                painted.append(pools[u][cursors[u]])
                cursors[u] = (cursors[u] + 1) % widths[u]
            if j == 2 and i % 5 == 0:
                rng.shuffle(painted)
            bodies.append(painted)
        pair_menu = list(combinations(range(n), 2))
        observed = {a for b in bodies for a in b}
        weights = {obj: [rng.randint(-5, 5) if a in observed and b in observed else 0
                         for a, b in pair_menu] for obj in OBJECTIVES}
        counts = {w: widths.count(w) for w in sorted(set(widths))}
        partitions = list(literal_partitions(n, widths))
        tested += len(partitions)
        valid = [g for g in partitions if check_full_key(bodies, g, n)]
        for replay in (False, True):
            answer = solve(bodies, weights, counts, 3, replay)
            assert answer["status"] == "complete" and answer["count"] == len(valid)
            if valid:
                edges = [group_edges(g) for g in valid]
                forced = set.intersection(*edges) & set(combinations(sorted(observed), 2))
                assert forced == set(answer["entailed_observed_pairs"])
                for obj in OBJECTIVES:
                    w = dict(zip(pair_menu, weights[obj]))
                    assert answer["selected"][obj]["score"] == max(sum(w[e] for e in p) for p in edges)
        complete += 1
    return {"tiny_cases": complete, "literal_partitions": tested}


def run(mode, audit=False):
    train_path, _, cal_path, draw_path = paths(mode)
    assert sha(BULK / train_path) == load(RESULTS / draw_path)["train_sha256"]
    cal = load(RESULTS / cal_path)
    models = cal["probabilities_other_then_same"] if mode == "main" else {
        k: probabilities(v).tolist() for k, v in cal["counts"].items()}
    output = []
    for train in load(BULK / train_path)[:12]:
        started = process_time()
        arms = {}
        for arm in MODES[mode]:
            if process_time() - started >= 45.0:
                arms[arm] = {"status": "capped", "not_run_after_packet_cap": True}
                continue
            text = train["arms"][arm]
            weight = training_weights(text, models) if audit else score_matrices(text, models)
            remaining = 45 - (process_time() - started)
            arms[arm] = (solve(text, weight, {3: 25, 4: 2}, remaining, audit) if remaining > 0 else
                         {"status": "capped", "not_run_after_packet_cap": True})
        output.append({"index": train["index"], "arms": arms, "cpu_seconds": process_time() - started})
        print("profile", mode, "replay" if audit else "fit", train["index"],
              [(arm, p.get("count", p["status"])) for arm, p in arms.items()], flush=True)
    return output


def audit_prediction(fits, graded):
    cells = gaps = 0
    for mode, fit in fits.items():
        train_path, held_path, cal_path, _ = paths(mode)
        cal = load(RESULTS / cal_path)
        models = cal["probabilities_other_then_same"] if mode == "main" else {
            k: probabilities(v).tolist() for k, v in cal["counts"].items()}
        training, held = (load(BULK / name)[:12] for name in (train_path, held_path))
        for row, grade, train, truth in zip(fit, graded[mode], training, held, strict=True):
            for arm, result in grade.items():
                if not result["complete_partition"]:
                    continue
                evaluation = list(zip(truth["arms"][arm], truth["truth"][arm][5:], strict=True))
                selected = row["arms"][arm]["selected"]
                gaps += replay_metrics(train["arms"][arm], evaluation, selected, result["metrics"], models)
                cells += 1
    return {"held_gaps_checked": gaps, "eligible_cells_replayed": cells}


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("phase", choices=("qualify", "fit", "grade", "audit"))
    action = parser.parse_args().phase
    begin = utc()
    out = RESULTS / "profiles_fit.json"
    grade_file = RESULTS / "profiles_grade.json"
    if action == "qualify":
        receipt = tiny_control()
        save(RESULTS / "profiles_qualify.json", {"utc": begin, **receipt})
    elif action == "fit":
        models = {k: run(k) for k in MODES}
        save(out, {"utc_started": begin, "utc_finished": utc(), "fitted": models})
    elif action == "grade":
        grade = holdout(out)
        receipt = decision(grade)
        save(grade_file, {"utc_started": begin, "selection_sha256": sha(out),
                          "graded": grade, "decision": receipt})
        print(receipt)
    else:
        solved = load(out)["fitted"]
        known = load(RESULTS / "constrained_fit.json")["fitted"]
        second = {k: run(k, audit=True) for k in MODES}
        first_check = compare_guards(solved, second)
        for mode, rows in solved.items():
            for a, b in zip(rows, second[mode], strict=True):
                for arm, found in a["arms"].items():
                    alternate = b["arms"][arm]
                    if "selected" in found and "selected" in alternate:
                        assert found["selected"] == alternate["selected"]
        compare = compare_guards(known, solved)
        grade = load(grade_file)
        assert grade["decision"] == decision(grade["graded"])
        prediction = audit_prediction(solved, grade["graded"])
        save(RESULTS / "profiles_audit.json", {"utc_started": begin, "utc_finished": utc(),
                                             "profile_replay": first_check, "g_comparison": compare,
                                             **prediction})
        print(first_check, compare, prediction)


if __name__ == "__main__":
    main()
