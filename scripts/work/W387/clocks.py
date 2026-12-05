"""Literal tune clocks with shared rotation and whole-body or physical-row reset."""

import csv
import json
from collections import defaultdict
from itertools import groupby
from time import perf_counter

import replay
import trial


OUT = trial.ROOT / "results/work/W387"


def settings():
    return [(reset, name, direction, beat) for reset in ("body", "row")
            for name, tune in trial.TUNES.items() for direction in ("printed", "reverse")
            for beat in range(len(tune))]


def csv_body_rows():
    rowids = defaultdict(list)
    with (trial.ROOT / "data/derived/trigrams.csv").open(encoding="utf-8", newline="") as handle:
        for row in csv.DictReader(handle):
            if int(row["index"]) != 0:
                rowids[row["message"]].append(int(row["row_pair"]))
    return [rowids[name] for name in trial.CORPUS_NAMES]


def clock(rows, reset, period, beat):
    offset = 0
    result = []
    for t, row in enumerate(rows):
        if t and reset == "row" and row != rows[t - 1]:
            offset = t
        result.append((t - offset + beat) % period)
    return result


def ref_lengths(coords, reset):
    if reset == "body":
        return [len(coords) - 1]
    return [len(list(group)) for _, group in groupby(coords[1:], key=lambda c: c[0][0] // 2)]


def apply_direct(ranks, setting, rowids, tables, sign):
    reset, name, direction, beat = setting
    windows = trial.direct_schedule((name, direction, trial.IDENTITY))
    return [tables[windows[phase]][sign][rank]
            for rank, phase in zip(ranks, clock(rowids, reset, len(windows), beat))]


def apply_reference(ranks, setting, coords, tables, sign):
    reset, name, direction, beat = setting
    printed = replay.PRINTED[name].split()
    if direction == "reverse":
        printed = printed[::-1]
    rotated = printed[beat:] + printed[:beat]
    triplets = list(zip(rotated, rotated[1:] + rotated[:1], rotated[2:] + rotated[:2]))
    start = 0
    result = []
    for length in ref_lengths(coords, reset):
        for i, rank in enumerate(ranks[start:start + length]):
            shift = tuple(replay.NOTES[note] for note in triplets[i % len(triplets)])
            result.append(tables[shift][sign][rank])
        start += length
    assert start == len(ranks)
    return result


def verify_plant(setting, packet, rowids, chart, frame, coords, shape, direct, oracle, panel):
    stream = trial.PLANTS[(panel + packet) % 2] * 2
    start = panel + packet
    text = stream[start:start + len(rowids)]
    ranks = list(map(trial.ALPHABET.index, text))
    cipher = apply_reference(ranks, setting, coords, oracle, 1)
    assert cipher == apply_direct(ranks, setting, rowids, direct, 1)
    raw = [frame] + [chart[rank] for rank, _ in cipher]
    encoded_rows = replay.pack(raw, coords, shape)
    new_coords = replay.layout(encoded_rows)
    extracted = [int("".join(str(encoded_rows[r][c]) for r, c in triangle), 5)
                 for triangle in new_coords]
    assert extracted == raw and new_coords == coords
    input_ranks = [chart.index(value) for value in extracted[1:]]
    decoded = apply_direct(input_ranks, setting, rowids, direct, -1)
    assert decoded == apply_reference(input_ranks, setting, new_coords, oracle, -1)
    assert "".join(trial.ALPHABET[rank] for rank, _ in decoded) == text


def eye_panel(body, setting, rowids, chart, frame, rows, coords, direct, oracle):
    cipher = [chart.index(val) for val in body]
    decoded = apply_direct(cipher, setting, rowids, direct, -1)
    assert decoded == apply_reference(cipher, setting, coords, oracle, -1)
    text = "".join(trial.ALPHABET[rank] for rank, _ in decoded)
    forward = apply_reference(list(map(trial.ALPHABET.index, text)), setting, coords, oracle, 1)
    physical = replay.pack([frame] + [chart[rank] for rank, _ in forward], coords, list(map(len, rows)))
    assert physical == rows and trial.glyphs(forward) == cipher
    return text


def main():
    start = perf_counter()
    sequences = settings()
    oracle = replay.cycle_tables()
    direct, _ = trial.walk_tables(oracle)
    bodies, frames, chart, physical, pins = trial.read_eye()
    rows_by_panel = csv_body_rows()
    assert [[t[0][0] // 2 for t in entry[1][1:]] for entry in physical] == rows_by_panel
    packets = []
    records = []
    aliases = defaultdict(list)
    for index, setting in enumerate(sequences):
        plain = []
        for panel, (body, frame, rowids, (rows, coords, _, _)) in enumerate(
                zip(bodies, frames, rows_by_panel, physical)):
            for packet in range(2):
                verify_plant(setting, packet, rowids, chart, frame, coords, list(map(len, rows)),
                             direct, oracle, panel)
            plain.append(eye_panel(body, setting, rowids, chart, frame, rows, coords, direct, oracle))
        summaries = [trial.score(text) for text in plain]
        digest = trial.fingerprint(plain)
        aliases[digest].append(index)
        packets.append(plain)
        records.append({"setting": setting, "profiles": summaries, "sha256": digest,
                        "ordinary": sum(s[0] for s in summaries), "longest": max(s[1] for s in summaries)})

    main_trial = json.loads((OUT / "primary.json").read_text(encoding="utf-8"))["settings"]
    expected = {tuple(row["setting"][:2]): row["output_sha256"] for row in main_trial[:6]}
    baselines = {i for i, (reset, name, direction, beat) in enumerate(sequences)
                 if reset == "body" and beat == 0}
    for i in baselines:
        _, name, direction, _ = sequences[i]
        assert records[i]["sha256"] == expected[name, direction]

    review = []
    for members in aliases.values():
        if any(i in baselines for i in members):
            continue
        index = members[0]
        review.append(f"=== {index} {sequences[index]} ===")
        review.extend(f"{name} |{output}|" for name, output in zip(trial.PANELS, packets[index]))
        review.append("")
    (OUT / "clock_readout.txt").write_text("\n".join(review), encoding="utf-8")
    trial.write_json(OUT / "clocks.json", {
        "sha256": pins, "records": records, "distinct_packets": len(aliases), "alias_groups": list(aliases.values()),
        "new_packets": sum(not any(i in baselines for i in group) for group in aliases.values()),
        "row_body_differences_by_panel": [sum(a != b for a, b in zip(left, right))
                                          for left, right in zip(packets[0], packets[len(sequences) // 2])],
        "wall_seconds": perf_counter() - start,
    })


if __name__ == "__main__":
    main()
