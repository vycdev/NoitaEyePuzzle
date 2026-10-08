"""First-order Witten-Bell generated-word model and synthetic exact controls."""
from __future__ import annotations

from collections import Counter, defaultdict
from itertools import product
import json
import math

EOW = "<EOW>"
BOW = "<BOW>"
ALPHA = 0.5


class WordWB:
    def __init__(self, alphabet: str, unigrams: dict[str, int],
                 followers: dict[str, dict[str, int]]):
        if not alphabet or len(set(alphabet)) != len(alphabet):
            raise ValueError("alphabet must contain unique characters")
        if EOW in alphabet or BOW in alphabet:
            raise ValueError("reserved marker collides with alphabet")
        self.alphabet = alphabet
        self.outputs = tuple(alphabet) + (EOW,)
        self.unigrams = dict(unigrams)
        self.total = sum(self.unigrams.get(y, 0) for y in self.outputs)
        if self.total <= 0:
            raise ValueError("empty training output counts")
        self.followers = {h: dict(row) for h, row in followers.items()}
        self.base = {
            y: (self.unigrams.get(y, 0) + ALPHA)
               / (self.total + ALPHA * len(self.outputs))
            for y in self.outputs
        }
        self._cache: dict[tuple[str, str], float] = {}

    def probability(self, context: str | None, target: str) -> float:
        if target not in self.outputs:
            raise ValueError("target outside output alphabet")
        if context is None:
            return self.base[target]
        key = (context, target)
        if key in self._cache:
            return self._cache[key]
        row = self.followers.get(context, {})
        n = sum(row.values())
        t = len(row)
        p = self.base[target] if n == 0 else (
            row.get(target, 0) + t * self.base[target]
        ) / (n + t)
        self._cache[key] = p
        return p

    def first_distribution(self) -> dict[str, float]:
        raw = {c: self.probability(BOW, c) for c in self.alphabet}
        total = sum(raw.values())
        if total <= 0.0:
            raise ValueError("BOW has no positive first-character mass")
        return {c: raw[c] / total for c in self.alphabet}

    def word_probability(self, word: str) -> float:
        if not word or any(c not in self.alphabet for c in word):
            return 0.0
        p = self.first_distribution()[word[0]]
        for previous, char in zip(word, word[1:]):
            p *= self.probability(previous, char)
        return p * self.probability(word[-1], EOW)

    def length_masses(self, max_length: int) -> tuple[list[float], float]:
        """Return g_1..g_L and probability G has length greater than L."""
        if max_length < 1:
            raise ValueError("max_length must be positive")
        start = self.first_distribution()
        alive = dict(start)  # probability mass after the first emitted letter
        lengths = []
        for length in range(1, max_length + 1):
            lengths.append(sum(alive[c] * self.probability(c, EOW) for c in self.alphabet))
            if length < max_length:
                next_alive = {c: 0.0 for c in self.alphabet}
                for previous, mass in alive.items():
                    for char in self.alphabet:
                        next_alive[char] += mass * self.probability(previous, char)
                alive = next_alive
        tail = sum(alive[c] * (1.0 - self.probability(c, EOW)) for c in self.alphabet)
        return lengths, tail

    def to_object(self) -> dict:
        return {
            "format": "first-order-generated-word-wb-v1",
            "alphabet": self.alphabet,
            "bow": BOW,
            "eow": EOW,
            "additive_unigram_alpha": ALPHA,
            "unigrams": {y: self.unigrams.get(y, 0) for y in self.outputs},
            "followers": [
                {"context": context,
                 "next": [{"symbol": y, "count": count}
                          for y, count in sorted(row.items())]}
                for context, row in sorted(self.followers.items())
            ],
        }


def train_from_word_counts(alphabet: str, word_counts: dict[str, int]) -> WordWB:
    if not word_counts or any(not w or not isinstance(n, int) or n <= 0
                              for w, n in word_counts.items()):
        raise ValueError("training words must be nonempty with positive integer counts")
    unigram = Counter()
    followers: dict[str, Counter] = defaultdict(Counter)
    for word, count in word_counts.items():
        if any(c not in alphabet for c in word):
            raise ValueError("training word outside alphabet")
        previous = BOW
        for char in word:
            unigram[char] += count
            followers[previous][char] += count
            previous = char
        unigram[EOW] += count
        followers[previous][EOW] += count
    return WordWB(alphabet, dict(unigram), {h: dict(r) for h, r in followers.items()})


def empirical_distribution(word_counts: dict[str, int]) -> dict[str, float]:
    total = sum(word_counts.values())
    if total <= 0:
        raise ValueError("empty empirical word counts")
    return {w: n / total for w, n in word_counts.items()}


