"""Reset the same W370 declarations at native row-pair boundaries."""

import csv
import random
from collections import Counter
from itertools import groupby
from time import perf_counter

import certificates
import independent
import model
import run
from corpus import NAMES, triangles

MASTER_SEED = 20261212370


def decode_segments(parts, seed, arm, glyphs):
    texts = []
    for segment in parts:
        framed = (66,) + segment
        decoded = model.decode(framed, seed, arm, glyphs)
        assert independent.read(framed, seed, arm, glyphs) == decoded
        texts.append(decoded)
    return tuple(texts)


def encode_segments(plaintext, seed, arm, glyphs):
    return tuple(independent.encode(text, seed, arm, glyphs)[1:] for text in plaintext)


def shape_lengths(counts):
    lengths = []
    for count in counts:
        cells, tail = divmod(count, 2)
        lengths.extend((3*cells + 2*tail, 3*cells + tail))
    return lengths


def qualify():
    checks = []
    sizes = {"EN": (0, 1, 4, 7, 9), "FI": (1, 3, 6, 8)}
    for seed, arm in model.MENU:
        for language, short_lengths in sizes.items():
            prose = run.PROSE[language]
            plain = tuple(prose[:k] for k in short_lengths) + (run.stress_tail(prose, seed, arm),)
            segments = encode_segments(plain, seed, arm, run.SYNTHETIC_GLYPHS)
            wire = tuple(v for group in segments for v in group)
            counts = [len(segment) for segment in segments]
            counts[0] += 2
            lengths = shape_lengths(counts)
            geometry = tuple(independent.triangle_coordinates(lengths))
            physical = independent.pack((120, 66) + wire, geometry, lengths)
            rebuilt = triangles(physical)
            assert tuple(record["value"] for record in rebuilt) == (120, 66) + wire
            assert tuple(len(list(group)) for _, group in groupby(rebuilt, lambda item: item["row_pair"])) == tuple(counts)
            assert decode_segments(segments, seed, arm, run.SYNTHETIC_GLYPHS) == plain
            assert all(set(segments[-1][lane::5]) == set(run.SYNTHETIC_GLYPHS) for lane in range(5))
            old_plain = model.decode((66,) + wire, seed, arm, run.SYNTHETIC_GLYPHS)
            assert old_plain != "".join(plain)
            checks.append({"setting": f"{seed}/{arm}", "language": language, "payload_cells": len(wire)})
    return checks


def split(packet, group_ids):
    result = []
    for body, ids in zip(packet, group_ids):
        assert len(body) == len(ids) - 1
        pairs = [(pair, body[t-1] if t > 1 else None) for t, pair in enumerate(ids)]
        result.append(tuple(tuple(value for _, value in items if value is not None)
                            for _, items in groupby(pairs, lambda x: x[0])))
    return tuple(result)


