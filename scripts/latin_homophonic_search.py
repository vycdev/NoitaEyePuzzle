"""Reproducible Latin homophone calibration and gated first-eight application.

The actual mode is intentionally a forward/reverse language-score experiment,
not a plaintext claim. It reads the pinned input only after an exclusive
STARTED.json has frozen all settings and identities.
"""
import argparse
import collections
import hashlib
import json
import math
import random
import subprocess
import sys
import unicodedata
import xml.etree.ElementTree as ET
from pathlib import Path

ALPHABET = "ABCDEFGHIKLMNOPQRSTVXYZ"
LENGTHS = (110, 120, 100, 130, 115, 105, 125, 118)
PLANT_SEEDS = (850204, 850205, 850206)
RESTARTS, PROPOSALS = 12, 200000
TEMP_START, TEMP_END, SWAP = 20.0, 0.05, 0.2
NATIVE_SEED_OFFSET, SHUFFLE_SEED_OFFSET = 2000000, 1000000
ACTUAL_FORWARD_SEED, ACTUAL_REVERSE_SEED = 3850204, 3850205
ACTUAL_SHUFFLE_SEED = 4850204
EXPECTED_XML_SHA = "15ec3ef2a36352742ddb75d4f7da23a143899b6b60ee3a7ca3192d4917ca1568"
EXPECTED_NATIVE_SOURCE_SHA = "24834858b28b7e078175e46c03eee5c897c2a2314ffd25c2f24c9ea8874ec5d7"
EXPECTED_NATIVE_BINARY_SHA = "1ef341503653503a58a056ced4a26a08d5ab218b4916b933d110f41d2992a405"
EXPECTED_INPUT_SHA = "f4a6ab935b5b2265ff66f834e94deba57128d28c5719e953d5bd51a333a077b3"
INPUT_RELATIVE_PATH = "results/breadth_first_eight_v1.json"


def digest(path):
    data = Path(path).read_bytes()
    return hashlib.sha256(data).hexdigest(), len(data)


def identity(path):
    h, size = digest(path)
    return {"path": str(Path(path).resolve()), "sha256": h, "size_bytes": size}


def normalize(text):
    text = unicodedata.normalize("NFC", unicodedata.normalize("NFC", text).upper())
    text = text.replace("U", "V")
    return "".join(c for c in text if c in ALPHABET)


def read_books(reference):
    ns = {"t": "http://www.tei-c.org/ns/1.0"}
    root = ET.parse(reference).getroot()
    edition = root.find("t:text/t:body/t:div", ns)
    if edition is None:
        raise ValueError("Latin edition TEI body missing")
    books = {}
    for book in edition.findall("t:div[@subtype='book']", ns):
        number = int(book.attrib["n"])
        paragraphs = [normalize("".join(p.itertext())) for p in book.findall(".//t:p", ns)]
        books[number] = "".join(paragraphs)
    if sorted(books) != list(range(1, 9)):
        raise ValueError(f"expected books 1..8; found {sorted(books)}")
    return books


def make_model(books):
    counts, frequencies = collections.Counter(), collections.Counter()
    for number in range(1, 7):
        text = books[number]
        frequencies.update(text)
        for i in range(len(text) - 3):
            counts[text[i:i + 4]] += 1
    index = {c: i for i, c in enumerate(ALPHABET)}
    weights = [0.0] * (23 ** 4)
    for quad, count in counts.items():
        a, b, c, d = map(index.__getitem__, quad)
        weights[((a * 23 + b) * 23 + c) * 23 + d] = math.log(count + 1.0)
    return weights, frequencies, len(counts)


