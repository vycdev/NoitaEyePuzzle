"""Fresh replication with context exceptions and a full holdout chart check."""

import argparse
import itertools
import random
import time
from collections import Counter, defaultdict

from common import BOOK, GENERATED, NOTE, PACKETS, RESULTS, WIDTHS, classify, digest, dump, load, utc
from context_score import exact_score, replay_costs, tiny_matching_checks, verify_certificate
from continuity import forward_continuity, literal_bank, literal_geometry, replay_chart, reverse_continuity
from generate import build_packets, disclose, encode, read_book, source_windows, top_contexts
from grade import independent_menu, independent_runes, replay_body
from infer import Budget, Capped, solve
from ladder import retained_index_replay, violations
from replay import replay_fit

ARMS = ("insertion", "contextual", "noisy_contextual", "drift")
RULES = ("position", "chart_exact", "chart_tolerant")


def blocks(text):
    words = text.split(" ")
    starts = list(itertools.accumulate([0] + [len(word) + 1 for word in words]))
    each, remainder = divmod(len(words) - 2, 5)
    assert each >= 2
    spans = []
    first = 1
    for span in range(5):
        last = first + each + (span < remainder) - 1
        spans.append((starts[first], starts[last] + len(words[last]) - 1))
        first = last + 1
    assert first == len(words) - 1
    return spans


