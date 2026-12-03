"""Freeze, release, seal and grade the synthetic-only W060 gate."""

from collections import defaultdict
from hashlib import sha256
import json
from pathlib import Path
import random
import re
import secrets
import signal
import subprocess
import sys
from time import perf_counter
import unicodedata

import replay
import solver


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
BULK = ROOT / "generated/work_W060"
RESULT = ROOT / "results/work/W060"
NOTE = ROOT / "notes/work/WORK_W060.md"
EDITIONS = {
    "EN": ROOT / "data/reference_texts/kalevala_english_pg5186.txt",
    "FI": ROOT / "data/reference_texts/kalevala_finnish_pg7000.txt",
}
PEERS = (HERE / "gate.py", HERE / "solver.py", HERE / "replay.py")
PROPOSALS = 256
REQUIRED = 1007


def now():
    return subprocess.check_output(["date", "-u", "+%Y-%m-%dT%H:%M:%SZ"], text=True).strip()


def json_bytes(record):
    return (json.dumps(record, ensure_ascii=False, indent=2, sort_keys=True) + "\n").encode("utf-8")


def seal(path, content):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("xb") as output:
        output.write(content)
    path.chmod(0o444)
    return pin(path)


def seal_json(path, record):
    return seal(path, json_bytes(record))


def pin(path):
    content = path.read_bytes()
    return {"path": str(path.relative_to(ROOT)), "sha256": sha256(content).hexdigest(), "bytes": len(content)}


def protocol_hash():
    note = NOTE.read_text(encoding="utf-8")
    body = note.split("## Test as fixed before running\n", 1)[1].split("## What was run\n", 1)[0]
    return sha256(body.encode("utf-8")).hexdigest()


def normalize(lines):
    text = unicodedata.normalize("NFC", " ".join(lines)).upper()
    text = re.sub("[^" + re.escape(solver.ALPHABET) + "]+", " ", text)
    return re.sub(" +", " ", text).strip()


def halves(language):
    lines = EDITIONS[language].read_text(encoding="utf-8-sig").splitlines()
    if language == "EN":
        stanza = re.compile(r"RUNE [IVXL]+\.")
        end = lines.index("EPILOGUE")
        first = lines.index("RUNE I.")
        skip = 2  # Rune heading and subtitle.
    else:
        stanza = re.compile(r"\s*[^\W\d_]+ runo", re.UNICODE)
        end = next(i for i, line in enumerate(lines) if line.startswith("*** END OF"))
        first = lines.index("  Ensimmäinen runo")
        skip = 1
    starts = [i for i in range(first, end) if stanza.fullmatch(lines[i])]
    assert len(starts) == 50 and starts[0] == first
    assert lines[starts[25]].strip() == {"EN": "RUNE XXVI.", "FI": "Kuudeskolmatta runo"}[language]
    verse = [lines[lo + skip:hi] for lo, hi in zip(starts, starts[1:] + [end])]
    chart = {letter: i for i, letter in enumerate(solver.ALPHABET)}
    return tuple(bytes(chart[c] for c in normalize(line for rune in runes for line in rune))
                 for runes in (verse[:25], verse[25:]))


def encrypt_ranks(ranks, key):
    phase, slope, intercept = key
    return [(slope * p + intercept + g) % solver.MODULUS
            for p, g in zip(ranks, solver.gear_offsets(phase, len(ranks)))]


def euler_draw(body, rng):
    """Port the Trail last-exit sampler from scripts/oc2052_euler.py."""
    edges = list(zip(body, body[1:]))
    exits = defaultdict(list)
    for edge, (left, _) in enumerate(edges):
        exits[left].append(edge)

    sink = body[-1]
    rooted = {sink}
    tree = {}
    for start in exits:
        # Wilson's directed walk with loop erasure represented by last visits.
        visited = {}
        current = start
        while current not in rooted:
            edge = rng.choice(exits[current])
            visited[current] = edge
            current = edges[edge][1]
        current = start
        while current not in rooted:
            rooted.add(current)
            tree[current] = visited[current]
            current = edges[tree[current]][1]

    orders = {}
    for node, outgoing in exits.items():
        order = [edge for edge in outgoing if edge != tree.get(node)]
        rng.shuffle(order)
        if node != sink:
            order.append(tree[node])
        orders[node] = iter(order)
    result = [body[0]]
    for _ in edges:
        result.append(edges[next(orders[result[-1]])][1])
    return result


