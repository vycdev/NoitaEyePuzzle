"""Run the frozen W138 divider-clock menu and retain full literal transcripts."""

import csv
from dataclasses import dataclass
from hashlib import sha256
from io import StringIO
from itertools import product
import json
from pathlib import Path
from random import Random
import re
import subprocess
import sys
from time import perf_counter

import replay

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.append(str(HERE.parent / "W126"))
from physical import restore_rows, verify_corpus
sys.path.append(str(ROOT / "scripts"))
from latin_homophonic_search import constrained_shuffle

NOTE = ROOT / "notes/work/WORK_W138.md"
TRIGRAMS = ROOT / "data/derived/trigrams.csv"
MESSAGES = ROOT / "data/derived/messages.json"
ATLAS = ROOT / "notes/EYE_PASSAGE_CONTEXT_ATLAS_20261029.md"
RESULT = ROOT / "results/work/W138"
SCRATCH = ROOT / "generated/work_W138/scratch"
NAMES = ("east1", "west1", "east2", "west2", "east3", "west3", "east4", "west4", "east5")
SHORT_NAMES = ("E1", "W1", "E2", "W2", "E3", "W3", "E4", "W4", "E5")
HEAD = "ABCDEFGHIJKLMNOPQRSTUVWXYZÅÄÖ "
W004 = (HEAD + "".join(chr(n) for n in range(32, 127) if chr(n) not in HEAD))[:83]
ALPHABET = W004.replace(" ", "") + " "
ALLOWED = frozenset(HEAD + ".,!?;:'\"-")
KEYWORDS = ("IOVE", "MAGNUMOPUS")
CLOCKS = ("hold", "advance", "reset")
MASTER_SEED = 20261203138
NULLS_PER_ARM = 39


def now():
    return subprocess.check_output(["date", "-u", "+%Y-%m-%dT%H:%M:%SZ"], text=True).strip()


@dataclass(frozen=True)
class Setting:
    keyword: str
    clock: str
    display: tuple
    slots: dict
    explicit: tuple

    @property
    def name(self):
        return f"{self.keyword}/{self.clock}"


@dataclass(frozen=True)
class Passage:
    name: str
    source: int
    start: int
    target: int
    other_start: int
    length: int


def settings(inventory):
    assert len(inventory) == len(set(inventory)) == len(ALPHABET) == 83
    for keyword, clock in product(KEYWORDS, CLOCKS):
        keyed = list(dict.fromkeys(W004.index(c) for c in keyword))
        ordered = keyed + [r for r in range(83) if r not in keyed]
        display = tuple(inventory[r] for r in ordered)
        yield Setting(keyword, clock, display, {g: s for s, g in enumerate(display)},
                      replay.explicit_rows(display))


def reciprocal(slot, q):
    if slot == 82:
        return slot
    return (q - slot) % 41 + 41 if slot < 41 else (q - (slot - 41)) % 41


def decode(cipher, setting):
    q = 0
    text, path = [], []
    for glyph in cipher:
        path.append(q)
        rank = reciprocal(setting.slots[glyph], q)
        text.append(ALPHABET[rank])
        if rank != 82 or setting.clock == "advance":
            q = (q + 1) % 41
        elif setting.clock == "reset":
            q = 0
    path.append(q)
    return "".join(text), tuple(path)


def verified_decode(body, setting):
    text, path = decode(body, setting)
    encoded, other_path = replay.encode(text, setting.explicit, ALPHABET, setting.clock)
    assert (encoded, other_path) == (body, path)
    return text, path, encoded


def read_passages():
    entries = []
    pattern = re.compile(r"^\| (P\d{2}) \| ([EW]\d) \[(\d+),(\d+)\) / ([EW]\d) \[(\d+),(\d+)\) \|")
    for line in ATLAS.read_text().splitlines():
        match = pattern.match(line)
        if match:
            name, source, start, end, target, other, other_end = match.groups()
            length = int(end) - int(start)
            assert length == int(other_end) - int(other)
            entries.append(Passage(name, SHORT_NAMES.index(source), int(start),
                                   SHORT_NAMES.index(target), int(other), length))
    assert [entry.name for entry in entries] == [f"P{i:02}" for i in range(1, 19)]
    return entries


