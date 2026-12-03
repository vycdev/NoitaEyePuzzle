"""Evaluate the fixed W097 literal menu and its conditional atlas diagnostics."""

import csv
import hashlib
import io
import json
import random
import subprocess
import sys
import time
from collections import Counter
from itertools import product
from pathlib import Path

import physical


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path[:0] = [str(HERE.parent / item) for item in ("W060", "W059")]
sys.path.insert(0, str(ROOT / "scripts"))

from corpus import NAMES
from gate import euler_draw
from latin_homophonic_search import constrained_shuffle
from replay import CHART as REPLAY_ALPHABET, same_trail
from scan import parse_atlas
from solver import ALPHABET, HEAD, LENGTHS, MODULUS


ATLAS = ROOT / "notes/EYE_PASSAGE_CONTEXT_ATLAS_20261029.md"
NOTE = ROOT / "notes/work/WORK_W097.md"
CSV_PATH = ROOT / "data/derived/trigrams.csv"
JSON_PATH = ROOT / "data/derived/messages.json"
BULK = ROOT / "generated/work_W097/scratch"
RESULT = ROOT / "results/work/W097"
KEYWORDS = ("BROKENSPELL", "HIISIANVIL", "SUMMONPORTAL")
SCHEDULES = ("jump", "straight", "late")
MENU = tuple(product(KEYWORDS, SCHEDULES))
SEED = 20261203097
BODY_NAMES = tuple(f"{name[0].upper()}{name[-1]}" for name in NAMES)
RANK = {symbol: rank for rank, symbol in enumerate(ALPHABET)}


def utc_now():
    return subprocess.check_output(["date", "-u", "+%Y-%m-%dT%H:%M:%SZ"], text=True).strip()


def digest(content):
    return hashlib.sha256(content).hexdigest()


def dump(path, value):
    content = (json.dumps(value, ensure_ascii=False, indent=2) + "\n").encode()
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(content)
    return {"path": str(path.relative_to(ROOT)), "sha256": digest(content), "bytes": len(content)}


def wheel(t, schedule):
    turns = {
        "jump": t // 32,
        "straight": 0,
        "late": max(0, t - 1) // 32,
    }
    return 11 * t + 8 * turns[schedule]


def key_rank(keyword, t):
    return RANK[keyword[t % len(keyword)]]


def encrypt(text, keyword, schedule, chart):
    return tuple(
        chart[(RANK[letter] + key_rank(keyword, t) + wheel(t, schedule)) % MODULUS]
        for t, letter in enumerate(text)
    )


def decrypt(body, keyword, schedule):
    return "".join(
        ALPHABET[(value - key_rank(keyword, t) - wheel(t, schedule)) % MODULUS]
        for t, value in enumerate(body)
    )


def permitted_residues(displacement, schedule):
    q, remainder = divmod(displacement, 32)
    base = 11 * displacement
    if schedule == "straight":
        return (base % MODULUS,)
    residues = ((base + 8 * q) % MODULUS,)
    if remainder:
        residues += ((base + 8 * (q + 1)) % MODULUS,)
    return residues


def adjusted_difference(left_rank, right_rank, keyword, a, b):
    return (right_rank - key_rank(keyword, b) - left_rank + key_rank(keyword, a)) % MODULUS


