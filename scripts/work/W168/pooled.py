"""Test context vetoes when the same tag can name either of two source pairs."""

import argparse
import itertools
import random
import time
from collections import Counter, defaultdict

from common import GENERATED, LETTERS, NOTE, RESULTS, classify, digest, dump, load, utc
from dense import continuity_stage, fit_stage, prepare as prepare_dense
from grade import replay_body
from infer import Budget, Capped
from lexicon import verify_control

ARMS = ("insertion", "contextual", "pooled", "noisy_pooled", "drift")
RULES = ("one_pair", "two_pairs")
MENU = ["".join(pair) for pair in itertools.product(LETTERS, repeat=2)]


def prepare():
    start = utc()
    began = time.process_time()
    prepare_dense("pool_base", 1681000, ("primary", "dose3", "dense", "lexicon", "annotation_base"))
    truth = load(GENERATED / "pool_base_answers.json")
    base_training = load(GENERATED / "pool_base_training.json")
    by_id = {register["id"]: register["cribs"] for register in base_training["packets"]}
    by_key = {(pair, arm): ident for ident, (pair, arm) in truth["ids"].items()}
    contexts = base_training["contexts"]
    pool_rng = random.Random(1681011)
    noise_rng = random.Random(1681012)
    order_rng = random.Random(1681013)
    packets = {packet["pair"]: packet for packet in truth["pairs"]}
    for pair in sorted(packets):
        packet = packets[pair]
        labels = pool_rng.sample(packet["reserve"], len(packet["reserve"]))
        pools = {context: [labels[index], labels[index - 1]] for index, context in enumerate(contexts)}
        packet["pools"] = pools
        body_count = [[], []]
        for i, body in enumerate(packet["bodies"]):
            sequence = body["glyphs"]["contextual"].copy()
            positions = body["positions"]["contextual"]
            marks = {}
            for gap in body["context_gaps"]:
                marks[gap] = pool_rng.choice(pools[body["text"][gap - 1:gap + 1]])
                sequence[positions[gap] + 1] = marks[gap]
                body_count[i // 4].append((i, positions[gap] + 1, marks[gap]))
            body["glyphs"]["pooled"] = sequence
            body["glyphs"]["noisy_pooled"] = sequence.copy()
            body["positions"]["pooled"] = positions
            body["positions"]["noisy_pooled"] = positions
            body["markers"]["pooled"] = sorted(marks.items())
        noise_moves = []
        for batch in body_count:
            for i, position, previous in sorted(noise_rng.sample(batch, len(batch) // 10)):
                new = noise_rng.choice(sorted(set(packet["reserve"]) - {previous}))
                packet["bodies"][i]["glyphs"]["noisy_pooled"][position] = new
                noise_moves.append((i, position, previous, new))
        packet["pooled_noise"] = noise_moves
    identifiers = [(pair, arm) for pair in sorted(packets) for arm in ARMS]
    order_rng.shuffle(identifiers)
    training, holdout = [], []
    answers = {}
    for index, (pair, arm) in enumerate(identifiers):
        ident = f"pool-{index:03d}"
        base_arm = "contextual" if arm in ("pooled", "noisy_pooled") else arm
        source_id = by_key[pair, base_arm]
        bodies = packets[pair]["bodies"]
        training.append({"id": ident, "cribs": [
            {**crib, "glyphs": bodies[crib["body"]]["glyphs"][arm][crib["start"]:crib["stop"]]}
            for crib in by_id[source_id]
        ]})
        holdout.append({"id": ident, "bodies": [body["glyphs"][arm] for body in bodies[4:]]})
        answers[ident] = [pair, arm, source_id]
    meta = {"start": start, "end": utc(), "seed": 1681000, "book": base_training["book"],
            "protocol": digest(NOTE), "failures": truth["failures"], "cpu_seconds": time.process_time() - began}
    dump(GENERATED / "pool_training.json", {"packets": training, "contexts": contexts, **meta})
    dump(GENERATED / "pool_holdout.json", {"packets": holdout, **meta})
    dump(GENERATED / "pool_answers.json", {"pairs": list(packets.values()), "ids": answers, **meta})


def observations(cribs, drops):
    by_label = defaultdict(list)
    for crib, positions in zip(cribs, drops):
        for removed, index in enumerate(positions):
            before = index - removed
            by_label[crib["glyphs"][index]].append(crib["text"][max(0, before - 2):before])
    return by_label


def count_optima(contexts, symbols):
    singles = Counter(prefix for prefix in contexts if len(prefix) == 1)
    exact = Counter(prefix for prefix in contexts if len(prefix) == 2)
    best = []
    same_suffix = []
    for end in symbols:
        first, second = sorted((exact[start + end] for start in symbols), reverse=True)[:2]
        best.append(singles[end] + first)
        same_suffix.append(singles[end] + first + second)
    highest, next_best = sorted(best, reverse=True)[:2]
    return highest, max(max(same_suffix), highest + next_best)


def explicit_optima(contexts, menu):
    # Columns with identical matching token sets can stand for one another.
    # Selecting the same token set twice cannot cover a new token.
    patterns = set()
    for pair in menu:
        mask = sum(1 << index for index, prefix in enumerate(contexts) if pair.endswith(prefix))
        patterns.add(mask)
    count = lambda value: bin(value).count("1")
    one = max(count(mask) for mask in patterns)
    two = max(count(left | right) for left, right in itertools.combinations_with_replacement(patterns, 2))
    return one, two


def tiny():
    start = utc()
    began = time.process_time()
    rng = random.Random(1681014)
    for size in (2, 3, 5):
        symbols = LETTERS[:size]
        menu = ["".join(pair) for pair in itertools.product(symbols, repeat=2)]
        for _ in range(256):
            contexts = rng.choices(list(symbols) + menu, k=rng.randrange(16))
            assert count_optima(contexts, symbols) == explicit_optima(contexts, menu)
    record = {"start": start, "end": utc(), "cases": 768, "cpu_seconds": time.process_time() - began}
    dump(GENERATED / "pool_tiny.json", record)
    print(record)


def score():
    start = utc()
    began = time.process_time()
    fits_path = GENERATED / "pool_fit_forward.json"
    reverse_path = GENERATED / "pool_fit_reverse.json"
    train_path = GENERATED / "pool_training.json"
    fits = load(fits_path)["fits"]
    reverse = load(reverse_path)["fits"]
    training = load(train_path)
    rows = {}
    cache = {}
    for packet in training["packets"]:
        ident, cribs = packet["id"], packet["cribs"]
        if fits[ident]["status"] != "complete" or reverse[ident]["status"] != "complete":
            rows[ident] = {"status": "training UNKNOWN"}
            continue
        key = tuple((crib["text"], tuple(crib["glyphs"])) for crib in cribs)
        if key not in cache:
            timer = Budget(6, began + 30)
            try:
                timer.check()
                best_one = best_two = None
                for path in fits[ident]["paths"]:
                    by_label = observations(cribs, path["drops"])
                    misses_one = misses_two = 0
                    for contexts in by_label.values():
                        a, b = count_optima(contexts, LETTERS)
                        assert (a, b) == explicit_optima(contexts, MENU)
                        misses_one += len(contexts) - a
                        misses_two += len(contexts) - b
                    assert misses_two <= misses_one <= path["score"]
                    best_one = misses_one if best_one is None else min(best_one, misses_one)
                    best_two = misses_two if best_two is None else min(best_two, misses_two)
                    timer.check()
                cache[key] = {"status": "complete", "errors": dict(zip(RULES, (best_one, best_two))),
                              "markers": sum(len(crib["glyphs"]) - len(crib["text"]) for crib in cribs)}
            except Capped:
                cache[key] = {"status": "score UNKNOWN"}
        rows[ident] = cache[key]
    dump(GENERATED / "pool_scores.json", {
        "start": start, "end": utc(), "training": digest(train_path), "forward": digest(fits_path),
        "reverse": digest(reverse_path), "rows": rows, "cpu_seconds": time.process_time() - began,
    })
    print("pooled context score", Counter(row["status"] for row in rows.values()))


def seal():
    start = utc()
    began = time.process_time()
    parts = ("training", "holdout", "fit_forward", "fit_reverse", "scores", "chart_forward", "chart_reverse")
    paths = {part: GENERATED / f"pool_{part}.json" for part in parts}
    files = {part: load(path) for part, path in paths.items()}
    for strategy in ("forward", "reverse"):
        assert files[f"fit_{strategy}"]["training"] == digest(paths["training"])
        assert files[f"chart_{strategy}"]["fits"] == digest(paths[f"fit_{strategy}"])
        assert files[f"chart_{strategy}"]["holdout"] == digest(paths["holdout"])
        assert files["scores"][strategy] == digest(paths[f"fit_{strategy}"])
    rows = {}
    for record in files["holdout"]["packets"]:
        ident, bodies = record["id"], record["bodies"]
        contexts = files["scores"]["rows"][ident]
        charts = [files[f"chart_{strategy}"]["charts"][ident] for strategy in ("forward", "reverse")]
        statuses = [contexts["status"], *(chart["status"] for chart in charts)]
        if any(status != "complete" for status in statuses):
            rows[ident] = {"status": "UNKNOWN", "stages": statuses}
            continue
        assert charts[0]["possible"] == charts[1]["possible"]
        fit = files["fit_forward"]["fits"][ident]
        base = classify(fit, bodies)
        limit = (3 * contexts["markers"]) // 20
        rows[ident] = {
            "status": "complete", "stable_chart": charts[0]["possible"], "forced": fit["forced"],
            "possible": fit["possible"], "density": base["density"], "density_pass": base["density_pass"],
            "errors": contexts["errors"], "markers": contexts["markers"], "limit": limit,
            "calls": {name: base["without_context_veto"] and charts[0]["possible"] and contexts["errors"][name] > limit
                      for name in RULES},
        }
    dump(GENERATED / "pool_sealed.json", {
        "start": start, "end": utc(), "inputs": {name: digest(path) for name, path in paths.items()},
        "rows": rows, "cpu_seconds": time.process_time() - began,
    })


def grade():
    start = utc()
    began = time.process_time()
    seal_path = GENERATED / "pool_sealed.json"
    sealed = load(seal_path)
    for part, value in sealed["inputs"].items():
        assert value == digest(GENERATED / f"pool_{part}.json")
    reveal = utc()
    assert reveal >= sealed["end"]
    answers_path = GENERATED / "pool_answers.json"
    answers = load(answers_path)
    training = load(GENERATED / "pool_training.json")
    holds = {row["id"]: row["bodies"] for row in load(GENERATED / "pool_holdout.json")["packets"]}
    base_windows = {row["id"]: row["cribs"] for row in load(GENERATED / "pool_base_training.json")["packets"]}
    train = {row["id"]: row["cribs"] for row in training["packets"]}
    packets = {packet["pair"]: packet for packet in answers["pairs"]}
    outputs = {arm: [] for arm in ARMS}
    counts = Counter()
    for ident, (pair, arm, base_id) in answers["ids"].items():
        packet = packets[pair]
        reserve = set(packet["reserve"])
        pools = packet["pools"]
        assert set(pools) == set(training["contexts"])
        assert Counter(itertools.chain.from_iterable(pools.values())) == Counter({label: 2 for label in reserve})
        restored_changes = 0
        for i, body in enumerate(packet["bodies"]):
            cipher = body["glyphs"][arm]
            if arm in ("pooled", "noisy_pooled"):
                gold = verify_control(body, "pooled", packet["chart"], reserve, pools)
                if arm == "noisy_pooled":
                    decoded = cipher.copy()
                    for body_index, position, old, new in packet["pooled_noise"]:
                        if body_index == i:
                            assert position in gold and decoded[position] == new and new in reserve and new != old
                            decoded[position] = old
                            restored_changes += 1
                    assert decoded == body["glyphs"]["pooled"]
                    assert all(left != right for left, right in zip(cipher, cipher[1:]))
            else:
                replay_body(body, arm, packet["chart"], reserve, packet["context_tags"], packet["swaps"], i >= 4)
            if i >= 4:
                assert holds[ident][i - 4] == cipher
            counts["body_replays"] += 1
            counts["ciphertext_tokens"] += len(cipher)
        if arm == "noisy_pooled":
            assert restored_changes == len(packet["pooled_noise"])
            counts["noisy_tokens"] += restored_changes
        for observed, original in zip(train[ident], base_windows[base_id]):
            assert {k: v for k, v in observed.items() if k != "glyphs"} == {
                k: v for k, v in original.items() if k != "glyphs"
            }
            body = packet["bodies"][observed["body"]]
            assert observed["glyphs"] == body["glyphs"][arm][observed["start"]:observed["stop"]]
            counts["training_spans"] += 1
        row = dict(sealed["rows"][ident])
        row.update({"id": ident, "pair": pair})
        if row["status"] == "complete":
            selected = set(row["forced"])
            assert selected <= reserve <= set(row["possible"])
            if arm != "drift":
                assert row["stable_chart"]
            if arm == "pooled":
                assert row["errors"]["two_pairs"] == 0
            if arm == "contextual":
                assert row["errors"]["one_pair"] == 0
            row["correct_calls"] = {name: call and len(selected) >= 16 for name, call in row["calls"].items()}
        outputs[arm].append(row)
        counts["classifications_replayed"] += 1
    summary = {}
    for arm, rows in outputs.items():
        complete = [row for row in rows if row["status"] == "complete"]
        summary[arm] = {"complete": len(complete),
                        "calls": {rule: sum(row["correct_calls" if arm == "insertion" else "calls"][rule]
                                            for row in complete) for rule in RULES}}
    duration = {name: load(GENERATED / f"pool_{name}.json")["cpu_seconds"]
                for name in ("fit_forward", "fit_reverse", "chart_forward", "chart_reverse", "scores")}
    duration.update(generate=answers["cpu_seconds"], seal=sealed["cpu_seconds"], grade=time.process_time() - began)
    dump(RESULTS / "pooled.json", {
        "start": start, "end": utc(), "answer_reveal": reveal, "seal_time": sealed["end"],
        "seal": digest(seal_path), "answer": digest(answers_path), "protocol": answers["protocol"],
        "rows": outputs, "summary": summary, "checks": dict(counts), "cpu_seconds": duration,
    })
    print(summary)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("tiny", "prepare", "train", "score", "chart", "seal", "grade"))
    parser.add_argument("--strategy", choices=("forward", "reverse"), default="forward")
    args = parser.parse_args()
    if args.stage in ("tiny", "prepare", "score", "seal", "grade"):
        globals()[args.stage]()
    elif args.stage == "train":
        fit_stage(args.strategy, "pool", 65)
    else:
        continuity_stage(args.strategy, "pool", 40)


if __name__ == "__main__":
    main()