def plant(plaintexts, frequencies, seed):
    rng = random.Random(seed)
    extra = 83 - 2 * len(ALPHABET)
    total = sum(frequencies.values())
    quotas = {c: extra * frequencies[c] / total for c in ALPHABET}
    sizes = {c: 2 + math.floor(quotas[c]) for c in ALPHABET}
    left = 83 - sum(sizes.values())
    order = sorted(ALPHABET, key=lambda c: (-(quotas[c] - math.floor(quotas[c])), ALPHABET.index(c)))
    for c in order[:left]:
        sizes[c] += 1
    labels = list(range(83))
    rng.shuffle(labels)
    pools, key, at = {}, [None] * 83, 0
    for c in ALPHABET:
        pool = labels[at:at + sizes[c]]
        at += sizes[c]
        pools[c] = pool
        for label in pool:
            key[label] = ALPHABET.index(c)
    if at != 83 or any(x is None for x in key):
        raise ValueError("invalid planted key coverage")
    bodies = []
    for plaintext in plaintexts:
        body, previous = [], None
        for c in plaintext:
            choices = [x for x in pools[c] if x != previous]
            if not choices:
                raise ValueError("no legal no-repeat homophone")
            previous = rng.choice(choices)
            body.append(previous)
        if len(body) != len(plaintext) or any(a == b for a, b in zip(body, body[1:])):
            raise ValueError("plant invariant failed")
        bodies.append(body)
    return bodies, key, sizes


def constrained_shuffle(bodies, seed):
    rng, output, attempts = random.Random(seed), [], []
    for body in bodies:
        for attempt in range(1, 10001):
            candidate = list(body)
            rng.shuffle(candidate)
            if all(a != b for a, b in zip(candidate, candidate[1:])):
                output.append(candidate)
                attempts.append(attempt)
                break
        else:
            raise RuntimeError("fixed constrained-shuffle budget exceeded")
    return output, attempts


def score(bodies, key, weights):
    size = round(len(weights) ** 0.25)
    if size ** 4 != len(weights):
        raise ValueError("weight table is not a fourth power")
    counts, total, positions = [0] * size, 0.0, 0
    for body in bodies:
        plaintext = [key[label] for label in body]
        positions += len(plaintext)
        for x in plaintext:
            counts[x] += 1
        for i in range(len(plaintext) - 3):
            a, b, c, d = plaintext[i:i + 4]
            total += weights[((a * size + b) * size + c) * size + d]
    entropy = (-sum((n / positions) * math.log(n / positions) for n in counts if n) / math.log(size)) if positions else 0.0
    return {"quad_sum": total, "entropy": entropy, "score": total * entropy, "counts": counts}


def verify_snapshot(native, key, bodies, weights, prefix):
    if native["map"] != key:
        raise ValueError("native map mismatch")
    expected = score(bodies, key, weights)
    for field in ("quad_sum", "entropy", "score"):
        got = native[prefix + field]
        if not math.isfinite(got) or not math.isclose(got, expected[field], rel_tol=1e-9, abs_tol=1e-8):
            raise ValueError(f"independent rescore mismatch for {prefix}{field}")
    if native[prefix + "counts"] != expected["counts"]:
        raise ValueError(f"independent count mismatch for {prefix}counts")


def native_search(kernel, weights, bodies, seed):
    header = (f"HOMOPHONIC_ANNEAL_V1\n23\n{seed} {RESTARTS} {PROPOSALS}\n"
              f"{TEMP_START} {TEMP_END} {SWAP}\n")
    wire = header + " ".join(format(x, ".17g") for x in weights) + "\n6 2\n"
    wire += "\n".join(str(len(body)) + " " + " ".join(map(str, body)) for body in bodies) + "\n"
    proc = subprocess.run([str(kernel)], input=wire, text=True, capture_output=True,
                          check=True, timeout=60)
    result = json.loads(proc.stdout)
    key = result["map"]
    if len(key) != 83 or any(type(x) is not int or not 0 <= x < 23 for x in key):
        raise ValueError("native returned invalid 83-label map")
    verify_snapshot(result, key, bodies[:6], weights, "train_")
    verify_snapshot(result, key, bodies[6:], weights, "holdout_")
    restarts = result["restart_results"]
    if len(restarts) != RESTARTS:
        raise ValueError("native restart count mismatch")
    for row in restarts:
        verify_snapshot(row, row["map"], bodies[:6], weights, "train_")
    if max(restarts, key=lambda x: x["train_score"])["map"] != key:
        raise ValueError("native selected map is not best fitting restart")
    return result


