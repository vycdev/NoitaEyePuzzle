"""Independent audit of hidden pairing, certificates, and held-out predictions."""

from collections import Counter, defaultdict
from hashlib import sha256
from itertools import combinations, product
import json
from math import fsum
from statistics import mean, median
from time import perf_counter

from replay350 import BULK, RESULTS, ROOT, GLYPHS, PERIOD, LENGTHS, SOURCES
from replay350 import audit_twin, digest, difference, histogram, independent_books
from replay350 import load, log_score, normalized_pairs, phase_order, physical_panels
from replay350 import rng, sign_tail, symbolic_score
from replay_dose350 import CounterFold, literal_starts

NAMESPACE = "W350|infer"


def rebuild(case, sources, used):
    language, index = case["language"], case["index"]
    for attempt, outcome in enumerate(case["attempts"], 1):
        def stream(*parts):
            return rng(NAMESPACE, language, index, attempt, *parts)

        order = phase_order(stream("phase-pairs"))
        values = stream("shifts").sample(list(range(GLYPHS)), PERIOD // 2)
        shifts = [next(value for pair, value in zip(order, values) if pos in pair) for pos in range(PERIOD)]
        chart = list(range(GLYPHS))
        stream("glyph-order").shuffle(chart)
        forbidden = (chart.index(66) - shifts[0]) % GLYPHS
        runes = stream("runes").sample(list(range(1, 51)), len(LENGTHS))
        windows = []
        for body, (number, framed_length) in enumerate(zip(runes, LENGTHS)):
            length = framed_length - 1
            support = literal_starts(sources[number - 1], length, forbidden, shifts, used[number])
            if not support:
                assert outcome == f"empty_body_{body}"
                break
            rank = stream("start", body).randrange(len(support))
            start = support[rank]
            windows.append([number, start, start + length, len(support), rank])
        if len(windows) < 9:
            continue

        panels = physical_panels(sources, windows, shifts, chart)
        assert tuple(map(len, panels)) == LENGTHS
        assert all(panel[0] == 66 and all(a != b for a, b in zip(panel, panel[1:])) for panel in panels)
        coverage = len({c for panel in panels for c in panel[1:]})
        if coverage < GLYPHS:
            assert outcome == f"palette_{coverage}"
            continue

        assert outcome == "accepted" and attempt == len(case["attempts"])
        assert (order, shifts, chart, windows) == (case["phase_pairs_in_draw_order"], case["shifts"],
                                                  case["glyph_order"], case["windows"])
        assert normalized_pairs(order) == case["pairing"]
        assert set(Counter(shifts).values()) == {2}
        for number, lo, hi, *_ in windows:
            used[number].append((lo, hi))
        return panels
    assert case["status"] == "proposal_cap" and len(case["attempts"]) == 256
    return None


def independent_weights(panels):
    weights = [[0] * PERIOD for _ in range(PERIOD)]
    folds = [CounterFold(panels, [n for n in range(6) if n != split], [split]) for split in range(6)]
    for a, b in combinations(range(PERIOD), 2):
        factors = Counter()
        for fold in folds:
            for phase, companion in ((a, b), (b, a)):
                factors.update(fold.direction(phase, companion, 8, 8)[0])
                factors.subtract(fold.direction(phase, phase, 0, 8)[0])
        weights[a][b] = weights[b][a] = round(1_000_000 * log_score(factors))
    return weights


def verify_proof(weights, proof, remaining, target):
    """Verify that no completion on remaining vertices can exceed target."""
    rule, *fields = proof
    if rule == "empty":
        assert not remaining and target >= 0 and not fields
        return 1
    if rule == "row":
        assert len(remaining) >= 2 and not fields
        total = sum(max(weights[a][b] for b in remaining if b != a) for a in remaining)
        assert total // 2 <= target
        return 1
    if rule == "dual":
        u, v = fields
        assert len(u) == len(v) == len(remaining) >= 2
        assert all(isinstance(value, int) for value in u + v)
        for i, a in enumerate(remaining):
            for j, b in enumerate(remaining):
                if a != b:
                    assert u[i] + v[j] <= -weights[a][b]
        assert (-sum(u) - sum(v)) // 2 <= target
        return 1

    assert rule == "split"
    branch, children = fields
    assert branch in remaining
    assert sorted(vertex for vertex, _ in children) == [vertex for vertex in remaining if vertex != branch]
    cost = 1
    for other, child in children:
        rest = [vertex for vertex in remaining if vertex not in (branch, other)]
        cost += verify_proof(weights, child, rest, target - weights[branch][other])
    return cost


def witness_value(weights, pairs):
    assert all(len(pair) == 2 for pair in pairs)
    assert sorted(vertex for pair in pairs for vertex in pair) == list(range(len(weights)))
    return sum(weights[a][b] for a, b in pairs)


def independent_greedy(weights):
    free = list(range(len(weights)))
    pairs = []
    while free:
        a, b = min(combinations(free, 2), key=lambda pair: (-weights[pair[0]][pair[1]], *pair))
        free.remove(a)
        free.remove(b)
        pairs.append([a, b])
    return sorted(pairs)


def brute(weights, remaining):
    if not remaining:
        return 0
    first, *rest = remaining
    return max(weights[first][b] + brute(weights, [v for v in rest if v != b]) for b in rest)


def tiny_audit():
    from matching350 import matching

    menus = [(4, values) for values in product((-1, 0, 1), repeat=6)]
    stream = rng(NAMESPACE, "tiny-certificates")
    menus.extend((8, [stream.randrange(-8, 9) for _ in range(28)]) for _ in range(128))
    menus.append((6, [5 if a // 3 == b // 3 else -8 for a, b in combinations(range(6), 2)]))
    branched = visits = 0
    for size, values in menus:
        weights = [[0] * size for _ in range(size)]
        for (a, b), weight in zip(combinations(range(size), 2), values):
            weights[a][b] = weights[b][a] = weight
        outcome = matching(weights, cpu_cap=4, node_cap=20_000)
        assert outcome["proof"] is not None
        assert witness_value(weights, outcome["pairs"]) == brute(weights, list(range(size)))
        nodes = verify_proof(weights, outcome["proof"], list(range(size)), outcome["objective"])
        assert nodes == outcome["nodes"]
        branched += nodes > 1
        visits += nodes
    assert branched > 0
    return {"exhausted_menus": len(menus), "branched_menus": branched, "certificate_nodes": visits}


def grade(cases):
    summary = {}
    for language in SOURCES:
        cohort = [case for case in cases if case["language"] == language]
        completed = [case for case in cohort if case["status"] == "complete"]
        edition = {"complete_packets": len(completed), "arms": {}}
        for arm in ("plant", "euler"):
            rows = [case[arm] for case in completed]
            if not rows:
                continue
            metrics = {"complete_exact_searches": sum(row["exact_certificate"] for row in rows),
                       "cpu_seconds_total": sum(row["exact_cpu_seconds"] for row in rows),
                       "node_range": [min(row["exact_nodes"] for row in rows),
                                      max(row["exact_nodes"] for row in rows)]}
            for policy in ("greedy", "exact", "oracle"):
                symbols = [row["symbols"][policy] for row in rows]
                gains = [log_score(delta) / 278 for delta in symbols]
                metrics[policy] = {"gain": mean(gains), "range": [min(gains), max(gains)],
                                   "sign_tail": sign_tail(symbols)}
                if arm == "plant" and policy != "oracle":
                    pairs = [row[f"{policy}_correct_pairs"] for row in rows]
                    metrics[policy].update({"pairs_median": median(pairs), "pairs_range": [min(pairs), max(pairs)],
                                            "at_least_12": sum(n >= 12 for n in pairs),
                                            "exact_partitions": sum(n == 17 for n in pairs)})
            edition["arms"][arm] = metrics
        positive = edition["arms"].get("plant", {})
        negative = edition["arms"].get("euler", {})
        edition["qualified"] = (len(completed) == 16 and positive["complete_exact_searches"] == 16
                                and negative["complete_exact_searches"] == 16
                                and positive["exact"]["gain"] >= .02
                                and positive["exact"]["sign_tail"]["p"] <= .05
                                and negative["exact"]["gain"] < .02
                                and positive["exact"]["at_least_12"] >= 12)
        summary[language] = edition
    return summary


def main():
    begin = perf_counter()
    for path, pin in load(RESULTS / "infer_freeze.json")["sha256"].items():
        assert digest(ROOT / path) == pin, path
    selection_seal = load(RESULTS / "infer_selection_seal.json")
    score_seal = load(RESULTS / "infer_score_seal.json")
    selection_path = BULK / "infer_selection.json"
    scores_path = RESULTS / "infer_scores.json"
    training_path, holdout_path = BULK / "infer_training.json", BULK / "infer_holdout.json"
    assert digest(ROOT / "scripts/work/W350/infer350.py") == selection_seal["selector_sha256"]
    assert digest(selection_path) == selection_seal["selection_sha256"] == score_seal["selection_sha256"]
    assert digest(scores_path) == score_seal["scores_sha256"]
    assert digest(training_path) == selection_seal["train_sha256"]
    assert digest(holdout_path) == score_seal["holdout_sha256"]
    generation = load(BULK / "infer_generation.json")
    for path, pin in generation["sha256"].items():
        assert digest(BULK / path) == pin
    selected = {row["id"]: row for row in load(selection_path)}
    scores = {row["id"]: row for row in load(scores_path)}
    train = {row["id"]: row["panels"] for row in load(training_path)}
    test = {row["id"]: row["panels"] for row in load(holdout_path)}
    assert selected.keys() == scores.keys() == train.keys() == test.keys()
    assert len(train) == selection_seal["tickets"] == score_seal["tickets"]

    sources = {language: [source[:len(source) // 3] for source in independent_books(language)]
               for language in SOURCES}
    used = {language: defaultdict(list) for language in SOURCES}
    cases, used_ids = [], set()
    max_error = 0.0
    for case in load(BULK / "infer_answers.json"):
        language, index = case["language"], case["index"]
        panels = rebuild(case, sources[language], used[language])
        result = {field: case[field] for field in ("language", "index", "status")}
        result["proposals"] = len(case["attempts"])
        cases.append(result)
        if case["status"] != "complete":
            continue

        ids = case["tickets"]
        used_ids.update(ids.values())
        assert train[ids["plant"]] + test[ids["plant"]] == panels
        result["euler_changed"] = audit_twin(panels, train[ids["euler"]] + test[ids["euler"]])
        pairing = set(map(tuple, case["pairing"]))
        for arm, token in ids.items():
            assert sha256(f"{NAMESPACE}|{language}|{index}|{arm}|ticket".encode()).hexdigest()[:24] == token
            record = selected[token]
            weights = independent_weights(train[token])
            assert weights == record["weights"]
            exact = record["exact"]
            assert witness_value(weights, exact["pairs"]) == exact["objective"]
            assert exact["objective"] >= witness_value(weights, record["greedy"])
            assert independent_greedy(weights) == record["greedy"]
            certified = exact["proof"] is not None
            if certified:
                nodes = verify_proof(weights, exact["proof"], list(range(PERIOD)), exact["objective"])
                assert nodes == exact["nodes"]
            all_panels = train[token] + test[token]
            train_hist = histogram(all_panels, range(6))
            test_hist = histogram(all_panels, range(6, 9))
            assert sum(sum(row.values()) for row in test_hist) == scores[token]["heldout"] == 278
            groupings = [[[phase] for phase in range(PERIOD)], record["greedy"], exact["pairs"], case["pairing"]]
            symbols = [symbolic_score(train_hist, test_hist, groups) for groups in groupings]
            observed = scores[token]["log_probabilities"]
            assert len(observed) == 3
            error = max(abs(log_score(symbol) - value) for symbol, value in zip(symbols, observed))
            max_error = max(max_error, error)
            assert error < 1e-10
            result[arm] = {"symbols": {policy: difference(symbol, symbols[0])
                                       for policy, symbol in zip(("greedy", "exact", "oracle"), symbols[1:])},
                           "exact_nodes": exact["nodes"], "exact_cpu_seconds": exact["cpu_seconds"],
                           "exact_certificate": certified, "ticket": token,
                           "exact_correct_pairs": len(pairing & set(map(tuple, exact["pairs"]))),
                           "greedy_correct_pairs": len(pairing & set(map(tuple, record["greedy"]))),
                           "chosen_pairs": {"exact": exact["pairs"], "greedy": record["greedy"]}}
    assert used_ids == selected.keys() and len(cases) == 32
    summary = grade(cases)
    for case in cases:
        for arm in ("plant", "euler"):
            if arm in case:
                case[arm]["nats_gains"] = {policy: log_score(symbol) / 278
                                           for policy, symbol in case[arm].pop("symbols").items()}
    audit = {"grades": summary, "cases": cases, "generation": generation, "tiny": tiny_audit(),
             "max_heldout_score_error": max_error, "verified_edge_weights": len(train) * 561,
             "verified_heldout_scores": len(train) * 3, "audit_seconds": perf_counter() - begin}
    with (RESULTS / "infer_audit.json").open("x", encoding="utf-8") as handle:
        json.dump(audit, handle, separators=(",", ":"), allow_nan=False)
        handle.write("\n")
    print(json.dumps({key: value for key, value in audit.items() if key != "cases"}, indent=2))


if __name__ == "__main__":
    main()
