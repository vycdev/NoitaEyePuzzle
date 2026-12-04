"""Prepare, run once, and audit the frozen W265 Eye transfer."""

import csv
import hashlib
import json
import platform
import resource
import secrets
import shutil
import signal
import subprocess
import sys
from pathlib import Path
from time import perf_counter


ROOT = Path(__file__).resolve().parents[3]
BULK = ROOT / "generated/work_W291"
MIRROR = BULK / "mirror"
RESULT = ROOT / "results/work/W291"
CODE = Path("scripts/work/W265")
MODEL = Path("generated/work_W265/scoring.json")
FREEZE = Path("results/work/W265/freeze.json")
NOTE = Path("notes/work/WORK_W265.md")
CSV_PATH = Path("data/derived/trigrams.csv")
PHYSICAL_PATH = Path("data/derived/messages.json")
PINNED = {
    str(CODE / name) for name in ("gate.py", "replay.py", "solver.py")
} | {
    "data/reference_texts/kalevala_english_pg5186.txt",
    "data/raw/gutenberg_45046_finnish.txt",
}
NAMES = ("east1", "west1", "east2", "west2", "east3", "west3", "east4", "west4", "east5")
MODULUS = 83
PALETTE = 30


def now():
    return subprocess.check_output(["date", "-u", "+%Y-%m-%dT%H:%M:%SZ"], text=True).strip()


def load(path):
    return json.loads(path.read_bytes())


