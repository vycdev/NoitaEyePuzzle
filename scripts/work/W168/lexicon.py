"""Fresh test of unlisted contextual vocabularies and homophonic markers."""

import argparse
import itertools
import random
import time
from collections import Counter, defaultdict

from common import BOOK, GENERATED, LETTERS, NOTE, PACKETS, RESULTS, WIDTHS, classify, digest, dump, load, utc
from context_score import exact_score, label_costs, replay_costs
from dense import blocks, continuity_stage, fit_stage
from generate import build_packets, disclose, encode, read_book, source_windows, top_contexts
from grade import independent_menu, independent_runes, replay_body
from infer import Budget, Capped

ARMS = ("insertion", "unlisted", "homophonic", "drift")
RULES = ("fixed_distinct", "all_distinct", "all_homophonic")
SEEDS = (168500, 168520, 168540, 168560)
OPEN_MENU = ["".join(pair) for pair in itertools.product(LETTERS, repeat=2)]


def nonspace_menu(runes):
    counts = Counter(text[i:i + 2] for text in runes for i in range(len(text) - 1)
                     if " " not in text[i:i + 2])
    return sorted(counts, key=lambda pair: (-counts[pair], pair))[:19]


def controls(packet, vocabulary, exact_rng, homophone_rng):
    reserve = packet["reserve"]
    correct_tags = dict(zip(vocabulary, exact_rng.sample(reserve, len(reserve))))
    labels = homophone_rng.sample(reserve, len(reserve))
    pools = {}
    offset = 0
    for i, context in enumerate(vocabulary[:12]):
        width = 2 if i < 7 else 1
        pools[context] = labels[offset:offset + width]
        offset += width
    packet["context_tags"] = correct_tags
    packet["homophones"] = pools
    for body in packet["bodies"]:
        text = body["text"]
        opportunities = [i for i in range(1, len(text) - 1) if text[i - 1:i + 1] in correct_tags]
        exact_positions = sorted(exact_rng.sample(opportunities, len(body["gaps"])))
        homophone_positions = body["context_gaps"]
        exact_marks = {i: correct_tags[text[i - 1:i + 1]] for i in exact_positions}
        homophone_marks = {i: homophone_rng.choice(pools[text[i - 1:i + 1]]) for i in homophone_positions}
        for label, marks in (("unlisted", exact_marks), ("homophonic", homophone_marks)):
            output, positions = encode(text, packet["chart"], marks)
            body["glyphs"][label] = output
            body["positions"][label] = positions
            body["markers"][label] = sorted(marks.items())
            assert len(output) == len(body["glyphs"]["insertion"])


def prepare():
    start = utc()
    began = time.process_time()
    occupied = defaultdict(list)
    for prefix in ("primary", "dose3", "dense"):
        for packet in load(GENERATED / f"{prefix}_answers.json")["pairs"]:
            for body in packet["bodies"]:
                rune, left, right = body["location"]
                occupied[rune].append((left, right))
    runes = read_book(BOOK)
    fixed = top_contexts(runes)
    vocabulary = nonspace_menu(runes[rune][0] for rune in range(1, 11))
    windows = [window for window in source_windows(runes) if len(window[3].split()) >= 12]
    training, holdout = [], []
    answers = {}
    truth, failures = [], []
    for group, seed in enumerate(SEEDS):
        packets, _, missed = build_packets(windows, vocabulary[:12], seed, PACKETS, letter_count=0, occupied=occupied)
        failures.extend((group, pair, body) for pair, body in missed)
        exact_rng = random.Random(seed + 10)
        homophone_rng = random.Random(seed + 11)
        order_rng = random.Random(seed + 12)
        indexed = {packet["pair"]: packet for packet in packets}
        for packet in packets:
            packet["block"] = group
            controls(packet, vocabulary, exact_rng, homophone_rng)
        ids = [(packet["pair"], arm) for packet in packets for arm in ARMS]
        order_rng.shuffle(ids)
        for pair_index, arm in ids:
            ident = f"lex-{len(training):04d}"
            packet = indexed[pair_index]
            bodies = packet["bodies"]
            training.append({"id": ident, "cribs": [
                disclose(i, body["text"], block, body["glyphs"][arm], body["positions"][arm])
                for i, body in enumerate(bodies[:4]) for block in blocks(body["text"])
            ]})
            holdout.append({"id": ident, "bodies": [body["glyphs"][arm] for body in bodies[4:]]})
            answers[ident] = [group, pair_index, arm]
        truth.extend(packets)
    meta = {
        "start": start, "end": utc(), "seeds": SEEDS, "source_windows": len(windows), "book": digest(BOOK),
        "protocol": digest(NOTE), "failures": failures, "cpu_seconds": time.process_time() - began,
    }
    dump(GENERATED / "lexicon_training.json", {"packets": training, "contexts": fixed, **meta})
    dump(GENERATED / "lexicon_holdout.json", {"packets": holdout, **meta})
    dump(GENERATED / "lexicon_answers.json", {"pairs": truth, "ids": answers, "true_vocabulary": vocabulary, **meta})
    print("prepared", len(answers), "lexicon packets", "generation failures", len(failures))


