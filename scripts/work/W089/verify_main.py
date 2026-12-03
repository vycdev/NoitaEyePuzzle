"""Replay source extraction, draws, scoring and the sealed W089 labels."""

import bisect
import hashlib
import itertools
import json
import math
import random
import re
import unicodedata
from collections import Counter
from pathlib import Path


ROOT = Path(__file__).resolve().parents[3]
GENERATED = ROOT / "generated/work_W089"
RESULTS = ROOT / "results/work/W089"
SYMBOLS = frozenset("ABCDEFGHIJKLMNOPQRSTUVWXYZÅÄÖ ")


def load(path):
    return json.loads(path.read_bytes())


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def parse(language):
    variant = {"EN": "english_pg5186", "FI": "finnish_pg7000"}[language]
    source = ROOT / f"data/reference_texts/kalevala_{variant}.txt"
    text = source.read_text(encoding="utf-8-sig")
    if language == "EN":
        sections = re.split(r"(?m)^RUNE [IVXLCDM]+\.[ \t]*\n[^\n]*\n", text.split("\nEPILOGUE\n")[0])
    else:
        sections = re.split(
            r"(?m)^ +\w+ runo[ \t]*\n",
            text.split("*** END OF THE PROJECT GUTENBERG")[0],
        )
    runes = []
    for section in sections[1:]:
        normalized = unicodedata.normalize("NFC", section).upper()
        replaced = "".join(c if c in SYMBOLS else " " for c in normalized)
        runes.append(" ".join(replaced.split()))
    assert len(runes) == 50
    return runes, digest(source)


def counts(text, order):
    return Counter(text[i : i + order] for i in range(len(text) + 1 - order))


class PositionalModel:
    def __init__(self, texts, order):
        joint, prefix = Counter(), Counter()
        for text in texts:
            for right in range(order, len(text) + 1):
                gram = text[right - order : right]
                joint[gram] += 1
                prefix[gram[:-1]] += 1
        self.order = order
        self.joint = joint
        self.prefix = prefix

    def score(self, text):
        return math.fsum(
            math.log(self.joint[text[i : i + self.order]] + 1)
            - math.log(self.prefix[text[i : i + self.order - 1]] + 30)
            for i in range(len(text) + 1 - self.order)
        )


def replay_window(runes, occupied, width, rng):
    limits = list(itertools.accumulate(max(0, len(rune) + 1 - width) for rune in runes))
    for _ in range(4096):
        position = rng.randrange(limits[-1])
        rune = bisect.bisect_right(limits, position)
        start = position - ([0] + limits)[rune]
        selected = set(range(start, start + width))
        if selected.isdisjoint(occupied[rune]):
            occupied[rune].update(selected)
            return rune, start, width
    raise RuntimeError("Independent source replay reached its cap")


def replay_trail(body, rng):
    # Recursive reverse postorder with edge cursors, independent of the stack loop.
    indexed = {}
    for i, current in enumerate(body[:-1]):
        indexed.setdefault(current, []).append(i + 1)
    for outgoing in indexed.values():
        rng.shuffle(outgoing)
    traversals = {char: iter(reversed(outgoing)) for char, outgoing in indexed.items()}
    reverse = []

    def visit(char):
        for right in traversals.get(char, ()):
            visit(body[right])
        reverse.append(char)

    visit(body[0])
    return "".join(reversed(reverse))


def verify():
    receipt = load(RESULTS / "paired.json")
    for name in ("input", "evaluator", "seal"):
        assert digest(GENERATED / f"main.{name}.json") == receipt["hashes"][name]
    for name, expected in receipt["source_hashes"].items():
        assert digest(Path(__file__).with_name(name)) == expected
    sealed = load(GENERATED / "main.seal.json")
    inputs = load(GENERATED / "main.input.json")
    side_seed = bytes.fromhex(receipt["evaluator_seed"])
    assert hashlib.sha256(side_seed).hexdigest() == inputs["side_seed_commitment"]
    side_rng = random.Random(int.from_bytes(side_seed, "big"))
    result = {}
    for language in ("EN", "FI"):
        book = receipt["books"][language]
        runes, book_hash = parse(language)
        assert book_hash == book["book_sha256"]
        assert runes[:25] == inputs["books"][language]["train"]
        assert list(map(len, runes[25:])) == book["test_lengths"]
        occupied = [set() for _ in runes[25:]]
        models = [PositionalModel(runes[:25], i) for i in (1, 2, 3)]
        source_rng = random.Random(book["source_seed"])
        decoy_rng = random.Random(book["decoy_seed"])
        max_error = 0.0
        regenerated_attempts = 0
        independent_wins = 0
        for row, pair, expected in zip(book["rows"], inputs["books"][language]["pairs"], sealed["books"][language]):
            side = side_rng.randrange(2)
            assert side == row["original"]
            original, decoy = pair[side], pair[1 - side]
            replayed_scores = [[[], []] for _ in models]
            for width, source, control, offset, attempt in zip(
                receipt["lengths"], original, decoy, row["offsets"], row["attempts"]
            ):
                rune, start, size = replay_window(runes[25:], occupied, width, source_rng)
                assert [rune, start, size] == offset
                assert source == runes[rune + 25][start : start + size]
                for index in range(1, (attempt or 32) + 1):
                    alternative = replay_trail(source, decoy_rng)
                    regenerated_attempts += 1
                    assert (alternative != source) == (index == attempt)
                assert alternative == control
                assert source[0] == control[0] and source[-1] == control[-1]
                assert counts(source, 1) == counts(control, 1)
                assert counts(source, 2) == counts(control, 2)
                for model, per_side in zip(models, replayed_scores):
                    per_side[side].append(model.score(source))
                    per_side[1 - side].append(model.score(control))
            for actual, prior in zip(replayed_scores, expected["body_scores"]):
                for actual_side, prior_side in zip(actual, prior):
                    max_error = max(max_error, *(abs(x - y) for x, y in zip(actual_side, prior_side)))
            assert replayed_scores[0][0] == replayed_scores[0][1]
            assert replayed_scores[1][0] == replayed_scores[1][1]
            left, right = map(math.fsum, replayed_scores[2])
            choice = None if abs(right - left) <= 1e-10 else int(right > left)
            assert expected["selected"] == row["selected"] == choice
            independent_wins += choice == side
        assert independent_wins == book["wins"] and max_error < 1e-10
        result[language] = dict(
            training_runes=25,
            heldout_characters=sum(map(len, occupied)),
            body_pairs=len(book["rows"]) * len(receipt["lengths"]),
            independently_replayed_attempts=regenerated_attempts,
            max_body_score_error_nats=max_error,
            wins=independent_wins,
        )
    with (RESULTS / "paired_replay.json").open("x", encoding="utf-8") as handle:
        json.dump(result, handle, indent=2, sort_keys=True)
        handle.write("\n")


if __name__ == "__main__":
    verify()
