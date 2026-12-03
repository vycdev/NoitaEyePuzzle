"""Prepare, blind, seal and grade the synthetic-only W167 recovery gate."""

import json
import math
import random
import re
import secrets
import signal
import subprocess
import sys
import unicodedata
from bisect import bisect_right
from collections import Counter, defaultdict
from hashlib import sha256
from itertools import accumulate, permutations, product
from pathlib import Path
from time import perf_counter

import replay
import solver


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
BULK = ROOT / "generated/work_W167/scratch"
RESULT = ROOT / "results/work/W167"
BOOK = ROOT / "data/reference_texts/kalevala_english_pg5186.txt"
NOTE = ROOT / "notes/work/WORK_W167.md"
SCORE = BULK / "scoring.json"
SOURCES = (HERE / "gate.py", HERE / "solver.py", HERE / "replay.py", BOOK)
CALIBRATION_DRAWS = 4096
CALIBRATION_SEED = 167010
DEV_SEED = 167020
WINDOW_CAP = 256
HISTOGRAM_CAP = 8192
EULER_CAP = 256
MINIMUM_CORRECT = 1007
ARMS = ("plant", "histogram", "euler")


def now():
    return subprocess.check_output(["date", "-u", "+%Y-%m-%dT%H:%M:%SZ"], text=True).strip()


def serialize(record):
    return (json.dumps(record, sort_keys=True, indent=2, allow_nan=False) + "\n").encode()


def pin_data(path, data):
    return {"path": str(path.relative_to(ROOT)), "bytes": len(data), "sha256": sha256(data).hexdigest()}


def pin(path):
    return pin_data(path, path.read_bytes())


