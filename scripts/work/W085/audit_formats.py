"""Test exact storage capacity and construct framing/projection collisions."""

import itertools
import json
import math
import time
from collections import Counter, defaultdict
from functools import lru_cache

import audit_projection as core
import audit_views as source


def hex_display(codes):
    return "".join(format(code, "X") for code in codes)


def hex_parses(text, tokens):
    @lru_cache(maxsize=None)
    def count(index, left):
        remaining = len(text) - index
        if not left:
            return int(not remaining)
        if not left <= remaining <= 2 * left:
            return 0
        total = count(index + 1, left - 1)
        if text[index:index + 2] == "10":
            total += count(index + 2, left - 1)
        return total

    def first_two(index, left):
        if not left:
            yield ()
            return
        if count(index + 1, left - 1):
            for suffix in first_two(index + 1, left - 1):
                yield (int(text[index], 16), *suffix)
        if text[index:index + 2] == "10" and count(index + 2, left - 1):
            for suffix in first_two(index + 2, left - 1):
                yield (16, *suffix)

    total = count(0, tokens)
    long_tokens = len(text) - tokens
    assert total == math.comb(text.count("10"), long_tokens)
    return total, list(itertools.islice(first_two(0, tokens), 2))


def display_audit(rows):
    ambiguous_rows = 0
    non_token_reversals = 0
    first_ambiguity = None
    maximum_decodings = 0
    for panel, row_pair, codes in rows:
        printed = hex_display(codes)
        count, alternatives = hex_parses(printed, len(codes))
        assert count >= 1
        maximum_decodings = max(maximum_decodings, count)
        if count > 1:
            ambiguous_rows += 1
            if first_ambiguity is None:
                alternative = next(other for other in alternatives if other != tuple(codes))
                assert len(alternative) == len(codes) and hex_display(alternative) == printed
                first_ambiguity = {"panel": panel, "row_pair": row_pair, "codes": codes,
                                   "alternative_codes": alternative, "rendered": printed,
                                   "decodings": count}
        if printed[::-1] != hex_display(reversed(codes)):
            non_token_reversals += 1
    return {"ambiguous_rows": ambiguous_rows, "first_ambiguity": first_ambiguity,
            "maximum_decodings": maximum_decodings, "non_token_reversals": non_token_reversals}


def nibble_audit(rows):
    support = sorted({code for _, _, row in rows for code in row})
    record = {"support": support, "possible": len(support) <= 16}
    if not record["possible"]:
        return record

    unused_slots = iter(slot for slot in range(16) if slot not in support)
    mapping = {code: code if code < 16 else next(unused_slots) for code in support}
    inverse = {nibble: code for code, nibble in mapping.items()}
    packed_bytes = 0
    padded_rows = 0
    for _, _, codes in rows:
        nibbles = [mapping[code] for code in codes]
        if len(nibbles) % 2:
            nibbles.append(0)
            padded_rows += 1
        packed = bytes((left << 4) | right for left, right in zip(nibbles[::2], nibbles[1::2]))
        assert packed == bytes.fromhex(hex_display(nibbles))
        recovered = [nibble for byte in packed for nibble in (byte >> 4, byte & 15)]
        assert recovered == list(map(lambda char: int(char, 16), packed.hex()))
        assert [inverse[nibble] for nibble in recovered[:len(codes)]] == codes
        assert recovered[len(codes):] == [0] * (len(codes) % 2)
        packed_bytes += len(packed)
    return {**record, "remapped_codes": {code: mapping[code] for code in support if code >= 16},
            "packed_bytes": packed_bytes, "padded_rows": padded_rows}


def pair_audit(rows):
    frames = [core.pairs_and_tail(row) for _, _, row in rows]
    support = sorted({pair for pairs, _ in frames for pair in pairs})
    mask = 0
    for _, _, row in rows:
        for index in range(0, len(row) - 1, 2):
            mask |= 1 << (17 * row[index] + row[index + 1])
    independent = [(left, right) for left, right in itertools.product(range(17), repeat=2)
                   if (mask >> (17 * left + right)) & 1]
    assert support == independent

    record = {"support_size": len(support), "possible": len(support) <= 256,
              "aligned_pairs": sum(len(pairs) for pairs, _ in frames),
              "unpaired_codes": [tail[0] for _, tail in frames if tail]}
    if record["possible"]:
        ranks = {pair: byte for byte, pair in enumerate(support)}
        for (_, _, row), (pairs, tail) in zip(rows, frames):
            encoded = bytes(ranks[pair] for pair in pairs)
            decoded = [value for rank in encoded for value in independent[rank]]
            assert decoded + tail == row
    return record


def decimal_audit():
    buckets = defaultdict(list)
    for left, right in itertools.product(range(17), repeat=2):
        value = core.decimal_pair(left, right)
        independent = left
        if right >= 10:
            independent = 10 * independent + right // 10
        independent = 10 * independent + right % 10
        assert value == independent
        buckets[value].append((left, right))
    collision = next((value, pairs) for value, pairs in sorted(buckets.items())
                     if 32 <= value <= 126 and len(pairs) > 1)
    return {"pairs": 289, "distinct_decimal_values": len(buckets),
            "colliding_values": sum(len(pairs) > 1 for pairs in buckets.values()),
            "printable_pairs": sum(len(pairs) for value, pairs in buckets.items() if 32 <= value <= 126),
            "printable_values": sum(32 <= value <= 126 for value in buckets),
            "first_printable_collision": collision}