def preflight():
    assert len(set(solver.ALPHABET)) == 83 and solver.ALPHABET == replay.CHART
    samples = (b"\x00", bytes(range(83)), bytes(range(83)) + bytes(range(53)))
    for phase in range(17):
        for slope, intercept in [(1, 0), (41, 29), (82, 82)]:
            for sample in samples:
                key = (phase, slope, intercept)
                text = "".join(solver.ALPHABET[p] for p in sample)
                cipher = encrypt_ranks(sample, key)
                assert replay.encode(text, key) == cipher
                chart = solver.inverse_chart(pow(slope, -1, 83), intercept)
                adjusted = bytes((c - g) % 83 for c, g in zip(cipher, solver.gear_offsets(phase, len(cipher))))
                assert adjusted.translate(chart) == sample
    trail = [0, 1, 0, 2, 0, 3]
    draws = [euler_draw(trail, random.Random(i)) for i in range(16)]
    assert all(replay.same_trail(trail, other) for other in draws)
    assert len({tuple(other) for other in draws}) == 2
    return {"encoder_decoder_round_trips": 153, "toy_trail_draws": 16}


def freeze():
    for language in EDITIONS:
        first, heldout = halves(language)
        table = solver.likelihood_table(first)
        if sys.byteorder != "little":
            table.byteswap()
        seal(BULK / (language + ".f64"), table.tobytes())
        print(language, "training chars", len(first), "held-out chars", len(heldout), flush=True)
    paths = (*PEERS, *EDITIONS.values(), BULK / "EN.f64", BULK / "FI.f64")
    return seal_json(RESULT / "freeze.json", {
        "utc": now(), "protocol_section_sha256": protocol_hash(), "inputs": [pin(path) for path in paths],
        "python": sys.version, "keys_per_packet": solver.MENU_SIZE, "cpu_seconds_per_packet": solver.CPU_LIMIT,
        "lengths": solver.LENGTHS, "source_proposals_per_body": PROPOSALS, "minimum_correct": REQUIRED,
    })


def checked_freeze():
    record = json.loads((RESULT / "freeze.json").read_bytes())
    assert record["protocol_section_sha256"] == protocol_hash()
    for item in record["inputs"]:
        assert pin(ROOT / item["path"]) == item
    return record


def draw_plant(heldout, rng):
    key = [rng.randrange(17), rng.randrange(1, 83), rng.randrange(83)]
    windows, plaintext, ciphertext, proposals = [], [], [], []
    for length in solver.LENGTHS:
        for attempt in range(1, PROPOSALS + 1):
            lo = rng.randrange(len(heldout) - length + 1)
            hi = lo + length
            if any(lo < prior_hi and prior_lo < hi for prior_lo, prior_hi in windows):
                continue
            ranks = heldout[lo:hi]
            body = encrypt_ranks(ranks, key)
            if any(a == b for a, b in zip(body, body[1:])):
                continue
            windows.append([lo, hi])
            proposals.append(attempt)
            plaintext.append("".join(solver.ALPHABET[p] for p in ranks))
            ciphertext.append(body)
            break
        else:
            raise RuntimeError(f"Body {len(windows) + 1} exhausted the 256 position proposals")
    assert replay.verify_text(plaintext, key, ciphertext)
    return {"key": key, "windows": windows, "plaintext": plaintext, "proposals": proposals}, ciphertext


