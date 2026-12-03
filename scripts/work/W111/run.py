"""Prepare, run once, and verify W102's frozen Eye selection."""

from collections import Counter
import json
from math import fsum, isclose, log
from pathlib import Path
from hashlib import sha256
import subprocess
import sys
from time import perf_counter

from physical import check_decoded, check_input, decode_glyphs, layout, rejected, require, restore_coordinates


ROOT = Path(__file__).resolve().parents[3]
W102 = ROOT / "scripts/work/W102"
BULK = ROOT / "generated/work_W111"
RESULTS = ROOT / "results/work/W111"
RECORDS = ROOT / "results/work/W102"
NOTE = ROOT / "notes/work/WORK_W102.md"
ORIGINAL = "b78ba0953a07767003789d92b2f8ded03aeb70af"
EYE_INPUTS = (ROOT / "data/derived/trigrams.csv", ROOT / "data/derived/messages.json")
MENU_SIZE = 5_647_320
CPU_LIMIT = 300
WALL_LIMIT = 360
PACKET_ID = "W111"
LANGUAGES = ("EN", "FI")

sys.path.insert(0, str(W102))


def utc():
    return subprocess.check_output(["date", "-u", "+%Y-%m-%dT%H:%M:%SZ"], text=True).strip()


def pin(data):
    return {"bytes": len(data), "sha256": sha256(data).hexdigest()}


def evidence(path):
    return {"path": str(path.relative_to(ROOT)), **pin(path.read_bytes())}


def seal(path, content):
    with path.open("xb") as stream:
        stream.write(content)
    return evidence(path)


def seal_json(path, value):
    return seal(path, (json.dumps(value, ensure_ascii=False, indent=2) + "\n").encode("utf-8"))


def load(path):
    return json.loads(path.read_bytes())


def original(path):
    relpath = path.relative_to(ROOT)
    content = path.read_bytes()
    archived = subprocess.check_output(["git", "show", f"{ORIGINAL}:{relpath}"], cwd=ROOT)
    require(content == archived, f"{relpath} differs from the original W102 commit")
    return content


def verify_gate():
    original(NOTE)
    original(W102 / "gate_replay.py")
    frozen = json.loads(original(RECORDS / "gate_freeze.json"))
    for path, digest in frozen["inputs"].items():
        require(pin((ROOT / path).read_bytes()) == digest, f"Frozen file pin differs for {path}")
    require(frozen["menu_size"] == MENU_SIZE and frozen["cpu_limit_seconds"] == CPU_LIMIT,
            "Frozen menu or budget differs")
    import sealed_evaluator as evaluator

    require(evaluator.protocol() == frozen["protocol"], "Frozen protocol pin differs")
    receipt = json.loads(original(RECORDS / "gate_receipt.json"))
    names = {"freeze": "freeze", "release": "release", "selection_seal": "selection_seal",
             "readability": "readability"}
    linked = {}
    for key, name in names.items():
        path = RECORDS / f"gate_{name}.json"
        linked[key] = json.loads(original(path))
        require(evidence(path) == receipt[key], f"Gate {name} seal differs")
    release, selections, audit = (linked[key] for key in ("release", "selection_seal", "readability"))
    chronological = [frozen["utc"], release["utc"], selections["utc"], audit["utc"], receipt["revealed_utc"]]
    require(chronological == sorted(set(chronological)), "Gate seals are out of order")
    plants = [case["plant"] for case in receipt["cases"]]
    nulls = [case["null"] for case in receipt["cases"]]
    ids = {case["id"] for case in plants + nulls}
    release_ids = {Path(item["path"]).stem.removeprefix("input_") for item in release["packets"]}
    require(len(ids) == 8 and ids == release_ids == set(selections["outputs"]) == set(audit["review"]),
            "Gate packet, output and reading IDs differ")
    require(receipt["gate_passed"] and receipt["all_eight_completed"] and receipt["nulls_clear"] and
            receipt["plants_passing"] == 4, "W102 did not certify the passed gate")
    require(Counter(case["language"] for case in receipt["cases"]) == {"EN": 2, "FI": 2},
            "W102 language balance differs")
    for case in plants:
        require(case["status"] == "complete" and case["verified"] and case["correct"] == 1027 and
                case["readable"] and audit["review"][case["id"]]["readable"], "Plant did not pass")
    for case in nulls:
        require(case["status"] == "complete" and case["verified"] and
                not case["readable"] and not audit["review"][case["id"]]["readable"], "Null did not pass")
    gate = {"original_commit": ORIGINAL, "receipt": evidence(RECORDS / "gate_receipt.json"),
            **{name: receipt[name] for name in names}, "freeze_dependencies_checked": len(frozen["inputs"]),
            "protocol": frozen["protocol"], "plants_exact": 4, "nulls_readable": 0,
            "case_order_utc": chronological, "reset_mapping_checks": frozen["reused_reset_checks"],
            "plant_scores": [case["scores"] for case in plants], "null_scores": [case["scores"] for case in nulls]}
    return frozen, gate


