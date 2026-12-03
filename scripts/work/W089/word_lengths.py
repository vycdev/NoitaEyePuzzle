"""Measure finite word-bigram null support as word count increases."""

import bisect
import math
import random
import re
from collections import Counter

from context_types import type_size
from decoys import RESULTS, TOLERANCE, LanguageModel, WindowDraws, write_json
from transfer import PROSE, source_sections
from verify_contexts import contraction_count
from verify_main import PositionalModel, counts, load, parse, replay_window
from word_order import WordScores, reorder, word_pairs


WIDTHS = (16, 32, 64, 128)


class WordTrigram:
    def __init__(self, examples):
        self.baseline = WordScores(examples)
        sequences = [text.split() for text in examples]
        self.triples = Counter(
            triple for words in sequences for triple in zip(words, words[1:], words[2:])
        )
        self.prefix = Counter()
        for (u, v, _), n in self.triples.items():
            self.prefix[u, v] += n

    def score_both(self, sequence):
        word = self.baseline
        mapped = [w if word.unigrams[w] else "" for w in sequence]
        terms = []
        grouped = Counter(zip(mapped, mapped[1:], mapped[2:]))
        for u, v, w in zip(mapped, mapped[1:], mapped[2:]):
            unigram = (word.unigrams[w] + 1) / word.mass
            bigram = (word.bigrams[v, w] + unigram) / (word.predecessors[v] + 1)
            terms.append(math.log((self.triples[u, v, w] + bigram) / (self.prefix[u, v] + 1)))
        replay = []
        for (u, v, w), n in grouped.items():
            backoff = word.predecessors[v] + 1
            derived_numerator = word.mass * (backoff * self.triples[u, v, w] + word.bigrams[v, w]) + word.unigrams[w] + 1
            derived_denominator = word.mass * backoff * (self.prefix[u, v] + 1)
            replay.append(n * (math.log(derived_numerator) - math.log(derived_denominator)))
        score = math.fsum(terms)
        assert abs(score - math.fsum(replay)) < TOLERANCE
        return score


def exterior_conditioned_size(words):
    interior = words[1:-1]
    symbols = {word: chr(0xE000 + k) for k, word in enumerate(sorted(set(interior)))}
    encoded = "".join(symbols[word] for word in interior)
    grams = counts(encoded, 2)
    primary = type_size(grams, encoded[-1])
    assert primary == contraction_count(grams, encoded[-1])
    return primary


def longest_common(left, right):
    previous = [0] * (len(right) + 1)
    for token in left:
        row = [0]
        for j, other in enumerate(right, 1):
            row.append(previous[j - 1] + 1 if token == other else max(previous[j], row[-1]))
        previous = row
    return previous[-1]


def blocked_intervals(sections, offsets):
    locations = []
    for section in sections:
        local = [span.span() for span in re.finditer(r"[^ ]+", section)]
        locations.append(tuple(zip(*local)))
    blocked = []
    for section, start, width in offsets:
        begins, ends = locations[section]
        left = bisect.bisect_right(ends, start)
        right = bisect.bisect_left(begins, start + width)
        if right > left:
            blocked.append((section, left, right - left))
    return blocked


def main():
    transfer = load(RESULTS / "transfer.json")
    prior = load(RESULTS / "word_order.json")
    books = {}
    for language in PROSE:
        number, _, _, sections = source_sections(language)
        runes, _ = parse(language)
        char5 = LanguageModel(runes[:25], 5)
        replay5 = PositionalModel(runes[:25], 5)
        word3 = WordTrigram(runes[:25])
        known = word3.baseline
        earlier = [offset for packet in transfer["books"][language]["offsets"] for offset in packet]
        earlier += [offset for packet in prior["books"][language]["packets"] for offset in packet["offsets"]]
        blocked = blocked_intervals(sections, earlier)
        sequences = [section.split() for section in sections]
        draws = WindowDraws(sequences, blocked)
        occupied = [set() for _ in sequences]
        for section, left, width in blocked:
            occupied[section].update(range(left, left + width))
        rng = random.Random(9140000 + number)
        check_rng = random.Random(9140000 + number)
        decoy_rng = random.Random(9150000 + number)
        rows, best = [], None
        for i in range(16):
            window, offset = draws.draw(128, rng)
            assert replay_window(sequences, occupied, 128, check_rng) == offset
            row = dict(offset=offset, widths={})
            for width in WIDTHS:
                words = window[:width]
                size = exterior_conditioned_size(words)
                for attempt in range(1, 33):
                    control = reorder(words, "same_word_bigrams", decoy_rng)
                    if control != words:
                        break
                else:
                    attempt = None
                assert size > 1 or control == words
                assert Counter(control) == Counter(words) and word_pairs(control) == word_pairs(words)
                assert control[:2] == words[:2] and control[-2:] == words[-2:]
                truth = " ".join(words)
                alternate = " ".join(control)
                assert all(counts(truth, n) == counts(alternate, n) for n in range(1, 5))
                assert all(abs(a - b) <= TOLERANCE for a, b in zip(known.scores(words), known.scores(control)))
                char_difference = char5.score(truth) - char5.score(alternate)
                assert abs(char_difference - (replay5.score(truth) - replay5.score(alternate))) < TOLERANCE
                word_difference = word3.score_both(words) - word3.score_both(control)
                positions = sum(left != right for left, right in zip(words, control))
                row["widths"][width] = dict(
                    alternative_type_count=str(size),
                    word_positions_changed=positions,
                    word_lcs=longest_common(words, control),
                    char5_margin=char_difference,
                    word3_margin=word_difference,
                    unknown_words=sum(not known.unigrams[word] for word in words),
                    attempt=attempt,
                )
                if width == 128 and 4 * positions >= width:
                    score = char5.score(alternate)
                    if best is None or score > best[0]:
                        best = (score, i + 1, truth, alternate)
            rows.append(row)
        if best:
            _, idx, truth, alternate = best
            print(f"{language}, 128 words, source {idx}")
            print(truth)
            print(alternate)
        summary = {}
        for width in WIDTHS:
            series = [row["widths"][width] for row in rows]
            summary[width] = dict(
                changed=sum(row["word_positions_changed"] > 0 for row in series),
                material_controls=sum(4 * row["word_positions_changed"] >= width for row in series),
                singleton_types=sum(int(row["alternative_type_count"]) == 1 for row in series),
                char5_wins=sum(row["char5_margin"] > TOLERANCE for row in series),
                char5_ties=sum(abs(row["char5_margin"]) <= TOLERANCE for row in series),
                word3_wins=sum(row["word3_margin"] > TOLERANCE for row in series),
                word3_ties=sum(abs(row["word3_margin"]) <= TOLERANCE for row in series),
            )
        books[language] = dict(sources=rows, summary=summary, reading_source=best[1] if best else None)
    write_json(RESULTS / "word_lengths.json", dict(books=books))


if __name__ == "__main__":
    main()
