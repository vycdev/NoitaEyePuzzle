"""Measure exact class inference when one anchored training span can be wrong."""

import argparse
import random
import time
from collections import Counter, defaultdict
from fractions import Fraction

from common import GENERATED, LABELS, NOTE, RESULTS, WIDTHS, density_target, digest, dump, load, utc
from context_score import exact_score, replay_costs, verify_certificate
from continuity import forward_continuity, replay_chart, reverse_continuity
from dense import ARMS, prepare as prepare_dense
from grade import independent_runes, replay_body
from infer import Budget, Capped, MUTE, enumerate_window, merge_chart
from replay import chart_oracle, join_literal, reverse_paths

RULES = ("exact", "one_omission")
EXCLUSIONS = ("primary", "dose3", "dense", "lexicon")


def prepare():
    start = utc()
    began = time.process_time()
    prepare_dense("annotation_base", 168600, EXCLUSIONS)
    base_train = load(GENERATED / "annotation_base_training.json")
    base_hold = load(GENERATED / "annotation_base_holdout.json")
    base_answers = load(GENERATED / "annotation_base_answers.json")
    training = {row["id"]: row["cribs"] for row in base_train["packets"]}
    holds = {row["id"]: row["bodies"] for row in base_hold["packets"]}
    offsets = random.Random(168611)
    order = random.Random(168612)
    by_pair = {pair: ident for ident, (pair, arm) in base_answers["ids"].items() if arm == "insertion"}
    edits = {}
    for pair in sorted(by_pair):
        chosen = []
        for body_index in offsets.sample(range(4), 2):
            window = 5 * body_index + offsets.randrange(5)
            if pair < 12:
                text = training[by_pair[pair]][window]["text"]
                pos = offsets.choice([i for i in range(1, len(text) - 1) if text[i] != " "])
                replacement = offsets.choice([letter for letter in WIDTHS if letter not in (text[pos], " ")])
                chosen.append({"kind": "typo", "window": window, "character": pos,
                               "original": text[pos], "replacement": replacement})
            else:
                chosen.append({"kind": "anchor", "window": window})
        edits[pair] = chosen
    menu = [(ident, count) for ident in training for count in range(3)]
    order.shuffle(menu)
    packets, holdout = [], []
    truth_ids = {}
    for index, (base_id, count) in enumerate(menu):
        pair, arm = base_answers["ids"][base_id]
        ident = f"annotation-{index:03d}"
        cribs = [crib.copy() for crib in training[base_id]]
        for edit in edits[pair][:count]:
            crib = cribs[edit["window"]]
            if edit["kind"] == "typo":
                position = edit["character"]
                text = crib["text"]
                assert text[position] == edit["original"]
                crib["text"] = text[:position] + edit["replacement"] + text[position + 1:]
            else:
                crib["stop"] -= 1
                crib["glyphs"] = crib["glyphs"][:-1]
        packets.append({"id": ident, "cribs": cribs})
        holdout.append({"id": ident, "bodies": holds[base_id]})
        truth_ids[ident] = [base_id, pair, arm, count]
    meta = {
        "start": start, "end": utc(), "seed": 168600, "failures": base_answers["failures"],
        "book": base_answers["book"], "protocol": digest(NOTE), "cpu_seconds": time.process_time() - began,
    }
    dump(GENERATED / "annotation_training.json", {"packets": packets, "contexts": base_train["contexts"], **meta})
    dump(GENERATED / "annotation_holdout.json", {"packets": holdout, **meta})
    dump(GENERATED / "annotation_answers.json", {"ids": truth_ids, "edits": edits, **meta})