def score_tables(frozen):
    references = frozen["score_tables"]
    paths = {lang: ROOT / record["path"] for lang, record in references.items()}
    regenerated = not all(path.is_file() for path in paths.values())
    if regenerated:
        import gate_replay

        paths = {lang: BULK / path.name for lang, path in paths.items()}
        original_writer = gate_replay.checked_file

        def place_in_w111(reference, content):
            redirected = BULK / Path(reference["path"]).name
            original_writer({**reference, "path": str(redirected.relative_to(ROOT))}, content)

        args = sys.argv
        gate_replay.checked_file = place_in_w111
        try:
            sys.argv = [str(W102 / "gate_replay.py"), "--tables-only"]
            gate_replay.main()
        finally:
            sys.argv = args
            gate_replay.checked_file = original_writer
    tables = {}
    for lang in LANGUAGES:
        file_pin = evidence(paths[lang])
        expected = {**references[lang], "path": file_pin["path"]}
        require(file_pin == expected, f"Frozen {lang} score table digest differs")
        tables[lang] = file_pin
    return tables, regenerated


def read_eye():
    import framing

    csv_content, json_content = (path.read_bytes() for path in EYE_INPUTS)
    packet, chart, numeric, panels = framing.packet_from_inputs(csv_content, json_content)
    packet["id"] = PACKET_ID
    physical = check_input(csv_content, framing.NAMES, panels, packet["ciphertext"])
    require(physical == numeric, "Independent raw packet differs")
    pins = {str(path.relative_to(ROOT)): pin(content)
            for path, content in zip(EYE_INPUTS, (csv_content, json_content))}
    return packet, chart, physical, panels, pins


def saved_legality(input_pins):
    import sealed_evaluator as evaluator

    path = RECORDS / "repeated-reset.json"
    prior = json.loads(original(path))
    protocol = NOTE.read_text(encoding="utf-8").split("### Follow-up 5", 1)[1].split("### Follow-up 6", 1)[0]
    require(prior["protocol"] == pin(protocol.encode("utf-8")), "Earlier legality protocol differs")
    require(prior["code"] == pin((W102 / "repeated_reset.py").read_bytes()), "Earlier legality code differs")
    require(prior["input_pins"] == input_pins, "Earlier legality packet pins differ")
    settings = {name for name, _, _ in evaluator.menu()}

    def counts(report):
        require(set(report) == settings, "Earlier legality settings differ")
        by_setting = {}
        for name, row in report.items():
            clock = row["body_clock"]
            require(clock["cuts_checked"] == 135, "Earlier clock menu differs")
            by_setting[name] = clock["cut_reset_pairs"]
        return by_setting

    eye = counts(prior["eye"])
    nulls = {name: counts(report) for name, report in prior["nulls"].items()}
    require(len(nulls) == 8, "Earlier legality null count differs")
    return {"source": evidence(path), "eye_by_setting": eye, "eye_total": sum(eye.values()),
            "null_totals": {name: sum(values.values()) for name, values in nulls.items()}}


