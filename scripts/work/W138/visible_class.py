"""Corpus-space consistency for any row-independent visible divider class."""

from collections import defaultdict
from itertools import accumulate, combinations
from random import Random
from time import perf_counter, process_time

from run import RESULT, SHORT_NAMES, dump, load_eye, now
from space_distance import BOOKS, SPACE, RuneStarts, byte_at, normalize, packed, rune_segments

SEED = 2026120313804
CPU_CAP = 180
SIGNATURE_CAP = 100_000


def observations(body):
    groups = defaultdict(list)
    for position, glyph in enumerate(body):
        groups[glyph].append(position)
    return dict(groups)


def packed_distance(groups, flags, ones):
    high = ones << 7
    distance, check, exact = 0, 0, ones
    for positions in groups.values():
        n = len(positions)
        if n == 1:
            continue
        first = flags >> (8 * positions[0])
        for position in positions[1:]:
            exact &= ~(first ^ (flags >> (8 * position)))
        count = sum(flags >> (8 * position) for position in positions)
        more_than_half = (((count | high) - (n // 2 + 1) * ones) & high) >> 7
        choose_reverse = 255 * more_than_half
        lesser = (count & ~choose_reverse) | ((n * ones - count) & choose_reverse)
        distance += lesser
        for threshold in range(1, n // 2 + 1):
            above_lower = ((count | high) - threshold * ones) & high
            below_upper = ((n * ones - count | high) - threshold * ones) & high
            check += (above_lower & below_upper) >> 7
    assert distance == check
    nonzero = (((distance | high) - ones) & high) >> 7
    assert ones ^ nonzero == exact
    return distance, exact


def positions_with_bit(raw):
    index = raw.find(b"\x01")
    while index != -1:
        yield index
        index = raw.find(b"\x01", index + 1)


def glyph_signature(groups, source, start):
    return sum(1 << glyph for glyph, positions in groups.items()
               if source[start + positions[0]] == SPACE)


def read_sources():
    pools = {}
    for language, path in BOOKS.items():
        lines = rune_segments(language, path.read_bytes())
        for punctuation in (False, True):
            name = f"{language}_{'punctuation' if punctuation else 'letters'}"
            segments = [normalize(line, punctuation) for line in lines]
            source = b"".join(segments)
            offsets = tuple(accumulate(map(len, segments), initial=0))
            pools[name] = (source, offsets)
    return pools


def corpus_census(body, pools):
    sets = [set() for _ in body]
    results = {}
    signature_capped = False
    for pool, (source, offsets) in pools.items():
        n = len(source)
        ones = packed([1] * n)
        flags = packed(value == SPACE for value in source)
        per_body = []
        for i, cipher in enumerate(body):
            groups = observations(cipher)
            starts = RuneStarts(offsets, len(cipher))
            invalid = starts.invalid_mask(n)
            distance, exact = packed_distance(groups, flags, ones)
            minimum = min((distance | invalid).to_bytes(n, "little"))
            legal = (exact & ~invalid).to_bytes(n, "little")
            zero = legal.count(1)
            assert (minimum == 0) == bool(zero)
            if not signature_capped:
                for start in positions_with_bit(legal):
                    sets[i].add(glyph_signature(groups, source, start))
                    if len(sets[i]) > SIGNATURE_CAP:
                        signature_capped = True
                        break
            per_body.append({
                "windows": len(starts), "minimum_space_flips": minimum,
                "exact_compatible_windows": zero,
            })
        results[pool] = per_body
    return results, sets, signature_capped


class JoinCap(Exception):
    pass


def if_capped(begun):
    if process_time() - begun >= CPU_CAP:
        raise JoinCap


def joint_by_sets(body_sets, visible, begun):
    candidates = [pool.copy() for pool in body_sets]
    history = [list(map(len, candidates))]
    pairs = tuple(combinations(range(len(candidates)), 2))
    while True:
        following = [pool.copy() for pool in candidates]
        for a, b in pairs:
            if_capped(begun)
            common = visible[a] & visible[b]
            shared = {mask & common for mask in candidates[a]} & {mask & common for mask in candidates[b]}
            following[a].intersection_update(mask for mask in candidates[a] if mask & common in shared)
            following[b].intersection_update(mask for mask in candidates[b] if mask & common in shared)
        if candidates == following:
            return candidates, history
        candidates = following
        history.append(list(map(len, candidates)))


def ordered_common(lhs, rhs):
    a, b = iter(sorted(lhs)), iter(sorted(rhs))
    first, second = next(a, None), next(b, None)
    matched = []
    while first is not None and second is not None:
        if first < second:
            first = next(a, None)
        elif second < first:
            second = next(b, None)
        else:
            matched.append(first)
            first, second = next(a, None), next(b, None)
    return matched


def joint_by_merge(body_sets, visible, begun):
    candidates = [pool.copy() for pool in body_sets]
    while True:
        before = tuple(map(len, candidates))
        for a, b in reversed(tuple(combinations(range(len(candidates)), 2))):
            if_capped(begun)
            common = visible[a] & visible[b]
            matched = set(ordered_common({mask & common for mask in candidates[a]},
                                         {mask & common for mask in candidates[b]}))
            candidates[a] = {mask for mask in candidates[a] if mask & common in matched}
            candidates[b] = {mask for mask in candidates[b] if mask & common in matched}
        if tuple(map(len, candidates)) == before:
            return candidates


def known_classes(lengths, pools, seed=SEED):
    rng = Random(seed)
    controls = []
    for trial in range(24):
        class_size = (1, 3, 5, 7)[trial // 6]
        board = set(rng.sample(range(83), class_size))
        source_pool = sorted(board)
        ordinary_pool = [glyph for glyph in range(83) if glyph not in board]
        support = []
        true_masks, visible = [], []
        for width in lengths:
            source, offsets = rng.choice(list(pools.values()))
            start = RuneStarts(offsets, width).choice(rng)
            window = source[start:start + width]
            cipher = []
            for value in window:
                alphabet = source_pool if value == SPACE else ordinary_pool
                cipher.append(rng.choice([g for g in alphabet if not cipher or g != cipher[-1]]))
            assert all(a != b for a, b in zip(cipher, cipher[1:]))
            assert [g in board for g in cipher] == [value == SPACE for value in window]
            groups = observations(cipher)
            signature = glyph_signature(groups, window, 0)
            shown = sum(1 << glyph for glyph in groups)
            flagged = sum(1 << glyph for glyph in groups if glyph in board)
            assert signature == flagged
            toy_cost, exact = packed_distance(groups, packed(value == SPACE for value in window),
                                              packed([1] * width))
            assert byte_at(toy_cost, 0) == 0 and exact & 1
            negatives = [
                position for glyph, occurrences in groups.items() if glyph not in board
                and len(occurrences) >= 2 for position in occurrences
            ]
            wrong = bytearray(window)
            wrong[rng.choice(negatives)] = SPACE
            toy_cost, exact = packed_distance(groups, packed(value == SPACE for value in wrong),
                                              packed([1] * width))
            assert byte_at(toy_cost, 0) == 1 and not exact & 1
            true_masks.append(signature)
            visible.append(shown)
            support.append({signature, *(signature ^ 1 << g for g in rng.sample(list(groups), 3))})
        joined, _ = joint_by_sets(support, visible, process_time())
        assert joined == joint_by_merge(support, visible, process_time())
        assert all(genuine in kept for genuine, kept in zip(true_masks, joined))
        controls.append({"space_class_size": class_size, "panels": len(lengths),
                         "known_signatures_retained": len(lengths), "single_flip_controls": len(lengths)})
    return controls


def main():
    start, begun = now(), perf_counter()
    pools = read_sources()
    lengths = (98, 102, 117, 101, 136, 123, 118, 119, 113)
    plants = known_classes(lengths, pools)
    verified = now()
    _, body, _, input_hashes = load_eye()
    assert tuple(map(len, body)) == lengths
    counts, signatures, capped = corpus_census(body, pools)
    comparison_began = process_time()
    visible = [sum(1 << glyph for glyph in set(panel)) for panel in body]
    history = None
    status = "signature_cap" if capped else "finished"
    if not capped:
        try:
            primary, history = joint_by_sets(signatures, visible, comparison_began)
            audit = joint_by_merge(signatures, visible, comparison_began)
        except JoinCap:
            status = "comparison_cpu_cap"
            history = None
        else:
            assert primary == audit
    dump(RESULT / "visible_class.json", {
        "start_utc": start, "plants_verified_utc": verified, "end_utc": now(),
        "seconds": perf_counter() - begun, "comparison_cpu_seconds": process_time() - comparison_began,
        "inputs": input_hashes, "seed": SEED, "controls": plants, "bodies": SHORT_NAMES,
        "pools": counts, "status": status, "complete_fixed_point_history": history,
    })


if __name__ == "__main__":
    main()
