"""Exact distance to fixed visible spaces and adjacent no-double legality."""

from bisect import bisect_right
from collections import Counter
from hashlib import sha256
from itertools import accumulate, product
from random import Random
import re
from time import perf_counter
import unicodedata

from replay import explicit_rows, encode
from run import ALLOWED, ALPHABET, CLOCKS, ROOT, RESULT, SHORT_NAMES, dump, load_eye, now

BOOKS = {
    "EN": ROOT / "data/reference_texts/kalevala_english_pg5186.txt",
    "FI": ROOT / "data/reference_texts/kalevala_finnish_pg7000.txt",
}
SEED = 2026120313802
LETTERS = frozenset("ABCDEFGHIJKLMNOPQRSTUVWXYZÅÄÖ")
RANK = {c: i for i, c in enumerate(ALPHABET)}
SPACE = 82
DASHES_QUOTES = str.maketrans({"‘": "'", "’": "'", "“": '"', "”": '"',
                              "‐": "-", "‑": "-", "–": "-", "—": "-"})


def forbidden(left, right, width=41, space=SPACE):
    if left == right == space:
        return True
    if space in (left, right):
        return False
    return left // width == right // width and (right - left) % width == 1


def explicit_adjacency():
    rows = explicit_rows(tuple(range(83)))
    checks = 0
    for clock, q, left, right in product(CLOCKS, range(41), range(83), range(83)):
        if left != SPACE or clock == "advance":
            following = (q + 1) % 41
        elif clock == "reset":
            following = 0
        else:
            following = q
        assert (rows[q][left] == rows[following][right]) == forbidden(left, right)
        checks += 1
    return checks


def char_distance(source, mask, width=41, space=SPACE):
    """Count forced space flips and a disjoint matching of forbidden edges."""
    forced = sum((value == space) != wanted for value, wanted in zip(source, mask))
    endpoint = -1
    edits = 0
    for i, (left, right) in enumerate(zip(source, source[1:])):
        if i > endpoint and not (mask[i] or mask[i + 1]) and space not in (left, right):
            if forbidden(left, right, width, space):
                endpoint = i + 1
                edits += 1
    return forced, forced + edits


def toy_checks(rng):
    for _ in range(128):
        length = rng.randrange(1, 8)
        source = tuple(rng.randrange(5) for _ in range(length))
        mask = []
        for i in range(length):
            mask.append(bool(rng.getrandbits(1)) and (i == 0 or not mask[-1]))
        forced, distance = char_distance(source, mask, width=4, space=4)
        completions = product(*((4,) if wanted else range(4) for wanted in mask))
        brute = min(sum(a != b for a, b in zip(source, candidate))
                    for candidate in completions
                    if all(not forbidden(a, b, 4, 4) for a, b in zip(candidate, candidate[1:])))
        assert distance == brute and forced <= distance


def rune_segments(language, book):
    """Use W060's 50 heading boundaries, while keeping each rune separate."""
    lines = book.decode("utf-8-sig").splitlines()
    if language == "EN":
        heading, subtitle = re.compile(r"RUNE [IVXL]+\."), 2
        first, end = lines.index("RUNE I."), lines.index("EPILOGUE")
    else:
        heading, subtitle = re.compile(r"\s*[^\W\d_]+ runo"), 1
        first = lines.index("  Ensimmäinen runo")
        end = next(i for i, line in enumerate(lines) if line.startswith("*** END OF"))
    starts = [i for i in range(first, end) if heading.fullmatch(lines[i])]
    assert len(starts) == 50 and starts[0] == first
    assert lines[starts[25]].strip() == {
        "EN": "RUNE XXVI.", "FI": "Kuudeskolmatta runo",
    }[language]
    return [" ".join(lines[lo + subtitle:hi]) for lo, hi in zip(starts, starts[1:] + [end])]


def normalize(segment, punctuation):
    chars = unicodedata.normalize("NFC", segment).upper()
    if punctuation:
        chars = chars.translate(DASHES_QUOTES)
    allowed = ALLOWED if punctuation else LETTERS | {" "}
    text = " ".join("".join(c if c in allowed else " " for c in chars).split())
    return bytes(RANK[c] for c in text)


