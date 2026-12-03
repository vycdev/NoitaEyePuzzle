"""Audit four-bit storage with the canonical domain and known orientation."""

import itertools
import json
import time
from collections import defaultdict
from functools import lru_cache

import audit_formats as formats
import audit_projection as core
import audit_views as source

DOMAIN = range(83)
COMBINED_VIEWS = ("combined", "flip_up", "flip_down")


def domain_tables(maps):
    eye_map, code_map, ray_codes = maps
    by_value = {}
    preimages = defaultdict(list)
    for value in range(125):
        prefix, last = divmod(value, 5)
        first, middle = divmod(prefix, 5)
        digits = (first, middle, last)
        code = core.project_source(digits, eye_map, code_map)
        by_value[value] = code
        preimages[code].append(value)
    independently_bounded = {}
    for first, middle, last in itertools.product(range(5), repeat=3):
        value = 25 * first + 5 * middle + last
        if value in DOMAIN:
            independently_bounded[value] = core.project_integer((first, middle, last), ray_codes)
    assert independently_bounded == {value: by_value[value] for value in DOMAIN}

    bounded = {code: [value for value in preimages[code] if value in DOMAIN] for code in sorted(preimages)}
    missing = {code: preimages[code] for code, labels in bounded.items() if not labels}
    observed_support = {code for code, labels in bounded.items() if labels}
    negated_codes = {value: code_map[-x, -y] for (x, y), value in code_map.items()}
    supports = {}
    for view in source.VIEWS:
        supports[view] = {
            direction: sorted(negated_codes[code] if view == f"flip_{direction}" else code
                              for code in observed_support)
            for direction in ("up", "down") if source.includes(view, direction)
        }
    return independently_bounded, bounded, missing, supports, negated_codes


class OrientedPacker:
    def __init__(self, up, down):
        if len(up) > 15 or len(down) > 15:
            raise ValueError("the reserved-marker construction requires at most fifteen codes per orientation")
        self.up = up
        self.down = down
        self.up_ranks = {code: rank for rank, code in enumerate(up)}
        self.down_ranks = {code: rank for rank, code in enumerate(down)}

    def encode(self, sequence):
        encoded = []
        for offset in range(0, len(sequence), 2):
            high = self.up_ranks[sequence[offset]]
            low = self.down_ranks[sequence[offset + 1]] if offset + 1 < len(sequence) else 15
            encoded.append((high << 4) | low)
        return bytes(encoded)

    def decode(self, packed):
        decoded = []
        for index, value in enumerate(packed):
            high, low = divmod(value, 16)
            decoded.append(self.up[high])
            if low == 15:
                if index + 1 != len(packed):
                    raise ValueError("absent-down marker before row end")
            else:
                decoded.append(self.down[low])
        return tuple(decoded)

    def replay(self, codes):
        packed = self.encode(codes)
        assert self.decode(packed) == codes
        independent = [sum(code > candidate for candidate in (self.down if index % 2 else self.up))
                       for index, code in enumerate(codes)]
        if len(independent) % 2:
            independent.append(15)
        assert packed == bytes.fromhex(formats.hex_display(independent))
        return len(packed)


def constrained_parses(text, allowed):
    @lru_cache(maxsize=None)
    def count(offset, token):
        if token == len(allowed):
            return int(offset == len(text))
        if offset == len(text):
            return 0
        single = int(text[offset], 16)
        result = count(offset + 1, token + 1) if single in allowed[token] else 0
        if text[offset:offset + 2] == "10" and 16 in allowed[token]:
            result += count(offset + 2, token + 1)
        return result

    long_count = len(text) - len(allowed)
    locations = [index for index in range(len(text) - 1) if text[index:index + 2] == "10"]
    independent = []
    for marked in itertools.combinations(locations, long_count):
        result = tuple(16 if index in marked else int(char, 16)
                       for index, char in enumerate(text) if index - 1 not in marked)
        if all(code in support for code, support in zip(result, allowed)):
            independent.append(result)
    assert count(0, 0) == len(independent)
    return independent


