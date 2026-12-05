"""Verify score arithmetic, stored control ranks, and artifact bounds."""

from collections import Counter
from hashlib import sha256
import json
import math
from time import perf_counter

from model import MODULUS, OUT, RESULTS, ROOT
from trial import EDITIONS, edition_halves, write_json


def load(path):
    return json.loads(path.read_bytes())


def verify_pin(pin):
    path = ROOT / pin["path"]
    content = path.read_bytes()
    if len(content) != pin["bytes"] or sha256(content).hexdigest() != pin["sha256"]:
        raise AssertionError(f"Receipt pin mismatch for {path.name}")


def literal_language_models():
    models = {}
    for language in EDITIONS:
        source = edition_halves(language)[0]
        triples = Counter(zip(source, source[1:], source[2:]))
        prefixes = Counter()
        for (x, y, _), n in triples.items():
            prefixes[x, y] += n
        models[language] = (triples, prefixes)
    return models


def score_again(packet, models):
    occurrences = Counter()
    for panel in packet.values():
        occurrences.update(zip(panel, panel[1:], panel[2:]))
    return {
        language: math.fsum(
            n * math.log((triples[x, y, z] + 1) / (contexts[x, y] + MODULUS))
            for (x, y, z), n in occurrences.items()
        ) / sum(occurrences.values())
        for language, (triples, contexts) in models.items()
    }


def main():
    started = perf_counter()
    primary = load(RESULTS / "trial.json")
    secondary = load(RESULTS / "new_schedules.json")
    models = literal_language_models()
    errors = []
    for receipt, field in ((primary, "literal_measurements"), (secondary, "scores")):
        verify_pin(receipt["review"])
        for setting, text in receipt["literal_packets"].items():
            errors.extend(abs(score - receipt[field][setting]["scores"][lang])
                          for lang, score in score_again(text, models).items())
    for pin in primary["inputs"]:
        verify_pin(pin)
    winner_scores = {}
    for mode, record in primary["comparison"].items():
        verify_pin(record["bulk"])
        bulk = load(OUT / f"{mode}_controls.json")
        for data, compact in zip(bulk, record["maxima"]):
            scores = {setting: score_again(packet, models) for setting, packet in data["plaintext"].items()}
            maximum = max(score for meanings in scores.values() for score in meanings.values())
            errors.append(abs(compact["maximum"] - maximum))
            errors.append(abs(compact["maximum"] - scores[compact["arm"]][compact["language"]]))
        inclusive = (1 + sum(row["maximum"] >= primary["literal_maximum"][0] for row in record["maxima"])) / 100
        joint = secondary["controls"][mode]
        joint_inclusive = (1 + sum(row["maximum"] >= secondary["joint_maximum"][0] for row in joint["maxima"])) / 100
        if inclusive != record["inclusive_p"] or joint_inclusive != joint["inclusive_p"]:
            raise AssertionError("Wrong inclusive menu rank")
        joint_review = load(OUT / "new_schedules_review.json")["joint_null_winners"][mode]
        joint_score = max(score_again(joint_review, models).values())
        if len(record["maxima"]) != 99 or len(bulk) != 99 or len(joint["maxima"]) != 99:
            raise AssertionError("Incomplete diagnostic reference")
        errors.append(abs(joint_score - joint["winning_draw"]["maximum"]))
        winner_scores[mode] = [inclusive, joint_inclusive]
    if max(errors) > 1e-12:
        raise AssertionError("Independent count-based score disagrees")
    names = ("trial", "constraints", "new_schedules", "substitution_bound", "calibration", "moving_hands")
    compact = {name: (RESULTS / f"{name}.json").stat().st_size for name in names}
    if max(compact.values()) >= 2**20 or sum(compact.values()) >= 5 * 2**20:
        raise AssertionError("Work-item receipts exceed their artifact budget")
    write_json(RESULTS / "verification.json", {
        "score_comparisons": len(errors), "largest_absolute_difference": max(errors),
        "primary_and_joint_inclusive_comparisons": winner_scores, "compact_bytes": compact,
        "wall_seconds": perf_counter() - started,
    })


if __name__ == "__main__":
    main()