def inspect_copy(packet, texts, paths, setting, passage):
    a, b = passage.source, passage.target
    start, other = passage.start, passage.other_start
    qa = paths[a][start:start + passage.length + 1]
    qb = paths[b][other:other + passage.length + 1]
    assert len(qa) == len(qb) == passage.length + 1
    delta = [(right - left) % 41 for left, right in zip(qa, qb)]
    divider_masks = []
    mismatches = []
    for offset in range(passage.length):
        i, j = start + offset, other + offset
        x, y = packet[a][i], packet[b][j]
        lhs, rhs = setting.slots[x], setting.slots[y]
        if lhs == 82:
            expected_slot = 82
        else:
            bank, index = divmod(lhs, 41)
            expected_slot = 41 * bank + (index + delta[offset]) % 41
        expected = setting.display[expected_slot]
        from_table = setting.explicit[qb[offset]][setting.explicit[qa[offset]].index(x)]
        assert expected == from_table
        assert (expected == y) == (texts[a][i] == texts[b][j])
        mask = int(lhs == 82) + 2 * int(rhs == 82)
        divider_masks.append(mask)
        if setting.clock == "advance":
            assert delta[offset + 1] == delta[offset]
        elif setting.clock == "hold":
            assert delta[offset + 1] == (delta[offset] + (mask & 1) - (mask >> 1)) % 41
        if expected != y:
            mismatches.append({
                "offset": offset, "cells": [i, j], "glyphs": [x, y],
                "rows": [qa[offset], qb[offset]], "slots": [lhs, rhs],
                "expected_target_glyph": expected,
                "plaintext": [texts[a][i], texts[b][j]],
            })
    return {
        "id": passage.name,
        "pair": [SHORT_NAMES[a], SHORT_NAMES[b]],
        "starts": [start, other],
        "length": passage.length,
        "rows": [qa, qb],
        "delta": delta,
        "divider_masks": divider_masks,
        "mismatches": len(mismatches),
        "first_conflict": mismatches[0] if mismatches else None,
    }


def plant_checks():
    inventory = tuple(n for n in range(125) if n % 3 != 1)
    assert 66 in inventory
    frames = (124, 11, 24, 37, 49, 60, 73, 91, 103)
    shared = "WE WILL RETURN TO THE BRIDGE AT FIRST LIGHT."
    altered = shared[:8] + " " + shared[9:]
    assert shared[8] != " "
    plants = (
        ALPHABET + ALPHABET[::-1],
        "  AAMULLA TIIMI LÄHTI SATAMAAN.  ILLALLA HE PALASIVAT. ",
        "A" * 40 + "  B  C ",
        "THE RIVER ROSE IN THE NIGHT. BY MORNING THE BRIDGE WAS UNDER WATER.",
        "XX" + shared,
        "ABCDE" + shared,
        "ABCDE" + altered,
        "ÅÄÖ ZYX!? -- 0 1 2",
        "ONE LAST BODY TO CHECK THAT THE CLOCK HAS RESET.",
    )
    receipts = {}
    for setting in settings(inventory):
        for q, row in enumerate(setting.explicit):
            assert set(row) == set(inventory)
            for slot in range(83):
                partner = reciprocal(slot, q)
                assert reciprocal(partner, q) == slot
                assert row[slot] == setting.display[partner]
        encoded = tuple(replay.encode(text, setting.explicit, ALPHABET, setting.clock)
                        for text in plants)
        bodies, truth_paths = zip(*encoded)
        decoded, paths, reencoded = zip(*(verified_decode(body, setting) for body in bodies))
        assert decoded == plants
        assert paths == truth_paths
        assert tuple((frame, *body) for frame, body in zip(frames, reencoded)) == tuple(
            (frame, *body) for frame, body in zip(frames, bodies))
        assert set().union(*map(set, bodies)) == set(inventory)
        assert all(path[0] == 0 for path in paths)
        assert paths[2][39:44] == {
            "hold": (39, 40, 40, 40, 0),
            "advance": (39, 40, 0, 1, 2),
            "reset": (39, 40, 0, 0, 1),
        }[setting.clock]
        copy = inspect_copy(bodies, decoded, paths, setting, Passage("copy", 4, 2, 5, 5, len(shared)))
        edit = inspect_copy(bodies, decoded, paths, setting, Passage("edit", 4, 2, 6, 5, len(shared)))
        assert copy["mismatches"] == 0 and edit["mismatches"] == 1
        assert edit["first_conflict"]["offset"] == 8
        if setting.clock == "hold":
            assert copy["delta"] == [3] * (len(shared) + 1)
            assert edit["delta"] == [3] * 9 + [2] * (len(shared) - 8)
        receipts[setting.name] = {
            "framed_cells": sum(len(body) + 1 for body in bodies),
            "phase_at_wrap_fixture": paths[2][39:44],
            "copy": copy, "one_divider_edit": edit,
        }
    return receipts


