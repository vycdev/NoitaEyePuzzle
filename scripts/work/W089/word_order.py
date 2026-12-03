"""Use exact-bigram decoys that retain all the supplied words."""

import math
import random
from collections import Counter, defaultdict

from banks import EulerSampler
from decoys import LENGTHS, RESULTS, TOLERANCE, LanguageModel, WindowDraws, control_invariants, write_json
from transfer import PROSE, source_sections
from verify_main import PositionalModel, counts, load, parse, replay_window


CONTROLS = ("freely_shuffled", "same_boundary_letters", "same_word_bigrams")


def word_pairs(words):
    return Counter(zip(words, words[1:]))


class WordScores:
    def __init__(self, train):
        examples = [rune.split() for rune in train]
        self.unigrams = Counter(word for words in examples for word in words)
        self.bigrams = Counter(pair for words in examples for pair in zip(words, words[1:]))
        self.predecessors = Counter(word for words in examples for word in words[:-1])
        self.mass = sum(self.unigrams.values()) + len(self.unigrams) + 1

    def scores(self, words):
        visible = [word if word in self.unigrams else "" for word in words]
        priors = [(self.unigrams[word] + 1) / self.mass for word in visible]
        unigram = math.fsum(map(math.log, priors))
        bigram = math.fsum(
            math.log((self.bigrams[left, right] + prior) / (self.predecessors[left] + 1))
            for left, right, prior in zip(visible, visible[1:], priors[1:])
        )
        return unigram, bigram

    def independent_scores(self, words):
        normalized = [word if self.unigrams[word] else "" for word in words]
        unigrams = Counter(normalized)
        bigrams = word_pairs(normalized)
        unigram = math.fsum(
            n * (math.log(self.unigrams[word] + 1) - math.log(self.mass))
            for word, n in sorted(unigrams.items())
        )
        bigram = math.fsum(
            n * (
                math.log(self.bigrams[left, right] * self.mass + self.unigrams[right] + 1)
                - math.log(self.predecessors[left] + 1)
                - math.log(self.mass)
            )
            for (left, right), n in sorted(bigrams.items())
        )
        return unigram, bigram


def reorder(words, mode, rng):
    if mode == "freely_shuffled":
        internal = words[1:-1]
        rng.shuffle(internal)
        return [words[0], *internal, words[-1]]
    if mode == "same_boundary_letters":
        groups = defaultdict(list)
        for i, word in enumerate(words[1:-1], 1):
            groups[word[0], word[-1]].append(i)
        result = words.copy()
        for indices in groups.values():
            contents = [words[i] for i in indices]
            rng.shuffle(contents)
            for i, word in zip(indices, contents):
                result[i] = word
        return result
    if len(words) < 4:
        return words
    internal = EulerSampler(words[1:-1]).draw(rng, verify=True)
    return [words[0], *internal, words[-1]]


def decoy(body, mode, rng):
    words = body.split()
    before = " " if body.startswith(" ") else ""
    after = " " if body.endswith(" ") else ""
    assert before + " ".join(words) + after == body
    for attempt in range(1, 33):
        altered = reorder(words, mode, rng)
        if altered != words:
            break
    else:
        attempt = None
    assert altered[0] == words[0] and altered[-1] == words[-1]
    assert Counter(altered) == Counter(words)
    if mode == "same_word_bigrams":
        assert word_pairs(altered) == word_pairs(words)
    result = before + " ".join(altered) + after
    preserved = {"freely_shuffled": 2, "same_boundary_letters": 3, "same_word_bigrams": 4}[mode]
    control_invariants(body, result, preserved)
    assert all(counts(body, n) == counts(result, n) for n in range(1, preserved + 1))
    return result, attempt


