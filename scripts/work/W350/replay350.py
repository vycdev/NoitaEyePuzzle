"""Independent physical, sampling, histogram, and grading replay of W350."""

from bisect import bisect_left, bisect_right
from collections import Counter, defaultdict, deque
from functools import reduce
import hashlib
from itertools import groupby
import json
from math import fsum, log, prod
from pathlib import Path
import random
from statistics import mean, median
from time import perf_counter

ROOT = Path(__file__).resolve().parents[3]
BULK = ROOT / "generated/work_W350"
RESULTS = ROOT / "results/work/W350"
SOURCES = {
    "EN": "data/reference_texts/kalevala_english_pg5186.txt",
    "FI": "data/reference_texts/kalevala_finnish_pg7000.txt",
}
ALPHABETS = {"EN": "abcdefghijklmnopqrstuvwxyz", "FI": "abcdefghijklmnopqrstuvwxyzäö"}
LENGTHS = (98, 102, 117, 101, 136, 123, 118, 119, 113)
PERIOD, GLYPHS, HEAD = 34, 83, 24
ROMAN = ("I II III IV V VI VII VIII IX X XI XII XIII XIV XV XVI XVII XVIII XIX XX "
         "XXI XXII XXIII XXIV XXV XXVI XXVII XXVIII XXIX XXX XXXI XXXII XXXIII "
         "XXXIV XXXV XXXVI XXXVII XXXVIII XXXIX XL XLI XLII XLIII XLIV XLV XLVI "
         "XLVII XLVIII XLIX L").split()


def load(path):
    return json.loads(path.read_bytes())


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def independent_books(language):
    alphabet = ALPHABETS[language]
    sections = []
    lines = iter((ROOT / SOURCES[language]).read_text(encoding="utf-8").splitlines())
    for line in lines:
        if line.startswith("*** END OF") or (language == "EN" and line == "EPILOGUE"):
            break
        if language == "EN":
            heading = len(sections) < len(ROMAN) and line == f"RUNE {ROMAN[len(sections)]}."
        else:
            stripped = line.lstrip(" ")
            word = stripped[:-5]
            heading = (len(line) - len(stripped) in (2, 3, 4) and stripped.endswith(" runo")
                       and bool(word) and all(letter in alphabet for letter in word.lower()))
        if heading:
            sections.append([])
            if language == "EN":
                next(lines)
        elif sections:
            sections[-1].append(line.lower())
    assert len(sections) == 50
    return [tuple(alphabet.index(letter) for letter, _ in groupby(
        char for line in section for char in line if char in alphabet)) for section in sections]


def rng(namespace, *parts):
    return random.Random("|".join(map(str, (namespace, *parts))))


def phase_order(stream):
    phases = list(range(PERIOD))
    stream.shuffle(phases)
    return [[phases[index], phases[index + 1]] for index in range(0, PERIOD, 2)]


def normalized_pairs(pairs):
    return sorted([min(group), max(group)] for group in pairs)


def transition_locations(source):
    positions = defaultdict(list)
    for position in range(len(source) - 1):
        delta = (source[position + 1] - source[position]) % GLYPHS
        positions[delta].append(position)
    return positions


def legal_starts(source, locations, length, forbidden_first, shifts, used):
    lo, hi = 2 * len(source) // 3, len(source) - length + 1
    starts = {s for s in range(lo, hi) if source[s] != forbidden_first
              and all(s + length <= u or v <= s for u, v in used)}
    for offset in range(length - 1):
        phase = offset % PERIOD
        difference = (shifts[phase] - shifts[(phase + 1) % PERIOD]) % GLYPHS
        hits = locations[difference]
        low = bisect_left(hits, lo + offset)
        high = bisect_left(hits, hi + offset)
        starts.difference_update(hit - offset for hit in hits[low:high])
        if not starts:
            break
    return sorted(starts)


def physical_panels(books, windows, shifts, glyphs):
    deck = deque(glyphs)
    phase_rows = []
    previous = 0
    for shift in shifts:
        for _ in range((shift - previous) % GLYPHS):
            deck.append(deck.popleft())
        phase_rows.append(tuple(deck))
        previous = shift
    panels = []
    for number, start, end, *_ in windows:
        phases = iter(phase_rows * 5)
        source = books[number - 1][start:end]
        panel = [66]
        for rank in source:
            row = next(phases)
            label = row[rank]
            assert row.index(label) == rank
            panel.append(label)
        panels.append(panel)
    return panels