def prepare(prefix="dense", base_seed=168300, exclusions=("primary", "dose3")):
    start = utc()
    began = time.process_time()
    occupied = defaultdict(list)
    for previous in exclusions:
        for packet in load(GENERATED / f"{previous}_answers.json")["pairs"]:
            for body in packet["bodies"]:
                rune, left, right = body["location"]
                occupied[rune].append((left, right))
    runes = read_book(BOOK)
    windows = [window for window in source_windows(runes) if len(window[3].split()) >= 12]
    contexts = top_contexts(runes)
    packets, _, failures = build_packets(windows, contexts, base_seed, PACKETS, letter_count=0, occupied=occupied)
    noise = random.Random(base_seed + 9)
    order = random.Random(base_seed + 10)
    for packet in packets:
        bodies = packet["bodies"]
        for body in bodies:
            body["glyphs"]["noisy_contextual"] = body["glyphs"]["contextual"].copy()
            body["positions"]["noisy_contextual"] = body["positions"]["contextual"]
        packet["corruptions"] = []
        for batch in (range(4), range(4, 8)):
            places = [(index, bodies[index]["positions"]["contextual"][gap] + 1, tag)
                      for index in batch for gap, tag in bodies[index]["markers"]["contextual"]]
            for index, position, tag in sorted(noise.sample(places, len(places) // 10)):
                replacement = noise.choice(sorted(set(packet["reserve"]) - {tag}))
                bodies[index]["glyphs"]["noisy_contextual"][position] = replacement
                packet["corruptions"].append([index, position, tag, replacement])
    ids = [(packet["pair"], arm) for packet in packets for arm in ARMS]
    order.shuffle(ids)
    lookup = {packet["pair"]: packet for packet in packets}
    training = []
    holdout = []
    answers = {}
    for i, (pair, arm) in enumerate(ids):
        ident = f"{prefix}-{i:03d}"
        answers[ident] = [pair, arm]
        bodies = lookup[pair]["bodies"]
        training.append({"id": ident, "cribs": [
            disclose(index, body["text"], block, body["glyphs"][arm], body["positions"][arm])
            for index, body in enumerate(bodies[:4]) for block in blocks(body["text"])
        ]})
        holdout.append({"id": ident, "bodies": [body["glyphs"][arm] for body in bodies[4:]]})
    meta = {
        "start": start, "end": utc(), "seed": base_seed, "source_windows": len(windows), "book": digest(BOOK),
        "protocol": digest(NOTE), "failures": failures, "cpu_seconds": time.process_time() - began,
    }
    dump(GENERATED / f"{prefix}_training.json", {"packets": training, "contexts": contexts, **meta})
    dump(GENERATED / f"{prefix}_holdout.json", {"packets": holdout, **meta})
    dump(GENERATED / f"{prefix}_answers.json", {"pairs": packets, "ids": answers, **meta})
    print("dense source starts", len(windows), "completed pairs", len(packets), "failures", failures)


def signature(drops):
    return tuple(tuple(positions) for positions in drops)


def capture(cribs, menu, budget):
    paths = []
    scores = []

    def observe(drops, roles, successors):
        score, certificate = exact_score(cribs, drops, menu)
        scores.append(score)
        paths.append({"drops": [list(positions) for positions in drops],
                      "roles": sorted(roles.items()), "successors": sorted(successors.items()),
                      "score": score, "certificate": certificate})
        budget.check()

    fit = solve(cribs, menu, budget, observe=observe)
    assert fit["solutions"] == len(paths) and fit["context_solutions"] == scores.count(0)
    return {**fit, "paths": paths, "min_errors": min(scores, default=None)}


def verify_capture(cribs, menu, budget, forward):
    paths = []
    certificates = {signature(path["drops"]): path for path in forward.get("paths", [])}
    scores = []

    def observe(drops, ordinary, muted, history):
        key = signature(drops)
        if forward["status"] == "complete":
            expected = certificates.pop(key)
            labels, cost = replay_costs(cribs, drops, menu)
            certificate = expected["certificate"]
            assert labels == certificate["labels"]
            optimum = verify_certificate(cost, certificate["columns"],
                                         certificate["rows_dual"], certificate["columns_dual"])
            assert optimum == expected["score"]
        else:
            optimum, _ = exact_score(cribs, drops, menu)
        scores.append(optimum)
        paths.append({"drops": [list(positions) for positions in drops],
                      "ordinary": sorted(ordinary.items()), "reserved": sorted(muted),
                      "history": {char: [sorted(cluster.items()) for cluster in groups]
                                  for char, groups in history.items()}})
        budget.check()

    fit = replay_fit(cribs, menu, budget, observe=observe)
    assert not certificates and fit["solutions"] == len(paths) and fit["context_solutions"] == scores.count(0)
    if forward["status"] == "complete":
        for key in ("solutions", "context_solutions", "forced", "possible", "local_counts"):
            assert fit[key] == forward[key]
        assert min(scores, default=None) == forward["min_errors"]
    return {**fit, "status": "complete", "paths": paths, "min_errors": min(scores, default=None)}


def fit_stage(strategy, prefix="dense", total_cap=350):
    start = utc()
    began = time.process_time()
    training_path = GENERATED / f"{prefix}_training.json"
    training = load(training_path)
    forward = load(GENERATED / f"{prefix}_fit_forward.json") if strategy == "reverse" else None
    fit_data = {}
    cache = {}
    for packet in training["packets"]:
        ident, cribs = packet["id"], packet["cribs"]
        key = tuple((crib["text"], tuple(crib["glyphs"])) for crib in cribs)
        if key not in cache:
            budget = Budget(10, began + total_cap)
            started = time.process_time()
            try:
                budget.check()
                if strategy == "forward":
                    fit = capture(cribs, training["contexts"], budget)
                else:
                    fit = verify_capture(cribs, training["contexts"], budget, forward["fits"][ident])
                budget.check()
            except Capped:
                fit = {"status": "cap"}
            fit["nodes"] = budget.nodes
            fit["cpu_seconds"] = time.process_time() - started
            cache[key] = fit
        fit_data[ident] = cache[key]
    dump(GENERATED / f"{prefix}_fit_{strategy}.json", {
        "start": start, "end": utc(), "training": digest(training_path), "cpu_seconds": time.process_time() - began,
        "unique_inputs": len(cache), "fits": fit_data,
    })
    print(strategy, "training", Counter(fit["status"] for fit in fit_data.values()))


def continuity_stage(strategy, prefix="dense", total_cap=250):
    start = utc()
    began = time.process_time()
    fit_path = GENERATED / f"{prefix}_fit_{strategy}.json"
    holdout_path = GENERATED / f"{prefix}_holdout.json"
    training_path = GENERATED / f"{prefix}_training.json"
    fits = load(fit_path)["fits"]
    cribs = {packet["id"]: packet["cribs"] for packet in load(training_path)["packets"]}
    holds = load(holdout_path)["packets"]
    results = {}
    for packet in holds:
        ident, bodies = packet["id"], packet["bodies"]
        fit = fits[ident]
        if fit["status"] != "complete":
            results[ident] = {"status": "training cap"}
            continue
        budget = Budget(8, began + total_cap)
        started = time.process_time()
        try:
            budget.check()
            lookup = forward_continuity if strategy == "forward" else reverse_continuity
            result = lookup(fit["paths"], bodies, budget)
            budget.check()
            if result["possible"]:
                replay_chart(result["chart"], result["drops"], cribs[ident], bodies)
            result["status"] = "complete"
        except Capped:
            result = {"status": "chart cap"}
        result["nodes"] = budget.nodes
        result["cpu_seconds"] = time.process_time() - started
        results[ident] = result
    dump(GENERATED / f"{prefix}_chart_{strategy}.json", {
        "start": start, "end": utc(), "fits": digest(fit_path), "holdout": digest(holdout_path),
        "cpu_seconds": time.process_time() - began, "charts": results,
    })
    print(strategy, "chart", Counter(result["status"] for result in results.values()))


def seal():
    start = utc()
    began = time.process_time()
    paths = {"training": GENERATED / "dense_training.json", "holdout": GENERATED / "dense_holdout.json"}
    for stage in ("fit", "chart"):
        for strategy in ("forward", "reverse"):
            paths[f"{stage}_{strategy}"] = GENERATED / f"dense_{stage}_{strategy}.json"
    files = {key: load(path) for key, path in paths.items()}
    for strategy in ("forward", "reverse"):
        assert files[f"fit_{strategy}"]["training"] == digest(paths["training"])
        assert files[f"chart_{strategy}"]["fits"] == digest(paths[f"fit_{strategy}"])
        assert files[f"chart_{strategy}"]["holdout"] == digest(paths["holdout"])
    cribs = {packet["id"]: packet["cribs"] for packet in files["training"]["packets"]}
    rows = {}
    for packet in files["holdout"]["packets"]:
        ident, bodies = packet["id"], packet["bodies"]
        forward, reverse = (files[f"fit_{strategy}"]["fits"][ident] for strategy in ("forward", "reverse"))
        chart, alternate = (files[f"chart_{strategy}"]["charts"][ident] for strategy in ("forward", "reverse"))
        statuses = [data["status"] for data in (forward, reverse, chart, alternate)]
        if any(status != "complete" for status in statuses):
            rows[ident] = {"status": "UNKNOWN", "stages": statuses}
            continue
        assert chart["possible"] == alternate["possible"]
        assert forward["forced"] == reverse["forced"] and forward["min_errors"] == reverse["min_errors"]
        base = classify(forward, bodies)
        set_size_density = base["without_context_veto"]
        selected = set(forward["forced"])
        held_violations = violations(selected, bodies)
        assert tuple(held_violations.values()) == retained_index_replay(selected, bodies)
        total = sum(len(crib["glyphs"]) - len(crib["text"]) for crib in cribs[ident])
        errors = forward["min_errors"]
        rows[ident] = {
            "status": "complete", "n_markers": total, "min_context_errors": errors,
            "marker_error_limit": (3 * total) // 20, "forced": forward["forced"], "possible": forward["possible"],
            "solutions": forward["solutions"], "context_solutions": forward["context_solutions"],
            "violations": held_violations, "holdout_chart": chart["possible"], "base": base,
            "rules": {
                "position": base["qualified"] and not any(held_violations.values()),
                "chart_exact": base["qualified"] and chart["possible"],
                "chart_tolerant": set_size_density and chart["possible"] and errors > (3 * total) // 20,
            },
        }
    dump(GENERATED / "dense_sealed.json", {
        "start": start, "end": utc(), "inputs": {name: digest(path) for name, path in paths.items()},
        "rows": rows, "cpu_seconds": time.process_time() - began,
    })


def grade():
    start = utc()
    began = time.process_time()
    sealed_path = GENERATED / "dense_sealed.json"
    sealed = load(sealed_path)
    for name, pin in sealed["inputs"].items():
        assert pin == digest(GENERATED / f"dense_{name}.json")
    reveal = utc()
    assert reveal >= sealed["end"]
    answers_path = GENERATED / "dense_answers.json"
    answers = load(answers_path)
    train = load(GENERATED / "dense_training.json")
    hold = load(GENERATED / "dense_holdout.json")
    training = {row["id"]: row["cribs"] for row in train["packets"]}
    holdout = {row["id"]: row["bodies"] for row in hold["packets"]}
    assert digest(BOOK) == train["book"] == answers["book"]
    runes, starts = independent_runes()
    assert independent_menu(runes) == train["contexts"]
    checks = Counter()
    pairs = {packet["pair"]: packet for packet in answers["pairs"]}
    occupied = defaultdict(list)
    for prefix in ("primary", "dose3"):
        for packet in load(GENERATED / f"{prefix}_answers.json")["pairs"]:
            for body in packet["bodies"]:
                rune, begin, end = body["location"]
                occupied[rune].append((begin, end))
    for pair in pairs.values():
        for body in pair["bodies"]:
            rune, begin, end = body["location"]
            assert 11 <= rune <= 41 and begin in starts[rune] and 120 <= end - begin <= 128
            assert runes[rune][begin:end] == body["text"] and (end == len(runes[rune]) or runes[rune][end] == " ")
            assert all(right <= begin or end <= left for left, right in occupied[rune])
            occupied[rune].append((begin, end))
            checks["source_windows_replayed"] += 1
    graded = {arm: [] for arm in ARMS}
    for ident, (pair_index, arm) in answers["ids"].items():
        pair = pairs[pair_index]
        chart = pair["chart"]
        reserve = set(pair["reserve"])
        assert {char: len(bank) for char, bank in chart.items()} == WIDTHS
        assert sorted(list(itertools.chain.from_iterable(chart.values())) + list(reserve)) == list(range(83))
        assert set(pair["context_tags"]) == set(train["contexts"]) and set(pair["context_tags"].values()) == reserve
        row = dict(sealed["rows"][ident])
        row.update({"id": ident, "pair": pair_index})
        source_texts = [body["text"] for body in pair["bodies"]]
        fit_forced = set(row.get("forced", []))
        gold_holdout_hits = gold_holdout_positions = corrupted = 0
        for index, body in enumerate(pair["bodies"]):
            cipher = body["glyphs"][arm]
            replay_arm = "contextual" if arm == "noisy_contextual" else arm
            marks = replay_body(body, replay_arm, chart, reserve, pair["context_tags"], pair["swaps"], index >= 4)
            if arm == "noisy_contextual":
                restored = list(cipher)
                seen = set()
                for body_index, position, old, new in pair["corruptions"]:
                    if body_index == index:
                        assert position in marks and position not in seen and cipher[position] == new
                        assert new in reserve and old in reserve and new != old
                        seen.add(position)
                        restored[position] = old
                assert restored == body["glyphs"]["contextual"]
                assert all(left != right for left, right in zip(cipher, cipher[1:]))
                corrupted += len(seen)
                checks["context_exceptions_replayed"] += len(seen)
            if index >= 4:
                assert holdout[ident][index - 4] == cipher
                gold_holdout_positions += len(marks)
                gold_holdout_hits += sum(cipher[position] in fit_forced for position in marks)
            else:
                views = [crib for crib in training[ident] if crib["body"] == index]
                assert len(views) == 5
                positions = body["positions"][arm]
                text = source_texts[index]
                previous = -1
                for crib in views:
                    left = positions.index(crib["start"])
                    right = positions.index(crib["stop"] - 1)
                    assert 0 < left < right < len(text) - 1 and previous < left
                    assert text[left - 1] == " " and text[right + 1] == " "
                    assert text[left:right + 1] == crib["text"] and cipher[crib["start"]:crib["stop"]] == crib["glyphs"]
                    previous = right
                    checks["training_spans_replayed"] += 1
            checks["full_body_reencodes"] += 1
            checks["ciphertext_tokens"] += len(cipher)
        if arm == "noisy_contextual":
            assert corrupted == len(pair["corruptions"])
            for left, right in ((0, 4), (4, 8)):
                assert sum(left <= c[0] < right for c in pair["corruptions"]) == sum(
                    len(body["markers"]["contextual"]) for body in pair["bodies"][left:right]) // 10
        if row["status"] == "complete":
            assert fit_forced <= reserve <= set(row["possible"])
            if arm in ("insertion", "contextual", "noisy_contextual"):
                assert row["holdout_chart"]
                assert not any(row["violations"].values())
            if arm == "contextual":
                assert row["min_context_errors"] == 0
            row["precision"] = len(fit_forced & reserve) / len(fit_forced) if fit_forced else None
            row["recall"] = len(fit_forced & reserve) / 19
            row["token_coverage"] = gold_holdout_hits / gold_holdout_positions
            row["qualified_correct"] = {
                rule: value and len(fit_forced & reserve) >= 16 and len(fit_forced & reserve) * 5 >= len(fit_forced) * 4
                for rule, value in row["rules"].items()
            }
        graded[arm].append(row)
        checks["classifications_replayed"] += 1
    summary = {}
    for arm, rows in graded.items():
        complete = [row for row in rows if row["status"] == "complete"]
        summary[arm] = {
            "complete": len(complete),
            "stable_chart": sum(row["holdout_chart"] for row in complete),
            "exact_context": sum(row["min_context_errors"] == 0 for row in complete),
            "tolerant_context": sum(row["min_context_errors"] <= row["marker_error_limit"] for row in complete),
            "rules": {rule: sum(row["qualified_correct" if arm == "insertion" else "rules"][rule] for row in complete)
                      for rule in RULES},
        }
    work_cpu = sum(load(GENERATED / f"dense_{stage}_{strategy}.json")["cpu_seconds"]
                   for strategy in ("forward", "reverse") for stage in ("fit", "chart"))
    receipt = {
        "start": start, "end": utc(), "reveal": reveal, "sealed": digest(sealed_path), "seal_time": sealed["end"],
        "train_inputs": sealed["inputs"], "answer": digest(answers_path), "protocol": train["protocol"],
        "checks": dict(checks), "summary": summary, "rows": graded,
        "generation_failures": answers["failures"], "source_windows": answers["source_windows"],
        "cpu_seconds": {"generate": answers["cpu_seconds"], "work": work_cpu, "seal": sealed["cpu_seconds"],
                        "grade": time.process_time() - began},
    }
    dump(RESULTS / "dense.json", receipt)
    print(summary)


def tiny_chart_checks():
    rng = random.Random(168312)
    widths = {"A": 2, "B": 2}
    labels = tuple(range(6))
    result_counts = Counter()
    for _ in range(96):
        sample = list(labels)
        rng.shuffle(sample)
        chart = {"A": sample[:2], "B": sample[2:4]}
        reserve = sample[4:]
        train_text = "".join(rng.choices("AB", k=rng.randrange(2, 8)))
        marks = {i: rng.choice(reserve) for i in range(len(train_text) - 1) if rng.random() < 0.3}
        glyphs, _ = encode(train_text, chart, marks)
        cribs = [{"text": train_text, "glyphs": glyphs}]
        menu = ["AA", "BB"]
        forward_paths = []
        reverse_paths = []

        def observe_forward(drops, roles, successors):
            forward_paths.append({"drops": [list(segment) for segment in drops],
                                  "roles": sorted(roles.items()), "successors": sorted(successors.items())})

        def observe_reverse(drops, roles, muted, history):
            reverse_paths.append({"drops": [list(segment) for segment in drops], "ordinary": sorted(roles.items()),
                                  "reserved": sorted(muted),
                                  "history": {char: [sorted(cluster.items()) for cluster in groups]
                                              for char, groups in history.items()}})

        solve(cribs, menu, Budget(2), widths, labels, 2, observe_forward)
        replay_fit(cribs, menu, Budget(2), widths, labels, 2, observe_reverse)
        assert {signature(path["drops"]) for path in forward_paths} == {signature(path["drops"]) for path in reverse_paths}
        bodies = []
        for _ in range(2):
            clear = "".join(rng.choices("AB", k=rng.randrange(4, 10)))
            gold, _ = encode(clear, chart, {i: rng.choice(reserve) for i in range(len(clear) - 1) if rng.random() < .2})
            if rng.random() < .5:
                gold[rng.randrange(len(gold))] = rng.choice(labels)
            bodies.append(gold)
        a = forward_continuity(forward_paths, bodies, Budget(2), widths, labels)
        b = reverse_continuity(reverse_paths, bodies, Budget(2), widths, labels)
        expected = False
        for flat in itertools.permutations(labels, 4):
            candidate = {"A": flat[:2], "B": flat[2:]}
            if not all(literal_bank(bank, bodies) for bank in candidate.values()) or not literal_geometry(set(flat), bodies):
                continue
            rejected = True
            for path in forward_paths:
                try:
                    replay_chart(candidate, path["drops"], cribs, bodies, widths, labels)
                except AssertionError:
                    continue
                rejected = False
                break
            if not rejected:
                expected = True
                break
        assert a["possible"] == b["possible"] == expected
        result_counts["oracle_cases"] += 1
        result_counts["feasible"] += expected
    return dict(result_counts)


def tiny():
    start = utc()
    began = time.process_time()
    data = {"assignment_oracle_cases": tiny_matching_checks(), "chart_oracle": tiny_chart_checks(),
            "start": start, "end": utc(), "cpu_seconds": time.process_time() - began}
    dump(GENERATED / "dense_tiny.json", data)
    print(data)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("tiny", "prepare", "train", "chart", "seal", "grade"))
    parser.add_argument("--strategy", choices=("forward", "reverse"), default="forward")
    args = parser.parse_args()
    if args.stage in ("tiny", "prepare", "seal", "grade"):
        globals()[args.stage]()
    elif args.stage == "train":
        fit_stage(args.strategy)
    else:
        continuity_stage(args.strategy)


if __name__ == "__main__":
    main()
