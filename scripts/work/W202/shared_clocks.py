"""Pair feasibility under separate letter charts and common clock bijections."""

from collections import Counter, defaultdict
from itertools import combinations, permutations, product
import json
from random import Random
from time import perf_counter

from issue_controls import orbit
from screen import HEAD, LETTERS, MOD, PANELS, RESULTS, TAILS, read_eyes


PAIR_MENU = tuple(product(combinations(range(len(PANELS)), 2), range(2), range(2)))


def nodes_and_relations(texts, bodies):
    vertices = {(panel, letter) for panel, text in enumerate(texts) for letter in text}
    same, different = [], []
    for (a, b), (x, y) in zip(zip(*texts), zip(*bodies)):
        (same if x == y else different).append(((0, a), (1, b)))
    for panel, text in enumerate(texts):
        different.extend(((panel, a), (panel, b)) for a, b in combinations(sorted(set(text)), 2))
    return vertices, same, different


def close(texts, bodies):
    vertices, same, different = nodes_and_relations(texts, bodies)
    roots = {v: v for v in vertices}
    members = {v: {v} for v in vertices}
    for u, v in same:
        a, b = roots[u], roots[v]
        if a != b:
            for entry in members.pop(b):
                roots[entry] = a
                members[a].add(entry)
    inequality = {frozenset((roots[a], roots[b])) for a, b in different}
    possible = all(len(edge) == 2 for edge in inequality)

    graph = defaultdict(set)
    for u, v in same:
        graph[u].add(v)
        graph[v].add(u)
    reachable = {}
    for vertex in vertices:
        if vertex in reachable:
            continue
        frontier = [vertex]
        path = {vertex}
        while frontier:
            new = graph[frontier.pop()] - path
            frontier.extend(new)
            path.update(new)
        for u in path:
            reachable[u] = frozenset(path)
    assert possible == all(b not in reachable[a] for a, b in different)
    if not possible:
        return None
    directly_forbidden = {frozenset((reachable[a], reachable[b])) for a, b in different}
    return roots, inequality, reachable, directly_forbidden


def predict(training, tails, observations):
    roots, inequality, reachable, directly_forbidden = training
    predictions = []
    for i, ((a, b), (x, y)) in enumerate(zip(zip(*tails), zip(*observations))):
        u, v = (0, a), (1, b)
        if u not in roots or v not in roots:
            continue
        if roots[u] == roots[v]:
            expected = True
        elif frozenset((roots[u], roots[v])) in inequality:
            expected = False
        else:
            expected = None
        proof = True if v in reachable[u] else (
            False if frozenset((reachable[u], reachable[v])) in directly_forbidden else None
        )
        assert expected == proof
        if expected is not None:
            predictions.append((i, expected, x == y))
    return predictions


def grade(training, tails, heads, issues):
    predictions = predict(training, tails, issues)
    exact = close(tuple(HEAD + tail for tail in tails), tuple(h + t for h, t in zip(heads, issues)))
    if any(want != seen for _, want, seen in predictions):
        assert exact is None
        return "forecast", predictions
    return ("full" if exact is None else "compatible"), predictions


def literal_chart_exists(texts, bodies, degree):
    symbols = [tuple(dict.fromkeys(text)) for text in texts]
    same = tuple(a == b for a, b in zip(*bodies))
    for pa, pb in product(*(permutations(range(degree), len(names)) for names in symbols)):
        ca, cb = (dict(zip(names, slots)) for names, slots in zip(symbols, (pa, pb)))
        if all((ca[a] == cb[b]) == equal for (a, b), equal in zip(zip(*texts), same)):
            return True
    return False


def small_quotient_exists(model, degree):
    if model is None:
        return False
    roots, edges, _, _ = model
    classes = sorted(set(roots.values()))
    if len(classes) <= degree:
        return True
    indices = {node: i for i, node in enumerate(classes)}
    conflicts = [tuple(indices[node] for node in edge) for edge in edges]
    return any(all(colors[a] != colors[b] for a, b in conflicts)
               for colors in product(range(degree), repeat=len(classes)))


def toy_checks():
    counts = Counter()
    for k in range(128):
        rng = Random(20261204202 + k)
        degree = 2 + k // 2 % 4
        texts = [rng.choices(LETTERS[:min(degree, 3)], k=rng.randrange(3, 10)) for _ in range(2)]
        bodies = [rng.choices(range(degree), k=len(text)) for text in texts]
        if k % 2 == 0:
            charts = [dict(zip(dict.fromkeys(text), rng.sample(range(degree), len(set(text))))) for text in texts]
            rows = [rng.sample(range(degree), degree) for _ in range(max(map(len, texts)))]
            bodies = [[rows[i][chart[letter]] for i, letter in enumerate(text)] for text, chart in zip(texts, charts)]
        actual = literal_chart_exists(texts, bodies, degree)
        assert small_quotient_exists(close(texts, bodies), degree) == actual
        assert k % 2 or actual
        counts[str(actual)] += 1
    return dict(counts)


