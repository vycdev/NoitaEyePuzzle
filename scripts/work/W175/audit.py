"""Independently verify every sealed W175 literal output and its control selection."""

from collections import Counter, defaultdict
import csv
from hashlib import sha256
from itertools import accumulate
import json
from pathlib import Path
import random
import re
import subprocess
import time

ROOT = Path(__file__).resolve().parents[3]
RESULTS = ROOT / "results/work/W175"
NOTE = ROOT / "notes/work/WORK_W175.md"
PANELS = ("E1", "W1", "E2", "W2", "E3", "W3", "E4", "W4", "E5")
NAMES = ("east1", "west1", "east2", "west2", "east3", "west3", "east4", "west4", "east5")
CHARS = "ABCDEFGHIJKLMNOPQRSTUVWXYZÅÄÖ"
WIDTH = 83


def utc():
    return subprocess.check_output(["date", "-u", "+%Y-%m-%dT%H:%M:%SZ"], text=True).strip()


def pin(data):
    return {"bytes": len(data), "sha256": sha256(data).hexdigest()}


def load(name):
    return json.loads((RESULTS / name).read_bytes())


def verify_link(record):
    path = ROOT / record["path"]
    payload = path.read_bytes()
    assert pin(payload) == {key: record[key] for key in ("bytes", "sha256")}
    return json.loads(payload)


def transcript():
    raw = defaultdict(dict)
    with (ROOT / "data/derived/trigrams.csv").open(newline="", encoding="utf-8") as handle:
        for record in csv.DictReader(handle):
            i, code = int(record["index"]), int(record["digits_base5"], 5)
            row = raw[record["message"]]
            assert code == int(record["value"]) and i not in row
            row[i] = code
    packet = [[row[i] for i in range(len(row))] for row in (raw[key] for key in NAMES)]
    corpus = json.loads((ROOT / "data/derived/messages.json").read_bytes())
    assert corpus["row_delimiter"] == 5
    physical = [corpus["messages"][key]["rendered_stream"] for key in NAMES]
    assert all(show_physical(body, shape) == shape for body, shape in zip(packet, physical))
    return packet, physical


