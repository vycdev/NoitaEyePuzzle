"""Key-independent glyph support certificates for packed W279 arithmetic."""

import hashlib
import json
import random
import time
import unicodedata
from collections import Counter
from itertools import combinations, product

import row_pairs
import trial

BODY_LENGTHS = (98, 102, 117, 101, 136, 123, 118, 119, 113)
PALETTES = {
    "P30": trial.HEAD,
    "P52": trial.HEAD + "0123456789.,!?;:-'\"()/",
    "P67": trial.HEAD + "0123456789.,!?;:-'\"()/abcdefghijklmno",
}
SOURCES = (
    ("EN", "data/reference_texts/kalevala_english_pg5186.txt", "In primeval times, a maiden,"),
    ("FI", "data/reference_texts/kalevala_finnish_pg7000.txt", "Mieleni minun tekevi,"),
)
TYPOGRAPHY = str.maketrans("‘’“”–—", "''\"\"--")
FRAMINGS = [(scope, width, endian) for scope in ("body", "row_pair")
            for width, endian, _ in row_pairs.MENU]
LITERALS = [("body", *setting) for setting in trial.MENU] + [
    ("row_pair", *setting) for setting in row_pairs.MENU
]
SEED = 20261203281
RECEIPT = trial.RECEIPT.with_name("palette_bounds.json")


def reachable_image(base, width, palette, offset, carry=True):
    """Reachable rank digits for each significance from low to high."""
    sign = -1 if offset < 0 else 1
    magnitude = abs(offset)
    loan = {0}
    columns = []
    for _ in range(width):
        magnitude, digit = divmod(magnitude, base)
        reachable = {divmod(rank + sign * digit + previous, base)
                     for rank in palette for previous in loan}
        columns.append({value for _, value in reachable})
        loan = {new for new, _ in reachable} if carry else {0}
    return columns


def endpoint_image(base, width, palette, offset, carry=True):
    columns = []
    for place in range(width):
        power = base ** place
        if carry:
            copies = (power - 1) // (base - 1)
            low = (offset + min(palette) * copies) // power
            high = (offset + max(palette) * copies) // power
            assert 0 <= high - low <= 1
            shifts = range(low, high + 1)
        else:
            amount = abs(offset) // power % base
            shifts = (-amount if offset < 0 else amount,)
        columns.append({(rank + shift) % base for rank in palette for shift in shifts})
    return columns