def forward_paths(cribs, menu, budget, observe, widths=WIDTHS, reserve=19):
    local = [enumerate_window(crib, widths, reserve, menu, budget) for crib in cribs]
    limits = {**widths, MUTE: reserve}
    order = sorted(range(len(local)), key=lambda index: (len(local[index]), index))
    drops = [None] * len(cribs)

    def visit(depth, roles, successors, omitted):
        budget.visit()
        if depth == len(order):
            observe(drops, roles, successors)
            return
        index = order[depth]
        if not omitted:
            drops[index] = None
            visit(depth + 1, roles, successors, True)
        for option in local[index]:
            budget.visit()
            merged = merge_chart(roles, successors, option, limits)
            if merged is not None:
                drops[index] = list(option.dropped)
                visit(depth + 1, *merged, omitted)

    visit(0, {}, {}, False)


def audit_paths(cribs, menu, budget, observe, widths=WIDTHS, labels=LABELS, reserve=19):
    local = [reverse_paths(crib, widths, reserve, menu, budget) for crib in cribs]
    for omitted in [None] + list(range(len(cribs))):
        indices = [index for index in range(len(cribs)) if index != omitted]

        def recover(drops, roles, muted, history):
            expanded = [None] * len(cribs)
            for index, removed in zip(indices, drops):
                expanded[index] = list(removed)
            observe(expanded, roles, muted, history)

        join_literal([cribs[index] for index in indices], [local[index] for index in indices],
                     widths, labels, reserve, menu, budget, recover)


def signature(drops):
    return tuple(tuple(positions) if positions is not None else None for positions in drops)


def retained(cribs, drops):
    return ([crib for crib, removed in zip(cribs, drops) if removed is not None],
            [removed for removed in drops if removed is not None])


def capture_paths(cribs, menu, budget, compared=None):
    rows = []
    references = None
    if compared is not None and compared["status"] == "complete":
        references = {signature(row["drops"]): row for row in compared["all_paths"]}

    def forward_observe(drops, roles, successors):
        keep, kept_drops = retained(cribs, drops)
        n_markers = sum(map(len, kept_drops))
        score, certificate = exact_score(keep, kept_drops, menu)
        rows.append({
            "drops": drops.copy(), "roles": sorted(roles.items()), "successors": sorted(successors.items()),
            "score": score, "markers": n_markers, "certificate": certificate,
        })
        budget.check()

    def reverse_observe(drops, roles, muted, history):
        keep, kept_drops = retained(cribs, drops)
        n_markers = sum(map(len, kept_drops))
        if references is not None:
            reference = references.pop(signature(drops))
            labels, costs = replay_costs(keep, kept_drops, menu)
            cert = reference["certificate"]
            assert labels == cert["labels"]
            score = verify_certificate(costs, cert["columns"], cert["rows_dual"], cert["columns_dual"])
            assert score == reference["score"] and n_markers == reference["markers"]
            assert dict(reference["roles"]) == ({label: None for label in muted} | roles)
        else:
            score, _ = exact_score(keep, kept_drops, menu)
        rows.append({
            "drops": drops.copy(), "ordinary": sorted(roles.items()), "reserved": sorted(muted),
            "history": {char: [sorted(cluster.items()) for cluster in groups] for char, groups in history.items()},
            "score": score, "markers": n_markers,
        })
        budget.check()

    if compared is None:
        forward_paths(cribs, menu, budget, forward_observe)
    else:
        audit_paths(cribs, menu, budget, reverse_observe)
        assert not references
    return rows


def labels_by_path(path):
    if "roles" in path:
        return dict(path["roles"])
    return dict(path["ordinary"]) | {glyph: None for glyph in path["reserved"]}


def training_summary(paths, labels=LABELS, reserve=19):
    if not paths:
        return {"paths": 0, "forced": [], "possible": [], "minimum_context_error": None,
                "context_possible": False}
    forced = set(labels)
    possible = set()
    lowest = min(Fraction(path["score"], path["markers"]) if path["markers"] else Fraction(0)
                 for path in paths)
    for path in paths:
        roles = labels_by_path(path)
        reserves = {label for label, role in roles.items() if role is None}
        unobserved = set(labels) - roles.keys()
        still_needed = reserve - len(reserves)
        forced.intersection_update(reserves | unobserved if still_needed == len(unobserved) else reserves)
        possible.update(reserves | unobserved if still_needed else reserves)
    return {
        "paths": len(paths), "forced": sorted(forced), "possible": sorted(possible),
        "minimum_context_error": [lowest.numerator, lowest.denominator],
        "context_possible": lowest <= Fraction(3, 20),
    }


