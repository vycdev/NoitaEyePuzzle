"""W444 follow-up D: exact repeat-run bounds for any word-local cuts."""

from collections import defaultdict
from functools import lru_cache
from itertools import combinations, product
import random
from time import perf_counter

import replay
import screen


CAP = 1_000_000


def tokens_with_tags(units, previous=None):
    return tuple((unit, int(unit == prior)) for unit, prior in zip(units, (previous, *units)))


def count_geometry(terms, profiles):
    positions = defaultdict(list)
    cursor = 0
    for word in terms:
        positions[word].append(cursor)
        cursor += profiles[word]
    return cursor, positions


def corpus_profiles(terms):
    distinct = tuple(dict.fromkeys(terms))
    profiles = []
    for sizes in product(*(range(1, len(word) + 1) for word in distinct)):
        counts = dict(zip(distinct, sizes))
        span, positions = count_geometry(terms, counts)
        first, second, third = positions["THE"]
        of_a, of_b = positions["OF"]
        assert first == 0
        profiles.append((counts, span, second, third, of_a, of_b))
    assert len(profiles) == 59_400
    return profiles


def audit_tag_invariance(terms):
    checked = 0
    for idx, word in enumerate(terms):
        if word not in ("THE", "OF") or idx == 0:
            continue
        preceding = terms[idx - 1]
        for width in range(1, min(len(word), len(preceding)) + 1):
            assert preceding[-width:] != word[:width]
            checked += 1
    return checked


def literal_guard(tape, start, terms, counts):
    stop, positions = count_geometry(terms, counts)
    if start + stop > len(tape):
        return False
    for word, runs in positions.items():
        if len(runs) == 1:
            continue
        length = counts[word]
        if len({tuple(tape[start + pos:start + pos + length]) for pos in runs}) != 1:
            return False
    return True


def masks_for_tape(tape):
    @lru_cache(maxsize=None)
    def positions_at(distance):
        return sum(1 << i for i in range(len(tape) - distance) if tape[i] == tape[i + distance])

    @lru_cache(maxsize=None)
    def equal_runs(distance, width):
        positions = positions_at(distance)
        matches = positions
        for k in range(1, width):
            matches &= positions >> k
        return matches

    return equal_runs


def vector_masks(tape, profiles):
    runs = masks_for_tape(tape)
    corresponding = defaultdict(list)
    for index, (shape, span, second, third, of_a, of_b) in enumerate(profiles):
        if len(tape) < span:
            continue
        heads = runs(second, shape["THE"]) & runs(third, shape["THE"])
        if not heads:
            continue
        fit = heads & (runs(of_b - of_a, shape["OF"]) >> of_a)
        fit &= (1 << (len(tape) - span + 1)) - 1
        while fit:
            least = fit & -fit
            start = least.bit_length() - 1
            corresponding[start].append(index)
            fit ^= least
    return corresponding


@lru_cache(maxsize=None)
def cut_templates(word, n, independent):
    if independent:
        cuts = []
        for pattern in range(1 << (len(word) - 1)):
            bounds = [i for i in range(1, len(word)) if pattern & (1 << (i - 1))]
            if len(bounds) + 1 == n:
                cuts.append(tuple(bounds))
        candidates = reversed(cuts)
    else:
        candidates = combinations(range(1, len(word)), n - 1)
    return tuple(tuple(word[a:b] for a, b in zip((0, *cuts), (*cuts, len(word)))) for cuts in candidates)


def search(tape, start, terms, counts, budget, independent=False):
    """Feasibility for one registered count vector with a hard branch limit."""
    expected_span = sum(counts[word] for word in terms)
    wire = tape[start:start + expected_span]
    assert len(wire) == expected_span
    visited = 0
    capped = False

    def descend(index, prior, offset, named_cuts, prefix, chart):
        nonlocal visited, capped
        if index == len(terms):
            return dict(named_cuts)
        word = terms[index]
        n = counts[word]
        existing = named_cuts.get(word)
        candidates = (existing,) if existing is not None else cut_templates(word, n, independent)
        for units in candidates:
            if visited == budget:
                capped = True
                return None
            visited += 1
            tagged = tokens_with_tags(units, prior)
            if independent:
                next_chart = chart
                agrees = replay.conflict_at(prefix + tagged, wire[:offset + n]) is None
            else:
                next_chart, _ = screen.extend(tagged, wire[offset:offset + n], chart)
                agrees = next_chart is not None
            if not agrees:
                continue
            if not existing:
                named_cuts[word] = units
            found = descend(index + 1, units[-1], offset + n, named_cuts, prefix + tagged, next_chart)
            if not existing:
                del named_cuts[word]
            if found is not None or capped:
                return found
        return None

    witness = descend(0, None, 0, {}, (), {})
    if witness is not None:
        rebuilt = tuple(unit for word in terms for unit in witness[word])
        assert all("".join(witness[word]) == word and len(witness[word]) == counts[word] for word in set(terms))
        tagged = tokens_with_tags(rebuilt)
        assert replay.conflict_at(tagged, wire) is None
        chart = dict(zip(tagged, wire))
        assert [chart[token] for token in tagged] == wire
        return "fit", visited, witness
    return ("UNKNOWN" if capped else "impossible"), visited, None


