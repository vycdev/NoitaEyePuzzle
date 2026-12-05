"""Independent allocation, finite-path, and held-out audit of source flattening."""

from collections import Counter, defaultdict, deque
from fractions import Fraction
from functools import lru_cache
from hashlib import sha256
from itertools import product
import json
from statistics import mean
from time import perf_counter

from replay350 import BULK, RESULTS, ROOT, GLYPHS, LENGTHS, PERIOD, SOURCES, ALPHABETS
from replay350 import audit_twin, compare_ticket, digest, difference, independent_books
from replay350 import legal_starts, load, log_score, normalized_pairs, phase_order, physical_panels
from replay350 import rng, sign_tail, transition_locations

NAMESPACE = "W350|homophones"
KINDS = ("literal", "equal", "frequency")


def objective(counts, slots):
    return sum(Fraction(count * count, n) for count, n in zip(counts, slots))


def independent_allocation(counts, width):
    # Each letter has a descending list of improvements for giving it another slot.
    candidates = [(Fraction(count * count, before * (before + 1)), letter, before)
                  for letter, count in enumerate(counts) for before in range(1, width - len(counts) + 1)]
    best = sorted(candidates, key=lambda row: (-row[0], row[1], row[2]))[:width - len(counts)]
    added = Counter(letter for _, letter, _ in best)
    return [1 + added[i] for i in range(len(counts))]


def path_recursion(options):
    @lru_cache(maxsize=None)
    def suffix(position, previous):
        if position == len(options):
            return 1
        return sum(suffix(position + 1, glyph) for glyph in options[position] if glyph != previous)

    return suffix


def sample_literal_options(options, previous, rank, suffix):
    answer = []
    for position, branches in enumerate(options):
        cumulative = 0
        for glyph in branches:
            if glyph != previous:
                paths = suffix(position + 1, glyph)
                if cumulative + paths > rank:
                    answer.append(glyph)
                    previous = glyph
                    rank -= cumulative
                    break
                cumulative += paths
        else:
            raise AssertionError("Sample rank is out of the replayed path range")
    assert rank == 0
    return answer


def literal_rank(sequence, options, start, suffix):
    previous, rank = start, 0
    for position, glyph in enumerate(sequence):
        assert glyph in options[position] and glyph != previous
        for earlier in options[position]:
            if earlier == glyph:
                break
            if earlier != previous:
                rank += suffix(position + 1, earlier)
        previous = glyph
    return rank


def redo_chart(shifts, glyph_order):
    deck = deque(glyph_order)
    rank_to_glyph = []
    previous = 0
    for shift in shifts:
        deck.rotate(previous - shift)
        rank_to_glyph.append(tuple(deck))
        previous = shift
    return rank_to_glyph


def reconstruct_homophones(language, index, attempt, literal, clips, source, chart, sizes):
    order = list(range(GLYPHS))
    rng(NAMESPACE, language, index, attempt, "homophone-ranks").shuffle(order)
    panels = {"literal": literal}
    proofs = {}
    for kind in ("equal", "frequency"):
        ordered = iter(order)
        groups = [tuple(next(ordered) for _ in range(count)) for count in sizes[kind]]
        assert len({rank for ranks in groups for rank in ranks}) == GLYPHS
        current, margins = [], []
        for body, (number, lo, hi, *_) in enumerate(clips):
            ranks = source[number - 1][lo:hi]
            options = [tuple(chart[position % PERIOD][rank] for rank in groups[letter])
                       for position, letter in enumerate(ranks)]
            suffix = path_recursion(options)
            count = suffix(0, 66)
            if count == 0:
                return {"empty": [kind, body]}, None, None, None
            rank = rng(NAMESPACE, language, index, attempt, kind, "path", body).randrange(count)
            sequence = sample_literal_options(options, 66, rank, suffix)
            assert literal_rank(sequence, options, 66, suffix) == rank
            assert all(chart[position % PERIOD].index(glyph) in groups[ranks[position]]
                       for position, glyph in enumerate(sequence))
            current.append([66, *sequence])
            margins.append([count, rank])
        panels[kind] = current
        proofs[kind] = margins
    coverage = {kind: len({c for panel in payload for c in panel[1:]}) for kind, payload in panels.items()}
    if min(coverage.values()) < GLYPHS:
        return {"palette": coverage}, None, None, None
    return "accepted", panels, order, proofs


