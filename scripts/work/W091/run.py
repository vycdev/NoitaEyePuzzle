"""Verify W060 and launch the frozen Eye selector at most once in this workspace."""

from collections import Counter
from hashlib import sha256
import json
import math
from pathlib import Path
import subprocess
import sys
from time import perf_counter

from framing import LENGTHS, NAMES, packet_from_inputs, rebuild_rows, require, verify_replay


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
W060 = ROOT / "scripts/work/W060"
W060_RESULTS = ROOT / "results/work/W060"
BULK = ROOT / "generated/work_W091"
RESULT = ROOT / "results/work/W091"
CSV = ROOT / "data/derived/trigrams.csv"
MESSAGES = ROOT / "data/derived/messages.json"
MENU = 115_702
CPU_LIMIT = 300


def utc():
    return subprocess.check_output(["date", "-u", "+%Y-%m-%dT%H:%M:%SZ"], text=True).strip()


def pin(path, content):
    return {"path": str(path.relative_to(ROOT)), "bytes": len(content), "sha256": sha256(content).hexdigest()}


def check_pin(record, path=None):
    original_path = ROOT / record["path"]
    content = (path or original_path).read_bytes()
    require(pin(original_path, content) == record, f"Frozen bytes differ: {original_path}")
    return content


def seal(path, content):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("xb") as output:
        output.write(content)
    return pin(path, content)


def json_bytes(record):
    return (json.dumps(record, ensure_ascii=False, indent=2, sort_keys=True) + "\n").encode("utf-8")


def verify_w060():
    freeze_path = W060_RESULTS / "freeze.json"
    freeze_bytes = freeze_path.read_bytes()
    freeze = json.loads(freeze_bytes)
    code = [f"scripts/work/W060/{name}.py" for name in ("gate", "solver", "replay")]
    editions = [f"data/reference_texts/kalevala_{name}.txt" for name in ("english_pg5186", "finnish_pg7000")]
    tables = [f"generated/work_W060/{language}.f64" for language in ("EN", "FI")]
    require([record["path"] for record in freeze["inputs"]] == code + editions + tables, "Wrong frozen input list")
    require((freeze["keys_per_packet"], freeze["cpu_seconds_per_packet"], tuple(freeze["lengths"]))
            == (MENU, CPU_LIMIT, LENGTHS), "Wrong frozen settings")
    for record in freeze["inputs"][:5]:
        check_pin(record)

    # Do not import frozen code before its bytes have been checked.
    sys.path.insert(0, str(W060))
    import gate
    require(gate.protocol_hash() == freeze["protocol_section_sha256"], "Frozen protocol section differs")
    require((gate.solver.MENU_SIZE, gate.solver.CPU_LIMIT, gate.solver.LENGTHS)
            == (MENU, CPU_LIMIT, LENGTHS), "Solver constants differ from freeze")

    receipt_path = W060_RESULTS / "receipt.json"
    receipt_bytes = receipt_path.read_bytes()
    receipt = json.loads(receipt_bytes)
    selection = json.loads(check_pin(receipt["selection_seal"], W060_RESULTS / "selection_seal.json"))
    readability = json.loads(check_pin(receipt["readability_review"], W060_RESULTS / "readability.json"))
    release = json.loads(check_pin(selection["release"], W060_RESULTS / "release.json"))
    require(release["freeze"] == pin(freeze_path, freeze_bytes), "Release points to a different freeze")
    require(readability["selection_seal"] == receipt["selection_seal"], "Readability seal disagrees with grading")
    require(freeze["utc"] < release["utc"] < selection["utc"] < readability["utc"] < receipt["utc"],
            "W060 receipt chronology differs")
    reviews = {item["id"]: item for item in readability["outputs"]}
    selected_ids = {Path(item["path"]).stem for item in selection["outputs"]}
    packet_ids = {Path(item["path"]).stem for item in release["packets"]}
    cases = receipt["cases"]
    classified_ids = {case[field] for case in cases for field in ("plant_id", "null_id")}
    require(len(classified_ids) == 8 and classified_ids == set(reviews) == selected_ids == packet_ids,
            "W060 packet IDs differ between release, selection, readability and grading")
    require(receipt["gate"] == "passed" and receipt["plants_qualified"] == receipt["nulls_clean"] == 4
            and Counter(case["edition"] for case in cases) == {"EN": 2, "FI": 2}, "W060 did not pass as reported")
    for case in cases:
        require(tuple(case["correct_by_body"]) == LENGTHS and case["exact_plaintext"] and case["exact_key"]
                and case["original_replay"] and case["recovered_replay"] and case["qualified"],
                "A W060 plant did not pass its exact replay")
        require(case["null_replay"] and case["null_valid"] and case["null_changed_bodies"] == 9
                and case["null_preserved_trails"] == [True] * 9 and not case["null_readable_bodies"]
                and reviews[case["null_id"]]["bodies_read"] == 9 and not reviews[case["null_id"]]["readable_bodies"],
                "A W060 matched null failed its recorded checks")
    return gate, freeze, pin(freeze_path, freeze_bytes), pin(receipt_path, receipt_bytes)