def check_widths(maps):
    valid = 0
    omitted = 0
    for upper, lower in itertools.product(range(41), repeat=2):
        expected = upper == lower and upper % 3 == 0 or upper == lower + 1 and upper % 3 == 2
        rows = [[0] * upper, [0] * lower]
        try:
            canonical = core.corpus.triangles(rows)
        except ValueError:
            assert not expected, (upper, lower)
            continue
        assert expected, (upper, lower)
        valid += 1
        original = list(core.source_groups(rows))
        assert len(original) == 2 * (upper // 3)
        assert len(canonical) == len(original) + (upper % 3 == 2)
        omitted += len(canonical) - len(original)

    tails = ([[1, 1, 2, 2, 4], [4, 0, 0, 3]], [[1, 1, 2, 2, 4], [4, 0, 0, 1]])
    left, right = [source.project_views(rows, *maps) for rows in tails]
    assert left["pinned", "combined"] == right["pinned", "combined"]
    assert left["restored", "combined"][0][-1].value == 9
    assert right["restored", "combined"][0][-1].value == 1
    return {"width_pairs": 41 ** 2, "valid": valid, "one_omitted_triangle": omitted,
            "equal_width_tail_control": tails, "restored_tail_codes": [9, 1]}


def swap_collision(messages, projected, maps):
    for name in core.corpus.NAMES:
        archive = messages[name]
        panel = core.panel_name(name)
        values = archive["values"]
        restored = projected[panel]["restored", "combined"]
        body = [token for row in restored for token in row if token.index >= 25]
        checks = itertools.combinations(body, 2)
        for left, right in checks:
            if (left.direction, left.value) != (right.direction, right.value):
                continue
            if values[left.index] == values[right.index]:
                continue
            swapped = values.copy()
            swapped[left.index], swapped[right.index] = swapped[right.index], swapped[left.index]
            if any(first == second for first, second in zip(swapped, swapped[1:])):
                continue
            rows = [row.copy() for row in archive["rows"]]
            triangles = archive["trigrams"]
            for target, donor in ((left, right), (right, left)):
                for (row, col), digit in zip(triangles[target.index]["coordinates"],
                                             triangles[donor.index]["digits"]):
                    rows[row][col] = digit

            assert rows != archive["rows"] and list(map(len, rows)) == list(map(len, archive["rows"]))
            assert [triangle["value"] for triangle in core.corpus.triangles(rows)] == swapped
            assert swapped[:25] == values[:25] and Counter(swapped) == Counter(values)
            assert Counter(itertools.chain.from_iterable(rows)) == Counter(
                itertools.chain.from_iterable(archive["rows"]))
            assert source.project_views(rows, *maps) == projected[panel]
            return {"panel": panel, "trigrams": [triangles[left.index], triangles[right.index]],
                    "equal_code": left.value, "verified_view_settings": len(projected[panel])}
    return None


def abstract_support(maps):
    eye_map, code_map, ray_codes = maps
    result = {}
    for direction, view in itertools.product(("up", "down"), source.VIEWS):
        if not source.includes(view, direction):
            continue
        support = set()
        for digits in itertools.product(range(5), repeat=3):
            if view == "flip_" + direction:
                digits = tuple(source.OPPOSITE[digit] for digit in digits)
            code = core.project_source(digits, eye_map, code_map)
            assert code == core.project_integer(digits, ray_codes)
            support.add(code)
        assert support == set(range(17))
        result[f"{direction}/{view}"] = sorted(support)
    return result


def main():
    start = time.perf_counter()
    maps = (*core.read_source_tables(), core.integer_ray_codes())
    assert hex_parses("10102", 4) == (2, [(1, 0, 16, 2), (16, 1, 0, 2)])
    assert hex_display([16, 2])[::-1] == "201" and hex_display([2, 16]) == "210"
    controls = {"widths": check_widths(maps), "abstract_supports": abstract_support(maps),
                "abstract_pair_support_size": 17 * 17, "decimal": decimal_audit()}

    messages = core.corpus.load()
    projected = {core.panel_name(name): source.project_views(messages[name]["rows"], *maps)
                 for name in core.corpus.NAMES}
    settings = {}
    for grouping, view in itertools.product(source.GROUPINGS, source.VIEWS):
        rows = [(panel, row_pair, [token.value for token in tokens])
                for panel, frame in projected.items() for row_pair, tokens in enumerate(frame[grouping, view])]
        result = {"nibbles": nibble_audit(rows)}
        if grouping == "pinned" and view in source.PINNED_VIEWS:
            result["display"] = display_audit(rows)
        if view == "combined":
            result["pair_dictionary"] = pair_audit(rows)
        settings[f"{grouping}/{view}"] = result
    receipt = {"controls": controls, "settings": settings,
               "raw_projection_collision": swap_collision(messages, projected, maps),
               "runtime_seconds": round(time.perf_counter() - start, 6)}
    (core.RESULTS / "formats.json").write_text(json.dumps(receipt, indent=2) + "\n", encoding="utf-8")
    print("Formats and collision audit passed in", receipt["runtime_seconds"], "seconds")


if __name__ == "__main__":
    main()
