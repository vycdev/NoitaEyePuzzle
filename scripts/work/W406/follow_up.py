"""Replay the primary comparisons and run the two fixed diagnostic extensions."""

import json
import re
from itertools import combinations, permutations, product
from time import perf_counter

from audit import differences, inverse5, triangles
from replay import (
    BASE5, ORDER, RECEIPTS, deletion_paths, quote_bytes, render_menu, replay_discrepancies,
    replays, source_data, verify_primary,
)

SCOPES = ("raw", "drop_index_0", "drop_index_1", "drop_both")
OCTAL_ESCAPE = re.compile(rb"\\(?:\\|[0-7]{1,3})")
CONTROL_BYTES = bytes((*range(32), 127))


def two_deletions(longer, shorter):
    if len(longer) != len(shorter) + 2:
        return []
    return [
        (i, j)
        for i, j in combinations(range(len(longer)), 2)
        if longer[:i] + longer[i + 1:j] + longer[j + 1:] == shorter
    ]


def two_deletion_audit(quote, canonical, controls, physical):
    packets = {"canonical": canonical, **{key: menu for key, (menu, _) in controls.items()}}
    eligible = 0
    matches = []
    for setting, menu in packets.items():
        for key, carrier in menu.items():
            if abs(len(carrier) - len(quote)) != 2:
                continue
            eligible += 1
            longer, shorter = sorted((quote, carrier), key=len, reverse=True)
            pairs = two_deletions(longer, shorter)
            assert pairs == deletion_paths(longer, shorter)
            for pair in pairs:
                match = {
                    "setting": setting,
                    "carrier": key,
                    "deleted_from": "carrier" if len(carrier) == len(longer) else "quote",
                    "offsets": pair,
                    "bytes": bytes(longer[i] for i in pair).decode("latin-1"),
                }
                if setting == "canonical" and match["deleted_from"] == "carrier":
                    label, scope = key.split("/")
                    layout = triangles([list(map(int, row)) for row in physical[label]])
                    deleted = [layout[i + (scope == "body")] for i in pair]
                    assert all(t["value"] + 32 == longer[i] for i, t in zip(pair, deleted))
                    match["deleted_triangles"] = deleted
                matches.append(match)
    canonical_matches = [m for m in matches if m["setting"] == "canonical"]
    predicted = (
        len(canonical_matches) == 1
        and canonical_matches[0]["deleted_from"] == "carrier"
        and canonical_matches[0]["offsets"][1] == canonical_matches[0]["offsets"][0] + 1
        and quote[:canonical_matches[0]["offsets"][0]].endswith(b"AQI")
    )
    return {
        "carrier_comparisons": sum(map(len, packets.values())),
        "comparisons_eligible_by_length": eligible,
        "matches": matches,
        "prior_two_omission_prediction_holds": predicted,
    }


def tail_order_audit(quote, carrier):
    trials = 0
    passes = []
    for i, j in combinations(range(61, len(carrier)), 2):
        if carrier[i] == carrier[j]:
            continue
        trial = bytearray(carrier)
        trial[i], trial[j] = trial[j], trial[i]
        pairs = two_deletions(trial, quote)
        assert pairs == deletion_paths(trial, quote)
        trials += 1
        if pairs:
            passes.append({"swapped_offsets": [i, j], "deletion_witnesses": pairs})
    return {"tail_start": 61, "unequal_byte_transpositions": trials, "passing_controls": passes}


def verify_synthetic_deletions():
    words = [bytes(digits) for size in range(5) for digits in product(b"ab", repeat=size)]
    one_trials = one_positive = one_with_ties = two_trials = 0
    covered = set()
    for longer, shorter in product(words, repeat=2):
        delta = len(longer) - len(shorter)
        if delta == 1:
            for a, b in ((longer, shorter), (shorter, longer)):
                independent = replay_discrepancies(a, b)
                assert independent == differences(a, b)
                witnesses = independent["exact_single_deletion_witnesses"]
                one_trials += 1
                one_positive += bool(witnesses)
                one_with_ties += len(witnesses) > 1
                for w in witnesses:
                    where = w["offset"]
                    if len(longer) > 2:
                        covered.add("beginning" if where == 0 else
                                    "end" if where == len(longer) - 1 else "interior")
        if delta == 2:
            assert two_deletions(longer, shorter) == deletion_paths(longer, shorter)
            two_trials += 1
    assert covered == {"beginning", "interior", "end"} and one_with_ties
    return {"single_edit_comparisons": one_trials, "single_edit_positive": one_positive,
            "single_edit_ambiguous": one_with_ties, "two_edit_comparisons": two_trials}