def main():
    transfer = load(RESULTS / "transfer.json")
    results = {}
    for language in PROSE:
        number, _, _, sections = source_sections(language)
        runes, _ = parse(language)
        heldout = transfer["books"][language]["offsets"]
        earlier = [offset for packet in heldout for offset in packet]
        windows = WindowDraws(sections, earlier)
        occupied = [set() for _ in sections]
        for section, start, width in earlier:
            occupied[section].update(range(start, start + width))
        rng = random.Random(9100000 + number)
        check_rng = random.Random(9100000 + number)
        null_rngs = {mode: random.Random(9110000 + 10000 * i + number) for i, mode in enumerate(CONTROLS)}
        word = WordScores(runes[:25])
        char = {n: LanguageModel(runes[:25], n) for n in (3, 4, 5)}
        independent_char = {n: PositionalModel(runes[:25], n) for n in char}

        def replayed_scores(bodies):
            words = [body.split() for body in bodies]
            by_word_score = list(zip(*(word.scores(tokens) for tokens in words)))
            by_word_replay = list(zip(*(word.independent_scores(tokens) for tokens in words)))
            result = {f"char{n}": model.packet(bodies) for n, model in char.items()}
            for n, model in independent_char.items():
                assert abs(math.fsum(model.score(body) for body in bodies) - result[f"char{n}"]) < TOLERANCE
            for n, (a, b) in enumerate(zip(by_word_score, by_word_replay), 1):
                total = math.fsum(a)
                assert abs(total - math.fsum(b)) < TOLERANCE
                result[f"word{n}"] = total
            return result

        rows, best = [], None
        for i in range(16):
            drawn = [windows.draw(n, rng) for n in LENGTHS]
            original, offsets = zip(*drawn)
            assert list(offsets) == [replay_window(sections, occupied, n, check_rng) for n in LENGTHS]
            truth = replayed_scores(original)
            row = dict(offsets=offsets, controls={})
            for mode in CONTROLS:
                bodies, attempts = zip(*(decoy(body, mode, null_rngs[mode]) for body in original))
                control = replayed_scores(bodies)
                margins = {name: truth[name] - control[name] for name in truth}
                assert abs(margins["word1"]) <= TOLERANCE
                if mode != "freely_shuffled":
                    assert margins["char3"] == 0
                if mode == "same_word_bigrams":
                    assert margins["char4"] == 0 and abs(margins["word2"]) <= TOLERANCE
                changed = sum(sum(a != b for a, b in zip(left, right)) for left, right in zip(original, bodies))
                row["controls"][mode] = dict(
                    margins=margins, positions_changed=changed, attempts=attempts, scores=control, natural_scores=truth,
                )
                if mode == "same_boundary_letters" and 4 * changed >= sum(LENGTHS):
                    if best is None or control["char5"] > best[0]:
                        best = (control["char5"], i + 1, original, bodies)
            rows.append(row)
        if best:
            _, idx, originals, controls = best
            print(f"{language}, packet {idx}, original / same boundary-letter control")
            for original, control in zip(originals, controls):
                print(original)
                print(control)
        summary = {}
        for mode in CONTROLS:
            series = [row["controls"][mode] for row in rows]
            summary[mode] = dict(
                changed_packets=sum(row["positions_changed"] > 0 for row in series),
                material_changed_packets=sum(4 * row["positions_changed"] >= sum(LENGTHS) for row in series),
                unchanged_bodies=sum(x is None for row in series for x in row["attempts"]),
                scores={
                    name: dict(
                        wins=sum(row["margins"][name] > TOLERANCE for row in series),
                        ties=sum(abs(row["margins"][name]) <= TOLERANCE for row in series),
                        material_ties=sum(abs(row["margins"][name]) <= TOLERANCE and 4 * row["positions_changed"] >= sum(LENGTHS) for row in series),
                    )
                    for name in series[0]["margins"]
                },
            )
        results[language] = dict(packets=rows, summary=summary, reading_packet=best[1] if best else None)
    write_json(RESULTS / "word_order.json", dict(books=results))


if __name__ == "__main__":
    main()