def abstract_replay(by_value, supports, negated):
    result = {}
    for view in COMBINED_VIEWS:
        up, down = supports[view]["up"], supports[view]["down"]
        packer = OrientedPacker(up, down)
        up_codes = [negated[code] if view == "flip_up" else code for code in by_value.values()]
        down_codes = [negated[code] if view == "flip_down" else code for code in by_value.values()]
        for pair in itertools.product(up_codes, down_codes):
            assert packer.replay(pair) == 1
        for tail in up_codes:
            assert packer.replay((tail,)) == 1
        misplaced = packer.encode((up[0],)) + packer.encode((up[0], down[0]))
        try:
            packer.decode(misplaced)
        except ValueError as error:
            assert str(error) == "absent-down marker before row end"
        else:
            raise AssertionError("an absent-down marker was accepted before row end")
        result[view] = {"raw_pairs": len(up_codes) * len(down_codes), "raw_tails": len(up_codes),
                        "misplaced_marker_rejected": True}
    return result


def compare_panels(messages, supports, maps):
    stats = {view: {"packed_bytes": 0, "projected_codes": 0, "tail_markers": 0}
             for view in COMBINED_VIEWS}
    displays = {view: {"rows": 0, "ambiguous_rows": 0, "first_ambiguity": None}
                for view in source.PINNED_VIEWS}
    packers = {view: OrientedPacker(supports[view]["up"], supports[view]["down"]) for view in COMBINED_VIEWS}
    for name in core.corpus.NAMES:
        panel = core.panel_name(name)
        projected = source.project_views(messages[name]["rows"], *maps)
        for view, packer in packers.items():
            for row in projected["restored", view]:
                assert all(token.direction == ("down" if index % 2 else "up") for index, token in enumerate(row))
                codes = tuple(token.value for token in row)
                stats[view]["packed_bytes"] += packer.replay(codes)
                stats[view]["projected_codes"] += len(codes)
                stats[view]["tail_markers"] += len(codes) % 2
        for view, record in displays.items():
            for row_pair, row in enumerate(projected["pinned", view]):
                allowed = [supports[view][token.direction] for token in row]
                codes = tuple(token.value for token in row)
                alternatives = constrained_parses(formats.hex_display(codes), allowed)
                assert codes in alternatives
                record["rows"] += 1
                if len(alternatives) > 1:
                    record["ambiguous_rows"] += 1
                    if record["first_ambiguity"] is None:
                        record["first_ambiguity"] = {"panel": panel, "row_pair": row_pair,
                                                     "original": codes, "decodings": alternatives}
    return stats, displays


def main():
    start = time.perf_counter()
    maps = (*core.read_source_tables(), core.integer_ray_codes())
    by_value, bounded, missing, supports, negated = domain_tables(maps)
    assert constrained_parses("10102", [{16}, {1}, {0}, {2}]) == [(16, 1, 0, 2)]
    abstract = abstract_replay(by_value, supports, negated)
    messages = core.corpus.load()
    observed = {value for message in messages.values() for value in message["values"]}
    assert observed == set(DOMAIN), "the candidate domain differs from corpus support"
    packed, displays = compare_panels(messages, supports, maps)
    receipt = {"canonical_labels": len(observed), "missing_rays_and_full_preimages": missing,
               "unflipped_domain_fibers": bounded, "orientation_supports": supports,
               "abstract_controls": abstract, "packed_panels": packed, "conditioned_legacy_displays": displays,
               "runtime_seconds": round(time.perf_counter() - start, 6)}
    (core.RESULTS / "domain.json").write_text(json.dumps(receipt, indent=2) + "\n", encoding="utf-8")
    print("Missing rays and full preimages:", missing)
    print("Unflipped ray preimage counts:", sorted(len(labels) for labels in bounded.values() if labels))
    print("Archive packing:", packed)
    print("Conditioned ambiguous displays:", {view: record["ambiguous_rows"] for view, record in displays.items()})
    print("Domain-specific replay passed in", receipt["runtime_seconds"], "seconds")


if __name__ == "__main__":
    main()