def census_match(subset, settings, numbering=None):
    match = {"panels": subset, "scopes": [SCOPES[i] for i in settings]}
    if numbering is not None:
        match["direction_to_reported_slot"] = numbering
    return match


def census_menu(physical, wire, census):
    reported, reported_sizes = census["reported_raw"], sorted(census["reported_sizes"])
    sorted_report = sorted(reported)
    menu = {}
    sizes = {}
    for name in ORDER:
        raw = census["panels"][name]["json"]["raw"]
        rows = physical[name]
        first_pair = triangles([list(map(int, row)) for row in rows])[:2]
        first, second = [t["digits"] for t in first_pair]
        assert tuple(first) == inverse5(wire[name][0])
        assert tuple(second) == inverse5(wire[name][1])
        menu[name] = [
            [raw[d] - digits.count(d) for d in range(5)]
            for digits in ([], first, second, first + second)
        ]
        sizes[name] = [sum(counts) for counts in menu[name]]

    configurations = total_compatible = 0
    vector_matches, size_matches, joint = [], [], []
    for subset in combinations(ORDER, 5):
        for settings in product(range(4), repeat=5):
            configurations += 1
            named = list(zip(subset, settings))
            panel_sizes = [sizes[n][s] for n, s in named]
            if sum(panel_sizes) != sum(reported):
                continue
            total_compatible += 1
            size_pass = sorted(panel_sizes) == reported_sizes
            if size_pass:
                size_matches.append(census_match(subset, settings))
            total = [sum(ds) for ds in zip(*(menu[n][s] for n, s in named))]
            if sorted(total) == sorted_report:
                numbering = [reported.index(count) for count in total]
                match = census_match(subset, settings, numbering)
                vector_matches.append(match)
                if size_pass:
                    joint.append(match)
    return {
        "configurations": configurations,
        "numberings_per_configuration": 120,
        "conceptual_settings": configurations * 120,
        "total_compatible": total_compatible,
        "vector_matches": vector_matches,
        "size_matches": size_matches,
        "joint_matches": joint,
    }


def replay_census_menu(wire, census, counts):
    """Generate only total-compatible trims, then look up all numberings explicitly."""
    reported = census["reported_raw"]
    expected_sizes = sorted(census["reported_sizes"])
    numbering = {
        tuple(reported[i] for i in labels): list(labels) for labels in permutations(range(5))
    }
    assert len(numbering) == counts["numberings_per_configuration"] == 120
    patterns = {}
    raw_sizes = {}
    for name, sequence in wire.items():
        raw_sizes[name] = 3 * len(sequence)
        for trim in range(4):
            retained = "".join(BASE5[v] for i, v in enumerate(sequence) if not (trim & (1 << i)))
            patterns[name, trim] = [retained.count(digit) for digit in "01234"]

    total_compatible = 0
    vector_matches, size_matches, joint = [], [], []
    for subset in combinations(ORDER, 5):
        raw_total = sum(raw_sizes[n] for n in subset)
        excess_trigrams, rest = divmod(raw_total - sum(reported), 3)
        if rest or not 0 <= excess_trigrams <= 10:
            continue
        for removals in combinations(range(10), excess_trigrams):
            total_compatible += 1
            settings = [0] * 5
            for index in removals:
                panel, position = divmod(index, 2)
                settings[panel] |= 1 << position
            size_pass = sorted(raw_sizes[n] - 3 * ((s & 1) + (s >> 1))
                               for n, s in zip(subset, settings)) == expected_sizes
            if size_pass:
                size_matches.append(census_match(subset, settings))
            total = tuple(map(sum, zip(*(patterns[n, s] for n, s in zip(subset, settings)))))
            if total in numbering:
                match = census_match(subset, settings, numbering[total])
                vector_matches.append(match)
                if size_pass:
                    joint.append(match)
    assert total_compatible == counts["total_compatible"]
    for key, matches in (("vector_matches", vector_matches), ("size_matches", size_matches),
                         ("joint_matches", joint)):
        assert sorted(matches, key=str) == sorted(counts[key], key=str)