def token_probability(word: str, empirical: dict[str, float], model: WordWB) -> float:
    if not word:
        return 0.0
    return 0.5 * empirical.get(word, 0.0) + 0.5 * model.word_probability(word)


def forward_raw(text: str, empirical: dict[str, float], model: WordWB) -> float:
    """Exact probability mass of all tokenizations ending at text boundary."""
    if any(c not in model.alphabet for c in text):
        return 0.0
    n = len(text)
    d = [0.0] * (n + 1)
    d[0] = 1.0
    first = model.first_distribution()
    for i in range(n):
        prefix_letter_mass = first[text[i]]
        for j in range(i + 1, n + 1):
            word = text[i:j]
            if j > i + 1:
                prefix_letter_mass *= model.probability(text[j - 2], text[j - 1])
            generated = prefix_letter_mass * model.probability(word[-1], EOW)
            edge = 0.5 * empirical.get(word, 0.0) + 0.5 * generated
            d[j] += d[i] * edge
    return d[n]


def brute_raw(text: str, empirical: dict[str, float], model: WordWB) -> float:
    if not text:
        return 1.0
    return sum(token_probability(text[:j], empirical, model) * brute_raw(text[j:], empirical, model)
               for j in range(1, len(text) + 1))


def token_length_masses(empirical: dict[str, float], generated: list[float]) -> list[float]:
    result = []
    for length, g in enumerate(generated, start=1):
        emp = sum(p for word, p in empirical.items() if len(word) == length)
        result.append(0.5 * emp + 0.5 * g)
    return result


def renewal_z(token_lengths: list[float]) -> list[float]:
    z = [1.0]
    for n in range(1, len(token_lengths) + 1):
        z.append(sum(token_lengths[length - 1] * z[n - length]
                     for length in range(1, n + 1)))
    return z


def synthetic_controls() -> dict:
    alphabet = "ab"
    counts = {"a": 3, "ab": 2, "ba": 1}
    empirical = empirical_distribution(counts)
    model = train_from_word_counts(alphabet, counts)
    tolerance = 1e-12

    for context in [None, BOW, *alphabet]:
        assert abs(sum(model.probability(context, y) for y in model.outputs) - 1.0) < tolerance
    first = model.first_distribution()
    assert abs(sum(first.values()) - 1.0) < tolerance
    assert all(p > 0.0 for p in first.values())
    assert model.word_probability("") == 0.0

    max_length = 6
    g, tail = model.length_masses(max_length)
    assert abs(sum(g) + tail - 1.0) < tolerance
    assert tail > 0.0
    for length, expected in enumerate(g, start=1):
        observed = sum(model.word_probability("".join(chars))
                       for chars in product(alphabet, repeat=length))
        assert abs(observed - expected) < tolerance, (length, observed, expected)
        assert all(model.word_probability("".join(chars)) > 0.0
                   for chars in product(alphabet, repeat=length))

    token_lengths = token_length_masses(empirical, g)
    assert abs(sum(token_lengths) + 0.5 * tail - 1.0) < tolerance
    z = renewal_z(token_lengths)
    checked = 0
    for n in range(max_length + 1):
        strings = ["".join(chars) for chars in product(alphabet, repeat=n)]
        masses = []
        for text in strings:
            dp = forward_raw(text, empirical, model)
            brute = brute_raw(text, empirical, model)
            assert abs(dp - brute) < tolerance, (text, dp, brute)
            masses.append(dp)
            checked += 1
        assert abs(sum(masses) - z[n]) < tolerance, (n, sum(masses), z[n])
        if n:
            assert all(forward_raw(text, empirical, model) > 0.0 for text in strings)

    return {
        "status": "PASS",
        "toy_alphabet": alphabet,
        "toy_training_word_counts": counts,
        "enumerated_decoded_strings": checked,
        "enumerated_generated_words": sum(len(alphabet) ** n for n in range(1, max_length + 1)),
        "max_length_checked": max_length,
        "generated_word_length_masses": g,
        "generated_word_tail_after_max_length": tail,
        "token_length_masses": token_lengths,
        "renewal_Z_by_length": z,
        "checks": [
            "Witten-Bell output probabilities normalize at base/BOW/letter contexts",
            "BOW first-character law normalizes and every first character has positive probability",
            "empty generated word has zero probability; every enumerated nonempty word has positive probability",
            "generated length masses plus exact survival tail sum to one",
            "enumerated word probabilities at each length equal the matrix length law",
            "forward DP equals explicit segmentation recursion for every toy string",
            "summed fixed-length string masses equal exact renewal Z_n",
        ],
        "scope": "hand-counted synthetic model only; no project text, candidate, truth, or target data read",
    }


if __name__ == "__main__":
    print(json.dumps(synthetic_controls(), indent=2, sort_keys=True))