def put(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("xb") as file:
        file.write(data)
    path.chmod(0o444)
    return pin_data(path, data)


def seal(path, record):
    return put(path, serialize(record))


def load(path):
    return json.loads(path.read_bytes())


def checked(entry):
    path = ROOT / entry["path"]
    data = path.read_bytes()
    if pin_data(path, data) != entry:
        raise ValueError(f"Hash mismatch for {path}")
    return json.loads(data)


def protocol_hash():
    text = NOTE.read_text(encoding="utf-8")
    protocol = text.split("## Test as fixed before running\n", 1)[1].split("\n## What was run\n", 1)[0]
    return sha256(protocol.encode()).hexdigest()


def runes():
    lines = BOOK.read_text(encoding="utf-8-sig").splitlines()
    start, end = lines.index("RUNE I."), lines.index("EPILOGUE")
    headings = [i for i in range(start, end) if re.fullmatch(r"RUNE [IVXL]+\.", lines[i])]
    assert len(headings) == 50
    for index, roman in [(14, "XV"), (15, "XVI"), (19, "XX"), (20, "XXI"),
                         (23, "XXIV"), (24, "XXV"), (48, "XLIX"), (49, "L")]:
        assert lines[headings[index]] == f"RUNE {roman}."
    normalized = []
    for left, right in zip(headings, headings[1:] + [end]):
        assert lines[left + 1].strip()
        text = " ".join(line for line in lines[left + 2:right] if line.strip() != "BOOK II")
        text = re.sub("[^A-Z]+", " ", unicodedata.normalize("NFC", text).upper()).strip()
        normalized.append(text)
    return normalized


def training_table(texts):
    alphabet = solver.ALPHABET
    size = len(alphabet)
    index = {symbol: i for i, symbol in enumerate(alphabet)}
    counts = [0] * size**3
    contexts = [0] * size**2
    for text in texts:
        row = bytes(map(index.__getitem__, text))
        for a, b, c in zip(row, row[1:], row[2:]):
            context = size * a + b
            counts[size * context + c] += 1
            contexts[context] += 1
    return [math.log((count + 1) / (contexts[i // size] + size)) for i, count in enumerate(counts)]


class Windows:
    """Uniform starts pooled across rune boundaries, with windows inside one rune."""

    def __init__(self, texts, first, last):
        self.texts = texts
        self.first = first
        self.starts = {
            n: list(accumulate(len(texts[i]) - n + 1 for i in range(first, last + 1)))
            for n in solver.LENGTHS
        }

    def draw(self, length, rng):
        totals = self.starts[length]
        proposal = rng.randrange(totals[-1])
        rune = bisect_right(totals, proposal)
        start = proposal - (totals[rune - 1] if rune else 0)
        rune += self.first
        return (rune, start, start + length), self.texts[rune][start:start + length]


def overlaps(window, used):
    rune, start, stop = window
    return any(prior_start < stop and start < prior_stop
               for prior_rune, prior_start, prior_stop in used if prior_rune == rune)


def scoring(texts):
    table = training_table(texts[:15])
    windows = Windows(texts, 15, 19)
    rng = random.Random(CALIBRATION_SEED)
    alphabet = {symbol: i for i, symbol in enumerate(solver.ALPHABET)}
    scores = []
    for _ in range(CALIBRATION_DRAWS):
        used = []
        rows = []
        for length in solver.LENGTHS:
            for _ in range(WINDOW_CAP):
                window, text = windows.draw(length, rng)
                if not overlaps(window, used):
                    used.append(window)
                    rows.append(bytes(map(alphabet.__getitem__, text)))
                    break
            else:
                raise RuntimeError("Calibration exhausted window proposals")
        scores.append(solver.trigram_score(rows, table))
    rank = math.ceil(0.05 * len(scores))
    return {
        "table": table, "threshold": sorted(scores)[rank - 1],
        "calibration_rank": rank, "calibration_draws": len(scores),
        "training_characters": sum(map(len, texts[:15])),
        "calibration_characters": sum(map(len, texts[15:20])),
    }


def prepare():
    artifact = scoring(runes())
    seal(SCORE, artifact)
    print("Training and calibration sizes", artifact["training_characters"], artifact["calibration_characters"])
    print("Abstention threshold", artifact["threshold"], flush=True)


def source_encode(text, key):
    width, first, second = key
    occurrences = [0] * 27
    tape = []
    for symbol in text:
        letter = 26 if symbol == " " else ord(symbol) - ord("A")
        tape.append(3 * letter + occurrences[letter] % (5 if letter == 26 else 3))
        occurrences[letter] += 1
    for order in first, second:
        tape = [rank for column in order for rank in tape[column::width]]
    return tape


def no_doubles(body):
    return all(a != b for a, b in zip(body, body[1:]))


def draw_histogram(body, rng):
    shuffled = body.copy()
    for attempt in range(1, HISTOGRAM_CAP + 1):
        rng.shuffle(shuffled)
        if shuffled != body and no_doubles(shuffled):
            return shuffled, attempt
    raise RuntimeError("Histogram null exhausted its shuffle proposals")


def euler_walk(body, rng):
    """Wilson last-exit tree and shuffled exit lists, adapted from W060."""
    edges = list(zip(body, body[1:]))
    exits = defaultdict(list)
    for index, (left, _) in enumerate(edges):
        exits[left].append(index)
    sink = body[-1]
    rooted, tree = {sink}, {}
    for start in exits:
        node = start
        visited = {}
        for _ in range(100_000):
            if node in rooted:
                break
            edge = rng.choice(exits[node])
            visited[node] = edge
            node = edges[edge][1]
        else:
            raise RuntimeError("Euler last-exit walk exhausted its steps")
        node = start
        while node not in rooted:
            rooted.add(node)
            tree[node] = visited[node]
            node = edges[tree[node]][1]
    orders = {}
    for node, outgoing in exits.items():
        free = [edge for edge in outgoing if edge != tree.get(node)]
        rng.shuffle(free)
        if node != sink:
            free.append(tree[node])
        orders[node] = iter(free)
    result = [body[0]]
    for _ in edges:
        result.append(edges[next(orders[result[-1]])][1])
    return result


def draw_euler(body, rng):
    for attempt in range(1, EULER_CAP + 1):
        trail = euler_walk(body, rng)
        if trail != body:
            return trail, attempt
    raise RuntimeError("Euler null exhausted its shuffle proposals")


def draw_plant(width, windows, used, key_rng, source_rng, text_ok=lambda text: True):
    key = [width, key_rng.sample(range(width), width), key_rng.sample(range(width), width)]
    plaintext, ciphertext, spans = [], [], []
    for body_index, length in enumerate(solver.LENGTHS):
        window_rng = random.Random(source_rng.getrandbits(256))
        for attempt in range(1, WINDOW_CAP + 1):
            window, text = windows.draw(length, window_rng)
            if overlaps(window, used) or not text_ok(text):
                continue
            body = source_encode(text, key)
            if no_doubles(body):
                used.append(window)
                spans.append({"rune": window[0] + 1, "start": window[1], "end": window[2], "draws": attempt})
                plaintext.append(text)
                ciphertext.append(body)
                break
        else:
            raise RuntimeError(f"Width {width}, body {body_index + 1} exhausted source proposals")
    return {"key": key, "plaintext": plaintext, "source_windows": spans}, ciphertext


def draw_case(width, windows, used, rng):
    key_rng, source_rng, hist_rng, euler_rng = (
        random.Random(rng.getrandbits(256)) for _ in range(4)
    )
    plant, ciphertext = draw_plant(width, windows, used, key_rng, source_rng)
    controls, proposals = [], {}
    for arm, draw, stream in [("histogram", draw_histogram, hist_rng), ("euler", draw_euler, euler_rng)]:
        draws = [draw(body, random.Random(stream.getrandbits(256))) for body in ciphertext]
        controls.append([body for body, _ in draws])
        proposals[arm] = [attempt for _, attempt in draws]
    return {**plant, "null_draws": proposals}, [ciphertext] + controls


def make_packets(texts, master_seed, development=False):
    seed_rng = random.Random(master_seed)
    composition_rng = random.Random(seed_rng.getrandbits(256))
    id_rng = random.Random(seed_rng.getrandbits(256))
    order_rng = random.Random(seed_rng.getrandbits(256))
    widths = (6,) if development else (5, 5, 6, 6)
    windows = Windows(texts, 20, 23) if development else Windows(texts, 24, 48)
    cases, packets, used = [], [], []
    for width in widths:
        case, arms = draw_case(width, windows, used, composition_rng)
        case["packet_ids"] = {}
        for arm, rows in zip(ARMS, arms):
            identifier = f"{id_rng.getrandbits(96):024x}"
            case["packet_ids"][arm] = identifier
            packets.append({"id": identifier, "ciphertext": rows})
        cases.append(case)
    assert len({packet["id"] for packet in packets}) == len(packets)
    order_rng.shuffle(packets)
    return cases, packets


def solve(packet):
    began = perf_counter()
    command = [sys.executable, "-I", "-B", "-S", str(HERE / "solver.py"), str(SCORE)]
    proc = subprocess.run(command, input=serialize(packet), cwd=BULK, capture_output=True)
    wall = perf_counter() - began
    if proc.returncode:
        result = {
            "id": packet["id"], "status": "cap" if proc.returncode == -signal.SIGXCPU else "error",
            "returncode": proc.returncode, "stderr": proc.stderr.decode(errors="replace"),
        }
    else:
        result = json.loads(proc.stdout)
        assert result["id"] == packet["id"]
    return result, {"wall_seconds": wall, "cpu_seconds": result.pop("cpu_seconds", None)}


def verify_packet(packet, selection, artifact):
    if selection["status"] in ("cap", "error"):
        return {"pass": False}
    assert selection["evaluated_by_width"] == {"5": 14400, "6": 518400}
    rows = packet["ciphertext"]
    candidates, prefix_counts = replay.legal_settings(rows)
    counts = {str(width): sum(key[0] == width for key in candidates) for width in solver.WIDTHS}
    assert selection["legal_by_width"] == counts
    alternatives = len({tuple(text) for text in candidates.values()})
    if candidates:
        ranked = sorted((-replay.score(text, artifact["table"]), key) for key, text in candidates.items())
        negative_score, key = ranked[0]
        score = -negative_score
        width, first, second = key
        assert selection["key"] == [width, list(first), list(second)]
        assert selection["score"] == score
        assert selection["status"] == ("selected" if score >= artifact["threshold"] else "abstained")
        assert replay.validate_key(key) and candidates[key] == selection["plaintext"]
        replayed = [replay.encode(text, key) == body for text, body in zip(selection["plaintext"], rows)]
        assert all(replayed)
    else:
        assert selection["status"] == "no_legal_key"
        replayed = []
    return {"pass": True, "legal_keys": counts, "legal_plaintexts": alternatives,
            "head_filter_counts": {str(width): value for width, value in prefix_counts.items()},
            "body_replays": replayed}


def audit_control(plant, control, arm):
    return [
        len(source) == len(null) and source != null and no_doubles(null)
        and Counter(source) == Counter(null)
        and (arm != "euler" or (source[0], source[-1]) == (null[0], null[-1])
             and Counter(zip(source, source[1:])) == Counter(zip(null, null[1:])))
        for source, null in zip(plant, control)
    ]


def audit_sources(cases):
    source = runes()
    used = set()
    assert Counter(case["key"][0] for case in cases) == {5: 2, 6: 2}
    for case in cases:
        assert len(case["source_windows"]) == len(case["plaintext"]) == len(solver.LENGTHS)
        for span, text, length in zip(case["source_windows"], case["plaintext"], solver.LENGTHS):
            rune, start, end = span["rune"], span["start"], span["end"]
            assert 25 <= rune <= 49 and 0 <= start < end <= len(source[rune - 1])
            assert 1 <= span["draws"] <= WINDOW_CAP
            assert end - start == len(text) == length and source[rune - 1][start:end] == text
            indexed = {(rune, i) for i in range(start, end)}
            assert used.isdisjoint(indexed)
            used.update(indexed)
    return len(used)


def preflight():
    geometry_checks, tiny_candidates = 0, 0
    for width in (2, 3, 4):
        orders = list(permutations(range(width)))
        for length in range(4 * width + 2):
            for first, second in product(orders, repeat=2):
                a = solver.inverse_map(length, first)
                b = solver.inverse_map(length, second)
                forward = replay.forward(replay.forward(range(length), first), second)
                inverse = replay.undo(replay.undo(range(length), second), first)
                assert inverse == [b[i] for i in a]
                assert [forward[i] for i in inverse] == list(range(length))
                geometry_checks += 1
        for text in (["AB A A B", "BCAA  CCABA"], ["A" * 9, " " * 11], ["ABC BCA ABC", "AAABB"]):
            key = (width, orders[-1], orders[1])
            ciphertext = [source_encode(body, key) for body in text]
            assert replay.decode_all(ciphertext, key) == text
            expected = {}
            for first, second in product(orders, repeat=2):
                candidate = (width, first, second)
                decoded = replay.decode_all(ciphertext, candidate)
                if decoded is not None:
                    expected[candidate] = decoded
                tiny_candidates += 1
            counts = {}
            actual = {
                candidate: ["".join(solver.ALPHABET[i] for i in row) for row in decoded]
                for candidate, decoded in solver.candidate_keys(
                    [bytes(row) for row in ciphertext], [width], lambda: False, counts
                )
            }
            assert counts == {width: len(orders)**2}
            assert actual == expected == replay.legal_settings(ciphertext, (width,))[0]
    trail = [0, 1, 0, 2, 0, 3]
    draws = [euler_walk(trail, random.Random(seed)) for seed in range(32)]
    assert set(map(tuple, draws)) == {tuple(trail), (0, 2, 0, 1, 0, 3)}
    assert all(audit_control([trail], [row], "euler") == [True] for row in draws if row != trail)
    return {"geometry_pairs": geometry_checks, "tiny_ciphertext_keys": tiny_candidates, "euler_draws": len(draws)}


def development():
    cases, packets = make_packets(runes(), DEV_SEED, development=True)
    case = cases[0]
    artifact = load(SCORE)
    selected, timing, verification = {}, {}, {}
    for packet in packets:
        identifier = packet["id"]
        selected[identifier], timing[identifier] = solve(packet)
        verification[identifier] = verify_packet(packet, selected[identifier], artifact)
    assert selected[case["packet_ids"]["plant"]]["plaintext"] == case["plaintext"]
    seal(BULK / "development.json", {"case": case, "packets": packets, "selections": selected})
    seal(RESULT / "development.json", {
        "utc": now(), "preflight": preflight(), "timing": timing, "replay": verification,
        "ids": case["packet_ids"], "key": case["key"], "source_windows": case["source_windows"],
        "statuses": {identifier: value["status"] for identifier, value in selected.items()},
    })
    print("Development", {arm: selected[case["packet_ids"][arm]]["status"] for arm in ARMS}, flush=True)


def freeze():
    assert load(SCORE) == scoring(runes())
    seal(RESULT / "freeze.json", {
        "utc": now(), "protocol_sha256": protocol_hash(), "inputs": [pin(path) for path in SOURCES],
        "scoring": pin(SCORE), "development_receipt": pin(RESULT / "development.json"),
        "cutoff_audit": pin(RESULT / "cutoff_audit.json"),
        "python": sys.version, "widths": solver.WIDTHS, "lengths": solver.LENGTHS,
        "keys_per_packet": solver.MENU, "cpu_seconds_per_packet": solver.CPU_LIMIT,
        "minimum_correct": MINIMUM_CORRECT, "required_plants": 3, "required_clean_nulls": 8,
        "source_proposals_per_body": WINDOW_CAP, "histogram_proposals_per_body": HISTOGRAM_CAP,
        "euler_proposals_per_body": EULER_CAP, "threshold": load(SCORE)["threshold"],
    })


def frozen():
    record = load(RESULT / "freeze.json")
    assert record["protocol_sha256"] == protocol_hash()
    for entry in record["inputs"] + [record["scoring"], record["development_receipt"], record["cutoff_audit"]]:
        assert pin(ROOT / entry["path"]) == entry
    return record


def grade(cases, packets, selections, audit, artifact):
    source_cells = audit_sources(cases)
    packet_by_id = {packet["id"]: packet for packet in packets}
    reviews = {row["id"]: row["readable_bodies"] for row in audit}
    assert set(reviews) == set(packet_by_id) == set(selections) and len(audit) == len(packets)
    for identifier, indices in reviews.items():
        assert indices == sorted(set(indices)) and all(i in range(1, 10) for i in indices)
        assert not indices or "plaintext" in selections[identifier]
    replayed = {
        identifier: verify_packet(packet, selections[identifier], artifact)
        for identifier, packet in packet_by_id.items()
    }
    qualified = clean = 0
    records = []
    for case in cases:
        plant_id = case["packet_ids"]["plant"]
        plant_rows = packet_by_id[plant_id]["ciphertext"]
        actual = case["plaintext"]
        expected_key = case["key"]
        original_replay = [replay.encode(text, expected_key) == row for text, row in zip(actual, plant_rows)]
        assert replay.validate_key(expected_key) and all(original_replay)
        assert replay.decode_all(plant_rows, expected_key) == actual
        selected = selections[plant_id]
        used_ranks = {rank for body in plant_rows for rank in body}
        recovered = selected.get("plaintext")
        differences = [
            [[i, a, b] for i, (a, b) in enumerate(zip(text, output)) if a != b]
            for text, output in zip(actual, recovered)
        ] if recovered is not None else None
        correct = (sum(solver.LENGTHS) - sum(map(len, differences))) if differences is not None else 0
        recovered_replay = replayed[plant_id].get("body_replays", [])
        certified = len(recovered_replay) == 9 and all(recovered_replay) and all(original_replay)
        unique = replayed[plant_id].get("legal_plaintexts") == 1
        exact = differences is not None and not any(differences)
        passes = (selected["status"] == "selected" and certified and correct >= MINIMUM_CORRECT
                  and (exact or not unique))
        qualified += passes
        nulls = {}
        for arm in ("histogram", "euler"):
            identifier = case["packet_ids"][arm]
            valid = audit_control(plant_rows, packet_by_id[identifier]["ciphertext"], arm)
            passes_null = len(valid) == 9 and all(valid) and replayed[identifier]["pass"] and not reviews[identifier]
            clean += passes_null
            nulls[arm] = {"id": identifier, "clean": passes_null, "matched_by_body": valid,
                          "readable_bodies": reviews[identifier], "draws": case["null_draws"][arm]}
        records.append({
            "plant_id": plant_id, "planted_key": expected_key, "selected_key": selected.get("key"),
            "exact_key": selected.get("key") == expected_key, "exact_text": exact,
            "correct_characters": correct, "ciphertext_equivalent": certified,
            "difference_positions": differences, "unique_plaintext": unique, "qualified": passes,
            "planted_body_replays": original_replay, "readable_bodies": reviews[plant_id],
            "source_windows": case["source_windows"], "nulls": nulls,
            "rank_support": len(used_ranks), "absent_ranks": sorted(set(range(83)) - used_ranks),
        })
    return {
        "gate": "passed" if qualified >= 3 and clean == 8 else "failed",
        "qualified_plants": qualified, "clean_nulls": clean, "cases": records,
        "nonoverlapping_source_cells": source_cells, "independent_replay": replayed,
    }


def run():
    freeze_info = frozen()
    if any((RESULT / name).exists() for name in ("release.json", "construction_failure.json")):
        raise FileExistsError("The frozen gate already generated its cohort")
    seed = secrets.randbits(256)
    try:
        cases, packets = make_packets(runes(), seed)
    except RuntimeError as error:
        seal(RESULT / "construction_failure.json", {"utc": now(), "seed": seed, "error": str(error)})
        raise
    private = serialize({"seed": seed, "cases": cases})
    packet_pins = [seal(BULK / "packets" / (packet["id"] + ".json"), packet) for packet in packets]
    release = seal(RESULT / "release.json", {
        "utc": now(), "freeze": pin(RESULT / "freeze.json"),
        "answer_sha256": sha256(private).hexdigest(), "packets": packet_pins,
    })
    selections, timing, output_pins = {}, {}, []
    for packet in packets:
        identifier = packet["id"]
        selections[identifier], timing[identifier] = solve(packet)
        output_pins.append(seal(BULK / "selections" / (identifier + ".json"), selections[identifier]))
        print(len(selections), "of", len(packets), identifier, selections[identifier]["status"], flush=True)
    selection_seal = seal(RESULT / "selection_seal.json", {
        "utc": now(), "release": release, "outputs": output_pins, "timing": timing,
    })
    print("Anonymous selections are sealed. Supply the sealed readability review, then enter grade.", flush=True)
    if input() != "grade":
        raise RuntimeError("Gate stopped with no answer reveal")
    review_path = RESULT / "readability.json"
    review = load(review_path)
    assert review["selection_seal"] == selection_seal
    for entry in output_pins:
        checked(entry)
    receipt = grade(cases, packets, selections, review["outputs"], checked(freeze_info["scoring"]))
    answers = put(BULK / "answers.json", private)
    seal(RESULT / "receipt.json", {
        **receipt, "utc": now(), "answer": answers, "revealed_seed": seed,
        "selection_seal": selection_seal, "readability_review": pin(review_path),
        "selections": [{name: value for name, value in row.items() if name != "plaintext"}
                       for row in selections.values()],
    })
    print(receipt["gate"], receipt["qualified_plants"], "qualified plants and", receipt["clean_nulls"], "clean nulls")


def restore(entry, record):
    path = ROOT / entry["path"]
    data = serialize(record)
    assert pin_data(path, data) == entry
    if not path.exists():
        put(path, data)
    else:
        checked(entry)


def reproduce():
    freeze_info = load(RESULT / "freeze.json")
    restore(freeze_info["scoring"], scoring(runes()))
    frozen()
    release = load(RESULT / "release.json")
    selection = load(RESULT / "selection_seal.json")
    review = load(RESULT / "readability.json")
    receipt = load(RESULT / "receipt.json")
    assert release["freeze"] == pin(RESULT / "freeze.json")
    assert selection["release"] == pin(RESULT / "release.json")
    assert review["selection_seal"] == receipt["selection_seal"] == pin(RESULT / "selection_seal.json")
    assert receipt["readability_review"] == pin(RESULT / "readability.json")
    seed = receipt["revealed_seed"]
    cases, packets = make_packets(runes(), seed)
    assert len(packets) == len(release["packets"]) == len(selection["outputs"]) == 12
    assert receipt["answer"]["sha256"] == release["answer_sha256"]
    restore(receipt["answer"], {"seed": seed, "cases": cases})
    selections = {}
    for packet, expected_packet, expected_output in zip(packets, release["packets"], selection["outputs"]):
        restore(expected_packet, packet)
        output, _ = solve(packet)
        restore(expected_output, output)
        selections[packet["id"]] = output
    repeated = grade(cases, packets, selections, review["outputs"], load(SCORE))
    assert all(receipt[name] == value for name, value in repeated.items())
    print("Reproduced all twelve packets, sealed selections and independently graded outcomes", flush=True)


if __name__ == "__main__":
    {"prepare": prepare, "develop": development, "freeze": freeze, "run": run, "reproduce": reproduce}[sys.argv[1]]()