def show_physical(packet, shape):
    widths = list(map(len, shape[:-1].split("5")))
    workspace = [[""] * width for width in widths]
    cursor = iter(packet)

    def digits():
        value = next(cursor)
        return str(value // 25), str(value // 5 % 5), str(value % 5)

    for i in range(0, len(widths), 2):
        upper, lower = workspace[i:i + 2]
        for c in range(0, len(upper), 3):
            upper[c], upper[c + 1], lower[c] = digits()
            if c + 2 < len(upper):
                lower[c + 2], lower[c + 1], upper[c + 2] = digits()
    assert next(cursor, None) is None
    return "".join("".join(row) + "5" for row in workspace)


def chart(seed, base):
    items = list(seed)
    assert len(set(items)) == len(items)
    items.extend(c for c in base if c not in items)
    return items


def make_charts(eyes, components):
    base = list(CHARS + " ")
    base.extend(chr(code) for code in range(32, 127) if chr(code) not in base)
    base = base[:WIDTH]
    plain = chart(components[0], base)
    ordered = sorted({symbol for _, *body in eyes for symbol in body})
    display = [ordered[base.index(c)] for c in chart(components[1], base)]
    return plain, display


def encode(body, frame, config, charts, clock):
    plaintext, display = charts
    phase_rule, sign, timing, alignment, separator = config
    phase = frame % len(clock) if phase_rule == "frame" else 0
    base = display.index(frame) - plaintext.index("I") if alignment else 0
    prefix = [0, *accumulate(clock)]
    cells, ranks, displacements = [frame], [], []
    ticks = phase + (timing == "before")
    for character in body:
        wraps, i = divmod(ticks, len(clock))
        angle = base + sign * (wraps * prefix[-1] + prefix[i] - prefix[phase])
        rank = (plaintext.index(character) + angle) % WIDTH
        cells.append(display[rank])
        ranks.append(rank)
        displacements.append(angle % WIDTH)
        ticks += 1 + (character == separator)
    return cells, ranks, displacements


def configs(entry, weighted):
    setting = entry["setting"]
    if weighted:
        return ("zero", -1, "after", setting["frame_alignment"], setting["extra_stop_after"])
    return (*setting, None, None)


def letter_count(texts):
    return sum(c.upper() in CHARS for body in texts for c in body)


def verify_selection(entry, outputs):
    counts = [letter_count(packet) for packet in outputs]
    assert counts == entry["null_letters"]
    selected = 1 + counts.index(max(counts))
    assert selected == entry["selected_null_id"] and entry["selected_null"] == outputs[selected - 1]


def null_pack_shape(packet, eyes, bigrams):
    for raw, target in zip(packet, eyes):
        assert len(raw) == len(target) and raw[:25] == target[:25]
        assert Counter(raw[1:]) == Counter(target[1:])
        assert all(a != b for a, b in zip(raw[1:], raw[2:]))
        if bigrams:
            assert raw[-1] == target[-1]
            assert Counter(zip(raw[1:], raw[2:])) == Counter(zip(target[1:], target[2:]))


def independent_shuffles(eyes, seeds):
    result = []
    for value in seeds:
        rng = random.Random(value)
        packet = []
        for body in eyes:
            prefix, suffix = body[:25], body[25:]
            for _ in range(10000):
                proposal = suffix[:]
                rng.shuffle(proposal)
                joined = prefix + proposal
                if all(a != b for a, b in zip(joined[1:], joined[2:])):
                    packet.append(joined)
                    break
            else:
                raise RuntimeError("Independent suffix scramble exhausted")
        result.append(packet)
    return result


def registration_list():
    atlas = (ROOT / "notes/EYE_PASSAGE_CONTEXT_ATLAS_20261029.md").read_text(encoding="utf-8")
    found = re.findall(r"^\| (P\d{2}) \| ([EW]\d) \[(\d+),(\d+)\) / ([EW]\d) \[(\d+),(\d+)\)", atlas, re.M)
    return [(label, PANELS.index(a), int(i), PANELS.index(b), int(j), int(end_a) - int(i))
            for label, a, i, end_a, b, j, end_b in found if int(end_a) - int(i) == int(end_b) - int(j)]


def verify_copies(encoded, receipts):
    rows = registration_list()
    assert len(rows) == len(receipts) == 18
    for (name, a, left, b, right, span), saved in zip(rows, receipts):
        assert (name, PANELS[a], left, PANELS[b], right, span) == (
            saved["registration"], saved["a"], saved["start_a"], saved["b"], saved["start_b"], saved["length"])
        raw_a, index_a, motion_a = encoded[a]
        raw_b, index_b, motion_b = encoded[b]
        observed, predicted = [], []
        first = None
        for offset in range(span):
            i, j = left + offset, right + offset
            n = (index_b[j] - index_a[i]) % WIDTH
            d = (motion_b[j] - motion_a[i]) % WIDTH
            observed.append(n)
            predicted.append(d)
            if n != d and first is None:
                first = {"offset": offset, "a_body_index": i, "b_body_index": j,
                         "a_glyph": raw_a[i + 1], "b_glyph": raw_b[j + 1], "observed": n, "scheduled": d}
        assert observed == saved["observed"] and predicted == saved["scheduled"]
        assert first == saved["first_mismatch"]
        assert sum(a == b for a, b in zip(observed, predicted)) == saved["matches"]


def verify_eye(entry, clock, config, charts, eyes, physical):
    data = [encode(text, raw[0], config, charts, clock) for text, raw in zip(entry["eye"], eyes)]
    assert [raw for raw, _, _ in data] == eyes
    assert all(show_physical(raw, shape) == shape for (raw, _, _), shape in zip(data, physical))
    verify_copies(data, entry["copies"])
    assert letter_count(entry["eye"]) == entry["eye_letters"]
    return data


def verify_nulls(entries, bulk, clock, charts, eyes, bigrams, weighted, canonical=None):
    observed = canonical
    replays = 0
    assert len(entries) == len(bulk)
    for entry, saved in zip(entries, bulk):
        assert entry["setting"] == saved["setting"]
        outputs = saved["outputs"]
        verify_selection(entry, outputs)
        assert len(outputs) == 39
        cfg = configs(entry, weighted)
        packets = [[encode(text, raw[0], cfg, charts, clock)[0] for text, raw in zip(texts, eyes)]
                   for texts in outputs]
        assert all(len(packet) == 9 for packet in packets)
        if observed is None:
            for packet in packets:
                null_pack_shape(packet, eyes, bigrams)
            assert len({tuple(map(tuple, packet)) for packet in packets}) == 39
            observed = packets
        else:
            assert observed == packets
        replays += 39 * 9
    return observed, replays


def check_protocols(note, literal, weighted):
    initial = note.split(b"## Test as fixed before running\n", 1)[1]
    pending = [(initial.split(b"\n## ", 1)[0].strip(), literal["protocol"])]
    for i, filename in (
        (1, "historical_schedule.json"), (2, "historical_tokens.json"), (3, "historical_closure.json"),
        (4, "weighted_eye.json"), (5, "copy_constraints.json"), (6, "source_crosscheck.json"),
        (7, "interrupted.json"), (8, "alphabet_bound.json"), (10, "full_alphabet.json"),
        (11, "interrupted_alphabet.json"), (12, "one_edit_copy.json"), (13, "palette_nulls.json"),
        (14, "opening_copy.json"),
    ):
        arm = note.split(f"### Follow-up {i} protocol".encode(), 1)[1]
        record = weighted if i == 4 else load(filename)
        pending.append((arm.split(b"\n### ", 1)[0].split(b"\n## ", 1)[0].strip(), record["protocol"]))
    for definition, metadata in pending:
        assert pin(definition) == metadata
    return len(pending)


def mutated_checks(literal, first_set, expected, cfg, charts, eyes, physical):
    def rejects(check):
        try:
            check()
        except (AssertionError, ValueError, IndexError):
            return 1
        raise AssertionError("A corrupt artifact passed the audit")

    changes = 0
    altered_frame = (eyes[0][0] + 1) % 125
    changed = encode(first_set["eye"][0], altered_frame, cfg, charts, literal["gaps"])[0]
    changes += rejects(lambda: compare(changed, eyes[0]))
    text = first_set["eye"][0]
    changed_text = ("A" if text[0] != "A" else "B") + text[1:]
    changed = encode(changed_text, eyes[0][0], cfg, charts, literal["gaps"])[0]
    changes += rejects(lambda: compare(changed, eyes[0]))
    bad_shape = physical[0][:-1] + "0"
    changes += rejects(lambda: compare(show_physical(eyes[0], bad_shape), bad_shape))
    cases = first_set["copies"][:]
    cases[0] = {**cases[0], "first_mismatch": None}
    changes += rejects(lambda: verify_copies(expected, cases))
    return changes, rejects


def compare(actual, expected):
    assert actual == expected


def run():
    start, tick = utc(), time.perf_counter()
    note = NOTE.read_bytes()
    literal = load("literal.json")
    weighted = load("weighted_eye.json")
    euler_literal = load("literal_euler.json")
    assert pin((RESULTS / "historical_closure.json").read_bytes()) == weighted["source_receipt"]
    assert pin((RESULTS / "weighted_eye.json").read_bytes()) == {
        k: euler_literal["same_controls_as"][k] for k in ("bytes", "sha256")}
    assert literal["plants"]["packets"] == 8 and literal["plants"]["body_roundtrips"] == 72
    assert len(weighted["plants"]) == 6 and all(item["body_roundtrips"] == 9 for item in weighted["plants"])
    protocols = check_protocols(note, literal, weighted)
    for path, digest in literal["inputs"].items():
        assert pin((ROOT / path).read_bytes()) == digest
    eyes, physical = transcript()
    charts = make_charts(eyes, literal["components"])

    assert [eye[0] for eye in eyes] == literal["frames"]
    screws = literal["screws"]
    assert [(b - a) % 52 for a, b in zip(screws, screws[1:] + screws[:1])] == literal["gaps"]
    bulk_shuffled = verify_link(literal["bulk"])
    bulk_euler = verify_link(weighted["bulk"])
    eye_replays = 0
    for record, uses_tooth, clock in ((literal, False, literal["gaps"]), (weighted, True, weighted["schedule"])):
        for entry in record["settings"]:
            verify_eye(entry, clock, configs(entry, uses_tooth), charts, eyes, physical)
            eye_replays += 9
    check, shuffled_replays = verify_nulls(literal["settings"], bulk_shuffled, literal["gaps"],
                                           charts, eyes, False, False)
    assert check == independent_shuffles(eyes, literal["null_seeds"])
    canonical, euler_replays = verify_nulls(euler_literal["settings"], bulk_euler["literal"], literal["gaps"],
                                          charts, eyes, True, False)
    _, weighted_replays = verify_nulls(weighted["settings"], bulk_euler["tooth_distances"], weighted["schedule"],
                                      charts, eyes, True, True, canonical)
    first = literal["settings"][0]
    cfg = configs(first, False)
    expected = verify_eye(first, literal["gaps"], cfg, charts, eyes, physical)
    mutations, rejects = mutated_checks(literal, first, expected, cfg, charts, eyes, physical)
    corrupt_selection = {**first, "selected_null_id": first["selected_null_id"] % 39 + 1}
    mutations += rejects(lambda: verify_selection(corrupt_selection, bulk_shuffled[0]["outputs"]))
    definition = note.split(b"### Follow-up 9 protocol", 1)[1]
    definition = definition.split(b"\n### ", 1)[0].split(b"\n## ", 1)[0].strip()
    result = {
        "command": "python3 -B scripts/work/W175/audit.py",
        "start": start, "end": utc(), "elapsed_seconds": time.perf_counter() - tick,
        "protocol": pin(definition),
        "previous_protocol_hashes_verified": protocols, "eye_replays": eye_replays,
        "null_replays": {"shuffled": shuffled_replays, "bigram_notches": euler_replays,
                         "bigram_teeth": weighted_replays},
        "mismatch_paths_rebuilt": 18 * 14, "wrong_records_rejected": mutations,
    }
    destination = RESULTS / "audit.json"
    destination.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"path": str(destination.relative_to(ROOT)), **pin(destination.read_bytes())}))


if __name__ == "__main__":
    run()