def make_packets(seeds):
    ids = random.Random(seeds["id_seed"])
    ordering = random.Random(seeds["order_seed"])
    cases = []
    packets = []
    for language in EDITIONS:
        _, heldout = halves(language)
        for repeat in range(2):
            source_seed, null_seed = seeds[language][repeat]
            plant, ciphertext = draw_plant(heldout, random.Random(source_seed))
            nulls = random.Random(null_seed)
            control = [euler_draw(body, random.Random(nulls.getrandbits(256))) for body in ciphertext]
            plant_id = f"{ids.getrandbits(96):024x}"
            null_id = f"{ids.getrandbits(96):024x}"
            cases.append({"edition": language, "plant_id": plant_id, "null_id": null_id, **plant})
            packets.extend([
                {"id": plant_id, "ciphertext": ciphertext}, {"id": null_id, "ciphertext": control},
            ])
    assert len({packet["id"] for packet in packets}) == 8
    ordering.shuffle(packets)
    return cases, packets


def solve_packet(packet_pin):
    began = perf_counter()
    python = [sys.executable, "-I", "-B", "-S", str(HERE / "solver.py")]
    paths = [ROOT / packet_pin["path"], BULK / "EN.f64", BULK / "FI.f64"]
    process = subprocess.run(python + list(map(str, paths)), cwd=BULK, capture_output=True, text=True)
    identifier = paths[0].stem
    if process.returncode == 0:
        selected = json.loads(process.stdout)
        assert selected["id"] == identifier
    else:
        selected = {
            "id": identifier, "status": "cap" if process.returncode == -signal.SIGXCPU else "error",
            "returncode": process.returncode, "stderr": process.stderr,
        }
    selected["wall_seconds"] = perf_counter() - began
    return selected


def grade(cases, packets, selections, audit):
    packets = {packet["id"]: packet["ciphertext"] for packet in packets}
    review = {row["id"]: row["readable_bodies"] for row in audit}
    assert set(review) == set(packets) and len(audit) == len(packets)
    plant_successes, clean_nulls = 0, 0
    graded = []
    for case in cases:
        plant_id, null_id = case["plant_id"], case["null_id"]
        ciphertext, control = packets[plant_id], packets[null_id]
        original_replay = replay.verify_text(case["plaintext"], case["key"], ciphertext)
        same = [replay.same_trail(a, b) for a, b in zip(ciphertext, control)]
        changed = sum(a != b for a, b in zip(ciphertext, control))
        null_valid = all(same) and changed > 0
        plant, null = selections[plant_id], selections[null_id]
        plant_replay = plant["status"] == "complete" and replay.verify_text(plant["plaintext"], plant["key"], ciphertext)
        null_replay = null["status"] == "complete" and replay.verify_text(null["plaintext"], null["key"], control)
        exact = plant_replay and case["plaintext"] == plant["plaintext"]
        correct = [sum(a == b for a, b in zip(p, q)) for p, q in zip(case["plaintext"], plant["plaintext"])] if plant_replay else None
        qualified = original_replay and plant_replay and sum(correct) >= REQUIRED
        plant_successes += qualified
        clean_nulls += null_valid and null_replay and not review[null_id]
        graded.append({
            "edition": case["edition"], "plant_id": plant_id, "null_id": null_id, "planted_key": case["key"],
            "recovered_key": plant.get("key"), "correct_by_body": correct, "exact_plaintext": exact,
            "exact_key": case["key"] == plant.get("key"), "qualified": qualified, "windows": case["windows"],
            "source_proposals": case["proposals"], "original_replay": original_replay,
            "recovered_replay": plant_replay, "null_replay": null_replay, "null_valid": null_valid,
            "equivalence_witness": original_replay and plant_replay, "null_preserved_trails": same,
            "null_changed_bodies": changed, "plant_readable_bodies": review[plant_id], "null_readable_bodies": review[null_id],
        })
    return {"plants_qualified": plant_successes, "nulls_clean": clean_nulls, "cases": graded,
            "gate": "passed" if plant_successes >= 3 and clean_nulls == 4 else "failed"}