def exercise(terms):
    assert tokens_with_tags(("T", "HE", "X", "T", "HE")) != tokens_with_tags(("TH", "E", "X", "TH", "E"))
    assert literal_guard([81, 23, 45, 81, 23], 0, ("THE", "X", "THE"), {"THE": 2, "X": 1})
    rng = random.Random(44450)
    controls = []
    distinct = tuple(dict.fromkeys(terms))
    for index in range(24):
        cuts = {}
        for word in distinct:
            bounds = [0] + [i for i in range(1, len(word)) if word != "THE" and rng.getrandbits(1)] + [len(word)]
            cuts[word] = tuple(word[a:b] for a, b in zip(bounds, bounds[1:]))
        while len(cuts["COMPOSITE"]) < 3:
            word = "COMPOSITE"
            bounds = [0] + [i for i in range(1, len(word)) if rng.getrandbits(1)] + [len(word)]
            cuts[word] = tuple(word[a:b] for a, b in zip(bounds, bounds[1:]))
        counts = {word: len(units) for word, units in cuts.items()}
        span, places = count_geometry(terms, counts)
        tagged = tokens_with_tags(tuple(unit for word in terms for unit in cuts[word]))
        assert len(tagged) == span and any(len(unit) >= 3 for unit, _ in tagged)
        types = sorted(set(tagged))
        chart = dict(zip(types, rng.sample([glyph for glyph in range(83) if glyph != 66], len(types))))
        planted = [chart[token] for token in tagged]
        start = rng.randint(1, 112 - span)
        tape = screen.make_tape(rng, planted, start)
        assert literal_guard(tape, start, terms, counts)
        first = search(tape, start, terms, counts, CAP)
        second = search(tape, start, terms, counts, CAP, independent=True)
        assert first[0] == second[0] == "fit"
        last_the = start + places["THE"][-1]
        wrong_word = tape.copy()
        wrong_word[last_the] = rng.choice([glyph for glyph in range(83) if glyph not in planted and
                                           glyph not in tape[last_the - 1:last_the + 2]])
        assert not literal_guard(wrong_word, start, terms, counts)
        wrong_chart = tape.copy()
        composite = start + places["COMPOSITE"][0]
        targets = range(composite + 1, composite + counts["COMPOSITE"] - 1)
        collision = rng.choice(targets)
        wrong_chart[collision] = tape[start]
        assert all(a != b for a, b in zip(wrong_chart, wrong_chart[1:]))
        assert literal_guard(wrong_chart, start, terms, counts)
        impossible = search(wrong_chart, start, terms, counts, CAP)
        proof = search(wrong_chart, start, terms, counts, CAP, independent=True)
        assert impossible[0] == proof[0] == "impossible"
        controls.append({"trial": index, "start": start, "counts": counts, "witness_branch_counts": [first[1], second[1]],
                         "collision_branch_counts": [impossible[1], proof[1]], "collision_position": collision - start})
    return controls


def main():
    started = perf_counter()
    terms = tuple(word.upper() for half in replay.source_terms() for word in half)
    checked = audit_tag_invariance(terms)
    profiles = corpus_profiles(terms)
    controls = exercise(terms)
    tapes, starts, _ = replay.physical()
    report = {}
    for panel, tape in tapes.items():
        masks = vector_masks(tape, profiles)
        for site, indices in masks.items():
            assert all(literal_guard(tape, site, terms, profiles[index][0]) for index in indices)
        declared = {}
        for start in starts[panel]:
            direct = [i for i, (counts, *_rest) in enumerate(profiles) if literal_guard(tape, start, terms, counts)]
            selected = masks.get(start, [])
            assert direct == selected
            primary_budget = CAP
            replay_budget = CAP
            witnesses = []
            unknown = 0
            for profile in selected:
                counts = profiles[profile][0]
                first, n, witness = search(tape, start, terms, counts, primary_budget)
                second, m, alternate = search(tape, start, terms, counts, replay_budget, independent=True)
                primary_budget -= n
                replay_budget -= m
                if "UNKNOWN" in (first, second):
                    unknown += 1
                    continue
                assert first == second
                if first == "fit":
                    witnesses.append({"profile": profile, "cuts": witness, "replayed_cuts": alternate})
            declared[start] = {"profiles": [profiles[i][0] for i in selected], "witnesses": witnesses,
                               "unknown": unknown, "branches": [CAP - primary_budget, CAP - replay_budget]}
        report[panel] = {"all_offsets": {start: len(indices) for start, indices in sorted(masks.items())},
                         "declared": declared}
    result = {"profiles_per_site": len(profiles), "tag_invariance_checks": checked, "controls": controls,
              "panels": report, "seconds": perf_counter() - started}
    screen.dump(screen.RESULTS / "word_runs.json", result)
    guard_hits = sum(len(row["profiles"]) for panel in report.values() for row in panel["declared"].values())
    exact = sum(len(row["witnesses"]) for panel in report.values() for row in panel["declared"].values())
    unknown = sum(row["unknown"] for panel in report.values() for row in panel["declared"].values())
    total = sum(sum(panel["all_offsets"].values()) for panel in report.values())
    print(f"Declared guard fits {guard_hits}, exact chart fits {exact}, unknown {unknown}; all-offset guard fits {total}")
    print(f"{len(controls)} controlled triplets; {result['seconds']:.3f}s")


if __name__ == "__main__":
    main()