def load_eye():
    csv_bytes, json_bytes = TRIGRAMS.read_bytes(), MESSAGES.read_bytes()
    csv_rows = {name: [] for name in NAMES}
    for row in csv.DictReader(StringIO(csv_bytes.decode())):
        cells = csv_rows[row["message"]]
        assert int(row["index"]) == len(cells)
        cells.append(row)
    messages = json.loads(json_bytes)["messages"]
    physical = verify_corpus(messages, csv_rows)
    raw = tuple(tuple(int(row["value"]) for row in csv_rows[name]) for name in NAMES)
    assert raw == tuple(physical[name] for name in NAMES)
    body = tuple(panel[1:] for panel in raw)
    assert all(panel[0] == 66 and len(panel) > 24 for panel in body)
    assert all(a != b for panel in body for a, b in zip(panel, panel[1:]))
    assert sum(map(len, body)) == 1027
    return raw, body, messages, {"trigrams.csv": sha256(csv_bytes).hexdigest(),
                                 "messages.json": sha256(json_bytes).hexdigest()}


def prefix_shuffle(parent, packet_seed):
    tails, suffix_attempts = constrained_shuffle([panel[24:] for panel in parent], packet_seed)
    if any(panel[23] == tail[0] for panel, tail in zip(parent, tails)):
        return None, suffix_attempts
    return tuple(panel[:24] + tuple(tail) for panel, tail in zip(parent, tails)), suffix_attempts


def rotate_runs(parent, divider, packet_seed):
    rng = Random(packet_seed)
    packet, choices = [], []
    for body in parent:
        panel, details = [], []
        cuts = [i for i, glyph in enumerate(body) if glyph == divider]
        begin = 0
        for end in (*cuts, len(body)):
            run = body[begin:end]
            if run:
                offsets = range(len(run)) if run[0] != run[-1] else (0,)
                shift = rng.choice(offsets)
                panel.extend(run[shift:] + run[:shift])
                details.append((begin, end, shift))
            if end != len(body):
                panel.append(divider)
            begin = end + 1
        packet.append(tuple(panel))
        choices.append(details)
    return tuple(packet), choices


def null_packets(parent, divider):
    rng = Random(MASTER_SEED)
    for family in ("prefix", "rotation"):
        accepted = {parent}
        for number in range(1, NULLS_PER_ARM + 1):
            attempts = []
            for _ in range(1000):
                seed = rng.getrandbits(64)
                if family == "prefix":
                    candidate, choices = prefix_shuffle(parent, seed)
                else:
                    candidate, choices = rotate_runs(parent, divider, seed)
                attempts.append({
                    "seed": seed,
                    "outcome": "boundary_double" if candidate is None else
                               "duplicate" if candidate in accepted else "accepted",
                })
                if candidate is not None and candidate not in accepted:
                    break
            else:
                raise RuntimeError(f"no fresh null for {family} packet {number}")
            replay.verify_null(parent, candidate, family, divider)
            accepted.add(candidate)
            changes = [sum(a != b for a, b in zip(source, other))
                       for source, other in zip(parent, candidate)]
            yield family, number, candidate, {
                "draws": attempts, "choices": choices, "changed_cells_by_body": changes,
            }


