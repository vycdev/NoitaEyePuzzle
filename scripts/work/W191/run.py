"""Run the frozen W167 Eye selector once, with pin and framing checks."""

import csv
import json
import random
import subprocess
import sys
from collections import Counter
from hashlib import sha256
from itertools import cycle, islice, product
from pathlib import Path
from time import perf_counter


ROOT = Path(__file__).resolve().parents[3]
BULK = ROOT / "generated/work_W191"
RESULT = ROOT / "results/work/W191"
GATE_RESULTS = Path("results/work/W167")
FROZEN_SCRIPT = Path("scripts/work/W167")
SCORE = Path("generated/work_W167/scratch/scoring.json")
BOOK = Path("data/reference_texts/kalevala_english_pg5186.txt")
NAMES = ("east1", "west1", "east2", "west2", "east3", "west3", "east4", "west4", "east5")
PANELS = ("E1", "W1", "E2", "W2", "E3", "W3", "E4", "W4", "E5")
LENGTHS = (98, 102, 117, 101, 136, 123, 118, 119, 113)
MENU = {"5": 14_400, "6": 518_400}
COMMAND = ["python3", "-I", "-B", "-S", str(FROZEN_SCRIPT / "solver.py"), str(SCORE)]


def require(condition, detail):
    if not condition:
        raise ValueError(detail)


def now():
    return subprocess.check_output(["date", "-u", "+%Y-%m-%dT%H:%M:%SZ"], text=True).strip()


def pin(root, relative):
    data = (root / relative).read_bytes()
    return {"path": str(relative), "bytes": len(data), "sha256": sha256(data).hexdigest()}


def load(path):
    return json.loads(path.read_bytes())