def train(strategy):
    start = utc()
    began = time.process_time()
    path = GENERATED / "annotation_training.json"
    data = load(path)
    compare = load(GENERATED / "annotation_fit_forward.json") if strategy == "reverse" else None
    records, cache = {}, {}
    total_cap = 180 if strategy == "forward" else 185
    for packet in data["packets"]:
        ident, cribs = packet["id"], packet["cribs"]
        fingerprint = tuple((crib["text"], tuple(crib["glyphs"])) for crib in cribs)
        if fingerprint not in cache:
            started = time.process_time()
            budget = Budget(8, began + total_cap)
            try:
                budget.check()
                target = compare["fits"][ident] if compare is not None else None
                paths = capture_paths(cribs, data["contexts"], budget, target)
                exact = [entry for entry in paths if None not in entry["drops"]]
                row = {"status": "complete", "all_paths": paths,
                       "exact": training_summary(exact), "one_omission": training_summary(paths)}
                if target is not None and target["status"] == "complete":
                    assert all(row[rule] == target[rule] for rule in RULES)
                budget.check()
            except Capped:
                row = {"status": "cap"}
            row["cpu_seconds"] = time.process_time() - started
            cache[fingerprint] = row
        records[ident] = cache[fingerprint]
    dump(GENERATED / f"annotation_fit_{strategy}.json", {
        "start": start, "end": utc(), "training": digest(path), "cpu_seconds": time.process_time() - began,
        "unique_inputs": len(cache), "fits": records,
    })
    print(strategy, "annotation fit", Counter(row["status"] for row in records.values()))


def chart(strategy):
    start = utc()
    began = time.process_time()
    fit_path = GENERATED / f"annotation_fit_{strategy}.json"
    holdout_path = GENERATED / "annotation_holdout.json"
    training_path = GENERATED / "annotation_training.json"
    fits = load(fit_path)["fits"]
    cribs = {packet["id"]: packet["cribs"] for packet in load(training_path)["packets"]}
    holds = load(holdout_path)["packets"]
    lookup = forward_continuity if strategy == "forward" else reverse_continuity
    results = {}
    for packet in holds:
        ident, tapes = packet["id"], packet["bodies"]
        fit = fits[ident]
        if fit["status"] != "complete":
            results[ident] = {"status": "training cap"}
            continue
        budget = Budget(6, began + 90)
        started = time.process_time()
        try:
            budget.check()
            path_list = fit["all_paths"]
            direct = [path for path in path_list if None not in path["drops"]]
            witness = lookup(direct, tapes, budget)
            if witness["possible"]:
                extra = witness
            else:
                extra = lookup([path for path in path_list if None in path["drops"]], tapes, budget)
            budget.check()
            for report in (witness, extra):
                if report["possible"]:
                    keep, drops = retained(cribs[ident], report["drops"])
                    replay_chart(report["chart"], drops, keep, tapes)
            results[ident] = {"status": "complete", "exact": witness["possible"], "one_omission": extra["possible"]}
        except Capped:
            results[ident] = {"status": "chart cap"}
        results[ident]["cpu_seconds"] = time.process_time() - started
    dump(GENERATED / f"annotation_chart_{strategy}.json", {
        "start": start, "end": utc(), "fit": digest(fit_path), "holdout": digest(holdout_path),
        "cpu_seconds": time.process_time() - began, "charts": results,
    })
    print(strategy, "annotation chart", Counter(row["status"] for row in results.values()))