def allowed_count(texts):
    return sum(c in ALLOWED for text in texts for c in text)


def dump(path, payload):
    path.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def main():
    start, started = now(), perf_counter()
    protocol = NOTE.read_text().split("## Test as fixed before running\n", 1)[1].split("\n## What was run\n")[0]
    assert "Fixed at " in protocol
    plants = plant_checks()
    verified_at = now()
    passages = read_passages()
    raw, eye, messages, hashes = load_eye()
    access_at = now()
    inventory = tuple(sorted(set().union(*map(set, eye))))
    menu = tuple(settings(inventory))
    divider, = {setting.display[-1] for setting in menu}
    eye_texts, copies, eye_receipts = {}, {}, {}
    for setting in menu:
        texts, paths, encoded = zip(*(verified_decode(panel, setting) for panel in eye))
        restored = sum(restore_rows(messages[name], body) for name, body in zip(NAMES, encoded))
        copies[setting.name] = [inspect_copy(eye, texts, paths, setting, entry) for entry in passages]
        eye_texts[setting.name] = texts
        eye_receipts[setting.name] = {
            "allowed": allowed_count(texts), "physical_eyes_replayed": restored,
            "space_counts": [text.count(" ") for text in texts],
        }

    all_null_texts, null_scores, null_receipts = {}, {}, {}
    null_cells_replayed = 0
    for family, number, candidate, receipt in null_packets(eye, divider):
        null_receipts[f"{family}/{number}"] = receipt
        null_scores.setdefault(family, {})
        for setting in menu:
            texts, _, encoded = zip(*(verified_decode(panel, setting) for panel in candidate))
            assert tuple((panel[0], *body) for panel, body in zip(raw, encoded)) == tuple(
                (panel[0], *body) for panel, body in zip(raw, candidate)
            )
            null_cells_replayed += sum(len(panel) + 1 for panel in encoded)
            all_null_texts[f"{setting.name}/{family}/{number}"] = texts
            null_scores[family].setdefault(setting.name, []).append(allowed_count(texts))

    readings = []
    for setting in menu:
        readings.extend([f"=== {setting.name} :: EYE ===", *(
            f"{name} [{len(body)}] {body}" for name, body in zip(SHORT_NAMES, eye_texts[setting.name])
        ), ""])
        for family, scores in null_scores.items():
            ordered = scores[setting.name]
            index = ordered.index(max(ordered)) + 1
            key = f"{setting.name}/{family}/{index}"
            readings.extend([f"=== {setting.name} :: {family} null {index} ===", *(
                f"{name} [{len(body)}] {body}" for name, body in zip(SHORT_NAMES, all_null_texts[key])
            ), ""])

    dump(RESULT / "copy_paths.json", copies)
    dump(SCRATCH / "transcripts.json", {"eye": eye_texts, "nulls": all_null_texts})
    (SCRATCH / "reading.txt").write_text("\n".join(readings) + "\n", encoding="utf-8")
    dump(RESULT / "receipt.json", {
        "protocol_sha256": sha256(protocol.encode()).hexdigest(),
        "input_sha256": hashes,
        "chart": {setting.keyword: setting.display for setting in menu},
        "alphabet": ALPHABET, "divider": divider, "body_lengths": list(map(len, eye)),
        "frames": [panel[0] for panel in raw], "plants": plants,
        "eye": eye_receipts, "nulls": null_receipts, "null_scores": null_scores,
        "framed_null_glyphs_replayed": null_cells_replayed,
        "start_utc": start, "plants_verified_utc": verified_at,
        "input_verified_utc": access_at, "end_utc": now(),
        "seconds": perf_counter() - started,
    })


if __name__ == "__main__":
    main()
