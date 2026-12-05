"""Forward-prefix masks and shared-fork certificates for the frozen W372 law."""

from itertools import combinations, product

import model
import replay


def forward_rows(radix, size):
    """Map each actually emitted label back to its legal source letter."""
    charts = replay.charts_for(radix)
    return [
        [
            {chart[(bias + letter) % radix]: letter for letter in range(size)}
            for bias in range(radix)
        ]
        for chart in charts
    ]


def prefix_masks(tape, keys, radix, size, head, rows):
    masks = [0] * (len(tape) + 1)
    steps = list(zip([0, *tape[:-2]], tape, tape[1:]))
    for index, (k, a, b, first) in enumerate(keys):
        if first >= size:
            continue
        flag = 1 << index
        masks[0] |= flag
        if tape[0] != (first + head - first) % (radix + 1):
            continue
        masks[1] |= flag
        letter = first
        for length, (older, previous, current) in enumerate(steps, 2):
            shift = (k + a * letter + b * older + previous ** 2) % radix
            letter = rows[previous][shift].get(current)
            if letter is None:
                break
            masks[length] |= flag
    return masks


def common_mask(masks, positions, depth):
    mask = -1
    for i in positions:
        body = masks[i]
        mask &= body[min(depth, len(body) - 1)]
    return mask


def count(mask):
    return bin(mask).count("1")


def first_empty(masks):
    return next((depth for depth, mask in enumerate(masks) if mask == 0), None)


def prefix_audit(wire, census):
    report = {}
    both_keys = set(census)
    body_ids = range(len(wire))
    for language, size in model.PALETTES.items():
        rows = forward_rows(model.RADIX, size)
        masks = [
            prefix_masks(body, model.KEYS, model.RADIX, size, model.HEAD, rows)
            for body in wire
        ]
        joint = [
            common_mask(masks, body_ids, depth)
            for depth in range(max(map(len, masks)))
        ]
        final_keys = {key for i, key in enumerate(model.KEYS) if (joint[-1] >> i) & 1}
        expected = {key for key, text in census.items() if all(max(body) < size for body in text)}
        assert final_keys == expected, language
        if language == "FI":
            assert final_keys == both_keys
        empty = first_empty(joint)
        witnesses = []
        if empty is not None:
            for n in range(1, len(wire) + 1):
                witnesses = [
                    [model.BODY_NAMES[i] for i in ids]
                    for ids in combinations(body_ids, n) if common_mask(masks, ids, empty) == 0
                ]
                if witnesses:
                    break
        report[language] = {
            "joint_prefix_counts": [count(mask) for mask in joint],
            "joint_first_empty": empty,
            "smallest_body_subsets_at_first_empty": witnesses,
            "body_first_empty": dict(zip(model.BODY_NAMES, map(first_empty, masks))),
            "body_prefix_counts": {
                name: [count(mask) for mask in body]
                for name, body in zip(model.BODY_NAMES, masks)
            },
            "full_packet_keys": sorted(final_keys),
            "forward_mask_sha256": model.digest(model.dumps(
                [[format(mask, "x") for mask in body] for body in masks]
            )),
        }
    return report


def allowed_biases(ranks, radix, size):
    return sorted(set.intersection(*[
        {(rank - letter) % radix for letter in range(size)}
        for rank in ranks
    ]))


def circular_width(ranks, radix):
    gaps = [right - left for left, right in zip(ranks, ranks[1:])]
    gaps.append(ranks[0] + radix - ranks[-1])
    return radix - max(gaps)


def fork_audit(wire):
    charts = replay.charts_for(model.RADIX)
    prefixes = {}
    for name, body in zip(model.BODY_NAMES, wire):
        for t in range(1, len(body)):
            children = prefixes.setdefault(tuple(body[:t]), {})
            children.setdefault(body[t], []).append(name)

    report = []
    for prefix, children in sorted(prefixes.items(), key=lambda row: (len(row[0]), row[0])):
        if len(children) < 2:
            continue
        ranks = {charts[prefix[-1]].index(label): label for label in children}
        ordered = sorted(ranks)
        width = circular_width(ordered, model.RADIX)
        bounds = {}
        for language, size in model.PALETTES.items():
            allowed = allowed_biases(ordered, model.RADIX, size)
            assert bool(allowed) == (width < size)
            witnesses = []
            if not allowed:
                for n in (2, 3):
                    witnesses = [
                        ranks for ranks in combinations(ordered, n)
                        if not allowed_biases(ranks, model.RADIX, size)
                    ]
                    if witnesses:
                        break
                assert witnesses
            bounds[language] = {"allowed_biases": allowed, "smallest_rank_subsets": witnesses}
        report.append({
            "head_inclusive_prefix": prefix,
            "next_body_index": len(prefix),
            "next_raw_index": len(prefix) + 1,
            "branches": [
                {"rank": rank, "label": ranks[rank], "bodies": children[ranks[rank]]}
                for rank in ordered
            ],
            "circular_width": width,
            "palettes": bounds,
        })
    return report


def tiny_forward_control():
    report = []
    for radix in (4, 6):
        size, head = 3, 1
        keys = tuple(product(range(radix), model.A_VALUES, model.B_VALUES, range(size)))
        rows = forward_rows(radix, size)
        charts = replay.charts_for(radix)
        expected = {}
        generated = 0
        for i, key in enumerate(keys):
            for suffix in product(range(size), repeat=3):
                tape = replay.emit([key[-1], *suffix], key, radix, head, charts)
                for length in range(5):
                    prefix = tuple(tape[:length])
                    expected[prefix] = expected.get(prefix, 0) | (1 << i)
                generated += 1

        tapes = [(head,)]
        tested = failures = 0
        for length in range(2, 5):
            tapes = [(*prefix, label) for prefix in tapes for label in charts[prefix[-1]]]
            for tape in tapes:
                masks = prefix_masks(tape, keys, radix, size, head, rows)
                assert masks == [expected.get(tape[:n], 0) for n in range(length + 1)]
                tested += 1
                failures += (masks[-1] == 0)
        report.append({"chart_size": radix + 1, "full_forward_tapes": generated,
                       "framed_tapes_audited": tested, "empty_tapes": failures})
    return report