def enumerated_image(base, width, palette, offset):
    columns = [set() for _ in range(width)]
    powers = [base ** place for place in range(width)]
    for digits in product(palette, repeat=width):
        encrypted = (sum(rank * power for rank, power in zip(digits, powers)) + offset) % (base ** width)
        for column, power in zip(columns, powers):
            column.add(encrypted // power % base)
    return columns


def qualify_images():
    cases = 0
    for base, max_width in ((3, 4), (5, 3)):
        for size in range(1, base + 1):
            for palette in combinations(range(base), size):
                for width in range(1, max_width + 1):
                    modulus = base ** width
                    for offset in range(-modulus, modulus):
                        image = enumerated_image(base, width, palette, offset)
                        assert reachable_image(base, width, palette, offset) == image
                        assert endpoint_image(base, width, palette, offset) == image
                        cases += 1
    assert int("0452"[::-1]) - 111 == 2429
    assert int("".join(str((int(digit) - int(mask)) % 10)
                       for digit, mask in zip("2540", "0111"))) == 2439
    return cases


def encode_offset(plain, spans, width, endian, offset, chart, carry=True):
    encoded = []
    for start, end in spans:
        for block_start in range(start, end, width):
            block = plain[block_start:min(block_start + width, end)]
            if carry:
                order = block if endian == "big" else block[::-1]
                number = sum(rank * 83 ** j for j, rank in enumerate(reversed(order)))
                digits = trial.unpack((number + offset) % (83 ** len(block)), len(block), endian)
            else:
                assert offset == 111
                digits = trial.transform(block, endian, "digitwise", 1)
            encoded.extend(chart[digit] for digit in digits)
    return encoded


def by_significance(values, spans, width, endian):
    counts = [Counter() for _ in range(width)]
    for section in row_pairs.block_slices(spans, width):
        block = values[section]
        order = reversed(block) if endian == "big" else block
        for counter, value in zip(counts, order):
            counter[value] += 1
    assert sum(sum(counter.values()) for counter in counts) == len(values)
    return counts


def by_position(values, spans, width, endian):
    """Second framing traversal, assigning every position directly to a place."""
    counts = [Counter() for _ in range(width)]
    for start, end in spans:
        for pos in range(start, end):
            block, offset = divmod(pos - start, width)
            length = min(width, end - (start + block * width))
            place = length - offset - 1 if endian == "big" else offset
            counts[place][values[pos]] += 1
    return counts


def pooled(histograms):
    merged = []
    for columns in zip(*histograms):
        counter = Counter()
        for column in columns:
            counter.update(column)
        merged.append(counter)
    return merged


def capacities(palette, width):
    augmented = palette | {(rank + 1) % 83 for rank in palette}
    return [len(palette)] + [len(augmented)] * (width - 1)


def frequency_floor(counts, limits):
    floor_by_place = []
    for column, cap in zip(counts, limits):
        floor = sum(column.values()) - sum(amount for _, amount in column.most_common(cap))
        independently = sum(max(0, sum(n >= level for n in column.values()) - cap)
                            for level in range(1, max(column.values(), default=0) + 1))
        assert floor == independently
        floor_by_place.append(floor)
    return floor_by_place


def normalized_packets(text, start_line, palette):
    start = text.index(start_line)
    end = text.index("*** END OF THE PROJECT GUTENBERG EBOOK", start)
    clean = unicodedata.normalize("NFC", text[start:end]).upper().translate(TYPOGRAPHY)
    clean = " ".join(clean.split())
    ranks = [trial.ALPHABET.index(char) for char in clean if char in palette]
    packet_size = sum(BODY_LENGTHS)
    assert len(ranks) >= 12 * packet_size
    for index in range(12):
        start = index * packet_size
        yield {name: ranks[start + a:start + b]
               for name, (a, b) in zip(trial.NAMES, row_pairs.ranges(BODY_LENGTHS))}


def packet_statistics(bodies):
    support = len({v for body in bodies for v in body})
    doubles = sum(a == b for body in bodies for a, b in zip(body, body[1:]))
    return [support, doubles]


def check_corpora(spans, rank_palettes):
    records = []
    source_hashes = {}
    chart = list(range(83))
    for lang, path, start_line in SOURCES:
        content = (trial.ROOT / path).read_bytes()
        source_hashes[path] = hashlib.sha256(content).hexdigest()
        text = content.decode("utf-8-sig")
        for palette_name in ("P30", "P52"):
            palette = rank_palettes[palette_name]
            controls = []
            for packet in normalized_packets(text, start_line, PALETTES[palette_name]):
                settings = []
                for scope, width, endian, mode in LITERALS:
                    offset = -trial.direction(mode) * 111
                    carry = mode != "digitwise"
                    image = reachable_image(83, width, palette, offset, carry)
                    columns = []
                    ciphertext = []
                    for name, ranks in packet.items():
                        framing = spans[scope][name]
                        body = encode_offset(ranks, framing, width, endian, offset, chart, carry)
                        ciphertext.append(body)
                        columns.append(by_significance(body, framing, width, endian))
                    counts = pooled(columns)
                    assert all(column.keys() <= allowed for column, allowed in zip(counts, image))
                    assert sum(frequency_floor(counts, capacities(palette, width))) == 0
                    settings.append(packet_statistics(ciphertext))
                controls.append({"zero_offset": packet_statistics(list(packet.values())),
                                 "shifts_in_menu_order": settings})
            records.append({"language": lang, "palette": palette_name, "packets": controls})
    return source_hashes, records


def check_random_controls(spans, rank_palettes):
    rng = random.Random(SEED)
    cases = injections = 0
    for palette in rank_palettes.values():
        for _ in range(12):
            packet = {name: rng.choices(sorted(palette), k=length)
                      for name, length in zip(trial.NAMES, BODY_LENGTHS)}
            chart = list(range(83))
            rng.shuffle(chart)
            offsets = {width: rng.randint(-83 ** width, 83 ** width) for width in (2, 3, 4)}
            for scope, width, endian in FRAMINGS:
                columns = []
                for name, ranks in packet.items():
                    framing = spans[scope][name]
                    body = encode_offset(ranks, framing, width, endian, offsets[width], chart)
                    columns.append(by_significance(body, framing, width, endian))
                assert sum(frequency_floor(pooled(columns), capacities(palette, width))) == 0
                cases += 1
        for width in (2, 3, 4):
            columns = [Counter(range(83)) for _ in range(width)]
            limits = capacities(palette, width)
            assert frequency_floor(columns, limits) == [83 - cap for cap in limits]
            injections += width
    return cases, injections


def literal_bounds(eye_counts, rank_palettes):
    receipts = []
    for scope, width, endian, mode in LITERALS:
        offset = -trial.direction(mode) * 111
        carry = mode != "digitwise"
        counts = pooled(eye_counts[scope, width, endian].values())
        seen = [len(c) for c in counts] + [len(set().union(*counts))]
        by_palette = {}
        for name, palette in rank_palettes.items():
            image = reachable_image(83, width, palette, offset, carry)
            assert image == endpoint_image(83, width, palette, offset, carry)
            allowed = [len(column) for column in image] + [len(set().union(*image))]
            by_palette[name] = {"image_sizes_then_union": allowed,
                                "support_deficit": [max(0, a - b) for a, b in zip(seen, allowed)]}
        receipts.append({"setting": (scope, width, endian, mode),
                         "eye_support_sizes_then_union": seen, "palettes": by_palette})
    return receipts


def general_bounds(eye_counts, rank_palettes):
    receipts = []
    for framing, panels in eye_counts.items():
        _, width, _ = framing
        pairs = {f"{a}+{b}": pooled((panels[a], panels[b])) for a, b in combinations(panels, 2)}
        packet = pooled(panels.values())
        by_palette = {}
        for name, palette in rank_palettes.items():
            limits = capacities(palette, width)
            by_palette[name] = {
                "capacity_by_place": limits,
                "packet_floor_by_place": frequency_floor(packet, limits),
                "body_floor": {body: sum(frequency_floor(counts, limits)) for body, counts in panels.items()},
                "pair_floor": {pair: sum(frequency_floor(counts, limits)) for pair, counts in pairs.items()},
            }
        receipts.append({"framing": framing, "palettes": by_palette})
    return receipts


def main():
    start = time.perf_counter()
    tiny_cases = qualify_images()
    rank_palettes = {name: {trial.ALPHABET.index(char) for char in chars}
                     for name, chars in PALETTES.items()}
    assert all(len(palette) == int(name[1:]) for name, palette in rank_palettes.items())
    baseline = json.loads(row_pairs.RECEIPT.read_bytes())
    spans = {
        "body": {name: [(0, length)] for name, length in zip(trial.NAMES, BODY_LENGTHS)},
        "row_pair": {name: [tuple(pair) for pair in ranges]
                     for name, ranges in baseline["eye_row_pair_spans"].items()},
    }
    source_hashes, corpus_controls = check_corpora(spans, rank_palettes)
    random_cases, injection_columns = check_random_controls(spans, rank_palettes)
    csv_bytes, physical_bytes = trial.CSV.read_bytes(), trial.PHYSICAL.read_bytes()
    assert baseline["input_sha256"] == {str(path.relative_to(trial.ROOT)): hashlib.sha256(data).hexdigest()
                                        for path, data in ((trial.CSV, csv_bytes), (trial.PHYSICAL, physical_bytes))}
    panels = trial.read_eye(csv_bytes, physical_bytes)
    independent_spans = row_pairs.csv_ranges(csv_bytes)
    assert independent_spans == spans["row_pair"]
    eye_counts = {}
    for scope, width, endian in FRAMINGS:
        eye_counts[scope, width, endian] = {}
        for name, panel in panels.items():
            body = panel.raw[1:]
            framing = spans[scope][name]
            counts = by_significance(body, framing, width, endian)
            assert counts == by_position(body, framing, width, endian)
            eye_counts[scope, width, endian][name] = counts
    literal = literal_bounds(eye_counts, rank_palettes)
    general = general_bounds(eye_counts, rank_palettes)
    note = trial.NOTE.read_text(encoding="utf-8")
    protocol = note.split("### Follow-up 2 — Bound the glyph inventory that prose could produce", 1)[1]
    protocol = protocol.split("\n### ", 1)[0].split("\n## Limits", 1)[0].strip()
    receipt = {"protocol_sha256": hashlib.sha256(protocol.encode("utf-8")).hexdigest(),
               "input_sha256": baseline["input_sha256"], "source_sha256": source_hashes,
               "palettes": PALETTES, "synthetic_seed": SEED, "tiny_exhaustive_cases": tiny_cases,
               "random_palette_packets_across_framings": random_cases, "injection_columns": injection_columns,
               "corpus_literal_menu": LITERALS, "corpus_controls": corpus_controls,
               "eye_literal": literal, "eye_common_offset": general,
               "runtime_seconds": time.perf_counter() - start}
    trial.write_json(RECEIPT, receipt)
    print(json.dumps({key: value for key, value in receipt.items() if key not in (
        "corpus_controls", "eye_literal", "eye_common_offset", "corpus_literal_menu"
    )}, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