def seal():
    start = utc()
    began = time.process_time()
    names = ("training", "holdout", "fit_forward", "fit_reverse", "chart_forward", "chart_reverse")
    paths = {part: GENERATED / f"annotation_{part}.json" for part in names}
    data = {part: load(path) for part, path in paths.items()}
    for method in ("forward", "reverse"):
        assert data[f"fit_{method}"]["training"] == digest(paths["training"])
        assert data[f"chart_{method}"]["fit"] == digest(paths[f"fit_{method}"])
        assert data[f"chart_{method}"]["holdout"] == digest(paths["holdout"])
    rows = {}
    for packet in data["holdout"]["packets"]:
        ident, bodies = packet["id"], packet["bodies"]
        fits = [data[f"fit_{method}"]["fits"][ident] for method in ("forward", "reverse")]
        charts = [data[f"chart_{method}"]["charts"][ident] for method in ("forward", "reverse")]
        stages = [row["status"] for row in fits + charts]
        if any(stage != "complete" for stage in stages):
            rows[ident] = {"status": "UNKNOWN", "stages": stages}
            continue
        reports = {}
        for rule in RULES:
            assert fits[0][rule] == fits[1][rule]
            assert charts[0][rule] == charts[1][rule]
            fit = fits[0][rule]
            selected = set(fit["forced"])
            density = sum(glyph in selected for body in bodies for glyph in body) / sum(map(len, bodies))
            density_ok = abs(density - density_target(list(map(len, bodies)))) <= .04
            qualified = bool(fit["paths"] and len(selected) >= 16 and density_ok
                             and not fit["context_possible"] and charts[0][rule])
            reports[rule] = {**fit, "stable_chart": charts[0][rule], "density": density,
                             "density_pass": density_ok, "qualified": qualified}
        rows[ident] = {"status": "complete", **reports}
    dump(GENERATED / "annotation_sealed.json", {
        "start": start, "end": utc(), "inputs": {name: digest(path) for name, path in paths.items()},
        "rows": rows, "cpu_seconds": time.process_time() - began,
    })


def verify_originals(truth, base_train, holds):
    runes, starts = independent_runes()
    sources = defaultdict(list)
    for prefix in EXCLUSIONS:
        for packet in load(GENERATED / f"{prefix}_answers.json")["pairs"]:
            for body in packet["bodies"]:
                rune, left, right = body["location"]
                sources[rune].append((left, right))
    packets = {case["pair"]: case for case in truth["pairs"]}
    for packet in packets.values():
        for body in packet["bodies"]:
            rune, left, right = body["location"]
            assert 11 <= rune <= 41 and left in starts[rune] and 120 <= right - left <= 128
            assert runes[rune][left:right] == body["text"]
            assert all(end <= left or right <= start for start, end in sources[rune])
            sources[rune].append((left, right))
    count = Counter()
    for ident, (pair, arm) in truth["ids"].items():
        packet = packets[pair]
        reserve = set(packet["reserve"])
        assert sorted(set(reserve).union(*packet["chart"].values())) == list(LABELS)
        for i, body in enumerate(packet["bodies"]):
            replay_arm = "contextual" if arm == "noisy_contextual" else arm
            tags = packet["context_tags"]
            changed_at = replay_body(body, replay_arm, packet["chart"], reserve, tags, packet["swaps"], i >= 4)
            cipher = body["glyphs"][arm]
            if arm == "noisy_contextual":
                baseline = body["glyphs"]["contextual"]
                assert {pos for pos, (clean, noisy) in enumerate(zip(baseline, cipher)) if clean != noisy} <= changed_at
                assert all(cipher[pos] in reserve for pos in changed_at)
            if i >= 4:
                assert holds[ident][i - 4] == cipher
            else:
                views = [crib for crib in base_train[ident] if crib["body"] == i]
                positions = body["positions"][arm]
                assert len(views) == 5
                previous = -1
                for crib in views:
                    start = positions.index(crib["start"])
                    stop = positions.index(crib["stop"] - 1)
                    assert previous < start < stop and start > 0 and stop < len(body["text"]) - 1
                    assert body["text"][start - 1] == body["text"][stop + 1] == " "
                    assert crib["text"] == body["text"][start:stop + 1]
                    assert crib["glyphs"] == cipher[crib["start"]:crib["stop"]]
                    previous = stop
                    count["original_spans"] += 1
            count["full_bodies"] += 1
            count["ciphertext_tokens"] += len(cipher)
    return count


