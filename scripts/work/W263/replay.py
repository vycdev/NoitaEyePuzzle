"""Independently replay W263 using physical rows and pairwise equalities."""

from __future__ import annotations

import csv
import json
from collections import Counter
from itertools import groupby, permutations, product
from time import perf_counter

from scripts import corpus


ROOT = corpus.ROOT
OUT = ROOT / "results/work/W263"
PANELS = dict(zip("E1 W1 E2 W2 E3 W3 E4 W4 E5".split(), corpus.NAMES))
ALPHABET = "ABCDEFGHIJKLMNOPQRSTUVWXYZÅÄÖ "


def signature(tokens):
    ranks = {}
    return tuple(ranks.setdefault(token, len(ranks)) for token in tokens)


def decode_text(words, spacing, chart):
    if spacing == "compact":
        text = "".join(words)
    else:
        text = " ".join(words)
    return tuple((character, int(chart == "tagged" and index > 0))
                 for character, run in groupby(text) for index, _ in enumerate(run))


def first_inequality(symbols, glyphs):
    if len(symbols) != len(glyphs):
        raise ValueError("Mismatched tape lengths")
    for j, (symbol, glyph) in enumerate(zip(symbols, glyphs)):
        for i in range(j):
            if (symbols[i] == symbol) != (glyphs[i] == glyph):
                return i, j
    return None


def independent_menu(atlas, bodies, lines):
    for passage, legs in atlas.items():
        for labels in permutations("ABC", 2):
            for spacing, shift in product(("compact", "spaced"), range(4)):
                for chart in ("tagged", "stationary"):
                    coordinates, symbols, glyphs, sizes = [], [], [], []
                    for label, (body, start, end) in zip(labels, legs):
                        tape = decode_text(lines[label], spacing, chart)
                        first = start + shift
                        if first + len(tape) > end:
                            break
                        sizes.append(len(tape))
                        coordinates.extend((body, index) for index in range(first, first + len(tape)))
                        symbols.extend(tape)
                        glyphs.extend(bodies[body][first:first + len(tape)])
                    key = (passage, "".join(labels), spacing, shift, chart)
                    if len(sizes) < 2:
                        yield key, [], [], [], 0
                    else:
                        yield key, coordinates, symbols, glyphs, sizes[0] + sizes[1] // 2


def classify(symbols, glyphs, split, find_conflict=True):
    if not symbols:
        return "length", 0, None, 0, 0
    if find_conflict:
        mismatch = first_inequality(symbols, glyphs)
        if mismatch is not None:
            return "conflict", 0, mismatch, 0, 0
    elif signature(symbols) != signature(glyphs):
        return "conflict", 0, None, 0, 0
    training = dict(zip(symbols[:split], glyphs[:split]))
    predicted = [(symbol, training[symbol]) for symbol in symbols[split:] if symbol in training]
    observed = [glyphs[i] for i in range(split, len(glyphs)) if symbols[i] in training]
    if [glyph for _, glyph in predicted] != observed:
        raise ValueError("Prediction differs in exact fit")
    bindings = len(set(predicted))
    if len(predicted) >= 4 and bindings >= 2:
        return "hit", len(predicted), None, len(predicted), bindings
    return "fit_below_transfer", 0, None, len(predicted), bindings


def load_atlas():
    atlas = {}
    path = ROOT / "notes/EYE_PASSAGE_CONTEXT_ATLAS_20261029.md"
    for row in path.read_text(encoding="utf-8").splitlines():
        if not row.startswith("| P"):
            continue
        fields = [cell.strip() for cell in row.strip("|").split("|")]
        if not fields[0][1:].isdigit() or len(fields) != 9 or " / " not in fields[1]:
            continue
        legs = []
        for side in fields[1].split(" / "):
            name, bounds = side.split()
            begin, end = map(int, bounds[1:-1].split(","))
            legs.append((name, begin, end))
        atlas[fields[0]] = legs
    if tuple(atlas) != tuple(f"P{i:02}" for i in range(1, 19)):
        raise ValueError("Incomplete atlas")
    return atlas


