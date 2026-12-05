"""Matched equal-shift plants with two homophonic source allocations."""

from collections import Counter, defaultdict
from fractions import Fraction
from itertools import accumulate
from time import perf_counter

from design350 import ANCHOR, BULK, LABELS, PACKETS, PHASES, PROPOSALS, RANDOM_PAIRS
from design350 import Rune, canonical, english_runes, euler_twin, finnish_runes, pairing, proposal
from design350 import read, seeded, sha, store, ticket

NAMESPACE = "W350|homophones"
PALETTES = {"EN": 26, "FI": 28}
KINDS = ("literal", "equal", "frequency")


def slot_counts(letters, width):
    equal = [width // len(letters) + int(rank < width % len(letters)) for rank in range(len(letters))]
    fitted = [1] * len(letters)
    for _ in range(width - len(letters)):
        letter = max(range(len(letters)), key=lambda rank: Fraction(letters[rank] ** 2,
                                                                      fitted[rank] * (fitted[rank] + 1)))
        fitted[letter] += 1
    return {"equal": equal, "frequency": fitted}


def codebook(order, counts):
    bounds = [0, *accumulate(counts)]
    assert bounds[-1] == len(order)
    return [order[a:b] for a, b in zip(bounds, bounds[1:])]


def path_count(options, anchor):
    ways = [{} for _ in options]
    ways[-1] = dict.fromkeys(options[-1], 1)
    for offset in range(len(options) - 2, -1, -1):
        suffix = ways[offset + 1]
        total = sum(suffix.values())
        ways[offset] = {glyph: total - suffix.get(glyph, 0) for glyph in options[offset]}
    count = sum(value for glyph, value in ways[0].items() if glyph != anchor)
    return ways, count


def unrank(ways, previous, rank):
    path = []
    for branches in ways:
        for glyph, count in branches.items():
            if glyph == previous:
                continue
            if rank < count:
                path.append(glyph)
                previous = glyph
                break
            rank -= count
        else:
            raise ValueError("Rank outside the finite no-double path menu")
    assert rank == 0
    return path


def matched_panels(plant, runes, books, language, index, attempt):
    shifts, glyphs = plant["shifts"], plant["glyph_order"]
    visit = list(range(LABELS))
    seeded(NAMESPACE, language, index, attempt, "homophone-ranks").shuffle(visit)
    panels = {"literal": plant["panels"]}
    paths = {}
    for kind, sizes in books.items():
        bank = codebook(visit, sizes)
        current, receipts = [], []
        for body, (number, start, end, _, _) in enumerate(plant["windows"]):
            source = runes[number - 1].source[start:end]
            options = [[glyphs[(rank + shifts[position % PHASES]) % LABELS] for rank in bank[letter]]
                       for position, letter in enumerate(source)]
            ways, count = path_count(options, ANCHOR)
            if not count:
                return {"empty": [kind, body]}, None, None
            rank = seeded(NAMESPACE, language, index, attempt, kind, "path", body).randrange(count)
            path = unrank(ways, ANCHOR, rank)
            current.append([ANCHOR, *path])
            receipts.append([count, rank])
        panels[kind], paths[kind] = current, receipts
    cover = {kind: len({c for panel in payload for c in panel[1:]}) for kind, payload in panels.items()}
    if min(cover.values()) < LABELS:
        return {"palette": cover}, None, None
    return "accepted", panels, {"homophone_rank_order": visit, "paths": paths}


def earlier_intervals():
    used = {language: defaultdict(list) for language in PALETTES}
    for case in read(BULK / "primary_answers.json")["cases"]:
        for rune, lo, hi, *_ in case.get("windows", []):
            used[case["language"]][rune].append((lo, hi))
    for case in read(BULK / "cross_answers.json"):
        for language, windows in case.get("windows", {}).items():
            for rune, lo, hi, *_ in windows:
                used[language][rune].append((lo, hi))
    return used


def generate():
    begin = perf_counter()
    cases, packets, allocations = [], [], {}
    occupied = earlier_intervals()
    for language, loader in (("EN", english_runes), ("FI", finnish_runes)):
        sources = loader()
        middle = Counter(rank for source in sources for rank in source[len(source) // 3:2 * len(source) // 3])
        frequencies = [middle[rank] for rank in range(PALETTES[language])]
        sizes = slot_counts(frequencies, LABELS)
        allocations[language] = {"letter_counts": frequencies, "slots": sizes}
        runes = [Rune(source) for source in sources]
        for index in range(PACKETS):
            attempts = []
            case = {"language": language, "index": index, "attempts": attempts}
            cases.append(case)
            for attempt in range(1, PROPOSALS + 1):
                outcome, plant = proposal(NAMESPACE, language, index, attempt, runes, occupied[language])
                if plant is None:
                    attempts.append(outcome)
                    continue
                outcome, panels, paths = matched_panels(plant, runes, sizes, language, index, attempt)
                attempts.append(outcome)
                if panels is not None:
                    break
            else:
                case["status"] = "proposal_cap"
                continue
            plant.pop("panels")
            case.update(plant)
            case.update(paths)
            for rune, lo, hi, *_ in plant["windows"]:
                occupied[language][rune].append((lo, hi))
            try:
                twins = {kind: euler_twin(panels[kind], NAMESPACE + "|" + kind, language, index)
                         for kind in KINDS}
            except RuntimeError as error:
                case["status"] = "euler_cap"
                case["euler_error"] = str(error)
                continue
            if any(twins[kind] == panels[kind] for kind in KINDS):
                case["status"] = "euler_identity"
                continue
            case["status"] = "complete"
            matchings = [plant["pairing"], *(canonical(pairing(seeded(NAMESPACE, language, index, "random-pair", n)))
                                            for n in range(RANDOM_PAIRS))]
            labels = {}
            for kind in KINDS:
                for arm, source in (("plant", panels), ("euler", twins)):
                    name = f"{kind}_{arm}"
                    token = ticket(NAMESPACE, language, index, name)
                    labels[name] = token
                    packets.append({"id": token, "panels": source[kind], "matchings": matchings})
            case["tickets"] = labels
    seeded(NAMESPACE, "tickets").shuffle(packets)
    store(BULK / "homophone_packets.json", packets)
    store(BULK / "homophone_answers.json", {"cases": cases, "allocations": allocations})
    store(BULK / "homophone_generation.json", {"public_sha256": sha(BULK / "homophone_packets.json"),
          "answer_sha256": sha(BULK / "homophone_answers.json"), "generation_seconds": perf_counter() - begin})
    print(f"Wrote {len(packets)} opaque homophone tickets in {perf_counter() - begin:.3f}s")


if __name__ == "__main__":
    generate()
