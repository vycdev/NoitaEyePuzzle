"""Withhold the pairing and seal a train-only matching before testing it."""

from collections import defaultdict
from hashlib import sha256
from itertools import combinations
import json
from math import fsum
from pathlib import Path
import sys
from time import perf_counter

from dose350 import Fold, combine, count_panel
from matching350 import greedy, matching
from score350 import LABELS, PERIOD, cells, score_groups

ROOT = Path(__file__).resolve().parents[3]
BULK = ROOT / "generated/work_W350"
RESULTS = ROOT / "results/work/W350"
NAMESPACE = "W350|infer"


def store(path, value):
    with path.open("x", encoding="utf-8") as handle:
        json.dump(value, handle, separators=(",", ":"), allow_nan=False)
        handle.write("\n")


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def load(path):
    return json.loads(path.read_bytes())


def generate():
    from design350 import PACKETS, PROPOSALS, Rune, english_runes, euler_twin, finnish_runes
    from design350 import interval, proposal, seeded, ticket

    class FirstThird(Rune):
        def support(self, length, forbidden_first, forbidden_deltas, used):
            hi = len(self.source) - length + 1
            support = interval(0, hi) & ~self.ranks[forbidden_first]
            for start, end in used:
                support &= ~interval(max(0, start - length + 1), min(hi, end))
            for offset in range(length - 1):
                support &= ~(self.deltas[forbidden_deltas[offset % PERIOD]] >> offset)
                if not support:
                    break
            return support

    begin = perf_counter()
    training, holdout, answers = [], [], []
    for language, loader in (("EN", english_runes), ("FI", finnish_runes)):
        sources = [FirstThird(rune[:len(rune) // 3]) for rune in loader()]
        occupied = defaultdict(list)
        for index in range(PACKETS):
            attempts = []
            case = {"language": language, "index": index, "attempts": attempts}
            answers.append(case)
            for attempt in range(1, PROPOSALS + 1):
                outcome, plant = proposal(NAMESPACE, language, index, attempt, sources, occupied)
                attempts.append(outcome)
                if plant is not None:
                    break
            if plant is None:
                case["status"] = "proposal_cap"
                continue

            for rune, lo, hi, _, _ in plant["windows"]:
                occupied[rune].append((lo, hi))
            panels = plant.pop("panels")
            case.update(plant)
            try:
                twin = euler_twin(panels, NAMESPACE, language, index)
            except RuntimeError as error:
                case["status"] = "euler_cap"
                case["euler_error"] = str(error)
                continue
            if twin == panels:
                case["status"] = "euler_identity"
                continue

            case["status"] = "complete"
            case["tickets"] = {arm: ticket(NAMESPACE, language, index, arm) for arm in ("plant", "euler")}
            for arm, body_set in (("plant", panels), ("euler", twin)):
                token = case["tickets"][arm]
                training.append({"id": token, "panels": body_set[:6]})
                holdout.append({"id": token, "panels": body_set[6:]})

    seeded(NAMESPACE, "training-order").shuffle(training)
    seeded(NAMESPACE, "holdout-order").shuffle(holdout)
    store(BULK / "infer_training.json", training)
    store(BULK / "infer_holdout.json", holdout)
    store(BULK / "infer_answers.json", answers)
    store(BULK / "infer_generation.json", {"generation_seconds": perf_counter() - begin,
          "sha256": {name: digest(BULK / name) for name in
                     ("infer_training.json", "infer_holdout.json", "infer_answers.json")}})
    print(f"Wrote {len(training)} training and holdout tickets")


def training_weights(panels):
    assert len(panels) == 6
    counts = [count_panel(panels, body) for body in range(6)]
    folds = [Fold(combine([counts[i] for i in range(6) if i != held]), counts[held]) for held in range(6)]
    weights = [[0] * PERIOD for _ in range(PERIOD)]
    for a, b in combinations(range(PERIOD), 2):
        gain = fsum(fold.predict(phase, companion, 8, 8) - fold.predict(phase, phase, 0, 8)
                    for fold in folds for phase, companion in ((a, b), (b, a)))
        weights[a][b] = weights[b][a] = round(1_000_000 * gain)
    return weights


def select():
    begin = perf_counter()
    training_path = BULK / "infer_training.json"
    selection_path = BULK / "infer_selection.json"
    training = load(training_path)
    rows = []
    for packet in training:
        assert sorted(packet) == ["id", "panels"]
        weights = training_weights(packet["panels"])
        rows.append({"id": packet["id"], "weights": weights,
                     "greedy": greedy(weights, tuple(range(PERIOD))), "exact": matching(weights)})
    store(selection_path, rows)
    store(RESULTS / "infer_selection_seal.json", {"train_sha256": digest(training_path),
          "selector_sha256": digest(Path(__file__)), "selection_sha256": digest(selection_path),
          "tickets": len(rows), "selection_seconds": perf_counter() - begin,
          "exact_completions": sum(row["exact"]["proof"] is not None for row in rows)})
    print(f"Sealed {len(rows)} training-only selections")


def score():
    begin = perf_counter()
    selection_path = BULK / "infer_selection.json"
    training_path = BULK / "infer_training.json"
    seal = load(RESULTS / "infer_selection_seal.json")
    assert digest(selection_path) == seal["selection_sha256"]
    assert digest(training_path) == seal["train_sha256"]
    assert digest(Path(__file__)) == seal["selector_sha256"]
    choices = {row["id"]: row for row in load(selection_path)}
    training = {row["id"]: row["panels"] for row in load(training_path)}
    holdout_path = BULK / "infer_holdout.json"
    heldout = load(holdout_path)
    results = []
    individual = [[phase] for phase in range(PERIOD)]
    for packet in heldout:
        token = packet["id"]
        train = combine([count_panel(training[token], body) for body in range(6)])
        held = cells(packet["panels"], range(3))
        groupings = [individual, choices[token]["greedy"], choices[token]["exact"]["pairs"]]
        results.append({"id": token, "heldout": len(held),
                        "log_probabilities": [score_groups(train, held, grouping) for grouping in groupings]})
    scores = RESULTS / "infer_scores.json"
    store(scores, results)
    store(RESULTS / "infer_score_seal.json", {"selection_sha256": digest(selection_path),
          "holdout_sha256": digest(holdout_path), "scores_sha256": digest(scores),
          "tickets": len(results), "scoring_seconds": perf_counter() - begin})
    print(f"Sealed {len(results)} held-out score rows")


if __name__ == "__main__":
    {"generate": generate, "select": select, "score": score}[sys.argv[1]]()