def supplied_checks():
    output = []
    for k in range(24):
        seed = 20261204102 + k
        rng = Random(seed)
        start, issue = k % 2, k // 2 % 2
        tail = TAILS[issue]
        text = HEAD + tail
        first = tuple(dict.fromkeys(HEAD))[:6]
        all_symbols = tuple(dict.fromkeys(text))
        chart_a = dict(zip(all_symbols, rng.sample(range(MOD), len(all_symbols))))
        spare = [slot for slot in range(MOD) if slot not in {chart_a[q] for q in first}]
        discriminant = rng.choice(spare)
        chart_b = {q: chart_a[q] for q in first[:5]}
        chart_b[first[5]] = discriminant
        chart_b.update(zip((q for q in all_symbols if q not in chart_b),
                           rng.sample([slot for slot in range(MOD) if slot not in chart_b.values()],
                                      len(all_symbols) - len(chart_b))))
        rows = [rng.sample(range(MOD), MOD) for _ in range(start + len(text))]
        encoded = []
        for chart in (chart_a, chart_b):
            body = tuple(rows[start + i][chart[letter]] for i, letter in enumerate(text))
            assert tuple(rows[start + i].index(glyph) for i, glyph in enumerate(body)) == tuple(
                chart[letter] for letter in text
            )
            encoded.append(body)
        heads = tuple(body[:len(HEAD)] for body in encoded)
        issues = tuple(body[len(HEAD):] for body in encoded)
        assert heads[0] != heads[1]
        training = close((HEAD, HEAD), heads)
        assert training
        outcome, predictions = grade(training, (tail, tail), heads, issues)
        assert outcome == "compatible"
        assert len(predictions) == sum(letter in HEAD for letter in tail)
        assert all(want == seen for _, want, seen in predictions)
        bad = list(issues[1])
        first_pos, want, _ = predictions[0]
        other = issues[0][first_pos]
        bad[first_pos] = (other + 1) % MOD if want else other
        failure, wrong = grade(training, (tail, tail), heads, (issues[0], tuple(bad)))
        assert failure == "forecast" and sum(want != seen for _, want, seen in wrong) == 1
        output.append({"seed": seed, "start": start, "issue": issue, "withheld": len(predictions)})
    return output


def evaluate(corpus, training, starts, gaps, issues, detailed=False):
    stages = Counter()
    best = {}
    surviving = []
    for start in starts:
        head_end = start + len(HEAD)
        for gap in gaps:
            issue_start = head_end + gap
            for (p, q), a, b in PAIR_MENU:
                body_a, body_b = corpus[p], corpus[q]
                ends = issue_start + len(issues[a]), issue_start + len(issues[b])
                if ends[0] > len(body_a) or ends[1] > len(body_b):
                    stages["incomplete"] += 1
                    continue
                overlap = min(ends)
                if body_a[:overlap] == body_b[:overlap]:
                    stages["identical_through_overlap"] += 1
                    continue
                model = training[start, p, q]
                if model is None:
                    stages["issuer"] += 1
                    continue
                observed = body_a[issue_start:ends[0]], body_b[issue_start:ends[1]]
                heads = body_a[start:head_end], body_b[start:head_end]
                result, forecasts = grade(model, (issues[a], issues[b]), heads, observed)
                stages[result] += 1
                if result != "compatible":
                    continue
                key = start, gap, a, b, body_a[:ends[0]], body_b[:ends[1]]
                count = len(forecasts)
                best[key] = count
                if detailed:
                    common = sum(x in HEAD and y in HEAD for x, y in zip(issues[a], issues[b]))
                    surviving.append({"start": start, "gap": gap, "issues": [a, b], "panels": [PANELS[p], PANELS[q]],
                                      "withheld": count, "both_bound": common})
    return {"stages": dict(stages), "score": max(best.values(), default=0),
            "distinct_fit_prefix_pairs": len(best), "surviving": surviving}


def main():
    clock = perf_counter()
    synthetic = supplied_checks()
    toy = toy_checks()
    bodies, _ = read_eyes()
    training = {
        (start, p, q): close((HEAD, HEAD), (bodies[p][start:start + len(HEAD)], bodies[q][start:start + len(HEAD)]))
        for start in range(25) for p, q in combinations(range(len(bodies)), 2)
    }
    main_eye = evaluate(bodies, training, range(2), (0,), TAILS, detailed=True)
    expanded_eye = evaluate(bodies, training, range(25), range(25), TAILS)
    rng = Random(20261204002)
    orbits = [orbit(tail)[0] for tail in TAILS]
    maxima = [
        evaluate(bodies, training, range(2), (0,), tuple(rng.choice(draws) for draws in orbits))["score"]
        for _ in range(399)
    ]
    output = {
        "synthetic": synthetic, "toy": toy, "original_frame": main_eye, "expanded_frame": expanded_eye,
        "null_maxima": maxima, "upper_tail": [1 + sum(n >= main_eye["score"] for n in maxima), 400],
        "issuer_compatible_pairs": sum(model is not None for model in training.values()),
        "seconds": perf_counter() - clock,
    }
    (RESULTS / "shared_clocks.json").write_text(json.dumps(output, indent=2) + "\n")
    print(json.dumps({key: output[key] for key in ("toy", "original_frame", "expanded_frame",
                                                  "upper_tail", "issuer_compatible_pairs", "seconds")}))
    print("null maxima:", dict(Counter(maxima)))


if __name__ == "__main__":
    main()
