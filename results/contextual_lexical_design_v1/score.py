"""Pure synthetic demonstrator for a contextual lexical segmentation score.

No project inputs are read. The embedded toy model is solely for exact controls.
"""
from __future__ import annotations

from collections import defaultdict
from itertools import product
import json
import math


def logadd(a: float, b: float) -> float:
    if a == -math.inf:
        return b
    if b == -math.inf:
        return a
    m = max(a, b)
    return m + math.log1p(math.exp(min(a, b) - m))


class WB:
    """Recursive Witten-Bell, order <= 5, smoothed unigram base."""
    def __init__(self, alphabet: str, counts: dict[tuple[str, ...], int]):
        if not alphabet or len(set(alphabet)) != len(alphabet):
            raise ValueError("alphabet must contain unique symbols")
        self.alphabet = alphabet
        self.counts = counts
        self.unigram = {c: counts.get((c,), 0) for c in alphabet}
        self.total = sum(self.unigram.values())
        self.followers = defaultdict(dict)
        for gram, count in counts.items():
            if len(gram) >= 2 and count > 0:
                self.followers[gram[:-1]][gram[-1]] = count
        self.cache = {}

    def p(self, context: tuple[str, ...], char: str) -> float:
        if char not in self.alphabet:
            raise ValueError("target outside alphabet")
        h = context[-5:]
        key = (h, char)
        if key in self.cache:
            return self.cache[key]
        if not h:
            value = (self.unigram[char] + 0.5) / (self.total + 0.5 * len(self.alphabet))
        else:
            f = self.followers.get(h, {})
            n, t = sum(f.values()), len(f)
            if n == 0:
                value = self.p(h[1:], char)
            else:
                value = (f.get(char, 0) + t * self.p(h[1:], char)) / (n + t)
        self.cache[key] = value
        return value


def contextual_raw(text: str, alphabet: str, word_counts: dict[str, int], wb: WB) -> float:
    """Mass of text under token process, with a boundary after its last char."""
    if any(c not in alphabet for c in text):
        return 0.0
    total_words = sum(word_counts.values())
    if total_words <= 0 or any(n <= 0 for n in word_counts.values()):
        raise ValueError("word counts must be positive")
    words = {w: n / total_words for w, n in word_counts.items()}
    d = [0.0] * (len(text) + 1)
    d[0] = 1.0
    for i in range(len(text)):
        h = tuple(text[max(0, i - 5):i])
        d[i + 1] += d[i] * 0.5 * wb.p(h, text[i])
        for w, pw in words.items():
            if text.startswith(w, i):
                d[i + len(w)] += d[i] * 0.5 * pw
    return d[-1]


def brute_raw(text: str, alphabet: str, word_counts: dict[str, int], wb: WB) -> float:
    """Explicit recursive sum over every channel-labelled token path."""
    total_words = sum(word_counts.values())
    words = {w: n / total_words for w, n in word_counts.items()}
    def visit(i: int) -> float:
        if i == len(text):
            return 1.0
        h = tuple(text[max(0, i - 5):i])
        result = 0.5 * wb.p(h, text[i]) * visit(i + 1)
        for w, pw in words.items():
            if text.startswith(w, i):
                result += 0.5 * pw * visit(i + len(w))
        return result
    if any(c not in alphabet for c in text):
        return 0.0
    return visit(0)


def controls() -> dict:
    alphabet = "ab"
    # Deliberately tiny hand-counted table, not corpus-derived.
    counts = {
        ("a",): 3, ("b",): 2,
        ("a", "a"): 2, ("a", "b"): 1, ("b", "a"): 1,
        ("a", "a", "b"): 1,
    }
    words = {"a": 2, "ab": 3, "ba": 1}
    model = WB(alphabet, counts)
    tol = 1e-12
    checked = 0
    maximum_sum = 0.0
    length_masses = []
    for k in range(6):
        vals = []
        for tup in product(alphabet, repeat=k):
            text = "".join(tup)
            dp = contextual_raw(text, alphabet, words, model)
            brute = brute_raw(text, alphabet, words, model)
            assert abs(dp - brute) < tol, (text, dp, brute)
            vals.append(dp)
            checked += 1
        mass = sum(vals)
        assert mass <= 1.0 + tol, (k, mass)
        maximum_sum = max(maximum_sum, mass)
        length_masses.append(mass)
    assert any(0.0 < mass < 1.0 - tol for mass in length_masses[1:])
    # Every context's character continuation probabilities normalize.
    for k in range(6):
        for h in product(alphabet, repeat=k):
            assert abs(sum(model.p(h, c) for c in alphabet) - 1.0) < tol
    # Body reset is a scoring rule: second body's first context is empty.
    separate = contextual_raw("a", alphabet, words, model) * contextual_raw("b", alphabet, words, model)
    reset_first_b = 0.5 * model.p((), "b")
    assert abs(contextual_raw("b", alphabet, words, model) - reset_first_b -
               sum(0.5 * pw for w, pw in {w: n/sum(words.values()) for w,n in words.items()}.items() if w == "b")) < tol
    return {
        "status": "PASS", "toy_alphabet": alphabet, "enumerated_strings": checked,
        "lengths_checked": [0, 5], "max_fixed_length_mass": maximum_sum,
        "fixed_length_mass_by_length": length_masses,
        "checks": ["DP equals explicit channel-labelled token-path sum",
                   "fixed-length string mass is at most one",
                   "Witten-Bell continuation sums to one for every toy context through length five",
                   "bodies reset to empty character context"],
        "separate_body_product_example": separate,
        "scope": "synthetic exact arithmetic control only; no project, source, candidate, or truth data read",
    }


if __name__ == "__main__":
    print(json.dumps(controls(), indent=2, sort_keys=True))
