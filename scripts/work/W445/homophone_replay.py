"""Audit 83-label re-encoding and independently certify the optimum balanced roles."""

from collections import Counter, defaultdict, deque
from fractions import Fraction
from itertools import combinations
import json
from math import comb
import random
import time

from exposure_replay import verify_balanced
from replay import BULK, MARKS, RESULTS, SPECIAL, directed_counts, load, sha, words_from_public_book


SEED = "20261209:W445:homophone"


def independently_allocate_book(edition):
    runos = words_from_public_book(edition)[0]
    alphabet = sorted({letter for words in runos.values() for word in words for letter in word})
    reserved = set()
    for words in runos.values():
        previous = None
        for word in words:
            for letter in word:
                if letter == previous:
                    reserved.add(letter)
                previous = letter
    slots = dict.fromkeys(alphabet, 1)
    for letter in reserved:
        slots[letter] = 2
    letter_count = Counter(letter for runo in range(1, 17) for word in runos[runo] for letter in word)
    while sum(slots.values()) < 71:
        chosen = min(alphabet, key=lambda a: (-Fraction(letter_count[a], slots[a] + 1), a))
        slots[chosen] += 1
    return slots


def independent_emit(tape, naming, chart, phase):
    old_names = {number: symbol for symbol, number in naming.items()}
    new_names = {number: symbol for symbol, bank in chart.items() for number in bank}
    new_names.update({naming[tag]: tag for tag in SPECIAL})
    assert set(new_names) == set(range(83))
    read = {}
    for symbol in sorted(chart):
        cycle = deque(chart[symbol])
        if phase is not None:
            cycle.rotate(-phase.randrange(len(cycle)))
        read[symbol] = cycle
    emitted = []
    for token in tape:
        symbol = old_names[token]
        if symbol in read:
            queue = read[symbol]
            emitted.append(queue[0])
            queue.rotate(-1)
        else:
            assert symbol in SPECIAL
            emitted.append(token)
    assert [new_names[token] for token in emitted] == [old_names[token] for token in tape]
    return emitted


def prove_fit(training):
    order = list(dict.fromkeys(label for tape in training for label in tape))
    rank = {label: index for index, label in enumerate(order)}
    by_label = dict.fromkeys(order, 0)
    place = 1
    directions = Counter()
    for tape in training:
        for label in tape:
            by_label[label] += place
        place *= 1 + max(map(len, training))
        directions.update(directed_counts(tape, 0))
    groups = defaultdict(list)
    for a, b, c in combinations(order, 3):
        value = by_label[a] + by_label[b] + by_label[c]
        groups[value].append((a, b, c))
    comparisons = sum(comb(len(group), 2) for group in groups.values())
    if comparisons > 100_000_000:
        return None, comparisons

    matrix = [[directions[a, b] - directions[b, a] for b in range(83)] for a in range(83)]
    count = 0
    best = None
    outcome = ((), ())
    for group in sorted(groups.values(), key=len, reverse=True):
        if len(group) < 2:
            break
        marginal = Counter(label for role in group for label in role)
        joint = Counter(edge for role in group for edge in combinations(role, 2))
        for a in group:
            intersection = sum(marginal[label] for label in a) - sum(joint[edge] for edge in combinations(a, 2)) + 1
            disjoint_count = len(group) - intersection
            assert disjoint_count >= 0
            count += disjoint_count
            if not disjoint_count:
                continue
            a_set = set(a)
            x, y, z = (matrix[label] for label in a)
            weights = {label: x[label] + y[label] + z[label] for label in marginal if label not in a_set}
            upper = sum(sorted(weights.values(), reverse=True)[:3])
            if best is not None and upper < -best[0]:
                continue
            rank_a = tuple(rank[label] for label in a)
            for b in group:
                if not a_set.isdisjoint(b):
                    continue
                score = sum(weights[label] for label in b)
                criterion = -score, rank_a, tuple(rank[label] for label in b)
                if best is None or criterion < best:
                    best, outcome = criterion, (a, b)
    return (outcome, -best[0] if best is not None else 0, count), comparisons


def histogram_statistics(tapes):
    flat = Counter(label for tape in tapes for label in tape)
    tokens = sum(flat.values())
    repeats = sum(a == b for tape in tapes for a, b in zip(tape, tape[1:]))
    return {"symbols": len(flat), "repeats": repeats, "tokens": tokens,
            "squared_counts": sum(count * count for count in flat.values())}


def main():
    start = time.monotonic()
    tpath = BULK / "homophone_tapes.json"
    score_path = BULK / "homophone_balanced.json"
    seal = (BULK / "homophone_balanced.sha256").read_text().strip()
    assert seal == sha(score_path)
    scored = load(score_path)
    assert sha(tpath) == scored["input_sha256"]
    tapes = load(tpath)
    truth = load(BULK / "homophone_truth.json")
    source_views = load(BULK / "exposure_tapes.json")
    exposure = load(BULK / "exposure_truth.json")
    widths = {edition: independently_allocate_book(edition) for edition in ("EN", "FI")}
    assert widths == truth["widths"]
    summaries = {}
    for ticket, (prior, mode) in truth["lookup"].items():
        base, profile = exposure["lookup"][prior]
        assert profile == "wide"
        edition, packet, arm = exposure["wide"]["lookup"][base]
        letter_chart = exposure["wide"]["editions"][edition][packet]["naming"]
        markers = {letter_chart[tag] for tag in SPECIAL}
        free = sorted(set(range(83)) - markers)
        random.Random(f"{SEED}:naming:{edition}:{packet}").shuffle(free)
        finish = 0
        chart = {}
        for letter in sorted(widths[edition]):
            start_bank = finish
            finish += widths[edition][letter]
            chart[letter] = free[start_bank:finish]
        assert chart == truth["charts"][f"{edition}:{packet}"]
        original = source_views[prior]
        for body, (altered, initial) in enumerate(zip(tapes[ticket], original)):
            draw = random.Random(f"{SEED}:phase:{edition}:{packet}:{body}") if mode == "stagger" else None
            assert altered == independent_emit(initial, letter_chart, chart, draw)
        statistics = histogram_statistics(tapes[ticket])
        assert statistics["repeats"] == 0
        exact, comparisons = prove_fit([tape[24:] for tape in tapes[ticket][:6]])
        native = scored["records"][ticket]
        assert comparisons == native["comparisons"] and (exact is None) == native["capped"]
        if exact is None:
            result = {"capped": True, "comparisons": comparisons}
        else:
            truth_roles = ([letter_chart[tag] for tag in MARKS[:3]], [letter_chart[tag] for tag in MARKS[3:]])
            result = verify_balanced(tapes[ticket], native, truth_roles, mode, choose=lambda _: exact)
        result.update(edition=edition, packet=packet, arm=arm, profile=mode, statistics=statistics,
                      comparisons=comparisons, input_statistics=histogram_statistics(original))
        summaries[ticket] = result
    with (RESULTS / "homophone_replay.json").open("x", encoding="utf-8") as file:
        json.dump({"seal": seal, "widths": widths, "rows": summaries}, file,
                  separators=(",", ":"), sort_keys=True)
        file.write("\n")
    print(f"{len(summaries)} exact homophone audits in {time.monotonic() - start:.3f} s")


if __name__ == "__main__":
    main()
