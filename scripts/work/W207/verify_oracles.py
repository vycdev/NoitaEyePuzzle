"""Rebuild every window bound by marking the exact spans of admissible pairs."""

from bisect import bisect_left, bisect_right
from collections import defaultdict
from itertools import accumulate
import time

from audit import ALTS, intervals, load
from gradation import RESULTS, utc, write
from nominal import END, PROFILES, STRONG, WEAK
from prose import read_prose
from replay import physical_tokens


VOWELS = set("AEIOUYÄÖ")
OLD_STRONG = ("Par",)
OLD_WEAK = ("Gen", "Ine", "Ela")


def cuts_by_position(word, mode):
    roles = (OLD_STRONG + OLD_WEAK) if mode == "old" else (STRONG + WEAK)
    matches = []
    for stop in range(len(word) + 1):
        prefix, suffix = word[:stop], word[stop:]
        literal = {(side, role) for side, data in END.items()
                   for role in roles if data[role] == suffix}
        if not literal:
            continue
        if prefix and prefix[-1] in VOWELS and not (set(prefix) & set("AOU") and set(prefix) & set("ÄÖY")):
            side = "back" if any(vowel in prefix for vowel in "AOU") else "front"
            for variant, role in sorted(literal):
                if variant == side:
                    matches.append((prefix, side, role))
        if mode != "all":
            break
    return matches


def by_signature(words, mode):
    stems = defaultdict(list)
    for position, word in enumerate(words):
        for stem, side, role in cuts_by_position(word, mode):
            stems[stem, side, role].append(position)
    by_shape = defaultdict(lambda: defaultdict(dict))
    for (stem, side, role), occurrences in stems.items():
        for seam in range(1, len(stem)):
            if stem[seam - 1] not in VOWELS:
                continue
            for width in range(3):
                stop = seam + width
                if stop < len(stem) and stem[stop] in VOWELS:
                    by_shape[side, stem[:seam], stem[stop:]][stem[seam:stop]][role] = occurrences
    for (side, left, right), centers in by_shape.items():
        for alt, (heavy, light) in enumerate(ALTS):
            if heavy not in centers or light not in centers:
                continue
            for strong in centers[heavy].keys() & set(STRONG):
                for weak in centers[light].keys() & set(WEAK):
                    yield (side, alt, strong, weak), centers[heavy][strong], centers[light][weak]


def mark(rows, spans, mode, profiles):
    starts = [a for a, _ in spans]
    stops = [b for _, b in spans]
    diff = [0] * (len(spans) + 1)
    for signature, left, right in by_signature([row[-1] for row in rows], mode):
        if signature not in profiles:
            continue
        for a in left:
            relevant = bisect_left(right, a)
            # Nearest positions in either direction suffice for presence.
            indices = [relevant - 1, relevant, relevant + 1]
            for i in indices:
                if not 0 <= i < len(right) or right[i] == a:
                    continue
                b = right[i]
                enter = bisect_left(stops, max(a, b) + 1)
                leave = bisect_right(starts, min(a, b))
                if enter < leave:
                    diff[enter] += 1
                    diff[leave] -= 1
    return [span for span, hits in zip(spans, accumulate(diff)) if hits > 0]


def maximum_pack(spans):
    best = [0]
    stops = []
    for start, stop in spans:
        previous = bisect_right(stops, start)
        best.append(max(best[-1], 1 + best[previous]))
        stops.append(stop)
    return best[-1]


def run():
    started = utc()
    begin = time.monotonic()
    _, fi = physical_tokens()
    corpus = defaultdict(list)
    for row in fi:
        if 26 <= row[0] < 50:
            corpus[row[0]].append(row)
    training = {sig for sig, _, _ in by_signature([row[-1] for row in fi if row[0] <= 20], "longest")}
    receipt = load(RESULTS / "nominal.json")
    assert training == {tuple(row[:4]) for row in receipt["licenses"]}
    results = {}
    for source, book in (("verse", corpus), ("prose", {0: read_prose()})):
        per_rune = defaultdict(list)
        for rune, a, b in intervals(book, 1027):
            per_rune[rune].append((a, b))
        results[source] = {}
        for label, mode, profiles in (
            ("W128 open 1/1", "old", PROFILES), ("broader learned", "longest", training),
            ("broader open", "longest", PROFILES), ("all cuts open", "all", PROFILES),
        ):
            expected = receipt["oracle"][source][label]
            marked = [mark(rows, per_rune[rune], mode, profiles) for rune, rows in book.items()]
            hit_count = sum(map(len, marked))
            disjoint = sum(map(maximum_pack, marked))
            all_windows = sum(map(len, per_rune.values()))
            assert (hit_count, disjoint, all_windows) == (
                expected["hit_windows"], expected["disjoint_hit_windows"], expected["all_windows"])
            results[source][label] = {"all_windows": all_windows, "hit_windows": hit_count,
                                      "disjoint_hit_windows": disjoint}
    write(RESULTS / "oracle_replay.json", {"started_utc": started, "finished_utc": utc(),
          "seconds": round(time.monotonic() - begin, 4), "bounds": results})
    print(results, flush=True)


if __name__ == "__main__":
    run()