def rebuild(case, source, locations, occupied, sizes):
    language, index = case["language"], case["index"]
    replayed_paths = 0
    for attempt, expected in enumerate(case["attempts"], 1):
        def stream(*parts):
            return rng(NAMESPACE, language, index, attempt, *parts)

        order = phase_order(stream("phase-pairs"))
        values = stream("shifts").sample(list(range(GLYPHS)), PERIOD // 2)
        shifts = [next(value for pair, value in zip(order, values) if pos in pair) for pos in range(PERIOD)]
        perm = list(range(GLYPHS))
        stream("glyph-order").shuffle(perm)
        chart = redo_chart(shifts, perm)
        clips = []
        for body, (number, framed_length) in enumerate(zip(stream("runes").sample(list(range(1, 51)), 9), LENGTHS)):
            length = framed_length - 1
            positions = legal_starts(source[number - 1], locations[number - 1], length,
                                     chart[0].index(66), shifts, occupied[number])
            if not positions:
                assert expected == f"empty_body_{body}"
                break
            rank = stream("start", body).randrange(len(positions))
            lo = positions[rank]
            clips.append([number, lo, lo + length, len(positions), rank])
        if len(clips) != 9:
            continue
        literal = physical_panels(source, clips, shifts, perm)
        assert tuple(map(len, literal)) == LENGTHS
        assert all(panel[0] == 66 and all(a != b for a, b in zip(panel, panel[1:])) for panel in literal)
        coverage = len({c for panel in literal for c in panel[1:]})
        if coverage < GLYPHS:
            assert expected == f"palette_{coverage}"
            continue

        outcome, panels, rank_order, proofs = reconstruct_homophones(language, index, attempt, literal,
                                                                     clips, source, chart, sizes)
        assert outcome == expected
        if panels is None:
            continue
        assert expected == "accepted" and attempt == len(case["attempts"])
        assert (order, shifts, perm, clips) == (case["phase_pairs_in_draw_order"], case["shifts"],
                                               case["glyph_order"], case["windows"])
        assert rank_order == case["homophone_rank_order"] and proofs == case["paths"]
        assert normalized_pairs(order) == case["pairing"]
        assert set(Counter(shifts).values()) == {2}
        for number, lo, hi, *_ in clips:
            assert all(hi <= a or b <= lo for a, b in occupied[number])
            occupied[number].append((lo, hi))
        replayed_paths += sum(len(receipts) for receipts in proofs.values())
        return panels, replayed_paths
    assert case["status"] == "proposal_cap" and len(case["attempts"]) == 256
    return None, replayed_paths


def tiny_audit():
    from homophones350 import path_count, slot_counts, unrank

    allocations = ranked = 0
    for counts in product(range(1, 4), repeat=3):
        for width in range(3, 9):
            slots = slot_counts(counts, width)["frequency"]
            optimum = min(objective(counts, trial) for trial in product(range(1, width), repeat=len(counts))
                          if sum(trial) == width)
            assert objective(counts, slots) == optimum
            assert slots == independent_allocation(counts, width)
            allocations += 1
    stream = rng(NAMESPACE, "tiny-paths")
    for case in range(192):
        options = [stream.sample(range(3), stream.randrange(1, 4)) for _ in range(1 + case % 6)]
        anchor = stream.randrange(3)
        brute = [list(path) for path in product(*options)
                 if path[0] != anchor and all(a != b for a, b in zip(path, path[1:]))]
        dp, count = path_count(options, anchor)
        suffix = path_recursion(options)
        assert count == suffix(0, anchor) == len(brute)
        for rank, actual in enumerate(brute):
            assert (unrank(dp, anchor, rank) == sample_literal_options(options, anchor, rank, suffix) == actual)
            assert literal_rank(actual, options, anchor, suffix) == rank
            ranked += 1
    return {"allocation_optima": allocations, "path_menus": 192, "legal_path_ranks": ranked}


def summarize(results, allocations):
    grades = {}
    for language in SOURCES:
        rows = [case for case in results if case["language"] == language and case["status"] == "complete"]
        counts = allocations[language]["letter_counts"]
        frequency = {"literal": [1] * len(counts), **allocations[language]["slots"]}
        statistics = {"complete": len(rows), "arms": {},
                      "rank_collision": {kind: float(objective(counts, slots) / sum(counts) ** 2)
                                         for kind, slots in frequency.items()}}
        grades[language] = statistics
        for kind in KINDS:
            for arm in ("plant", "euler"):
                label = f"{kind}_{arm}"
                arms = [case["arms"][label] for case in rows]
                if not arms:
                    continue
                means = [mean(values) for values in zip(*(row["gains"] for row in arms))]
                statistics["arms"][label] = {"gain": means[0], "random_mean": mean(means[1:]),
                                             "absolute_pooled": mean(row["absolute_pooled"] for row in arms),
                                             "sign_tail": sign_tail([row["contrast"] for row in arms])}
        statistics["weakening_pass"] = False
        if rows:
            paired = [difference(case["arms"]["equal_plant"]["contrast"], case["arms"]["frequency_plant"]["contrast"])
                      for case in rows]
            drop = mean(log_score(contrast) / 278 for contrast in paired)
            tail = sign_tail(paired)
            statistics["paired_drop"] = {"mean": drop, "sign_tail": tail}
            arms = statistics["arms"]
            for kind in KINDS:
                plant, euler = arms[f"{kind}_plant"], arms[f"{kind}_euler"]
                plant["primary_thresholds"] = (len(rows) == 16 and plant["gain"] >= .02
                                               and plant["sign_tail"]["p"] <= .05 and euler["gain"] < .02)
            statistics["weakening_pass"] = (arms["literal_plant"]["primary_thresholds"]
                                           and arms["frequency_plant"]["gain"] < .02
                                           and drop >= .02 and tail["p"] <= .05)
    return grades


def main():
    start = perf_counter()
    for path, pin in load(RESULTS / "homophone_freeze.json")["sha256"].items():
        assert digest(ROOT / path) == pin, path
    scores_path = RESULTS / "homophone_scores.json"
    packets_path, answers_path = BULK / "homophone_packets.json", BULK / "homophone_answers.json"
    seal = load(RESULTS / "homophone_seal.json")
    generation = load(BULK / "homophone_generation.json")
    assert digest(ROOT / "scripts/work/W350/score350.py") == seal["scorer_sha256"]
    assert digest(packets_path) == seal["packets_sha256"] == generation["public_sha256"]
    assert digest(scores_path) == seal["scores_sha256"]
    assert digest(answers_path) == generation["answer_sha256"]
    packets = {row["id"]: row for row in load(packets_path)}
    scores = {row["id"]: row for row in load(scores_path)}
    assert packets.keys() == scores.keys() and len(packets) == seal["tickets"]

    answers = load(answers_path)
    books = {language: independent_books(language) for language in SOURCES}
    locations = {language: [transition_locations(source) for source in book] for language, book in books.items()}
    used = {language: defaultdict(list) for language in SOURCES}
    for old in load(BULK / "primary_answers.json")["cases"]:
        for number, lo, hi, *_ in old.get("windows", []):
            used[old["language"]][number].append((lo, hi))
    for old in load(BULK / "cross_answers.json"):
        for language, windows in old.get("windows", {}).items():
            for number, lo, hi, *_ in windows:
                used[language][number].append((lo, hi))
    for language, book in books.items():
        prior = Counter(rank for body in book for rank in body[len(body) // 3:2 * len(body) // 3])
        counts = [prior[i] for i in range(len(ALPHABETS[language]))]
        allocation = answers["allocations"][language]
        assert allocation["letter_counts"] == counts
        assert allocation["slots"]["frequency"] == independent_allocation(counts, GLYPHS)
        low, remaining = divmod(GLYPHS, len(counts))
        assert allocation["slots"]["equal"] == [low + 1] * remaining + [low] * (len(counts) - remaining)

    results, used_ids = [], set()
    max_error = 0.0
    audited_paths = 0
    for case in answers["cases"]:
        language, index = case["language"], case["index"]
        panels, paths = rebuild(case, books[language], locations[language], used[language],
                                answers["allocations"][language]["slots"])
        audited_paths += paths
        result = {field: case[field] for field in ("language", "index", "status")}
        result["proposals"] = len(case["attempts"])
        results.append(result)
        if case["status"] != "complete":
            continue
        ids = case["tickets"]
        result["arms"] = {}
        result["tickets"] = ids
        result["euler_moved"] = {}
        matchings = [case["pairing"], *(normalized_pairs(phase_order(rng(NAMESPACE, language, index, "random-pair", n)))
                                      for n in range(39))]
        for kind in KINDS:
            assert packets[ids[f"{kind}_plant"]]["panels"] == panels[kind]
            result["euler_moved"][kind] = audit_twin(panels[kind], packets[ids[f"{kind}_euler"]]["panels"])
        for arm, token in ids.items():
            assert sha256(f"{NAMESPACE}|{language}|{index}|{arm}|ticket".encode()).hexdigest()[:24] == token
            used_ids.add(token)
            assert packets[token]["matchings"] == matchings
            symbols, err = compare_ticket(packets[token], scores[token])
            max_error = max(max_error, err)
            gains = [difference(symbol, symbols[0]) for symbol in symbols[1:]]
            result["arms"][arm] = {"gains": [log_score(delta) / 278 for delta in gains], "contrast": gains[0],
                                   "absolute_pooled": log_score(symbols[1]) / 278}
    assert used_ids == packets.keys() and len(results) == 32
    grades = summarize(results, answers["allocations"])
    for case in results:
        for values in case.get("arms", {}).values():
            del values["contrast"]
    audit = {"grades": grades, "cases": results, "generation": generation, "allocations": answers["allocations"],
             "max_log_score_error": max_error, "verified_scores": len(scores) * 41,
             "verified_homophone_paths": audited_paths, "tiny": tiny_audit(), "audit_seconds": perf_counter() - start}
    with (RESULTS / "homophone_audit.json").open("x", encoding="utf-8") as handle:
        json.dump(audit, handle, separators=(",", ":"), allow_nan=False)
        handle.write("\n")
    print(json.dumps({key: value for key, value in audit.items() if key != "cases"}, indent=2))


if __name__ == "__main__":
    main()
