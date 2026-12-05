"""Matched charts and held-out panels across English and Finnish editions."""

from collections import defaultdict
from time import perf_counter

from design350 import ANCHOR, BULK, LABELS, LENGTHS, PACKETS, PHASES, PROPOSALS, RANDOM_PAIRS
from design350 import Rune, canonical, chart_rows, encode, english_runes, euler_twin, finnish_runes
from design350 import kth_bit, non_double, pairing, popcount, read, seeded, sha, store, ticket

NAMESPACE = "W350|cross"
EDITIONS = ("EN", "FI")
MIXES = tuple((training, test) for training in EDITIONS for test in EDITIONS)


def pattern(index, attempt):
    order = pairing(seeded(NAMESPACE, index, attempt, "phases"))
    distinct = seeded(NAMESPACE, index, attempt, "shifts").sample(range(LABELS), PHASES // 2)
    shifts = [None] * PHASES
    for (a, b), shift in zip(order, distinct):
        shifts[a] = shifts[b] = shift
    glyphs = list(range(LABELS))
    seeded(NAMESPACE, index, attempt, "glyphs").shuffle(glyphs)
    return canonical(order), shifts, glyphs


def proposed_windows(index, attempt, language, runes, used, shifts, glyphs):
    first = (glyphs.index(ANCHOR) - shifts[0]) % LABELS
    deltas = [(shifts[phase] - shifts[(phase + 1) % PHASES]) % LABELS for phase in range(PHASES)]
    numbers = seeded(NAMESPACE, index, attempt, language, "runes").sample(range(1, 51), len(LENGTHS))
    rows = chart_rows(shifts)
    windows, panels = [], []
    for body, (number, framed_length) in enumerate(zip(numbers, LENGTHS)):
        length = framed_length - 1
        rune = runes[number - 1]
        mask = rune.support(length, first, deltas, used[number])
        support = popcount(mask)
        if not support:
            return f"empty_{language}_{body}", None, None
        rank = seeded(NAMESPACE, index, attempt, language, "start", body).randrange(support)
        start = kth_bit(mask, rank)
        end = start + length
        windows.append([number, start, end, support, rank])
        panel = [ANCHOR, *(glyphs[site] for site in encode(rune.source[start:end], rows))]
        assert non_double(panel)
        panels.append(panel)
    return "drawn", windows, panels


def mix(packets, training, test):
    return packets[training][:6] + packets[test][6:]


def main():
    begin = perf_counter()
    runes = {"EN": [Rune(source) for source in english_runes()], "FI": [Rune(source) for source in finnish_runes()]}
    occupied = {language: defaultdict(list) for language in EDITIONS}
    for old in read(BULK / "primary_answers.json")["cases"]:
        for number, start, end, _, _ in old["windows"]:
            occupied[old["language"]][number].append((start, end))
    cases, packets = [], []
    for index in range(PACKETS):
        attempts = []
        case = {"index": index, "attempts": attempts}
        cases.append(case)
        for attempt in range(1, PROPOSALS + 1):
            groups, shifts, glyphs = pattern(index, attempt)
            windows, sets = {}, {}
            for language in EDITIONS:
                outcome, source, panels = proposed_windows(index, attempt, language, runes[language],
                                                           occupied[language], shifts, glyphs)
                if source is None:
                    attempts.append(outcome)
                    break
                windows[language], sets[language] = source, panels
            if len(sets) != len(EDITIONS):
                continue
            coverages = [len({glyph for panel in mix(sets, train, test) for glyph in panel[1:]})
                         for train, test in MIXES]
            if min(coverages) < LABELS:
                attempts.append(coverages)
                continue
            attempts.append("accepted")
            break
        else:
            case["status"] = "proposal_cap"
            continue

        case.update({"windows": windows, "pairing": groups, "glyph_order": glyphs, "shifts": shifts})
        for language, clips in windows.items():
            for number, start, end, _, _ in clips:
                occupied[language][number].append((start, end))
        try:
            twins = {language: euler_twin(sets[language], NAMESPACE, language, index) for language in EDITIONS}
        except RuntimeError as error:
            case["status"] = "euler_cap"
            case["euler_error"] = str(error)
            continue
        if any(mix(twins, train, test) == mix(sets, train, test) for train, test in MIXES):
            case["status"] = "euler_identity"
            continue
        case["status"] = "complete"
        matchings = [groups, *(canonical(pairing(seeded(NAMESPACE, index, "random-pair", n)))
                               for n in range(RANDOM_PAIRS))]
        deliveries = {}
        for arm, source_packets in (("plant", sets), ("euler", twins)):
            for train, test in MIXES:
                code = f"{train}_{test}_{arm}"
                token = ticket(NAMESPACE, train, index, f"{test}_{arm}")
                packets.append({"id": token, "panels": mix(source_packets, train, test), "matchings": matchings})
                deliveries[code] = token
        case["tickets"] = deliveries

    seeded(NAMESPACE, "tickets").shuffle(packets)
    store(BULK / "cross_packets.json", packets)
    store(BULK / "cross_answers.json", cases)
    store(BULK / "cross_generation.json", {"public_sha256": sha(BULK / "cross_packets.json"),
          "answer_sha256": sha(BULK / "cross_answers.json"), "generation_seconds": perf_counter() - begin})
    print(f"Wrote {len(packets)} opaque cross-edition tickets in {perf_counter() - begin:.3f}s")


if __name__ == "__main__":
    main()