def incremental_check(kernel):
    moves = (("substitution", 0, 2, True), ("swap", 1, 2, True),
             ("substitution", 3, 1, False), ("swap", 4, 7, True),
             ("substitution", 82, 2, True), ("swap", 0, 6, False),
             ("substitution", 1, 0, True), ("substitution", 2, 2, False))
    proc = subprocess.run([str(kernel), "--incremental-check"], check=True,
                          capture_output=True, text=True, timeout=60)
    result = json.loads(proc.stdout)
    weights = [((37 * i + 11) % 101) + 0.25 * (i % 3) for i in range(81)]
    bodies = ((0, 1, 0, 2, 3, 4, 1, 5, 2), (6, 2, 6, 1, 7, 0))
    key = [i % 3 for i in range(83)]
    verify_snapshot(result["initial"], key, bodies, weights, "")
    if len(result["steps"]) != len(moves):
        raise ValueError("native incremental-check step count mismatch")
    for spec, step in zip(moves, result["steps"]):
        kind, label, arg, commit = spec
        if (step["kind"], step["c"], step["arg"], step["commit"]) != spec:
            raise ValueError("native incremental-check move mismatch")
        proposed = key.copy()
        if kind == "substitution":
            proposed[label] = arg
        else:
            proposed[label], proposed[arg] = proposed[arg], proposed[label]
        verify_snapshot(step["proposed"], proposed, bodies, weights, "")
        if commit:
            key = proposed
        verify_snapshot(step["committed"], key, bodies, weights, "")
    return {"status": "INDEPENDENT_FULL_SCORE_PASS", "moves": len(moves), "snapshots": 17}


def save_exclusive(path, value):
    with Path(path).open("x", encoding="utf-8", newline="\n") as stream:
        json.dump(value, stream, ensure_ascii=False, indent=2)
        stream.write("\n")


def calibration_gate(completion_path, reference_id, native_source_id, kernel_id):
    completion_path = Path(completion_path)
    completion = json.loads(completion_path.read_text(encoding="utf-8"))
    schema = completion.get("schema")
    if schema not in ("latin-native-calibration-completion-v1", "latin-native-portable-completion-v1") or completion.get("status") != "COMPLETED":
        raise ValueError("calibration completion receipt missing or invalid")
    legacy = schema == "latin-native-calibration-completion-v1"
    if not legacy and completion.get("mode") != "calibrate":
        raise ValueError("Expected a calibration completion")
    result_path = completion_path.parent / "result.json"
    result_sha = completion.get("result_sha256") if legacy else completion["result"]["sha256"]
    if not result_path.is_file() or digest(result_path)[0] != result_sha:
        raise ValueError("calibration result digest mismatch")
    started_path = completion_path.parent / "STARTED.json"
    start_sha = completion.get("started_record_sha256") if legacy else completion.get("started_sha256")
    if not started_path.is_file() or digest(started_path)[0] != start_sha:
        raise ValueError("calibration STARTED digest mismatch")
    started = json.loads(started_path.read_text(encoding="utf-8"))
    result = json.loads(result_path.read_text(encoding="utf-8"))
    if result.get("status") != "RECOVERY_THRESHOLD_MET" or len(result.get("cases", [])) != 3:
        raise ValueError("calibration did not meet all three positive cases")
    for case in result["cases"]:
        a = case["planted"]["assessment"] if legacy else case["assessment"]
        if a["holdout_character_accuracy"] < 0.95 or a["fit_observed_key_accuracy"] < 0.95:
            raise ValueError("a calibration positive is below threshold")
    hashes = started["source_hashes"] if legacy else started["identities"]
    checks = (("latin_xml" if legacy else "reference_xml", reference_id), ("native_source", native_source_id), ("native_binary", kernel_id))
    for name, current in checks:
        if hashes[name]["sha256"] != current["sha256"]:
            raise ValueError(f"calibration {name} identity differs from this run")
    if legacy and (result["source"]["xml"]["sha256"] != reference_id["sha256"] or result["binary"]["sha256"] != kernel_id["sha256"]):
        raise ValueError("calibration output identities do not match current source/binary")
    if legacy and started.get("scope", {}).get("Eye_data_used") is not False:
        raise ValueError("calibration scope is not calibration-only")
    if not legacy and started.get("mode") != "calibrate":
        raise ValueError("Expected calibration-only start record")
    return {"completion": identity(completion_path), "result": identity(result_path),
            "started": identity(started_path), "status": result["status"]}