def verify_bank_bound(body, inventory):
    merged = Counter(glyph for panel in body for glyph in panel)
    ordered = sorted(merged.values(), reverse=True)
    by_body = [Counter(panel) for panel in body]
    manual = [sum(counts[glyph] for counts in by_body) for glyph in inventory]
    assert ordered == sorted(manual, reverse=True)
    bound = sum(ordered[:42])
    per_divider = []
    for glyph in inventory:
        mask = [[i for i, value in enumerate(panel) if value == glyph] for panel in body]
        gaps = [max(end - start - 1 for start, end in zip([-1, *cuts], [*cuts, len(panel)]))
                for panel, cuts in zip(body, mask)]
        joined = [bytes(panel).split(bytes([glyph])) for panel in body]
        assert [max(map(len, parts)) for parts in joined] == gaps
        spaces = [len(cuts) for cuts in mask]
        assert spaces == [len(parts) - 1 for parts in joined]
        per_divider.append({"glyph": glyph, "counts_by_body": spaces, "longest_runs_by_body": gaps})
    return bound, per_divider


def packed(values):
    """Use one byte per source start. All costs fit without cross-byte carries."""
    return int.from_bytes(bytes(values), "little")


def matching_tables(text, limit):
    n = len(text)
    ones = packed([1] * n)
    edge_bytes = bytes(
        int(a != SPACE and b != SPACE and forbidden(a, b)) for a, b in zip(text, text[1:])
    )
    edges = packed(edge_bytes) * 255
    covers = [0, 0]

    marked = bytearray(n)
    correction_buckets = {}
    i = 0
    while i < len(edge_bytes):
        if not edge_bytes[i]:
            i += 1
            continue
        end = edge_bytes.find(b"\x00", i)
        if end == -1:
            end = len(edge_bytes)
        marked[i:end:2] = b"\x01" * ((end - i + 1) // 2)
        for start in range(i + 1, end, 2):
            remaining = end - start
            if remaining not in correction_buckets:
                correction_buckets[remaining] = bytearray(n)
            correction_buckets[remaining][start] = 1
        i = end
    buckets = {remaining: packed(starts) for remaining, starts in correction_buckets.items()}
    active = sum(buckets.values())
    short_odd = marked_sum = 0
    marked = packed(marked)
    for width in range(2, limit + 1):
        yes = (ones + (covers[width - 2] >> 16)) & edges
        no = (covers[width - 1] >> 8) & ~edges
        best = yes | no
        edge_count = width - 1
        marked_sum += marked >> (8 * (edge_count - 1))
        correction = short_odd | (active if edge_count % 2 else 0)
        assert best == marked_sum + correction
        covers.append(best)
        expired = buckets.get(edge_count, 0)
        active ^= expired
        if edge_count % 2:
            short_odd |= expired
    return covers


class RuneStarts:
    def __init__(self, offsets, width):
        self.regions = tuple(range(start, end - width + 1)
                             for start, end in zip(offsets, offsets[1:]))
        self.cumulative = tuple(accumulate(map(len, self.regions)))

    def __len__(self):
        return self.cumulative[-1]

    def choice(self, rng):
        index = rng.randrange(len(self))
        rune = bisect_right(self.cumulative, index)
        previous = self.cumulative[rune - 1] if rune else 0
        return self.regions[rune][index - previous]

    def invalid_mask(self, source_length):
        invalid = bytearray(b"\xff" * source_length)
        for region in self.regions:
            invalid[region.start:region.stop] = b"\x00" * len(region)
        return packed(invalid)


def byte_at(grid, index):
    return (grid >> (8 * index)) & 255


def verify_cost_samples(rng, text, lengths, legal_starts, spaces, covers, sparse_masks):
    for _ in range(256):
        body_index = rng.randrange(len(lengths))
        width = lengths[body_index]
        begin = legal_starts[width].choice(rng)
        source = text[begin:begin + width]
        source_mask = sum(1 << i for i, rank in enumerate(source) if rank == SPACE)
        brute = []
        run_cost = []
        for cuts in sparse_masks[body_index]:
            mask = [i in cuts for i in range(width)]
            target_mask = sum(1 << i for i in cuts)
            flips, distance = char_distance(source, mask)
            assert flips == bin(source_mask ^ target_mask).count("1")
            brute.append(flips)
            bounds = [-1, *cuts, width]
            extra = sum(byte_at(covers[end - start - 1], begin + start + 1)
                        for start, end in zip(bounds, bounds[1:]))
            assert distance == flips + extra
            run_cost.append(byte_at(spaces[width], begin) + len(cuts)
                            - 2 * sum(int(text[begin + cut] == SPACE) for cut in cuts))
        assert brute == run_cost and min(brute) == min(run_cost)


def complete_source(source, mask, rng):
    planned = {i for i in range(len(source)) if (source[i] == SPACE) != mask[i]}
    last = -1
    for i in range(len(source) - 1):
        if i > last and not (mask[i] or mask[i + 1]) and SPACE not in source[i:i + 2]:
            if forbidden(source[i], source[i + 1]):
                last = i + 1
                planned.add(last)
    text = list(source)
    for i in sorted(planned):
        if mask[i]:
            text[i] = SPACE
        else:
            available = [rank for rank in range(SPACE) if rank != source[i]
                         and (i == 0 or not forbidden(text[i - 1], rank))
                         and (i + 1 == len(text) or not forbidden(rank, text[i + 1]))]
            text[i] = rng.choice(available)
    assert not any(forbidden(a, b) for a, b in zip(text, text[1:]))
    assert [rank == SPACE for rank in text] == mask
    assert sum(a != b for a, b in zip(text, source)) == char_distance(source, mask)[1]
    return text


def full_controls(rng, text, lengths, legal_starts):
    controls = {}
    letters_and_space = {RANK[c] for c in LETTERS | {" "}}
    for clock in CLOCKS:
        chart = tuple(rng.sample(range(83), 83))
        rows = explicit_rows(chart)
        changes, raw_collisions, ciphertexts = [], [], []
        actual_letters_spaces = 0
        for length in lengths:
            start = legal_starts[length].choice(rng)
            source = list(text[start:start + length])
            mask = [rank == SPACE for rank in source]
            for selection in (range(1, length // 2), range(length // 2, length - 1)):
                pos = rng.choice([i for i in selection if mask[i] or not (mask[i - 1] or mask[i + 1])])
                mask[pos] = not mask[pos]
            assert not any(a and b for a, b in zip(mask, mask[1:]))
            completed = complete_source(source, mask, rng)
            source_encoding, _ = encode("".join(ALPHABET[rank] for rank in source), rows, ALPHABET, clock)
            diagnosed = sum(a == b for a, b in zip(source_encoding, source_encoding[1:]))
            assert diagnosed == sum(forbidden(a, b) for a, b in zip(source, source[1:]))
            cipher, phases = encode("".join(ALPHABET[rank] for rank in completed), rows, ALPHABET, clock)
            assert not any(a == b for a, b in zip(cipher, cipher[1:]))
            assert [glyph == chart[-1] for glyph in cipher] == mask
            assert tuple(rows[q].index(glyph) for q, glyph in zip(phases, cipher)) == tuple(completed)
            for rank, glyph in zip(completed, cipher):
                if rank in letters_and_space:
                    assert glyph in chart[41:]
                    actual_letters_spaces += 1
            ciphertexts.extend(cipher)
            changes.append(char_distance(source, mask))
            raw_collisions.append(diagnosed)
        supported = sum(glyph in chart[41:] for glyph in ciphertexts)
        assert actual_letters_spaces <= supported
        assert sum(count for _, count in Counter(ciphertexts).most_common(42)) >= supported
        assert all(rank < 41 or rank == SPACE for rank in letters_and_space)
        controls[clock] = {"distance": changes, "raw_source_doubles": raw_collisions}
    return controls


def book_scan(rng, segments, lengths, sparse_masks):
    offsets = tuple(accumulate(map(len, segments), initial=0))
    text = b"".join(segments)
    n = len(text)
    covers = matching_tables(text, max(lengths))
    space_flags = packed(rank == SPACE for rank in text)
    ones = packed([1] * n)
    spaces = {}
    shifts = 0
    for width in range(1, max(lengths) + 1):
        shifts += space_flags >> (8 * (width - 1))
        if width in lengths:
            spaces[width] = shifts
    legal_starts = {width: RuneStarts(offsets, width) for width in lengths}
    invalid_masks = {width: starts.invalid_mask(n) for width, starts in legal_starts.items()}

    def floored(grid, width):
        return (grid | invalid_masks[width]).to_bytes(n, "little")

    source_counts = [{
        "body": name, "length": width, "windows": len(legal_starts[width]),
        "minimum_spaces": min(floored(spaces[width], width)),
        "no_double_windows": floored(covers[width], width).count(0),
    } for name, width in zip(SHORT_NAMES, lengths)]
    verify_cost_samples(rng, text, lengths, legal_starts, spaces, covers, sparse_masks)
    controls = full_controls(rng, text, lengths, legal_starts)
    costs = []
    for width, candidate_masks in zip(lengths, sparse_masks):
        per_body = []
        for cuts in candidate_masks:
            flips = spaces[width] + len(cuts) * ones
            for cut in cuts:
                flips -= (space_flags >> (8 * cut)) << 1
            distance = flips
            boundaries = [-1, *cuts, width]
            for begin, end in zip(boundaries, boundaries[1:]):
                distance += covers[end - begin - 1] >> (8 * (begin + 1))
            per_body.append([min(floored(flips, width)), min(floored(distance, width))])
        costs.append(per_body)
    return {"rune_lengths": [len(segment) for segment in segments], "source": source_counts,
            "known_setting_controls": controls, "costs_by_body_and_divider": costs}


def main():
    start, begun = now(), perf_counter()
    rng = Random(SEED)
    explicit_checks = explicit_adjacency()
    toy_checks(rng)
    _, body, _, input_hashes = load_eye()
    lengths = tuple(map(len, body))
    inventory = tuple(sorted(set().union(*map(set, body))))
    bank_bound, divider_details = verify_bank_bound(body, inventory)
    sparse_masks = [[tuple(i for i, glyph in enumerate(panel) if glyph == divider)
                     for divider in inventory] for panel in body]
    pools, book_hashes = {}, {}
    for language, path in BOOKS.items():
        data = path.read_bytes()
        book_hashes[language] = sha256(data).hexdigest()
        segments = rune_segments(language, data)
        for punctuation in (False, True):
            key = f"{language}_{'punctuation' if punctuation else 'letters'}"
            pools[key] = book_scan(rng, [normalize(s, punctuation) for s in segments],
                                   lengths, sparse_masks)

    by_pool = {name: pool["costs_by_body_and_divider"] for name, pool in pools.items()}
    mixed = [
        [[min(pool[panel][divider][cost] for pool in by_pool.values()) for cost in range(2)]
         for divider in range(len(inventory))]
        for panel in range(len(body))
    ]
    totals = {
        name: [[sum(panel[divider][cost] for panel in costs) for cost in range(2)]
               for divider in range(len(inventory))]
        for name, costs in {**by_pool, "mixed": mixed}.items()
    }
    dump(RESULT / "space_distance.json", {
        "start_utc": start, "end_utc": now(), "seconds": perf_counter() - begun,
        "input_sha256": input_hashes, "source_sha256": book_hashes,
        "seed": SEED, "explicit_adjacency_checks": explicit_checks, "toy_cases": 128,
        "book_windows_audited_per_pool": 256, "body_lengths": lengths,
        "letter_and_space_bound": bank_bound, "dividers": divider_details,
        "pools": pools, "mixed_costs_by_body_and_divider": mixed,
        "packet_costs_by_divider": totals,
        "distance_columns": ["only_space_mask", "space_mask_and_no_doubles"],
    })


if __name__ == "__main__":
    main()