def write(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("x", encoding="utf-8") as file:
        json.dump(data, file, ensure_ascii=False, indent=2, sort_keys=True)
        file.write("\n")


def pin(root, relative):
    data = (root / relative).read_bytes()
    return {"path": str(relative), "bytes": len(data), "sha256": hashlib.sha256(data).hexdigest()}


def freeze_check(restore=False):
    freeze = load(ROOT / FREEZE)
    assert {entry["path"] for entry in freeze["files"]} == PINNED
    assert len(freeze["files"]) == len(PINNED)
    assert freeze["score_model"]["path"] == str(MODEL)
    assert freeze["python"] == platform.python_version()
    assert freeze["modulus"] == MODULUS and len(freeze["alphabet"]) == PALETTE
    assert freeze["cpu_limit_seconds"] == 120
    assert freeze["menu"] == 14_400
    assert freeze["solver_command"] == f"python3 -I -B -S {CODE / 'solver.py'} {MODEL} < packet.json"
    hard_limit = resource.getrlimit(resource.RLIMIT_CPU)[1]
    assert hard_limit == resource.RLIM_INFINITY or hard_limit >= freeze["cpu_limit_seconds"]
    for entry in freeze["files"]:
        assert pin(ROOT, entry["path"]) == entry

    mirror_pins = [pin(ROOT, path) for path in (FREEZE, NOTE, CODE / "audit.py")]
    mirror_pins += freeze["files"]
    for entry in mirror_pins:
        relative = Path(entry["path"])
        target = MIRROR / relative
        if restore and not target.exists():
            target.parent.mkdir(parents=True, exist_ok=True)
            if relative.parent == CODE:
                # gate.py resolves __file__ to locate its root and output directory.
                shutil.copyfile(ROOT / relative, target)
            else:
                target.symlink_to(ROOT / relative)
        assert pin(MIRROR, relative) == entry

    if restore and not (MIRROR / MODEL).exists():
        upstream = ROOT / MODEL
        if upstream.exists():
            assert pin(ROOT, MODEL) == freeze["score_model"]
            (MIRROR / MODEL).parent.mkdir(parents=True, exist_ok=True)
            (MIRROR / MODEL).symlink_to(upstream)
        else:
            proc = subprocess.run(
                ["python3", "-B", str(CODE / "audit.py"), "restore-model"],
                cwd=MIRROR, capture_output=True, check=True,
            )
            (BULK / "restore_stdout.json").write_bytes(proc.stdout)
    assert pin(MIRROR, MODEL) == freeze["score_model"]
    return freeze, mirror_pins


def load_frozen_helpers():
    sys.path.insert(0, str(MIRROR / CODE))
    import audit
    import gate
    import replay
    import solver

    freeze, model, _ = gate.check_freeze()
    assert solver.ALPHABET == freeze["alphabet"]
    assert list(solver.LENGTHS) == freeze["lengths"]
    assert solver.MENU == freeze["menu"] and solver.CPU_LIMIT == freeze["cpu_limit_seconds"]
    assert solver.TRIGRAMS == freeze["trigrams"]
    assert all(len(table) == PALETTE**3 for table in model["tables"].values())
    return audit, replay, model


def csv_triangles():
    rows = {name: {} for name in NAMES}
    with (ROOT / CSV_PATH).open(encoding="utf-8", newline="") as file:
        for record in csv.DictReader(file):
            name, index = record["message"], int(record["index"])
            assert index not in rows[name]
            digits = tuple(map(int, record["digits_base5"]))
            value = int(record["value"])
            assert len(digits) == 3 and all(digit in range(5) for digit in digits)
            assert int(record["digits_base5"], 5) == value
            rows[name][index] = (record["type"], int(record["row_pair"]), digits, value)
    return [[rows[name][index] for index in range(len(rows[name]))] for name in NAMES]


def physical_triangles():
    messages = load(ROOT / PHYSICAL_PATH)["messages"]
    assert set(messages) == set(NAMES)
    all_triangles = []
    for engine_id, name in enumerate(NAMES):
        message = messages[name]
        rows = message["rows"]
        assert message["engine_id"] == engine_id and len(rows) % 2 == 0
        assert "".join("".join(map(str, row)) + "5" for row in rows) == message["rendered_stream"]
        triangles = []
        for pair, (upper, lower) in enumerate(zip(rows[::2], rows[1::2])):
            for start in range(0, max(len(upper), len(lower)), 3):
                top, bottom = upper[start:start + 3], lower[start:start + 3]
                assert (len(top), len(bottom)) in ((3, 3), (2, 1))
                r = 2 * pair
                up = [(r, start), (r, start + 1), (r + 1, start)]
                triangles.append(triangle(len(triangles), "up", pair, top[:2] + bottom[:1], up))
                if len(top) == 3:
                    down = [(r + 1, start + 2), (r + 1, start + 1), (r, start + 2)]
                    triangles.append(triangle(len(triangles), "down", pair, bottom[2:0:-1] + top[2:], down))
        assert 3 * len(triangles) == sum(map(len, rows))
        assert triangles == message["trigrams"]
        assert [record["value"] for record in triangles] == message["values"]
        all_triangles.append(triangles)
    return all_triangles


def triangle(index, direction, pair, digits, coordinates):
    assert all(type(digit) is int and digit in range(5) for digit in digits)
    value = 0
    for digit in digits:
        value = value * 5 + digit
    return {
        "index": index, "row_pair": pair, "type": direction, "digits": digits,
        "value": value, "coordinates": [list(coord) for coord in coordinates],
    }


def framing(freeze):
    csv_rows = csv_triangles()
    physical = physical_triangles()
    assert csv_rows == [
        [(cell["type"], cell["row_pair"], tuple(cell["digits"]), cell["value"]) for cell in row]
        for row in physical
    ]
    csv_values = [[cell[-1] for cell in row] for row in csv_rows]
    physical_values = [[cell["value"] for cell in row] for row in physical]
    csv_frame, csv_chart, csv_ranks = rank_rows(csv_values, freeze["lengths"])
    phy_frame, phy_chart, phy_ranks = rank_rows(physical_values, freeze["lengths"])
    assert (csv_frame, csv_chart, csv_ranks) == (phy_frame, phy_chart, phy_ranks)
    assert [[head] + [csv_chart[rank] for rank in row] for head, row in zip(csv_frame, csv_ranks)] == physical_values
    return csv_ranks, csv_frame, csv_chart, physical


def rank_rows(raw, lengths):
    frames = [row[0] for row in raw]
    bodies = [row[1:] for row in raw]
    assert [len(row) for row in bodies] == lengths
    assert all(row[0] == 66 for row in bodies)
    chart = sorted({value for row in bodies for value in row})
    assert len(chart) == MODULUS
    ranks = {value: rank for rank, value in enumerate(chart)}
    return frames, chart, [[ranks[value] for value in row] for row in bodies]


def violation_rows(rows):
    subtraction = []
    masks = set(range(PALETTE))
    forward_masks = []
    for index in range(max(map(len, rows))):
        assert masks == {(index + plain) % MODULUS for plain in range(PALETTE)}
        forward_masks.append(masks)
        masks = {(rank + 1) % MODULUS for rank in masks}
    for row in rows:
        inverse_ranks = [(rank - index) % MODULUS for index, rank in enumerate(row)]
        offsets = [i for i, plain in enumerate(inverse_ranks) if plain >= PALETTE]
        assert offsets == [i for i, rank in enumerate(row) if rank not in forward_masks[i]]
        subtraction.append(offsets)
    return subtraction, forward_masks


def synthetic_controls(audit, replay, lengths):
    orders = ([4, 1, 3, 0, 2], [1, 4, 0, 2, 3])
    alphabet = replay.LETTERS
    bodies = ["".join(alphabet[(i * 7 + body * 11) % PALETTE] for i in range(length))
              for body, length in enumerate(lengths)]
    rows = [replay.emit(text, orders) for text in bodies]
    replay.verify(rows, bodies, orders)
    base_violations, masks = violation_rows(rows)
    assert base_violations == [[] for _ in NAMES]
    assert audit.illegal_cells(rows) == []
    degenerate_emit = [replay.emit(letter * max(lengths), orders) for letter in alphabet]
    assert masks == [set(column) for column in zip(*degenerate_emit)]
    body = NAMES.index("east3")
    checks = []
    for label, index, bad in (("full_block", 83, 30), ("ragged_tail", lengths[body] - 1, 82)):
        assert index >= MODULUS and bool(index >= (lengths[body] // 10) * 10) == (label == "ragged_tail")
        corrupted = [row[:] for row in rows]
        corrupted[body][index] = (index + bad) % MODULUS
        offsets, _ = violation_rows(corrupted)
        assert [i for pair in offsets for i in pair] == [index]
        assert audit.illegal_cells(corrupted) == [[body, index, corrupted[body][index]]]
        checks.append({"position_type": label, "body": NAMES[body], "body_index": index,
                       "ciphertext_rank": corrupted[body][index], "declocked_rank": bad})
    return {"legal_body_replays": len(bodies), "legal_violations": 0,
            "forward_positions_checked_in_three_ways": len(masks), "single_cell_controls": checks}


def prepare():
    BULK.mkdir(parents=True, exist_ok=True)
    (BULK / ".gitignore").write_text("*\n", encoding="utf-8")
    start = perf_counter()
    freeze, checked = freeze_check(restore=True)
    audit, replay, _ = load_frozen_helpers()
    controls = synthetic_controls(audit, replay, freeze["lengths"])
    ranks, frames, chart, physical = framing(freeze)
    packet = {"id": secrets.token_hex(10), "ciphertext": ranks}
    write(MIRROR / "packet.json", packet)
    write(RESULT / "preflight.json", {
        "utc": now(), "wall_seconds": perf_counter() - start,
        "environment": {"python": platform.python_version(), "system": platform.system(),
                        "machine": platform.machine()},
        "freeze_and_files": checked, "protocol_sha256": freeze["protocol_sha256"],
        "score_model": freeze["score_model"], "thresholds": freeze["thresholds"],
        "eye_sources": [pin(ROOT, path) for path in (CSV_PATH, PHYSICAL_PATH)],
        "packet": pin(MIRROR, Path("packet.json")), "body_lengths": freeze["lengths"],
        "physical_eye_count": 3 * sum(map(len, physical)),
        "agreed_raw_triangles": sum(map(len, physical)),
        "frame_values": dict(zip(NAMES, frames)), "ascending_chart": chart,
        "retained_66_rank": chart.index(66), "synthetic_controls": controls,
    })


def run():
    freeze_check()
    preflight = load(RESULT / "preflight.json")
    packet = MIRROR / "packet.json"
    assert pin(MIRROR, Path(packet.name)) == preflight["packet"]
    command = ["python3", "-I", "-B", "-S", str(CODE / "solver.py"), str(MODEL)]
    # Exclusive creation consumes the one-shot authorization even if the child fails.
    write(BULK / "invocation.json", {"utc": now(), "argv": command, "packet": preflight["packet"]})
    start = perf_counter()
    with packet.open("rb") as source:
        proc = subprocess.run(command, cwd=MIRROR, stdin=source, capture_output=True)
    wall = perf_counter() - start
    (BULK / "solver_stdout.json").write_bytes(proc.stdout)
    (BULK / "solver_stderr.txt").write_bytes(proc.stderr)
    write(BULK / "exit.json", {"utc": now(), "returncode": proc.returncode, "wall_seconds": wall})


def certify():
    start = perf_counter()
    freeze, _ = freeze_check()
    preflight = load(RESULT / "preflight.json")
    assert all(pin(ROOT, entry["path"]) == entry for entry in preflight["eye_sources"])
    assert pin(MIRROR, Path("packet.json")) == preflight["packet"]
    invocation, exit_info = (load(BULK / name) for name in ("invocation.json", "exit.json"))
    assert invocation["packet"] == preflight["packet"]
    receipt = {"utc": now(), "invocation": invocation, "exit": exit_info}
    if exit_info["returncode"] in (-signal.SIGKILL, -signal.SIGXCPU):
        receipt.update(status="cap", completed=False)
    elif exit_info["returncode"]:
        receipt.update(status="error", completed=False)
    else:
        receipt.update(certify_selection(freeze))
    receipt["audit_wall_seconds"] = perf_counter() - start
    write(RESULT / "decision.json", receipt)
    print(json.dumps({key: value for key, value in receipt.items() if key != "selection"}, indent=2))


def certify_selection(freeze):
    audit, replay, model = load_frozen_helpers()
    packet = load(MIRROR / "packet.json")
    output = load(BULK / "solver_stdout.json")
    selection = output["selection"]
    cpu_seconds = output["cpu_seconds"]
    if cpu_seconds >= freeze["cpu_limit_seconds"]:
        return {"status": "cap", "completed": False, "solver_cpu_seconds": cpu_seconds}
    rows, frames, chart, physical = framing(freeze)
    assert rows == packet["ciphertext"] and selection["id"] == packet["id"]
    assert selection["menu"] == freeze["menu"]
    violations, _ = violation_rows(rows)
    assert audit.illegal_cells(rows) == [
        [body, i, rows[body][i]] for body, offsets in enumerate(violations) for i in offsets
    ]
    by_body = [
        violation_summary(row, offsets, triangles, chart)
        for row, offsets, triangles in zip(rows, violations, physical)
    ]
    count = sum(map(len, violations))
    assert selection["illegal_cells"] == count
    replays = {}
    if count:
        assert selection["status"] == "no_legal_route" and selection["scoreable"] == 0
        assert selection["best"] == {} and selection["selected"] is None
    else:
        assert selection["scoreable"] == freeze["menu"]
        for language, best in selection["best"].items():
            replay.verify(rows, best["plaintext"], best["key"])
            score = replay.score(best["plaintext"], model["tables"][language])
            assert score == best["score"] and score - model["thresholds"][language] == best["margin"]
            reemitted = [[head] + [chart[rank] for rank in replay.emit(body, best["key"])]
                         for head, body in zip(frames, best["plaintext"])]
            assert reemitted == [[cell["value"] for cell in row] for row in physical]
            replays[language] = len(reemitted)
        assert set(replays) == {"EN", "FI"}
        winner = max(("EN", "FI"), key=lambda language: selection["best"][language]["margin"])
        offered = winner if selection["best"][winner]["margin"] >= 0 else None
        assert selection["selected"] == offered
        assert selection["status"] == ("selected" if offered else "abstained")
    return {"status": selection["status"], "completed": True, "solver_cpu_seconds": cpu_seconds,
            "solver_stdout_pin": pin(BULK, Path("solver_stdout.json")), "selection": selection,
            "independent_violations": count, "minimum_rank_substitutions_to_support": count,
            "violations_by_body": dict(zip(NAMES, by_body)), "keyed_body_and_frame_replays": replays}


def violation_summary(row, offsets, triangles, chart):
    tail_start = len(row) // 10 * 10
    full_count = sum(i < tail_start for i in offsets)
    summary = {"length": len(row), "violations": len(offsets), "full_block_violations": full_count,
               "tail_length": len(row) - tail_start, "tail_violations": len(offsets) - full_count}
    if offsets:
        index = offsets[0]
        physical_cell = triangles[index + 1]
        assert chart[row[index]] == physical_cell["value"]
        summary["first_violation"] = {
            "body_index": index, "ciphertext_rank": row[index],
            "declocked_rank": (row[index] - index) % MODULUS, "triangle": physical_cell,
        }
    return summary


if __name__ == "__main__":
    {"prepare": prepare, "run": run, "certify": certify}[sys.argv[1]]()
