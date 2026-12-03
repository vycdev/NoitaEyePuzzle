"""Reproduce the W073 literal receipts from saved orientations and seeds."""

import hashlib
import json
import random
import time
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
RECEIPTS = ROOT / "results/work/W073"
BULK = ROOT / "generated/work_W073/scratch"
BODIES = ("east1", "west1", "east2", "west2", "east3", "west3", "east4", "west4", "east5")
ALPHABET = 'ABCDEFGHIJKLMNOPQRSTUVWXYZÅÄÖ !"#$%&\'()*+,-./0123456789:;<=>?@[\\]^_\x60abcdefghijklmno'
WORDS = {"printed": ("POND", "TREE", "LEDGE", "SUN"),
         "reversed": ("SUN", "LEDGE", "TREE", "POND"), "fixed_pond": ("POND",)}
BLOCK_TAPES = {"printed": "PONDPTREETLEDGESUNSU", "reversed": "SUNSULEDGETREETPONDP",
               "fixed_pond": "PONDP"}
PREFIX = 25
PHASES = 20


def physical_bodies():
    source = (ROOT / "data/derived/messages.json").read_bytes()
    panels = json.loads(source)["messages"]
    bodies = {}
    frames = {}
    lengths = {}
    for label in BODIES:
        stream = panels[label]["rendered_stream"]
        rows = stream.removesuffix("5").split("5")
        observed = []
        for top, bottom in zip(rows[::2], rows[1::2]):
            for idx in range(0, len(top), 3):
                top3, bottom3 = top[idx:idx + 3], bottom[idx:idx + 3]
                if len(top3) >= 2 and bottom3:
                    observed.append(int(top3[:2] + bottom3[0], 5))
                if len(top3) == len(bottom3) == 3:
                    observed.append(int(bottom3[1:][::-1] + top3[2], 5))
        assert 3 * len(observed) == sum(map(len, rows))
        assert observed == panels[label]["values"]
        frames[label], bodies[label] = observed[0], observed[1:]
        lengths[label] = [(len(top) + len(bottom)) // 3 for top, bottom in zip(rows[::2], rows[1::2])]
        lengths[label][0] -= 1
    return bodies, frames, lengths, hashlib.sha256(source).hexdigest()


def ledger(name):
    return json.loads((RECEIPTS / (name + ".json")).read_bytes())


def bulk_file(pin, name):
    path = BULK / name
    data = path.read_bytes()
    assert str(path.relative_to(ROOT)) == pin["path"]
    assert len(data) == pin["bytes"] and hashlib.sha256(data).hexdigest() == pin["sha256"]
    return json.loads(data)


def periodic_letters(setting, mode):
    if mode == "blocks":
        return BLOCK_TAPES[setting]
    if setting == "fixed_pond":
        return "POND"
    words = WORDS[setting]
    period = 240 if mode == "visits" else 60
    if mode == "visits":
        repeated = [word * period for word in words]
        return "".join(row[block:block + 5]
                       for block in range(0, period // len(words), 5) for row in repeated)
    return "".join((words[i % len(words)] * period)[5 * i:5 * (i + 1)]
                   for i in range(period // 5))


def replay_literal(menu, bodies, chart):
    plain_ranks = {symbol: rank for rank, symbol in enumerate(ALPHABET)}
    for case, texts in menu.items():
        parts = case.split("/")
        if len(parts) == 1:
            frame, mode, setting = "include_reset", "blocks", parts[0]
        elif len(parts) == 2:
            frame, setting = parts
            mode = "blocks"
        else:
            frame, mode, setting = parts
        skip, carry = frame.startswith("skip"), frame.endswith("carry")
        tape = [plain_ranks[letter] for letter in periodic_letters(setting, mode)]
        clock_offset = 0
        assert tuple(texts) == tuple(bodies) == BODIES
        for name, row in bodies.items():
            plain = texts[name]
            assert len(plain) + int(skip) == len(row)
            for i, character in enumerate(plain):
                rank = (plain_ranks[character] + tape[(clock_offset + i) % len(tape)]) % 83
                assert chart[rank] == row[i + int(skip)], (case, name, i)
            if carry:
                clock_offset += len(plain)
    return len(menu) * len(bodies)


def replay_rows(menu, bodies, lengths, chart):
    plain_ranks = {symbol: rank for rank, symbol in enumerate(ALPHABET)}
    for case, texts in menu.items():
        frame, setting = case.split("/")
        skip, carry = frame.startswith("skip"), frame.endswith("place_carry")
        tape = [plain_ranks[letter] for letter in BLOCK_TAPES[setting]]
        for name, row in bodies.items():
            plain = texts[name]
            cursor = 0
            row_offsets = lengths[name].copy()
            row_offsets[0] -= int(skip)
            assert len(plain) == sum(row_offsets)
            blocks = 0
            for width in row_offsets:
                for position in range(width):
                    rank = (plain_ranks[plain[cursor]] + tape[(5 * blocks + position) % len(tape)]) % 83
                    assert chart[rank] == row[cursor + int(skip)], (case, name, cursor)
                    cursor += 1
                if carry:
                    blocks += len(range(0, width, 5))
    return len(menu) * len(bodies)


def reproduced_shuffle(bodies, seed, design, lengths):
    rng = random.Random(seed)
    result, attempts = {}, []
    for name in BODIES:
        observed = bodies[name]
        for attempt in range(1, 10001):
            candidate = observed.copy()
            if design == "phase":
                for residue in range(PREFIX, PREFIX + PHASES):
                    reordered = observed[residue::PHASES]
                    rng.shuffle(reordered)
                    candidate[residue::PHASES] = reordered
            elif design == "row_pair":
                end = 0
                for width in lengths[name]:
                    begin_row = max(PREFIX, end)
                    end += width
                    section = observed[begin_row:end]
                    rng.shuffle(section)
                    candidate[begin_row:end] = section
            else:
                start = 0 if design == "full" else PREFIX
                permuted = observed[start:]
                rng.shuffle(permuted)
                candidate[start:] = permuted
            if (design == "full" or candidate != observed) and all(
                previous != current for previous, current in zip(candidate, candidate[1:])
            ):
                break
        else:
            raise RuntimeError(f"Unmatched shuffle {seed} {design} {name}")
        assert Counter(candidate) == Counter(observed)
        if design != "full":
            assert candidate[:PREFIX] == observed[:PREFIX]
        if design == "phase":
            assert all(Counter(candidate[i::PHASES]) == Counter(observed[i::PHASES])
                       for i in range(PHASES))
        if design == "row_pair":
            end = 0
            for width in lengths[name]:
                assert Counter(candidate[end:end + width]) == Counter(observed[end:end + width])
                end += width
        result[name] = candidate
        attempts.append(attempt)
    return result, attempts


def verify_nulls(outputs, packets, bodies, chart, design, lengths=None):
    assert len(outputs) == len(packets) == 99
    count = 0
    for output, receipt in zip(outputs, packets):
        shuffle, attempts = reproduced_shuffle(bodies, receipt["seed"], design, lengths)
        expected = receipt["attempts"]
        assert attempts == (list(expected.values()) if isinstance(expected, dict) else expected)
        if design == "row_pair":
            count += replay_rows(output, shuffle, lengths, chart)
        else:
            count += replay_literal(output, shuffle, chart)
    return count


def main():
    begin = time.perf_counter()
    bodies, frames, lengths, digest = physical_bodies()
    p, f, c, r = [ledger(stage) for stage in ("primary", "framing", "cursors", "row_pairs")]
    csv = (ROOT / p["input"]["path"]).read_bytes()
    assert hashlib.sha256(csv).hexdigest() == p["input"]["sha256"]
    chart = sorted({glyph for row in bodies.values() for glyph in row})
    assert len(ALPHABET) == len(chart) == 83 and ALPHABET == p["alphabet"] and chart == p["chart"]
    assert p["raw_frame"] == frames
    assert p["canonical_lengths"] == {name: len(row) for name, row in bodies.items()}
    assert r["row_pair_lengths"] == lengths
    eye = sum(replay_literal(bulk_file(r["eye_output"], name), bodies, chart)
              for r, name in ((p, "eye.json"), (f, "frame_eye.json"), (c, "cursor_eye.json")))
    eye += replay_rows(bulk_file(r["eye_output"], "row_eye.json"), bodies, lengths, chart)
    primary = bulk_file(p["null_output"], "null.json")
    frame = bulk_file(f["null_output"], "frame_null.json")
    cursor = bulk_file(c["null_output"], "cursor_null.json")
    nulls = (
        verify_nulls(primary, p["shuffle_packets"], bodies, chart, "full")
        + verify_nulls(frame, f["null_packets"], bodies, chart, "phase")
        + verify_nulls(cursor[:99], p["shuffle_packets"], bodies, chart, "full")
        + verify_nulls(cursor[99:], c["prefix_locked_null_packets"], bodies, chart, "prefix")
        + verify_nulls(bulk_file(r["null_output"], "row_null.json"),
                       r["null_packets"], bodies, chart, "row_pair", lengths)
    )
    assert eye == 405 and nulls == 57915
    result = {"command": "python3 -B scripts/work/W073/audit.py",
              "orientation_input_sha256": digest, "canonical_glyphs": sum(map(len, bodies.values())),
              "eye_roundtrips_with_repeated_baseline": eye, "null_roundtrips": nulls,
              "null_seed_runs": 495, "distinct_null_seeds": 396, "bulk_pins_checked": 8,
              "elapsed_seconds": time.perf_counter() - begin}
    text = json.dumps(result, indent=2) + "\n"
    (RECEIPTS / "audit.json").write_text(text)
    print(text, end="")


if __name__ == "__main__":
    main()
