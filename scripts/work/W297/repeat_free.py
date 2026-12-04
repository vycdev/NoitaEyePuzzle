"""Follow-up D. Exact windows and packed sources with no adjacent output repeats."""

import bisect
import math
import time
from collections import Counter

from audit import (
    check_null, check_solution, clock, independent_books,
    independent_counts, independent_scores, physical,
)
from clock_search import models, solve_ticket
from protocol import (
    BASE, BULK, CALIBRATION, DOSE, HALF, LENGTHS, MOD, OUT, PALETTES, PERIOD,
    TRAIN, difference, read, rng_for, utc, write,
)
from sampling import encode, load_books, make_null, train

PHASE_SETS = 4
AUDIT_OFFSETS = (1, 2, 41, 82)
OFFSETS = ((1 << MOD) - 1) ^ 1
SHORTEST, LONGEST = min(LENGTHS), max(LENGTHS)
SORTED_LENGTHS = sorted(LENGTHS)
FULL_PACKET = (1 << len(LENGTHS)) - 1


def exclusions(body, alignment, phases):
    active = tuple(int(phase >= HALF and phase % HALF in phases) for phase in range(PERIOD))
    forbidden = []
    for t, (first, second) in enumerate(zip(body, body[1:])):
        p = (t - alignment) % PERIOD
        q = (p + 1) % PERIOD
        diff = (second - first + BASE[q % HALF] - BASE[p % HALF]) % MOD
        change = active[q] - active[p]
        if change:
            bad = (-diff * change) % MOD
            forbidden.append(1 << bad if bad else 0)
        else:
            forbidden.append(OFFSETS if not diff else 0)
    return forbidden


def unions(values):
    ranges = [values]
    span = 1
    while span * 2 <= LONGEST - 1:
        previous = ranges[-1]
        ranges.append([a | b for a, b in zip(previous, previous[span:])])
        span *= 2
    return ranges


def build_catalog(edition, phases):
    starts = {length: [] for length in SORTED_LENGTHS}
    corpus_offset = 0
    lengths = [(length, (length - 1).bit_length() - 1) for length in SORTED_LENGTHS]
    for rune in CALIBRATION:
        body = edition[rune]
        for alignment in range(PERIOD):
            ranges = unions(exclusions(body, alignment, phases))
            for start in range(alignment, len(body) - SHORTEST + 1, PERIOD):
                for length, exponent in lengths:
                    if start + length > len(body):
                        break
                    positions = ranges[exponent]
                    tail = start + length - 1 - (1 << exponent)
                    legal = OFFSETS ^ (positions[start] | positions[tail])
                    if not legal:
                        break
                    starts[length].append((corpus_offset + start, rune, start, legal))
        corpus_offset += len(body) + 1
    return {length: sorted(items) for length, items in starts.items()}


def support_counts(catalog):
    result = {delta: [] for delta in range(1, MOD)}
    for length in LENGTHS:
        by_mask = Counter(item[3] for item in catalog[length])
        for delta in range(1, MOD):
            result[delta].append(sum(n for mask, n in by_mask.items() if mask >> delta & 1))
    return result


def direct_windows(edition, phases, delta):
    adjustment = [
        shift + (delta if bank and phase in phases else 0)
        for bank, phase, shift in clock(LONGEST)
    ]
    starts = {length: [] for length in SORTED_LENGTHS}
    for rune in CALIBRATION:
        body = edition[rune]
        for start in range(len(body) - SHORTEST + 1):
            stop = min(LONGEST, len(body) - start)
            previous = (body[start] + adjustment[0]) % MOD
            for t in range(1, stop):
                current = (body[start + t] + adjustment[t]) % MOD
                if current == previous:
                    stop = t
                    break
                previous = current
            for length in SORTED_LENGTHS:
                if length > stop:
                    break
                starts[length].append((rune, start))
    return starts


def after(items, first, bit):
    index = bisect.bisect_left(items, (first,))
    while index < len(items):
        item = items[index]
        if item[3] & bit:
            return item
        index += 1
    return None


def interval(length, item):
    _, rune, start, _ = item
    return rune, start, start + length


def pack(catalog, delta):
    bit = 1 << delta
    frontier = 0
    greedy = []
    for length in LENGTHS:
        item = after(catalog[length], frontier, bit)
        if item is None:
            break
        greedy.append(interval(length, item))
        frontier = item[0] + length
    if len(greedy) == len(LENGTHS):
        return "greedy", greedy

    earliest = {0: 0}
    path = {0: {}}
    for subset in range(FULL_PACKET):
        if subset not in earliest:
            continue
        for slot, length in enumerate(LENGTHS):
            if subset >> slot & 1:
                continue
            item = after(catalog[length], earliest[subset], bit)
            if item is None:
                continue
            reached = subset | (1 << slot)
            end = item[0] + length
            if end < earliest.get(reached, math.inf):
                earliest[reached] = end
                path[reached] = {**path[subset], slot: interval(length, item)}
    if FULL_PACKET in earliest:
        return "subset", [path[FULL_PACKET][slot] for slot in range(len(LENGTHS))]
    return "impossible", []