def score():
    start = utc()
    began = time.process_time()
    training_path = GENERATED / "lexicon_training.json"
    fit_path = GENERATED / "lexicon_fit_forward.json"
    audit_path = GENERATED / "lexicon_fit_reverse.json"
    training = load(training_path)
    forward = load(fit_path)
    independent = load(audit_path)
    assert forward["training"] == independent["training"] == digest(training_path)
    results, cache = {}, {}
    for packet in training["packets"]:
        ident, cribs = packet["id"], packet["cribs"]
        primary = forward["fits"][ident]
        audit = independent["fits"][ident]
        if primary["status"] != "complete" or audit["status"] != "complete":
            results[ident] = {"status": "training UNKNOWN"}
            continue
        key = tuple((crib["text"], tuple(crib["glyphs"])) for crib in cribs)
        if key not in cache:
            started = time.process_time()
            budget = Budget(6, began + 150)
            distinct, homophonic = [], []
            try:
                budget.check()
                for path in primary["paths"]:
                    drops = path["drops"]
                    injective, _ = exact_score(cribs, drops, OPEN_MENU)
                    labels, costs = label_costs(cribs, drops, OPEN_MENU)
                    check_labels, check_costs = replay_costs(cribs, drops, OPEN_MENU)
                    assert labels == check_labels
                    independently_grouped = [min(column) for column in check_costs]
                    free = sum(min(row) for row in costs)
                    assert free == sum(independently_grouped) <= injective <= path["score"]
                    distinct.append(injective)
                    homophonic.append(free)
                    budget.check()
                scores = {"fixed_distinct": primary["min_errors"], "all_distinct": min(distinct),
                          "all_homophonic": min(homophonic)}
                assert set(scores) == set(RULES)
                cache[key] = {"status": "complete", "errors": scores,
                              "total_markers": sum(len(crib["glyphs"]) - len(crib["text"]) for crib in cribs),
                              "alignments": len(distinct), "cpu_seconds": time.process_time() - started}
            except Capped:
                cache[key] = {"status": "score UNKNOWN", "cpu_seconds": time.process_time() - started}
        results[ident] = cache[key]
    dump(GENERATED / "lexicon_scores.json", {
        "start": start, "end": utc(), "training": digest(training_path), "fit": digest(fit_path),
        "reverse": digest(audit_path), "cpu_seconds": time.process_time() - began, "rows": results,
    })
    print("context menu", Counter(row["status"] for row in results.values()))


def seal():
    start = utc()
    began = time.process_time()
    names = ("training", "holdout", "fit_forward", "fit_reverse", "chart_forward", "chart_reverse", "scores")
    paths = {name: GENERATED / f"lexicon_{name}.json" for name in names}
    data = {name: load(path) for name, path in paths.items()}
    for strategy in ("forward", "reverse"):
        assert data[f"fit_{strategy}"]["training"] == digest(paths["training"])
        assert data[f"chart_{strategy}"]["fits"] == digest(paths[f"fit_{strategy}"])
        assert data[f"chart_{strategy}"]["holdout"] == digest(paths["holdout"])
    assert data["scores"]["training"] == digest(paths["training"])
    assert data["scores"]["fit"] == digest(paths["fit_forward"])
    assert data["scores"]["reverse"] == digest(paths["fit_reverse"])
    rows = {}
    for packet in data["holdout"]["packets"]:
        ident, bodies = packet["id"], packet["bodies"]
        contexts = data["scores"]["rows"][ident]
        forward, reverse = (data[f"chart_{strategy}"]["charts"][ident] for strategy in ("forward", "reverse"))
        outcomes = [contexts["status"], forward["status"], reverse["status"]]
        if any(outcome != "complete" for outcome in outcomes):
            rows[ident] = {"status": "UNKNOWN", "stages": outcomes}
            continue
        assert forward["possible"] == reverse["possible"]
        fit = data["fit_forward"]["fits"][ident]
        base = classify(fit, bodies)
        limit = (3 * contexts["total_markers"]) // 20
        chosen = base["without_context_veto"] and forward["possible"]
        rows[ident] = {
            "status": "complete", "forced": fit["forced"], "possible": fit["possible"],
            "stable_chart": forward["possible"], "density": base["density"], "density_pass": base["density_pass"],
            "errors": contexts["errors"], "markers": contexts["total_markers"], "limit": limit,
            "calls": {rule: chosen and contexts["errors"][rule] > limit for rule in RULES},
        }
    dump(GENERATED / "lexicon_sealed.json", {
        "start": start, "end": utc(), "inputs": {name: digest(path) for name, path in paths.items()},
        "rows": rows, "cpu_seconds": time.process_time() - began,
    })