def read_segmented():
    packet, frames, glyphs, physical = run.read_eyes()
    ids_by_name = {name: [] for name in NAMES}
    with (run.DERIVED / "trigrams.csv").open(newline="", encoding="utf-8") as source:
        for row in csv.DictReader(source):
            ids = ids_by_name[row["message"]]
            assert int(row["index"]) == len(ids)
            ids.append(int(row["row_pair"]))
    csv_ids = tuple(tuple(ids_by_name[name]) for name in NAMES)
    physical_ids = tuple(tuple(triangle[0][0] // 2 for triangle in coords)
                         for _, coords, _, _ in physical)
    assert csv_ids == physical_ids
    return split(packet, csv_ids), frames, glyphs, physical


def replay(packet, glyphs, physical=None):
    result = {}
    for seed, arm in model.MENU:
        readout = []
        for i, segments in enumerate(packet):
            texts = decode_segments(segments, seed, arm, glyphs)
            reencoded = encode_segments(texts, seed, arm, glyphs)
            assert reencoded == segments
            readout.append("".join(texts))
            if physical is not None:
                values, coordinates, lengths, rows = physical[i]
                wire = (values[0], 66) + tuple(glyph for segment in reencoded for glyph in segment)
                assert independent.pack(wire, coordinates, lengths) == rows
        result[f"{seed}/{arm}"] = tuple(readout)
    return result


def segment_nulls(packet):
    rng = random.Random(MASTER_SEED)
    seen = {packet}
    for draw in range(1, 40):
        proposals = []
        for _ in range(100):
            seed = rng.getrandbits(64)
            raw, attempts = run.constrained_shuffle([row for panel in packet for row in panel], seed)
            source = iter(map(tuple, raw))
            shuffled = tuple(tuple(next(source) for _ in panel) for panel in packet)
            proposals.append({"seed": seed, "attempts": attempts})
            if shuffled not in seen and all(run.distinct_neighbors(
                (66,) + tuple(glyph for segment in panel for glyph in segment)
            ) for panel in shuffled):
                break
        else:
            raise RuntimeError(f"Row-pair null cap at draw {draw}")
        assert all(Counter(a) == Counter(b) for orig, after in zip(packet, shuffled)
                   for a, b in zip(orig, after))
        seen.add(shuffled)
        yield shuffled, {"draw": draw, "proposals": proposals, "payload_cells_changed": sum(
            a != b for orig, after in zip(packet, shuffled) for x, y in zip(orig, after)
            for a, b in zip(x, y)
        )}


def short_cycle_envelope(packet, physical):
    contexts = []
    for panel_index, panel in enumerate(packet):
        start = 2
        for segment in panel:
            contexts.append((panel_index, start, segment))
            start += len(segment)
    wrapped = tuple((66,) + segment for _, _, segment in contexts)
    counts, witnesses = certificates.short_cycles(wrapped)
    for group in witnesses.values():
        for cycle in group:
            for segment_index, t in cycle:
                panel, start, segment = contexts[segment_index]
                tags = physical[panel][1]
                low, high = start + t - 5, start + t
                assert high < start + len(segment)
                assert tags[low][0][0] // 2 == tags[high][0][0] // 2
    return counts


def main():
    start_utc, start = run.now(), perf_counter()
    checks = qualify()
    packet, _, glyphs, physical = read_segmented()
    actual = replay(packet, glyphs, physical)
    candidate_path = run.RESULTS / "row_reset_candidates.txt"
    run.render(actual, candidate_path)
    controls, outputs = [], []
    for null, summary in segment_nulls(packet):
        output = replay(null, glyphs)
        summary["descriptors"] = {key: run.descriptors(texts) for key, texts in output.items()}
        outputs.append(output)
        controls.append(summary)
    selected = {}
    material = {}
    for key in actual:
        winner = max(controls, key=lambda row: (
            row["descriptors"][key]["longest_ordinary"], row["descriptors"][key]["ordinary_cells"], -row["draw"]
        ))["draw"]
        selected[key] = winner
        material[f"{key}; row-pair null {winner}"] = outputs[winner - 1][key]
    bulk_path = run.BULK / "row_reset_null_outputs.json"
    selected_path = run.BULK / "row_reset_selected.txt"
    run.dump(bulk_path, outputs)
    run.render(material, selected_path)
    result = {
        "start_utc": start_utc, "end_utc": run.now(), "wall_seconds": perf_counter() - start,
        "master_seed": MASTER_SEED, "qualification": checks,
        "segments": dict(zip(run.NICKNAMES, [list(map(len, panel)) for panel in packet])),
        "desc": {key: run.descriptors(texts) for key, texts in actual.items()},
        "distinct_outputs": len(set(actual.values())), "selected": selected, "controls": controls,
        "short_cycles": short_cycle_envelope(packet, physical),
        "pins": [run.fingerprint(path) for path in (candidate_path, bulk_path, selected_path)],
    }
    run.dump(run.RESULTS / "row_resets.json", result)
    print({"distinct": result["distinct_outputs"], "segments": result["segments"],
           "short_cycles": result["short_cycles"], "controls": len(controls)})


if __name__ == "__main__":
    main()