def preflight():
    assert ALPHABET == REPLAY_ALPHABET and len(RANK) == MODULUS == 83
    pinned_cells = (0, 31, 32, 33, 63, 64, 65, 95, 96, 97)
    pinned_ranks = {
        "jump": (0, 9, 28, 39, 37, 56, 67, 65, 1, 12),
        "straight": (0, 9, 20, 31, 29, 40, 51, 49, 60, 71),
        "late": (0, 9, 20, 39, 37, 48, 67, 65, 76, 12),
    }
    for schedule, expected in pinned_ranks.items():
        replay = tuple(physical.wheel_steps(schedule, max(pinned_cells) + 1))
        assert tuple(replay[t] for t in pinned_cells) == expected
        assert tuple(wheel(t, schedule) % MODULUS for t in pinned_cells) == expected

    texts = (
        "AFTER THE FROST HAD LEFT THE ROAD, WE CARRIED THE LANTERN INTO THE FOREST. "
        "A RIVER RAN BEYOND THE PINES, AND THE SNOW STILL COVERED THE FAR BANK. "
        "WE WAITED UNTIL EVENING, THEN WALKED HOME BY THE WATER.",
        "SYKSYLLÄ METSÄN POLKU KULKI JÄRVEN RANTAA PITKIN. "
        "TUULI OLI TYYNTYNYT, JA VESI HEIJASTI PILVIÄ. "
        "KUN ILTA HÄMÄRTYI, PALASIMME KOTIIN JA SYTYTIMME LAMPUN.",
        ALPHABET + ALPHABET[::-1],
    )
    chart = tuple(value for value in range(125) if value % 3 != 1)
    assert len(chart) == MODULUS and chart != tuple(range(MODULUS))
    inverse = {glyph: rank for rank, glyph in enumerate(chart)}
    decoded_plants = 0
    wrong_schedule_mismatches = 0
    for keyword, schedule in MENU:
        for text in texts:
            glyphs = encrypt(text, keyword, schedule, chart)
            ranks = tuple(inverse[glyph] for glyph in glyphs)
            assert decrypt(ranks, keyword, schedule) == text
            assert physical.encode(text, keyword, schedule, REPLAY_ALPHABET, chart, 124) == (124,) + glyphs
            assert physical.decode((124,) + glyphs, keyword, schedule, REPLAY_ALPHABET, chart) == text
            for other in SCHEDULES:
                if other != schedule:
                    assert decrypt(ranks, keyword, other) != text
                    wrong_schedule_mismatches += 1
            decoded_plants += 1

    residue_trials = 0
    retained_false_copy_cells = 0
    for keyword, schedule in MENU:
        for d in (-64, -25, -1, 0, 1, 12, 32, 40, 64):
            offsets = tuple(physical.wheel_steps(schedule, 161))
            seen = set()
            plaintext = RANK["Ä"]
            for a in range(65, 97):
                b = a + d
                left = (plaintext + key_rank(keyword, a) + offsets[a]) % MODULUS
                right = (plaintext + key_rank(keyword, b) + offsets[b]) % MODULUS
                observed = adjusted_difference(left, right, keyword, a, b)
                expected = (wheel(b, schedule) - wheel(a, schedule)) % MODULUS
                assert observed == expected
                residues = set(permitted_residues(d, schedule))
                assert observed in residues
                seen.add(observed)
                residue_trials += 1
                assert (observed + 1) % MODULUS not in residues
                if len(residues) == 2:
                    wrong = next(iter(residues - {observed}))
                    changed_right = (right + wrong - observed) % MODULUS
                    assert adjusted_difference(left, changed_right, keyword, a, b) in residues
                    assert adjusted_difference(left, changed_right, keyword, a, b) != expected
                    retained_false_copy_cells += 1
            assert seen == residues
    return {
        "plant_lengths": [len(text) for text in texts],
        "round_trips": decoded_plants,
        "wrong_schedule_rejections": wrong_schedule_mismatches,
        "pinned_boundary_cells": pinned_cells,
        "pinned_boundary_ranks": pinned_ranks,
        "signed_displacement_cells": residue_trials,
        "false_copy_cells_retained_by_envelope": retained_false_copy_cells,
    }


def load_panels(csv_bytes):
    panels = {name: [] for name in NAMES}
    for row in csv.DictReader(io.StringIO(csv_bytes.decode())):
        panel = panels[row["message"]]
        assert int(row["index"]) == len(panel)
        glyph = int(row["value"])
        assert int(row["digits_base5"], 5) == glyph
        panel.append(glyph)
    return {name: tuple(panel) for name, panel in panels.items()}


def no_doubles(body):
    return all(a != b for a, b in zip(body, body[1:]))


def generate_nulls(bodies):
    rng = random.Random(SEED)
    current = {bodies}
    for arm in ("histogram", "euler"):
        for number in range(1, 5):
            seed = rng.getrandbits(64)
            if arm == "histogram":
                result, attempts = constrained_shuffle(bodies, seed)
                provenance = {"body_attempts": attempts}
            else:
                seeds = random.Random(seed)
                children = [seeds.getrandbits(256) for _ in bodies]
                result = [euler_draw(body, random.Random(child)) for body, child in zip(bodies, children)]
                assert all(same_trail(a, b) for a, b in zip(bodies, result))
                provenance = {"body_seeds": [str(child) for child in children]}
            result = tuple(map(tuple, result))
            assert result not in current
            current.add(result)
            assert tuple(map(len, result)) == LENGTHS
            assert all(no_doubles(b) and Counter(a) == Counter(b) for a, b in zip(bodies, result))
            changed = [sum(x != y for x, y in zip(a, b)) for a, b in zip(bodies, result)]
            yield f"{arm}-{number}", result, {"seed": str(seed), "changed_cells_by_body": changed, **provenance}


def atlas_rows(atlas, bodies, texts, keyword, schedule):
    rows = []
    for passage, left, right in atlas:
        a, b, width = left.start, right.start, left.width
        assert width == right.width and min(a, b) > 0
        left_ranks, right_ranks = left.extract(bodies), right.extract(bodies)
        left_text, right_text = left.extract(texts), right.extract(texts)
        assert all(len(seq) == width for seq in (left_ranks, right_ranks, left_text, right_text))
        allowed = permitted_residues(b - a, schedule)
        observed_counts = Counter()
        exact = 0
        for offset, (x, y) in enumerate(zip(left_ranks, right_ranks)):
            u, v = a + offset, b + offset
            observed = adjusted_difference(x, y, keyword, u, v)
            expected = (wheel(v, schedule) - wheel(u, schedule)) % MODULUS
            assert expected in allowed
            assert (left_text[offset] == right_text[offset]) == (observed == expected)
            observed_counts[observed] += 1
            exact += observed == expected
        rows.append({
            "passage": passage,
            "width": width,
            "displacement": b - a,
            "permitted_residues": allowed,
            "in_envelope": sum(observed_counts[r] for r in allowed),
            "exact": exact,
        })
    return rows