def verify_control(body, arm, chart, reserve, pools):
    cipher = body["glyphs"][arm]
    reverse = {glyph: char for char, slots in chart.items() for glyph in slots}
    retained = [i for i, glyph in enumerate(cipher) if glyph not in reserve]
    marks = dict(body["markers"][arm])
    assert retained == body["positions"][arm]
    assert "".join(reverse[cipher[i]] for i in retained) == body["text"]
    assert retained[0] == 0 and retained[-1] == len(cipher) - 1
    assert all(right - left in (1, 2) for left, right in zip(retained, retained[1:]))
    assert all(left != right for left, right in zip(cipher, cipher[1:]))
    observed = {i: cipher[left + 1] for i, (left, right) in enumerate(zip(retained, retained[1:]))
                if right - left == 2}
    assert observed == marks and len(observed) == len(body["gaps"])
    assert all(i > 0 and label in pools[body["text"][i - 1:i + 1]] for i, label in observed.items())
    rings = {letter: itertools.cycle(slots) for letter, slots in chart.items()}
    expected = []
    for i, char in enumerate(body["text"]):
        expected.append(next(rings[char]))
        if i in marks:
            expected.append(marks[i])
    assert expected == cipher
    return set(range(len(cipher))) - set(retained)


def verify_corpus(answers, training):
    runes, starts = independent_runes()
    assert independent_menu(runes) == training["contexts"]
    counts = Counter()
    for rune in range(1, 11):
        for left, right in zip(runes[rune], runes[rune][1:]):
            if left.isalpha() and right.isalpha():
                counts[left + right] += 1
    ranked = [pair for pair, _ in sorted(counts.items(), key=lambda entry: (-entry[1], entry[0]))[:19]]
    assert ranked == answers["true_vocabulary"]
    occupied = defaultdict(list)
    for prefix in ("primary", "dose3", "dense"):
        for packet in load(GENERATED / f"{prefix}_answers.json")["pairs"]:
            for body in packet["bodies"]:
                rune, left, right = body["location"]
                occupied[rune].append((left, right))
    for packet in answers["pairs"]:
        for body in packet["bodies"]:
            rune, left, right = body["location"]
            assert 11 <= rune <= 41 and left in starts[rune] and 120 <= right - left <= 128
            assert runes[rune][left:right] == body["text"]
            assert right == len(runes[rune]) or runes[rune][right] == " "
            assert all(end <= left or right <= start for start, end in occupied[rune])
            occupied[rune].append((left, right))
            assert 1 <= body["attempt"] <= 64
    return ranked


