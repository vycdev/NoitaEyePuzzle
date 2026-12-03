"""Prospective test of the combined exact, omission, role and phase checks."""

import argparse
import random
import time
from collections import Counter
from fractions import Fraction

from annotation import capture_paths, retained, training_summary
from common import GENERATED, LETTERS, NOTE, RESULTS, density_target, digest, dump, load, utc
from continuity import forward_continuity, replay_chart, reverse_continuity
from dense import capture, prepare as prepare_dense, verify_capture
from grade import replay_body
from infer import Budget, Capped
from lexicon import verify_control
from phase import draw_phases, rotate_chart
from pooled import MENU, count_optima, explicit_optima, observations

ARMS = ("insertion_clean", "insertion_one", "insertion_two", "pooled_noise_one", "drift_one")


def edits_for(cribs, pair, rng):
    edits = []
    for body in rng.sample(range(4), 2):
        index = 5 * body + rng.randrange(5)
        if pair < 12:
            text = cribs[index]["text"]
            position = rng.choice([i for i in range(1, len(text) - 1) if text[i] != " "])
            replacement = rng.choice([letter for letter in LETTERS if letter not in (text[position], " ")])
            edits.append({"index": index, "position": position, "replacement": replacement})
        else:
            edits.append({"index": index})
    return edits


def perturb(cribs, edits):
    copies = [crib.copy() for crib in cribs]
    for edit in edits:
        crib = copies[edit["index"]]
        if "position" in edit:
            i = edit["position"]
            crib["text"] = crib["text"][:i] + edit["replacement"] + crib["text"][i + 1:]
        else:
            crib["glyphs"] = crib["glyphs"][:-1]
            crib["stop"] -= 1
    return copies