def grade():
    start = utc()
    began = time.process_time()
    seal_path = GENERATED / "annotation_sealed.json"
    locked = load(seal_path)
    for part, pin in locked["inputs"].items():
        assert pin == digest(GENERATED / f"annotation_{part}.json")
    reveal = utc()
    assert reveal >= locked["end"]
    truth = load(GENERATED / "annotation_answers.json")
    base = load(GENERATED / "annotation_base_answers.json")
    base_training = {row["id"]: row["cribs"] for row in load(GENERATED / "annotation_base_training.json")["packets"]}
    base_hold = {row["id"]: row["bodies"] for row in load(GENERATED / "annotation_base_holdout.json")["packets"]}
    training = {row["id"]: row["cribs"] for row in load(GENERATED / "annotation_training.json")["packets"]}
    holds = {row["id"]: row["bodies"] for row in load(GENERATED / "annotation_holdout.json")["packets"]}
    counts = verify_originals(base, base_training, base_hold)
    base_pairs = {packet["pair"]: packet for packet in base["pairs"]}
    tables = {str(dose): {arm: [] for arm in ARMS} for dose in range(3)}
    for ident, (source_id, pair, arm, dose) in truth["ids"].items():
        assert holds[ident] == base_hold[source_id]
        assert [pair, arm] == base["ids"][source_id]
        edits = {edit["window"]: edit for edit in truth["edits"][str(pair)][:dose]}
        assert len(edits) == dose and len({window // 5 for window in edits}) == dose
        for index, (new, original) in enumerate(zip(training[ident], base_training[source_id])):
            if index not in edits:
                assert new == original
            elif edits[index]["kind"] == "typo":
                mismatch = [i for i, (before, after) in enumerate(zip(original["text"], new["text"]))
                            if before != after]
                edit = edits[index]
                assert len(original["text"]) == len(new["text"]) and mismatch == [edit["character"]]
                assert new["text"][mismatch[0]] == edit["replacement"] != edit["original"]
                assert {key: value for key, value in new.items() if key != "text"} == {
                    key: value for key, value in original.items() if key != "text"
                }
            else:
                assert new["stop"] == original["stop"] - 1 and new["glyphs"] == original["glyphs"][:-1]
                assert all(new[key] == original[key] for key in ("body", "start", "text"))
            counts["disclosed_spans"] += 1
        row = dict(locked["rows"][ident])
        row.update({"id": ident, "pair": pair, "error_kind": "typo" if pair < 12 else "anchor"})
        if row["status"] == "complete":
            reserve = set(base_pairs[pair]["reserve"])
            assert set(row["one_omission"]["forced"]) <= set(row["exact"]["forced"]) or not row["exact"]["paths"]
            for rule in RULES:
                fit = row[rule]
                selected = set(fit["forced"])
                if dose == 0 or (dose == 1 and rule == "one_omission"):
                    assert selected <= reserve <= set(fit["possible"])
                    if arm != "drift":
                        assert fit["stable_chart"]
                hits = len(selected & reserve)
                fit["correct"] = fit["qualified"] and hits >= 16 and hits * 5 >= len(selected) * 4
                fit["recall"] = hits / 19
        tables[str(dose)][arm].append(row)
        counts["classifications_replayed"] += 1
    summary = {}
    for dose, arms in tables.items():
        summary[dose] = {}
        for arm, rows in arms.items():
            complete = [row for row in rows if row["status"] == "complete"]
            summary[dose][arm] = {"complete": len(complete), "rules": {
                rule: {
                    "any_fit": sum(row[rule]["paths"] > 0 for row in complete),
                    "chart": sum(row[rule]["stable_chart"] for row in complete),
                    "calls": sum(row[rule]["correct" if arm == "insertion" else "qualified"] for row in complete),
                    "typo_calls": sum(row[rule]["correct" if arm == "insertion" else "qualified"]
                                      for row in complete if row["error_kind"] == "typo"),
                    "anchor_calls": sum(row[rule]["correct" if arm == "insertion" else "qualified"]
                                        for row in complete if row["error_kind"] == "anchor"),
                }
                for rule in RULES
            }}
    durations = {part: load(GENERATED / f"annotation_{part}.json")["cpu_seconds"]
                 for part in ("fit_forward", "fit_reverse", "chart_forward", "chart_reverse")}
    durations.update(generate=truth["cpu_seconds"], seal=locked["cpu_seconds"], grade=time.process_time() - began)
    dump(RESULTS / "annotation.json", {
        "start": start, "end": utc(), "answer_reveal": reveal, "seal_time": locked["end"],
        "seal": digest(seal_path), "protocol": truth["protocol"], "cpu_seconds": durations,
        "checks": dict(counts), "summary": summary, "rows": tables, "failures": truth["failures"],
    })
    print(summary)


def tiny():
    start = utc()
    began = time.process_time()
    rng = random.Random(168613)
    widths = {"A": 2, "B": 1}
    reserve = 2
    labels = tuple(range(5))
    menu = ["AA", "BB"]
    feasible = 0
    feasible_only_with_omission = 0
    for trial in range(96):
        cribs = []
        for _ in range(3):
            text = "".join(rng.choices("AB", k=rng.randrange(2, 6)))
            phase = rng.randrange(2)
            glyphs = []
            for i, char in enumerate(text):
                glyphs.append(phase if char == "A" else 2)
                if char == "A":
                    phase = 1 - phase
                if i < len(text) - 1 and rng.random() < .25:
                    glyphs.append(rng.choice((3, 4)))
            if rng.random() < .45:
                glyphs[rng.randrange(len(glyphs))] = rng.choice(labels)
            cribs.append({"text": text, "glyphs": glyphs})
        left, right = [], []
        forward_paths(cribs, menu, Budget(2), lambda drops, roles, edges: left.append(
            {"drops": signature(drops), "roles": sorted(roles.items()), "score": 0, "markers": 0}
        ), widths, reserve)
        audit_paths(cribs, menu, Budget(2), lambda drops, roles, muted, history: right.append(
            {"drops": signature(drops), "ordinary": sorted(roles.items()), "reserved": sorted(muted),
             "score": 0, "markers": 0}
        ), widths, labels, reserve)
        assert {path["drops"] for path in left} == {path["drops"] for path in right}
        oracles = [chart_oracle([crib for index, crib in enumerate(cribs) if index != omit],
                               menu, widths, labels, reserve) for omit in [None, 0, 1, 2]]
        expected_forced = set(labels)
        expected_possible = set()
        for result in oracles:
            if result["solutions"]:
                expected_forced.intersection_update(result["forced"])
                expected_possible.update(result["possible"])
        expected_count = sum(result["solutions"] for result in oracles)
        if not expected_count:
            expected_forced.clear()
        fit = training_summary(left, labels, reserve)
        assert fit["forced"] == sorted(expected_forced) and fit["possible"] == sorted(expected_possible)
        assert fit["paths"] == expected_count
        feasible += bool(expected_count)
        feasible_only_with_omission += bool(expected_count and not oracles[0]["solutions"])
    data = {"start": start, "end": utc(), "cases": trial + 1, "feasible": feasible,
            "only_with_omission": feasible_only_with_omission, "cpu_seconds": time.process_time() - began}
    dump(GENERATED / "annotation_tiny.json", data)
    print(data)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("tiny", "prepare", "train", "chart", "seal", "grade"))
    parser.add_argument("--strategy", choices=("forward", "reverse"), default="forward")
    args = parser.parse_args()
    if args.stage in ("tiny", "prepare", "seal", "grade"):
        globals()[args.stage]()
    else:
        globals()[args.stage](args.strategy)


if __name__ == "__main__":
    main()