def emit_source(edition, windows, phases, delta):
    assert [end - start for _, start, end in windows] == list(LENGTHS)
    for i, (rune, start, end) in enumerate(windows):
        assert rune in CALIBRATION and 0 <= start < end <= len(edition[rune])
        assert all(rune != other or end <= lo or start >= hi for other, lo, hi in windows[:i])
    text = [list(edition[rune][start:end]) for rune, start, end in windows]
    second = dict.fromkeys(phases, delta)
    cipher = physical(text, second)
    assert all(all(a != b for a, b in zip(body, body[1:])) for body in cipher)
    assert cipher == [encode(body, second) for body in text]
    return text, cipher


def draw_repeat_free(catalog, delta, rng):
    windows = []
    for length in LENGTHS:
        legal = [
            interval(length, item) for item in catalog[length] if item[3] >> delta & 1
            if all(item[1] != rune or item[2] + length <= lo or item[2] >= hi
                   for rune, lo, hi in windows)
        ]
        if not legal:
            return []
        windows.append(rng.choice(legal))
    return windows


def inspect_packet(source, edition, catalog, phases, delta, tables, audit_tables, cutoffs):
    seed = ("repeat-free", source["language"], source["ordinal"], delta)
    drawn = draw_repeat_free(catalog, delta, rng_for(*seed, "sample"))
    if not drawn:
        return {"windows": drawn, "status": "no-currently-disjoint-window"}, {}
    text, cipher = emit_source(edition, drawn, phases, delta)
    key = [delta, list(phases)]
    sample = {
        "windows": drawn, "status": "complete", "plant": {},
        "histogram": {}, "euler": {},
    }
    needs_review = {}
    for kind in ("plant", "histogram", "euler"):
        row = sample[kind]
        y = cipher
        if kind != "plant":
            try:
                control = make_null(cipher, kind, rng_for(*seed, kind))
            except RuntimeError as exc:
                row |= {"status": "incomplete", "reason": str(exc)}
                continue
            y = control["cipher"]
            row["changed_cipher"] = check_null(cipher, y, kind)
            row["proposals"] = control["body_proposals"]
        result = solve_ticket(y, tables, cutoffs)
        check_solution(y, result, audit_tables, cutoffs, truth=key if kind == "plant" else None)
        offer = result["offer"]
        row |= {
            "status": result["status"], "census": len(result["census"]), "offered": bool(offer),
            "seconds": result["cpu_seconds"],
        }
        if kind == "plant" and result["status"] == "complete":
            candidates = [c for c in result["census"] if c["key"] == key]
            assert candidates and all(c["text"] == text for c in candidates)
            row["rotation_rank"] = candidates[0]["rotation_rank"]
            row["correct"] = sum(LENGTHS) - difference(offer["text"], text) if offer else None
        if offer and (kind != "plant" or row["correct"] != sum(LENGTHS)):
            ticket = f"{source['language']}-{source['ordinal']}-{delta}-{kind}"
            needs_review[ticket] = result
    return sample, needs_review


def main():
    started = utc()
    cpu_start = time.process_time()
    books = load_books()
    counts = train(books, TRAIN)
    assert books == independent_books() and counts == independent_counts(books)
    tables, audit_tables = models(counts), independent_scores(counts)
    cutoffs = read(OUT / "freeze.json")["cutoffs"]
    records, review = [], {}
    for language, edition in books.items():
        for ordinal in range(1, PHASE_SETS + 1):
            key_rng = rng_for("repeat-free", language, ordinal, "phases")
            phases = sorted(key_rng.sample(range(HALF), DOSE))
            catalog = build_catalog(edition, phases)
            support = support_counts(catalog)
            source = {"language": language, "ordinal": ordinal, "phases": phases}
            rows = {}
            for delta in range(1, MOD):
                route, windows = pack(catalog, delta)
                if windows:
                    emit_source(edition, windows, phases, delta)
                row = {"support": support[delta], "packing": route, "witness": windows}
                if delta in AUDIT_OFFSETS:
                    direct = direct_windows(edition, phases, delta)
                    observed = {
                        length: [(rune, start) for _, rune, start, mask in catalog[length]
                                 if mask >> delta & 1]
                        for length in SORTED_LENGTHS
                    }
                    assert direct == observed
                    assert support[delta] == [len(direct[length]) for length in LENGTHS]
                    row["checked"] = True
                    sample, selection = inspect_packet(source, edition, catalog, phases,
                                                       delta, tables, audit_tables, cutoffs)
                    row["sample"] = sample
                    review.update(selection)
                rows[delta] = row
            records.append({**source, "offsets": rows})
            print(language, ordinal, "packed", sum(row["packing"] != "impossible"
                                                  for row in rows.values()), flush=True)
    write(OUT / "repeat_free.json", {
        "started": started, "finished": utc(), "cpu_seconds": time.process_time() - cpu_start,
        "independent_offsets": AUDIT_OFFSETS,
        "review_sha256": write(BULK / "repeat_free_review.json", {"rows": review}),
        "rows": records,
    })


if __name__ == "__main__":
    main()