def text_shape(text):
    current = longest = filler = 0
    for symbol in text:
        if symbol in HEAD:
            current += 1
            longest = max(longest, current)
        else:
            current = 0
            filler += 1
    return {"filler": filler, "head_run": longest}


def run_menu(packet, framed, chart, atlas):
    inverse = {glyph: rank for rank, glyph in enumerate(chart)}
    ranks = tuple(tuple(inverse[glyph] for glyph in body) for body in packet)
    output, audit = {}, []
    for keyword, schedule in MENU:
        texts = tuple(decrypt(body, keyword, schedule) for body in ranks)
        for text, frame in zip(texts, framed):
            assert encrypt(text, keyword, schedule, chart) == frame[1:]
            assert physical.encode(text, keyword, schedule, REPLAY_ALPHABET, chart, frame[0]) == frame
            assert physical.decode(frame, keyword, schedule, REPLAY_ALPHABET, chart) == text
        output[f"{keyword}/{schedule}"] = dict(zip(BODY_NAMES, texts))
        passage_rows = atlas_rows(atlas, ranks, texts, keyword, schedule)
        shapes = list(map(text_shape, texts))
        audit.append({
            "keyword": keyword,
            "schedule": schedule,
            "filler": sum(row["filler"] for row in shapes),
            "head_run": max(row["head_run"] for row in shapes),
            "in_envelope": sum(row["in_envelope"] for row in passage_rows),
            "exact": sum(row["exact"] for row in passage_rows),
            "atlas": passage_rows,
        })
    return output, audit


def main():
    start = utc_now()
    tic = time.perf_counter()
    protocol = NOTE.read_text().split("## Test as fixed before running\n", 1)[1].split("## What was run\n", 1)[0]
    assert "Recorded" in protocol and "Atlas diagnostic only." in protocol
    preflight_receipt = preflight()

    csv_bytes, json_bytes, atlas_bytes = (path.read_bytes() for path in (CSV_PATH, JSON_PATH, ATLAS))
    csv_panels = load_panels(csv_bytes)
    physical_panels = physical.physical_panels(json.loads(json_bytes)["messages"], NAMES)
    assert physical_panels == csv_panels
    framed = tuple(physical_panels.values())
    bodies = tuple(panel[1:] for panel in csv_panels.values())
    chart = tuple(sorted(set().union(*bodies)))
    assert len(chart) == MODULUS and tuple(map(len, bodies)) == LENGTHS
    assert all(body[0] == 66 and no_doubles(body) for body in bodies)
    atlas = parse_atlas(atlas_bytes.decode())

    outputs, audits, null_provenance = {}, {}, {}
    outputs["eyes"], audits["eyes"] = run_menu(bodies, framed, chart, atlas)
    for label, packet, provenance in generate_nulls(bodies):
        null_frames = tuple((panel[0],) + body for panel, body in zip(framed, packet))
        outputs[label], audits[label] = run_menu(packet, null_frames, chart, atlas)
        null_provenance[label] = provenance

    output_receipt = dump(BULK / "outputs.json", outputs)
    eye_unique = len({text for setting in outputs["eyes"].values() for text in setting.values()})
    audit = {
        "started_utc": start,
        "finished_utc": utc_now(),
        "elapsed_seconds": time.perf_counter() - tic,
        "python": sys.version.split()[0],
        "protocol_sha256": digest(protocol.encode()),
        "implementation_sha256": {
            str(path.relative_to(ROOT)): digest(path.read_bytes())
            for path in (Path(__file__).resolve(), HERE / "physical.py")
        },
        "input_sha256": {
            str(path.relative_to(ROOT)): digest(content)
            for path, content in ((CSV_PATH, csv_bytes), (JSON_PATH, json_bytes), (ATLAS, atlas_bytes))
        },
        "output": output_receipt,
        "preflight": preflight_receipt,
        "alphabet": ALPHABET,
        "sorted_chart": chart,
        "body_lengths": LENGTHS,
        "raw_frames": [panel[0] for panel in framed],
        "atlas_windows": len(atlas),
        "atlas_aligned_cells": sum(left.width for _, left, _ in atlas),
        "seed": SEED,
        "null_provenance": null_provenance,
        "unique_eye_bodies": eye_unique,
        "framed_replay_count": len(MENU) * len(outputs) * len(NAMES),
        "framed_replay_cells": len(MENU) * len(outputs) * sum(map(len, framed)),
        "packets": audits,
    }
    dump(RESULT / "trial.json", audit)
    print(json.dumps({key: value for key, value in audit.items() if key != "packets"}, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