def assess_actual(bodies, native, weights):
    key = native["map"]
    decoded = ["".join(ALPHABET[key[label]] for label in body) for body in bodies]
    fit_labels = sorted({x for body in bodies[:6] for x in body})
    hold_labels = sorted({x for body in bodies[6:] for x in body})
    return {"decoded_full_text": decoded,
            "label_coverage": {"fit_distinct": len(fit_labels), "fit_labels": fit_labels,
                               "fit_missing": sorted(set(range(83)) - set(fit_labels)),
                               "holdout_distinct": len(hold_labels), "holdout_labels": hold_labels,
                               "holdout_missing": sorted(set(range(83)) - set(hold_labels))},
            "fit_independent_score": score(bodies[:6], key, weights),
            "holdout_independent_score": score(bodies[6:], key, weights),
            "plaintext_claim": "none; heuristic decoded text is not a language identification"}


def actual_bodies(input_path, expected_path):
    blob = Path(input_path).read_bytes()
    got = hashlib.sha256(blob).hexdigest()
    if got != EXPECTED_INPUT_SHA:
        raise ValueError("pinned first-eight input SHA-256 mismatch")
    value = json.loads(blob)
    rows = value.get("body_rows")
    if not isinstance(rows, list) or len(rows) != 8:
        raise ValueError("expected exactly eight body_rows")
    names, bodies = [], []
    for pair in rows:
        if not isinstance(pair, list) or len(pair) != 2:
            raise ValueError("malformed body_rows pair")
        name, body = pair
        if not isinstance(name, str) or not isinstance(body, list) or not body:
            raise ValueError("malformed body name or values")
        if any(type(x) is not int or not 0 <= x < 83 for x in body):
            raise ValueError("body labels must be integers 0..82")
        names.append(name); bodies.append(body)
    if len(set(names)) != 8 or sum(map(len, bodies)) != 914:
        raise ValueError("unexpected body names or total token count")
    return names, bodies, {"path": str(Path(input_path).resolve()), "sha256": got, "size_bytes": len(blob)}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--mode", choices=("calibrate", "actual"), required=True)
    parser.add_argument("--reference", type=Path, required=True, help="pinned Latin TEI XML")
    parser.add_argument("--reference-receipt", type=Path, help="optional original source receipt")
    parser.add_argument("--native-source", type=Path, required=True, help="matching homophonic_anneal.cpp")
    parser.add_argument("--kernel", type=Path, required=True, help="precompiled homophonic_anneal executable")
    parser.add_argument("--output-dir", type=Path, required=True, help="new, nonexistent directory")
    parser.add_argument("--calibration", type=Path, help="passing calibration COMPLETION.json; required for actual mode")
    parser.add_argument("--input", type=Path, help="pinned first-eight projection; required for actual mode")
    args = parser.parse_args()
    if sys.flags.optimize:
        raise RuntimeError("Python assertions/guards must not be optimized away")
    if args.mode == "actual" and (args.calibration is None or args.input is None):
        parser.error("actual mode requires --calibration COMPLETION.json and --input")
    if args.mode == "calibrate" and (args.calibration is not None or args.input is not None):
        parser.error("calibrate mode does not accept --calibration or --input")
    outdir = args.output_dir
    outdir.mkdir(parents=True, exist_ok=False)
    reference_id = identity(args.reference)
    if reference_id["sha256"] != EXPECTED_XML_SHA:
        raise ValueError("Latin XML differs from the pinned receipt digest")
    source_receipt_id = None
    if args.reference_receipt is not None:
        source_receipt_id = identity(args.reference_receipt)
        source_receipt = json.loads(args.reference_receipt.read_text(encoding="utf-8"))
        ref_row = next((x for x in source_receipt["files"] if x["sha256"] == EXPECTED_XML_SHA), None)
        if ref_row is None or ref_row["size_bytes"] != reference_id["size_bytes"]:
            raise ValueError("Latin XML does not match supplied source receipt")
    native_source_id, kernel_id = identity(args.native_source), identity(args.kernel)
    if native_source_id["sha256"] != EXPECTED_NATIVE_SOURCE_SHA:
        raise ValueError("native source differs from fixed implementation")
    calibration_info = None
    if args.mode == "actual":
        calibration_info = calibration_gate(args.calibration, reference_id, native_source_id, kernel_id)
    script_id = identity(__file__)
    started = {"schema": "latin-native-portable-started-v1", "status": "STARTED",
      "mode": args.mode, "hypothesis": "A shared ordinary homophone key scored with a Latin tetragram model can produce coherent mappings; actual mode is exploratory and makes no plaintext claim.",
      "scope": {"calibration_uses_only_synthetic_plants": args.mode == "calibrate", "actual_input_read": False,
                "private_fixture_used": False, "ninth_accessed": False},
      "normalization": {"alphabet": ALPHABET, "rule": "NFC uppercase; U->V; retain alphabet symbols; concatenate normalized paragraphs within books."},
      "model": {"books": [1,2,3,4,5,6], "quad_weight": "log(count+1)", "quad_windows": "concatenated per-book paragraph stream"},
      "passages": {"calibration_fit": {"book": 7, "offset": 0, "lengths": list(LENGTHS[:6])},
                   "calibration_holdout": {"book": 8, "offset": 0, "lengths": list(LENGTHS[6:])}},
      "native": {"restarts": RESTARTS, "proposals_per_restart": PROPOSALS, "temperature_start": TEMP_START,
                 "temperature_end": TEMP_END, "swap_probability": SWAP, "timeout_seconds_per_call": 60,
                 "calibration_optimizer_seed_offset": NATIVE_SEED_OFFSET,
                 "calibration_shuffle_seed_offset": SHUFFLE_SEED_OFFSET,
                 "actual_forward_seed": ACTUAL_FORWARD_SEED, "actual_reverse_seed": ACTUAL_REVERSE_SEED,
                 "actual_shuffle_seed": ACTUAL_SHUFFLE_SEED,
                 "calibration_incremental_check": "fixed eight-move suite; independently full-rescored"},
      "calibration_gate": "Each of 3 planted cases must have >=0.95 held-out character accuracy and >=0.95 fitting-observed key accuracy.",
      "actual_design": {"input_expected_path": INPUT_RELATIVE_PATH if args.mode == "actual" else None,
                        "input_expected_sha256": EXPECTED_INPUT_SHA if args.mode == "actual" else None,
                        "directions": ["forward", "reverse"] if args.mode == "actual" else [],
                        "split": "first 6 bodies fit; final 2 holdout", "key_policy": "one independently fitted global key per direction; no known-key copy",
                        "shuffle": "one count-preserving no-adjacent-repeat shuffle; reverse those same shuffled bodies" if args.mode == "actual" else None,
                        "plaintext_claim": "none; do not interpret heuristic decoded text as identified language"},
      "identities": {"driver": script_id, "reference_xml": reference_id, "source_receipt": source_receipt_id,
                     "native_source": native_source_id, "native_binary": kernel_id},
      "calibration_receipt": calibration_info,
      "input_expected": {"path": str(args.input.resolve()), "sha256": EXPECTED_INPUT_SHA} if args.mode == "actual" else None}
    started_path = outdir / "STARTED.json"
    save_exclusive(started_path, started)

    # Actual input access is deliberately after the frozen STARTED record.
    books = read_books(args.reference)
    weights, frequencies, distinct_quads = make_model(books)
    if len(weights) != 23 ** 4 or not distinct_quads:
        raise ValueError("language model construction failed")
    if args.mode == "calibrate":
        inc_check = incremental_check(args.kernel)
        plaintexts, at = [], 0
        for length in LENGTHS[:6]:
            plaintexts.append(books[7][at:at + length]); at += length
        at = 0
        for length in LENGTHS[6:]:
            plaintexts.append(books[8][at:at + length]); at += length
        if [len(x) for x in plaintexts] != list(LENGTHS):
            raise ValueError("fixed source passages unavailable")
        cases = []
        for seed in PLANT_SEEDS:
            planted, true_key, pool_sizes = plant(plaintexts, frequencies, seed)
            positive = native_search(args.kernel, weights, planted, seed + NATIVE_SEED_OFFSET)
            found = positive["map"]
            seen = sorted({x for body in planted[:6] for x in body})
            decoded = ["".join(ALPHABET[found[x]] for x in body) for body in planted]
            exact = decoded[6:] == plaintexts[6:]
            hold_pos = sum(map(len, plaintexts[6:]))
            hold_correct = sum(a == b for p, q in zip(plaintexts[6:], decoded[6:]) for a, b in zip(p, q))
            assessment = {"fit_observed_labels": len(seen),
                          "fit_observed_key_accuracy": sum(found[x] == true_key[x] for x in seen) / len(seen),
                          "holdout_character_accuracy": hold_correct / hold_pos,
                          "exact_holdout_plaintext": exact, "decoded": decoded}
            null, attempts = constrained_shuffle(planted, seed + SHUFFLE_SEED_OFFSET)
            null_result = native_search(args.kernel, weights, null, seed + NATIVE_SEED_OFFSET)
            case = {"plant_seed": seed, "optimizer_seed": seed + NATIVE_SEED_OFFSET,
                    "shuffle_seed": seed + SHUFFLE_SEED_OFFSET, "pool_sizes": pool_sizes,
                    "planted_bodies": planted, "planted_key": true_key, "native": positive,
                    "assessment": assessment, "paired_shuffle_bodies": null,
                    "shuffle_attempts_per_body": attempts, "paired_shuffle_native": null_result}
            save_exclusive(outdir / f"case_seed_{seed}.json", case)
            cases.append(case)
        met = all(c["assessment"]["holdout_character_accuracy"] >= .95 and
                  c["assessment"]["fit_observed_key_accuracy"] >= .95 for c in cases)
        result = {"schema": "latin-native-portable-calibration-v1",
                  "status": "RECOVERY_THRESHOLD_MET" if met else "RECOVERY_THRESHOLD_NOT_MET",
                  "incremental_check": inc_check,
                  "all_three_exact_holdout": all(c["assessment"]["exact_holdout_plaintext"] for c in cases),
                  "model": {"quad_table_entries": len(weights), "distinct_observed_quads": distinct_quads,
                            "weights": "log(count+1)"}, "cases": cases}
    else:
        names, bodies, input_id = actual_bodies(args.input, INPUT_RELATIVE_PATH)
        forward = [list(body) for body in bodies]
        reverse = [list(reversed(body)) for body in bodies]
        shuffled_forward, shuffle_attempts = constrained_shuffle(forward, ACTUAL_SHUFFLE_SEED)
        shuffled_reverse = [list(reversed(body)) for body in shuffled_forward]
        cases = []
        configurations = (("forward", forward, shuffled_forward, ACTUAL_FORWARD_SEED),
                          ("reverse", reverse, shuffled_reverse, ACTUAL_REVERSE_SEED))
        for direction, actual, null, seed in configurations:
            fitted = native_search(args.kernel, weights, actual, seed)
            control = native_search(args.kernel, weights, null, seed)
            case = {"direction": direction, "optimizer_seed": seed,
                    "input_bodies": actual, "input_body_names": names,
                    "native_map": fitted["map"], "native": fitted,
                    "assessment": assess_actual(actual, fitted, weights),
                    "paired_shuffle_bodies": null, "shuffle_attempts_per_body": shuffle_attempts,
                    "paired_shuffle_native_map": control["map"], "paired_shuffle_native": control,
                    "paired_shuffle_assessment": assess_actual(null, control, weights),
                    "plaintext_claim": "none"}
            save_exclusive(outdir / f"case_{direction}.json", case)
            cases.append(case)
        result = {"schema": "latin-native-portable-actual-experiment-v1",
                  "status": "COMPLETED_EXPLORATORY_NO_PLAINTEXT_CLAIM",
                  "scope": {"input_sha256": input_id["sha256"], "body_count": 8,
                            "token_count": sum(map(len, bodies)), "ninth_accessed": False,
                            "plaintext_identified": False},
                  "model": {"quad_table_entries": len(weights), "distinct_observed_quads": distinct_quads,
                            "weights": "log(count+1)"}, "cases": cases}
    save_exclusive(outdir / "result.json", result)
    completion = {"schema": "latin-native-portable-completion-v1", "status": "COMPLETED",
                  "started_sha256": digest(started_path)[0], "result": identity(outdir / "result.json"),
                  "mode": args.mode, "actual_plaintext_claim": False}
    save_exclusive(outdir / "COMPLETION.json", completion)
    print(json.dumps({"status": result["status"], "output": str((outdir / "result.json").resolve()),
                      "sha256": completion["result"]["sha256"]}, sort_keys=True))


if __name__ == "__main__":
    main()
