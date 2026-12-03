"""Screen the W200 source words with independent chart resets and explicit gaps."""

import json
import random
from itertools import product
from time import perf_counter

from scripts.work.W200 import protocol as p
from scripts.work.W200.replay import clock_time, physical_rows


Q = 83
ALL = (1 << Q) - 1
TRACT_IDS = {"before_jaw": (0, 1), "jaw_after": (1, 2), "jaw": (1,)}
LAYOUTS = tuple(product(range(2), repeat=2))
PINNED_WORD = (1, 2)


def word_layout(words, lines, spaces, verse_break):
    offset = 0
    address = []
    for k, row in enumerate(lines):
        indexes = sorted(word for word in words if word[0] == row)
        for i, index in enumerate(indexes):
            address.append((index, offset))
            offset += len(words[index])
            if i + 1 < len(indexes):
                offset += spaces
        if k == 0:
            first_end = offset
        if k + 1 < len(lines):
            offset += verse_break
    return address, first_end, offset


def pair_bits(raw):
    return [(i, j, 1 << ((raw[j] - raw[i]) * pow(j - i, -1, Q) % Q))
            for j in range(len(raw)) for i in range(j)]


def allowed_rates(word, bits):
    allowed = ALL
    for i, j, flag in bits:
        if word[i] == word[j]:
            allowed &= flag
        else:
            allowed &= ~flag
        if not allowed:
            break
    return allowed


def enumerate_bits(word, raw):
    answer = 0
    for rate in range(Q):
        seen_letter, seen_rank = {}, {}
        for i, letter in enumerate(word):
            rank = (raw[i] - i * rate) % Q
            if seen_letter.setdefault(letter, rank) != rank or seen_rank.setdefault(rank, letter) != letter:
                break
        else:
            answer |= 1 << rate
    return answer


def score_legs(placement, rates):
    accept, global_rates = True, ALL
    for key in placement:
        mask = rates[key]
        accept &= bool(mask)
        global_rates &= mask
        if key[0] == PINNED_WORD:
            jaw_word = bool(mask)
    return accept, global_rates, jaw_word


def build_menu(words, passages, bodies):
    banks = {}
    windows = {}
    for name, lines in TRACT_IDS.items():
        for spaces, seam in LAYOUTS:
            addresses, first_end, span = word_layout(words, lines, spaces, seam)
            settings = banks[f"{name}/{spaces}{seam}"] = []
            for legs in passages.values():
                sides = []
                for leg in legs:
                    places = []
                    max_start = min(leg.end - first_end, len(bodies[leg.panel]) - span)
                    for anchor in range(leg.start, max_start + 1):
                        spec = []
                        for word, offset in addresses:
                            start = anchor + offset
                            key = (word, leg.panel, start)
                            windows.setdefault(key, bodies[leg.panel][start:start + len(words[word])])
                            spec.append(key)
                        places.append(spec)
                    sides.append(places)
                settings.append(sides)
    return banks, windows


def summarize(menu, rates):
    summaries = {}
    for name, settings in menu.items():
        declared, consistent, shared, survives_word = 0, 0, 0, 0
        for sides in settings:
            left, right = [[score_legs(placements, rates) for placements in choices] for choices in sides]
            declared += len(left) * len(right)
            for a, b in product(left, right):
                consistent += a[0] and b[0]
                shared += bool(a[1] & b[1])
                survives_word += a[2] and b[2]
        summaries[name] = [declared, consistent, shared, survives_word]
    return summaries