def run():
    checked_freeze()
    controls = preflight()
    seeds = {edition: [[secrets.randbits(256) for _ in range(2)] for _ in range(2)] for edition in EDITIONS}
    seeds.update(id_seed=secrets.randbits(256), order_seed=secrets.randbits(256))
    try:
        cases, packets = make_packets(seeds)
    except RuntimeError as error:
        seal_json(BULK / "construction_failure.json", {"utc": now(), "seeds": seeds, "error": str(error)})
        raise
    private = json_bytes({"seeds": seeds, "cases": cases})
    packet_pins = [seal_json(BULK / "packets" / (packet["id"] + ".json"), packet) for packet in packets]
    release = seal_json(RESULT / "release.json", {
        "utc": now(), "answer_commitment": sha256(private).hexdigest(), "packets": packet_pins,
        "freeze": pin(RESULT / "freeze.json"), "preflight": controls,
    })
    selected = {}
    selection_pins = []
    for index, packet_pin in enumerate(packet_pins, 1):
        result = solve_packet(packet_pin)
        identifier = result["id"]
        selected[identifier] = result
        selection_pins.append(seal_json(BULK / "selected" / (identifier + ".json"), result))
        print(index, "of 8", identifier, result["status"], flush=True)

    selection = seal_json(RESULT / "selection_seal.json", {
        "utc": now(), "release": release, "outputs": selection_pins,
    })
    print("All outputs sealed. Supply an anonymous readability review, then enter grade.", flush=True)
    if input() != "grade":
        raise RuntimeError("Gate closed without revealing answers")
    readability_path = RESULT / "readability.json"
    review = json.loads(readability_path.read_bytes())
    assert review["selection_seal"] == selection
    for item in selection_pins:
        assert pin(ROOT / item["path"]) == item
    report = grade(cases, packets, selected, review["outputs"])
    answers = seal(BULK / "answers.json", private)
    assert answers["sha256"] == json.loads((RESULT / "release.json").read_bytes())["answer_commitment"]
    report.update({
        "utc": now(), "answer_file": answers, "selection_seal": selection, "readability_review": pin(readability_path),
        "solver_runs": [{key: value for key, value in result.items() if key != "plaintext"}
                        for result in selected.values()],
    })
    seal_json(RESULT / "receipt.json", report)
    print(report["gate"], report["plants_qualified"], "qualifying plants and", report["nulls_clean"], "clean nulls", flush=True)


def verify():
    checked_freeze()
    release = json.loads((RESULT / "release.json").read_bytes())
    selection = json.loads((RESULT / "selection_seal.json").read_bytes())
    review = json.loads((RESULT / "readability.json").read_bytes())
    receipt = json.loads((RESULT / "receipt.json").read_bytes())
    answers = (BULK / "answers.json").read_bytes()
    assert sha256(answers).hexdigest() == release["answer_commitment"]
    private = json.loads(answers)
    cases, packets = make_packets(private["seeds"])
    assert cases == private["cases"]
    for packet, expected_pin in zip(packets, release["packets"]):
        path = ROOT / expected_pin["path"]
        assert path.read_bytes() == json_bytes(packet) and pin(path) == expected_pin
    selections = {}
    for expected_pin in selection["outputs"]:
        path = ROOT / expected_pin["path"]
        assert pin(path) == expected_pin
        result = json.loads(path.read_bytes())
        selections[result["id"]] = result
    assert set(selections) == {packet["id"] for packet in packets}
    assert selection["release"] == pin(RESULT / "release.json")
    assert receipt["selection_seal"] == review["selection_seal"] == pin(RESULT / "selection_seal.json")
    assert receipt["readability_review"] == pin(RESULT / "readability.json")
    regenerated = grade(cases, packets, selections, review["outputs"])
    assert all(receipt[key] == value for key, value in regenerated.items())
    print("Verified edition and code pins, seed replay, anonymous output seals, and independent grading")


if __name__ == "__main__":
    {"freeze": freeze, "run": run, "verify": verify}[sys.argv[1]]()