def physical_bodies():
    data = corpus.load()
    trigrams = {key: corpus.triangles(data[key]["rows"]) for key in corpus.NAMES}
    raw_ids = set()
    with (ROOT / "data/derived/trigrams.csv").open(encoding="utf-8", newline="") as handle:
        for row in csv.DictReader(handle):
            key, index = row["message"], int(row["index"])
            item = trigrams[key][index]
            if (key, index) in raw_ids or (str(item["row_pair"]), item["type"],
                                           "".join(map(str, item["digits"])), str(item["value"])) != (
                    row["row_pair"], row["type"], row["digits_base5"], row["value"]):
                raise ValueError(f"Physical and CSV rows disagree at {key}/{index}")
            raw_ids.add((key, index))
    if len(raw_ids) != sum(map(len, trigrams.values())):
        raise ValueError("Physical/CSV replay omits a glyph")
    for key, items in trigrams.items():
        if [item["value"] for item in items] != data[key]["values"]:
            raise ValueError(f"Physical and embedded JSON values disagree in {key}")
    return {body: [item["value"] for item in trigrams[key][1:]] for body, key in PANELS.items()}, len(raw_ids)


def check_atlas(atlas, bodies):
    literal_equalities = {}
    for passage, legs in atlas.items():
        left, right = (bodies[body][start:end] for body, start, end in legs)
        if first_inequality(left, right) is not None:
            raise ValueError(f"Core equality relations differ in {passage}")
        literal_equalities[passage] = sum(a == b for a, b in zip(left, right))
    return literal_equalities


def replay_controls(rows, lines, atlas):
    cohort, mutations = Counter(), Counter()
    for row in rows:
        passage, labels, spacing, offset = row["cell"]
        chart = {(character, tag): glyph for character, tag, glyph in row["chart"]}
        if (set(chart) != set(product(ALPHABET, range(2))) or len(set(chart.values())) != len(chart)
                or not all(0 <= glyph < 83 for glyph in chart.values())):
            raise ValueError("Synthetic chart must be complete and injective")
        first, second = [decode_text(lines[label], spacing, "tagged") for label in labels]
        symbols = first + second
        glyphs = row["glyphs"]
        split = len(first) + len(second) // 2
        drawn = [item for buffer, part in zip(row["buffers"], (first, second))
                 for item in buffer[offset:offset + len(part)]]
        if list(map(chart.__getitem__, symbols)) != glyphs or drawn != glyphs:
            raise ValueError("Synthetic control failed re-encoding or extraction")
        for buffer, (_, start, stop) in zip(row["buffers"], atlas[passage]):
            if len(buffer) != stop - start or not all(0 <= glyph < 83 for glyph in buffer):
                raise ValueError("Synthetic buffer has wrong geometry or glyph range")
        state, _, _, predicted, bindings = classify(symbols, glyphs, split)
        if (state, predicted, bindings) != ("hit", row["predicted"], row["bindings"]):
            raise ValueError("Control transfer did not replay")
        site = next(i for i in range(split, len(symbols)) if symbols[i] in symbols[:split])
        altered = row["mutated_glyph"]
        if site != row["mutated_site"] or altered == glyphs[site]:
            raise ValueError("Wrong mutation site or glyph")
        damaged = glyphs[:site] + [altered] + glyphs[site + 1:]
        if first_inequality(symbols, damaged) != tuple(row["conflict"]) or row["conflict"][1] != site:
            raise ValueError("Mutated control witness differs")
        if altered in chart.values() and altered not in glyphs[:split]:
            raise ValueError("In-chart mutation did not use a trained glyph")
        mutations["trained_collision" if altered in chart.values() else "unbound_glyph"] += 1
        cohort[labels, offset] += 1
    if cohort != dict.fromkeys(product(map("".join, permutations("ABC", 2)), range(4)), 1):
        raise ValueError("Missing or duplicate qualification cell")
    if mutations != {"trained_collision": 12, "unbound_glyph": 12}:
        raise ValueError("Wrong mutation cohort balance")
    return mutations


