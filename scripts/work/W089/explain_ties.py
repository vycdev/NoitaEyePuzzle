"""Replay long word-bigram controls and identify their remaining score terms."""

import itertools
import math
import random
from collections import Counter

from decoys import RESULTS, TOLERANCE, write_json
from transfer import PROSE, source_sections
from verify_main import counts, load, parse
from word_lengths import WIDTHS, WordTrigram
from word_order import reorder, word_pairs


def span_three(words):
    text = " ".join(words)
    labels = []
    for i, word in enumerate(words):
        if i:
            labels.append(-1)
        labels.extend([i] * len(word))
    result = Counter()
    for start in range(len(text) - 4):
        window = labels[start:start + 5]
        touched = set(window) - {-1}
        if len(touched) == 3:
            left, middle, right = sorted(touched)
            assert right - left == 2 and len(words[middle]) == 1
            result[text[start:start + 5]] += 1
    return result


def subtract(left, right):
    result = left.copy()
    result.subtract(right)
    return {key: value for key, value in result.items() if value}


def finite_check():
    classes = {}
    enrolled = 0
    for length in range(4, 8):
        for words in itertools.product(("A", "B", "AB", "BA"), repeat=length):
            key = (words[:2], words[-2:], tuple(sorted(word_pairs(words).items())))
            rest = subtract(counts(" ".join(words), 5), span_three(words))
            if key in classes:
                assert classes[key] == rest
            else:
                classes[key] = rest
            enrolled += 1
    return dict(word_strings=enrolled, groups=len(classes))


def learned_gain(model, source, control):
    scores = model.baseline

    def normalized(words):
        visible = [word if scores.unigrams[word] else "" for word in words]
        return Counter(
            triple for triple in zip(visible, visible[1:], visible[2:]) if model.triples[triple]
        )

    diff = subtract(normalized(source), normalized(control))
    values = []
    for (a, b, c), amount in diff.items():
        unigram = (scores.unigrams[c] + 1) / scores.mass
        bigram = (scores.bigrams[b, c] + unigram) / (scores.predecessors[b] + 1)
        values.append(amount * math.log1p(model.triples[a, b, c] / bigram))
    return math.fsum(values), len(diff)


def main():
    controls = finite_check()
    prior = load(RESULTS / "word_lengths.json")
    books = {}
    for lang in PROSE:
        number, _, _, sections = source_sections(lang)
        words_by_section = [item.split() for item in sections]
        runes, _ = parse(lang)
        model = WordTrigram(runes[:25])
        rng = random.Random(9150000 + number)
        details = []
        largest_error = 0.0
        for row in prior["books"][lang]["sources"]:
            section, start, size = row["offset"]
            original = words_by_section[section][start:start + size]
            assert size == len(original) == 128
            for width in WIDTHS:
                words = original[:width]
                for attempt in range(1, 33):
                    alternative = reorder(words, "same_word_bigrams", rng)
                    if alternative != words:
                        break
                else:
                    attempt = None
                expected = row["widths"][str(width)]
                assert expected["attempt"] == attempt
                assert expected["word_positions_changed"] == sum(u != v for u, v in zip(words, alternative))
            all_changes = subtract(counts(" ".join(original), 5), counts(" ".join(alternative), 5))
            boundary_changes = subtract(span_three(original), span_three(alternative))
            assert all_changes == boundary_changes
            score, terms = learned_gain(model, original, alternative)
            largest_error = max(largest_error, abs(score - row["widths"]["128"]["word3_margin"]))
            details.append(dict(
                singleton_word_occurrences=sum(len(word) == 1 for word in original),
                out_of_vocabulary=sum(not model.baseline.unigrams[word] for word in original),
                differing_character_5grams=len(all_changes),
                differing_observed_word_triples=terms,
            ))
        assert largest_error < TOLERANCE
        books[lang] = dict(
            windows=details,
            max_word_trigram_margin_error=largest_error,
            windows_with_no_5gram_change=sum(row["differing_character_5grams"] == 0 for row in details),
            windows_with_no_observed_trigram_change=sum(row["differing_observed_word_triples"] == 0 for row in details),
            singleton_words=sum(row["singleton_word_occurrences"] for row in details),
            out_of_vocabulary=sum(row["out_of_vocabulary"] for row in details),
        )
    write_json(RESULTS / "tie_explanation.json", dict(books=books, finite_check=controls))


if __name__ == "__main__":
    main()