def contextual_key(packet, vocabulary, rng):
    order = rng.sample(packet["reserve"], len(vocabulary))
    pools = {pair: [order[i], order[i - 1]] for i, pair in enumerate(vocabulary)}
    choices, clean = [], []
    for body in packet["bodies"]:
        positions = body["positions"]["contextual"]
        tape = body["glyphs"]["contextual"].copy()
        marks = []
        for gap in body["context_gaps"]:
            glyph = rng.choice(pools[body["text"][gap - 1:gap + 1]])
            tape[positions[gap] + 1] = glyph
            marks.append([gap, glyph])
        clean.append(tape)
        choices.append(marks)
    protected = [body.copy() for body in clean]
    changes = []
    for half in (range(4), range(4, 8)):
        positions = [(i, packet["bodies"][i]["positions"]["contextual"][gap] + 1, glyph)
                     for i in half for gap, glyph in choices[i]]
        for i, position, old in sorted(rng.sample(positions, len(positions) // 10)):
            new = rng.choice(sorted(set(packet["reserve"]) - {old}))
            protected[i][position] = new
            changes.append([i, position, old, new])
    return protected, {"pools": pools, "clean": clean, "marks": choices, "changes": changes}


def prepare():
    start = utc()
    began = time.process_time()
    previous = ("primary", "dose3", "dense", "lexicon", "annotation_base", "pool_base")
    prepare_dense("combined_base", 1681100, previous)
    base_path = GENERATED / "combined_base_answers.json"
    truth = load(base_path)
    training = load(GENERATED / "combined_base_training.json")
    original_cribs = {record["id"]: record["cribs"] for record in training["packets"]}
    ids = {(pair, arm): ident for ident, (pair, arm) in truth["ids"].items()}
    phases = random.Random(1681111)
    editing = random.Random(1681112)
    contexts = random.Random(1681113)
    ordering = random.Random(1681114)
    keys = {}
    intended = {}
    for packet in truth["pairs"]:
        pair = packet["pair"]
        offsets = [draw_phases(phases) for _ in range(4)]
        changes = edits_for(original_cribs[ids[pair, "insertion"]], pair, editing)
        noisy, contextual = contextual_key(packet, training["contexts"], contexts)
        key = {"phase": offsets, "edits": changes, **contextual}
        keys[pair] = key
        for arm in ARMS:
            read_arm = "contextual" if arm == "pooled_noise_one" else "insertion"
            base_id = ids[pair, read_arm]
            cribs = original_cribs[base_id]
            tapes = noisy if arm == "pooled_noise_one" else [body["glyphs"]["insertion"] for body in packet["bodies"]]
            anchors = [{**crib, "glyphs": tapes[crib["body"]][crib["start"]:crib["stop"]]} for crib in cribs]
            corruption_count = 0 if arm == "insertion_clean" else 2 if arm == "insertion_two" else 1
            if arm == "drift_one":
                swap = {pair[i]: pair[1 - i] for pair in packet["swaps"] for i in range(2)}
            else:
                swap = {}
            holds = []
            for tape, phase in zip(tapes[4:], offsets):
                rephase = rotate_chart(packet["chart"], phase)
                holds.append([swap.get(rephase.get(glyph, glyph), rephase.get(glyph, glyph)) for glyph in tape])
            intended[pair, arm] = (perturb(anchors, changes[:corruption_count]), holds, base_id)
    menu = list(intended)
    ordering.shuffle(menu)
    public_training, public_holdout = [], []
    answer_ids = {}
    for i, (pair, arm) in enumerate(menu):
        ident = f"combined-{i:03d}"
        cribs, holds, base_id = intended[pair, arm]
        public_training.append({"id": ident, "cribs": cribs})
        public_holdout.append({"id": ident, "bodies": holds})
        answer_ids[ident] = [pair, arm, base_id]
    meta = {"start": start, "end": utc(), "seed": 1681100, "book": training["book"], "protocol": digest(NOTE),
            "failures": truth["failures"], "cpu_seconds": time.process_time() - began}
    dump(GENERATED / "combined_training.json", {"packets": public_training, "contexts": training["contexts"], **meta})
    dump(GENERATED / "combined_holdout.json", {"packets": public_holdout, **meta})
    dump(GENERATED / "combined_answers.json", {"ids": answer_ids, "keys": keys, "base": digest(base_path), **meta})


def best_context_ratio(cribs, paths, independent):
    winner = None
    for path in paths:
        keep, drops = retained(cribs, path["drops"])
        labels = observations(keep, drops)
        costly = sum(len(contexts) for contexts in labels.values())
        if independent:
            covered = sum(explicit_optima(contexts, MENU)[1] for contexts in labels.values())
        else:
            covered = sum(count_optima(contexts, LETTERS)[1] for contexts in labels.values())
        result = Fraction(costly - covered, costly) if costly else Fraction(0)
        winner = result if winner is None else min(winner, result)
    return [winner.numerator, winner.denominator] if winner is not None else None


def train(strategy):
    start = utc()
    began = time.process_time()
    training_path = GENERATED / "combined_training.json"
    data = load(training_path)
    prior = load(GENERATED / "combined_fit_forward.json") if strategy == "reverse" else None
    cache, fitted = {}, {}
    total_cap = 125 if strategy == "forward" else 130
    for packet in data["packets"]:
        ident, cribs = packet["id"], packet["cribs"]
        fingerprint = tuple((crib["text"], tuple(crib["glyphs"])) for crib in cribs)
        if fingerprint not in cache:
            timer = Budget(8, began + total_cap)
            started = time.process_time()
            try:
                timer.check()
                if prior is None:
                    exact = capture(cribs, data["contexts"], timer)
                else:
                    previous = prior["fits"][ident]
                    if previous["status"] != "complete":
                        raise Capped
                    exact_target = previous["exact"]
                    exact = verify_capture(cribs, data["contexts"], timer, exact_target)
                if exact["solutions"]:
                    fallback = False
                    paths = exact["paths"]
                    size = {"paths": exact["solutions"], "forced": exact["forced"],
                            "possible": exact["possible"]}
                else:
                    fallback = True
                    expected = None if prior is None else {"status": "complete", "all_paths": previous["paths"]}
                    paths = capture_paths(cribs, data["contexts"], timer, expected)
                    summary = training_summary(paths)
                    size = {field: summary[field] for field in ("paths", "forced", "possible")}
                ratio = best_context_ratio(cribs, paths, independent=prior is not None)
                row = {"status": "complete", "exact": exact, "paths": paths,
                       "used_omission": fallback, "summary": size, "context_ratio": ratio}
                if prior is not None:
                    assert all(row[field] == previous[field] for field in ("used_omission", "summary", "context_ratio"))
                timer.check()
            except Capped:
                row = {"status": "cap"}
            row["cpu_seconds"] = time.process_time() - started
            cache[fingerprint] = row
        fitted[ident] = cache[fingerprint]
    dump(GENERATED / f"combined_fit_{strategy}.json", {
        "start": start, "end": utc(), "training": digest(training_path), "cpu_seconds": time.process_time() - began,
        "unique_inputs": len(cache), "fits": fitted,
    })
    print(strategy, "combined training", Counter(row["status"] for row in fitted.values()))


def chart(strategy):
    start = utc()
    began = time.process_time()
    fit_path = GENERATED / f"combined_fit_{strategy}.json"
    holdout_path = GENERATED / "combined_holdout.json"
    fits = load(fit_path)["fits"]
    training = {row["id"]: row["cribs"] for row in load(GENERATED / "combined_training.json")["packets"]}
    algorithm = forward_continuity if strategy == "forward" else reverse_continuity
    results = {}
    for packet in load(holdout_path)["packets"]:
        ident, holds = packet["id"], packet["bodies"]
        row = fits[ident]
        if row["status"] != "complete":
            results[ident] = {"status": "training cap"}
            continue
        timer = Budget(6, began + 60)
        try:
            timer.check()
            outcome = algorithm(row["paths"], holds, timer, free_start=True)
            timer.check()
            if outcome["possible"]:
                keep, dropped = retained(training[ident], outcome["drops"])
                replay_chart(outcome["chart"], dropped, keep, holds, free_start=True)
            results[ident] = {"status": "complete", "stable": outcome["possible"],
                              "paths_checked": outcome["paths_checked"]}
        except Capped:
            results[ident] = {"status": "chart cap"}
    dump(GENERATED / f"combined_chart_{strategy}.json", {
        "start": start, "end": utc(), "fit": digest(fit_path), "holdout": digest(holdout_path),
        "rows": results, "cpu_seconds": time.process_time() - began,
    })
    print(strategy, "combined chart", Counter(row["status"] for row in results.values()))


def seal():
    start = utc()
    began = time.process_time()
    parts = ("training", "holdout", "fit_forward", "fit_reverse", "chart_forward", "chart_reverse")
    paths = {part: GENERATED / f"combined_{part}.json" for part in parts}
    files = {part: load(path) for part, path in paths.items()}
    for method in ("forward", "reverse"):
        assert files[f"fit_{method}"]["training"] == digest(paths["training"])
        assert files[f"chart_{method}"]["fit"] == digest(paths[f"fit_{method}"])
        assert files[f"chart_{method}"]["holdout"] == digest(paths["holdout"])
    selected = {}
    for packet in files["holdout"]["packets"]:
        ident, bodies = packet["id"], packet["bodies"]
        forward, reverse = [files[f"fit_{mode}"]["fits"][ident] for mode in ("forward", "reverse")]
        charts = [files[f"chart_{mode}"]["rows"][ident] for mode in ("forward", "reverse")]
        statuses = [data["status"] for data in (forward, reverse, *charts)]
        if any(state != "complete" for state in statuses):
            selected[ident] = {"status": "UNKNOWN", "stages": statuses}
            continue
        assert charts[0]["stable"] == charts[1]["stable"]
        fit = forward["summary"]
        forced = set(fit["forced"])
        lengths = [len(body) for body in bodies]
        density = sum(glyph in forced for body in bodies for glyph in body) / sum(lengths)
        context = forward["context_ratio"]
        compatible_context = context is not None and Fraction(*context) <= Fraction(3, 20)
        rule = bool(fit["paths"] and len(forced) >= 16 and abs(density - density_target(lengths)) <= .04
                    and not compatible_context and charts[0]["stable"])
        selected[ident] = {"status": "complete", "stable": charts[0]["stable"], "density": density,
                           "context": context, "qualified": rule, "forced": sorted(forced),
                           "possible": fit["possible"], "paths": fit["paths"], "omission": forward["used_omission"]}
    dump(GENERATED / "combined_sealed.json", {
        "start": start, "end": utc(), "inputs": {name: digest(path) for name, path in paths.items()},
        "rows": selected, "cpu_seconds": time.process_time() - began,
    })


def grade():
    start = utc()
    began = time.process_time()
    sealed_path = GENERATED / "combined_sealed.json"
    frozen = load(sealed_path)
    for name, pin in frozen["inputs"].items():
        assert pin == digest(GENERATED / f"combined_{name}.json")
    reveal = utc()
    assert reveal >= frozen["end"]
    answer_path = GENERATED / "combined_answers.json"
    answers = load(answer_path)
    base_path = GENERATED / "combined_base_answers.json"
    assert answers["base"] == digest(base_path)
    truth = {packet["pair"]: packet for packet in load(base_path)["pairs"]}
    orig = {packet["id"]: packet["cribs"] for packet in load(GENERATED / "combined_base_training.json")["packets"]}
    input_cribs = {packet["id"]: packet["cribs"] for packet in load(GENERATED / "combined_training.json")["packets"]}
    holds = {packet["id"]: packet["bodies"] for packet in load(GENERATED / "combined_holdout.json")["packets"]}
    stats = Counter()
    rows = {arm: [] for arm in ARMS}
    for ident, (pair, arm, original_id) in answers["ids"].items():
        packet = truth[pair]
        key = answers["keys"][str(pair)]
        reserve = set(packet["reserve"])
        base_tapes = []
        mark_maps = []
        for i, body in enumerate(packet["bodies"]):
            if arm == "pooled_noise_one":
                physical = key["clean"][i].copy()
                pooled_body = {**body, "glyphs": {"pooled": physical},
                               "positions": {"pooled": body["positions"]["contextual"]},
                               "markers": {"pooled": key["marks"][i]}}
                spots = verify_control(pooled_body, "pooled", packet["chart"], reserve, key["pools"])
                for j, position, old, new in key["changes"]:
                    if j == i:
                        assert position in spots and physical[position] == old and new in reserve and new != old
                        physical[position] = new
                position_index = body["positions"]["contextual"]
                mark_maps.append({gap: physical[position_index[gap] + 1] for gap, _ in key["marks"][i]})
            else:
                replay_body(body, "insertion", packet["chart"], reserve, packet["context_tags"], packet["swaps"], i >= 4)
                physical = body["glyphs"]["insertion"]
                mark_maps.append(dict(body["markers"]["insertion"]))
            base_tapes.append(physical)
            stats["original_body_replays"] += 1
        errors = 0 if arm == "insertion_clean" else 2 if arm == "insertion_two" else 1
        pristine = [
            {**crib, "glyphs": base_tapes[crib["body"]][crib["start"]:crib["stop"]]} for crib in orig[original_id]
        ]
        fixed_edits = {entry["index"]: entry for entry in key["edits"][:errors]}
        for index, (seen, raw) in enumerate(zip(input_cribs[ident], pristine)):
            if index not in fixed_edits:
                assert seen == raw
            elif "position" in fixed_edits[index]:
                edit = fixed_edits[index]
                changed = [i for i, (a, b) in enumerate(zip(raw["text"], seen["text"])) if a != b]
                assert changed == [edit["position"]] and seen["text"][changed[0]] == edit["replacement"]
                assert all(seen[k] == raw[k] for k in ("glyphs", "body", "start", "stop"))
            else:
                assert seen["stop"] + 1 == raw["stop"] and seen["glyphs"] == raw["glyphs"][:-1]
                assert seen["text"] == raw["text"]
            stats["training_spans_replayed"] += 1
        swap = {pair[i]: pair[1 - i] for pair in packet["swaps"] for i in range(2)} if arm == "drift_one" else {}
        for i, (body, held, phase) in enumerate(zip(packet["bodies"][4:], holds[ident], key["phase"]), 4):
            progress = Counter(phase)
            replayed = []
            for j, char in enumerate(body["text"]):
                bank = packet["chart"][char]
                replayed.append(bank[progress[char] % len(bank)])
                progress[char] += 1
                if j in mark_maps[i]:
                    replayed.append(mark_maps[i][j])
            assert [swap.get(glyph, glyph) for glyph in replayed] == held
            stats["heldout_bodies_replayed"] += 1
            stats["heldout_tokens"] += len(held)
        row = dict(frozen["rows"][ident])
        row.update({"pair": pair, "id": ident, "error_kind": "typo" if pair < 12 else "anchor"})
        if row["status"] == "complete":
            proposed = set(row["forced"])
            if errors == 0 or (errors == 1 and row["omission"]):
                assert proposed <= reserve <= set(row["possible"])
                if arm != "drift_one":
                    assert row["stable"]
            row["correct"] = row["qualified"] and len(proposed & reserve) >= 16 and len(proposed & reserve) * 5 >= len(proposed) * 4
        stats["classifications_replayed"] += 1
        rows[arm].append(row)
    summary = {}
    for arm, results in rows.items():
        finished = [row for row in results if row["status"] == "complete"]
        qualification = "correct" if arm in ("insertion_clean", "insertion_one") else "qualified"
        summary[arm] = {
            "complete": len(finished), "qualified": sum(row[qualification] for row in finished),
            "typo_mode_qualified": sum(row[qualification] for row in finished if row["error_kind"] == "typo"),
            "anchor_mode_qualified": sum(row[qualification] for row in finished if row["error_kind"] == "anchor"),
            "has_fit": sum(row["paths"] > 0 for row in finished), "uses_fallback": sum(row["omission"] for row in finished),
            "stable": sum(row["stable"] for row in finished),
        }
    duration = {name: load(GENERATED / f"combined_{name}.json")["cpu_seconds"]
                for name in ("fit_forward", "fit_reverse", "chart_forward", "chart_reverse")}
    duration.update(generate=answers["cpu_seconds"], seal=frozen["cpu_seconds"], grade=time.process_time() - began)
    dump(RESULTS / "combined.json", {
        "start": start, "end": utc(), "answer_reveal": reveal, "seal_time": frozen["end"],
        "seal": digest(sealed_path), "answer": digest(answer_path), "protocol": answers["protocol"],
        "summary": summary, "rows": rows, "checks": dict(stats), "cpu_seconds": duration,
    })
    print(summary)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("prepare", "train", "chart", "seal", "grade"))
    parser.add_argument("--strategy", choices=("forward", "reverse"), default="forward")
    args = parser.parse_args()
    if args.stage in ("prepare", "seal", "grade"):
        globals()[args.stage]()
    else:
        globals()[args.stage](args.strategy)


if __name__ == "__main__":
    main()