def replay_proposals(namespace, case, books, locations, occupied):
    language, index = case["language"], case["index"]
    for attempt, expected in enumerate(case["attempts"], 1):
        def stream(*parts):
            return rng(namespace, language, index, attempt, *parts)

        order = phase_order(stream("phase-pairs"))
        draws = stream("shifts").sample(range(GLYPHS), PERIOD // 2)
        shifts = [next(value for pair, value in zip(order, draws) if phase in pair)
                  for phase in range(PERIOD)]
        assert len(set(shifts)) == 17 and set(Counter(shifts).values()) == {2}
        glyphs = list(range(GLYPHS))
        stream("glyph-order").shuffle(glyphs)
        assert sorted(glyphs) == list(range(GLYPHS))
        forbidden_first = (glyphs[shifts[0]:] + glyphs[:shifts[0]]).index(66)
        rune_ids = stream("runes").sample(range(1, 51), len(LENGTHS))
        windows = []
        for body, (number, full_length) in enumerate(zip(rune_ids, LENGTHS)):
            starts = legal_starts(books[number - 1], locations[number - 1], full_length - 1,
                                  forbidden_first, shifts, occupied[number])
            if not starts:
                assert expected == f"empty_body_{body}"
                break
            rank = stream("start", body).randrange(len(starts))
            start = starts[rank]
            windows.append([number, start, start + full_length - 1, len(starts), rank])
        if len(windows) != len(LENGTHS):
            continue

        panels = physical_panels(books, windows, shifts, glyphs)
        assert tuple(map(len, panels)) == LENGTHS
        assert all(panel[0] == 66 and all(a != b for a, b in zip(panel, panel[1:]))
                   for panel in panels)
        coverage = len({c for panel in panels for c in panel[1:]})
        if coverage != GLYPHS:
            assert expected == f"palette_{coverage}"
            continue

        assert expected == "accepted" and attempt == len(case["attempts"])
        assert (order, shifts, glyphs, windows) == (case["phase_pairs_in_draw_order"],
                                                 case["shifts"], case["glyph_order"], case["windows"])
        assert normalized_pairs(order) == case["pairing"]
        for number, start, end, *_ in windows:
            assert all(end <= u or v <= start for u, v in occupied[number])
            occupied[number].append((start, end))
        return panels
    assert case["status"] == "proposal_cap" and len(case["attempts"]) == 256
    return None


def histogram(panels, body_indices):
    by_phase = []
    for phase in range(PERIOD):
        indices = range(phase + 1, max(LENGTHS), PERIOD)
        by_phase.append(Counter(panels[body][index] for body in body_indices
                               for index in indices if HEAD <= index < len(panels[body])))
    return by_phase


def symbolic_score(train, test, groups):
    exponents = Counter()
    for group in groups:
        combined_train = reduce(Counter.__add__, (train[phase] for phase in group))
        combined_test = reduce(Counter.__add__, (test[phase] for phase in group))
        for glyph, uses in combined_test.items():
            exponents[1 + combined_train[glyph]] += uses
        exponents[GLYPHS + sum(combined_train.values())] -= sum(combined_test.values())
    return exponents


def log_score(exponents):
    return fsum(power * log(base) for base, power in exponents.items())


def difference(left, right):
    delta = left.copy()
    delta.subtract(right)
    return delta


def subset_states(values):
    states = [(0.0, 0)]
    for index, value in enumerate(values):
        states += [(subtotal + value, mask | (1 << index)) for subtotal, mask in states]
    return states


def exact_nonpositive(exponents):
    numerator = prod(base ** n for base, n in exponents.items() if n > 0)
    denominator = prod(base ** -n for base, n in exponents.items() if n < 0)
    return numerator <= denominator


def sign_tail(symbols):
    values = [log_score(symbol) for symbol in symbols]
    mid = len(values) // 2
    left = subset_states(values[:mid])
    right = sorted(subset_states(values[mid:]))
    sums = [value for value, _ in right]
    tolerance = 1e-9
    count = rechecked = 0
    for small, left_mask in left:
        below = bisect_left(sums, -small - tolerance)
        above = bisect_right(sums, -small + tolerance)
        count += below
        for _, right_mask in right[below:above]:
            mask = left_mask | (right_mask << mid)
            combined = Counter()
            for index, symbol in enumerate(symbols):
                if mask & (1 << index):
                    combined.update(symbol)
            count += exact_nonpositive(combined)
            rechecked += 1
    brute = 0
    for mask in range(1 << len(values)):
        flipped = [index for index in range(len(values)) if mask & (1 << index)]
        subtotal = fsum(values[index] for index in flipped)
        if abs(subtotal) > tolerance:
            brute += subtotal < 0
        else:
            combined = Counter()
            for index in flipped:
                combined.update(symbols[index])
            brute += exact_nonpositive(combined)
    assert brute == count
    return {"exceed_or_tie": count, "signs": 1 << len(values),
            "p": count / (1 << len(values)), "exact_boundary_checks": rechecked}


def audit_twin(plant, twin):
    changed = 0
    for original, shuffled in zip(plant, twin):
        assert len(original) == len(shuffled)
        assert original[:HEAD] == shuffled[:HEAD] and original[-1] == shuffled[-1]
        assert Counter(original) == Counter(shuffled)
        assert Counter(zip(original, original[1:])) == Counter(zip(shuffled, shuffled[1:]))
        assert all(a != b for a, b in zip(shuffled, shuffled[1:]))
        changed += sum(a != b for a, b in zip(original, shuffled))
    assert changed > 0
    return changed


def compare_ticket(packet, row):
    train = histogram(packet["panels"], range(6))
    test = histogram(packet["panels"], range(6, 9))
    raw_counts = bytes(column[glyph] for bank in (train, test) for column in bank
                       for glyph in range(GLYPHS))
    assert hashlib.sha256(raw_counts).hexdigest() == row["histograms_sha256"]
    heldout = sum(sum(column.values()) for column in test)
    assert heldout == row["heldout"] == 278
    groupings = [[[phase] for phase in range(PERIOD)], *packet["matchings"]]
    symbols = [symbolic_score(train, test, groups) for groups in groupings]
    scores = [log_score(symbol) for symbol in symbols]
    discrepancies = [abs(a - b) for a, b in zip(scores, row["log_probabilities"])]
    assert len(discrepancies) == 41 and max(discrepancies) < 1e-10
    return symbols, max(discrepancies)


def grade(cases):
    result = {}
    for language in SOURCES:
        cohort = [case for case in cases if case["language"] == language]
        complete = [case for case in cohort if case["status"] == "complete"]
        assert len(cohort) == 16
        summary = {"complete": len(complete), "enrolled": len(cohort), "arms": {}}
        for arm in ("plant", "euler"):
            if not complete:
                continue
            gains = [case[arm]["pooled_gains"] for case in complete]
            means = [mean(values) for values in zip(*gains)]
            wrong = means[1:]
            data = {
                "gain": means[0], "random_mean": mean(wrong), "random_range": [min(wrong), max(wrong)],
                "random_p": (1 + sum(value >= means[0] - 1e-12 for value in wrong)) / 40,
                "packet_gain_range": [min(gain[0] for gain in gains), max(gain[0] for gain in gains)],
                "packet_gain_median": median(gain[0] for gain in gains),
                "packets_positive": sum(gain[0] > 0 for gain in gains),
            }
            for metric in ("separate", "random"):
                symbols = [case[arm][f"contrast_{metric}"] for case in complete]
                data[f"sign_tail_vs_{metric}"] = sign_tail(symbols)
            summary["arms"][arm] = data
        summary["qualified"] = (len(complete) == 16 and summary["arms"]["plant"]["gain"] >= .02
                                and summary["arms"]["plant"]["sign_tail_vs_separate"]["p"] <= .05
                                and summary["arms"]["euler"]["gain"] < .02)
        result[language] = summary
    return result


def run():
    begin = perf_counter()
    public = BULK / "primary_packets.json"
    scores = RESULTS / "primary_scores.json"
    seal = load(RESULTS / "primary_seal.json")
    assert seal["packets_sha256"] == digest(public)
    assert seal["scores_sha256"] == digest(scores)
    assert seal["scorer_sha256"] == digest(ROOT / "scripts/work/W350/score350.py")
    for filename, pin in load(RESULTS / "primary_freeze.json")["sha256"].items():
        assert digest(ROOT / filename) == pin, filename
    public_by_id = {packet["id"]: packet for packet in load(public)}
    score_by_id = {row["id"]: row for row in load(scores)}
    assert public_by_id.keys() == score_by_id.keys() and len(public_by_id) == seal["tickets"]

    generation = load(BULK / "primary_generation.json")
    answers_path = BULK / "primary_answers.json"
    assert digest(answers_path) == generation["answer_sha256"]
    assert digest(public) == generation["public_sha256"]
    answers = load(answers_path)
    namespace = answers["namespace"]
    books = {language: independent_books(language) for language in SOURCES}
    locations = {language: [transition_locations(source) for source in runes]
                 for language, runes in books.items()}
    occupied = {language: defaultdict(list) for language in SOURCES}
    cases, max_error = [], 0.0
    used_tickets = set()
    for answer in answers["cases"]:
        language, index = answer["language"], answer["index"]
        primary = replay_proposals(namespace, answer, books[language], locations[language], occupied[language])
        case = {field: answer[field] for field in ("language", "index", "status")}
        case["proposals"] = len(answer["attempts"])
        case["outcomes"] = Counter(answer["attempts"])
        cases.append(case)
        if answer["status"] != "complete":
            continue

        matchings = [answer["pairing"], *(normalized_pairs(phase_order(
            rng(namespace, language, index, "random-pair", n))) for n in range(39))]
        ids = answer["tickets"]
        for arm, ticket in ids.items():
            assert hashlib.sha256(f"{namespace}|{language}|{index}|{arm}|ticket".encode()).hexdigest()[:24] == ticket
            used_tickets.add(ticket)
        assert public_by_id[ids["plant"]]["panels"] == primary
        twin = public_by_id[ids["euler"]]["panels"]
        case["euler_changed"] = audit_twin(primary, twin)
        case["tickets"] = ids
        case["random_shared_pair_counts"] = [len(set(map(tuple, matchings[0])) & set(map(tuple, groups)))
                                            for groups in matchings[1:]]
        for arm, ticket in ids.items():
            packet = public_by_id[ticket]
            assert packet["matchings"] == matchings
            symbols, error = compare_ticket(packet, score_by_id[ticket])
            max_error = max(max_error, error)
            gain_symbols = [difference(symbol, symbols[0]) for symbol in symbols[1:]]
            contrast = Counter({base: 39 * power for base, power in symbols[1].items()})
            for symbol in symbols[2:]:
                contrast.subtract(symbol)
            case[arm] = {"pooled_gains": [log_score(symbol) / 278 for symbol in gain_symbols],
                         "contrast_separate": gain_symbols[0], "contrast_random": contrast,
                         "absolute_separate": log_score(symbols[0]) / 278}

    assert used_tickets == public_by_id.keys()
    grades = grade(cases)
    for case in cases:
        for arm in ("plant", "euler"):
            if arm in case:
                del case[arm]["contrast_separate"], case[arm]["contrast_random"]
    report = {"grades": grades, "cases": cases, "generation": generation,
              "replay_seconds": perf_counter() - begin, "max_log_score_error": max_error,
              "replayed_proposals": sum(case["proposals"] for case in cases),
              "verified_histogram_cells": len(score_by_id) * 2 * PERIOD * GLYPHS,
              "verified_scores": len(score_by_id) * 41,
              "encrypted_cells_per_plant": sum(LENGTHS) - len(LENGTHS)}
    with (RESULTS / "primary_audit.json").open("x", encoding="utf-8") as handle:
        json.dump(report, handle, separators=(",", ":"), allow_nan=False)
        handle.write("\n")
    print(json.dumps({key: value for key, value in report.items() if key != "cases"}, indent=2))


if __name__ == "__main__":
    run()