def grade():
    start = utc()
    began = time.process_time()
    sealed_path = GENERATED / "lexicon_sealed.json"
    sealed = load(sealed_path)
    for name, value in sealed["inputs"].items():
        assert value == digest(GENERATED / f"lexicon_{name}.json")
    reveal = utc()
    assert reveal >= sealed["end"]
    answer_path = GENERATED / "lexicon_answers.json"
    answers = load(answer_path)
    training = load(GENERATED / "lexicon_training.json")
    holdout = load(GENERATED / "lexicon_holdout.json")
    assert training["book"] == answers["book"] == digest(BOOK)
    vocabulary = verify_corpus(answers, training)
    by_id = {(packet["block"], packet["pair"]): packet for packet in answers["pairs"]}
    train = {packet["id"]: packet["cribs"] for packet in training["packets"]}
    holds = {packet["id"]: packet["bodies"] for packet in holdout["packets"]}
    rows = {group: {arm: [] for arm in ARMS} for group in range(len(SEEDS))}
    counts = Counter()
    for ident, (group, pair, arm) in answers["ids"].items():
        gold = by_id[group, pair]
        chart = gold["chart"]
        reserve = set(gold["reserve"])
        assert {char: len(pool) for char, pool in chart.items()} == WIDTHS
        assert sorted(list(itertools.chain.from_iterable(chart.values())) + list(reserve)) == list(range(83))
        assert set(gold["context_tags"]) == set(vocabulary)
        assert set(gold["context_tags"].values()) == reserve
        pools = gold["homophones"]
        assert {pair: len(labels) for pair, labels in pools.items()} == {
            pair: 2 if i < 7 else 1 for i, pair in enumerate(vocabulary[:12])
        }
        assert sorted(itertools.chain.from_iterable(pools.values())) == sorted(reserve)
        result = dict(sealed["rows"][ident])
        result.update({"id": ident, "pair": pair})
        selected = set(result.get("forced", []))
        held_count = held_hits = 0
        for i, body in enumerate(gold["bodies"]):
            cipher = body["glyphs"][arm]
            if arm in ("insertion", "drift"):
                truth_positions = replay_body(body, arm, chart, reserve, gold["context_tags"], gold["swaps"], i >= 4)
            else:
                codebook = pools if arm == "homophonic" else {
                    pair: [tag] for pair, tag in gold["context_tags"].items()
                }
                truth_positions = verify_control(body, arm, chart, reserve, codebook)
            if i >= 4:
                assert holds[ident][i - 4] == cipher
                held_count += len(truth_positions)
                held_hits += sum(cipher[position] in selected for position in truth_positions)
            else:
                spans = [crib for crib in train[ident] if crib["body"] == i]
                assert len(spans) == 5
                positions = body["positions"][arm]
                previous = -1
                for crib in spans:
                    start_index = positions.index(crib["start"])
                    stop = positions.index(crib["stop"] - 1)
                    assert previous < start_index < stop and start_index > 0 and stop < len(body["text"]) - 1
                    assert body["text"][start_index - 1] == body["text"][stop + 1] == " "
                    assert body["text"][start_index:stop + 1] == crib["text"]
                    assert cipher[crib["start"]:crib["stop"]] == crib["glyphs"]
                    previous = stop
                    counts["spans_replayed"] += 1
            counts["bodies_reencoded"] += 1
            counts["ciphertext_tokens"] += len(cipher)
        if result["status"] == "complete":
            assert selected <= reserve <= set(result["possible"])
            if arm != "drift":
                assert result["stable_chart"]
            if arm in ("unlisted", "homophonic"):
                assert not result["errors"]["all_homophonic"]
            if arm == "unlisted":
                assert not result["errors"]["all_distinct"]
            has_size = len(selected & reserve) >= 16 and len(selected & reserve) * 5 >= len(selected) * 4
            result["correct_calls"] = {rule: value and has_size for rule, value in result["calls"].items()}
            result["recall"] = len(selected & reserve) / 19
            result["holdout_marker_coverage"] = held_hits / held_count
        counts["classifications_replayed"] += 1
        rows[group][arm].append(result)
    summary = {}
    for group, arms in rows.items():
        summary[group] = {}
        for arm, records in arms.items():
            complete = [record for record in records if record["status"] == "complete"]
            summary[group][arm] = {
                "complete": len(complete),
                "stable": sum(record["stable_chart"] for record in complete),
                "visible_at_least_16": sum(len(record["forced"]) >= 16 for record in complete),
                "calls": {rule: sum(record["correct_calls" if arm == "insertion" else "calls"][rule]
                                    for record in complete) for rule in RULES},
            }
    runtime = {name: load(GENERATED / f"lexicon_{name}.json")["cpu_seconds"]
               for name in ("fit_forward", "fit_reverse", "chart_forward", "chart_reverse", "scores")}
    runtime.update({"generate": answers["cpu_seconds"], "seal": sealed["cpu_seconds"],
                    "grade": time.process_time() - began})
    dump(RESULTS / "lexicon.json", {
        "start": start, "end": utc(), "seal_time": sealed["end"], "answer_reveal": reveal,
        "seal": digest(sealed_path), "answer": digest(answer_path), "protocol": training["protocol"],
        "cpu_seconds": runtime, "checks": dict(counts), "summary": summary, "rows": rows,
        "true_vocabulary": vocabulary, "fixed_vocabulary": training["contexts"], "failures": answers["failures"],
        "source_windows": answers["source_windows"],
    })
    print(summary)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("prepare", "train", "score", "chart", "seal", "grade"))
    parser.add_argument("--strategy", choices=("forward", "reverse"), default="forward")
    args = parser.parse_args()
    if args.stage in ("prepare", "score", "seal", "grade"):
        globals()[args.stage]()
    elif args.stage == "train":
        fit_stage(args.strategy, "lexicon", 260 if args.strategy == "forward" else 220)
    else:
        continuity_stage(args.strategy, "lexicon", 150)


if __name__ == "__main__":
    main()