def replay_controls():
    import sealed_evaluator as evaluator

    exact_symbols = 0
    for setting, (_, rank_ring, direction) in enumerate(evaluator.menu()):
        ring = [value * 3 + 1 for value in rank_ring]
        initial = 82 if direction == 1 else 0
        targets = [82, 81, 80, 79, 78, 77] if direction == 1 else [0, 1, 2, 3, 4, 5]
        for cut in (1, len(targets), len(targets) + 1):
            key = (setting, cut, 83, initial)
            ranks = evaluator.physical_encode(targets, key)
            cipher = [value * 3 + 1 for value in ranks]
            decoded, travel = decode_glyphs(cipher, ring, direction, cut, 83, initial)
            check_decoded(decoded, targets)
            require(travel[0] == 83, "Control should take a full short-ring turn")
            exact_symbols += len(decoded)
            changed = [ring[(initial + direction) % 83], *cipher[1:]]
            rejected(lambda: check_decoded(decode_glyphs(changed, ring, direction, cut, 83, initial)[0], targets))
        sentinel_start = 0 if direction == 1 else 82
        rejected(lambda: decode_glyphs([ring[initial]], ring, direction, 1, sentinel_start, initial))
    rows = [[0, 1, 2, 3, 4], [4, 3, 0, 1]]
    slots = list(layout(rows))
    raw = [9, 17, 96]
    restore_coordinates(raw, slots, rows)
    rejected(lambda: restore_coordinates([8, *raw[1:]], slots, rows))
    pair, kind, coords = slots[1]
    reversed_triangle = [slots[0], (pair, kind, tuple(reversed(coords))), slots[2]]
    rejected(lambda: restore_coordinates(raw, reversed_triangle, rows))
    return {"legal_dial_cases": 18, "exact_dial_symbols": exact_symbols,
            "changed_cipher_rejected": 18, "sentinel_rejected": 6,
            "frame_faults_rejected": 1, "coordinate_faults_rejected": 1}


def prepare():
    start, begun = perf_counter(), utc()
    frozen, gate = verify_gate()
    tables, regenerated = score_tables(frozen)
    controls = replay_controls()
    packet, chart, physical, panels, pins = read_eye()
    import framing

    counts = framing.verify_replay(packet["ciphertext"], chart, physical, panels)
    require(sum(len(row) for row in packet["ciphertext"]) == 1027, "Wrong frozen packet size")
    prior = saved_legality(pins)
    packet_pin = seal_json(BULK / "eye_packet.json", packet)
    receipt = {"begun_utc": begun, "finished_utc": utc(), "elapsed_seconds": perf_counter() - start,
               "gate": gate, "tables": tables, "tables_regenerated": regenerated,
               "controls": controls, "inputs": pins, "packet": packet_pin, "panels": counts,
               "body_rank_stream": pin(bytes(value for row in packet["ciphertext"] for value in row)),
               "earlier_legality": prior, "predeclared_note": evidence(ROOT / "notes/work/WORK_W111.md")}
    seal_json(RESULTS / "preflight.json", receipt)
    print(json.dumps({"packet": packet_pin, "controls": controls, "seconds": receipt["elapsed_seconds"]}))