def checked_tables(gate, freeze):
    paths = []
    training = {}
    receipts = []
    for language, record in zip(("EN", "FI"), freeze["inputs"][-2:]):
        first, _ = gate.halves(language)
        training[language] = first
        path = ROOT / record["path"]
        source = "original"
        if not path.exists():
            path = BULK / path.name
            source = "reconstructed"
            if not path.exists():
                table = gate.solver.likelihood_table(first)
                if sys.byteorder != "little":
                    table.byteswap()
                content = table.tobytes()
                require(pin(ROOT / record["path"], content) == record, f"Reconstructed {language} table differs")
                seal(path, content)
        check_pin(record, path)
        paths.append(path)
        receipts.append({"edition": language, "source": source, "training_characters": len(first),
                         "path_used": str(path.relative_to(ROOT)), "frozen": record})
    return paths, training, receipts


def selected_scores(gate, texts, training):
    alphabet = gate.replay.CHART
    rank = {character: index for index, character in enumerate(alphabet)}
    bodies = [[rank[character] for character in text] for text in texts]
    triples = [triple for body in bodies for triple in zip(body, body[1:], body[2:])]
    require(len(triples) == 1009, "Wrong count of within-body trigrams in score replay")
    scores = {}
    for language, first in training.items():
        counts = Counter(zip(first, first[1:], first[2:]))
        totals = Counter(zip(first[:-2], first[1:-1]))
        scores[language] = math.fsum(math.log((counts[triple] + 1) / (totals[triple[:2]] + 83))
                                      for triple in triples)
    return scores


def load_packet():
    csv_bytes, messages_bytes = CSV.read_bytes(), MESSAGES.read_bytes()
    return packet_from_inputs(csv_bytes, messages_bytes), [pin(CSV, csv_bytes), pin(MESSAGES, messages_bytes)]


def check_selection(gate, result, dataset, training):
    packet, chart, numeric, panels = dataset
    require(result["id"] == packet["id"] and result["status"] == "complete"
            and result["evaluated_keys"] == MENU and result["trigrams"] == 1009
            and 0 <= result["cpu_seconds"] < CPU_LIMIT, "Incomplete or untimely Eye selection")
    texts = result["plaintext"]
    require(tuple(map(len, texts)) == LENGTHS, "Unexpected selected text lengths")
    ranks = [gate.replay.encode(text, result["key"]) for text in texts]
    require(ranks == packet["ciphertext"], "Independent literal-gear ranks differ")
    physical = verify_replay(ranks, chart, numeric, panels)
    scores = selected_scores(gate, texts, training)
    require(scores == result["log_likelihoods"], "Independent winner scores differ")
    return physical, scores


def preflight(gate):
    from controls import run_controls

    return run_controls(gate.replay)


def main(mode):
    require(mode in {"preflight", "run", "audit"}, "Expected preflight, run or audit")
    if mode == "run":
        require(not (RESULT / "invocation.json").exists(), "The single Eye invocation has already been claimed")
    gate, freeze, freeze_pin, gate_receipt = verify_w060()
    paths, training, table_receipts = checked_tables(gate, freeze)
    controls = preflight(gate)
    if mode == "preflight":
        print(json_bytes({"tables": table_receipts, "controls": controls}).decode(), end="")
        return

    dataset, sources = load_packet()
    packet = dataset[0]
    result_path = RESULT / "selected.json"
    packet_bytes = json_bytes(packet)
    command = [sys.executable, "-B", str(W060 / "solver.py"), str(BULK / "packet.json"), *map(str, paths)]
    if mode == "run":
        packet_pin = seal(BULK / "packet.json", packet_bytes)
        invocation = {"utc": utc(), "frozen": freeze_pin, "gate_receipt": gate_receipt, "inputs": sources,
                      "command": command, "packet": packet_pin, "tables": table_receipts,
                      "w091_protocol_scripts": [pin(path, path.read_bytes()) for path in
                                                (HERE / "run.py", HERE / "framing.py", HERE / "controls.py")]}
        seal(RESULT / "invocation.json", json_bytes(invocation))
        print("Invoking unchanged frozen solver once", flush=True)
        start = perf_counter()
        child = subprocess.run(command, cwd=ROOT, capture_output=True)
        execution = {"utc": utc(), "exit_code": child.returncode, "wall_seconds": perf_counter() - start,
                     "stderr": child.stderr.decode("utf-8", errors="replace")}
        execution["stdout"] = seal(result_path, child.stdout)
        seal(RESULT / "execution.json", json_bytes(execution))
        require(child.returncode == 0, f"Frozen solver exit status {child.returncode}")
    else:
        invocation = json.loads((RESULT / "invocation.json").read_bytes())
        require(invocation["inputs"] == sources and invocation["packet"] == pin(BULK / "packet.json", packet_bytes),
                "Audit packet differs from the original invocation")
        execution = json.loads((RESULT / "execution.json").read_bytes())
        require(execution["exit_code"] == 0, "Frozen solver did not exit successfully")
    result = json.loads(check_pin(execution["stdout"], result_path))
    physical, scores = check_selection(gate, result, dataset, training)
    record = {"utc": utc(), "run_status": "complete", "verbatim_output": execution["stdout"],
              "key": result["key"], "selected_scores_replayed": scores, "framing_controls": controls,
              "rank_chart": dataset[1], "physical_checks": physical}
    if mode == "run":
        seal(RESULT / "replay.json", json_bytes(record))
    print(json_bytes(record).decode(), end="")


if __name__ == "__main__":
    main(sys.argv[1])