def write(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("xb") as file:
        file.write(data)
    path.chmod(0o444)


def json_bytes(record):
    return (json.dumps(record, indent=2, allow_nan=False) + "\n").encode()


def verify_freeze():
    freeze_path = GATE_RESULTS / "freeze.json"
    freeze = load(ROOT / freeze_path)
    protocol = (ROOT / "notes/work/WORK_W167.md").read_text(encoding="utf-8")
    protocol = protocol.split("## Test as fixed before running\n", 1)[1].split("\n## What was run\n", 1)[0]
    require(sha256(protocol.encode()).hexdigest() == freeze["protocol_sha256"], "Protocol digest mismatch")

    sources = [FROZEN_SCRIPT / name for name in ("gate.py", "solver.py", "replay.py")] + [BOOK]
    require([pin(ROOT, path) for path in sources] == freeze["inputs"], "Frozen input digest mismatch")
    for field in ("development_receipt", "cutoff_audit"):
        name = "development" if field == "development_receipt" else field
        require(pin(ROOT, GATE_RESULTS / (name + ".json")) == freeze[field], f"{name} digest mismatch")
    require(freeze["scoring"]["path"] == str(SCORE), "Unexpected score artifact path")
    require(tuple(freeze["lengths"]) == LENGTHS and freeze["widths"] == [5, 6]
            and freeze["keys_per_packet"] == sum(MENU.values()) and freeze["cpu_seconds_per_packet"] == 180
            and freeze["threshold"] == -1.8944972648539065, "Frozen search settings differed")

    paths = {name: GATE_RESULTS / (name + ".json")
             for name in ("release", "selection_seal", "readability", "receipt")}
    release, seal, readability, receipt = [load(ROOT / path) for path in paths.values()]
    seal_pin = pin(ROOT, paths["selection_seal"])
    require(release["freeze"] == pin(ROOT, freeze_path)
            and seal["release"] == pin(ROOT, paths["release"])
            and readability["selection_seal"] == receipt["selection_seal"] == seal_pin
            and receipt["readability_review"] == pin(ROOT, paths["readability"]), "Gate receipt chain mismatch")
    require(freeze["utc"] <= release["utc"] <= seal["utc"] <= readability["utc"] <= receipt["utc"],
            "Gate records out of order")
    require(receipt["gate"] == "passed" and receipt["qualified_plants"] == 4
            and sum(case["exact_text"] for case in receipt["cases"]) == 4 and receipt["clean_nulls"] == 8,
            "W167 gate decision differed")

    origin = ROOT
    rebuilt = not (ROOT / SCORE).exists()
    if rebuilt:
        origin = BULK / "isolated"
        for path in sources:
            if not (origin / path).exists():
                write(origin / path, (ROOT / path).read_bytes())
        require([pin(origin, path) for path in sources] == freeze["inputs"], "Staged inputs differed")
        if not (origin / SCORE).exists():
            subprocess.run(["python3", "-B", str(FROZEN_SCRIPT / "gate.py"), "prepare"], cwd=origin, check=True)
    score_pin = pin(origin, SCORE)
    require(score_pin == freeze["scoring"], "Score artifact digest mismatch")
    score = load(origin / SCORE)
    require(score["threshold"] == freeze["threshold"] and len(score["table"]) == 27**3,
            "Score table or cutoff differed")
    evidence = {"freeze": pin(ROOT, freeze_path), "protocol_sha256": freeze["protocol_sha256"],
                "inputs": freeze["inputs"], "score": score_pin, "score_rebuilt": rebuilt,
                "threshold": score["threshold"], "qualified_plants": receipt["qualified_plants"],
                "clean_nulls": receipt["clean_nulls"], "python_matches_freeze": sys.version == freeze["python"]}
    return origin, score, evidence


def formula(hist):
    quotient, remainder = divmod(sum(hist), len(hist))
    return tuple(quotient + (i < remainder) for i in range(len(hist)))


def literal(hist):
    hits = Counter(islice(cycle(range(len(hist))), sum(hist)))
    return tuple(hits[i] for i in range(len(hist)))


def differs(row, block, count_vector):
    hist = tuple(row.count(rank) for rank in block)
    return hist != count_vector(hist)


def no_doubles(row):
    return all(a != b for a, b in zip(row, row[1:]))


def qualify(replay):
    tested = {}
    for width in (3, 5):
        count = 0
        for hist in product(range(3), repeat=width):
            require(formula(hist) == literal(hist), "Small histogram controls disagreed")
            count += 1
        tested[width] = count

    rng = random.Random(191)
    all_ranks = {}
    for width in (5, 6):
        key = (width, tuple(reversed(range(width))), (*range(1, width), 0))
        used = set()
        for size in LENGTHS:
            for _ in range(256):
                text = "".join(rng.choices(replay.SYMBOLS, k=size))
                row = replay.encode(text, key)
                if no_doubles(row):
                    break
            else:
                raise ValueError("Synthetic positive exhausted draws")
            require(replay.decode_all([row], key) == [text], "Synthetic grid replay differed")
            for block in replay.BLOCKS:
                require(not differs(row, block, formula) and not differs(row, block, literal),
                        "Synthetic positive failed tag counts")
            used.update(row)
        all_ranks[width] = len(used)

    probes = ([0, 3, 1], [0, 3, 2], [0, 3, 0])
    results = [any(differs(row, block, formula) for block in replay.BLOCKS) for row in probes]
    check = [any(differs(row, block, literal) for block in replay.BLOCKS) for row in probes]
    require(results == check == [False, True, True] and all(map(no_doubles, probes)), "Altered-tag control failed")
    return {"small_histograms": tested, "exact_synthetic_bodies": 18,
            "synthetic_ranks_by_width": all_ranks, "altered_tag_negatives": 2}


def frame_inputs():
    messages = load(ROOT / "data/derived/messages.json")["messages"]
    require(set(messages) == set(NAMES), "JSON message set differed")
    json_rows = [messages[name]["values"] for name in NAMES]
    indexed = {name: {} for name in NAMES}
    with (ROOT / "data/derived/trigrams.csv").open(encoding="utf-8", newline="") as handle:
        for cell in csv.DictReader(handle):
            index = int(cell["index"])
            message = indexed[cell["message"]]
            require(index not in message, "Duplicate raw CSV index")
            digits = cell["digits_base5"]
            require(len(digits) == 3 and all(digit in "01234" for digit in digits), "Invalid base-five trigram")
            message[index] = (int(cell["value"]), int(digits, 5))

    csv_rows, digit_rows = [], []
    for name, length in zip(NAMES, LENGTHS):
        message = indexed[name]
        require(set(message) == set(range(length + 1)), f"Missing or extra CSV indices for {name}")
        value_row, digit_row = zip(*(message[i] for i in range(length + 1)))
        csv_rows.append(list(value_row))
        digit_rows.append(list(digit_row))
    require(json_rows == csv_rows == digit_rows, "Complete JSON, CSV and base-five readings differed")
    frames = [row[0] for row in json_rows]
    bodies = [row[1:] for row in json_rows]
    require(tuple(map(len, bodies)) == LENGTHS, "Unexpected framed lengths")
    require(all(type(rank) is int and rank in range(83) for body in bodies for rank in body), "Rank out of domain")
    require(all(map(no_doubles, bodies)), "Adjacent equal ranks in body")
    return bodies, frames, json_rows, csv_rows, [row[1:] for row in digit_rows]


def tag_certificate(bodies, digit_bodies, replay):
    diagnoses = []
    for panel, body, digit_body in zip(PANELS, bodies, digit_bodies):
        counts = Counter(body)
        witnesses = []
        for symbol, block in replay.RANKS.items():
            found = tuple(counts[rank] for rank in block)
            needed = formula(found)
            alternate = tuple(digit_body.count(rank) for rank in block)
            require(found == alternate and needed == literal(alternate), f"Tag count replay differed for {panel}")
            if found != needed:
                excess = sum(max(0, a - b) for a, b in zip(found, needed))
                witnesses.append({"symbol": symbol, "ranks": block, "observed": found, "required": needed,
                                  "excess": excess})
        diagnoses.append({"panel": panel, "mismatched_blocks": len(witnesses),
                          "minimum_substitutions_preserving_block_totals": sum(w["excess"] for w in witnesses),
                          "witnesses": witnesses})
    return diagnoses


def verify_selection(output, bodies, frames, json_rows, csv_rows, score, replay):
    require(output["id"] == "W191" and output["status"] in {"selected", "abstained", "no_legal_key", "cap"},
            "Unexpected output ID or status")
    if output["status"] == "cap":
        return []
    require(output["evaluated_by_width"] == MENU and output["cpu_seconds"] < 180, "Incomplete frozen enumeration")
    if output["status"] == "no_legal_key":
        require(output["legal_by_width"] == dict.fromkeys(MENU, 0)
                and {"key", "plaintext", "score"}.isdisjoint(output), "Inconsistent empty selection")
        return []
    key, text = output["key"], output["plaintext"]
    require(replay.validate_key(key) and tuple(map(len, text)) == LENGTHS, "Invalid selected key or text lengths")
    require(replay.decode_all(bodies, key) == text, "Literal inverse or exact tag replay differed")
    raw = [[head] + replay.encode(row, key) for head, row in zip(frames, text)]
    require(raw == json_rows == csv_rows, "Re-encryption with restored frames differed")
    require(replay.score(text, score["table"]) == output["score"], "Candidate score replay differed")
    require((output["score"] >= score["threshold"]) == (output["status"] == "selected"), "Cutoff replay differed")
    return list(PANELS)


def main():
    start = perf_counter()
    launch = BULK / "launch.json"
    require(not launch.exists() and not (RESULT / "solver_output.json").exists(), "Eye invocation already attempted")
    origin, score, evidence = verify_freeze()
    sys.path.insert(0, str(origin / FROZEN_SCRIPT))
    import replay

    controls = qualify(replay)
    preflight = RESULT / "preflight.json"
    evidence = {**evidence, "controls": controls}
    if preflight.exists():
        prior = load(preflight)
        require(all(prior[key] == value for key, value in json.loads(json_bytes(evidence)).items()),
                "Repeated preflight evidence differed")
    else:
        write(preflight, json_bytes({**evidence, "utc": now(), "wall_seconds": perf_counter() - start}))
    print("W167 pins and certificate controls verified before Eye access", flush=True)

    bodies, frames, json_rows, csv_rows, digit_bodies = frame_inputs()
    packet = json_bytes({"id": "W191", "ciphertext": bodies})
    write(BULK / "packet.json", packet)
    launched_at = now()
    write(launch, json_bytes({"utc": launched_at, "argv": COMMAND, "cwd": str(origin.relative_to(ROOT)),
                              "packet_sha256": sha256(packet).hexdigest()}))
    solve_start = perf_counter()
    process = subprocess.run(COMMAND, cwd=origin, input=packet, capture_output=True)
    solver_wall = perf_counter() - solve_start
    write(RESULT / "solver_output.json", process.stdout)
    if process.stderr:
        write(BULK / "solver_stderr.txt", process.stderr)
    require(process.returncode == 0, f"Frozen solver exited {process.returncode}")
    output = json.loads(process.stdout)
    replayed = verify_selection(output, bodies, frames, json_rows, csv_rows, score, replay)

    diagnoses = tag_certificate(bodies, digit_bodies, replay)
    write(RESULT / "audit.json", json_bytes({
        "began_utc": launched_at, "finished_utc": now(), "single_solver_argv": COMMAND,
        "solver_wall_seconds": solver_wall, "solver_output": pin(ROOT, RESULT.relative_to(ROOT) / "solver_output.json"),
        "packet": pin(ROOT, BULK.relative_to(ROOT) / "packet.json"), "body_order": PANELS, "body_lengths": LENGTHS,
        "frame_ranks": frames, "raw_cells_compared": sum(map(len, json_rows)),
        "rank_support": len({rank for body in bodies for rank in body}), "adjacent_doubles": 0,
        "matching_candidate_replays": replayed, "tag_count_certificate": diagnoses,
    }))
    require(not replayed or not any(row["mismatched_blocks"] for row in diagnoses),
            "Candidate replay and tag count certificate disagreed")
    print(process.stdout.decode(), end="", flush=True)


if __name__ == "__main__":
    main()
