"""Fit an unknown four-entry skip table and a three-label pool on registered copies."""

from collections import Counter
import hashlib
from itertools import combinations, product
import sys
import time

from common import CASES, GENERATED, LABELS, case_directory, dump, load, sha
from fit import maximal_runs, verified_arrows


RULES = {"law_identity": ((5, 15, 25, 35), (1, 2, 3, 4)),
         "law_reverse": ((6, 16, 26, 36), (4, 3, 2, 1))}
ARMS = ("linked", "permuted")
TABLES = tuple(product(range(1, 5), repeat=4))


def shortlist(panel):
    windows = []
    for body in panel[:6]:
        begin, end = body["span"]
        freed = end - begin - body["width"]
        counts = Counter(body["glyphs"][begin:end])
        counts = [counts[glyph] for glyph in LABELS]
        windows.append((counts, (freed + 4) // 5, (4 * freed) // 5))
    return [(a, b, c) for a, b, c in combinations(LABELS, 3)
            if all(low <= counts[a] + counts[b] + counts[c] <= high
                   for counts, low, high in windows)]


def profile(body, pool):
    runs = maximal_runs(body["glyphs"], pool)
    span = body["span"]
    cap = [4, 4, 4, 4]
    equation = [0, 0, 0, 0]
    for i, (start, stop) in enumerate(runs):
        size = stop - start
        if size > 4:
            return None
        edge = runs[i + 1][0] if i + 1 < len(runs) else len(body["glyphs"])
        if span is not None:
            for boundary in span:
                if start < boundary:
                    edge = min(edge, boundary)
            if span[0] <= start < span[1]:
                equation[size - 1] += 1
        cap[size - 1] = min(cap[size - 1], edge - stop)
        if cap[size - 1] < 1:
            return None
    target = None
    if span is not None:
        markers_inside = sum((i + 1) * count for i, count in enumerate(equation))
        target = span[1] - span[0] - body["width"] - markers_inside
    return runs, cap, equation, target


def reduce(body, pool, law):
    found = profile(body, set(pool)) if pool is not None else None
    if found is None:
        return None
    runs, cap, _, _ = found
    if any(entry > max_entry for entry, max_entry in zip(law, cap)):
        return None
    if body["span"] is None:
        return {"positions": [], "glyphs": []}
    removed = {pos for start, stop in runs for pos in range(start, stop + law[stop - start - 1])}
    positions = [pos for pos in range(*body["span"]) if pos not in removed]
    return {"positions": positions, "glyphs": [body["glyphs"][i] for i in positions]}


def allowed_tables(panel, pool):
    conditions = [profile(body, pool) for body in panel]
    if None in conditions:
        return
    bounds = [min(cap[i] for _, cap, _, _ in conditions) for i in range(4)]
    equations = {(tuple(row), target) for _, _, row, target in conditions if target is not None}
    for law in product(*(range(1, bound + 1) for bound in bounds)):
        if all(sum(count * value for count, value in zip(row, law)) == rhs for row, rhs in equations):
            yield law


def training_score(panel, pool, law):
    reductions = [reduce(body, pool, law) for body in panel]
    if None in reductions:
        return (0, 0)
    arrows = [verified_arrows(reductions[i], reductions[i + 1], panel[i]["width"]) for i in (0, 2, 4)]
    return sum(bool(count) for count in arrows), sum(arrows)


def fit(panel):
    pools = shortlist(panel)
    geometry_top = []
    copies_top = []
    model_count = 0
    digest = hashlib.sha256()
    best = (0, 0)
    for pool in pools:
        for law in allowed_tables(panel, set(pool)):
            score = training_score(panel, pool, law)
            model = (pool, law)
            model_count += 1
            if model_count == 1:
                geometry_top = [model]
            else:
                geometry_top = []
            if score > best:
                best, copies_top = score, [model]
            elif score == best and score[0]:
                copies_top.append(model)
            digest.update((",".join(map(str, (*pool, *law, *score))) + "\n").encode())
    return {"shortlist": len(pools), "model_count": model_count, "models_sha256": digest.hexdigest(),
            "copies_best": best, "copies_top": copies_top,
            "copies_winner": copies_top[0] if len(copies_top) == 1 else None,
            "geometry_winner": geometry_top[0] if geometry_top else None}


def train_path(experiment):
    return GENERATED / experiment / "law_learned.json"


def predict_path(experiment):
    return GENERATED / experiment / "law_predicted.json"


def learn(experiment):
    return [{arm: fit(load(case_directory(experiment, "training", i) / f"{arm}.json"))
             for arm in ARMS} for i in range(CASES)]


def predict(experiment):
    selected = load(train_path(experiment))
    result = []
    for case in range(CASES):
        row = {}
        for arm in ARMS:
            bodies = load(case_directory(experiment, "withheld", case) / f"{arm}.json")
            row[arm] = {}
            for mode in ("copies", "geometry"):
                model = selected[case][arm][f"{mode}_winner"]
                reductions = [reduce(body, *model) if model else None for body in bodies]
                arrows = verified_arrows(*reductions, bodies[0]["width"])
                row[arm][mode] = {"model": model, "reductions": reductions, "arrows": arrows}
        result.append(row)
    return {"training_sha256": sha(train_path(experiment)), "case": result}


def main():
    if len(sys.argv) != 3 or sys.argv[1] not in ("generate", "learn", "predict") or sys.argv[2] not in RULES:
        raise SystemExit("usage: law.py generate|learn|predict law_identity|law_reverse")
    action, experiment = sys.argv[1:]
    start = time.monotonic()
    if action == "generate":
        from generate import generate

        fragments, rule = RULES[experiment]
        generate(experiment, fragments, 2, filler_law=rule)
        path = GENERATED / experiment / "manifest.json"
    elif action == "learn":
        path = train_path(experiment)
        dump(path, learn(experiment))
    else:
        path = predict_path(experiment)
        dump(path, predict(experiment))
    print(f"{experiment} {action}: {time.monotonic() - start:.3f}s, SHA-256 {sha(path)}")


if __name__ == "__main__":
    main()
