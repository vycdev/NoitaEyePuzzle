"""Certify voiced allograph aliases of the complete synthetic ordered-pair plants."""

from collections import Counter, defaultdict
from itertools import product
import json
import time

from replay import BULK, MARKS, RESULTS, load, words_from_public_book


MODES = ("B", "AB")


def vocab_index(vocabulary):
    index = {mode: defaultdict(set) for mode in MODES}
    for word in vocabulary:
        if 6 <= len(word) <= 10:
            shorter, last = word[:-1], word[-1]
            for gap in (1, 2, 3):
                index["B"][shorter, gap].add(("", last))
        if 7 <= len(word) <= 11:
            last = word[-1]
            for gap in (1, 2, 3):
                at = len(word) - gap - 2
                shorter = word[:at] + word[at + 1:-1]
                index["AB"][shorter, gap].add((word[at], last))
    return index


def direct_table(events, alphabet, vocabulary, mode):
    first = ("",) if mode == "B" else alphabet
    weights = Counter()
    for word, gap, a, b in events:
        cut = len(word) - gap
        front, back = word[:cut], word[cut:]
        for x, y in product(first, alphabet):
            if front + x + back + y in vocabulary:
                weights[a, b, x, y] += 1
    return weights


def deletion_table(events, index):
    return Counter((a, b, x, y) for word, gap, a, b in events for x, y in index[word, gap])


def reduced_choices(letters, active):
    # Every other letter has identical all-zero entries, so keep its first tie representative.
    inactive = next((letter for letter in letters if letter not in active), None)
    return sorted(active if inactive is None else active | {inactive})


def fit(table, alphabet, mode, reverse=False):
    first = ("",) if mode == "B" else alphabet
    last = alphabet
    if reverse:
        table = Counter({(b, a, y, x): n for (a, b, x, y), n in table.items()})
        first, last = last, first
    active_left = [set() for _ in range(3)]
    active_right = [set() for _ in range(3)]
    for a, b, x, y in table:
        active_left[a].add(x)
        active_right[b].add(y)
    left = [reduced_choices(first, active) for active in active_left]
    right = [reduced_choices(last, active) for active in active_right]

    choice = None
    evaluated = 0
    for assignment in product(*left):
        count = 0
        opposite = []
        for b, candidates in enumerate(right):
            score, letter = min((-sum(table[a, b, x, y] for a, x in enumerate(assignment)), y)
                                for y in candidates)
            count -= score
            opposite.append(letter)
        complete = tuple(opposite) + assignment if reverse else assignment + tuple(opposite)
        rank = -count, complete
        if choice is None or rank < choice:
            choice = rank
        evaluated += 1
    return -choice[0], choice[1], evaluated


def event_list(words_by_body, truth, indices):
    return [(words_by_body[body][index], gap, MARKS[:3].index(a), MARKS[3:].index(b))
            for body in indices for index, gap, a, b in truth["bodies"][body]["marks"]]


def observed_attestation(events, chart, vocab):
    return sum(word[:-gap] + chart[a] + word[-gap:] + chart[3 + b] in vocab
               for word, gap, a, b in events)


def alternative(words, plan, naming, chart):
    mark_as = dict(zip(MARKS, chart))
    changes = defaultdict(list)
    for index, gap, a, b in plan["marks"]:
        size = len(words[index])
        changes[index].extend([(size-gap, a), (size, b)])
    for index, gap, tag in plan["decoys"]:
        changes[index].append((gap, tag))
    written_words = []
    reencrypted = []
    keyed_letters = []
    for index, word in enumerate(words):
        edits = dict(changes[index])
        assert len(edits) == len(changes[index])
        new_word = ""
        for position in range(len(word) + 1):
            if position in edits:
                tag = edits[position]
                if mark_as.get(tag, ""):
                    letter = mark_as[tag]
                    keyed_letters.append((letter, tag, len(reencrypted)))
                    new_word += letter
                reencrypted.append(naming[tag])
            if position < len(word):
                letter = word[position]
                new_word += letter
                reencrypted.append(naming[letter])
        written_words.append(new_word)
    return written_words, reencrypted, keyed_letters