def paired_controls(words):
    rng = random.Random(200105)
    controls = 0
    corrupt_rejections = 0
    for lines in TRACT_IDS.values():
        for spaces, seam in LAYOUTS:
            addresses, _, span = word_layout(words, lines, spaces, seam)
            for common in (False, True):
                slope = rng.randrange(Q)
                total_common_mask = ALL
                legs = []
                for side in range(2):
                    steps = [slope] * len(addresses) if common else rng.sample(range(Q), k=len(addresses))
                    body_origin = rng.randrange(24, 111)
                    filler = [rng.randrange(Q) for _ in range(span)]
                    leg = []
                    for (word, offset), step in zip(addresses, steps):
                        text = words[word]
                        alphabet = sorted(set(text))
                        chart = dict(zip(alphabet, rng.sample(range(Q), k=len(alphabet))))
                        raw = [(chart[letter] + (body_origin + offset + i) * step) % Q
                               for i, letter in enumerate(text)]
                        filler[offset:offset + len(text)] = raw
                        leg.append((word, offset, step))
                    legs.append((filler, leg))
                for side, (filler, leg) in enumerate(legs):
                    for word, offset, rate in leg:
                        text = words[word]
                        window = filler[offset:offset + len(text)]
                        allowed = allowed_rates(text, pair_bits(window))
                        verify = enumerate_bits(text, window)
                        if allowed != verify or not (allowed & (1 << rate)):
                            raise ValueError(f"A planted word failed: {word} in {lines}")
                        if side == 1 and word == PINNED_WORD:
                            changed = list(window)
                            changed[7] = (changed[7] + 1) % Q
                            if allowed_rates(text, pair_bits(changed)) or enumerate_bits(text, changed):
                                raise ValueError("The third-U corruption did not reject its layout")
                            corrupt_rejections += 1
                        total_common_mask &= allowed
                if bool(total_common_mask) != common:
                    raise ValueError("Common vs independent rates disagreed on a word control")
                controls += 1
    return controls, corrupt_rejections


def main():
    begun, clock = clock_time(), perf_counter()
    printed, _, _ = p.source_lines()
    words = {(line, i): p.letters(word) for line, text in enumerate(printed)
             for i, word in enumerate(text.split())}
    if words[PINNED_WORD] != "LEUKALUUSTA":
        raise ValueError("Printed jawbone word boundary differs")
    positives, rejections = paired_controls(words)
    bodies = {panel: [int("".join(map(str, cell["digits"])), 5) for cell in cells]
              for panel, cells in physical_rows().items()}
    menu, windows = build_menu(words, p.passages_from_atlas(), bodies)
    required = {key: pair_bits(window) for key, window in windows.items()}
    supported = {key: allowed_rates(words[key[0]], pairs) for key, pairs in required.items()}
    independent = {key: enumerate_bits(words[key[0]], window) for key, window in windows.items()}
    if independent != supported:
        raise ValueError("Independent enumeration disagrees on one or more Eye words")
    observed = summarize(menu, supported)
    rng = random.Random(200106)
    controls = []
    for _ in range(399):
        draw = {key: "".join(rng.sample(word, k=len(word))) for key, word in words.items()}
        fits = {key: allowed_rates(draw[key[0]], pairs) for key, pairs in required.items()}
        controls.append(summarize(menu, fits))
    result = {
        "started_utc": begun, "finished_utc": clock_time(), "seconds": perf_counter() - clock,
        "word_positions": [[*pos, text] for pos, text in words.items()],
        "unique_word_windows": len(windows), "independent_rate_evaluations": len(windows) * Q,
        "jawbone_word_windows": sum(key[0] == PINNED_WORD for key in windows),
        "jawbone_word_windows_with_a_rate": sum(key[0] == PINNED_WORD and bool(mask)
                                              for key, mask in supported.items()),
        "positive_pairs": positives, "third_U_rejections": rejections,
        "count_schema": ["paired placements", "independent word rates", "shared rate", "jawbone word fits both"],
        "observed": observed, "null_seed": 200106, "nulls": controls,
    }
    with (p.RESULTS / "WORD_CLOCK.json").open("x", encoding="utf-8") as output:
        json.dump(result, output, ensure_ascii=False, separators=(",", ":"))
        output.write("\n")
    print(json.dumps({key: value for key, value in result.items() if key != "nulls"}, indent=2))


if __name__ == "__main__":
    main()