def select_once():
    prepared = load(RESULTS / "preflight.json")
    frozen, _ = verify_gate()
    packet = prepared["packet"]
    require(evidence(ROOT / packet["path"]) == packet, "Eye packet pin differs at launch")
    tables = [prepared["tables"][lang] for lang in LANGUAGES]
    for lang, record in zip(LANGUAGES, tables):
        expected = {**frozen["score_tables"][lang], "path": record["path"]}
        require(evidence(ROOT / record["path"]) == record == expected, f"{lang} table pin differs at launch")
    argv = [sys.executable, "-B", str((W102 / "gate_solver.py").relative_to(ROOT)),
            packet["path"], *(record["path"] for record in tables)]
    launch = seal_json(BULK / "selection_launch.json", {"utc": utc(), "argv": argv, "watchdog_seconds": WALL_LIMIT})
    start = perf_counter()
    try:
        process = subprocess.run(argv, cwd=ROOT, timeout=WALL_LIMIT, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        outcome = {"returncode": process.returncode, "timed_out": False}
        output, error = process.stdout, process.stderr
    except subprocess.TimeoutExpired as failure:
        outcome = {"returncode": None, "timed_out": True}
        output, error = failure.stdout or b"", failure.stderr or b""
    elapsed = perf_counter() - start
    output_pin = seal(BULK / "selection_stdout.json", output)
    error_pin = seal(BULK / "selection_stderr.txt", error)
    seal_json(RESULTS / "invocation.json", {"launch": launch, "output": output_pin, "stderr": error_pin,
                                          "wall_seconds": elapsed, "finished_utc": utc(), **outcome})
    print(json.dumps({**outcome, "stdout_bytes": len(output), "wall_seconds": elapsed}))


def verify_selection():
    import sealed_evaluator as evaluator
    import framing
    from source_returns import source_form

    start, begun = perf_counter(), utc()
    prepared = load(RESULTS / "preflight.json")
    invocation = load(RESULTS / "invocation.json")
    path = ROOT / invocation["output"]["path"]
    require(not invocation["timed_out"] and invocation["returncode"] == 0, "Frozen solver did not finish normally")
    require(evidence(path) == invocation["output"], "Selection output pin differs")
    selected = load(path)
    require(selected["id"] == PACKET_ID and selected["evaluated_keys"] == MENU_SIZE and
            selected["status"] in {"complete", "no_legal"} and selected["cpu_seconds"] <= CPU_LIMIT,
            "Frozen solver did not finish the whole menu within budget")
    packet, chart, raw, panels, inputs = read_eye()
    require(prepared["inputs"] == inputs and packet == load(ROOT / prepared["packet"]["path"]),
            "Recorded Eye packet changed after launch")
    require(selected["legal_keys"] == prepared["earlier_legality"]["eye_total"], "Legal-key count differs")
    replayed = packet["ciphertext"]
    dial_checks = []
    if selected["status"] == "complete":
        setting, cut, outer, inner = selected["key"]
        require(0 <= setting < 6 and 1 <= cut <= 135 and 0 <= outer < 84 and 0 <= inner < 83,
                "Selected key is outside the frozen menu")
        name, ring_ranks, direction = tuple(evaluator.menu())[setting]
        require(name == selected["literal_setting"] and 0 < selected["scores"] <= selected["legal_keys"],
                "Selected setting or score count differs")
        bodies = [[evaluator.ALPHABET.index(letter) for letter in body] for body in selected["plaintext"]]
        require(tuple(map(len, bodies)) == framing.LENGTHS, "Selected plaintext lengths differ")
        replayed = [evaluator.physical_encode(body, selected["key"]) for body in bodies]
        require(replayed == packet["ciphertext"], "One-tooth re-encryption differs")
        ring = [chart[rank] for rank in ring_ranks]
        for name, expected, values in zip(framing.NAMES, bodies, raw):
            decoded, travel = decode_glyphs(values[1:], ring, direction, cut, outer, inner)
            check_decoded(decoded, expected)
            dial_checks.append({"message": name, "decoded": len(decoded), "one_tooth_moves": sum(travel),
                                "interior_reset_index": cut if cut < len(decoded) else None})
        for lang in LANGUAGES:
            training, _ = evaluator.w060.halves(lang)
            score = evaluator.independent_counts(bodies, source_form(training, False, True))
            require(score == selected["log_likelihoods"][lang], f"Independent {lang} score differs")
    else:
        require(selected["legal_keys"] == selected["scores"] == 0, "No-key result has a nonzero key or score count")
    counts = framing.verify_replay(replayed, chart, raw, panels)
    for ranks, row, panel in zip(replayed, raw, panels):
        restore_coordinates([row[0], *(chart[rank] for rank in ranks)], list(layout(panel["rows"])), panel["rows"])
    seal_json(RESULTS / "verification.json", {
        "begun_utc": begun, "finished_utc": utc(), "elapsed_seconds": perf_counter() - start,
        "selection": invocation["output"], "outcome": {key: value for key, value in selected.items() if key != "plaintext"},
        "legal_count_agreed": True, "independent_scores_agreed": selected["status"] == "complete",
        "dial_checks": dial_checks, "panels": counts,
    })
    print(json.dumps({"status": selected["status"], "ranks": sum(row["body_cells"] for row in counts),
                      "raw_trigrams": sum(row["raw_trigrams"] for row in counts), "unit_step_decodes": len(dial_checks)}))


def calibration():
    import sealed_evaluator as evaluator
    from solver import read_table
    from source_returns import source_form

    start, begun = perf_counter(), utc()
    preflight = load(RESULTS / "preflight.json")
    verification = load(RESULTS / "verification.json")
    path = ROOT / verification["selection"]["path"]
    require(evidence(path) == verification["selection"], "Selection changed after replay")
    result = load(path)
    char_rank = {letter: rank for rank, letter in enumerate(evaluator.ALPHABET)}
    bodies = [[char_rank[letter] for letter in body] for body in result["plaintext"]]
    emissions = [rank for body in bodies for rank in body]
    trigrams = [triple for body in bodies for triple in zip(body, body[1:], body[2:])]
    require(len(trigrams) == 1009, "Unexpected number of within-body trigrams")
    by_language = {}
    for language in LANGUAGES:
        training, _ = evaluator.w060.halves(language)
        training = source_form(training, False, True)
        char_set = set(training)
        observed = Counter(zip(training, training[1:], training[2:]))
        contexts = Counter((a, b) for a, b, _ in observed.elements())
        table_ref = preflight["tables"][language]
        table_path = ROOT / table_ref["path"]
        require(evidence(table_path) == table_ref, "Score table changed after replay")
        table = read_table(table_path)
        seen, unseen = [], []
        for a, b, c in trigrams:
            count = observed[a, b, c]
            score = table[(83 * a + b) * 83 + c]
            require(score == log((count + 1) / (contexts[a, b] + 83)), "Direct trigram count disagrees")
            (seen if count else unseen).append(score)
        total = result["log_likelihoods"][language]
        require(fsum(seen + unseen) == total and isclose(fsum((fsum(seen), fsum(unseen))), total, abs_tol=1e-12,
                                                        rel_tol=0), "Score partition differs")
        by_language[language] = {"training_ranks": len(char_set), "eye_chars_outside_training_inventory":
                                 sum(rank not in char_set for rank in emissions),
                                 "unseen_trigrams": len(unseen), "unseen_log_likelihood": fsum(unseen),
                                 "seen_trigrams": len(seen), "seen_log_likelihood": fsum(seen), "total": total}
    likelihoods = {arm: [max(scores.values()) for scores in preflight["gate"][f"{arm}_scores"]]
                   for arm in ("plant", "null")}
    likelihoods["eye"] = max(result["log_likelihoods"].values())
    report = {"begun_utc": begun, "finished_utc": utc(), "elapsed_seconds": perf_counter() - start,
              "trigrams_per_packet": len(trigrams), "max_log_likelihoods": likelihoods,
              "eye_by_language": by_language, "selection": verification["selection"]}
    seal_json(RESULTS / "calibration.json", report)
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    {"prepare": prepare, "select-once": select_once, "verify": verify_selection,
     "calibration": calibration}[sys.argv[1]]()