def independent_inverse(tape, chart, naming):
    code = {}
    backmap = {}
    for symbol, label in naming.items():
        phoneme = chart[MARKS.index(symbol)] if symbol in MARKS else symbol if len(symbol) == 1 else ""
        code[label] = phoneme
        backmap[symbol] = label
    plaintext = "".join(code[token] for token in tape)
    recovered = []
    iterator = iter(plaintext)
    inverted = {number: symbol for symbol, number in naming.items()}
    for token in tape:
        symbol = inverted[token]
        rendered = code[token]
        if rendered:
            assert next(iterator) == rendered
        recovered.append(backmap[symbol])
    assert next(iterator, None) is None
    return plaintext, recovered


def main():
    start = time.monotonic()
    views = load(BULK / "exposure_tapes.json")
    truth = load(BULK / "exposure_truth.json")
    sources = {}
    words = {}
    for edition in ("EN", "FI"):
        words[edition] = words_from_public_book(edition)[0]
        all_words = words[edition]
        alphabet = tuple(sorted(set("".join(word for rune in all_words.values() for word in rune))))
        vocab = {word for rune in range(1, 17) for word in all_words[rune]}
        sources[edition] = (alphabet, vocab, vocab_index(vocab))
    rows = {}
    for ticket, (base, profile) in truth["lookup"].items():
        edition, packet, arm = truth["wide"]["lookup"][base]
        if profile != "wide" or arm != "plant":
            continue
        plan = truth["wide"]["editions"][edition][packet]
        words_by_body = [words[edition][rune][lo:lo + body["used_words"]]
                         for (rune, lo, _), body in zip(plan["roots"], plan["bodies"])]
        train = event_list(words_by_body, plan, range(6))
        heldout = event_list(words_by_body, plan, range(6, 12))
        alphabet, vocabulary, index = sources[edition]
        row = {"edition": edition, "packet": packet, "marked": len(heldout),
               "original": sum(word in vocabulary for word, *_ in heldout)}
        for mode in MODES:
            tables = []
            for events in (train, heldout):
                direct = direct_table(events, alphabet, vocabulary, mode)
                assert direct == deletion_table(events, index[mode])
                estimates = fit(direct, alphabet, mode)
                alternate = fit(direct, alphabet, mode, reverse=True)
                assert estimates[:2] == alternate[:2]
                tables.append([*estimates, alternate[2]])
            score, chosen, n, other_n = tables[0]
            optimistic, _, _, _ = tables[1]
            actual = observed_attestation(heldout, chosen, vocabulary)
            assert score == observed_attestation(train, chosen, vocabulary) and actual <= optimistic
            letters = 0
            tokens = 0
            for body, (words_body, placements, tape) in enumerate(zip(words_by_body, plan["bodies"], views[ticket])):
                voiced, emitted, keyed_letters = alternative(words_body, placements, plan["naming"], chosen)
                decoded, replayed = independent_inverse(tape, chosen, plan["naming"])
                assert "".join(voiced) == decoded and tape == emitted == replayed
                assert len(keyed_letters) == len(placements["marks"]) * (1 if mode == "B" else 2)
                letters += len(keyed_letters)
                tokens += len(tape)
            row[mode] = {"chosen_chart": chosen, "train_attested": score, "heldout_attested": actual,
                         "heldout_oracle": optimistic, "voiced_positions": letters, "tape_cells": tokens,
                         "left_elimination_evaluations": n, "right_elimination_evaluations": other_n,
                         "chart_menu": len(alphabet) ** (3 if mode == "B" else 6)}
        rows[ticket] = row
    with (RESULTS / "mute_alias.json").open("x", encoding="utf-8") as file:
        json.dump({"rows": rows}, file, separators=(",", ":"), sort_keys=True)
        file.write("\n")
    print(f"{2 * len(rows)} stable voiced charts exactly re-encoded in {time.monotonic() - start:.3f} s")


if __name__ == "__main__":
    main()