def escape_from_token(token):
    if token == b"\\":
        return token
    number = int(token, 8)
    if number > 255:
        return b"\\" + token
    return bytes([number])


def scan_escapes(data):
    out = bytearray()
    i = 0
    while i < len(data):
        byte = data[i]
        if byte == 92 and i + 1 < len(data):
            following = data[i + 1]
            if following == 92:
                out.append(92)
                i += 2
                continue
            start = i + 1
            end = start
            value = 0
            while end < min(start + 3, len(data)) and 48 <= data[end] <= 55:
                value = 8 * value + data[end] - 48
                end += 1
            if end > start:
                out.extend([value] if value < 256 else data[i:end])
                i = end
                continue
        out.append(byte)
        i += 1
    return bytes(out)


def transport_outputs(carrier):
    escaped = OCTAL_ESCAPE.sub(lambda match: escape_from_token(match[0][1:]), carrier)
    scanner = scan_escapes(carrier)
    assert escaped == scanner
    stripped = carrier.translate(None, CONTROL_BYTES)
    unescaped_stripped = escaped.translate(None, CONTROL_BYTES)
    assert stripped == bytes(b for b in carrier if b >= 32 and b != 127)
    assert unescaped_stripped == bytes(b for b in scanner if b >= 32 and b != 127)
    return {"identity": carrier, "strip_c0_del": stripped, "octal": escaped,
            "octal_and_strip_c0_del": unescaped_stripped}


def transport_audit(quote, canonical, controls):
    synthetic = [
        (b"\\5:", b"\x05:", b":"),
        (b"\\040:", b" :", b" :"),
        (b"\\\\5:", b"\\5:", b"\\5:"),
        (b"\\8:", b"\\8:", b"\\8:"),
        (b"\\0005", b"\x005", b"5"),
        (b"\\400", b"\\400", b"\\400"),
    ]
    for data, escaped, stripped in synthetic:
        output = transport_outputs(data)
        assert output["octal"] == escaped
        assert output["octal_and_strip_c0_del"] == stripped
    packets = {"canonical": canonical, **{key: menu for key, (menu, _) in controls.items()}}
    matches = []
    comparisons = 0
    for arm, menu in packets.items():
        for key, carrier in menu.items():
            outputs = transport_outputs(carrier)
            for setting, data in outputs.items():
                comparisons += 1
                if data != quote:
                    continue
                matches.append({
                    "carrier_menu": arm, "carrier": key, "transport": setting,
                    "escape_events": [
                        {"offset": m.start(), "before_hex": m[0].hex(),
                         "after_hex": escape_from_token(m[0][1:]).hex()}
                        for m in OCTAL_ESCAPE.finditer(carrier)
                    ],
                    "stripped_after_escape": [
                        {"offset": i, "byte": value}
                        for i, value in enumerate(outputs["octal"])
                        if value in CONTROL_BYTES
                    ],
                })
    return {"comparisons": comparisons, "synthetic_cases": len(synthetic), "matches": matches}


def main():
    started = perf_counter()
    primary = json.loads((RECEIPTS / "audit.json").read_bytes())
    quote = quote_bytes()
    physical, wire = source_data()
    canonical = render_menu(wire)
    controls = {key: (menu, values) for key, menu, values in replays(physical, wire)}
    verify_primary(quote, physical, wire, canonical, controls, primary)
    synthetic = verify_synthetic_deletions()
    alignment = two_deletion_audit(quote, canonical, controls, physical)
    tail = tail_order_audit(quote, canonical["east1/raw"])
    census = census_menu(physical, wire, primary["census"])
    replay_census_menu(wire, primary["census"], census)
    transport = transport_audit(quote, canonical, controls)
    result = {
        "primary_replay": {"carriers": len(canonical), "controls": len(controls),
                           "trigrams": sum(map(len, wire.values())),
                           "pupils": 3 * sum(map(len, wire.values()))},
        "synthetic_edit_controls": synthetic,
        "two_deletion_audit": alignment,
        "tail_order_audit": tail,
        "census_scope_audit": census,
        "text_transport_audit": transport,
        "elapsed_seconds": perf_counter() - started,
    }
    (RECEIPTS / "follow_up.json").write_text(json.dumps(result, indent=2) + "\n", encoding="ascii")
    print(json.dumps({key: result[key] for key in ("primary_replay", "elapsed_seconds")}, indent=2))


if __name__ == "__main__":
    main()