def verify_decoy(draw, lines):
    for label, original in lines.items():
        words = draw[label]
        if list(map(Counter, original)) != list(map(Counter, words)):
            raise ValueError("Decoy word lengths, boundaries or multisets differ")
        for spacing in ("compact", "spaced"):
            old, new = (decode_text(text, spacing, "tagged") for text in (original, words))
            if [tag for _, tag in old] != [tag for _, tag in new]:
                raise ValueError("Decoy changed double positions")


def main():
    begin = perf_counter()
    result = json.loads((OUT / "SCREEN.json").read_text(encoding="utf-8"))
    controls = json.loads((OUT / "CONTROLS.json").read_text(encoding="utf-8"))
    atlas, (bodies, raw_count) = load_atlas(), physical_bodies()
    equalities = check_atlas(atlas, bodies)
    book = (ROOT / "data/reference_texts/kalevala_finnish_pg7000.txt").read_text(encoding="utf-8").splitlines()
    lines = {label: book[i - 1].strip().rstrip(",").upper().split()
             for label, i in zip("ABC", (13154, 13156, 13162))}
    if lines != result["summary"]["lines"]:
        raise ValueError("Printed words differ in the replay")
    stored = {tuple(row["cell"]): row for row in result["rows"]}
    if len(stored) != len(result["rows"]):
        raise ValueError("Duplicate Eye row")

    counts = {chart: Counter() for chart in ("tagged", "stationary")}
    origins = {chart: Counter() for chart in ("tagged", "stationary")}
    for key, coordinates, symbols, glyphs, split in independent_menu(atlas, bodies, lines):
        row = stored.pop(key)
        state, score, conflict, predicted, bindings = classify(symbols, glyphs, split)
        if row["status"] != state or row["score"] != score:
            raise ValueError(f"Eye classification differs for {key}")
        if conflict:
            evidence = [[*coordinates[i], *symbols[i], glyphs[i]] for i in conflict]
            if list(conflict) != row["flat_indices"] or evidence != row["first_conflict"]:
                raise ValueError(f"First Eye contradiction differs for {key}")
            earlier, later = conflict
            same_leg = coordinates[earlier][0] == coordinates[later][0]
            direction = "same_token_unequal_glyph" if symbols[earlier] == symbols[later] else "distinct_token_equal_glyph"
            origins[key[-1]][f"{'within_leg' if same_leg else 'across_legs'}/{direction}"] += 1
        if state.startswith("fit") or state == "hit":
            if (row["glyphs"], row["predicted"], row["bindings"]) != (glyphs, predicted, bindings):
                raise ValueError(f"Exact fit evidence differs for {key}")
        if score:
            expected_tail = (1 + sum(decoy["maximum"] >= score for decoy in controls["decoys"])) / 200
            if row["tail"] != expected_tail:
                raise ValueError(f"Eye tail differs for {key}")
        counts[key[-1]][state] += 1
    if stored or counts != result["summary"]["eye_counts"]:
        raise ValueError("Eye row count differs in replay")

    mutations = replay_controls(controls["supplied_and_mutated"], lines, atlas)
    maxima = Counter()
    for decoy in controls["decoys"]:
        verify_decoy(decoy["lines"], lines)
        decoy_counts = {chart: Counter() for chart in counts}
        maximum = 0
        for key, _, symbols, glyphs, split in independent_menu(atlas, bodies, decoy["lines"]):
            state, score, *_ = classify(symbols, glyphs, split, find_conflict=False)
            decoy_counts[key[-1]][state] += 1
            maximum = max(maximum, score)
        if maximum != decoy["maximum"] or decoy_counts != decoy["counts"]:
            raise ValueError("Decoy maximum or classification differs in replay")
        maxima[maximum] += 1
    if sum(maxima.values()) != 199:
        raise ValueError("Wrong number of decoys")

    audit = {"eye_raw_trigrams": raw_count, "eye_body_trigrams": sum(map(len, bodies.values())),
             "atlas_literal_equalities": equalities, "eye_counts": counts,
             "first_conflict_categories": origins, "control_pairs_replayed": len(controls["supplied_and_mutated"]),
             "control_mutations": mutations, "decoy_maxima": maxima, "wall_seconds": perf_counter() - begin}
    (OUT / "REPLAY.json").write_text(json.dumps(audit, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(audit, indent=2))


if __name__ == "__main__":
    main()
